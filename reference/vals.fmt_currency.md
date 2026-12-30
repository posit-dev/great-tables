# vals.fmt\_currency()

Format values as currencies.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_formats_vals.py#L1246-L1419)

```python
vals.fmt_currency(
    x,
    currency=None,
    use_subunits=True,
    decimals=None,
    drop_trailing_dec_mark=True,
    accounting=False,
    use_seps=True,
    min_sep_threshold=1,
    scale_by=1,
    compact=False,
    pattern="{x}",
    sep_mark=",",
    dec_mark=".",
    force_sign=False,
    placement="left",
    incl_space=False,
    locale=None,
    system="intl",
)
```

An amount of money quoted in text, like a total in a title, needs its currency's symbol and its
number of decimal places. The [vals.fmt\_currency()](vals.fmt_currency.md#great_tables.vals.fmt_currency) function formats numbers as amounts of a
currency and gives them back as strings, so that `vals.fmt_currency(12.5)` is `["$12.50"]`.

With numeric values, we can perform currency-based formatting with the [vals.fmt\_currency()](vals.fmt_currency.md#great_tables.vals.fmt_currency)
function. This supports both automatic formatting with a three-letter currency code. We have
fine control over the conversion from numeric values to currency values, where we could take
advantage of the following options:

* the currency: providing a currency code or common currency name will procure the correct
  currency symbol and number of currency subunits
* currency symbol placement: the currency symbol can be placed before or after the values
* decimals/subunits: choice of the number of decimal places, and a choice of the decimal symbol,
  and an option on whether to include or exclude the currency subunits (the decimal portion)
* digit grouping separators: options to enable/disable digit separators and provide a choice of
  separator symbol, with the grouping of either the international or the Indian numbering system
* scaling: we can choose to scale targeted values by a multiplier value
* pattern: option to use a text pattern for decoration of the formatted currency values
* locale-based formatting: providing a locale ID will result in currency formatting specific to
  the chosen locale; it will also retrieve the locale's currency if none is explicitly given

Like the other `vals.fmt_*()` functions, [vals.fmt\_currency()](vals.fmt_currency.md#great_tables.vals.fmt_currency) takes a single value, a list of
values, or a Pandas or Polars Series, and returns a list of strings, one for each value. Given a
Polars expression, it returns an expression that formats the values (as in
`df.with_columns(vals.fmt_currency(pl.col("x")))`). The strings are HTML (for symbols other than
`$`, written as character references (as `"&#8364;"` for `€`)), so they go into a table's title
or notes as [`html()`](html.md#great_tables.md) text.

The [`fmt_currency()`](GT.fmt_currency.md#great_tables.GT.fmt_currency) method formats the cells of a table's
columns in the same way, and says more about the options. Given as `fmt=` to
[`summary_rows()`](GT.summary_rows.md#great_tables.GT.summary_rows) or
[`grand_summary_rows()`](GT.grand_summary_rows.md#great_tables.GT.grand_summary_rows), [vals.fmt\_currency](vals.fmt_currency.md#great_tables.vals.fmt_currency) formats the
values of summary rows. The User Guide has more on this in [Formatting Values Outside a
Table](../user-guide/formatting-values.md#formatting-values-outside-a-table).

## Parameters

::: {.definition-list}

* `x: X`
  - A list of values to be formatted.
* `currency: str | None = None`
  - The currency to use for the numeric value. This input can be supplied as a 3-letter currency
    code (e.g., `"USD"` for U.S. Dollars, `"EUR"` for the Euro currency).
* `use_subunits: bool = True`
  - An option for whether the subunits portion of a currency value should be displayed. For
    example, with an input value of `273.81`, the default formatting will produce `"$273.81"`.
    Removing the subunits (with `use_subunits = False`) will give us `"$273"`.
* `decimals: int | None = None`
  - The `decimals` values corresponds to the exact number of decimal places to use. This value
    is optional as a currency has an intrinsic number of decimal places (i.e., the subunits).
    A value such as `2.34` can, for example, be formatted with `0` decimal places and if the
    currency used is `"USD"` it would result in `"$2"`. With `4` decimal places, the formatted
    value becomes `"$2.3400"`.
* `drop_trailing_dec_mark: bool = True`
  - A boolean value that determines whether decimal marks should always appear even if there are
    no decimal digits to display after formatting (e.g., `23` becomes `23.` if `False`). By
    default trailing decimal marks are not shown.
* `accounting: bool = False`
  - An option to use accounting style for values. Normally, negative values will be shown with a
    minus sign but using accounting style will instead put any negative values in parentheses.
* `use_seps: bool = True`
  - The `use_seps` option allows for the use of digit group separators. The type of digit group
    separator is set by `sep_mark` and overridden if a locale ID is provided to `locale`. This
    setting is `True` by default.
* `min_sep_threshold: int = 1`
  - The minimum number of digits in the integer part of a number for digit grouping
    separators to be used. The default of `1` uses separators from 4-digit numbers onward
    (e.g., `1,000`), `2` starts at 5-digit numbers (`10,000`), and `3` starts at 6-digit
    numbers (`100,000`). When a `locale=` value is provided, the locale's own minimum grouping
    digits value is used instead (it's `2` for locales like `"es"` and `"pl"`).
* `scale_by: ScaleBy = 1`
  - All numeric values will be multiplied by the `scale_by` value before undergoing formatting.
    Since the `default` value is `1`, no values will be changed unless a different multiplier
    value is supplied.
* `compact: bool = False`
  - Whether to use compact formatting. This is a boolean value that, when set to `True`, will
    format large numbers in a more compact form (e.g., `1,000,000` becomes `1M`). This is
    `False` by default. With `system="ind"`, values are expressed in lakhs and crores instead
    (e.g., `1234567` becomes `12.35 Lac`).
* `pattern: str = "{x}"`
  - A formatting pattern that allows for decoration of the formatted value. The formatted value
    is represented by the `{x}` (which can be used multiple times, if needed) and all other
    characters will be interpreted as string literals.
* `sep_mark: str = ","`
  - The string to use as a separator between groups of digits. For example, using `sep_mark=","`
    with a value of `1000` would result in a formatted value of `"1,000"`. This argument is
    ignored if a `locale` is supplied (i.e., is not `None`).
* `dec_mark: str = "."`
  - The string to be used as the decimal mark. For example, using `dec_mark=","` with the value
    `0.152` would result in a formatted value of `"0,152"`). This argument is ignored if a
    `locale` is supplied (i.e., is not `None`).
* `force_sign: bool = False`
  - Should the positive sign be shown for positive values (effectively showing a sign for all
    values except zero)? If so, use `True` for this option. The default is `False`, where only
    negative numbers will display a minus sign.
* `placement: str = "left"`
  - The placement of the currency symbol. This can be either be `"left"` (as in `"$450"`) or
    `"right"` (which yields `"450$"`).
* `incl_space: bool = False`
  - An option for whether to include a space between the value and the currency symbol. The
    default is to not introduce a space character.
* `locale: str | None = None`
  - An optional locale identifier that can be used for formatting values according the locale's
    rules. Examples include `"en"` for English (United States) and `"fr"` for French (France).
* `system: NumberSystem = "intl"`
  - The numbering system to use for digit grouping. The international numbering system
    (`"intl"`, the default) always separates groups of three digits (e.g., `"1,234,567"`). The
    Indian numbering system (`"ind"`) separates the last three digits and then groups of two,
    which correspond to thousands, lakhs, crores, and higher quantities (e.g., `"12,34,567"`).
    The separator itself is still set by `sep_mark=` (or the locale) and can be turned off with
    `use_seps=False`.

:::

## Returns

::: {.definition-list}

* `list[str]`
  - A list of formatted values is returned.

:::

## Examples

```{.python .cell-code}
from great_tables import vals

vals.fmt_currency([1.02, 3.46], decimals=3)
```

```
['$1.020', '$3.460']
```
