# GTI.i\_inspect()

Show readers what's in the data: its rows\' numbers, its columns\' dtypes, its size, and where its values are missing.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/gti.py#L877-L963)

```python
GTI.i_inspect(
    *,
    row_numbers=True,
    dtypes=True,
    dimensions=True,
    missing=True,
    row_start=None,
)
```

A table that's a look at data, rather than a presentation of it, has to answer what a reader
looking through a DataFrame asks first: how much of it there is (and how much is left after
a filter), what kind of values each column has, which row is which, and where values are
missing. This shows each of them, as [`GTI(preset="explorer")`](GTI.md#great_tables.GTI) does.

Row numbers are in a narrow column before the others (with the rows\' checkboxes, with
[`i_selection()`](GTI.i_selection.md#great_tables.GTI.i_selection)), pinned with the stub as the table
scrolls sideways: each row's is its place in the data, which stays with it as the rows are
sorted, filtered and paged. A DataFrame's rows are numbered from 0, as its index is (and as
Polars\' `with_row_index()` numbers them), and a DuckDB relation's or an Ibis table's from 1,
as a database's `ROW_NUMBER()` does; `row_start=` sets where they start. A dtype is under
its column's label, as a short name (as Polars prints it, for any DataFrame library):
`"i64"`, `"f64"`, `"str"`, `"bool"`, `"cat"`, `"date"`, `"datetime"`, and so on. The
dimensions are in the status line above the table: what the data is (a Polars DataFrame or
LazyFrame, a Pandas DataFrame, a PyArrow Table, a Narwhals DataFrame, a DuckDB relation or
an Ibis table), its number of rows and columns (those shown, of the stub and the data), and
how many of them are left as readers search, filter and hide columns ("Polars DataFrame · 12
of 47 rows × 6 columns"). A missing value (`None`, or NaN in a column of floats) has its
cell tinted, whatever the cell shows (as [`sub_missing()`](GT.sub_missing.md#great_tables.GT.sub_missing)
makes it). None of these are searched or exported, and they're all off by default (but in
`GTI(preset="explorer")`).

Like the other `i_` methods (but for the `i_cols_` ones), a call sets all of these: those
not given are shown.

The **User Guide** shows these in an explorer, in [*An Explorer for Looking Through
Data*](../user-guide/gti-tables.md#an-explorer-for-looking-through-data).

## Parameters

::: {.definition-list}

* `row_numbers: bool = True`
  - Whether each row has its number, in a column before the others.
* `dtypes: bool = True`
  - Whether each column's dtype is under its label.
* `dimensions: bool = True`
  - Whether what the data is, and its number of rows and columns, are in the status line
    above the table.
* `missing: bool = True`
  - Whether the cells of missing values are tinted.
* `row_start: int | None = None`
  - The first row's number: `0` or `1`. By default, it's `0` for a DataFrame (of Polars,
    Pandas or PyArrow) and `1` for a DuckDB relation or an Ibis table.

:::

## Returns

::: {.definition-list}

* `GTI`
  - The GTI object is returned.

:::

## Examples

Here's a table with every one of these: sort it, and the rows keep their numbers.

```{.python .cell-code}
from great_tables import GTI, exibble

GTI(exibble[["num", "char", "fctr", "date"]]).sub_missing().i_inspect()
```

*\[Rich HTML output --- view on the documentation site\]*

The row numbers alone, counted from 1:

```{.python .cell-code}
(
    GTI(exibble[["num", "char", "fctr"]])
    .i_inspect(dtypes=False, dimensions=False, missing=False, row_start=1)
)
```

*\[Rich HTML output --- view on the documentation site\]*
