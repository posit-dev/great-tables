# GT.sub_large_vals()

Substitute large values in the table body.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_substitution.py#L394-L514)

``` python
GT.sub_large_vals(
    columns=None,
    rows=None,
    threshold=1000000000000.0,
    large_pattern=">={x}",
    sign="+",
)
```

Some values are too large to be shown usefully in a table, such as the readings past the upper limit of an instrument, or the outliers that would widen a column and make its other values hard to compare. The [`sub_large_vals()`](../reference/GT.sub_large_vals.md#great_tables.GT.sub_large_vals) method replaces the values that are at least as large as a `threshold=` (`1e12` by default) with text that marks them as large, so that with `threshold=1000` the value `25000` becomes `"≥1000"`.

The threshold value itself is replaced too, since the comparison includes it. By default only positive values are considered, and with `sign="-"` the large negative values (those at or below `-threshold`) are replaced instead, so `-25000` becomes `"≤−1000"` with `threshold=1000`.

The `large_pattern=` argument sets the replacement text, where `{x}` stands for the threshold value (written compactly, so `100000` gives `"1e+05"` and `123456` stays as `"123456"`). The default pattern, `">={x}"`, is shown with a `≥` mark (or a `≤` mark and a minus sign with `sign="-"`), and a pattern like `"over {x}"` gives `"over 1000"`. This is a substitution, so it's applied after all of the `fmt_*()` formatters, no matter the order in which the methods are called. The [*Substituting Large Values*](../user-guide/substituting-values.md#substituting-large-values) section of the **User Guide** has more examples. For values at the other end of the scale, use [`sub_small_vals()`](../reference/GT.sub_small_vals.md#great_tables.GT.sub_small_vals).

## Parameters

`columns: SelectExpr = None`  
The columns to target. Can either be a single column name or a series of column names provided in a list.

`rows: RowSelectExpr = None`  
In conjunction with `columns=`, we can specify which of their rows should be scanned for large values. The default is all rows, resulting in all rows in all targeted columns being considered for this substitution. Alternatively, we can supply a row index, a list of row indices, or (for Polars DataFrames) a Polars expression such as `pl.col("x") > 0`.

`threshold: float = 1000000000000.0`  
The threshold value with which values should be considered large enough for replacement. Values at or above the threshold (or, with `sign="-"`, at or below the negative threshold) are replaced. A negative threshold is taken as its absolute value.

`large_pattern: str = ">={x}"`  
The pattern text to be used in place of the suitably large values in the rendered table. The `{x}` placeholder within the pattern will be replaced with the threshold value (written compactly, e.g., `1e+12` or `1000`). The default pattern, `">={x}"`, is shown with a `≥` mark (e.g., `≥1e+12`).

`sign: str = "+"`  
The sign of the numbers to be considered in the replacement. By default, we only consider positive values (`"+"`). The other option (`"-"`) can be used to consider only negative values. Note that when `sign="-"` and the default `large_pattern=">={x}"` is used, the output is shown with a `≤` mark and the negative threshold (e.g., `≤−1e+12`); in a custom pattern, `">="` is changed to `"<="`.

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Compatibility Of Substitution With Data Values

[`sub_large_vals()`](../reference/GT.sub_large_vals.md#great_tables.GT.sub_large_vals) is compatible with body cells that hold numbers (`int`, `float`, and `Decimal` values, as found in the integer, floating-point, and decimal columns of Pandas and Polars DataFrames). Any other types of body cells are left as they are, including boolean values, numbers stored as strings (like `"25000"`), and missing values. The `≥` and `≤` marks of the default pattern are written as `$\geq$` and `$\leq$` in LaTeX output, and the text of a custom pattern is escaped for the output. When more than one substitution replaces the same cell, the one called last is used.

## Examples

Let's generate a simple, single-column table that contains an assortment of values that could potentially undergo some substitution via [sub_large_vals()](../reference/GT.sub_large_vals.md#great_tables.GT.sub_large_vals).

``` python
from great_tables import GT
import polars as pl

single_vals_df = pl.DataFrame(
    {
        "i": range(1, 8),
        "numbers": [0.0, 10.0, 1e8, 1e9, 1e10, 1e11, 1e12]
    }
)

GT(single_vals_df).fmt_number(columns="numbers").sub_large_vals(threshold=1e10)
```

| i   | numbers          |
|-----|------------------|
| 1   | 0.00             |
| 2   | 10.00            |
| 3   | 100,000,000.00   |
| 4   | 1,000,000,000.00 |
| 5   | ≥1e+10           |
| 6   | ≥1e+10           |
| 7   | ≥1e+10           |

Large negative values can also be targeted with `sign="-"`. Notice that the default pattern is then shown with a `≤` mark and the negative threshold (here, `"≤−1000"`).

``` python
from great_tables import GT
import polars as pl

neg_vals_df = pl.DataFrame(
    {
        "i": range(1, 5),
        "numbers": [-10.0, -500.0, -1e6, -1e12]
    }
)

(
    GT(neg_vals_df)
    .fmt_number(columns="numbers")
    .sub_large_vals(threshold=1000, sign="-")
)
```

| i   | numbers |
|-----|---------|
| 1   | −10.00  |
| 2   | −500.00 |
| 3   | ≤−1000  |
| 4   | ≤−1000  |
