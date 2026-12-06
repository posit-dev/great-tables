# GT.cols_hide()

Hide one or more columns.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_spanners.py#L889-L964)

``` python
GT.cols_hide(columns)
```

The [cols_hide()](../reference/GT.cols_hide.md#great_tables.GT.cols_hide) method allows us to hide one or more columns from appearing in the final output table. While it's possible and often desirable to omit columns from the input table data before introduction to the [GT()](../reference/GT.md#great_tables.GT) class, there can be cases where the data in certain columns is useful (as a column reference during formatting of other columns) but the final display of those columns is not necessary.

## Parameters

`columns: SelectExpr`  
The columns to hide in the output display table. Can either be a single column name or a series of column names provided in a list. Stub columns (set with `rowname_col=`) can be hidden too: hiding one level of a hierarchical stub leaves the others, and hiding every stub column removes the stub. The row group column (`groupname_col=`) can't be hidden.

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

## Details

The hiding of columns is internally a rendering directive, so, all columns that are 'hidden' are still accessible and useful in any expression provided to a `rows` argument. Furthermore, the [cols_hide()](../reference/GT.cols_hide.md#great_tables.GT.cols_hide) method (as with many of the methods available in **Great Tables**) can be placed anywhere in a chain of calls (acting as a promise to hide columns when the timing is right). However there's perhaps greater readability when placing this call closer to the end of such a chain. The [cols_hide()](../reference/GT.cols_hide.md#great_tables.GT.cols_hide) method quietly changes the visible state of a column and doesn't yield warnings when changing the state of already-invisible columns.
