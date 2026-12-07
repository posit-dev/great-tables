# loc.summary

Target the data cells in group summary rows.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_locations.py#L880-L954)

``` python
loc.summary(
    groups=None,
    columns=None,
    rows=None,
)
```

Group summary rows, added with [`summary_rows()`](../reference/GT.summary_rows.md#great_tables.GT.summary_rows), show values computed from each group's rows (like a group's minimum or total). The [loc.summary()](../reference/loc.summary.md#great_tables.loc.summary) location targets the cells with these values, for use in the `locations=` argument of [`tab_style()`](../reference/GT.tab_style.md#great_tables.GT.tab_style) or of [`tab_footnote()`](../reference/GT.tab_footnote.md#great_tables.GT.tab_footnote).

By default, every cell of every group's summary rows is targeted. The `groups=` argument picks the groups by name, `columns=` picks columns as in [`loc.body()`](../reference/loc.body.md#great_tables.loc.body), and `rows=` picks summary rows by label (like `"Max"`) or by position within each group's summary rows (from `0`). A group or a label that doesn't match matches nothing, and on a table without group summary rows, a style here has no effect.

The labels of the summary rows are targeted with [`loc.summary_stub()`](../reference/loc.summary_stub.md#great_tables.loc.summary_stub), and the grand summary rows with [`loc.grand_summary()`](../reference/loc.grand_summary.md#great_tables.loc.grand_summary). The User Guide has more on this in [Styling the Whole Table](../user-guide/styling-the-whole-table.md#group-summary-rows).

## Parameters

`groups: list[str] | str | None = None`  
The groups to target. Can be a list of group IDs or a single group ID string. If `None`, all groups with summary rows are targeted.

`columns: SelectExpr = None`  
The columns to target. Can either be a single column name or a series of column names provided in a list. If no columns are specified, all columns are targeted.

`rows: RowLiteralSelectExpr = None`  
The rows to target, by the labels of the summary rows or by their positions (from `0`) within each group's summary rows. If no rows are specified, all summary rows are targeted.

## Returns

`LocSummary`  
A LocSummary object, which is used for a `locations=` argument if specifying the table's group summary rows.

## Examples

Let's use a subset of the [gtcars](../reference/data.gtcars.md#great_tables.data.gtcars) dataset in a new table. We will style all of the group summary cells by using `locations=loc.summary()` within [`tab_style()`](../reference/GT.tab_style.md#great_tables.GT.tab_style).

``` python
import polars as pl
from great_tables import GT, data, style, loc, vals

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
    .tab_style(
        style=[style.text(color="crimson"), style.fill(color="lightgray")],
        locations=loc.summary(),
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
