# vals.fmt\_engineering()

Format values to engineering notation.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_formats_vals.py#L644-L786)

```python
vals.fmt_engineering(
    x,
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

A number quoted in a note or a label is often easiest to relate to units in engineering
notation, whose exponent is a multiple of 3 (as for milli-, micro- and kilo-). The
[vals.fmt\_engineering()](vals.fmt_engineering.md#great_tables.vals.fmt_engineering) function formats numbers that way and gives them back as strings, so
that `vals.fmt_engineering(0.0000345)` is 34.50 × 10⁻⁶.

With numeric values in a list, we can perform formatting so that the input values are rendered
in engineering notation, where numbers are written in the form of a mantissa (`m`) and an
exponent (`n`). When combined the construction is either of the form *m* x 10\^*n* or *m*E*n*.
The mantissa is a number between `1` and `1000` and the exponent is a multiple of `3`. For
example, the number `0.0000345` can be written in engineering notation as `34.50 x 10^-6`. This
notation helps to simplify calculations and make it easier to compare numbers that are on very
different scales.

Engineering notation is particularly useful as it aligns with SI prefixes (e.g., *milli-*,
*micro-*, *kilo-*, *mega-*). For instance, numbers in engineering notation with exponent `-3`
correspond to milli-units, while those with exponent `6` correspond to mega-units.

We have fine control over the formatting task, with the following options:

* decimals: choice of the number of decimal places, option to drop trailing zeros, and a choice
  of the decimal symbol
* scaling: we can choose to scale targeted values by a multiplier value
* pattern: option to use a text pattern for decoration of the formatted values
* locale-based formatting: providing a locale ID will result in formatting specific to the
  chosen locale

Like the other `vals.fmt_*()` functions, [vals.fmt\_engineering()](vals.fmt_engineering.md#great_tables.vals.fmt_engineering) takes a single value, a list
of values, or a Pandas or Polars Series, and returns a list of strings, one for each value.
Given a Polars expression, it returns an expression that formats the values (as in
`df.with_columns(vals.fmt_engineering(pl.col("x")))`). The strings are HTML (for the superscript
exponent, and the nonbreaking spaces around the `×`), so they go into a table's title or notes
as [`html()`](html.md#great_tables.md) text.

The [`fmt_engineering()`](GT.fmt_engineering.md#great_tables.GT.fmt_engineering) method formats the cells of a
table's columns in the same way, and says more about the options. Given as `fmt=` to
[`summary_rows()`](GT.summary_rows.md#great_tables.GT.summary_rows) or
[`grand_summary_rows()`](GT.grand_summary_rows.md#great_tables.GT.grand_summary_rows), [vals.fmt\_engineering](vals.fmt_engineering.md#great_tables.vals.fmt_engineering) formats
the values of summary rows. The User Guide has more on this in [Formatting Values Outside a
Table](../user-guide/formatting-values.md#formatting-values-outside-a-table).

## Parameters

::: {.definition-list}

* `x: X`
  - A list of values to be formatted.
* `decimals: int = 2`
  - The `decimals` values corresponds to the exact number of decimal places to use. A value such
    as `2.34` can, for example, be formatted with `0` decimal places and it would result in
    `"2"`. With `4` decimal places, the formatted value becomes `"2.3400"`. The trailing zeros
    can be removed with `drop_trailing_zeros=True`.
* `n_sigfig: int | None = None`
  - An option to format numbers to *n* significant figures. By default, this is `None` and thus
    number values will be formatted according to the number of decimal places set via
    `decimals`. If opting to format according to the rules of significant figures, `n_sigfig`
    must be a number greater than or equal to `1`. Any values passed to the `decimals` and
    `drop_trailing_zeros` arguments will be ignored.
* `drop_trailing_zeros: bool = False`
  - A boolean value that allows for removal of trailing zeros (those redundant zeros after the
    decimal mark).
* `drop_trailing_dec_mark: bool = True`
  - A boolean value that determines whether decimal marks should always appear even if there are
    no decimal digits to display after formatting (e.g., `23` becomes `23.` if `False`). By
    default trailing decimal marks are not shown.
* `scale_by: ScaleBy = 1`
  - All numeric values will be multiplied by the `scale_by` value before undergoing formatting.
    Since the `default` value is `1`, no values will be changed unless a different multiplier
    value is supplied.
* `exp_style: str = "x10n"`
  - Style of formatting to use for the engineering notation formatting. By default this is
    `"x10n"` but other options include using a single letter (e.g., `"e"`, `"E"`, etc.), a
    letter followed by a `"1"` to signal a minimum digit width of one, or `"low-ten"` for using
    a stylized `"10"` marker.
* `pattern: str = "{x}"`
  - A formatting pattern that allows for decoration of the formatted value. The formatted value
    is represented by the `{x}` (which can be used multiple times, if needed) and all other
    characters will be interpreted as string literals.
* `dec_mark: str = "."`
  - The string to be used as the decimal mark. For example, using `dec_mark=","` with the value
    `0.152` would result in a formatted value of `"0,152"`). This argument is ignored if a
    `locale` is supplied (i.e., is not `None`).
* `force_sign_m: bool = False`
  - Should the plus sign be shown for positive values of the mantissa (first component)? This
    would effectively show a sign for all values except zero on the first numeric component of
    the notation. If so, use `True` (the default for this is `False`), where only negative
    numbers will display a sign.
* `force_sign_n: bool = False`
  - Should the plus sign be shown for positive values of the exponent (second component)? This
    would effectively show a sign for all values except zero on the second numeric component of
    the notation. If so, use `True` (the default for this is `False`), where only negative
    numbers will display a sign.
* `locale: str | None = None`
  - An optional locale identifier that can be used for formatting values according the locale's
    rules. Examples include `"en"` for English (United States) and `"fr"` for French (France).

:::

## Returns

::: {.definition-list}

* `list[str]`
  - A list of formatted values is returned.

:::

## Examples

```{.python .cell-code}
from great_tables import vals

vals.fmt_engineering([123456789, 0.000000425639], decimals=2)
```

```
["123.46&nbsp;×&nbsp;10<sup style='font-size: 65%;'>6</sup>",
 "425.64&nbsp;×&nbsp;10<sup style='font-size: 65%;'>−9</sup>"]
```
