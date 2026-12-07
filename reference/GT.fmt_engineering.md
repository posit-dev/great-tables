# GT.fmt_engineering()

Format values to engineering notation.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_formats.py#L1140-L1372)

``` python
GT.fmt_engineering(
    columns=None,
    rows=None,
    decimals=2,
    n_sigfig=None,
    drop_trailing_zeros=False,
    drop_trailing_dec_mark=True,
    scale_by=1,
    exp_style="x10n",
    pattern="{x}",
    dec_mark=".",
    force_sign_m=False,
    force_sign_n=False,
    locale=None,
)
```

Engineering notation is a form of scientific notation in which the exponent is always a multiple of three, so that every value lines up with an SI prefix and can be read directly in units like *milli-*, *micro-*, *kilo-*, or *mega-*. The [`fmt_engineering()`](../reference/GT.fmt_engineering.md#great_tables.GT.fmt_engineering) method writes each targeted value as a mantissa (*m*, a number from `1` up to `1000`) multiplied by a power of ten (with the exponent *n*), and the exponent is shown as a superscript.

As an example, `0.0000345` is displayed as 34.50 × 10⁻⁶ (that's 34.5 micro-units) and `1234567` as 1.23 × 10⁶ (1.23 mega-units), while values that need no power of ten are shown without one (e.g., `12.5` becomes `"12.50"`). This is convenient in electronics, signal processing, and other fields where quantities are spoken of in prefixed units, and it makes values across a wide range easy to compare.

The precision of the mantissa is set with `decimals=` (two places by default) or with `n_sigfig=` (a number of significant figures), and `drop_trailing_zeros=True` removes any zeros at its end. Other notations can be chosen with `exp_style=`, such as E notation with `"E"` (giving `"1.23E06"`) or `"e1"` (giving `"1.23e6"`), or `"low-ten"` for a small *10* between the mantissa and the exponent. Plus signs can be added to positive mantissas and exponents with `force_sign_m=` and `force_sign_n=`, `scale_by=` multiplies the values before they're formatted, `pattern=` decorates the output with text, and a `locale=` value sets the decimal mark (e.g., 34,50 × 10⁻⁶ with `locale="fr"`).

To have the SI prefix written out as a symbol instead (as in `"34.50 µg"`), use [`fmt_number_si()`](../reference/GT.fmt_number_si.md#great_tables.GT.fmt_number_si), and for exponents that aren't restricted to multiples of three, use [`fmt_scientific()`](../reference/GT.fmt_scientific.md#great_tables.GT.fmt_scientific). The [*Engineering Notation*](../user-guide/more-formatting.md#engineering-notation) section of the **User Guide** has more examples.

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
Style of formatting to use for the engineering notation formatting. By default this is `"x10n"` but other options include using a single letter (e.g., `"e"`, `"E"`, etc.), a letter followed by a `"1"` to signal a minimum digit width of one, or `"low-ten"` for using a stylized `"10"` marker.

`pattern: str = "{x}"`  
A formatting pattern that allows for decoration of the formatted value. The formatted value is represented by the `{x}` (which can be used multiple times, if needed) and all other characters will be interpreted as string literals.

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

[`fmt_engineering()`](../reference/GT.fmt_engineering.md#great_tables.GT.fmt_engineering) is compatible with body cells that hold numbers (`int`, `float`, and `Decimal` values, as found in the integer, floating-point, and decimal columns of Pandas and Polars DataFrames). Any other types of body cells are ignored during formatting. This is to say that cells of incompatible data types may be targeted, but there will be no attempt to format them. Boolean values aren't taken to be numbers, so `True` and `False` are left as they are, as are numbers stored as strings (like `"3.45e-5"`).

An ignored cell keeps the output of any formatter applied to it earlier, which means that a column with mixed types can be formatted by several formatters in turn. Missing values are left unformatted as well, and they can be replaced with [`sub_missing()`](../reference/GT.sub_missing.md#great_tables.GT.sub_missing).

## Adapting Output To A Specific `locale`

This formatting method can adapt outputs according to a provided `locale` value. Examples include `"en"` for English (United States) and `"fr"` for French (France). The use of a valid locale ID here means the decimal mark will be correct for the given locale (e.g., `0.0000345` is shown as 34,50 × 10⁻⁶ with `locale="fr"`). Should a value be provided in `dec_mark` it will be overridden by the locale's preferred value. Since the mantissa is always smaller than `1000`, the locale's digit separator never appears.

Note that a `locale` value provided here will override any global locale setting performed in [`GT()`](../reference/GT.md#great_tables.GT)'s own `locale` argument (it is settable there as a value received by all other methods that have a `locale` argument). More on this can be found in the [*Locales*](../user-guide/formatting-values.md#locales) section of the **User Guide**.

## Examples

With numeric values in a table, we can perform formatting so that the targeted values are rendered in engineering notation. For example, the number `0.0000345` can be written in engineering notation as `34.50 x 10^-6`.

``` python
import polars as pl
from great_tables import GT

numbers_df = pl.DataFrame({
    "numbers": [0.0000345, 3450, 3450000]
})

GT(numbers_df).fmt_engineering()
```

| numbers      |
|--------------|
| 34.50 × 10⁻⁶ |
| 3.45 × 10³   |
| 3.45 × 10⁶   |

Notice that in each case, the exponent is a multiple of `3`.

Let's define a DataFrame that contains two columns of values (one small and one large). After creating a simple table with [GT()](../reference/GT.md#great_tables.GT), we'll call [`fmt_engineering()`](../reference/GT.fmt_engineering.md#great_tables.GT.fmt_engineering) on both columns.

``` python
small_large_df = pl.DataFrame({
    "small": [10**-i for i in range(12, 0, -1)],
    "large": [10**i for i in range(1, 13)]
})

GT(small_large_df).fmt_engineering()
```

| small          | large        |
|----------------|--------------|
| 1.00 × 10⁻¹²   | 10.00        |
| 10.00 × 10⁻¹²  | 100.00       |
| 100.00 × 10⁻¹² | 1.00 × 10³   |
| 1.00 × 10⁻⁹    | 10.00 × 10³  |
| 10.00 × 10⁻⁹   | 100.00 × 10³ |
| 100.00 × 10⁻⁹  | 1.00 × 10⁶   |
| 1.00 × 10⁻⁶    | 10.00 × 10⁶  |
| 10.00 × 10⁻⁶   | 100.00 × 10⁶ |
| 100.00 × 10⁻⁶  | 1.00 × 10⁹   |
| 1.00 × 10⁻³    | 10.00 × 10⁹  |
| 10.00 × 10⁻³   | 100.00 × 10⁹ |
| 100.00 × 10⁻³  | 1.00 × 10¹²  |

Notice that within the form of *m* x 10^*n*, the *n* values move in steps of 3 (away from 0), and *m* values can have 1-3 digits before the decimal. Further to this, any values where *n* is 0 results in a display of only *m* (the first two values in the `large` column demonstrates this).

Engineering notation expresses values so that they align to certain SI prefixes. Here is a table that compares select SI prefixes and their symbols to decimal and engineering-notation representations of the key numbers.

``` python
import polars as pl
from great_tables import GT

prefixes_df = pl.DataFrame({
    "name": [
        "peta", "tera", "giga", "mega", "kilo",
        None,
        "milli", "micro", "nano", "pico", "femto"
    ],
    "symbol": [
        "P", "T", "G", "M", "k",
        None,
        "m", "μ", "n", "p", "f"
    ],
    "decimal": [float(10**i) for i in range(15, -18, -3)],
})

prefixes_df = prefixes_df.with_columns(
    engineering=pl.col("decimal")
)

(
    GT(prefixes_df)
    .fmt_number(columns="decimal", n_sigfig=1)
    .fmt_engineering(columns="engineering")
    .sub_missing()
)
```

| name  | symbol | decimal               | engineering  |
|-------|--------|-----------------------|--------------|
| peta  | P      | 1,000,000,000,000,000 | 1.00 × 10¹⁵  |
| tera  | T      | 1,000,000,000,000     | 1.00 × 10¹²  |
| giga  | G      | 1,000,000,000         | 1.00 × 10⁹   |
| mega  | M      | 1,000,000             | 1.00 × 10⁶   |
| kilo  | k      | 1,000                 | 1.00 × 10³   |
| --     | --      | 1                     | 1.00         |
| milli | m      | 0.001                 | 1.00 × 10⁻³  |
| micro | μ      | 0.000001              | 1.00 × 10⁻⁶  |
| nano  | n      | 0.000000001           | 1.00 × 10⁻⁹  |
| pico  | p      | 0.000000000001        | 1.00 × 10⁻¹² |
| femto | f      | 0.000000000000001     | 1.00 × 10⁻¹⁵ |
