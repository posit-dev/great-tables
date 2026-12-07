# loc.row_groups

Target row groups.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_locations.py#L580-L644)

``` python
loc.row_groups(rows=None)
```

In a table with row groups (made with `groupname_col=` in [GT()](../reference/GT.md#great_tables.GT) or with [`tab_stub()`](../reference/GT.tab_stub.md#great_tables.GT.tab_stub)), each group's rows are introduced by a label that spans the table. The [loc.row_groups()](../reference/loc.row_groups.md#great_tables.loc.row_groups) location targets these group labels, for use in the `locations=` argument of [`tab_style()`](../reference/GT.tab_style.md#great_tables.GT.tab_style) or of [`tab_footnote()`](../reference/GT.tab_footnote.md#great_tables.GT.tab_footnote).

By default, every group label is targeted, and `rows=` picks some of them: by group name, or by the rows of the data, in which case the groups that those rows belong to are targeted. So `rows=1` targets the group of the data's second row, and `rows=pl.col("group") == "b"` targets group `"b"`. A name that isn't a group matches nothing, and on a table without row groups, a style here has no effect.

The rows within the groups are targeted with [`loc.stub()`](../reference/loc.stub.md#great_tables.loc.stub) and [`loc.body()`](../reference/loc.body.md#great_tables.loc.body), and a group's summary rows with [`loc.summary()`](../reference/loc.summary.md#great_tables.loc.summary). The User Guide has more on this in [Groups by Name and Position](../user-guide/location-selection.md#groups-by-name-and-position).

## Parameters

`rows: RowSelectExpr = None`  
The row groups to target. Can either be a single group name or a series of group names provided in a list, as well as row indices or a Polars expression (the groups that the selected rows belong to are targeted). If no groups are specified, all are targeted.

## Returns

`LocRowGroups`  
A LocRowGroups object, which is used for a `locations=` argument if specifying the table's row groups.

## Examples

Let's use a subset of the [gtcars](../reference/data.gtcars.md#great_tables.data.gtcars) dataset in a new table. We will style all of the cells comprising the row group labels by using `locations=loc.row_groups()` within [`tab_style()`](../reference/GT.tab_style.md#great_tables.GT.tab_style).

``` python
from great_tables import GT, style, loc
from great_tables.data import gtcars

(
    GT(
        gtcars[["mfr", "model", "hp", "trq", "msrp"]].head(5),
        rowname_col="model",
        groupname_col="mfr"
    )
    .tab_stubhead(label="car")
    .tab_style(
        style=[
            style.text(color="crimson", weight="bold"),
            style.fill(color="lightgray")
        ],
        locations=loc.row_groups()
    )
    .fmt_integer(columns=["hp", "trq"])
    .fmt_currency(columns="msrp", decimals=0)
)
```

| car          | hp  | trq | msrp      |
|--------------|-----|-----|-----------|
| Ford         |     |     |           |
| GT           | 647 | 550 | \$447,000 |
| Ferrari      |     |     |           |
| 458 Speciale | 597 | 398 | \$291,744 |
| 458 Spider   | 562 | 398 | \$263,553 |
| 458 Italia   | 562 | 398 | \$233,509 |
| 488 GTB      | 661 | 561 | \$245,400 |
