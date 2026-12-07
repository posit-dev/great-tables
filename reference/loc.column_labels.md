# loc.column_labels

Target column labels.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_locations.py#L365-L419)

``` python
loc.column_labels(columns=None)
```

The column labels sit at the top of each column, naming what's in it. The [loc.column_labels()](../reference/loc.column_labels.md#great_tables.loc.column_labels) location targets them, for use in the `locations=` argument of [`tab_style()`](../reference/GT.tab_style.md#great_tables.GT.tab_style) or of [`tab_footnote()`](../reference/GT.tab_footnote.md#great_tables.GT.tab_footnote) (a footnote on a label often explains a column's units or how its values were measured).

By default, every column label is targeted, and `columns=` picks some of them, in the same ways as in the `columns=` arguments of the formatting methods: by name, by position, or with a Polars selector (like `cs.starts_with("n")`). A name that isn't a column of the table raises a `ValueError`. The stub and row group columns have no column label, so they're skipped; the label above the stub is the stubhead, targeted with [`loc.stubhead()`](../reference/loc.stubhead.md#great_tables.loc.stubhead). The spanner labels above the column labels are targeted with [`loc.spanner_labels()`](../reference/loc.spanner_labels.md#great_tables.loc.spanner_labels), and both together with [`loc.column_header()`](../reference/loc.column_header.md#great_tables.loc.column_header). The User Guide has more on this in [Location Selection](../user-guide/location-selection.md#column-labels).

## Parameters

`columns: SelectExpr = None`  
The columns to target. Can either be a single column name or a series of column names provided in a list, as well as column positions or a Polars selector. If no columns are specified, all columns are targeted.

## Returns

`LocColumnLabels`  
A LocColumnLabels object, which is used for a `locations=` argument if specifying the table's column labels.

## Examples

Let's use a subset of the [gtcars](../reference/data.gtcars.md#great_tables.data.gtcars) dataset in a new table. We will style all three of the column labels by using `locations=loc.column_labels()` within [`tab_style()`](../reference/GT.tab_style.md#great_tables.GT.tab_style). Note that no specification of `columns=` is needed here because we want to target all columns.

``` python
from great_tables import GT, style, loc
from great_tables.data import gtcars

(
    GT(gtcars[["mfr", "model", "msrp"]].head(5))
    .tab_style(
        style=style.text(color="blue", size="large", weight="bold"),
        locations=loc.column_labels()
    )
)
```

| mfr     | model        | msrp     |
|---------|--------------|----------|
| Ford    | GT           | 447000.0 |
| Ferrari | 458 Speciale | 291744.0 |
| Ferrari | 458 Spider   | 263553.0 |
| Ferrari | 458 Italia   | 233509.0 |
| Ferrari | 488 GTB      | 245400.0 |
