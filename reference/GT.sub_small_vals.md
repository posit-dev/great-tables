# GT.sub_small_vals()

Substitute small values in the table body.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_substitution.py#L268-L391)

``` python
GT.sub_small_vals(
    columns=None,
    rows=None,
    threshold=0.01,
    small_pattern=None,
    sign="+",
)
```

When values are rounded for display, a very small value can end up looking like a zero, as when `0.0003` is formatted with two decimal places to give `"0.00"`. It's often better to say that the value is small but not zero, and the convention for this (seen in tables of p-values, for instance) is to write `"<0.01"` or `"<0.001"`. The [`sub_small_vals()`](../reference/GT.sub_small_vals.md#great_tables.GT.sub_small_vals) method replaces the values that are smaller than a `threshold=` (`0.01` by default) with such text, so `0.0003` becomes `"<0.01"`.

Only values strictly between zero and the threshold are replaced, which means that neither zero nor the threshold value itself is replaced (`0.01` is kept with the default threshold). To replace zeros, use [`sub_zero()`](../reference/GT.sub_zero.md#great_tables.GT.sub_zero). By default only positive values are considered, and with `sign="-"` the small negative values (those between `-threshold` and zero) are replaced instead, giving `">-0.01"` for `-0.005`.

The `small_pattern=` argument sets the replacement text, where `{x}` stands for the threshold value (written compactly, so `0.0001` gives `"1e-04"`). The default pattern is `"<{x}"` for positive values and `">-{x}"` for negative values, and a pattern like `"tiny (<{x})"` gives `"tiny (<0.01)"`. This is a substitution, so it's applied after all of the `fmt_*()` formatters, no matter the order in which the methods are called. The [*Substituting Small Values*](../user-guide/substituting-values.md#substituting-small-values) section of the **User Guide** has more examples. For values at the other end of the scale, use [`sub_large_vals()`](../reference/GT.sub_large_vals.md#great_tables.GT.sub_large_vals).

## Parameters

`columns: SelectExpr = None`  
The columns to target. Can either be a single column name or a series of column names provided in a list.

`rows: RowSelectExpr = None`  
In conjunction with `columns=`, we can specify which of their rows should be scanned for small values. The default is all rows, resulting in all rows in all targeted columns being considered for this substitution. Alternatively, we can supply a row index, a list of row indices, or (for Polars DataFrames) a Polars expression such as `pl.col("x") > 0`.

`threshold: float = 0.01`  
The threshold value with which values should be considered small enough for replacement. Values strictly between zero and the threshold (or, with `sign="-"`, between the negative threshold and zero) are replaced. A negative threshold is taken as its absolute value.

`small_pattern: str | None = None`  
The pattern text to be used in place of the suitably small values in the rendered table. The `{x}` placeholder within the pattern will be replaced with the threshold value (written compactly, e.g., `0.01` or `1e-04`). If not provided, the default is `"<{x}"` for positive values and `">-{x}"` for negative values.

`sign: str = "+"`  
The sign of the numbers to be considered in the replacement. By default, we only consider positive values (`"+"`). The other option (`"-"`) can be used to consider only negative values.

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Compatibility Of Substitution With Data Values

[`sub_small_vals()`](../reference/GT.sub_small_vals.md#great_tables.GT.sub_small_vals) is compatible with body cells that hold numbers (`int`, `float`, and `Decimal` values, as found in the integer, floating-point, and decimal columns of Pandas and Polars DataFrames). Any other types of body cells are left as they are, including boolean values, numbers stored as strings (like `"0.001"`), and missing values. The pattern text is escaped for the output, so the `<` of the default pattern is shown as it's written in both HTML and LaTeX output. When more than one substitution replaces the same cell, the one called last is used.

## Examples

Let's generate a simple, single-column table that contains an assortment of values that could potentially undergo some substitution via [sub_small_vals()](../reference/GT.sub_small_vals.md#great_tables.GT.sub_small_vals).

``` python
from great_tables import GT
import polars as pl

single_vals_df = pl.DataFrame(
    {
        "i": range(1, 8),
        "numbers": [0.0001, 0.001, 0.01, 0.1, 1.0, 10.0, 100.0]
    }
)

GT(single_vals_df).fmt_number(columns="numbers").sub_small_vals()
```

| i   | numbers |
|-----|---------|
| 1   | \<0.01  |
| 2   | \<0.01  |
| 3   | 0.01    |
| 4   | 0.10    |
| 5   | 1.00    |
| 6   | 10.00   |
| 7   | 100.00  |

We can also target small negative values by setting `sign="-"` and use a custom `small_pattern` to provide alternative replacement text.

``` python
from great_tables import GT
import polars as pl

neg_vals_df = pl.DataFrame(
    {
        "i": range(1, 6),
        "numbers": [-0.0001, -0.005, -0.05, -1.0, -100.0]
    }
)

(
    GT(neg_vals_df)
    .fmt_number(columns="numbers")
    .sub_small_vals(sign="-", threshold=0.01, small_pattern="~0")
)
```

| i   | numbers |
|-----|---------|
| 1   | ~0      |
| 2   | ~0      |
| 3   | −0.05   |
| 4   | −1.00   |
| 5   | −100.00 |
