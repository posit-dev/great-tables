from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING, Literal

from ._gt_data import RowInfo, Stub
from ._locations import RowSelectExpr, resolve_rows_i

if TYPE_CHECKING:
    from ._types import GTSelf


def tab_stub_indent(
    self: GTSelf,
    rows: RowSelectExpr,
    indent: int | Literal["increase", "decrease"] = "increase",
) -> GTSelf:
    """
    Control indentation of row labels in the stub.

    Some tables have rows that belong under other rows: the parts of a total, the subcategories of
    a category, or the variants of an item. Indenting the labels of those rows in the stub shows the
    hierarchy at a glance, without adding a column or a row group for it. The `tab_stub_indent()`
    method sets the indentation of the row labels you choose.

    The `indent=` argument takes a level from `0` (no indentation) to `5`, or a step: `"increase"`
    (the default) adds one level and `"decrease"` removes one, so calling the method twice on the
    same rows indents them by two levels. Levels outside the range are clamped (`indent=9` gives
    level `5`). Each level is `5px` in HTML output, which the `stub_indent_length=` option of
    [`tab_options()`](`great_tables.GT.tab_options`) changes, and LaTeX output indents the labels
    too. The rows can be chosen by index, by row label, with a Narwhals expression like
    `nw.col("name").str.starts_with("...")`, or (for Polars DataFrames) with a Polars expression
    like `pl.col("name").str.starts_with("...")`, and `rows=True` targets every row.

    Only row labels can be indented, so the table needs a stub (set with `rowname_col=` in `GT()`);
    without one, the method has no effect. To group rows under labeled headings instead, use
    `groupname_col=` in `GT()` or [`tab_stub()`](`great_tables.GT.tab_stub`). The User Guide has
    more on this in [Indenting Row
    Labels](../user-guide/header-footer-stub.qmd#indenting-row-labels).

    Parameters
    ----------
    rows
        The rows to target for the indentation change. We can supply a list of row indices, a
        single row index integer, `True` for all rows, a callable that takes the table data and
        returns a boolean Series, a Narwhals expression such as `nw.col("x") > 0`, or (for Polars
        DataFrames) a Polars expression such as `pl.col("x") > 0`. When targeting rows by name,
        provide a list of row label strings.
    indent
        An indentation directive or explicit integer level. The keyword `"increase"` (the default)
        increments the indentation level by `1`; `"decrease"` decrements it by `1`. The minimum
        indentation level is `0` (no indentation) and the maximum is `5`. An integer value
        directly sets the indentation level (clamped to the `0`–`5` range).

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Examples
    --------
    Let's use a subset of the `exibble` dataset to create a gt table with row groups and row
    labels. We'll use `tab_stub_indent()` to add indentation to all the row labels in the stub.

    ```{python}
    from great_tables import GT
    from great_tables.data import exibble

    exibble_mini = exibble[["num", "char", "row", "group"]].head(8)

    (
        GT(exibble_mini, rowname_col="row", groupname_col="group")
        .tab_stub_indent(rows=True, indent=2)
    )
    ```

    Here's a more advanced example using the `constants` dataset. We filter for three groups of
    physical constants and rename the sub-entries to start with `"..."` so it's clear they belong
    to a parent constant. Then `tab_stub_indent()` targets those sub-rows (via a Polars expression)
    and indents them by 4 levels.

    ```{python}
    from great_tables import GT, data, stub
    import polars as pl

    constants_mini = (
        data.pl.constants
        .select(["name", "value", "uncert", "units"])
        .filter(
            pl.col("name").str.starts_with("atomic mass constant")
            | pl.col("name").str.starts_with("Rydberg constant")
            | pl.col("name").str.starts_with("Bohr magneton")
        )
        .with_columns(
            name=pl.when(
                pl.col("name").str.contains("constant ")
                | pl.col("name").str.contains("magneton ")
            )
            .then(pl.col("name").str.replace(r".*?(?:constant |magneton )", "..."))
            .otherwise(pl.col("name"))
        )
    )

    (
        GT(constants_mini, rowname_col="name")
        .tab_stubhead(label="Physical Constant")
        .tab_stub_indent(
            rows=pl.col("name").str.starts_with("..."),
            indent=4,
        )
        .fmt_scientific(columns=["value", "uncert"])
        .fmt_units(columns="units")
        .cols_label(value="Value", uncert="Uncertainty", units="Units")
        .cols_width(cases={stub: "250px", "value": "150px", "uncert": "150px", "units": "80px"})
    )
    ```
    """

    row_res = resolve_rows_i(self, rows)
    row_positions = [ii for _, ii in row_res]

    if isinstance(indent, str):
        position_set = set(row_positions)
        new_rows: list[RowInfo] = []
        for ii, row in enumerate(self._stub.rows):
            if ii in position_set:
                if indent == "increase":
                    new_indent = min(5, row.indent + 1)
                else:  # "decrease"
                    new_indent = max(0, row.indent - 1)
                new_rows.append(replace(row, indent=new_indent))
            else:
                new_rows.append(row)
        new_stub = Stub(new_rows, self._stub.group_rows)
    else:
        indent_val = max(0, min(5, int(indent)))
        new_stub = self._stub.set_row_indent(row_positions, indent_val)

    return self._replace(_stub=new_stub)
