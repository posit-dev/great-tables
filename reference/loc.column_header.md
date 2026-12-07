# loc.column_header

Target column spanners and column labels.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_locations.py#L306-L362)

``` python
loc.column_header()
```

The column header is the part of the table above the body that holds the column labels and, above them, any spanner labels. The [loc.column_header()](../reference/loc.column_header.md#great_tables.loc.column_header) location targets all of these at once, for use in the `locations=` argument of [`tab_style()`](../reference/GT.tab_style.md#great_tables.GT.tab_style), so that the whole column header can be given one look.

The stubhead, beside the column labels, isn't part of it, and is targeted with [`loc.stubhead()`](../reference/loc.stubhead.md#great_tables.loc.stubhead). To target only some of the labels, use [`loc.column_labels()`](../reference/loc.column_labels.md#great_tables.loc.column_labels) or [`loc.spanner_labels()`](../reference/loc.spanner_labels.md#great_tables.loc.spanner_labels), which also work with [`tab_footnote()`](../reference/GT.tab_footnote.md#great_tables.GT.tab_footnote) (a footnote mark needs a particular label to go on). The User Guide has more on this in [Location Selection](../user-guide/location-selection.md).

## Returns

`LocColumnHeader`  
A LocColumnHeader object, which is used for a `locations=` argument if specifying the column header of the table.

## Examples

Let's use a subset of the [gtcars](../reference/data.gtcars.md#great_tables.data.gtcars) dataset in a new table. We create spanner labels through use of the [`tab_spanner()`](../reference/GT.tab_spanner.md#great_tables.GT.tab_spanner) method; this gives us a column header with a mix of column labels and spanner labels. We will style the entire column header at once by using `locations=loc.column_header()` within [`tab_style()`](../reference/GT.tab_style.md#great_tables.GT.tab_style).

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
        style=[
            style.text(color="white", weight="bold"),
            style.fill(color="steelblue")
        ],
        locations=loc.column_header()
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
