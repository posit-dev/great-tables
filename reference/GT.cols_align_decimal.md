# GT.cols_align_decimal()

Align all numeric values in a column along the decimal mark.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_boxhead.py#L363-L459)

``` python
GT.cols_align_decimal(
    columns=None,
    dec_mark=".",
    locale=None,
)
```

When the values of a column have different numbers of decimal places (as with `drop_trailing_zeros=True`, or with numbers that have a different precision), right-aligning them doesn't line up their digits: `1.2` and `-33.52` end at the same place, so their decimal marks don't. The [`cols_align_decimal()`](../reference/GT.cols_align_decimal.md#great_tables.GT.cols_align_decimal) method lines the values up on their decimal marks, which makes them much easier to scan and compare.

It does this by padding the formatted values with figure spaces (spaces as wide as a digit) on both sides of the decimal mark, and by right-aligning the columns. A value without a decimal mark gets a space in its place, and suffixes like `%` or a closing parenthesis are taken into account. The padding is added after all formatting, so the method works with values formatted by any of the `fmt_*()` methods, and in LaTeX output the padding is written with `\hphantom{}`. Only columns that are numeric in the data are aligned (by default, all of them), and any other targeted columns are left as they are. Missing values aren't padded.

The decimal mark is `"."` by default, and `dec_mark=` sets another one, such as `","` for values formatted with `dec_mark=","`. A `locale=` (or the table's locale, set in [`GT()`](../reference/GT.md#great_tables.GT)) takes precedence and supplies the locale's decimal mark, so the alignment matches values formatted for that locale. Since figure spaces are only as wide as the digits of fonts with tabular (fixed-width) numbers, the alignment is exact with those fonts. To set a column's alignment to left, center, or right instead, use [`cols_align()`](../reference/GT.cols_align.md#great_tables.GT.cols_align). The [*Column Widths and Alignment*](../user-guide/column-labels.md#column-widths-and-alignment) section of the **User Guide** covers column alignment more generally.

## Parameters

`columns: SelectExpr = None`  
The columns to target. Can either be a single column name or a series of column names provided in a list. If `None`, all numeric columns are targeted.

`dec_mark: str = "."`  
The character used as the decimal mark in the formatted values. This is ignored if a `locale` is supplied.

`locale: str | None = None`  
An optional locale identifier that can be used to obtain the decimal mark. If not set, the locale set in `GT(locale=...)`, if any, is used.

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Examples

Let's put some numbers with different numbers of decimal places in a table, format them with [`fmt_number()`](../reference/GT.fmt_number.md#great_tables.GT.fmt_number) and align them on the decimal mark.

``` python
import polars as pl
from great_tables import GT

df = pl.DataFrame({"num": [1.2, -33.52, 9023.2, -283.527, None, 0.401, 41.0]})

(
    GT(df)
    .fmt_number(columns="num", decimals=3, drop_trailing_zeros=True)
    .cols_align_decimal()
)
```

| num       |
|-----------|
|     1.2   |
|   −33.52  |
| 9,023.2   |
|  −283.527 |
| None      |
|     0.401 |
|    41     |
