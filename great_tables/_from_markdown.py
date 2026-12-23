"""A GT object from a Markdown table (`GT.from_markdown()`).

A Markdown table can say little more than its cells, so a `<!-- gt: ... -->` comment next to it
(a directive) can say the rest: the table's column ids, its stub and row groups, and the GT
methods that give it a title, spanners, footnotes and the like. `GT.as_markdown(directives=True)`
writes one for each table, and a model can write one too. The cells are read by multimark's
`Table.to_gt()`, and the directive is followed here.
"""

from __future__ import annotations

import dataclasses
import json
import re
from typing import TYPE_CHECKING, Any, cast

from multimark import Table, extract_tables, parse

from ._spec import _Context, apply_call, check_gt_args, read_body

if TYPE_CHECKING:
    from .gt import GT

_KEYS = ("spec", "columns", "gt", "groups", "calls")

_DIRECTIVE = _Context("directive", "The table's directive")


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
      `"groupname_col"` that's one of the columns, its empty cells take the label above them, and
      so do those of the outer columns of a hierarchical stub (a `"rowname_col"` that's a list).
    - `"calls"`: the GT methods to call, in order, each one as `[method, arguments]`

    The calls are those of a spec (see [`GT.from_spec()`](`great_tables.GT.from_spec`)): any of
    the GT methods that build a table, with their arguments named as they are in Python. In their
    arguments, `{"md": "..."}` is Markdown text (as with [`md()`](`great_tables.md`)) and
    `{"html": "..."}` is HTML (read only with `unsafe=True`). A location is given by its name
    and arguments (`{"body": {"columns": ["price"], "rows": [0]}}` is `loc.body(columns=["price"],
    rows=[0])`), and so is a style (`{"text": {"weight": "bold"}}`), and rows can be chosen by
    their values (`{"where": ["price", ">", 10]}`). A directive that can't be followed raises an
    error that says which part of it is wrong.

    Parameters
    ----------
    markdown
        The Markdown with the table, or a table found by multimark's `extract_tables()`.
    index
        Which of the Markdown's tables to read, from `0` (the first, which is the default).
        Negative numbers count from the end.
    unsafe
        Whether to let raw HTML and dangerous URLs in the cells through, along with the
        directive's `{"html": "..."}` text and the rest of what a spec can only do with
        `unsafe=True` (see [`GT.from_spec()`](`great_tables.GT.from_spec`)). By default, this is
        `False`.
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

    from .gt import GT

    directive = _read(table.directive)
    ctx = dataclasses.replace(_DIRECTIVE, unsafe=unsafe)
    # (multimark's `to_gt()` makes the table with `GT()`, whatever `cls` is)
    gt_args = check_gt_args(GT, directive.get("gt", {}), ctx)
    gt_args.update(kwargs)
    derived = _derived(table, directive, gt_args)
    gt = derived.to_gt(unsafe=unsafe, directive=False, **gt_args)
    for i, call in enumerate(directive.get("calls", [])):
        gt = apply_call(gt, call, f"calls[{i}]", ctx)
    return gt


def _read(text: str) -> dict[str, Any]:
    """The directive's JSON, with its keys and its version checked."""
    try:
        found: Any = json.loads(text)
    except json.JSONDecodeError as e:
        raise ValueError(f"The table's `<!-- gt: ... -->` directive isn't valid JSON: {e}.") from e
    return read_body(found, _KEYS, _DIRECTIVE)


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

    stub: Any = gt_args.get("rowname_col")
    if isinstance(stub, list):
        outer = [head.index(name) for name in cast(list[Any], stub)[:-1] if name in head]
        _fill_stub(rows, cells, outer, None if group_col not in head else head.index(group_col))

    markdown = "\n".join([head_line, lines[1], *map(_line, cells)]) + "\n"
    return dataclasses.replace(
        table,
        header=tuple(head),
        rows=tuple(map(tuple, rows)),
        align=tuple(align),
        markdown=markdown,
        directive=None,
    )


def _fill_stub(
    rows: list[list[str]], cells: list[list[str]], outer: list[int], group: int | None
) -> None:
    """Fill down the outer columns of a hierarchical stub, where a label is in the first of the
    rows it spans. Its rows end at the next label in its column or in one to the left of it, and
    at the next group."""
    above: list[tuple[str, str] | None] = [None] * len(outer)
    for i, (row, row_cells) in enumerate(zip(rows, cells)):
        if group is not None and i and row[group] != rows[i - 1][group]:
            above = [None] * len(outer)
        for level, j in enumerate(outer):
            label = above[level]
            if row[j]:
                above[level:] = [(row[j], row_cells[j]), *[None] * (len(outer) - level - 1)]
            elif label is not None:
                row[j], row_cells[j] = label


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


def _count(n: int, noun: str) -> str:
    return f"{n} {noun}{'' if n == 1 else 's'}"
