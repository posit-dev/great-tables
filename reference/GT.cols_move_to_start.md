# GT.cols\_move\_to\_start()

Move one or more columns to the start.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_spanners.py#L852-L955)

```python
GT.cols_move_to_start(
    columns=None,
    *,
    by_spanners_id=None,
)
```

The leftmost columns of a table are the ones a reader sees first, so they usually hold whatever
identifies a row: a name, a date, or a code. When those columns aren't at the front of the
input DataFrame, [cols\_move\_to\_start()](GT.cols_move_to_start.md#great_tables.GT.cols_move_to_start) brings them there without having to spell out the order
of every other column.

The columns given in `columns=` are placed at the start of the column series and all other
columns follow in their existing order. A list of names sets the order of the moved columns:
in a table with columns `a`, `b`, `c`, `d` and `e`, `cols_move_to_start(["d", "b"])` gives the
order `d`, `b`, `a`, `c`, `e`. A selector moves the matching columns in their table order
instead.

Every named column must exist in the table, otherwise a `ValueError` is raised. The same goes
for a selector that matches no columns. Stub and row group columns (set with `rowname_col=` and
`groupname_col=` in [GT()](GT.md#great_tables.GT)) can't be moved, but there's no need to: the stub is always drawn at
the left of the table, before the first column.

The counterpart for the other side of the table is
[`cols_move_to_end()`](GT.cols_move_to_end.md#great_tables.GT.cols_move_to_end). To place columns after a specific
column, use [`cols_move()`](GT.cols_move.md#great_tables.GT.cols_move), and to set the complete order in one
step, use [`cols_reorder()`](GT.cols_reorder.md#great_tables.GT.cols_reorder). The User Guide has more on this in
[Moving and Relabeling
Columns](../user-guide/column-labels.md#moving-and-relabeling-columns).

## Parameters

::: {.definition-list}

* `columns: SelectExpr = None`
  - The columns to move to the start. Can either be a single column name, a list of column
    names, or a column selector. A column that's listed more than once is moved once.
* `by_spanners_id: str | list[str] | None = None`
  - A spanner ID or a list of spanner IDs to move to the start.
    Spanners are selected by ID, not by label. The current column order
    within each spanner is preserved, and multiple spanners are moved
    in the order given. Cannot be combined with `columns=`.
    Selections that overlap or would split an enclosing spanner are
    not supported; move the enclosing spanner instead.

:::

## Returns

::: {.definition-list}

* `GT`
  - The GT object is returned. This is the same object that the method is called on so that we
    can facilitate method chaining.

:::

## Examples

For this example, we'll use a portion of the [countrypops](data.countrypops.md#great_tables.data.countrypops) dataset to create a simple table.
Let's move the `year` column, which is the middle column, to the start of the column series with
the [cols\_move\_to\_start()](GT.cols_move_to_start.md#great_tables.GT.cols_move_to_start) method.

```{.python .cell-code}
from great_tables import GT
from great_tables.data import countrypops

countrypops_mini = countrypops.loc[countrypops["country_name"] == "Fiji"][
    ["country_name", "year", "population"]
].tail(5)

GT(countrypops_mini).cols_move_to_start(columns="year")
```

*\[Rich HTML output --- view on the documentation site\]*

We can also move multiple columns at a time. With the same [countrypops](data.countrypops.md#great_tables.data.countrypops)-based table
(`countrypops_mini`), let's move both the `year` and `population` columns to the start of the
column series.

```{.python .cell-code}
GT(countrypops_mini).cols_move_to_start(columns=["year", "population"])
```

*\[Rich HTML output --- view on the documentation site\]*
