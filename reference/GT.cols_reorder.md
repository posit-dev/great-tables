# GT.cols\_reorder()

Reorder all columns in a specified order.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_spanners.py#L2126-L2257)

```python
GT.cols_reorder(columns)
```

Moving columns one or two at a time works well for small changes, but when a table's columns
need a whole new arrangement, a chain of moves gets hard to follow. The [cols\_reorder()](GT.cols_reorder.md#great_tables.GT.cols_reorder) method
takes the complete column order in a single call, so the code reads like the table it
produces.

The `columns=` list gives every column in the order it should appear, so
`cols_reorder(["e", "d", "c", "b", "a"])` reverses a table with columns `a` to `e`. Every
column must appear exactly once, hidden columns included: a missing, unknown, or repeated name
raises a `ValueError` that names the problem (like "Missing: 'c'."). The one exception is the
stub and row group columns (set with `rowname_col=` and `groupname_col=` in [GT()](GT.md#great_tables.GT)), which keep
their place and must be left out of the list.

Since the whole order has to be spelled out, iterable unpacking is a handy way to build the list
for a wide table, as the last example below shows. To change the position of just a few
columns, use [`cols_move()`](GT.cols_move.md#great_tables.GT.cols_move),
[`cols_move_to_start()`](GT.cols_move_to_start.md#great_tables.GT.cols_move_to_start), or
[`cols_move_to_end()`](GT.cols_move_to_end.md#great_tables.GT.cols_move_to_end). The User Guide has more on this in
[Moving and Relabeling
Columns](../user-guide/column-labels.md#moving-and-relabeling-columns).

## Parameters

::: {.definition-list}

* `columns: SelectExpr`
  - A list of all column names in the desired display order. This can be a list of column name
    strings or a column selection expression (e.g., Narwhals or Polars selectors). All columns
    in the table, apart from any stub and row group columns, must be included exactly once.

:::

## Returns

::: {.definition-list}

* `GT`
  - The GT object is returned. This is the same object that the method is called on so that we
    can facilitate method chaining.

:::

## Raises

::: {.definition-list}

* `ValueError`
  - If the provided columns do not match all columns in the table (e.g., missing columns,
    extra columns, or duplicates), or if they include a stub or row group column.

:::

## Examples

Let's use a subset of columns from the [exibble](data.exibble.md#great_tables.data.exibble) dataset to create a table.

```{.python .cell-code}
from great_tables import GT
from great_tables.data import exibble

exibble_mini = exibble[["num", "char", "fctr", "date", "time"]]

GT(exibble_mini)
```

*\[Rich HTML output --- view on the documentation site\]*

Now, let's reorder the columns so that `fctr` and `date` come first, followed by the remaining
columns in a custom order:

```{.python .cell-code}
(
    GT(exibble_mini)
    .cols_reorder(["fctr", "date", "time", "char", "num"])
)
```

*\[Rich HTML output --- view on the documentation site\]*

For tables with many columns, you can use Python's iterable unpacking to build the column list
programmatically. Here we use the full [exibble](data.exibble.md#great_tables.data.exibble) dataset (9 columns) and move `fctr` to the
front while pushing `num` and `char` to the end---without typing every column name in between:

```{.python .cell-code}
# Unpack the first three column names and capture all remaining ones in `rest`
# exibble.columns is: ["num", "char", "fctr", "date", "time", "datetime", "currency", "row", "group"]
num, char, fctr, *rest = exibble.columns

# Build the new order: fctr first, then all middle columns in their
# original order, and finally char and num moved to the end
(
    GT(exibble)
    .cols_reorder([fctr, *rest, char, num])
)
```

*\[Rich HTML output --- view on the documentation site\]*

This unpacking technique is especially handy for wide tables where you want to pin a few columns
to the start or end without manually listing every column in between. The `*rest` variable
automatically adapts if columns are added to or removed from the dataset, making your table code
more resilient to upstream schema changes.
