# GT.grand_summary_rows()

Add grand summary rows to the table.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_modify_rows.py#L570-L709)

``` python
GT.grand_summary_rows(
    *,
    fns,
    fmt=None,
    columns=None,
    side="bottom",
    missing_text="---",
)
```

Add grand summary rows by using the table data and any suitable aggregation functions. With grand summary rows, all of the available data in the gt table is incorporated (regardless of whether some of the data are part of row groups). Multiple grand summary rows can be added via expressions given to fns. You can selectively format the values in the resulting grand summary cells by use of formatting expressions from the `vals.fmt_*` class of functions.

Note that currently all arguments are keyword-only, since the final positions may change.

## Parameters

`fns: dict[str, PlExpr] | dict[str, Callable[[TblData], Any]]`  
A dictionary mapping row labels to aggregation expressions. Can be either Polars expressions or callable functions that take the entire DataFrame and return aggregated results. Each key becomes the label for a grand summary row.

`fmt: FormatFn | None = None`  
A formatting function from the `vals.fmt_*` family (e.g., [vals.fmt_number](../reference/vals.fmt_number.md#great_tables.vals.fmt_number), [vals.fmt_currency](../reference/vals.fmt_currency.md#great_tables.vals.fmt_currency)) to apply to the summary row values. If `None`, no formatting is applied.

`columns: SelectExpr = None`  
Currently, this function does not support selection by columns. If you would like to choose which columns to summarize, you can select columns within the functions given to `fns=`. See examples below for more explicit cases.

`side: Literal["bottom", "top"] = "bottom"`  
Should the grand summary rows be placed at the `"bottom"` (the default) or the `"top"` of the table?

`missing_text: str = "--"`  
The text to be used in summary cells with no data outputs.

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Examples

Let's use a subset of the [sp500](../reference/data.sp500.md#great_tables.data.sp500) dataset to create a table with grand summary rows. We'll calculate min, max, and mean values for the numeric columns. Notice the different approaches to selecting columns to apply the aggregations to: we can use polars selectors or select the columns directly.

``` python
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

|            | open       | high       | low        | close      |
|------------|------------|------------|------------|------------|
| 2025-12-31 | 6898.8198  | 6901.4199  | 6844.5498  | 6845.5     |
| 2025-12-30 | 6900.4399  | 6913.25    | 6893.4702  | 6896.2402  |
| 2025-12-29 | 6903.6001  | 6920.21    | 6888.7598  | 6905.7402  |
| 2025-12-26 | 6936.02    | 6945.77    | 6921.6001  | 6929.9399  |
| 2025-12-24 | 6904.9102  | 6937.3198  | 6904.9102  | 6932.0498  |
| 2025-12-23 | 6872.4102  | 6910.8799  | 6868.8101  | 6909.79    |
| 2025-12-22 | 6865.21    | 6882.0298  | 6855.7402  | 6878.4902  |
| Minimum    | \$6,865.21 | \$6,882.03 | \$6,844.55 | \$6,845.50 |
| Maximum    | \$6,936.02 | \$6,945.77 | \$6,921.60 | \$6,932.05 |
| Average    | \$6,897.34 | \$6,915.84 | \$6,882.55 | \$6,899.68 |

We can also use custom callable functions to create more complex summary calculations. Notice here that grand summary rows can be placed at the top of the table and formatted with currency notation, by passing a formatter from the `vals.fmt_*` class of functions.

``` python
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

|              | mfr     | hp  | trq | mpg_c |
|--------------|---------|-----|-----|-------|
| Min          | ---     | 553 | 398 | 11    |
| Max          | ---     | 661 | 561 | 16    |
| Median       | ---     | 580 | 474 | 13    |
| GT           | Ford    | 647 | 550 | 11    |
| 458 Speciale | Ferrari | 597 | 398 | 13    |
| 458 Spider   | Ferrari | 562 | 398 | 13    |
| 458 Italia   | Ferrari | 562 | 398 | 13    |
| 488 GTB      | Ferrari | 661 | 561 | 15    |
| California   | Ferrari | 553 | 557 | 16    |
