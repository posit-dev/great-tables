# GT.fmt_scientific()

Format values to scientific notation.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_formats.py#L844-L1025)

``` python
GT.fmt_scientific(
    columns=None,
    rows=None,
    decimals=2,
    n_sigfig=None,
    drop_trailing_zeros=False,
    drop_trailing_dec_mark=True,
    scale_by=1,
    exp_style="x10n",
    pattern="{x}",
    sep_mark=",",
    dec_mark=".",
    force_sign_m=False,
    force_sign_n=False,
    locale=None,
)
```

Very large and very small numbers are hard to read when written out in full, and their magnitudes are hard to compare when a column has many digits and leading zeros. Scientific notation solves this by writing each number as a mantissa (*m*, a number from `1` up to `10`) multiplied by a power of ten (with the exponent *n*), and the [`fmt_scientific()`](../reference/GT.fmt_scientific.md#great_tables.GT.fmt_scientific) method formats values in this way.

By default, the mantissa has two decimal places and the exponent is shown as a superscript, so `2500000000` is displayed as 2.50 × 10⁹ and `0.00000012` as 1.20 × 10⁻⁷. Values with an exponent of zero don't need the power of ten and are shown without it (e.g., `5.5` becomes `"5.50"`).

The precision of the mantissa can be set with `decimals=` or with `n_sigfig=` (a number of significant figures), and `drop_trailing_zeros=True` removes any zeros at its end. The notation itself can be changed with `exp_style=`, which takes a letter for E notation (`"E"` gives `"1.20E−07"` and `"e1"`, with a minimum exponent width of one digit, gives `"1.20e−7"`) or `"low-ten"` for a small *10* between the mantissa and the exponent. Plus signs can be added to positive mantissas with `force_sign_m=True` and to positive exponents with `force_sign_n=True` (giving 2.50 × 10⁺⁹), and `scale_by=` multiplies the values before they're formatted.

The output can also be decorated with text through `pattern=`, and a `locale=` value sets the decimal mark of the mantissa (e.g., 2,50 × 10⁹ with `locale="de"`). Scientific notation is common in the physical and life sciences, in engineering, and anywhere that measurements span many orders of magnitude.

If the exponents should be multiples of three (to match prefixes like *kilo-* and *milli-*), use [`fmt_engineering()`](../reference/GT.fmt_engineering.md#great_tables.GT.fmt_engineering) instead. The [*Scientific Notation*](../user-guide/formatting-values.md#scientific-notation) section of the **User Guide** has more examples.

## Parameters

`columns: SelectExpr = None`  
The columns to target. Can either be a single column name or a series of column names provided in a list.

`rows: RowSelectExpr = None`  
In conjunction with `columns=`, we can specify which of their rows should undergo formatting. The default is all rows, resulting in all rows in targeted columns being formatted. Alternatively, we can supply a row index, a list of row indices, or (for Polars DataFrames) a Polars expression such as `pl.col("x") > 0`.

`decimals: int = 2`  
The `decimals` values corresponds to the exact number of decimal places to use. A value such as `2.34` can, for example, be formatted with `0` decimal places and it would result in `"2"`. With `4` decimal places, the formatted value becomes `"2.3400"`. The trailing zeros can be removed with `drop_trailing_zeros=True`.

`n_sigfig: int | None = None`  
An option to format numbers to *n* significant figures. By default, this is `None` and thus number values will be formatted according to the number of decimal places set via `decimals`. If opting to format according to the rules of significant figures, `n_sigfig` must be a number greater than or equal to `1`. Any values passed to the `decimals` and `drop_trailing_zeros` arguments will be ignored.

`drop_trailing_zeros: bool = False`  
A boolean value that allows for removal of trailing zeros (those redundant zeros after the decimal mark).

`drop_trailing_dec_mark: bool = True`  
A boolean value that determines whether decimal marks should always appear even if there are no decimal digits to display after formatting (e.g., `23` becomes `23.` if `False`). By default trailing decimal marks are not shown.

`scale_by: float = 1`  
All numeric values will be multiplied by the `scale_by` value before undergoing formatting. Since the `default` value is `1`, no values will be changed unless a different multiplier value is supplied.

`exp_style: str = "x10n"`  
Style of formatting to use for the scientific notation formatting. By default this is `"x10n"` but other options include using a single letter (e.g., `"e"`, `"E"`, etc.), a letter followed by a `"1"` to signal a minimum digit width of one, or `"low-ten"` for using a stylized `"10"` marker.

`pattern: str = "{x}"`  
A formatting pattern that allows for decoration of the formatted value. The formatted value is represented by the `{x}` (which can be used multiple times, if needed) and all other characters will be interpreted as string literals.

`sep_mark: str = ","`  
The string to use as a separator between groups of digits. The mantissa is always smaller than `10`, so it has no digit groups and this argument has no effect. It's accepted for consistency with the other number-formatting methods.

`dec_mark: str = "."`  
The string to be used as the decimal mark. For example, using `dec_mark=","` with the value `0.152` would result in a formatted value of `"0,152"`). This argument is ignored if a `locale` is supplied (i.e., is not `None`).

`force_sign_m: bool = False`  
Should the plus sign be shown for positive values of the mantissa (first component)? This would effectively show a sign for all values except zero on the first numeric component of the notation. If so, use `True` (the default for this is `False`), where only negative numbers will display a sign.

`force_sign_n: bool = False`  
Should the plus sign be shown for positive values of the exponent (second component)? This would effectively show a sign for all values except zero on the second numeric component of the notation. If so, use `True` (the default for this is `False`), where only negative numbers will display a sign.

`locale: str | None = None`  
An optional locale identifier that can be used for formatting values according the locale's rules. Examples include `"en"` for English (United States) and `"fr"` for French (France).

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Compatibility Of Formatting Function With Data Values

[`fmt_scientific()`](../reference/GT.fmt_scientific.md#great_tables.GT.fmt_scientific) is compatible with body cells that hold numbers (`int`, `float`, and `Decimal` values, as found in the integer, floating-point, and decimal columns of Pandas and Polars DataFrames). Any other types of body cells are ignored during formatting. This is to say that cells of incompatible data types may be targeted, but there will be no attempt to format them. Boolean values aren't taken to be numbers, so `True` and `False` are left as they are, as are numbers stored as strings (like `"2.5e9"`).

An ignored cell keeps the output of any formatter applied to it earlier, which means that a column with mixed types can be formatted by several formatters in turn. Missing values are left unformatted as well, and they can be replaced with [`sub_missing()`](../reference/GT.sub_missing.md#great_tables.GT.sub_missing).

## Adapting Output To A Specific `locale`

This formatting method can adapt outputs according to a provided `locale` value. Examples include `"en"` for English (United States) and `"fr"` for French (France). The use of a valid locale ID here means the decimal mark will be correct for the given locale (e.g., `0.00000012` is shown as 1,20 × 10⁻⁷ with `locale="fr"`). Should a value be provided in `dec_mark` it will be overridden by the locale's preferred value. Since the mantissa is always smaller than `10`, the locale's digit separator never appears.

Note that a `locale` value provided here will override any global locale setting performed in [`GT()`](../reference/GT.md#great_tables.GT)'s own `locale` argument (it is settable there as a value received by all other methods that have a `locale` argument). More on this can be found in the [*Locales*](../user-guide/formatting-values.md#locales) section of the **User Guide**.

## Examples

For this example, we'll use the [exibble](../reference/data.exibble.md#great_tables.data.exibble) dataset as the input table. With the [`fmt_scientific()`](../reference/GT.fmt_scientific.md#great_tables.GT.fmt_scientific) method, we'll format the `num` column to contain values in scientific formatting.

``` python
from great_tables import GT, exibble

(
    GT(exibble)
    .fmt_scientific(columns="num")
)
```

| num | char | fctr | date | time | datetime | currency | row | group |
|----|----|----|----|----|----|----|----|----|
| 1.11 × 10⁻¹ | apricot | one | 2015-01-15 | 13:35 | 2018-01-01 02:22 | 49.95 | row_1 | grp_a |
| 2.22 | banana | two | 2015-02-15 | 14:40 | 2018-02-02 14:33 | 17.95 | row_2 | grp_a |
| 3.33 × 10¹ | coconut | three | 2015-03-15 | 15:45 | 2018-03-03 03:44 | 1.39 | row_3 | grp_a |
| 4.44 × 10² | durian | four | 2015-04-15 | 16:50 | 2018-04-04 15:55 | 65100.0 | row_4 | grp_a |
| 5.55 × 10³ | None | five | 2015-05-15 | 17:55 | 2018-05-05 04:00 | 1325.81 | row_5 | grp_b |
| None | fig | six | 2015-06-15 | None | 2018-06-06 16:11 | 13.255 | row_6 | grp_b |
| 7.77 × 10⁵ | grapefruit | seven | None | 19:10 | 2018-07-07 05:22 | None | row_7 | grp_b |
| 8.88 × 10⁶ | honeydew | eight | 2015-08-15 | 20:20 | None | 0.44 | row_8 | grp_b |
