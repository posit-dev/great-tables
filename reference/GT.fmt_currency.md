# GT.fmt\_currency()

Format values as currencies.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_formats.py#L2986-L3238)

```python
GT.fmt_currency(
    columns=None,
    rows=None,
    currency=None,
    use_subunits=True,
    decimals=None,
    drop_trailing_dec_mark=True,
    use_seps=True,
    min_sep_threshold=1,
    accounting=False,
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

Monetary amounts are among the most common values in a table, and they are expected to carry the
symbol of their currency and the right number of decimal places for it. The
[`fmt_currency()`](GT.fmt_currency.md#great_tables.GT.fmt_currency) method formats numbers as currency values,
with U.S. dollars being used by default, so `1234.5` becomes `"$1,234.50"`.

A different currency is chosen with a three-letter currency code (in uppercase) in `currency=`,
which supplies both the symbol and the number of subunit digits: `"EUR"` gives `"€1,234.50"`,
`"CHF"` gives `"SFr.1,234.50"`, `"JPY"` gives `"¥1,234"` (the yen has no subunits), and `"KWD"`
gives `"K.D.1,234.500"` (the Kuwaiti dinar has three subunit digits). The subunits can be
dropped with `use_subunits=False` (giving `"£1,234"` for `"GBP"`), or the number of decimal
places can be set exactly with `decimals=`.

The symbol is placed before the value, and it can be moved after it with `placement="right"`,
where `incl_space=True` adds a space between the two (as in `"1,234.50 €"`). Negative values
have a minus sign before the symbol (`"−$1,234.50"`), or are put in parentheses with
`accounting=True` (`"($1,234.50)"`), and `force_sign=True` shows a plus sign for positive values
(`"+$1,234.50"`).

Large amounts can be shortened with `compact=True`, so `2430000000` becomes `"$2.43B"`, and
`scale_by=` multiplies the values before formatting (useful for amounts that are stored in
thousands). The `sep_mark=`, `dec_mark=`, `use_seps=`, and `pattern=` arguments work as they do
in [`fmt_number()`](GT.fmt_number.md#great_tables.GT.fmt_number) (e.g., `pattern="{x}/unit"` gives `"€12/unit"`
for `12` in euros with `decimals=0`). A `locale=` value applies the number conventions of a
language and region, and it also supplies the currency of the locale's territory when
`currency=` isn't given, so `locale="pt-BR"` gives `"R$1.234,50"`. With `system="ind"`, digits
are grouped in the Indian numbering system, so `12345678` in rupees becomes
`"₹1,23,45,678.00"` (or `"₹1.23 Cr"` with `compact=True`).

The number formatting options are shared with
[`fmt_number()`](GT.fmt_number.md#great_tables.GT.fmt_number), and more examples are found in the
[*Currencies*](../user-guide/formatting-values.md#currencies) section of the **User Guide**.

## Parameters

::: {.definition-list}

* `columns: SelectExpr = None`
  - The columns to target. Can either be a single column name or a series of column names
    provided in a list.
* `rows: RowSelectExpr = None`
  - In conjunction with `columns=`, we can specify which of their rows should undergo
    formatting. The default is all rows, resulting in all rows in targeted columns being
    formatted. Alternatively, we can supply a row index, a list of row indices, a Narwhals
    expression such as `nw.col("x") > 0`, or (for Polars DataFrames) a Polars expression such as
    `pl.col("x") > 0`.
* `currency: str | None = None`
  - The currency to use for the numeric value. This input can be supplied as a 3-letter currency
    code (e.g., `"USD"` for U.S. Dollars, `"EUR"` for the Euro currency). In LaTeX output,
    currency symbols are written as Unicode characters. Some of them (e.g., `"₹"` for `"INR"`,
    `"₪"` for `"ILS"`, `"₽"` for `"RUB"`, or `"₺"` for `"TRY"`) aren't available in pdfLaTeX, so
    tables using these currencies need to be compiled with XeLaTeX or LuaLaTeX.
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
* `use_seps: bool = True`
  - The `use_seps` option allows for the use of digit group separators. The type of digit group
    separator is set by `sep_mark` and overridden if a locale ID is provided to `locale`. This
    setting is `True` by default.
* `min_sep_threshold: int = 1`
  - The minimum number of digits in the integer part of a number for digit grouping
    separators to be used. The default of `1` uses separators from 4-digit numbers onward
    (e.g., `1,000`), `2` starts at 5-digit numbers (`10,000`), and `3` starts at 6-digit
    numbers (`100,000`). When a locale is in effect (through `locale=` or a locale set in
    [GT()](GT.md#great_tables.GT)), the locale's own minimum grouping digits value is used instead (it's `2` for
    locales like `"es"` and `"pl"`).
* `accounting: bool = False`
  - Whether to use accounting style, which wraps negative numbers in parentheses instead of
    using a minus sign.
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

* `GT`
  - The GT object is returned. This is the same object that the method is called on so that we
    can facilitate method chaining.

:::

## Compatibility Of Formatting Function With Data Values

[`fmt_currency()`](GT.fmt_currency.md#great_tables.GT.fmt_currency) is compatible with body cells that hold
numbers (`int`, `float`, and `Decimal` values, as found in the integer, floating-point, and
decimal columns of Pandas and Polars DataFrames). Any other types of body cells are ignored
during formatting. This is to say that cells of incompatible data types may be targeted, but
there will be no attempt to format them. Boolean values aren't taken to be numbers, so `True`
and `False` are left as they are, as are numbers stored as strings (like `"1234.50"` or
`"$1,234.50"`).

An ignored cell keeps the output of any formatter applied to it earlier, which means that a
column with mixed types can be formatted by several formatters in turn. Missing values are left
unformatted as well, and they can be replaced with
[`sub_missing()`](GT.sub_missing.md#great_tables.GT.sub_missing).

## Adapting Output To A Specific `locale`

This formatting method can adapt outputs according to a provided `locale` value. Examples
include `"en"` for English (United States) and `"fr"` for French (France). The use of a valid
locale ID here means separator and decimal marks will be correct for the given locale. Should
any values be provided in `sep_mark` or `dec_mark`, they will be overridden by the locale's
preferred values.

In addition to number formatting, providing a `locale` value and not providing a `currency`
allows **Great Tables** to obtain the currency code from the locale's territory. For example,
`1234.5` is `"€1.234,50"` with `locale="de"`, `"£1,234.50"` with `locale="en-GB"`,
`"SFr.1'234.50"` with `locale="de-CH"`, and `"₹1,234.50"` with `locale="hi"`. When a currency is
given, only the number conventions come from the locale, so `currency="EUR"` with `locale="fr"`
gives `"€1 234,50"`. The locale doesn't change the placement of the symbol or add a space after
it, and these are set with `placement=` and `incl_space=` (e.g., `placement="right"` and
`incl_space=True` give the French-style `"1 234,50 €"`). It doesn't change the numbering system
either, which is only set by `system=`.

Note that a `locale` value provided here will override any global locale setting performed in
[`GT()`](GT.md#great_tables.GT)\'s own `locale` argument (it is settable there as a value received by
all other methods that have a `locale` argument). More on this can be found in the
[*Locales*](../user-guide/formatting-values.md#locales) section of the **User Guide**.

## Examples

Let's use the [exibble](data.exibble.md#great_tables.data.exibble) dataset to create a table. With the
[`fmt_currency()`](GT.fmt_currency.md#great_tables.GT.fmt_currency) method, we'll format the `currency` column to
display monetary values.

```{.python .cell-code}
from great_tables import GT, exibble

(
    GT(exibble)
    .fmt_currency(
        columns="currency",
        decimals=3,
        use_seps=False
    )
)
```

*\[Rich HTML output --- view on the documentation site\]*

Amounts in rupees are often grouped according to the Indian numbering system, which is done with
`system="ind"`. With `compact=True`, they're expressed in lakhs and crores.

```{.python .cell-code}
import polars as pl

amounts = [12345.0, 123456.0, 1234567.0, 123456789.0]
df = pl.DataFrame({"amount": amounts, "compact": amounts})

(
    GT(df)
    .fmt_currency(columns="amount", currency="INR", system="ind")
    .fmt_currency(columns="compact", currency="INR", system="ind", compact=True)
)
```

*\[Rich HTML output --- view on the documentation site\]*
