# GT.summary\_rows()

Add group-wise summary rows to the table.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_modify_rows.py#L345-L654)

```python
GT.summary_rows(
    *,
    fns,
    fmt=None,
    columns=None,
    groups=None,
    side="bottom",
    missing_text="---",
)
```

When a table's rows are split into groups, readers often want each group's totals or averages
so they can compare the groups without adding up the rows themselves. The [summary\_rows()](GT.summary_rows.md#great_tables.GT.summary_rows)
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
`fmt=` takes a formatter like [vals.fmt\_integer](vals.fmt_integer.md#great_tables.vals.fmt_integer) or [vals.fmt\_currency](vals.fmt_currency.md#great_tables.vals.fmt_currency), which formats every
computed value in the rows of that call. A later call with new labels adds its rows after the
ones already there, so each call can format its rows differently.

Summary rows need row groups (set with `groupname_col=` in [GT()](GT.md#great_tables.GT) or
[`tab_stub()`](GT.tab_stub.md#great_tables.GT.tab_stub)); without them, the method raises a `ValueError`.
The `groups=` argument limits the summaries to some groups, and `side="top"` places them above
the group's data rows, just below its heading. The labels go in the stub, and a table without
one gets a column for them at the left. Summaries of hidden columns aren't shown, and LaTeX
output from [`as_latex()`](GT.as_latex.md#great_tables.GT.as_latex) includes the summary rows. The
`columns=` argument isn't supported yet, so choose the columns inside each aggregation
instead. All arguments are keyword-only, since their positions may still change.

For summaries computed over the whole table, use
[`grand_summary_rows()`](GT.grand_summary_rows.md#great_tables.GT.grand_summary_rows). Summary rows can be styled with
[`tab_style()`](GT.tab_style.md#great_tables.GT.tab_style) and the
[`loc.summary()`](loc.summary.md#great_tables.loc.summary) and
[`loc.summary_stub()`](loc.summary_stub.md#great_tables.loc.summary_stub) locations, or with the `summary_row_*`
options of [`tab_options()`](GT.tab_options.md#great_tables.GT.tab_options). The User Guide has more on this
in [Group-Level Summary Rows](../user-guide/summary-rows.md#group-level-summary-rows).

## Parameters

::: {.definition-list}

* `fns: dict[str, PlExpr] | dict[str, NwExpr] | dict[str, Callable[[TblData], Any]]`
  - A dictionary mapping row labels to aggregations. On any DataFrame, an aggregation can be a
    Narwhals expression that produces a single row. A Polars DataFrame also takes a Polars
    expression, a Pandas DataFrame a function that takes the group's DataFrame and returns a
    Series, and a PyArrow table a function that takes the group's table and returns a one-row
    table. Each key becomes the label of a summary row within each group.
* `fmt: SummaryFormatFn | None = None`
  - A formatting function from the `vals.fmt_*` family (e.g., [vals.fmt\_number](vals.fmt_number.md#great_tables.vals.fmt_number),
    [vals.fmt\_currency](vals.fmt_currency.md#great_tables.vals.fmt_currency)) to apply to the summary row values. If `None`, no formatting is
    applied and text values are shown as plain text: any HTML in them is escaped, as in
    unformatted body cells. To show a value as HTML, use a formatter that returns HTML.
* `columns: SelectExpr = None`
  - Not supported yet: any value other than `None` raises a `NotImplementedError`. To choose
    which columns to summarize, select them within the aggregations given to `fns=`, as in the
    examples below.
* `groups: str | list[str] | None = None`
  - The groups to target for summary row insertion, as a group ID or a list of them. A group of
    numbers, booleans or dates can also be given by its text, as in its heading (`"2022"` for
    `2022`). By default (`None`), summary rows are generated for all groups.
* `side: Literal["bottom", "top"] = "bottom"`
  - Should the summary rows be placed at the `"bottom"` (the default) or the `"top"` of each
    group?
* `missing_text: str | Text = "--"`
  - The text to be used in the summary cells of columns that the aggregation doesn't produce,
    and in place of missing results. We can optionally use the [`md()`](md.md#great_tables.md) or
    [`html()`](html.md#great_tables.md) helper functions to style the text as Markdown or to retain
    HTML elements in the text.

:::

## Returns

::: {.definition-list}

* `GT`
  - The GT object is returned. This is the same object that the method is called on so that we
    can facilitate method chaining.

:::

## Examples

Let's use a subset of the [gtcars](data.gtcars.md#great_tables.data.gtcars) dataset to create a table with group summary rows. We'll
group by manufacturer and show min and max values for horsepower and torque columns.

```{.python .cell-code}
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

*\[Rich HTML output --- view on the documentation site\]*

We can also target specific groups by using the `groups=` parameter. Here we only show
summary rows for the `"Ferrari"` group:

```{.python .cell-code}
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

*\[Rich HTML output --- view on the documentation site\]*

Narwhals expressions give the same summary rows on any DataFrame, here a pandas one:

```{.python .cell-code}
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

*\[Rich HTML output --- view on the documentation site\]*

Callable functions work with pandas DataFrames. Each function receives the subset of data
for that group:

```{.python .cell-code}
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

*\[Rich HTML output --- view on the documentation site\]*

Summary rows can be placed at the top of each group using `side="top"`:

```{.python .cell-code}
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

*\[Rich HTML output --- view on the documentation site\]*

Combining group summaries with grand summary rows and styling provides a comprehensive
summary view of the data. Use [loc.summary()](loc.summary.md#great_tables.loc.summary) to style all group summary cells:

```{.python .cell-code}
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

*\[Rich HTML output --- view on the documentation site\]*

When groups are displayed as a column in the stub (using `row_group_as_column=True`),
the summary row labels span the stub columns:

```{.python .cell-code}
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

*\[Rich HTML output --- view on the documentation site\]*
