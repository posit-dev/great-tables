# GT.cols_move()

Move one or more columns.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_spanners.py#L700-L801)

``` python
GT.cols_move(
    columns,
    after,
)
```

The order of columns in the input DataFrame is often set by how the data was produced, not by how a reader should take it in. A name column might end up after the measurements, or two columns that belong side by side might be far apart. You could reorder the DataFrame before making the table, but [cols_move()](../reference/GT.cols_move.md#great_tables.GT.cols_move) lets you do it as one more step in the table-building chain. It works on the table's column series only and leaves the underlying data as it is.

The method takes the columns given in `columns=` and places them directly after the column named in `after=`. All other columns keep their order. When `columns=` is a list of names, the moved columns appear in the order of that list: in a table with columns `a`, `b`, `c`, `d` and `e`, `cols_move(["d", "b"], after="a")` gives the order `a`, `d`, `b`, `c`, `e`. When `columns=` is a selector (like `cs.numeric()` from Polars), the selected columns are moved in their table order. If the `after=` column is itself among `columns=`, that column stays where it is and the others are moved after it.

Every column named in `columns=` and `after=` must exist in the table, otherwise a `ValueError` is raised. The same goes for a selector that matches no columns. Columns used as the stub or as row groups (set with `rowname_col=` and `groupname_col=` in [GT()](../reference/GT.md#great_tables.GT)) can't be moved, since their placement is fixed by the table structure. Hidden columns can be moved, and they keep their hidden state.

To move columns to the very beginning or end of the column series, use [`cols_move_to_start()`](../reference/GT.cols_move_to_start.md#great_tables.GT.cols_move_to_start) or [`cols_move_to_end()`](../reference/GT.cols_move_to_end.md#great_tables.GT.cols_move_to_end). To set the complete order in one step, use [`cols_reorder()`](../reference/GT.cols_reorder.md#great_tables.GT.cols_reorder). The User Guide has more on this in [Moving and Relabeling Columns](../user-guide/column-labels.md#moving-and-relabeling-columns).

## Parameters

`columns: SelectExpr`  
The columns to move. Can either be a single column name, a list of column names, or a column selector.

`after: str`  
The name of the column after which the `columns` should be placed. Only a single column name can be given here.

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Examples

Let's use the [countrypops](../reference/data.countrypops.md#great_tables.data.countrypops) dataset to create a table. We'll choose to position the `population` column after the `country_name` column by using the [cols_move()](../reference/GT.cols_move.md#great_tables.GT.cols_move) method.

``` python
from great_tables import GT
from great_tables.data import countrypops

countrypops_mini = countrypops.loc[countrypops["country_name"] == "Japan"][
    ["country_name", "year", "population"]
].tail(5)

(
    GT(countrypops_mini)
    .cols_move(
        columns="population",
        after="country_name"
    )
)
```

| country_name | population | year |
|--------------|------------|------|
| Japan        | 125681593  | 2021 |
| Japan        | 125124989  | 2022 |
| Japan        | 124516650  | 2023 |
| Japan        | 123975371  | 2024 |
| Japan        | 123366734  | 2025 |
