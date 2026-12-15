"""A GT object as text for a terminal (`GT.as_text()`), drawn by gridwell's ANSI renderer."""

from __future__ import annotations

import html
import json
import os
import shutil
import sys
from typing import TYPE_CHECKING, Any, cast

from ._gridwell import build_ir
from ._markdown import _ARIA_LABEL, _superscript

if TYPE_CHECKING:
    from .gt import GT

# The width of the text when there's no terminal to fit (as when stdout is a file or a pipe)
_DEFAULT_WIDTH = 100


def as_text(
    self: GT, *, width: int | None = None, color: bool | None = None, box: bool = True
) -> str:
    """
    Output a table as text, for a terminal.

    The `as_text()` method draws the table as text: a grid of the table's cells, with the title
    and subtitle above it and the footnotes and source notes below it, as it would be printed in a
    terminal. It's what `print()` shows for a table, and what [`show()`](`great_tables.GT.show`)
    prints when there's no notebook or browser to show it in (as when an agent runs the code).

    The table is drawn by [gridwell](https://github.com/rich-iannone/gridwell), which is an
    optional dependency (`pip install "great_tables[gridwell]"`). Without it, the table is written
    as Markdown, with [`as_markdown()`](`great_tables.GT.as_markdown`), which reads well as text
    too (and then `width=`, `color=` and `box=` aren't used).

    The table has its formatted values, its column labels and spanners, its stub and row groups,
    and its summary rows. Images are given as their alternative text, and nanoplots as their
    description. Columns that don't fit in the width are narrowed, and values that don't fit in a
    column are cut short, with an ellipsis.

    :::{.callout-warning}
    `as_text()` is still experimental, as gridwell's text output is: how a table is drawn may change
    in a later release.
    :::

    Parameters
    ----------
    width
        The most characters that a line of the table can have. Defaults to `None`, which is the
        width of the terminal (or 100 characters when there's no terminal).
    color
        Whether to use color and bold text, with ANSI escape codes, for the table's column labels,
        its styled text and its links. Defaults to `None`, which uses them only when writing to a
        terminal and the `NO_COLOR` environment variable isn't set.
    box
        Whether to draw the table's lines with box-drawing characters (`┌─┬┐`), the default, or
        with ASCII characters only (`+-|`).

    Returns
    -------
    str
        The table as text.

    Examples
    --------
    Let's make a table of a few countries' populations, with a title and the countries in the
    stub, and draw it as text.

    ```{python}
    import polars as pl
    from great_tables import GT, data

    countrypops_mini = data.pl.countrypops.filter(
        pl.col("country_code_3").is_in(["CAN", "MEX", "USA"]), pl.col("year") == 2022
    ).select("country_name", "population")

    gt_tbl = (
        GT(countrypops_mini, rowname_col="country_name")
        .tab_header(title="Populations of North America", subtitle="In 2022")
        .cols_label(population="Population")
        .fmt_integer(columns="population")
        .tab_source_note(source_note="Source: the World Bank")
    )

    print(gt_tbl.as_text())
    ```

    Printing the table itself gives the same text (without color), so `print(gt_tbl)` is the
    quickest way to look at a table in a terminal. With `box=False`, the lines are drawn with ASCII
    characters only.

    ```{python}
    print(gt_tbl.as_text(box=False))
    ```
    """
    if width is not None and (isinstance(width, bool) or not isinstance(width, int) or width < 1):
        raise ValueError(f"`width=` must be a positive whole number, or `None`, not {width!r}.")
    if color is not None and not isinstance(color, bool):
        raise ValueError(f"`color=` must be `True`, `False` or `None`, not {color!r}.")
    if not isinstance(box, bool):
        raise ValueError(f"`box=` must be `True` or `False`, not {box!r}.")

    try:
        import gridwell
    except ImportError:
        return self.as_markdown()

    ir = build_ir(self)
    _as_text_nodes(ir, marks=not box)
    options: dict[str, Any] = {
        "color": _use_color() if color is None else color,
        "box_drawing": box,
        "max_width": _terminal_width() if width is None else width,
        "true_color": os.environ.get("COLORTERM", "").lower() in ("truecolor", "24bit"),
    }
    return gridwell.Table(json.dumps(ir)).render("ansi", options).rstrip("\n")


def _use_color() -> bool:
    if os.environ.get("NO_COLOR"):
        return False
    return _stdout_is_terminal()


def _stdout_is_terminal() -> bool:
    try:
        return sys.stdout is not None and sys.stdout.isatty()
    except (AttributeError, ValueError):
        # (A stream that has no `isatty()`, or one that's closed)
        return False


def _terminal_width() -> int:
    if not _stdout_is_terminal() and "COLUMNS" not in os.environ:
        return _DEFAULT_WIDTH
    return shutil.get_terminal_size(fallback=(_DEFAULT_WIDTH, 24)).columns


def _as_text_nodes(node: Any, marks: bool) -> None:
    """Swap each SVG in the IR (such as a nanoplot) for its description, which gridwell can draw
    as text (it leaves raw HTML out), and (with `marks=True`) each footnote mark for its
    superscript characters, which gridwell's ASCII lines would make plain digits (so that `¹100`
    would read as `1100`)."""
    if isinstance(node, dict):
        for value in cast("dict[str, Any]", node).values():
            _as_text_nodes(value, marks)
    elif isinstance(node, list):
        items = cast("list[Any]", node)
        for i, item in enumerate(items):
            if not isinstance(item, dict):
                _as_text_nodes(item, marks)
                continue
            entry = cast("dict[str, Any]", item)
            if entry.get("type") == "raw":
                label = _ARIA_LABEL.search(str(entry["value"]))
                if label is not None:
                    items[i] = {"type": "text", "value": html.unescape(label.group(1))}
            elif entry.get("type") == "footnote_mark" and marks:
                items[i] = {"type": "text", "value": _superscript(entry["mark_text"])}
            else:
                _as_text_nodes(entry, marks)
