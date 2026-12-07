# GT.cols_hide()

Hide one or more columns.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_spanners.py#L974-L1054)

``` python
GT.cols_hide(columns)
```

A DataFrame often carries columns that a table needs but a reader doesn't: an ID used for lookups, a flag that drives conditional styling, or a raw value that's merged into another column. Dropping such columns before calling [GT()](../reference/GT.md#great_tables.GT) would make them unavailable to the table, so [cols_hide()](../reference/GT.cols_hide.md#great_tables.GT.cols_hide) keeps them in the data and leaves them out of the rendered output instead.

Hiding is a rendering directive. A hidden column doesn't appear in the HTML, LaTeX, or any other output, but it's still part of the table and can be used everywhere else: in a `rows=` expression (like `rows=pl.col("flag") == 1` in a formatting method, with `flag` hidden), in [`tab_style()`](../reference/GT.tab_style.md#great_tables.GT.tab_style) with [`from_column()`](../reference/from_column.md#great_tables.from_column), or in a [`cols_merge()`](../reference/GT.cols_merge.md#great_tables.GT.cols_merge) pattern. Hidden columns can also be moved and formatted, and those settings take effect if the column is shown again. A spanner whose columns are all hidden isn't shown either. The call can go anywhere in a method chain, and hiding a column that's already hidden does nothing.

Stub columns (set with `rowname_col=` in [GT()](../reference/GT.md#great_tables.GT)) can be hidden as well. With a hierarchical stub, hiding one level leaves the others, and hiding every stub column removes the stub. The row group column (`groupname_col=`) can't be hidden, since its values are the row group labels; trying to hide it raises a `ValueError`.

To show hidden columns again, use [`cols_unhide()`](../reference/GT.cols_unhide.md#great_tables.GT.cols_unhide). The User Guide has more on this in [Hiding Columns](../user-guide/column-labels.md#hiding-columns).

## Parameters

`columns: SelectExpr`  
The columns to hide in the output display table. Can either be a single column name, a list of column names, or a column selector. Stub columns can be hidden too, but the row group column can't.

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Examples

For this example, we'll use a portion of the [countrypops](../reference/data.countrypops.md#great_tables.data.countrypops) dataset to create a simple table. Let's hide the `year` column with the [cols_hide()](../reference/GT.cols_hide.md#great_tables.GT.cols_hide) method.

``` python
from great_tables import GT
from great_tables.data import countrypops

countrypops_mini = countrypops.loc[countrypops["country_name"] == "Benin"][
    ["country_name", "year", "population"]
].tail(5)

GT(countrypops_mini).cols_hide(columns="year")
```

| country_name | population |
|--------------|------------|
| Benin        | 13413417   |
| Benin        | 13759501   |
| Benin        | 14111034   |
| Benin        | 14462724   |
| Benin        | 14814460   |
