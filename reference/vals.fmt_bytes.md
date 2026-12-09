# vals.fmt\_bytes()

Format values as bytes.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_formats_vals.py#L1846-L1992)

```python
vals.fmt_bytes(
    x,
    standard="decimal",
    decimals=1,
    n_sigfig=None,
    drop_trailing_zeros=True,
    drop_trailing_dec_mark=True,
    use_seps=True,
    min_sep_threshold=1,
    pattern="{x}",
    sep_mark=",",
    dec_mark=".",
    force_sign=False,
    incl_space=True,
    locale=None,
)
```

File and memory sizes are hard to read as counts of bytes, and a note that quotes one reads
better as `1.5 MB`. The [vals.fmt\_bytes()](vals.fmt_bytes.md#great_tables.vals.fmt_bytes) function formats byte counts with units and gives
them back as strings, so that `vals.fmt_bytes(1500000)` is `["1.5 MB"]`.

With numeric values in a list, we can transform those to values of bytes with human readable
units. The [vals.fmt\_bytes()](vals.fmt_bytes.md#great_tables.vals.fmt_bytes) function allows for the formatting of byte sizes to either of two
common representations: (1) with decimal units (powers of 1000, examples being `"kB"` and
`"MB"`), and (2) with binary units (powers of 1024, examples being `"KiB"` and `"MiB"`). It is
assumed the input numeric values represent the number of bytes and automatic truncation of
values will occur. The numeric values will be scaled to be in the range of 1 to \<1000 and then
decorated with the correct unit symbol according to the standard chosen. For more control over
the formatting of byte sizes, we can use the following options:

* decimals: choice of the number of decimal places, option to drop trailing zeros, and a choice
  of the decimal symbol
* digit grouping separators: options to enable/disable digit separators and provide a choice of
  separator symbol
* pattern: option to use a text pattern for decoration of the formatted values
* locale-based formatting: providing a locale ID will result in number formatting specific to
  the chosen locale

Like the other `vals.fmt_*()` functions, [vals.fmt\_bytes()](vals.fmt_bytes.md#great_tables.vals.fmt_bytes) takes a single value, a list of
values, or a Pandas or Polars Series, and returns a list of strings, one for each value. Given a
Polars expression, it returns an expression that formats the values (as in
`df.with_columns(vals.fmt_bytes(pl.col("x")))`).

The [`fmt_bytes()`](GT.fmt_bytes.md#great_tables.GT.fmt_bytes) method formats the cells of a table's columns
in the same way, and says more about the options. Given as `fmt=` to
[`summary_rows()`](GT.summary_rows.md#great_tables.GT.summary_rows) or
[`grand_summary_rows()`](GT.grand_summary_rows.md#great_tables.GT.grand_summary_rows), [vals.fmt\_bytes](vals.fmt_bytes.md#great_tables.vals.fmt_bytes) formats the
values of summary rows. The User Guide has more on this in [Formatting Values Outside a
Table](../user-guide/formatting-values.md#formatting-values-outside-a-table).

## Parameters

::: {.definition-list}

* `x: X`
  - A list of values to be formatted.
* `standard: Literal["decimal", "binary"] = "decimal"`
  - The form of expressing large byte sizes is divided between: (1) decimal units (powers of
    1000; e.g., `"kB"` and `"MB"`), and (2) binary units (powers of 1024; e.g., `"KiB"` and
    `"MiB"`). The default is to use decimal units with the `"decimal"` option. The alternative
    is to use binary units with the `"binary"` option.
* `decimals: int = 1`
  - This corresponds to the exact number of decimal places to use. A value such as `2.34` can,
    for example, be formatted with `0` decimal places and it would result in `"2"`. With `4`
    decimal places, the formatted value becomes `"2.3400"`. The trailing zeros can be removed
    with `drop_trailing_zeros=True`.
* `n_sigfig: int | None = None`
  - An option to format the scaled values to *n* significant figures. By default, this is
    `None` and thus values will be formatted according to the number of decimal places set via
    `decimals`. If opting to format according to the rules of significant figures, `n_sigfig`
    must be a number greater than or equal to `1`. Any values passed to the `decimals` and
    `drop_trailing_zeros` arguments will be ignored.
* `drop_trailing_zeros: bool = True`
  - A boolean value that allows for removal of trailing zeros (those redundant zeros after the
    decimal mark).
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
    numbers (`100,000`). When a `locale=` value is provided, the locale's own minimum grouping
    digits value is used instead (it's `2` for locales like `"es"` and `"pl"`).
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
* `incl_space: bool = True`
  - An option for whether to include a space between the value and the unit symbol (e.g.,
    `"1.2 MB"` versus `"1.2MB"`). The default is `True`, which includes the space.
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

vals.fmt_bytes([123.45, 3615844.256], standard="decimal")
```

```
['123 B', '3.6 MB']
```
