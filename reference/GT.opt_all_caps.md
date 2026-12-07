# GT.opt_all_caps()

Option to use all caps in select table locations.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_options.py#L1427-L1610)

``` python
GT.opt_all_caps(
    all_caps=True,
    locations=None,
)
```

Small capital letters are a common way to set the labels of a table apart from its data: the column labels, row labels and group labels read as headings, while the values stay as they are. The [opt_all_caps()](../reference/GT.opt_all_caps.md#great_tables.GT.opt_all_caps) method gives the labels this look without changing their text.

The labels are shown in uppercase, at 80% of the font size and with a bolder weight; the text itself isn't changed, so the column names used to select columns stay the same. By default this applies to the column labels, the stub and the row group labels, and `locations=` picks some of them, given as the classes [`loc.column_labels`](../reference/loc.column_labels.md#great_tables.loc.column_labels), [`loc.stub`](../reference/loc.stub.md#great_tables.loc.stub) and [`loc.row_groups`](../reference/loc.row_groups.md#great_tables.loc.row_groups) (not called, so [loc.stub](../reference/loc.stub.md#great_tables.loc.stub) rather than [loc.stub()](../reference/loc.stub.md#great_tables.loc.stub)). With `all_caps=False`, the three locations go back to their regular look, whatever `locations=` says. The location names as strings (like `"stub"`) still work but are deprecated.

This method is a shortcut for setting the `*_text_transform=`, `*_font_size=` and `*_font_weight=` options of [`tab_options()`](../reference/GT.tab_options.md#great_tables.GT.tab_options) for the chosen locations. To change the case or the font of other parts of the table, use [`tab_style()`](../reference/GT.tab_style.md#great_tables.GT.tab_style) with `style.text(transform="uppercase")`. The User Guide has more on this in [Make Text ALL CAPS](../user-guide/table-options.md#make-text-all-caps).

## Parameters

`all_caps: bool = True`  
Indicates whether the text transformation to all caps should be performed (`True`, the default) or reset to default values (`False`). The reset applies to all three locations, whatever is given in `locations=`.

`locations: (     type[LocColumnLabels | LocRowGroups | LocStub]     | list[type[LocColumnLabels | LocRowGroups | LocStub]]     | str     | list[str]     | None ) = None`  
Which locations should undergo this text transformation? By default it includes all of the [loc.column_labels](../reference/loc.column_labels.md#great_tables.loc.column_labels), the [loc.stub](../reference/loc.stub.md#great_tables.loc.stub), and the [loc.row_groups](../reference/loc.row_groups.md#great_tables.loc.row_groups) locations. However, we could just choose one or two of those.

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Examples

Using select columns from the [exibble](../reference/data.exibble.md#great_tables.data.exibble) dataset, let's create a table with a number of components added. Following that, we'll ensure that all text in the column labels, the stub, and in all row groups is transformed to all caps using the [opt_all_caps()](../reference/GT.opt_all_caps.md#great_tables.GT.opt_all_caps) method.

``` python
from great_tables import GT, exibble, loc, md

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
  .opt_all_caps()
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

[opt_all_caps()](../reference/GT.opt_all_caps.md#great_tables.GT.opt_all_caps) accepts a `locations` parameter that allows us to specify which components should be transformed. For example, if we only want to ensure that all text in the stub and all row groups is converted to all caps:

``` python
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
  .opt_all_caps(locations=[loc.stub, loc.row_groups])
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
