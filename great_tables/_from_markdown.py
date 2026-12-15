"""A GT object from a Markdown table (`GT.from_markdown()`).

A Markdown table can say little more than its cells, so a `<!-- gt: ... -->` comment next to it
(a directive) can say the rest: the table's column ids, its stub and row groups, and the GT
methods that give it a title, spanners, footnotes and the like. `GT.as_markdown(directives=True)`
writes one for each table, and a model can write one too. The cells are read by multimark's
`Table.to_gt()`, and the directive is followed here.
"""

from __future__ import annotations

import dataclasses
import difflib
import inspect
import json
import re
from typing import TYPE_CHECKING, Any, cast

from multimark import Table, extract_tables, parse

from . import loc, style
from ._helpers import html, md

if TYPE_CHECKING:
    from .gt import GT

SPEC = "great_tables/1"

_KEYS = ("spec", "columns", "gt", "groups", "calls")
_GT_ARGS = ("rowname_col", "groupname_col", "id", "locale")

# The GT methods a directive can call: the ones for the table's parts, its labels and its notes,
# and a few for its values
_CALLS = (
    "tab_header",
    "tab_stubhead",
    "tab_spanner",
    "cols_label",
    "cols_align",
    "tab_footnote",
    "tab_source_note",
    "tab_style",
    "tab_options",
    "sub_missing",
    "fmt_number",
    "fmt_integer",
    "fmt_percent",
    "fmt_currency",
)


def from_markdown(
    cls: type[GT],
    markdown: str | Table,
    *,
    index: int = 0,
    unsafe: bool = False,
    **kwargs: Any,
) -> GT:
    """
    Make a table from a Markdown table.

    The `GT.from_markdown()` constructor reads a GitHub Flavored Markdown (GFM) table, such as one
    in a model's reply or one written by [`as_markdown()`](`great_tables.GT.as_markdown`), and
    makes it a GT table. The cells become the table's data (a column of numbers holds numbers), and
    the table keeps what the Markdown shows: each column's alignment and the formatting of the
    cells and column labels (bold, italic, code, links and the rest).

    A Markdown table can't say much more than that, so a `<!-- gt: ... -->` comment right before
    the table (or right after it) can say the rest. This directive holds JSON, which is never shown
    when the Markdown is rendered:

    ```
    <!-- gt: {"spec": "great_tables/1", "columns": ["plan", "price"], "calls": [
      ["tab_header", {"title": "Plans"}], ["cols_label", {"cases": {"plan": "Plan"}}]]} -->
    ```

    It has these parts, all but `"spec"` optional:

    - `"spec"`: the version of the directive's format, `"great_tables/1"`
    - `"columns"`: an id for each of the Markdown table's columns, used as the column names (by
      default, the names are the column labels in the header row)
    - `"gt"`: the arguments for `GT()`, like `"rowname_col"` and `"groupname_col"`
    - `"groups"`: the rows that start row groups, given as their positions among the Markdown
      table's rows (from `0`), or `"bold-rows"` for each row with only a bold first cell. A group's
      rows are the ones after it, and its label is the text of its row. If `"gt"` gives a
      `"groupname_col"` that's one of the columns, its empty cells take the label above them.
    - `"calls"`: the GT methods to call, in order, each one as `[method, arguments]`

    The methods can be `tab_header()`, `tab_stubhead()`, `tab_spanner()`, `cols_label()`,
    `cols_align()`, `tab_footnote()`, `tab_source_note()`, `tab_style()`, `tab_options()`,
    `sub_missing()`, `fmt_number()`, `fmt_integer()`, `fmt_percent()` and `fmt_currency()`. In
    their arguments, `{"md": "..."}` is Markdown text (as with [`md()`](`great_tables.md`)) and
    `{"html": "..."}` is HTML (read only with `unsafe=True`). A location is given by its name
    and arguments (`{"body": {"columns": ["price"], "rows": [0]}}` is `loc.body(columns=["price"],
    rows=[0])`), and so is a style (`{"text": {"weight": "bold"}}`). A directive that can't be
    followed raises an error that says which part of it is wrong.

    Parameters
    ----------
    markdown
        The Markdown with the table, or a table found by multimark's `extract_tables()`.
    index
        Which of the Markdown's tables to read, from `0` (the first, which is the default).
        Negative numbers count from the end.
    unsafe
        Whether to let raw HTML and dangerous URLs in the cells through, along with the
        directive's `{"html": "..."}` text. By default, this is `False`.
    **kwargs
        Arguments for `GT()`, such as `rowname_col=` or `id=`. They take the place of the
        directive's `"gt"` arguments.

    Returns
    -------
    GT
        A GT object.

    Examples
    --------
    A model's reply often has a table in it. Here, the model was asked to add a directive to it,
    so its table gets a title and a footnote, as well as its cells.

    ```{python}
    from great_tables import GT

    reply = '''\\
    The two plans compare like this:

    <!-- gt: {"spec": "great_tables/1", "calls": [
      ["tab_header", {"title": "Our Plans", "subtitle": "Prices are monthly"}],
      ["tab_footnote", {"footnote": "For a year's plan.",
        "locations": {"body": {"columns": ["Price"], "rows": [1]}}}]]} -->
    | Plan    | Price | Storage |
    |:--------|------:|--------:|
    | Free    |     0 |    5 GB |
    | **Pro** |    12 |  100 GB |
    '''

    GT.from_markdown(reply).fmt_currency(columns="Price")
    ```

    With `as_markdown(directives=True)`, a table is written with a directive that lets it be
    read back as the same table.

    ```{python}
    from great_tables import exibble

    gt_tbl = (
        GT(exibble[["num", "char", "fctr"]].head(4), rowname_col="char")
        .tab_header(title="A Few Rows of exibble")
        .tab_spanner(label="Values", columns=["num", "fctr"])
        .fmt_number(columns="num", decimals=1)
    )

    GT.from_markdown(gt_tbl.as_markdown(directives=True))
    ```
    """
    if isinstance(markdown, str):
        tables = extract_tables(markdown, extensions=["strikethrough"], footnotes=True)
        if not tables:
            raise ValueError("There's no Markdown table in `markdown=`.")
        if isinstance(index, bool) or not isinstance(index, int):
            raise TypeError(f"`index=` must be a whole number, not {index!r}.")
        if not -len(tables) <= index < len(tables):
            count = _count(len(tables), "table")
            raise ValueError(f"`index={index}` is out of range: the Markdown has {count}.")
        table = tables[index]
    elif isinstance(markdown, Table):
        table = markdown
    else:
        raise TypeError(
            f"`markdown=` must be Markdown text or a multimark `Table`, not {type(markdown)}."
        )

    if table.directive is None:
        return table.to_gt(unsafe=unsafe, directive=False, **kwargs)

    directive = _read(table.directive)
    gt_args = _gt_args(directive.get("gt", {}))
    gt_args.update(kwargs)
    derived = _derived(table, directive, gt_args)
    gt = derived.to_gt(unsafe=unsafe, directive=False, **gt_args)
    for i, call in enumerate(directive.get("calls", [])):
        gt = _call(cls, gt, call, f"calls[{i}]", unsafe)
    return gt


def _read(text: str) -> dict[str, Any]:
    """The directive's JSON, with its keys and its version checked."""
    try:
        found: Any = json.loads(text)
    except json.JSONDecodeError as e:
        raise ValueError(f"The table's `<!-- gt: ... -->` directive isn't valid JSON: {e}.") from e
    if not isinstance(found, dict):
        raise ValueError("The table's directive must be a JSON object (`{...}`).")
    directive = cast(dict[str, Any], found)
    for key in directive:
        if key not in _KEYS:
            raise _unknown("key", key, _KEYS, "")
    if "spec" not in directive:
        raise ValueError(f'The table\'s directive needs a `"spec": "{SPEC}"` key.')
    if directive["spec"] != SPEC:
        raise ValueError(
            f"The table's directive is for {directive['spec']!r}, but this version of Great "
            f"Tables reads {SPEC!r}."
        )
    if not isinstance(directive.get("calls", []), list):
        raise ValueError("The directive's `calls` must be a list of `[method, arguments]` lists.")
    return directive


def _gt_args(args: Any) -> dict[str, Any]:
    if not isinstance(args, dict):
        raise ValueError("The directive's `gt` must be an object of arguments for `GT()`.")
    args = cast(dict[str, Any], args)
    for key in args:
        if key not in _GT_ARGS:
            raise _unknown("argument", key, _GT_ARGS, "gt")
    return dict(args)


def _derived(table: Table, directive: dict[str, Any], gt_args: dict[str, Any]) -> Table:
    """The Markdown table as the directive has it: with its column ids as its header, with its
    group rows made a column of labels, and with the labels of a group column filled in."""
    lines = table.markdown.splitlines()
    if len(lines) != len(table.rows) + 2:  # pragma: no cover
        raise ValueError("The Markdown table has a row over more than one line.")
    head, rows, body = list(table.header), [list(row) for row in table.rows], lines[2:]
    n = len(head)
    cells = [_cells(line) for line in body]
    head_line = lines[0]
    align = table.align

    found = directive.get("columns")
    if found is not None:
        columns = cast(list[Any], found) if isinstance(found, list) else []
        if (
            not isinstance(found, list)
            or not all(isinstance(column, str) and column for column in columns)
            or len(set(columns)) != len(columns)
        ):
            raise ValueError("The directive's `columns` must be a list of different column ids.")
        columns = cast(list[str], columns)
        if len(columns) != n:
            raise ValueError(
                f"The directive's `columns` has {_count(len(columns), 'id')}, but the Markdown "
                f"table has {_count(n, 'column')}."
            )
        head = list(columns)
        head_line = _line([_escape(column) for column in columns])

    group_col: str | None = gt_args.get("groupname_col")
    groups = directive.get("groups")
    if groups is not None:
        starts = _group_rows(table, groups)
        if group_col is None:
            taken = set(head)
            names = ["group", *(f"group_{k}" for k in range(1, n + 2))]
            group_col = next(name for name in names if name not in taken)
            gt_args["groupname_col"] = group_col
        elif group_col in head:
            raise ValueError(
                f"The directive's `gt.groupname_col` ({group_col!r}) is one of its `columns`, "
                "so the table can't have `groups` as well."
            )
        label: str | None = None
        kept: list[tuple[list[str], list[str]]] = []
        for i, (row, row_cells) in enumerate(zip(rows, cells)):
            if i in starts:
                label = next((cell for cell in row if cell), "")
                continue
            # (The rows before the first group's are in no group)
            kept.append(([label or "", *row], [_escape(label or ""), *row_cells]))
        rows = [row for row, _ in kept]
        cells = [row_cells for _, row_cells in kept]
        head = [group_col, *head]
        head_line = _line([_escape(group_col), *_cells(head_line)])
        align = (None, *align)
        lines[1] = _line(["---", *_cells(lines[1])])
    elif group_col is not None and group_col in head:
        # (A group's label is in the first of its rows, as with `row_group_as_column=True`)
        j = head.index(group_col)
        above: tuple[str, str] | None = None
        for row, row_cells in zip(rows, cells):
            if row[j]:
                above = (row[j], row_cells[j])
            elif above is not None:
                row[j], row_cells[j] = above

    markdown = "\n".join([head_line, lines[1], *map(_line, cells)]) + "\n"
    return dataclasses.replace(
        table,
        header=tuple(head),
        rows=tuple(map(tuple, rows)),
        align=tuple(align),
        markdown=markdown,
        directive=None,
    )


def _group_rows(table: Table, groups: Any) -> set[int]:
    """The positions of the rows that start groups."""
    if groups == "bold-rows":
        doc = parse(table.markdown, extensions=["table"])
        found: set[int] = set()
        if doc.first_child is None:  # pragma: no cover
            return found
        for i, row in enumerate(list(doc.first_child.children)[1:]):
            first, *rest = row.children
            kids = list(first.children)
            if (
                len(kids) == 1
                and kids[0].type_string == "strong"
                and not any(list(cell.children) for cell in rest)
            ):
                found.add(i)
        return found
    if not isinstance(groups, list):
        raise ValueError(
            'The directive\'s `groups` must be a list of row positions, or `"bold-rows"`.'
        )
    starts = cast(list[Any], groups)
    for k, i in enumerate(starts):
        if isinstance(i, bool) or not isinstance(i, int) or not 0 <= i < len(table.rows):
            raise ValueError(
                f"The directive's `groups[{k}]` ({i!r}) isn't the position of a row: the "
                f"Markdown table has {_count(len(table.rows), 'row')}, counted from 0."
            )
    return set(cast(list[int], starts))


# A cell in a row of a table as cmark writes it, up to its closing pipe (an escaped pipe, `\\|`,
# is in the cell)
_CELL = re.compile(r"((?:\\.|[^|\\])*)\|")


def _cells(line: str) -> list[str]:
    return [cell.strip() for cell in _CELL.findall(line.strip().removeprefix("|"))]


def _line(cells: list[str]) -> str:
    return "| " + " | ".join(cells) + " |"


def _escape(text: str) -> str:
    # (Any ASCII punctuation can be escaped with a backslash)
    return re.sub(r"([!-/:-@\[-`{-~])", r"\\\1", text)


def _call(cls: type[GT], gt: GT, call: Any, path: str, unsafe: bool) -> GT:
    """The table, after one of the directive's calls."""
    parts = cast(list[Any], call) if isinstance(call, list) else []
    if not 1 <= len(parts) <= 2:
        raise ValueError(f"The directive's `{path}` must be a `[method, arguments]` list.")
    name: Any = parts[0]
    found: Any = parts[1] if len(parts) == 2 else {}
    if name not in _CALLS:
        raise _unknown("method", name, _CALLS, f"{path}[0]")
    if not isinstance(found, dict):
        raise ValueError(f"The directive's `{path}[1]` must be an object of arguments.")
    args = cast(dict[str, Any], found)
    params = dict(inspect.signature(getattr(cls, name)).parameters)
    params.pop("self", None)
    any_name = any(p.kind is inspect.Parameter.VAR_KEYWORD for p in params.values())
    values: dict[str, Any] = {}
    for key, value in args.items():
        at = f"{path}[1].{key}"
        if key not in params and not any_name:
            raise _unknown(f"argument of `{name}()`", key, list(params), at)
        if key == "locations":
            values[key] = _places(value, at)
        elif key == "style" and name == "tab_style":
            values[key] = _styles(value, at)
        elif key == "cases" and isinstance(value, dict):
            cases = cast(dict[str, Any], value)
            values[key] = {k: _value(v, f"{at}.{k}", unsafe) for k, v in cases.items()}
        else:
            values[key] = _value(value, at, unsafe)
    try:
        return getattr(gt, name)(**values)
    except Exception as e:
        raise ValueError(f"The directive's `{path}` (`{name}()`) failed: {e}") from e


def _value(value: Any, path: str, unsafe: bool) -> Any:
    if isinstance(value, dict):
        found = cast(dict[str, Any], value)
        text = found.get("md", found.get("html"))
        if len(found) == 1 and isinstance(text, str) and "md" in found:
            return md(text)
        if len(found) == 1 and isinstance(text, str):
            if not unsafe:
                raise ValueError(
                    f'The directive\'s `{path}` is HTML (`{{"html": ...}}`), which is only read '
                    "with `unsafe=True`."
                )
            return html(text)
        return {k: _value(v, f"{path}.{k}", unsafe) for k, v in found.items()}
    if isinstance(value, list):
        return [_value(v, f"{path}[{k}]", unsafe) for k, v in enumerate(cast(list[Any], value))]
    return value


def _places(value: Any, path: str) -> Any:
    """Locations, given as `{name: arguments}` (or a name alone), or a list of them."""
    if isinstance(value, list):
        found = cast(list[Any], value)
        return [_named(loc, "location", v, f"{path}[{k}]") for k, v in enumerate(found)]
    return _named(loc, "location", value, path)


def _styles(value: Any, path: str) -> Any:
    if isinstance(value, list):
        found = cast(list[Any], value)
        return [_named(style, "style", v, f"{path}[{k}]") for k, v in enumerate(found)]
    return _named(style, "style", value, path)


def _named(module: Any, what: str, value: Any, path: str) -> Any:
    names = list(module.__all__)
    if isinstance(value, str):
        value = {value: {}}
    if not isinstance(value, dict) or len(cast(dict[str, Any], value)) != 1:
        example = (
            '{"body": {"columns": ["x"]}}' if what == "location" else '{"fill": {"color": "gray"}}'
        )
        raise ValueError(
            f"The directive's `{path}` must be a {what} given as `{{name: arguments}}`, like "
            f"`{example}`."
        )
    name, found = next(iter(cast(dict[str, Any], value).items()))
    if name not in names:
        raise _unknown(what, name, names, path)
    if not isinstance(found, dict):
        raise ValueError(f"The directive's `{path}.{name}` must be an object of arguments.")
    args = cast(dict[str, Any], found)
    make = getattr(module, name)
    params = list(inspect.signature(make).parameters)
    for key in args:
        if key not in params:
            what = f"argument of `{module.__name__.rsplit('.', 1)[-1]}.{name}()`"
            raise _unknown(what, key, params, f"{path}.{name}.{key}")
    return make(**args)


def _unknown(what: str, name: Any, options: Any, path: str) -> ValueError:
    choices = [str(choice) for choice in options]
    close = difflib.get_close_matches(str(name), choices, n=1)
    hint = f" Did you mean {close[0]!r}?" if close else ""
    where = f"The directive's `{path}`" if path else "The table's directive"
    listed = ", ".join(repr(choice) for choice in choices) if choices else "none"
    return ValueError(f"{where} has an unknown {what}: {name!r}.{hint} It can be one of {listed}.")


def _count(n: int, noun: str) -> str:
    return f"{n} {noun}{'' if n == 1 else 's'}"
