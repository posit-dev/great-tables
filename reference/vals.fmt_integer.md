# vals.fmt\_integer()

Format values as integers.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_formats_vals.py#L366-L493)

```python
vals.fmt_integer(
    x,
    use_seps=True,
    accounting=False,
    scale_by=1,
    compact=False,
    pattern="{x}",
    sep_mark=",",
    force_sign=False,
    min_sep_threshold=1,
    locale=None,
    system="intl",
)
```

A count or a whole-number total often has to appear in text, like a title that says how many
rows a table has. The [vals.fmt\_integer()](vals.fmt_integer.md#great_tables.vals.fmt_integer) function formats numbers as integers, rounding them
as needed and grouping their digits, and gives them back as strings, so that
`vals.fmt_integer(56789.2)` is `["56,789"]`.

With numeric values in a list, we can perform number-based formatting so that the input values
are always rendered as integer values. We can have fine control over integer formatting
with the following options:

* digit grouping separators: options to enable/disable digit separators and provide a choice of
  separator symbol
* scaling: we can choose to scale targeted values by a multiplier value
* large-number suffixing: larger figures (thousands, millions, etc.) can be autoscaled and
  decorated with the appropriate suffixes
* pattern: option to use a text pattern for decoration of the formatted values
* locale-based formatting: providing a locale ID will result in number formatting specific to
  the chosen locale

Like the other `vals.fmt_*()` functions, [vals.fmt\_integer()](vals.fmt_integer.md#great_tables.vals.fmt_integer) takes a single value, a list of
values, or a Pandas or Polars Series, and returns a list of strings, one for each value. Given a
Polars expression, it returns an expression that formats the values (as in
`df.with_columns(vals.fmt_integer(pl.col("x")))`).

The [`fmt_integer()`](GT.fmt_integer.md#great_tables.GT.fmt_integer) method formats the cells of a table's
columns in the same way, and says more about the options. Given as `fmt=` to
[`summary_rows()`](GT.summary_rows.md#great_tables.GT.summary_rows) or
[`grand_summary_rows()`](GT.grand_summary_rows.md#great_tables.GT.grand_summary_rows), [vals.fmt\_integer](vals.fmt_integer.md#great_tables.vals.fmt_integer) formats the
values of summary rows. The User Guide has more on this in [Formatting Values Outside a
Table](../user-guide/formatting-values.md#formatting-values-outside-a-table).

## Parameters

::: {.definition-list}

* `x: X`
  - A list of values to be formatted.
* `use_seps: bool = True`
  - The `use_seps` option allows for the use of digit group separators. The type of digit group
    separator is set by `sep_mark` and overridden if a locale ID is provided to `locale`. This
    setting is `True` by default.
* `accounting: bool = False`
  - An option to use accounting style for values. Normally, negative values will be shown with a
    minus sign but using accounting style will instead put any negative values in parentheses.
* `scale_by: ScaleBy = 1`
  - All numeric values will be multiplied by the `scale_by` value before undergoing formatting.
    Since the `default` value is `1`, no values will be changed unless a different multiplier
    value is supplied.
* `compact: bool = False`
  - A boolean value that allows for compact formatting of numeric values. Values will be scaled
    and decorated with the appropriate suffixes (e.g., `1230` becomes `1K`, and `1230000`
    becomes `1M`). The `compact` option is `False` by default. With `system="ind"`, values are
    expressed in lakhs and crores instead (e.g., `1234567` becomes `12 Lac`).
* `pattern: str = "{x}"`
  - A formatting pattern that allows for decoration of the formatted value. The formatted value
    is represented by the `{x}` (which can be used multiple times, if needed) and all other
    characters will be interpreted as string literals.
* `sep_mark: str = ","`
  - The string to use as a separator between groups of digits. For example, using `sep_mark=","`
    with a value of `1000` would result in a formatted value of `"1,000"`. This argument is
    ignored if a `locale` is supplied (i.e., is not `None`).
* `force_sign: bool = False`
  - Should the positive sign be shown for positive values (effectively showing a sign for all
    values except zero)? If so, use `True` for this option. The default is `False`, where only
    negative numbers will display a minus sign.
* `min_sep_threshold: int = 1`
  - The minimum number of digits in the integer part of a number for digit grouping
    separators to be used. The default of `1` uses separators from 4-digit numbers onward
    (e.g., `1,000`), `2` starts at 5-digit numbers (`10,000`), and `3` starts at 6-digit
    numbers (`100,000`). When a `locale=` value is provided, the locale's own minimum grouping
    digits value is used instead (it's `2` for locales like `"es"` and `"pl"`).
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

vals.fmt_integer([100000.1, 2000000000.2], use_seps=False)
```

```
['100000', '2000000000']
```
