# GT.cols_label_with()

Relabel one or more columns using a function.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_boxhead.py#L163-L253)

``` python
GT.cols_label_with(
    columns=None,
    fn=None,
)
```

The [cols_label_with()](../reference/GT.cols_label_with.md#great_tables.GT.cols_label_with) function allows for modification of column labels through a supplied function. By default, the function will be invoked on all column labels but this can be limited to a subset via the `columns` parameter. The function gets each column's current label, which is the column name unless an earlier [`cols_label()`](../reference/GT.cols_label.md#great_tables.GT.cols_label) call changed it.

## Parameters

`columns: SelectExpr = None`  
The columns to target. Can either be a single column name or a series of column names provided in a list.

`fn: Callable[[str], str | BaseText] | None = None`  
A function that accepts a column label as input and returns a new label as output. It can return a string or a label made with the [`md()`](../reference/md.md#great_tables.md) or [`html()`](../reference/html.md#great_tables.md) helper functions.

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Notes

GT always selects columns using their name in the underlying data. This means that a column's label is purely for final presentation.

Only plain-text labels are passed to `fn`. Labels made with [md()](../reference/md.md#great_tables.md) or [html()](../reference/html.md#great_tables.md), or that use units notation, are left as they are.

## Examples

Let's use a subset of the [sp500](../reference/data.sp500.md#great_tables.data.sp500) dataset to create a table.

``` python
from great_tables import GT, md
from great_tables.data import sp500

gt_tbl = GT(sp500.head())
gt_tbl
```

| date       | open      | high      | low       | close     | volume       | adj_close |
|------------|-----------|-----------|-----------|-----------|--------------|-----------|
| 2025-12-31 | 6898.8198 | 6901.4199 | 6844.5498 | 6845.5    | 3261830000.0 | 6845.5    |
| 2025-12-30 | 6900.4399 | 6913.25   | 6893.4702 | 6896.2402 | 3309930000.0 | 6896.2402 |
| 2025-12-29 | 6903.6001 | 6920.21   | 6888.7598 | 6905.7402 | 3541750000.0 | 6905.7402 |
| 2025-12-26 | 6936.02   | 6945.77   | 6921.6001 | 6929.9399 | 2586550000.0 | 6929.9399 |
| 2025-12-24 | 6904.9102 | 6937.3198 | 6904.9102 | 6932.0498 | 1798270000.0 | 6932.0498 |

We can pass `str.upper` to the `fn` parameter to convert all column labels to uppercase.

``` python
gt_tbl.cols_label_with(fn=str.upper)
```

| DATE       | OPEN      | HIGH      | LOW       | CLOSE     | VOLUME       | ADJ_CLOSE |
|------------|-----------|-----------|-----------|-----------|--------------|-----------|
| 2025-12-31 | 6898.8198 | 6901.4199 | 6844.5498 | 6845.5    | 3261830000.0 | 6845.5    |
| 2025-12-30 | 6900.4399 | 6913.25   | 6893.4702 | 6896.2402 | 3309930000.0 | 6896.2402 |
| 2025-12-29 | 6903.6001 | 6920.21   | 6888.7598 | 6905.7402 | 3541750000.0 | 6905.7402 |
| 2025-12-26 | 6936.02   | 6945.77   | 6921.6001 | 6929.9399 | 2586550000.0 | 6929.9399 |
| 2025-12-24 | 6904.9102 | 6937.3198 | 6904.9102 | 6932.0498 | 1798270000.0 | 6932.0498 |

One useful use case is using [`md()`](../reference/md.md#great_tables.md), provided by **Great Tables**, to format column labels. For example, the following code demonstrates how to make the `date` and `adj_close` column labels bold using Markdown syntax.

``` python
gt_tbl.cols_label_with(["date", "adj_close"], lambda x: md(f"**{x}**"))
```

| **date**   | open      | high      | low       | close     | volume       | **adj_close** |
|------------|-----------|-----------|-----------|-----------|--------------|---------------|
| 2025-12-31 | 6898.8198 | 6901.4199 | 6844.5498 | 6845.5    | 3261830000.0 | 6845.5        |
| 2025-12-30 | 6900.4399 | 6913.25   | 6893.4702 | 6896.2402 | 3309930000.0 | 6896.2402     |
| 2025-12-29 | 6903.6001 | 6920.21   | 6888.7598 | 6905.7402 | 3541750000.0 | 6905.7402     |
| 2025-12-26 | 6936.02   | 6945.77   | 6921.6001 | 6929.9399 | 2586550000.0 | 6929.9399     |
| 2025-12-24 | 6904.9102 | 6937.3198 | 6904.9102 | 6932.0498 | 1798270000.0 | 6932.0498     |
