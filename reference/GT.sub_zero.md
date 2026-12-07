# GT.sub_zero()

Substitute zero values in the table body.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_substitution.py#L130-L213)

``` python
GT.sub_zero(
    columns=None,
    rows=None,
    zero_text="nil",
)
```

In many tables a zero means that nothing was counted or measured, and a word or a symbol can say that more clearly than a column of `0.00` values does. The [`sub_zero()`](../reference/GT.sub_zero.md#great_tables.GT.sub_zero) method replaces the zero values in the targeted cells with other text, which is `"nil"` by default. Other common choices are an en dash (`"-"`), a dot, or `"none"`, and any of these can be given to `zero_text=`.

Only values that are exactly zero in the data are replaced (`0`, `0.0`, `-0.0`, and a `Decimal` zero like `Decimal("0.00")`), so a small value like `0.001` that is formatted as `"0.00"` is kept (to replace small values, use [`sub_small_vals()`](../reference/GT.sub_small_vals.md#great_tables.GT.sub_small_vals)). The text is escaped for the output, and the [`md()`](../reference/md.md#great_tables.md) and [`html()`](../reference/html.md#great_tables.md) helper functions can be used for text with formatting.

This is a substitution, so it's applied after all of the `fmt_*()` formatters, no matter the order in which the methods are called. In a column formatted with [`fmt_number()`](../reference/GT.fmt_number.md#great_tables.GT.fmt_number), the zeros are replaced and every other value is formatted. The [*Substituting Zero Values*](../user-guide/substituting-values.md#substituting-zero-values) section of the **User Guide** has more examples, and missing values can be replaced with [`sub_missing()`](../reference/GT.sub_missing.md#great_tables.GT.sub_missing).

## Parameters

`columns: SelectExpr = None`  
The columns to target. Can either be a single column name or a series of column names provided in a list.

`rows: RowSelectExpr = None`  
In conjunction with `columns=`, we can specify which of their rows should be scanned for zeros. The default is all rows, resulting in all rows in all targeted columns being considered for this substitution. Alternatively, we can supply a row index, a list of row indices, or (for Polars DataFrames) a Polars expression such as `pl.col("x") > 0`.

`zero_text: str = "nil"`  
The text to be used in place of zero values in the rendered table. We can optionally use the [`md()`](../reference/md.md#great_tables.md) or [`html()`](../reference/html.md#great_tables.md) functions to style the text as Markdown or to retain HTML elements in the text.

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Compatibility Of Substitution With Data Values

[`sub_zero()`](../reference/GT.sub_zero.md#great_tables.GT.sub_zero) is compatible with body cells that hold numbers (`int`, `float`, and `Decimal` values, as found in the integer, floating-point, and decimal columns of Pandas and Polars DataFrames). Any other types of body cells are left as they are. Boolean values aren't taken to be numbers, so `False` isn't replaced, and neither are numbers stored as strings (like `"0"`) or missing values. When more than one substitution replaces the same cell, the one called last is used.

## Examples

Let's generate a simple table that contains an assortment of values that could potentially undergo some substitution via the [sub_zero()](../reference/GT.sub_zero.md#great_tables.GT.sub_zero) method (i.e., there are two `0` values). The ordering of the [`fmt_scientific()`](../reference/GT.fmt_scientific.md#great_tables.GT.fmt_scientific) and [sub_zero()](../reference/GT.sub_zero.md#great_tables.GT.sub_zero) calls in the example below doesn't affect the final result since any `sub_*()` method won't interfere with the formatting of the table.

``` python
from great_tables import GT
import polars as pl

single_vals_df = pl.DataFrame(
    {
        "i": range(1, 8),
        "numbers": [2.75, 0, -3.2, 8, 1e-10, 0, 2.6e9]
    }
)

GT(single_vals_df).fmt_scientific(columns="numbers").sub_zero()
```

| i   | numbers      |
|-----|--------------|
| 1   | 2.75         |
| 2   | nil          |
| 3   | −3.20        |
| 4   | 8.00         |
| 5   | 1.00 × 10⁻¹⁰ |
| 6   | nil          |
| 7   | 2.60 × 10⁹   |
