# GT.cols_merge_n_pct()

Merge two columns to combine counts and percentages.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_spanners.py#L1968-L2116)

``` python
GT.cols_merge_n_pct(
    col_n,
    col_pct,
    rows=None,
    autohide=True,
)
```

Summary tables often report a count together with the share of the total that it represents, as in `15 (37.5%)`. When the counts and the fractions are in separate columns, [cols_merge_n_pct()](../reference/GT.cols_merge_n_pct.md#great_tables.GT.cols_merge_n_pct) merges them into one in that form, so you don't need to write a pattern for [`cols_merge()`](../reference/GT.cols_merge.md#great_tables.GT.cols_merge) or handle its special cases yourself.

The merged text goes into the `col_n=` column, with the `col_pct=` value after it in parentheses. This method doesn't format the percentages itself: format `col_pct=` with [`fmt_percent()`](../reference/GT.fmt_percent.md#great_tables.GT.fmt_percent) first, which turns a fraction of `0.375` into `"37.5%"` (without it, the result is `"15 (0.375)"`). A count of zero is shown as `"0"`, without a percentage, a missing percentage leaves just the count, and a missing count leaves the cell empty. The values themselves aren't checked, so it's up to you that they agree.

The `col_pct=` column is hidden once merged, unless `autohide=False` is set. For a value with its uncertainty or a range of values, see [`cols_merge_uncert()`](../reference/GT.cols_merge_uncert.md#great_tables.GT.cols_merge_uncert) and [`cols_merge_range()`](../reference/GT.cols_merge_range.md#great_tables.GT.cols_merge_range). The User Guide has more on this in [Merging Count and Percentage](../user-guide/merging-columns.md#merging-count-and-percentage).

## Parameters

`col_n: SelectExpr`  
The column that contains values for the count component. While column selection expressions can be used, it's recommended that a single column name be used to ensure that exactly one column is provided here.

`col_pct: SelectExpr`  
The column that contains values for the percentage component. While column selection expressions can be used, it's recommended that a single column name be used to ensure that exactly one column is provided here. This column should be formatted such that percentages are displayed (e.g., with [`fmt_percent()`](../reference/GT.fmt_percent.md#great_tables.GT.fmt_percent)).

`rows: RowSelectExpr = None`  
In conjunction with `col_n`, we can specify which rows should participate in the merging process. The default is all rows. Alternatively, we can supply a row index, a list of row indices, or (for Polars DataFrames) a Polars expression such as `pl.col("x") > 0`.

`autohide: bool = True`  
An option to automatically hide the column specified as `col_pct`. Any columns with their state changed to hidden will behave the same as before, they just won't be displayed in the finalized table. Defaults to `True`.

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## How Missing Values And Zeros Are Handled

This method handles missing values and zero counts in a special way:

1.  Missing values in `col_n` result in missing values for the merged column (e.g., `NA` + `10.2%` = `NA`)
2.  Missing values in `col_pct` (but not `col_n`) result in base values only for the merged column (e.g., `13` + `NA` = `13`)
3.  Missing values in both `col_n` and `col_pct` result in missing values for the merged column (e.g., `NA` + `NA` = `NA`)
4.  If a zero (`0`) value is in `col_n` then the formatted output will be `"0"` (i.e., no percentage will be shown)

It is the responsibility of the user to ensure that values are correct in both the `col_n` and `col_pct` columns (this function neither generates nor recalculates values in either). Formatting of each column can be done independently in separate [`fmt_number()`](../reference/GT.fmt_number.md#great_tables.GT.fmt_number) and [`fmt_percent()`](../reference/GT.fmt_percent.md#great_tables.GT.fmt_percent) calls.

## Examples

Create a simple table with counts and percentages, then merge them.

``` python
from great_tables import GT
import polars as pl

df = pl.DataFrame({
    "category": ["A", "B", "C"],
    "n": [10, 20, 30],
    "pct": [0.167, 0.333, 0.500],
})

(
    GT(df)
    .fmt_percent(columns="pct")
    .cols_merge_n_pct(col_n="n", col_pct="pct")
    .cols_label(n="Count (%)")
)
```

| category | Count (%)   |
|----------|-------------|
| A        | 10 (16.70%) |
| B        | 20 (33.30%) |
| C        | 30 (50.00%) |

Zero values in the count column suppress the percentage display. Missing values in the percentage column result in just the count being shown, and missing counts produce empty cells.

``` python
df = pl.DataFrame({
    "item": ["Alpha", "Beta", "Gamma", "Delta"],
    "count": [15, 0, 8, None],
    "frac": [0.375, 0.0, None, 0.125],
})

(
    GT(df)
    .fmt_percent(columns="frac", decimals=1)
    .cols_merge_n_pct(col_n="count", col_pct="frac")
    .cols_label(count="N (%)")
)
```

| item  | N (%)      |
|-------|------------|
| Alpha | 15 (37.5%) |
| Beta  | 0          |
| Gamma | 8          |
| Delta |            |
