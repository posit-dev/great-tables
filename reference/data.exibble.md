# data.exibble

A toy example table for testing with great\_tables: exibble.

`data.exibble=_read_csv(_exibble_fname, dtype=_exibble_dtype)`

This table contains data of a few different classes, which makes it well-suited for quick
experimentation with the functions in this package. It contains only eight rows with numeric and
string columns. The last 4 rows contain missing values in the majority of this table's columns (1
missing value per column). The date, time, and datetime columns are string-based dates/times in
the familiar ISO 8601 format. The row and group columns provide for unique rownames and two groups
(grp\_a and grp\_b) for experimenting with the `rowname_col` and `groupname_col` arguments.

Its small size makes [exibble](data.exibble.md#great_tables.data.exibble) the dataset to reach for when trying out a method: there are columns
of numbers, text, dates, times, datetimes and amounts of money, so most of the `fmt_*()` methods
have a column to work on, and the whole table fits on the screen. The `row` and `group` columns are
there for trying `rowname_col=` and `groupname_col=` in [`GT()`](GT.md#great_tables.GT), and the missing
values for [`sub_missing()`](GT.sub_missing.md#great_tables.GT.sub_missing). It's also available as
[great\_tables.exibble](data.exibble.md#great_tables.data.exibble), and many of the examples in this reference use it.

Imported from `great_tables.data`, [exibble](data.exibble.md#great_tables.data.exibble) is a Pandas DataFrame (or a Polars one, if Pandas isn't
installed), and `data.pl.exibble` gives it as a Polars DataFrame, as does
[`load_dataset()`](load_dataset.md#great_tables.load_dataset) with `tbl_type="polars"`. The examples gallery makes
a table from it in [One Number and One Date, in Twelve
Locales](../examples/computing/every-locale/index.md). The [*Working with
Datasets*](../user-guide/datasets.md) page of the **User Guide** has more on getting the datasets.

## Details

This is a dataset with 8 rows and 9 columns.

* `num`: A numeric column ordered with increasingly larger values.
* `char`: A string-based column composed of names of fruits from `a` to `h`.
* `fctr`: A string column with the numbers `"one"` to `"eight"`.
* `date`, `time`, `datetime`: String-based columns with dates, times, and datetimes.
* `currency`: A numeric column that is useful for testing currency-based formatting.
* `row`: A string-based column in the format `row_X` which can be useful for testing with row labels
  in a table stub.
* `group`: A string-based column with four `"grp_a"` values and four `"grp_b"` values which can be
  useful for testing tables that contain row groups.

## Preview

Here is the dataset as an interactive table. Each column has its dtype and a profile of its values,
and the rows can be sorted, searched, and filtered by any column.

*\[Rich HTML output --- view on the documentation site\]*
