# GT.fmt_integer()

Format values as integers.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_formats.py#L537-L710)

``` python
GT.fmt_integer(
    columns=None,
    rows=None,
    use_seps=True,
    scale_by=1,
    accounting=False,
    compact=False,
    pattern="{x}",
    sep_mark=",",
    force_sign=False,
    min_sep_threshold=1,
    locale=None,
    system="intl",
)
```

Many quantities are counts (people, items, votes, or events) and they read best as whole numbers, without decimal places that suggest a precision the data doesn't have. The [`fmt_integer()`](../reference/GT.fmt_integer.md#great_tables.GT.fmt_integer) method rounds every targeted value to an integer and groups its digits with separators, so `1234567.891` becomes `"1,234,568"`. The rounding goes to the nearest integer and, for values exactly halfway between two integers, to the even one (`2.5` becomes `"2"` and `3.5` becomes `"4"`).

Large counts can be shortened with `compact=True`, which scales them and adds a suffix (`1234567.891` becomes `"1M"`), and the Indian numbering system can be used with `system="ind"` (`12345678` becomes `"1,23,45,678"`). Negative values are given a true minus sign or, with `accounting=True`, are wrapped in parentheses (`-1234` becomes `"(1,234)"`), and `force_sign=True` adds a plus sign to positive values.

With `scale_by=`, values are multiplied before they are rounded, and `pattern=` can add text around the result, so a value of `1234567` with `scale_by=0.001` and `pattern="{x}K"` gives `"1,235K"`. The digit separator is set with `sep_mark=`, `use_seps=False` turns digit grouping off, and `min_sep_threshold=` saves the separators for larger numbers. A `locale=` value applies the digit grouping of a language and region (e.g., `1234567` is `"1 234 567"` in French, with a narrow no-break space as the separator).

This method works like [`fmt_number()`](../reference/GT.fmt_number.md#great_tables.GT.fmt_number) with `decimals=0`, and that method can be used when trailing decimal marks or significant figures are needed. More examples are in the [*Integers*](../user-guide/formatting-values.md#integers) section of the **User Guide**.

## Parameters

`columns: SelectExpr = None`  
The columns to target. Can either be a single column name or a series of column names provided in a list.

`rows: RowSelectExpr = None`  
In conjunction with `columns=`, we can specify which of their rows should undergo formatting. The default is all rows, resulting in all rows in targeted columns being formatted. Alternatively, we can supply a row index, a list of row indices, or (for Polars DataFrames) a Polars expression such as `pl.col("x") > 0`.

`use_seps: bool = True`  
The `use_seps` option allows for the use of digit group separators. The type of digit group separator is set by `sep_mark` and overridden if a locale ID is provided to `locale`. This setting is `True` by default.

`scale_by: float = 1`  
All numeric values will be multiplied by the `scale_by` value before undergoing formatting. Since the `default` value is `1`, no values will be changed unless a different multiplier value is supplied.

`accounting: bool = False`  
Whether to use accounting style, which wraps negative numbers in parentheses instead of using a minus sign.

`compact: bool = False`  
A boolean value that allows for compact formatting of numeric values. Values will be scaled and decorated with the appropriate suffixes (e.g., `1230` becomes `1K`, and `1230000` becomes `1M`). The `compact` option is `False` by default. With `system="ind"`, values are expressed in lakhs and crores instead (e.g., `1234567` becomes `12 Lac`).

`pattern: str = "{x}"`  
A formatting pattern that allows for decoration of the formatted value. The formatted value is represented by the `{x}` (which can be used multiple times, if needed) and all other characters will be interpreted as string literals.

`sep_mark: str = ","`  
The string to use as a separator between groups of digits. For example, using `sep_mark=","` with a value of `1000` would result in a formatted value of `"1,000"`. This argument is ignored if a `locale` is supplied (i.e., is not `None`).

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

[`fmt_integer()`](../reference/GT.fmt_integer.md#great_tables.GT.fmt_integer) is compatible with body cells that hold numbers (`int`, `float`, and `Decimal` values, as found in the integer, floating-point, and decimal columns of Pandas and Polars DataFrames). Any other types of body cells are ignored during formatting. This is to say that cells of incompatible data types may be targeted, but there will be no attempt to format them. Boolean values aren't taken to be numbers, so `True` and `False` are left as they are (use [`fmt_tf()`](../reference/GT.fmt_tf.md#great_tables.GT.fmt_tf) for them), as are numbers stored as strings (like `"12"`).

An ignored cell keeps the output of any formatter applied to it earlier, which means that a column with mixed types can be formatted by several formatters in turn. Missing values are left unformatted as well, and they can be replaced with [`sub_missing()`](../reference/GT.sub_missing.md#great_tables.GT.sub_missing).

## Adapting Output To A Specific `locale`

This formatting method can adapt outputs according to a provided `locale` value. Examples include `"en"` for English (United States) and `"fr"` for French (France). The use of a valid locale ID here means separator marks will be correct for the given locale (e.g., `1234567` is `"1.234.567"` with `locale="de"`). Should any value be provided in `sep_mark`, it will be overridden by the locale's preferred value. The locale also sets the minimum number of digits needed for digit grouping in place of `min_sep_threshold=` (so `1234` stays as `"1234"` with `locale="es"`), but it doesn't change the numbering system, which is only set by `system=`.

Note that a `locale` value provided here will override any global locale setting performed in [`GT()`](../reference/GT.md#great_tables.GT)'s own `locale` argument (it is settable there as a value received by all other methods that have a `locale` argument). More on this can be found in the [*Locales*](../user-guide/formatting-values.md#locales) section of the **User Guide**.

## Examples

For this example, we'll use the [exibble](../reference/data.exibble.md#great_tables.data.exibble) dataset as the input table. With the [`fmt_integer()`](../reference/GT.fmt_integer.md#great_tables.GT.fmt_integer) method, we'll format the `num` column as integer values having no digit separators (with the `use_seps=False` option).

``` python
from great_tables import GT, exibble

(
    GT(exibble)
    .fmt_integer(columns="num", use_seps=False)
)
```

| num     | char       | fctr  | date       | time  | datetime         | currency | row   | group |
|---------|------------|-------|------------|-------|------------------|----------|-------|-------|
| 0       | apricot    | one   | 2015-01-15 | 13:35 | 2018-01-01 02:22 | 49.95    | row_1 | grp_a |
| 2       | banana     | two   | 2015-02-15 | 14:40 | 2018-02-02 14:33 | 17.95    | row_2 | grp_a |
| 33      | coconut    | three | 2015-03-15 | 15:45 | 2018-03-03 03:44 | 1.39     | row_3 | grp_a |
| 444     | durian     | four  | 2015-04-15 | 16:50 | 2018-04-04 15:55 | 65100.0  | row_4 | grp_a |
| 5550    | None       | five  | 2015-05-15 | 17:55 | 2018-05-05 04:00 | 1325.81  | row_5 | grp_b |
| None    | fig        | six   | 2015-06-15 | None  | 2018-06-06 16:11 | 13.255   | row_6 | grp_b |
| 777000  | grapefruit | seven | None       | 19:10 | 2018-07-07 05:22 | None     | row_7 | grp_b |
| 8880000 | honeydew   | eight | 2015-08-15 | 20:20 | None             | 0.44     | row_8 | grp_b |
