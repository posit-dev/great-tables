# loc.stubhead

Target the stubhead.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_locations.py#L249-L298)

``` python
loc.stubhead()
```

The stubhead is the cell above the stub, beside the column labels, where a label for the row labels can go (set with [`tab_stubhead()`](../reference/GT.tab_stubhead.md#great_tables.GT.tab_stubhead)). The [loc.stubhead()](../reference/loc.stubhead.md#great_tables.loc.stubhead) location targets it, for use in the `locations=` argument of [`tab_style()`](../reference/GT.tab_style.md#great_tables.GT.tab_style) or of [`tab_footnote()`](../reference/GT.tab_footnote.md#great_tables.GT.tab_footnote).

The stubhead exists only in a table with a stub (made with `rowname_col=` in [GT()](../reference/GT.md#great_tables.GT) or with [`tab_stub()`](../reference/GT.tab_stub.md#great_tables.GT.tab_stub)), so on a table without one, a style here has no effect. The row labels below it are targeted with [`loc.stub()`](../reference/loc.stub.md#great_tables.loc.stub), and the column labels beside it with [`loc.column_labels()`](../reference/loc.column_labels.md#great_tables.loc.column_labels). The User Guide has more on this in [Location Selection](../user-guide/location-selection.md).

## Returns

`LocStubhead`  
A LocStubhead object, which is used for a `locations=` argument if specifying the stubhead of the table.

## Examples

Let's use a subset of the [gtcars](../reference/data.gtcars.md#great_tables.data.gtcars) dataset in a new table. This table contains a stub (produced by setting `rowname_col="model"` in the initial [GT()](../reference/GT.md#great_tables.GT) call). The stubhead is given a label by way of the [`tab_stubhead()`](../reference/GT.tab_stubhead.md#great_tables.GT.tab_stubhead) method and this label can be styled by using `locations=loc.stubhead()` within [`tab_style()`](../reference/GT.tab_style.md#great_tables.GT.tab_style).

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
        style=style.text(color="red", weight="bold"),
        locations=loc.stubhead()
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
