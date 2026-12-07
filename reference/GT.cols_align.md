# GT.cols_align()

Set the alignment of one or more columns.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_boxhead.py#L276-L360)

``` python
GT.cols_align(
    align="left",
    columns=None,
)
```

Alignment helps readers scan a column: numbers are easiest to compare when they're right-aligned, so their digits line up, while text reads best from the left. Great Tables already aligns each column by its type when the table is made (with `GT(auto_align=True)`, the default): numbers, dates, and times are right-aligned, booleans are centered, and text is left-aligned, unless every value is a number stored as text (like `"12"`), in which case the column is right-aligned too. The [`cols_align()`](../reference/GT.cols_align.md#great_tables.GT.cols_align) method changes that for the columns we choose, so `cols_align(align="center", columns="grade")` centers a column of letter grades.

The alignment applies to both the column's label and its body cells. The `align=` argument takes `"left"` (the default), `"center"`, or `"right"`, and any other value raises an error. Without `columns=`, every column is aligned, so [cols_align()](../reference/GT.cols_align.md#great_tables.GT.cols_align) with no arguments left-aligns the whole table. The stub (the row labels set with `rowname_col=` in [`GT()`](../reference/GT.md#great_tables.GT)) is always left-aligned for now. Calling [cols_align()](../reference/GT.cols_align.md#great_tables.GT.cols_align) again on a column replaces its alignment.

To line up the numbers of a column on their decimal marks, use [`cols_align_decimal()`](../reference/GT.cols_align_decimal.md#great_tables.GT.cols_align_decimal). The alignment of single cells can be set with [`style.text()`](../reference/style.text.md#great_tables.style.text)'s `align=` in [`tab_style()`](../reference/GT.tab_style.md#great_tables.GT.tab_style). The [*Column Widths and Alignment*](../user-guide/column-labels.md#column-widths-and-alignment) section of the **User Guide** has more examples.

## Parameters

`align: str = "left"`  
The alignment to apply. Must be one of `"left"`, `"center"`, or `"right"`. By default, this is `"left"`.

`columns: SelectExpr = None`  
The columns to target. Can either be a single column name or a series of column names provided in a list. If `None`, the alignment is applied to all columns.

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Examples

Let's use the [countrypops](../reference/data.countrypops.md#great_tables.data.countrypops) to create a small table. We can change the alignment of the `population` column with [cols_align()](../reference/GT.cols_align.md#great_tables.GT.cols_align). In this example, the column label and body cells of `population` will be aligned to the left.

``` python
from great_tables import GT
from great_tables.data import countrypops

countrypops_mini = countrypops.loc[countrypops["country_name"] == "San Marino"][
    ["country_name", "year", "population"]
].tail(5)

(
    GT(countrypops_mini, rowname_col="year", groupname_col="country_name")
    .cols_align(align="left", columns="population")
)
```

|            | population |
|------------|------------|
| San Marino |            |
| 2021       | 34252      |
| 2022       | 33755      |
| 2023       | 33860      |
| 2024       | 33977      |
| 2025       | 34109      |
