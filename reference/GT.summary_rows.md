# GT.summary_rows()

Add group-wise summary rows to the table.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_modify_rows.py#L317-L595)

``` python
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

When a table's rows are split into groups, readers often want each group's totals or averages so they can compare the groups without adding up the rows themselves. The [summary_rows()](../reference/GT.summary_rows.md#great_tables.GT.summary_rows) method computes those values from each group's data and shows them as labeled rows within the group, set apart from the data rows by their styling.

The `fns=` argument is a dictionary of row labels and aggregations: each entry gives every group one summary row, in the order of the dictionary. For a Polars DataFrame, each aggregation is a Polars expression that reduces the group to a single row, like `pl.col("hp", "trq").max()`. For a Pandas DataFrame, it's a function that takes the group's DataFrame and returns a Series, like `lambda df: df.max(numeric_only=True)`, and for a PyArrow table, a function that returns a one-row table. Columns the aggregation doesn't produce show `missing_text=` (`"---"` by default; use `""` to leave them blank). The values are computed from the table data, so formatting applied to the body doesn't carry over: `fmt=` takes a formatter like [vals.fmt_integer](../reference/vals.fmt_integer.md#great_tables.vals.fmt_integer) or [vals.fmt_currency](../reference/vals.fmt_currency.md#great_tables.vals.fmt_currency), which formats every computed value in the rows of that call. A later call with new labels adds its rows after the ones already there, so each call can format its rows differently.

Summary rows need row groups (set with `groupname_col=` in [GT()](../reference/GT.md#great_tables.GT) or [`tab_stub()`](../reference/GT.tab_stub.md#great_tables.GT.tab_stub)); without them, the method raises a `ValueError`. The `groups=` argument limits the summaries to some groups, and `side="top"` places them above the group's data rows, just below its heading. The labels go in the stub, and a table without one gets a column for them at the left. Summaries of hidden columns aren't shown, and LaTeX output from [`as_latex()`](../reference/GT.as_latex.md#great_tables.GT.as_latex) includes the summary rows. The `columns=` argument isn't supported yet, so choose the columns inside each aggregation instead. All arguments are keyword-only, since their positions may still change.

For summaries computed over the whole table, use [`grand_summary_rows()`](../reference/GT.grand_summary_rows.md#great_tables.GT.grand_summary_rows). Summary rows can be styled with [`tab_style()`](../reference/GT.tab_style.md#great_tables.GT.tab_style) and the [`loc.summary()`](../reference/loc.summary.md#great_tables.loc.summary) and [`loc.summary_stub()`](../reference/loc.summary_stub.md#great_tables.loc.summary_stub) locations, or with the `summary_row_*` options of [`tab_options()`](../reference/GT.tab_options.md#great_tables.GT.tab_options). The User Guide has more on this in [Group-Level Summary Rows](../user-guide/summary-rows.md#group-level-summary-rows).

## Parameters

`fns: dict[str, PlExpr] | dict[str, Callable[[TblData], Any]]`  
A dictionary mapping row labels to aggregations. For a Polars DataFrame, each aggregation is a Polars expression that produces a single row. For a Pandas DataFrame, it's a function that takes the group's DataFrame and returns a Series, and for a PyArrow table, a function that takes the group's table and returns a one-row table. Each key becomes the label of a summary row within each group.

`fmt: FormatFn | None = None`  
A formatting function from the `vals.fmt_*` family (e.g., [vals.fmt_number](../reference/vals.fmt_number.md#great_tables.vals.fmt_number), [vals.fmt_currency](../reference/vals.fmt_currency.md#great_tables.vals.fmt_currency)) to apply to the summary row values. If `None`, no formatting is applied.

`columns: SelectExpr = None`  
Not supported yet: any value other than `None` raises a `NotImplementedError`. To choose which columns to summarize, select them within the aggregations given to `fns=`, as in the examples below.

`groups: list[str] | None = None`  
The groups to target for summary row insertion, as a list of group IDs. By default (`None`), summary rows are generated for all groups.

`side: Literal["bottom", "top"] = "bottom"`  
Should the summary rows be placed at the `"bottom"` (the default) or the `"top"` of each group?

`missing_text: str = "--"`  
The text to be used in the summary cells of columns that the aggregation doesn't produce.

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Examples

Let's use a subset of the [gtcars](../reference/data.gtcars.md#great_tables.data.gtcars) dataset to create a table with group summary rows. We'll group by manufacturer and show min and max values for horsepower and torque columns.

``` python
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

|               | hp    | trq   |
|---------------|-------|-------|
| Ford          |       |       |
| GT            | 647.0 | 550.0 |
| Min           | 647   | 550   |
| Max           | 647   | 550   |
| Ferrari       |       |       |
| 458 Speciale  | 597.0 | 398.0 |
| 458 Spider    | 562.0 | 398.0 |
| 458 Italia    | 562.0 | 398.0 |
| 488 GTB       | 661.0 | 561.0 |
| California    | 553.0 | 557.0 |
| GTC4Lusso     | 680.0 | 514.0 |
| FF            | 652.0 | 504.0 |
| F12Berlinetta | 731.0 | 509.0 |
| LaFerrari     | 949.0 | 664.0 |
| Min           | 553   | 398   |
| Max           | 949   | 664   |
| Acura         |       |       |
| NSX           | 573.0 | 476.0 |
| Min           | 573   | 476   |
| Max           | 573   | 476   |
| Nissan        |       |       |
| GT-R          | 545.0 | 436.0 |
| Min           | 545   | 436   |
| Max           | 545   | 436   |

We can also target specific groups by using the `groups=` parameter. Here we only show summary rows for the `"Ferrari"` group:

``` python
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

|               | hp     | trq    |
|---------------|--------|--------|
| Ford          |        |        |
| GT            | 647.0  | 550.0  |
| Ferrari       |        |        |
| 458 Speciale  | 597.0  | 398.0  |
| 458 Spider    | 562.0  | 398.0  |
| 458 Italia    | 562.0  | 398.0  |
| 488 GTB       | 661.0  | 561.0  |
| California    | 553.0  | 557.0  |
| GTC4Lusso     | 680.0  | 514.0  |
| FF            | 652.0  | 504.0  |
| F12Berlinetta | 731.0  | 509.0  |
| LaFerrari     | 949.0  | 664.0  |
| Average       | 660.78 | 500.33 |
| Acura         |        |        |
| NSX           | 573.0  | 476.0  |
| Nissan        |        |        |
| GT-R          | 545.0  | 436.0  |

Callable functions work with pandas DataFrames. Each function receives the subset of data for that group:

``` python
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

|               | hp    | trq   |
|---------------|-------|-------|
| Ford          |       |       |
| GT            | 647.0 | 550.0 |
| Min           | 647   | 550   |
| Max           | 647   | 550   |
| Ferrari       |       |       |
| 458 Speciale  | 597.0 | 398.0 |
| 458 Spider    | 562.0 | 398.0 |
| 458 Italia    | 562.0 | 398.0 |
| 488 GTB       | 661.0 | 561.0 |
| California    | 553.0 | 557.0 |
| GTC4Lusso     | 680.0 | 514.0 |
| FF            | 652.0 | 504.0 |
| F12Berlinetta | 731.0 | 509.0 |
| LaFerrari     | 949.0 | 664.0 |
| Min           | 553   | 398   |
| Max           | 949   | 664   |
| Acura         |       |       |
| NSX           | 573.0 | 476.0 |
| Min           | 573   | 476   |
| Max           | 573   | 476   |
| Nissan        |       |       |
| GT-R          | 545.0 | 436.0 |
| Min           | 545   | 436   |
| Max           | 545   | 436   |

Summary rows can be placed at the top of each group using `side="top"`:

``` python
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

|               | hp     | trq    |
|---------------|--------|--------|
| Ford          |        |        |
| Mean          | 647.00 | 550.00 |
| GT            | 647.0  | 550.0  |
| Ferrari       |        |        |
| Mean          | 660.78 | 500.33 |
| 458 Speciale  | 597.0  | 398.0  |
| 458 Spider    | 562.0  | 398.0  |
| 458 Italia    | 562.0  | 398.0  |
| 488 GTB       | 661.0  | 561.0  |
| California    | 553.0  | 557.0  |
| GTC4Lusso     | 680.0  | 514.0  |
| FF            | 652.0  | 504.0  |
| F12Berlinetta | 731.0  | 509.0  |
| LaFerrari     | 949.0  | 664.0  |
| Acura         |        |        |
| Mean          | 573.00 | 476.00 |
| NSX           | 573.0  | 476.0  |
| Nissan        |        |        |
| Mean          | 545.00 | 436.00 |
| GT-R          | 545.0  | 436.0  |

Combining group summaries with grand summary rows and styling provides a comprehensive summary view of the data. Use [loc.summary()](../reference/loc.summary.md#great_tables.loc.summary) to style all group summary cells:

``` python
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

|               | hp     | trq    |
|---------------|--------|--------|
| Ford          |        |        |
| GT            | 647.0  | 550.0  |
| Min           | 647    | 550    |
| Max           | 647    | 550    |
| Ferrari       |        |        |
| 458 Speciale  | 597.0  | 398.0  |
| 458 Spider    | 562.0  | 398.0  |
| 458 Italia    | 562.0  | 398.0  |
| 488 GTB       | 661.0  | 561.0  |
| California    | 553.0  | 557.0  |
| GTC4Lusso     | 680.0  | 514.0  |
| FF            | 652.0  | 504.0  |
| F12Berlinetta | 731.0  | 509.0  |
| LaFerrari     | 949.0  | 664.0  |
| Min           | 553    | 398    |
| Max           | 949    | 664    |
| Acura         |        |        |
| NSX           | 573.0  | 476.0  |
| Min           | 573    | 476    |
| Max           | 573    | 476    |
| Nissan        |        |        |
| GT-R          | 545.0  | 436.0  |
| Min           | 545    | 436    |
| Max           | 545    | 436    |
| Overall Mean  | 642.67 | 497.08 |

When groups are displayed as a column in the stub (using `row_group_as_column=True`), the summary row labels span the stub columns:

``` python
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

|         |               | hp    | trq   |
|---------|---------------|-------|-------|
| Ford    | GT            | 647.0 | 550.0 |
|         | Min           | 647   | 550   |
|         | Max           | 647   | 550   |
| Ferrari | 458 Speciale  | 597.0 | 398.0 |
|         | 458 Spider    | 562.0 | 398.0 |
|         | 458 Italia    | 562.0 | 398.0 |
|         | 488 GTB       | 661.0 | 561.0 |
|         | California    | 553.0 | 557.0 |
|         | GTC4Lusso     | 680.0 | 514.0 |
|         | FF            | 652.0 | 504.0 |
|         | F12Berlinetta | 731.0 | 509.0 |
|         | LaFerrari     | 949.0 | 664.0 |
|         | Min           | 553   | 398   |
|         | Max           | 949   | 664   |
| Acura   | NSX           | 573.0 | 476.0 |
|         | Min           | 573   | 476   |
|         | Max           | 573   | 476   |
| Nissan  | GT-R          | 545.0 | 436.0 |
|         | Min           | 545   | 436   |
|         | Max           | 545   | 436   |
