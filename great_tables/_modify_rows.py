from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING, Any, Literal

from ._gt_data import (
    GTData,
    Locale,
    RowGroups,
    Stub,
    Styles,
    SummaryFormatFn,
    SummaryMissingText,
    SummaryRowInfo,
)
from ._tbl_data import (
    NwExpr,
    PlExpr,
    SelectExpr,
    TblData,
    eval_aggregate,
    is_na,
    reorder,
)

if TYPE_CHECKING:
    from collections.abc import Callable

    from ._text import Text
    from ._types import GTSelf


def row_group_order(self: GTSelf, groups: str | RowGroups) -> GTSelf:
    """Set the order of the row groups.

    When a table has row groups (set with `groupname_col=` in `GT()` or with
    [`tab_stub()`](`great_tables.GT.tab_stub`)), the groups appear in the order their first rows
    have in the data. That order is often an accident of how the data was put together, while the
    table may need a meaningful one: the most important group first, or regions in their usual
    order. With `row_group_order()`, you can put the groups in any order you like, without sorting
    the data itself.

    The `groups=` list gives the row group IDs, which are the values of the `groupname_col=` column,
    in the order the groups should appear. The list doesn't need to name every group: with the
    groups `"a"`, `"b"` and `"c"`, `row_group_order(["c", "a"])` gives the order `"c"`, `"a"`,
    `"b"`, since groups that aren't in the list follow the listed ones in the order they had before.
    The rows within each group keep their order. Every name in the list must be an existing group
    ID, and the table must have row groups to begin with.

    Row group labels can be styled with [`tab_style()`](`great_tables.GT.tab_style`) and
    [`loc.row_groups()`](`great_tables.loc.row_groups`). The User Guide has more on this in
    [Ordering Row Groups](../user-guide/header-footer-stub.qmd#ordering-row-groups).

    Parameters
    ----------
    groups
        A list of row group IDs (the values of the `groupname_col=` column), in the order they
        should appear, or a single ID to move that group to the top. A group of numbers, booleans
        or dates can also be given by its text, as in its heading (`"2022"` for `2022`). Groups that
        aren't in the list follow the listed ones, in the order they had before. A group listed more
        than once takes its first position.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Examples
    --------
    In this piece of the `exibble` dataset, the `"grp_a"` rows come first, so that group is shown
    first.

    ```{python}
    from great_tables import GT, data

    exibble_mini = data.pl.exibble.select("num", "char", "row", "group")

    GT(exibble_mini, rowname_col="row", groupname_col="group")
    ```

    Giving `row_group_order()` a list of the groups puts `"grp_b"` first.

    ```{python}
    (
        GT(exibble_mini, rowname_col="row", groupname_col="group")
        .row_group_order(["grp_b", "grp_a"])
    )
    ```
    """
    # A lone string is one group ID, not a sequence of single characters
    if isinstance(groups, str):
        groups = [groups]

    new_stub = self._stub.order_groups(groups)

    return self._replace(_stub=new_stub)


def _remove_from_body_styles(styles: Styles, column: str) -> Styles:
    # TODO: refactor
    from ._locations import LocBody
    from ._utils_render_html import _is_loc

    new_styles = [
        info for info in styles if not (_is_loc(info.locname, LocBody) and info.colname == column)
    ]

    return new_styles


def _remove_from_group_styles(styles: Styles, column: str) -> Styles:
    # TODO(#341): once group styles are supported, will need to wire this up.
    return list(styles)


def tab_stub(
    self: GTSelf, rowname_col: str | list[str] | None = None, groupname_col: str | None = None
) -> GTSelf:
    """Add a table stub, to emphasize row and group information.

    Many tables have a column that names each row, like a country, a product, or a date, and the
    rest of the columns hold values about it. Placing that column in the stub, the area to the left
    of the table body, sets the row labels apart from the data, with a vertical line between them.
    Rows can also be gathered into row groups, each under a heading of its own. The `tab_stub()`
    method sets up both.

    The `rowname_col=` column becomes the stub, and its values become the row labels. A list of
    columns makes a hierarchical stub: the last column holds the row labels, and the columns
    before it are outer levels, with repeated values merged across adjacent rows. The
    `groupname_col=` column splits the rows into groups, with one row group per distinct value,
    in the order the values first appear (see
    [`row_group_order()`](`great_tables.GT.row_group_order`) to change it). These are the same
    settings as the `rowname_col=` and `groupname_col=` arguments of `GT()`, which are the usual
    place for them; `tab_stub()` is handy when a `GT` object is already made. Each call sets both
    arguments, so a call that leaves one out removes that part of the stub, and `tab_stub()` with
    no arguments removes the stub and the row groups altogether. The order given to the row groups
    is kept if `groupname_col=` stays the same, and the rows' indentation is kept if the table had
    row labels before the call and still has them after it.

    The stub can be labeled with [`tab_stubhead()`](`great_tables.GT.tab_stubhead`), its labels
    indented with [`tab_stub_indent()`](`great_tables.GT.tab_stub_indent`), and styled with
    [`tab_style()`](`great_tables.GT.tab_style`) and [`loc.stub()`](`great_tables.loc.stub`). The
    User Guide has more on this in [The Stub: Row
    Labels](../user-guide/header-footer-stub.qmd#the-stub-row-labels) and [Row
    Groups](../user-guide/header-footer-stub.qmd#row-groups).

    Parameters
    ----------
    rowname_col
        The column to use for row names. By default, no row names added. A list of columns
        creates a hierarchical stub: the last column holds the row names, and the columns before
        it are outer levels (outermost first), with repeated values merged across adjacent rows.
    groupname_col
        The column to use for group names. By default no group names added.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Examples
    --------

    By default, all data is together in the body of the table.

    ```{python}
    from great_tables import GT, exibble

    GT(exibble)
    ```

    The table stub separates row names with a vertical line, and puts group names
    on their own line.

    ```{python}
    GT(exibble).tab_stub(rowname_col="row", groupname_col="group")
    ```

    Passing a list of columns to `rowname_col=` creates a hierarchical stub. Here, the rows are
    labeled by `"group"` and then `"row"`, and the repeated group values are merged.

    ```{python}
    GT(exibble[["group", "row", "num", "char"]]).tab_stub(rowname_col=["group", "row"])
    ```
    """
    # old columns ----
    _info = self._boxhead._get_row_group_column()
    old_groupname_col = _info.var if _info is not None else None

    styles = self._styles

    # remove group styles ----
    if old_groupname_col is not None and old_groupname_col != groupname_col:
        styles = _remove_from_group_styles(styles, old_groupname_col)

    # remove table body styles ----
    # they no longer apply to groupname_col
    if groupname_col is not None:
        styles = _remove_from_body_styles(self._styles, groupname_col)

    self = self._replace(_styles=styles)

    # remove from spanners ----
    if groupname_col is not None:
        self = self._replace(_spanners=self._spanners.remove_column(groupname_col))

    if rowname_col is not None:
        cols_to_remove = rowname_col if isinstance(rowname_col, list) else [rowname_col]
        for col in cols_to_remove:
            self = self._replace(_spanners=self._spanners.remove_column(col))

    # set new row and group name cols ----
    stub, boxhead = self._stub._set_cols(self._tbl_data, self._boxhead, rowname_col, groupname_col)

    # The new stub has its groups in the order of the data and no indentation, so keep what
    # `row_group_order()` and `tab_stub_indent()` set before. Only the order of the old groups is
    # used, as the data may have been edited in place since they were made
    rows, group_rows = stub.rows, stub.group_rows
    if groupname_col is not None and groupname_col == old_groupname_col:
        new_ids = set(stub.group_ids)
        group_rows = group_rows.reorder([g for g in self._stub.group_ids if g in new_ids])

    # `tab_stub_indent()` has no effect without a stub (a hidden one still has its `stub_level`)
    had_stub = any(col.stub_level is not None for col in self._boxhead)
    if rowname_col is not None and had_stub:
        indents = {row.rownum_i: row.indent for row in self._stub.rows}
        rows = [replace(row, indent=indents.get(row.rownum_i, 0)) for row in rows]

    return self._replace(_stub=Stub(rows, group_rows), _boxhead=boxhead)


def with_locale(self: GTSelf, locale: str | None = None) -> GTSelf:
    """Set the default locale of the table.

    Numbers, currencies, and dates are written differently from one place to another: one thousand
    and a half is `1,000.50` in English but `1.000,50` in German, and month names change with the
    language. Most formatting methods take a `locale=` argument for this, but when a whole table is
    meant for one audience, repeating it in every call is tedious and easy to miss. The
    `with_locale()` method sets a default locale for the table instead.

    Formatting methods like [`fmt_number()`](`great_tables.GT.fmt_number`),
    [`fmt_currency()`](`great_tables.GT.fmt_currency`) and
    [`fmt_date()`](`great_tables.GT.fmt_date`) then use that locale, so with `with_locale("de")`,
    `fmt_number(decimals=2)` turns `1000.5` into `"1.000,50"`. A formatter's own `locale=` takes
    precedence over the table's locale. A formatter uses the locale the table has when the
    formatter is called, so call `with_locale()` before the formatters it should affect: the same
    `fmt_number()` call placed before `with_locale("de")` still gives `"1,000.50"`.

    This sets the same thing as the `locale=` argument of `GT()`, and `with_locale()` with no
    argument returns to the default (no locale, which formats as in English). The examples below
    end with a table of all the supported locales.

    Parameters
    ----------
    locale
        An optional locale identifier that can be used for formatting values according the locale's
        rules. Examples include `"en"` for English (United States) and `"fr"` for French (France).

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Examples
    --------
    Let's create a table and set its `locale=` to `"ja"` for Japan. Then, we call
    [`fmt_currency()`](`great_tables.GT.fmt_currency`) to format the `"currency"` column. Since we
    didn't specify a `locale=` for [`fmt_currency()`](`great_tables.GT.fmt_currency`), it will adopt
    the globally set `"ja"` locale.

    ```{python}
    from great_tables import GT, exibble


    (
        GT(exibble)
        .with_locale("ja")
        .fmt_currency(
            columns="currency",
            decimals=3,
            use_seps=False
        )
    )
    ```
    **Great Tables** internally supports many locale options. You can find the available locales in
    the following table:

    ```{python}
    from great_tables.data import __x_locales

    columns = ["locale", "lang_name", "lang_desc", "territory_name", "territory_desc"]
    GT(__x_locales.loc[:, columns]).cols_align("right")
    ```
    """

    return self._replace(_locale=Locale(locale))


def with_id(self: GTSelf, id: str | None = None) -> GTSelf:
    """Set the id for this table.

    In HTML output, every table is wrapped in an element with an ID, and the table's CSS is scoped
    to that ID so that the styles of one table don't leak into others on the same page. By
    default, the ID is a random string that changes each time the table is rendered. A fixed ID is
    useful when you need to refer to the table yourself: from your own CSS or JavaScript, in a link
    to the table, or in tests that compare HTML output.

    With `with_id("my-table")`, the table is wrapped in `<div id="my-table">` and its CSS rules
    start with `#my-table`. Each table on a page should have its own ID. Calling `with_id()` with no
    argument returns to a random ID.

    This is a shortcut for the `table_id=` option of
    [`tab_options()`](`great_tables.GT.tab_options`), and the same as the `id=` argument of
    `GT()`. To write your own CSS for the table, see [`opt_css()`](`great_tables.GT.opt_css`),
    and for a random ID of your own, [`random_id()`](`great_tables.random_id`).

    Parameters
    ----------
    id
        By default (with `None`) the table ID will be a random, ten-letter string as generated
        through internal use of the `random_id()` function. A custom table ID can be used here by
        providing a string.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Examples
    --------
    The use of `with_id` is straightforward—simply pass a string to `id=` to set the table ID:
    ```{python}
    from great_tables import GT, exibble

    GT(exibble).with_id("your-table-id")
    ```
    """
    return self._replace(_options=self._options._set_option_value("table_id", id))


def summary_rows(
    self: GTSelf,
    *,
    fns: dict[str, PlExpr] | dict[str, NwExpr] | dict[str, Callable[[TblData], Any]],
    fmt: SummaryFormatFn | None = None,
    columns: SelectExpr = None,
    groups: str | list[str] | None = None,
    side: Literal["bottom", "top"] = "bottom",
    missing_text: str | Text = "---",
) -> GTSelf:
    """Add group-wise summary rows to the table.

    When a table's rows are split into groups, readers often want each group's totals or averages
    so they can compare the groups without adding up the rows themselves. The `summary_rows()`
    method computes those values from each group's data and shows them as labeled rows within the
    group, set apart from the data rows by their styling.

    The `fns=` argument is a dictionary of row labels and aggregations: each entry gives every
    group one summary row, in the order of the dictionary. On any DataFrame, an aggregation can be
    a Narwhals expression that reduces the group to a single row, like `nw.col("hp", "trq").max()`.
    A Polars DataFrame also takes a Polars expression, like `pl.col("hp", "trq").max()`. A Pandas
    DataFrame also takes a function of the group's DataFrame that returns a Series, like
    `lambda df: df.max(numeric_only=True)`, and a PyArrow table a function that returns a one-row
    table. Columns the aggregation doesn't produce, and missing results (like the mean of a group
    with no values), show `missing_text=` (`"---"` by default; use `""` to leave them blank). The
    values are computed from the table data, so formatting applied to the body doesn't carry over:
    `fmt=` takes a formatter like `vals.fmt_integer` or `vals.fmt_currency`, which formats every
    computed value in the rows of that call. A later call with new labels adds its rows after the
    ones already there, so each call can format its rows differently.

    Summary rows need row groups (set with `groupname_col=` in `GT()` or
    [`tab_stub()`](`great_tables.GT.tab_stub`)); without them, the method raises a `ValueError`.
    The `groups=` argument limits the summaries to some groups, and `side="top"` places them above
    the group's data rows, just below its heading. The labels go in the stub, and a table without
    one gets a column for them at the left. Summaries of hidden columns aren't shown, and LaTeX
    output from [`as_latex()`](`great_tables.GT.as_latex`) includes the summary rows. The
    `columns=` argument isn't supported yet, so choose the columns inside each aggregation
    instead. All arguments are keyword-only, since their positions may still change.

    For summaries computed over the whole table, use
    [`grand_summary_rows()`](`great_tables.GT.grand_summary_rows`). Summary rows can be styled with
    [`tab_style()`](`great_tables.GT.tab_style`) and the
    [`loc.summary()`](`great_tables.loc.summary`) and
    [`loc.summary_stub()`](`great_tables.loc.summary_stub`) locations, or with the `summary_row_*`
    options of [`tab_options()`](`great_tables.GT.tab_options`). The User Guide has more on this
    in [Group-Level Summary Rows](../user-guide/summary-rows.qmd#group-level-summary-rows).

    Parameters
    ----------
    fns
        A dictionary mapping row labels to aggregations. On any DataFrame, an aggregation can be a
        Narwhals expression that produces a single row. A Polars DataFrame also takes a Polars
        expression, a Pandas DataFrame a function that takes the group's DataFrame and returns a
        Series, and a PyArrow table a function that takes the group's table and returns a one-row
        table. Each key becomes the label of a summary row within each group.
    fmt
        A formatting function from the `vals.fmt_*` family (e.g., `vals.fmt_number`,
        `vals.fmt_currency`) to apply to the summary row values. If `None`, no formatting is
        applied and text values are shown as plain text: any HTML in them is escaped, as in
        unformatted body cells. To show a value as HTML, use a formatter that returns HTML.
    columns
        Not supported yet: any value other than `None` raises a `NotImplementedError`. To choose
        which columns to summarize, select them within the aggregations given to `fns=`, as in the
        examples below.
    groups
        The groups to target for summary row insertion, as a group ID or a list of them. A group of
        numbers, booleans or dates can also be given by its text, as in its heading (`"2022"` for
        `2022`). By default (`None`), summary rows are generated for all groups.
    side
        Should the summary rows be placed at the `"bottom"` (the default) or the `"top"` of each
        group?
    missing_text
        The text to be used in the summary cells of columns that the aggregation doesn't produce,
        and in place of missing results. We can optionally use the [`md()`](`great_tables.md`) or
        [`html()`](`great_tables.html`) helper functions to style the text as Markdown or to retain
        HTML elements in the text.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Examples
    --------
    Let's use a subset of the `gtcars` dataset to create a table with group summary rows. We'll
    group by manufacturer and show min and max values for horsepower and torque columns.

    ```{python}
    import polars as pl
    from great_tables import GT, data, vals

    gtcars_mini = (
        data.pl.gtcars
        .select(["mfr", "model", "hp", "trq"])
        .head(12)
    )

    (
        GT(gtcars_mini, rowname_col="model", groupname_col="mfr")
        .summary_rows(
            fns={
                "Min": pl.col("hp", "trq").min(),
                "Max": pl.col("hp", "trq").max(),
            },
            fmt=vals.fmt_integer,
        )
    )
    ```

    We can also target specific groups by using the `groups=` parameter. Here we only show
    summary rows for the `"Ferrari"` group:

    ```{python}
    (
        GT(gtcars_mini, rowname_col="model", groupname_col="mfr")
        .summary_rows(
            fns={
                "Average": pl.col("hp", "trq").mean(),
            },
            groups=["Ferrari"],
            fmt=vals.fmt_number,
        )
    )
    ```

    Narwhals expressions give the same summary rows on any DataFrame, here a pandas one:

    ```{python}
    import narwhals as nw
    from great_tables import GT, data, vals

    (
        GT(
            data.gtcars[["mfr", "model", "hp", "trq"]].head(12),
            rowname_col="model",
            groupname_col="mfr",
        )
        .summary_rows(
            fns={
                "Min": nw.col("hp", "trq").min(),
                "Max": nw.col("hp", "trq").max(),
            },
            fmt=vals.fmt_integer,
        )
    )
    ```

    Callable functions work with pandas DataFrames. Each function receives the subset of data
    for that group:

    ```{python}
    from great_tables import GT, vals
    from great_tables.data import gtcars

    (
        GT(
            gtcars[["mfr", "model", "hp", "trq"]].head(12),
            rowname_col="model",
            groupname_col="mfr",
        )
        .summary_rows(
            fns={
                "Min": lambda df: df.min(numeric_only=True),
                "Max": lambda df: df.max(numeric_only=True),
            },
            fmt=vals.fmt_integer,
        )
    )
    ```

    Summary rows can be placed at the top of each group using `side="top"`:

    ```{python}
    import polars as pl
    from great_tables import GT, data, vals

    gtcars_mini = (
        data.pl.gtcars
        .select(["mfr", "model", "hp", "trq"])
        .head(12)
    )

    (
        GT(gtcars_mini, rowname_col="model", groupname_col="mfr")
        .summary_rows(
            fns={"Mean": pl.col("hp", "trq").mean()},
            side="top",
            fmt=vals.fmt_number,
        )
    )
    ```

    Combining group summaries with grand summary rows and styling provides a comprehensive
    summary view of the data. Use `loc.summary()` to style all group summary cells:

    ```{python}
    import polars as pl
    from great_tables import GT, data, vals, style, loc

    gtcars_mini = (
        data.pl.gtcars
        .select(["mfr", "model", "hp", "trq"])
        .head(12)
    )

    (
        GT(gtcars_mini, rowname_col="model", groupname_col="mfr")
        .summary_rows(
            fns={
                "Min": pl.col("hp", "trq").min(),
                "Max": pl.col("hp", "trq").max(),
            },
            fmt=vals.fmt_integer,
        )
        .grand_summary_rows(
            fns={"Overall Mean": pl.col("hp", "trq").mean()},
            fmt=vals.fmt_number,
        )
        .tab_style(
            style=[style.fill(color="lightyellow")],
            locations=loc.summary(),
        )
        .tab_style(
            style=[style.fill(color="lightblue")],
            locations=loc.grand_summary(),
        )
    )
    ```

    When groups are displayed as a column in the stub (using `row_group_as_column=True`),
    the summary row labels span the stub columns:

    ```{python}
    import polars as pl
    from great_tables import GT, data, vals

    gtcars_mini = (
        data.pl.gtcars
        .select(["mfr", "model", "hp", "trq"])
        .head(12)
    )

    (
        GT(gtcars_mini, rowname_col="model", groupname_col="mfr")
        .tab_options(row_group_as_column=True)
        .summary_rows(
            fns={
                "Min": pl.col("hp", "trq").min(),
                "Max": pl.col("hp", "trq").max(),
            },
            fmt=vals.fmt_integer,
        )
    )
    ```

    """
    if columns is not None:
        raise NotImplementedError("Currently, summary_rows() does not support column selection.")

    # Get the group information from the stub
    group_rows = self._stub.group_rows

    if not group_rows._d:
        # A table without rows has no groups, even with a column for them
        if self._boxhead._get_row_group_column() is not None:
            return self

        raise ValueError(
            "summary_rows() requires row groups. Use `groupname_col=` in GT() or "
            "`tab_stub(groupname_col=...)` to define groups."
        )

    # Determine which groups to target
    if groups is not None:
        target_group_ids = set(group_rows.match_ids(groups))
    else:
        target_group_ids = {g.group_id for g in group_rows}

    # Get column names for subsetting
    all_columns = [col.var for col in self._boxhead]

    new_summary = self._summary_rows

    for group_info in group_rows:
        if group_info.group_id not in target_group_ids:
            continue

        # Subset the DataFrame to this group's rows
        group_df = reorder(self._tbl_data, group_info.indices, all_columns)

        # Calculate summary for each function
        for label, fn in fns.items():
            row_values_dict, row_values_latex = _calculate_summary_row_from_subset(
                group_df, fn, fmt, self._boxhead._get_columns(), missing_text
            )

            summary_row_info = SummaryRowInfo(
                id=label,
                label=label,
                values=row_values_dict,
                side=side,
                values_latex=row_values_latex,
            )

            new_summary = new_summary.add_summary_row(
                summary_row_info, group_id=group_info.group_id
            )

    return self._replace(_summary_rows=new_summary)


def _calculate_summary_row_from_subset(
    group_df: TblData,
    fn: PlExpr | NwExpr | Callable[[TblData], Any],
    fmt: SummaryFormatFn | None,
    original_columns: list[str],
    missing_text: str | Text,
) -> tuple[dict[str, Any], dict[str, str]]:
    """Calculate a summary row from a subset of data (for group summaries).

    Returns the values formatted for HTML and for LaTeX output.
    """

    aggregates = eval_aggregate(group_df, fn)

    return _format_summary_values(group_df, aggregates, fmt, original_columns, missing_text)


def _format_summary_values(
    data: TblData,
    aggregates: dict[str, Any],
    fmt: SummaryFormatFn | None,
    columns: list[str],
    missing_text: str | Text,
) -> tuple[dict[str, Any], dict[str, str]]:
    """Format the aggregated values of a summary row for HTML and for LaTeX output."""

    from ._text import _html_escape, _process_text

    summary_row: dict[str, Any] = {}
    summary_row_latex: dict[str, str] = {}

    for col in columns:
        # A missing aggregate (e.g., the mean of a group with no values) shows `missing_text`, like
        # a column the aggregation doesn't produce; `data` gives the backend's missing values
        if col in aggregates and not is_na(data, aggregates[col]):
            res = aggregates[col]
            if fmt is not None:
                summary_row[col] = fmt([res])[0]
            else:
                # The renderers take the value as HTML, so unformatted text is escaped
                summary_row[col] = _html_escape(str(res)) if isinstance(res, str) else res
            summary_row_latex[col] = _summary_value_latex(res, fmt)
        else:
            summary_row[col] = SummaryMissingText(_process_text(missing_text))
            # (`--` and `---` are the dashes they print as in LaTeX, as in `cols_merge_range()`)
            is_dash = missing_text in ("--", "---")
            summary_row_latex[col] = (
                str(missing_text) if is_dash else _process_text(missing_text, context="latex")
            )

    return summary_row, summary_row_latex


def _summary_value_latex(res: Any, fmt: SummaryFormatFn | None) -> str:
    """Format a summary value for LaTeX output.

    A `vals.fmt_*()` formatter is run for LaTeX (so that, e.g., `%` is escaped and a minus sign is
    `-`); the output of any other formatter, or an unformatted value, is escaped as plain text.
    """

    from ._formats_vals import _VALS_CONTEXT, _is_vals_formatter
    from ._text import _latex_escape

    if fmt is None:
        return _latex_escape(str(res))

    if _is_vals_formatter(fmt):
        token = _VALS_CONTEXT.set("latex")
        try:
            return str(fmt([res])[0])
        finally:
            _VALS_CONTEXT.reset(token)

    return _latex_escape(str(fmt([res])[0]))


def grand_summary_rows(
    self: GTSelf,
    *,
    fns: dict[str, PlExpr] | dict[str, NwExpr] | dict[str, Callable[[TblData], Any]],
    fmt: SummaryFormatFn | None = None,
    columns: SelectExpr = None,
    side: Literal["bottom", "top"] = "bottom",
    missing_text: str | Text = "---",
) -> GTSelf:
    """Add grand summary rows to the table.

    Totals, averages and ranges over all of the rows are often what a reader looks for first, and
    they're easiest to find at the very end (or the very start) of the table. The
    `grand_summary_rows()` method computes those values from the whole table and shows them as
    labeled rows, set apart from the data rows by their styling.

    The `fns=` argument is a dictionary of row labels and aggregations, and each entry gives one
    grand summary row, in the order of the dictionary. On any DataFrame, an aggregation can be a
    Narwhals expression that reduces the table to a single row, like `nw.col("open").max()`. A
    Polars DataFrame also takes a Polars expression, like `pl.col("open").max()` or
    `cs.numeric().mean()`. A Pandas DataFrame also takes a function of the DataFrame that returns a
    Series, like `lambda df: df.median(numeric_only=True)`, and a PyArrow table a function that
    returns a one-row table. Columns the aggregation doesn't produce, and missing results, show
    `missing_text=` (`"---"` by default). Formatting applied to the body doesn't carry over, so use
    `fmt=` with a formatter like `vals.fmt_currency`, which formats every computed value in the
    rows of that call. A later call with new labels adds more rows, with their own `fmt=` and
    `side=`.

    Unlike [`summary_rows()`](`great_tables.GT.summary_rows`), grand summary rows don't need row
    groups: the aggregations always use every row of the table, whatever group it's in. The rows
    go after the last group, or before the first with `side="top"`. The labels go in the stub,
    and a table without one gets a column for them at the left. LaTeX output from
    [`as_latex()`](`great_tables.GT.as_latex`) includes the grand summary rows. The `columns=`
    argument isn't supported yet, so choose the columns inside each aggregation instead. All
    arguments are keyword-only, since their positions may still change.

    Grand summary rows can be styled with [`tab_style()`](`great_tables.GT.tab_style`) and the
    [`loc.grand_summary()`](`great_tables.loc.grand_summary`) and
    [`loc.grand_summary_stub()`](`great_tables.loc.grand_summary_stub`) locations, or with the
    `grand_summary_row_*` options of [`tab_options()`](`great_tables.GT.tab_options`). The User
    Guide has more on this in [Grand Summary
    Rows](../user-guide/summary-rows.qmd#grand-summary-rows).

    Parameters
    ----------
    fns
        A dictionary mapping row labels to aggregations. On any DataFrame, an aggregation can be a
        Narwhals expression that produces a single row. A Polars DataFrame also takes a Polars
        expression, a Pandas DataFrame a function that takes the DataFrame and returns a Series,
        and a PyArrow table a function that takes the table and returns a one-row table. Each key
        becomes the label of a grand summary row.
    fmt
        A formatting function from the `vals.fmt_*` family (e.g., `vals.fmt_number`,
        `vals.fmt_currency`) to apply to the summary row values. If `None`, no formatting is
        applied and text values are shown as plain text: any HTML in them is escaped, as in
        unformatted body cells. To show a value as HTML, use a formatter that returns HTML.
    columns
        Not supported yet: any value other than `None` raises a `NotImplementedError`. To choose
        which columns to summarize, select them within the aggregations given to `fns=`, as in the
        examples below.
    side
        Should the grand summary rows be placed at the `"bottom"` (the default) or the `"top"` of
        the table?
    missing_text
        The text to be used in the summary cells of columns that the aggregation doesn't produce,
        and in place of missing results. We can optionally use the [`md()`](`great_tables.md`) or
        [`html()`](`great_tables.html`) helper functions to style the text as Markdown or to retain
        HTML elements in the text.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Examples
    --------
    Let's use a subset of the `sp500` dataset to create a table with grand summary rows. We'll
    calculate min, max, and mean values for the numeric columns. Notice the different
    approaches to selecting columns to apply the aggregations to: we can use polars selectors
    or select the columns directly.

    ```{python}
    import polars as pl
    import polars.selectors as cs
    from great_tables import GT, data, vals, style, loc

    sp500_mini = (
        data.pl.sp500
        .slice(0, 7)
        .drop(["volume", "adj_close"])
    )

    (
        GT(sp500_mini, rowname_col="date")
        .grand_summary_rows(
            fns={
                "Minimum": pl.min("open", "high", "low", "close"),
                "Maximum": pl.col("open", "high", "low", "close").max(),
                "Average": cs.numeric().mean(),
            },
            fmt=vals.fmt_currency,
        )
        .tab_style(
            style=[
                style.text(color="crimson"),
                style.fill(color="lightgray"),
            ],
            locations=loc.grand_summary(),
        )
    )
    ```

    Narwhals expressions give the same rows on any DataFrame, here a pandas one:

    ```{python}
    import narwhals as nw
    from great_tables import GT, data, vals

    (
        GT(data.sp500.head(7).drop(columns=["volume", "adj_close"]), rowname_col="date")
        .grand_summary_rows(
            fns={
                "Minimum": nw.col("open", "high", "low", "close").min(),
                "Maximum": nw.col("open", "high", "low", "close").max(),
            },
            fmt=vals.fmt_currency,
        )
    )
    ```

    We can also use custom callable functions to create more complex summary calculations.
    Notice here that grand summary rows can be placed at the top of the table and formatted
    with currency notation, by passing a formatter from the `vals.fmt_*` class of functions.

    ```{python}
    from great_tables import GT, style, loc, vals
    from great_tables.data import gtcars

    def pd_median(df):
        return df.median(numeric_only=True)


    (
        GT(
            gtcars[["mfr", "model", "hp", "trq", "mpg_c"]].head(6),
            rowname_col="model",
        )
        .fmt_integer(columns=["hp", "trq", "mpg_c"])
        .grand_summary_rows(
            fns={
                "Min": lambda df: df.min(numeric_only=True),
                "Max": lambda df: df.max(numeric_only=True),
                "Median": pd_median,
            },
            side="top",
            fmt=vals.fmt_integer,
        )
        .tab_style(
            style=[style.text(color="crimson", weight="bold"), style.fill(color="lightgray")],
            locations=loc.grand_summary_stub(),
        )
    )
    ```

    """
    if columns is not None:
        raise NotImplementedError(
            "Currently, grand_summary_rows() does not support column selection."
        )

    # summary_col_names = resolve_cols_c(data=self, expr=columns)

    new_summary = self._summary_rows_grand
    for label, fn in fns.items():
        row_values_dict, row_values_latex = _calculate_summary_row(self, fn, fmt, missing_text)

        summary_row_info = SummaryRowInfo(
            id=label,
            label=label,
            values=row_values_dict,
            side=side,
            values_latex=row_values_latex,
        )

        new_summary = new_summary.add_summary_row(summary_row_info)

    return self._replace(_summary_rows_grand=new_summary)


def _calculate_summary_row(
    data: GTData,
    fn: PlExpr | NwExpr | Callable[[TblData], Any],
    fmt: SummaryFormatFn | None,
    missing_text: str | Text,
) -> tuple[dict[str, Any], dict[str, str]]:
    """Calculate a summary row over the whole table (for grand summaries).

    Returns the values formatted for HTML and for LaTeX output.
    """
    original_columns = data._boxhead._get_columns()
    aggregates = eval_aggregate(data._tbl_data, fn)

    return _format_summary_values(data._tbl_data, aggregates, fmt, original_columns, missing_text)


# TODO: delegate to group by agg instead (group_by for summary row case)
# TODO: validates after
