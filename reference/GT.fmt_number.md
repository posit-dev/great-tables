# GT.fmt_number()

Format numeric values.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_formats.py#L287-L517)

``` python
GT.fmt_number(
    columns=None,
    rows=None,
    decimals=2,
    n_sigfig=None,
    drop_trailing_zeros=False,
    drop_trailing_dec_mark=True,
    use_seps=True,
    accounting=False,
    scale_by=1,
    compact=False,
    pattern="{x}",
    sep_mark=",",
    dec_mark=".",
    force_sign=False,
    min_sep_threshold=1,
    locale=None,
    system="intl",
)
```

Numbers in a table are easiest to read and compare when they share a consistent presentation, and [`fmt_number()`](../reference/GT.fmt_number.md#great_tables.GT.fmt_number) is the general-purpose formatter for that task. It rounds each value to a fixed number of decimal places (two by default) and groups the digits with separators, so `1234567.891` becomes `"1,234,567.89"`, or `"1,234,567.9"` with `decimals=1`.

A number of significant figures can be used instead of decimal places through `n_sigfig=` (`0.000123456` with `n_sigfig=3` becomes `"0.000123"`), and `drop_trailing_zeros=True` removes zeros that carry no information (`12.5` with `decimals=3` stays as `"12.5"`). Large figures can be shortened with `compact=True`, which scales them and adds a suffix, so `1234567.891` becomes `"1.23M"` and `2430000000` becomes `"2.43B"`. Negative values are given a true minus sign (rather than a hyphen) or, with `accounting=True`, are wrapped in parentheses (`-1234.5` becomes `"(1,234.50)"`), and `force_sign=True` puts a plus sign on positive values (`"+1,234.50"`).

Values can be multiplied by a constant with `scale_by=` before they are formatted, which is handy for changing units, and `pattern=` decorates the result with text (`pattern="~{x}"` gives `"~1,234.50"`). The digit separator and the decimal mark can be set with `sep_mark=` and `dec_mark=`, digit grouping can be turned off with `use_seps=False` or saved for larger numbers with `min_sep_threshold=`, and `system="ind"` groups digits in the Indian numbering system (`12345678.9` becomes `"1,23,45,678.90"`). Finally, a `locale=` value applies the conventions of a language and region all at once, so that `1234567.891` is written as `"1.234.567,89"` in German (`"de"`) and as `"1'234'567.89"` in Swiss German (`"de-CH"`).

For integer-only output there is [`fmt_integer()`](../reference/GT.fmt_integer.md#great_tables.GT.fmt_integer), and the formatters for percentages, currencies, and other kinds of quantities share most of the options described here. More examples are in the [*Formatting Values*](../user-guide/formatting-values.md) section of the **User Guide**, which covers precision, signs, large numbers, and locales.

## Parameters

`columns: SelectExpr = None`  
The columns to target. Can either be a single column name or a series of column names provided in a list.

`rows: RowSelectExpr = None`  
In conjunction with `columns=`, we can specify which of their rows should undergo formatting. The default is all rows, resulting in all rows in targeted columns being formatted. Alternatively, we can supply a row index, a list of row indices, or (for Polars DataFrames) a Polars expression such as `pl.col("x") > 0`.

`decimals: int = 2`  
The `decimals` values corresponds to the exact number of decimal places to use. A value such as `2.34` can, for example, be formatted with `0` decimal places and it would result in `"2"`. With `4` decimal places, the formatted value becomes `"2.3400"`. The trailing zeros can be removed with `drop_trailing_zeros=True`. If you always need `decimals = 0`, the [`fmt_integer()`](../reference/GT.fmt_integer.md#great_tables.GT.fmt_integer) method should be considered.

`n_sigfig: int | None = None`  
An option to format numbers to *n* significant figures. By default, this is `None` and thus number values will be formatted according to the number of decimal places set via `decimals`. If opting to format according to the rules of significant figures, `n_sigfig` must be a number greater than or equal to `1`. Any values passed to the `decimals` and `drop_trailing_zeros` arguments will be ignored.

`drop_trailing_zeros: bool = False`  
A boolean value that allows for removal of trailing zeros (those redundant zeros after the decimal mark).

`drop_trailing_dec_mark: bool = True`  
A boolean value that determines whether decimal marks should always appear even if there are no decimal digits to display after formatting (e.g., `23` becomes `23.` if `False`). By default trailing decimal marks are not shown.

`use_seps: bool = True`  
The `use_seps` option allows for the use of digit group separators. The type of digit group separator is set by `sep_mark` and overridden if a locale ID is provided to `locale`. This setting is `True` by default.

`accounting: bool = False`  
Whether to use accounting style, which wraps negative numbers in parentheses instead of using a minus sign.

`scale_by: float = 1`  
All numeric values will be multiplied by the `scale_by` value before undergoing formatting. Since the `default` value is `1`, no values will be changed unless a different multiplier value is supplied.

`compact: bool = False`  
A boolean value that allows for compact formatting of numeric values. Values will be scaled and decorated with the appropriate suffixes (e.g., `1230` becomes `1.23K`, and `1230000` becomes `1.23M`). The `compact` option is `False` by default. With `system="ind"`, values are expressed in lakhs and crores instead (e.g., `1234567` becomes `12.35 Lac`).

`pattern: str = "{x}"`  
A formatting pattern that allows for decoration of the formatted value. The formatted value is represented by the `{x}` (which can be used multiple times, if needed) and all other characters will be interpreted as string literals.

`sep_mark: str = ","`  
The string to use as a separator between groups of digits. For example, using `sep_mark=","` with a value of `1000` would result in a formatted value of `"1,000"`. This argument is ignored if a `locale` is supplied (i.e., is not `None`).

`dec_mark: str = "."`  
The string to be used as the decimal mark. For example, using `dec_mark=","` with the value `0.152` would result in a formatted value of `"0,152"`). This argument is ignored if a `locale` is supplied (i.e., is not `None`).

`force_sign: bool = False`  
Should the positive sign be shown for positive values (effectively showing a sign for all values except zero)? If so, use `True` for this option. The default is `False`, where only negative numbers will display a minus sign.

`min_sep_threshold: int = 1`  
The minimum number of digits in the integer part of a number for digit grouping separators to be used. The default of `1` uses separators from 4-digit numbers onward (e.g., `1,000`), `2` starts at 5-digit numbers (`10,000`), and `3` starts at 6-digit numbers (`100,000`). When a locale is in effect (through `locale=` or a locale set in [GT()](../reference/GT.md#great_tables.GT)), the locale's own minimum grouping digits value is used instead (it's `2` for locales like `"es"` and `"pl"`).

`locale: str | None = None`  
An optional locale identifier that can be used for formatting values according the locale's rules. Examples include `"en"` for English (United States) and `"fr"` for French (France).

`system: NumberSystem = "intl"`  
The numbering system to use for digit grouping. The international numbering system (`"intl"`, the default) always separates groups of three digits (e.g., `"1,234,567"`). The Indian numbering system (`"ind"`) separates the last three digits and then groups of two, which correspond to thousands, lakhs, crores, and higher quantities (e.g., `"12,34,567"`). The separator itself is still set by `sep_mark=` (or the locale) and can be turned off with `use_seps=False`.

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Compatibility Of Formatting Function With Data Values

[`fmt_number()`](../reference/GT.fmt_number.md#great_tables.GT.fmt_number) is compatible with body cells that hold numbers (`int`, `float`, and `Decimal` values, as found in the integer, floating-point, and decimal columns of Pandas and Polars DataFrames). Any other types of body cells are ignored during formatting. This is to say that cells of incompatible data types may be targeted, but there will be no attempt to format them. Boolean values aren't taken to be numbers, so `True` and `False` are left as they are (use [`fmt_tf()`](../reference/GT.fmt_tf.md#great_tables.GT.fmt_tf) for them), as are numbers stored as strings (like `"12.5"`).

An ignored cell keeps the output of any formatter applied to it earlier, which means that a column with mixed types can be formatted by several formatters in turn. Missing values are left unformatted as well, and they can be replaced with [`sub_missing()`](../reference/GT.sub_missing.md#great_tables.GT.sub_missing).

## Adapting Output To A Specific `locale`

This formatting method can adapt outputs according to a provided `locale` value. Examples include `"en"` for English (United States) and `"fr"` for French (France). The use of a valid locale ID here means separator and decimal marks will be correct for the given locale (e.g., `1234.5` is `"1.234,50"` with `locale="de"`). Should any values be provided in `sep_mark` or `dec_mark`, they will be overridden by the locale's preferred values.

The locale also sets the minimum number of digits needed for digit grouping in place of `min_sep_threshold=`, so that `1234.5` is `"1234,50"` with `locale="es"` (while `12345.5` is `"12.345,50"`). Note that the locale doesn't change the numbering system, which is only set by `system=`.

Note that a `locale` value provided here will override any global locale setting performed in [`GT()`](../reference/GT.md#great_tables.GT)'s own `locale` argument (it is settable there as a value received by all other methods that have a `locale` argument). More on this can be found in the [*Locales*](../user-guide/formatting-values.md#locales) section of the **User Guide**.

## Examples

Let's use the [exibble](../reference/data.exibble.md#great_tables.data.exibble) dataset to create a table. With the [`fmt_number()`](../reference/GT.fmt_number.md#great_tables.GT.fmt_number) method, we'll format the `num` column to have three decimal places (with `decimals=3`) and omit the use of digit separators (with `use_seps=False`).

``` python
from great_tables import GT, exibble

(
    GT(exibble)
    .fmt_number(columns="num", decimals=3, use_seps=False)
)
```

| num | char | fctr | date | time | datetime | currency | row | group |
|----|----|----|----|----|----|----|----|----|
| 0.111 | apricot | one | 2015-01-15 | 13:35 | 2018-01-01 02:22 | 49.95 | row_1 | grp_a |
| 2.222 | banana | two | 2015-02-15 | 14:40 | 2018-02-02 14:33 | 17.95 | row_2 | grp_a |
| 33.330 | coconut | three | 2015-03-15 | 15:45 | 2018-03-03 03:44 | 1.39 | row_3 | grp_a |
| 444.400 | durian | four | 2015-04-15 | 16:50 | 2018-04-04 15:55 | 65100.0 | row_4 | grp_a |
| 5550.000 | None | five | 2015-05-15 | 17:55 | 2018-05-05 04:00 | 1325.81 | row_5 | grp_b |
| None | fig | six | 2015-06-15 | None | 2018-06-06 16:11 | 13.255 | row_6 | grp_b |
| 777000.000 | grapefruit | seven | None | 19:10 | 2018-07-07 05:22 | None | row_7 | grp_b |
| 8880000.000 | honeydew | eight | 2015-08-15 | 20:20 | None | 0.44 | row_8 | grp_b |

Large values can be grouped according to the Indian numbering system with `system="ind"`, and with `compact=True` they're expressed in lakhs and crores.

``` python
import polars as pl

values = [12345.0, 123456.0, 1234567.0, 123456789.0]
df = pl.DataFrame({"value": values, "compact": values})

(
    GT(df)
    .fmt_number(columns="value", system="ind")
    .fmt_number(columns="compact", system="ind", compact=True)
)
```

| value           | compact   |
|-----------------|-----------|
| 12,345.00       | 12,345.00 |
| 1,23,456.00     | 1.23 Lac  |
| 12,34,567.00    | 12.35 Lac |
| 12,34,56,789.00 | 12.35 Cr  |
