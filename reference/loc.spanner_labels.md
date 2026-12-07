# loc.spanner_labels

Target spanner labels.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_locations.py#L422-L485)

``` python
loc.spanner_labels(ids=None)
```

Spanner labels sit above the column labels, each spanning the group of columns it names (made with [`tab_spanner()`](../reference/GT.tab_spanner.md#great_tables.GT.tab_spanner) or [`tab_spanner_delim()`](../reference/GT.tab_spanner_delim.md#great_tables.GT.tab_spanner_delim)). The [loc.spanner_labels()](../reference/loc.spanner_labels.md#great_tables.loc.spanner_labels) location targets some of them by their IDs, for use in the `locations=` argument of [`tab_style()`](../reference/GT.tab_style.md#great_tables.GT.tab_style) or of [`tab_footnote()`](../reference/GT.tab_footnote.md#great_tables.GT.tab_footnote).

The `ids=` argument takes a list of spanner IDs, where a spanner's ID is its label unless another was given with `id=` in [tab_spanner()](../reference/GT.tab_spanner.md#great_tables.GT.tab_spanner). For now, the list is required: a single string, or no `ids=` at all, raises a `NotImplementedError`, and an ID that isn't in the table raises a `ValueError`. To style every spanner along with the column labels, use [`loc.column_header()`](../reference/loc.column_header.md#great_tables.loc.column_header), and to target column labels, use [`loc.column_labels()`](../reference/loc.column_labels.md#great_tables.loc.column_labels). The User Guide has more on this in [Location Selection](../user-guide/location-selection.md#column-labels).

## Parameters

`ids: SelectExpr = None`  
The ID values for the spanner labels to target. A list of one or more ID values is required.

## Returns

`LocSpannerLabels`  
A LocSpannerLabels object, which is used for a `locations=` argument if specifying the table's spanner labels.

## Examples

Let's use a subset of the [gtcars](../reference/data.gtcars.md#great_tables.data.gtcars) dataset in a new table. We create two spanner labels through two separate calls of the [`tab_spanner()`](../reference/GT.tab_spanner.md#great_tables.GT.tab_spanner) method. In each of those, the text supplied to `label=` argument is used as the ID value (since no `id=` is given). We will style only the spanner label having the text `"performance"` by using `locations=loc.spanner_labels(ids=["performance"])` within [`tab_style()`](../reference/GT.tab_style.md#great_tables.GT.tab_style).

``` python
from great_tables import GT, style, loc
from great_tables.data import gtcars

(
    GT(gtcars[["mfr", "model", "hp", "trq", "msrp"]].head(5))
    .tab_spanner(
        label="performance",
        columns=["hp", "trq"]
    )
    .tab_spanner(
        label="make and model",
        columns=["mfr", "model"]
    )
    .tab_style(
        style=style.text(color="blue", weight="bold"),
        locations=loc.spanner_labels(ids=["performance"])
    )
    .fmt_integer(columns=["hp", "trq"])
    .fmt_currency(columns="msrp", decimals=0)
)
```

| make and model |              | performance |     | msrp      |
|----------------|--------------|-------------|-----|-----------|
| mfr            | model        | hp          | trq |           |
| Ford           | GT           | 647         | 550 | \$447,000 |
| Ferrari        | 458 Speciale | 597         | 398 | \$291,744 |
| Ferrari        | 458 Spider   | 562         | 398 | \$263,553 |
| Ferrari        | 458 Italia   | 562         | 398 | \$233,509 |
| Ferrari        | 488 GTB      | 661         | 561 | \$245,400 |
