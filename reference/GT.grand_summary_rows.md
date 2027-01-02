# GT.grand\_summary\_rows()

Add grand summary rows to the table.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_modify_rows.py#L733-L920)

```python
GT.grand_summary_rows(
    *,
    fns,
    fmt=None,
    columns=None,
    side="bottom",
    missing_text="---",
)
```

Totals, averages and ranges over all of the rows are often what a reader looks for first, and
they're easiest to find at the very end (or the very start) of the table. The
[grand\_summary\_rows()](GT.grand_summary_rows.md#great_tables.GT.grand_summary_rows) method computes those values from the whole table and shows them as
labeled rows, set apart from the data rows by their styling.

The `fns=` argument is a dictionary of row labels and aggregations, and each entry gives one
grand summary row, in the order of the dictionary. On any DataFrame, an aggregation can be a
Narwhals expression that reduces the table to a single row, like `nw.col("open").max()`. A
Polars DataFrame also takes a Polars expression, like `pl.col("open").max()` or
`cs.numeric().mean()`. A Pandas DataFrame also takes a function of the DataFrame that returns a
Series, like `lambda df: df.median(numeric_only=True)`, and a PyArrow table a function that
returns a one-row table. Columns the aggregation doesn't produce, and missing results, show
`missing_text=` (`"---"` by default). Formatting applied to the body doesn't carry over, so use
`fmt=` with a formatter like [vals.fmt\_currency](vals.fmt_currency.md#great_tables.vals.fmt_currency), which formats every computed value in the
rows of that call. A later call with new labels adds more rows, with their own `fmt=` and
`side=`.

Unlike [`summary_rows()`](GT.summary_rows.md#great_tables.GT.summary_rows), grand summary rows don't need row
groups: the aggregations always use every row of the table, whatever group it's in. The rows
go after the last group, or before the first with `side="top"`. The labels go in the stub,
and a table without one gets a column for them at the left. LaTeX output from
[`as_latex()`](GT.as_latex.md#great_tables.GT.as_latex) includes the grand summary rows. The `columns=`
argument isn't supported yet, so choose the columns inside each aggregation instead. All
arguments are keyword-only, since their positions may still change.

Grand summary rows can be styled with [`tab_style()`](GT.tab_style.md#great_tables.GT.tab_style) and the
[`loc.grand_summary()`](loc.grand_summary.md#great_tables.loc.grand_summary) and
[`loc.grand_summary_stub()`](loc.grand_summary_stub.md#great_tables.loc.grand_summary_stub) locations, or with the
`grand_summary_row_*` options of [`tab_options()`](GT.tab_options.md#great_tables.GT.tab_options). The User
Guide has more on this in [Grand Summary
Rows](../user-guide/summary-rows.md#grand-summary-rows).

## Parameters

::: {.definition-list}

* `fns: dict[str, PlExpr] | dict[str, NwExpr] | dict[str, Callable[[TblData], Any]]`
  - A dictionary mapping row labels to aggregations. On any DataFrame, an aggregation can be a
    Narwhals expression that produces a single row. A Polars DataFrame also takes a Polars
    expression, a Pandas DataFrame a function that takes the DataFrame and returns a Series,
    and a PyArrow table a function that takes the table and returns a one-row table. Each key
    becomes the label of a grand summary row.
* `fmt: SummaryFormatFn | None = None`
  - A formatting function from the `vals.fmt_*` family (e.g., [vals.fmt\_number](vals.fmt_number.md#great_tables.vals.fmt_number),
    [vals.fmt\_currency](vals.fmt_currency.md#great_tables.vals.fmt_currency)) to apply to the summary row values. If `None`, no formatting is
    applied and text values are shown as plain text: any HTML in them is escaped, as in
    unformatted body cells. To show a value as HTML, use a formatter that returns HTML.
* `columns: SelectExpr = None`
  - Not supported yet: any value other than `None` raises a `NotImplementedError`. To choose
    which columns to summarize, select them within the aggregations given to `fns=`, as in the
    examples below.
* `side: Literal["bottom", "top"] = "bottom"`
  - Should the grand summary rows be placed at the `"bottom"` (the default) or the `"top"` of
    the table?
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

Let's use a subset of the [sp500](data.sp500.md#great_tables.data.sp500) dataset to create a table with grand summary rows. We'll
calculate min, max, and mean values for the numeric columns. Notice the different
approaches to selecting columns to apply the aggregations to: we can use polars selectors
or select the columns directly.

```{.python .cell-code}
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

*\[Rich HTML output --- view on the documentation site\]*

Narwhals expressions give the same rows on any DataFrame, here a pandas one:

```{.python .cell-code}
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

*\[Rich HTML output --- view on the documentation site\]*

We can also use custom callable functions to create more complex summary calculations.
Notice here that grand summary rows can be placed at the top of the table and formatted
with currency notation, by passing a formatter from the `vals.fmt_*` class of functions.

```{.python .cell-code}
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

*\[Rich HTML output --- view on the documentation site\]*
