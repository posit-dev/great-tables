# GT.cols_merge_uncert()

Merge columns to a value-with-uncertainty column.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_spanners.py#L1651-L1808)

``` python
GT.cols_merge_uncert(
    col_val,
    col_uncert,
    rows=None,
    sep=" +/- ",
    autohide=True,
)
```

Measurements are often reported along with their uncertainty, like a standard error or a margin of error, and readers expect to see the two together as `12.0 ± 0.2`. When the values and the uncertainties are in separate columns, [cols_merge_uncert()](../reference/GT.cols_merge_uncert.md#great_tables.GT.cols_merge_uncert) puts them into a single column in that form, so you don't need to write a pattern for [`cols_merge()`](../reference/GT.cols_merge.md#great_tables.GT.cols_merge) or handle its missing values yourself.

The merged text goes into the `col_val=` column. With a single column in `col_uncert=`, each value is followed by the separator and its uncertainty (`"12.0 ± 0.2"`). The default `sep=` of `" +/- "` gives a plus-minus sign (`±`) with a space on each side, and any other text is used as is (so `sep=" ~ "` gives `"12.0 ~ 0.2"`). When the uncertainty isn't symmetric, give two columns as a list, with the lower uncertainty first: the values `12.0`, `0.2` and `0.1` then become `"12.0 (+0.1/−0.2)"`, and `sep=` isn't used. Formatting is kept, so use [`fmt_number()`](../reference/GT.fmt_number.md#great_tables.GT.fmt_number) or another formatting method on the columns first to control their decimals.

Missing values are handled for you: a missing uncertainty leaves just the value, and a missing value leaves the cell empty (see the section on missing values below). The uncertainty columns are hidden once merged, unless `autohide=False` is set. For a range of values or a count with a percentage, see [`cols_merge_range()`](../reference/GT.cols_merge_range.md#great_tables.GT.cols_merge_range) and [`cols_merge_n_pct()`](../reference/GT.cols_merge_n_pct.md#great_tables.GT.cols_merge_n_pct). The User Guide has more on this in [Merging Value and Uncertainty](../user-guide/merging-columns.md#merging-value-and-uncertainty).

## Parameters

`col_val: SelectExpr`  
The column that contains values for the base measurement. While column selection expressions can be used, it's recommended that a single column name be used to ensure that exactly one column is provided here.

`col_uncert: SelectExpr`  
The column or columns that contain uncertainty values. The most common case involves supplying a single column with uncertainties; these values will be combined with those in `col_val`. Less commonly, the lower and upper uncertainty bounds may be different. For that case, two columns representing the lower and upper uncertainty values away from `col_val`, respectively, should be provided as a list.

`rows: RowSelectExpr = None`  
In conjunction with `col_val`, we can specify which rows should participate in the merging process. The default is all rows. Alternatively, we can supply a row index, a list of row indices, or (for Polars DataFrames) a Polars expression such as `pl.col("x") > 0`.

`sep: str = " +/- "`  
The separator text that contains the uncertainty mark for a single uncertainty value. The default value of `" +/- "` indicates that an appropriate plus/minus mark will be used depending on the output context. The plus/minus symbol (±) is used in HTML output.

`autohide: bool = True`  
An option to automatically hide any columns specified in `col_uncert`. Any columns with their state changed to hidden will behave the same as before, they just won't be displayed in the finalized table. Defaults to `True`.

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## How Missing Values Are Handled

This method handles missing values differently from the generic [cols_merge()](../reference/GT.cols_merge.md#great_tables.GT.cols_merge):

1.  Missing values in `col_val` result in missing values for the merged column (e.g., `NA` + `0.1` = `NA`)
2.  Missing values in `col_uncert` (but not `col_val`) result in base values only for the merged column (e.g., `12.0` + `NA` = `12.0`)
3.  Missing values in both `col_val` and `col_uncert` result in missing values for the merged column (e.g., `NA` + `NA` = `NA`)

With two uncertainty columns, a missing lower or upper value leaves out that side only, so `5.0` with a missing lower and an upper of `0.2` gives `"5.0 (+0.2)"`.

## Examples

Use the [exibble](../reference/data.exibble.md#great_tables.data.exibble) dataset to create a simple, two-column table. Merge the `currency` and `num` columns together as a value with uncertainty.

``` python
from great_tables import GT, data
import polars as pl

exibble_mini = (
    data.pl.exibble
    .select("num", "currency")
    .slice(0, 7)
)

(
    GT(exibble_mini)
    .fmt_number(columns="num", decimals=3, use_seps=False)
    .cols_merge_uncert(col_val="currency", col_uncert="num")
    .cols_label(currency="value + uncert.")
)
```

| value + uncert.    |
|--------------------|
| 49.95 ± 0.111      |
| 17.95 ± 2.222      |
| 1.39 ± 33.330      |
| 65100.0 ± 444.400  |
| 1325.81 ± 5550.000 |
| 13.255             |
|                    |

When there are missing values in the uncertainty column, the merged result shows only the base value. When the base value itself is missing, the entire merged cell is empty.

``` python
df = pl.DataFrame({
    "measurement": [12.5, 8.3, 15.0, 9.7],
    "error": [0.2, None, 0.5, None],
})

(
    GT(df)
    .fmt_number(columns="error", decimals=2)
    .cols_merge_uncert(col_val="measurement", col_uncert="error")
    .cols_label(measurement="Measurement")
)
```

| Measurement |
|-------------|
| 12.5 ± 0.20 |
| 8.3         |
| 15.0 ± 0.50 |
| 9.7         |
