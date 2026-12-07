# loc.grand_summary_stub

Target the grand summary stub.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_locations.py#L722-L789)

``` python
loc.grand_summary_stub(rows=None)
```

Grand summary rows, added with [`grand_summary_rows()`](../reference/GT.grand_summary_rows.md#great_tables.GT.grand_summary_rows), summarize the whole table, and each has a label in the stub (like `"Total"`). The [loc.grand_summary_stub()](../reference/loc.grand_summary_stub.md#great_tables.loc.grand_summary_stub) location targets these labels, for use in the `locations=` argument of [`tab_style()`](../reference/GT.tab_style.md#great_tables.GT.tab_style) or of [`tab_footnote()`](../reference/GT.tab_footnote.md#great_tables.GT.tab_footnote).

By default, every grand summary row's label is targeted, and `rows=` picks some of them by label or by position (from `0`). Positions count the rows at the top of the table (`side="top"`) first, then those at the bottom. A label that doesn't match matches nothing, and on a table without grand summary rows, a style here has no effect.

The values in the grand summary rows are targeted with [`loc.grand_summary()`](../reference/loc.grand_summary.md#great_tables.loc.grand_summary), and the labels of the group summary rows with [`loc.summary_stub()`](../reference/loc.summary_stub.md#great_tables.loc.summary_stub). The User Guide has more on this in [Styling the Whole Table](../user-guide/styling-the-whole-table.md#grand-summary-rows).

## Parameters

`rows: RowLiteralSelectExpr = None`  
The rows to target within the grand summary stub. Can either be a single row name or a series of row names provided in a list. If no rows are specified, all grand summary rows are targeted. Note that if rows are targeted by index, top and bottom grand summary rows are indexed as one combined list starting with the top rows.

## Returns

`LocGrandSummaryStub`  
A LocGrandSummaryStub object, which is used for a `locations=` argument if specifying the table's grand summary rows' labels.

## Examples

Let's use a subset of the [gtcars](../reference/data.gtcars.md#great_tables.data.gtcars) dataset in a new table. We will style the entire table grand summary stub (the row labels) by using `locations=loc.grand_summary_stub()` within [`tab_style()`](../reference/GT.tab_style.md#great_tables.GT.tab_style).

``` python
from great_tables import GT, style, loc, vals
from great_tables.data import gtcars

(
    GT(
        gtcars[["mfr", "model", "hp", "trq", "mpg_c"]].head(6),
        rowname_col="model",
    )
    .fmt_integer(columns=["hp", "trq", "mpg_c"])
    .grand_summary_rows(
        fns={
            "Min": lambda df: df.min(numeric_only=True),
            "Max": lambda x: x.max(numeric_only=True),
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
| GT           | Ford    | 647 | 550 | 11    |
| 458 Speciale | Ferrari | 597 | 398 | 13    |
| 458 Spider   | Ferrari | 562 | 398 | 13    |
| 458 Italia   | Ferrari | 562 | 398 | 13    |
| 488 GTB      | Ferrari | 661 | 561 | 15    |
| California   | Ferrari | 553 | 557 | 16    |
