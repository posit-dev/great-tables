"""A tool that makes tables from specs, for an app that talks to a model with chatlas.

It needs the chatlas package: `pip install "great_tables[chatlas]"`.
"""

import base64
import json
from collections.abc import Mapping
from typing import TYPE_CHECKING, Annotated, Any, cast, get_args

try:
    from chatlas import Tool
    from chatlas.types import ContentImageInline, ContentToolResult
    from pydantic import Field
except ImportError as e:  # pragma: no cover
    raise ImportError(
        "The Great Tables chatlas tool needs the chatlas package: "
        'pip install "great_tables[chatlas]"'
    ) from e

from . import _mcp
from ._describe import _count
from ._export import _no_browser
from ._gridwell import _plain
from ._mcp import MAX_ROWS, MAX_SIZE, Output
from ._tbl_data import _get_column_dtype_name, get_column_names, n_rows

if TYPE_CHECKING:
    from nokap import Renderer

__all__ = ["table_tool"]

SpecArg = Annotated[dict[str, Any], Field(description="The table's spec.")]


def table_tool(
    data: Mapping[str, Any] | None = None,
    *,
    name: str = "make_table",
    output: Output = "png",
    auto_format: bool = True,
    max_rows: int = MAX_ROWS,
    max_size: int = MAX_SIZE,
    renderer: "Renderer | None" = None,
    block_network: bool = True,
    display: bool = True,
) -> Tool:
    """
    A chatlas tool that makes a table from a spec.

    Register the tool with a chatlas chat (`chat.register_tool(table_tool())`), and the model can
    make a table by writing its spec: the data, the arguments for [`GT()`](`great_tables.GT`), and
    the GT methods to call. The tool's description tells the model how to write one. The model is
    given the table back (as an image, with the table as Markdown and in words) so it can check
    what it made, and a spec with a mistake gets an error that says what to fix. In a shinychat
    app, the person sees the table itself, in the tool's result.

    The model can give the data in the spec, but it's better to give the tool the data you have,
    with `data=`: a dictionary of DataFrames by name. The tool's description lists them (their
    names, their numbers of rows, and their columns' types), and a spec uses one with
    `{"dataset": name}`. The model sees no more of the data than the tables it makes show, and
    the tool never reads a file. A spec can't filter, sort, or add to a dataset's rows, so give the
    tool the data as its tables should show it.

    Parameters
    ----------
    data
        The datasets that a spec can name, as a dictionary of DataFrames (Pandas, Polars, or
        another kind that [`GT()`](`great_tables.GT`) takes) by name. A name is used over a
        packaged dataset of the same name.
    name
        The tool's name, as the model sees it.
    output
        What the model is given back: `"png"` (an image of the table, with the table as Markdown
        and in words), `"markdown"`, `"text"` (the table as a terminal shows it) or `"html"`. With
        `"png"`, a table is drawn with Chrome (by nokap), or by gridwell if no browser starts and
        gridwell is installed; without either, the model is given the table as Markdown instead.
    auto_format
        Whether each column is formatted for its data (with
        [`fmt_auto()`](`great_tables.GT.fmt_auto`)) before the spec's calls.
    max_rows
        The most rows of a dataset that a table shows. A table of a dataset with more rows shows
        the first `max_rows`, and gets a source note that says so.
    max_size
        The longest an image's width or height may be, in pixels (about 1568 suits a vision
        model, which scales down a bigger image).
    renderer
        The `nokap.Renderer` (a browser) that draws the tables. By default, nokap's shared one is
        used, which is started by the first table.
    block_network
        Whether the browser that draws a table is kept from loading anything a table links to
        (like an image or a font on the web). A spec is written by a model, so this is `True` by
        default.
    display
        Whether the person sees the table in the tool's result, as a shinychat app shows it. With
        `display=False` (for a chat in a terminal, say), the model is told to give the table in
        its reply.

    Returns
    -------
    Tool
        A chatlas tool, for `chat.register_tool()`.

    Examples
    --------
    A chat with a model that can make tables of an app's sales data:

    ```python
    import chatlas
    import polars as pl
    from great_tables.chatlas import table_tool

    sales = pl.read_csv("sales.csv")

    chat = chatlas.ChatAnthropic()
    chat.register_tool(table_tool(data={"sales": sales}))
    ```

    Asked for a table of the sales in dollars, the model calls the tool with a spec like this one:

    ```json
    {
      "spec": "great_tables/1",
      "data": {"dataset": "sales"},
      "gt": {"rowname_col": "region"},
      "calls": [
        ["tab_header", {"title": "Sales by Region"}],
        ["fmt_currency", {"columns": ["q2_revenue", "q3_revenue"]}]
      ]
    }
    ```

    In a [shinychat](https://posit-dev.github.io/shinychat/) app, the table shows in the tool's
    result, which is open from the start. The app streams the chat with `content="all"`, so that
    the tool's results are shown:

    ```python
    from shiny.express import ui
    from shinychat.express import Chat

    chat = Chat(id="chat")
    chat.ui()

    @chat.on_user_submit
    async def _(user_input: str):
        stream = await client.stream_async(user_input, content="all")
        await chat.append_message_stream(stream)
    ```

    Here `client` is the chatlas chat that the tool is registered with.
    """
    datasets = _datasets(data)
    if output not in get_args(Output):
        raise ValueError(f"`output` must be one of {', '.join(get_args(Output))}, not {output!r}.")
    if max_rows < 1:
        raise ValueError(f"`max_rows` must be at least 1, not {max_rows}.")

    def make_table(spec: SpecArg) -> ContentToolResult:
        try:
            spec = _parse(spec)
            table = _mcp.build(
                spec,
                data=_named_data(spec, datasets),
                auto_format=auto_format,
                max_rows=max_rows,
            )
            return _result(table, output, max_size, renderer, block_network, display)
        except Exception as e:
            # (The model is given the message, to fix the spec)
            raise ValueError(_mcp._message(e)) from e

    # (The tool is made from the function, and its description is the function's docstring, as
    # `chat.register_tool()` makes the tool again from them)
    make_table.__doc__ = _description(datasets, output, auto_format, max_rows, display)
    return Tool.from_func(
        make_table,
        name=name,
        annotations={
            "title": "Making a table",
            "readOnlyHint": True,
            "idempotentHint": True,
            "openWorldHint": False,
        },
    )


def _datasets(data: Mapping[str, Any] | None) -> dict[str, Any]:
    if data is None:
        return {}
    if not isinstance(data, Mapping):
        raise TypeError(
            f'`data` must be a dictionary of DataFrames by name, like `{{"sales": df}}`, not a '
            f"{type(data).__name__}."
        )
    for key, frame in data.items():
        if not isinstance(key, str) or not key:
            raise TypeError(f"`data`'s names must be strings, not {key!r}.")
        try:
            get_column_names(frame)
        except Exception as e:
            raise TypeError(
                f"`data[{key!r}]` must be a DataFrame, not a {type(frame).__name__}."
            ) from e
    return dict(data)


def _parse(spec: Any) -> Any:
    if isinstance(spec, str):
        try:
            return json.loads(spec)
        except json.JSONDecodeError as e:
            raise ValueError(f"The spec isn't valid JSON: {e}.") from e
    return spec


def _named_data(spec: Any, datasets: dict[str, Any]) -> Any:
    """The app's dataset that a spec names (`{"dataset": name}`), or `None` if it names none."""
    if _mcp.names_file(spec):
        raise ValueError(
            "This tool doesn't read files. Give the data as "
            '`{"columns": {name: [values]}}` or `{"records": [{name: value}]}`'
            + (", or name one of the app's datasets." if datasets else ".")
        )
    found: Any = cast("dict[str, Any]", spec).get("data") if isinstance(spec, dict) else None
    if not isinstance(found, dict) or list(cast("dict[str, Any]", found)) != ["dataset"]:
        return None
    named = cast("dict[str, Any]", found)["dataset"]
    if isinstance(named, str) and named in datasets:
        return datasets[named]
    from .data import _DatasetNames

    if datasets and named not in get_args(_DatasetNames):
        listed = ", ".join(repr(key) for key in datasets)
        raise ValueError(
            f"The spec's `data.dataset` has an unknown dataset: {named!r}. It can be one of "
            f"{listed}."
        )
    return None


def _result(
    table: _mcp.Table,
    output: Output,
    max_size: int,
    renderer: "Renderer | None",
    block_network: bool,
    display: bool,
) -> ContentToolResult:
    """What the model is given (text, and an image with `output="png"`), and what a shinychat
    app shows: the table."""
    import nokap

    try:
        rendered = _mcp.render(
            table, output, renderer=renderer, max_size=max_size, block_network=block_network
        )
    except (nokap.ChromeNotFoundError, nokap.ChromeStartError) as e:
        # (No browser, and no gridwell that can draw the table without one)
        rendered = _mcp.render(table, "markdown")
        rendered.text += f"\n\n({_no_browser(e)} to draw the table, so it's given as Markdown.)"
    value: Any = rendered.text
    if rendered.image is not None:
        image = ContentImageInline(
            image_content_type=cast(Any, rendered.mime_type),
            data=base64.b64encode(rendered.image).decode("ascii"),
        )
        value = [rendered.text, image]
    return ContentToolResult(value=value, extra=_display(table) if display else None)


def _display(table: _mcp.Table) -> dict[str, Any] | None:
    """How shinychat shows the tool's result: as the table."""
    try:
        from htmltools import HTML
    except ImportError:
        return None
    label = _plain(table.gt._heading.title)
    display: dict[str, Any] = {
        "title": "Made a table",
        "html": HTML(table.gt.as_raw_html()),
        "show_request": False,
        "open": True,
        "full_screen": True,
        "open_style": "framed",
    }
    if label:
        display["label"] = label
    return {"display": display}


def _description(
    datasets: dict[str, Any], output: Output, auto_format: bool, max_rows: int, display: bool
) -> str:
    """The tool's description: what it does, the app's datasets, and how to write a spec."""
    seen = {
        "png": "as an image, with the table as Markdown and in words",
        "markdown": "as Markdown",
        "text": "as text",
        "html": "as HTML",
    }[output]
    if display:
        intro = (
            "Make a table from a spec, to show the person you're talking with: they see the "
            f"table, and you're given it back ({seen}) to check it. As they see it, don't write "
            "it out again in your reply."
        )
    else:
        intro = (
            f"Make a table from a spec, and see it ({seen}). The person you're talking with "
            "doesn't see it, so give them the table in your reply."
        )
    parts = [intro]
    inline = '{"columns": {name: [values]}} or {"records": [{name: value}]}'
    if datasets:
        lines = [_dataset_line(key, frame) for key, frame in datasets.items()]
        parts.append(
            'The app\'s datasets, which a spec names with {"dataset": name}:\n' + "\n".join(lines)
        )
        data = f'{{"dataset": name}} for one of the app\'s datasets (above), {inline}.'
    else:
        data = (
            f'{inline}, or {{"dataset": name}} for one of Great Tables\' example datasets '
            '(like "gtcars", "countrypops" or "exibble").'
        )
    more = (
        f"A table shows the data's rows in order, the first {max_rows:,} of them (a source note "
        "says if there are more); a spec can't filter, sort or add to a dataset's rows."
    )
    if auto_format:
        more += " Each column is formatted for its data (`fmt_auto()`) before the spec's calls."
    more += (
        " A mistake in a spec comes back as an error that says what to fix.\n\n"
        f"The GT methods a spec can call: {', '.join(_mcp.method_names())}."
    )
    parts.append(_mcp.spec_brief(data, more))
    return "\n\n".join(parts)


def _dataset_line(key: str, frame: Any) -> str:
    columns: list[str] = []
    for column in get_column_names(frame):
        try:
            columns.append(f"{column} ({_get_column_dtype_name(frame, column)})")
        except Exception:  # noqa: BLE001 (a column's type is only a hint)
            columns.append(str(column))
    return f'- "{key}" ({_count(n_rows(frame), "row")}): {", ".join(columns)}'
