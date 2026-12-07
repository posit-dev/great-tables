# GT.cols_move_to_end()

Move one or more columns to the end.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_spanners.py#L889-L971)

``` python
GT.cols_move_to_end(columns)
```

Some columns are best read last: totals, notes, or supporting values that only make sense once the main figures have been seen. When such columns sit early in the input DataFrame, [cols_move_to_end()](../reference/GT.cols_move_to_end.md#great_tables.GT.cols_move_to_end) sends them to the right side of the table without having to spell out the order of every other column.

The columns given in `columns=` are placed at the end of the column series, after all other columns, which keep their existing order. A list of names sets the order of the moved columns: in a table with columns `a`, `b`, `c`, `d` and `e`, `cols_move_to_end(["b", "a"])` gives the order `c`, `d`, `e`, `b`, `a`. A selector moves the matching columns in their table order instead.

Every named column must exist in the table, otherwise a `ValueError` is raised. The same goes for a selector that matches no columns. Stub and row group columns (set with `rowname_col=` and `groupname_col=` in [GT()](../reference/GT.md#great_tables.GT)) can't be moved, since their placement is fixed by the table structure.

The counterpart for the other side of the table is [`cols_move_to_start()`](../reference/GT.cols_move_to_start.md#great_tables.GT.cols_move_to_start). To place columns after a specific column, use [`cols_move()`](../reference/GT.cols_move.md#great_tables.GT.cols_move), and to set the complete order in one step, use [`cols_reorder()`](../reference/GT.cols_reorder.md#great_tables.GT.cols_reorder). The User Guide has more on this in [Moving and Relabeling Columns](../user-guide/column-labels.md#moving-and-relabeling-columns).

## Parameters

`columns: SelectExpr`  
The columns to move to the end. Can either be a single column name, a list of column names, or a column selector.

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Examples

For this example, we'll use a portion of the [countrypops](../reference/data.countrypops.md#great_tables.data.countrypops) dataset to create a simple table. Let's move the `year` column, which is the middle column, to the end of the column series with the [cols_move_to_end()](../reference/GT.cols_move_to_end.md#great_tables.GT.cols_move_to_end) method.

``` python
from great_tables import GT
from great_tables.data import countrypops

countrypops_mini = countrypops.loc[countrypops["country_name"] == "Benin"][
    ["country_name", "year", "population"]
].tail(5)

GT(countrypops_mini).cols_move_to_end(columns="year")
```

| country_name | population | year |
|--------------|------------|------|
| Benin        | 13413417   | 2021 |
| Benin        | 13759501   | 2022 |
| Benin        | 14111034   | 2023 |
| Benin        | 14462724   | 2024 |
| Benin        | 14814460   | 2025 |

We can also move multiple columns at a time. With the same [countrypops](../reference/data.countrypops.md#great_tables.data.countrypops)-based table (`countrypops_mini`), let's move both the `year` and `country_name` columns to the end of the column series.

``` python
GT(countrypops_mini).cols_move_to_end(columns=["year", "country_name"])
```

| population | year | country_name |
|------------|------|--------------|
| 13413417   | 2021 | Benin        |
| 13759501   | 2022 | Benin        |
| 14111034   | 2023 | Benin        |
| 14462724   | 2024 | Benin        |
| 14814460   | 2025 | Benin        |
