# GT.opt_row_striping()

Option to add or remove row striping.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_options.py#L1075-L1134)

``` python
GT.opt_row_striping(row_striping=True)
```

In a wide table with many rows, the eye can slip from one row to the next while following a row across. Striping, a light background on every second row, makes each row easier to follow. The [opt_row_striping()](../reference/GT.opt_row_striping.md#great_tables.GT.opt_row_striping) method turns striping on (or off, with `row_striping=False`).

Tables aren't striped by default. With striping on, the second, fourth and every other even-numbered body row get the stripe color, `#F4F4F4` unless the `row_striping_background_color=` option of [`tab_options()`](../reference/GT.tab_options.md#great_tables.GT.tab_options) changes it. The rows are counted through the whole table, so with row groups the striping carries on from one group to the next rather than restarting. The row labels in the stub aren't striped unless the `row_striping_include_stub=True` option is set too.

This method is a shortcut for `tab_options(row_striping_include_table_body=)`. To color particular rows instead, use [`tab_style()`](../reference/GT.tab_style.md#great_tables.GT.tab_style) with [`loc.body()`](../reference/loc.body.md#great_tables.loc.body). The User Guide has more on this in [Stripe the Rows](../user-guide/table-options.md#stripe-the-rows).

## Parameters

`row_striping: bool = True`  
A boolean that indicates whether row striping should be added or removed. Defaults to `True`.

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Examples

Using only a few columns from the [exibble](../reference/data.exibble.md#great_tables.data.exibble) dataset, let's create a table with a number of components added. Following that, we'll add row striping to every second row with the [opt_row_striping()](../reference/GT.opt_row_striping.md#great_tables.GT.opt_row_striping) method.

``` python
from great_tables import GT, exibble, md

(
    GT(
        exibble[["num", "char", "currency", "row", "group"]],
        rowname_col="row",
        groupname_col="group"
    )
    .tab_header(
        title=md("Data listing from **exibble**"),
        subtitle=md("`exibble` is a **Great Tables** dataset.")
    )
    .fmt_number(columns="num")
    .fmt_currency(columns="currency")
    .tab_source_note(source_note="This is only a subset of the dataset.")
    .opt_row_striping()
)
```

| Data listing from **exibble** |  |  |  |
|----|----|----|----|
| `exibble` is a **Great Tables** dataset. |  |  |  |
|  | num | char | currency |
| grp_a |  |  |  |
| row_1 | 0.11 | apricot | \$49.95 |
| row_2 | 2.22 | banana | \$17.95 |
| row_3 | 33.33 | coconut | \$1.39 |
| row_4 | 444.40 | durian | \$65,100.00 |
| grp_b |  |  |  |
| row_5 | 5,550.00 | None | \$1,325.81 |
| row_6 | None | fig | \$13.26 |
| row_7 | 777,000.00 | grapefruit | None |
| row_8 | 8,880,000.00 | honeydew | \$0.44 |
| This is only a subset of the dataset. |  |  |  |
