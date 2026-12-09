# GT.cols\_unhide()

Unhide one or more columns.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_spanners.py#L1057-L1118)

```python
GT.cols_unhide(columns)
```

Tables are sometimes built in stages: a shared function may set up a [GT](GT.md#great_tables.GT) object with some
columns hidden, and a particular report may need one of those columns after all. Since hiding
only affects rendering, the column is still there, and [cols\_unhide()](GT.cols_unhide.md#great_tables.GT.cols_unhide) makes it visible again.

The columns given in `columns=` are shown in the output again, in their current position in the
column series. Anything set on them while they were hidden, like a format from
[`fmt_number()`](GT.fmt_number.md#great_tables.GT.fmt_number) or a move with
[`cols_move()`](GT.cols_move.md#great_tables.GT.cols_move), takes effect once they're shown. Unhiding a column
that isn't hidden does nothing. Stub columns hidden with
[`cols_hide()`](GT.cols_hide.md#great_tables.GT.cols_hide) can be unhidden too.

The User Guide has more on this in [Hiding
Columns](../user-guide/column-labels.md#hiding-columns).

## Parameters

::: {.definition-list}

* `columns: SelectExpr`
  - The columns to unhide in the output display table. Can either be a single column name, a
    list of column names, or a column selector.

:::

## Returns

::: {.definition-list}

* `GT`
  - The GT object is returned. This is the same object that the method is called on so that we
    can facilitate method chaining.

:::

## Examples

For this example, we'll use a portion of the [countrypops](data.countrypops.md#great_tables.data.countrypops) dataset to create a simple table.
We'll hide the `year` column using [cols\_hide()](GT.cols_hide.md#great_tables.GT.cols_hide) and then unhide it with [cols\_unhide()](GT.cols_unhide.md#great_tables.GT.cols_unhide),
ensuring that the `year` column remains visible in the table.

```{.python .cell-code}
from great_tables import GT
from great_tables.data import countrypops

countrypops_mini = countrypops.loc[countrypops["country_name"] == "Benin"][
    ["country_name", "year", "population"]
].tail(5)

GT(countrypops_mini).cols_hide(columns="year").cols_unhide(columns="year")
```

*\[Rich HTML output --- view on the documentation site\]*
