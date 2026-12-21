# GT.fmt\_bytes()

Format values as bytes.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_formats.py#L5226-L5411)

```python
GT.fmt_bytes(
    columns=None,
    rows=None,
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

File sizes, memory usage, storage capacities, and amounts of transferred data are counted in
bytes, and these counts quickly become too long to read when written out in full. The
[`fmt_bytes()`](GT.fmt_bytes.md#great_tables.GT.fmt_bytes) method takes each value to be a number of bytes and
expresses it with the largest unit that keeps the number at one or more, so `1500` becomes
`"1.5 kB"` and `3200000000` becomes `"3.2 GB"`, while values under one kilobyte keep the `"B"`
unit (`500` becomes `"500 B"`).

Two standards are available: the default `"decimal"` standard uses powers of 1000 with the units
`kB`, `MB`, `GB`, and so on up to `YB`, and `standard="binary"` uses powers of 1024 with the
units `KiB`, `MiB`, `GiB`, and so on up to `YiB`, the latter being how operating systems
commonly report memory (`1500` becomes `"1.5 KiB"`). Byte counts are whole numbers, so any
fractional part of a value is dropped before scaling (`1023.9` is taken as `1023` bytes).

The scaled values have one decimal place by default, with trailing zeros dropped (`2000` becomes
`"2 kB"`), and `decimals=` sets the number of decimal places while `drop_trailing_zeros=False`
keeps all of them (giving `"2.0 kB"`). Alternatively, `n_sigfig=` gives a fixed number of
significant figures, as in `"1.23 MB"` for `1234567` with `n_sigfig=3`. If rounding a value
would bring it up to 1000 of a unit, the next unit is used instead (`999999` becomes `"1 MB"`),
and values beyond the largest unit are given in that unit (`1.5e30` becomes `"1,500,000 YB"`).

A space separates the number from the unit, which `incl_space=False` removes (giving `"1.5kB"`),
and `pattern=` can add other text (e.g., `pattern="{x}/s"` for a data rate gives `"1.5 kB/s"`).
The `sep_mark=`, `dec_mark=`, `use_seps=`, and `force_sign=` arguments work as they do in the
other numeric formatters, and a `locale=` value applies the number conventions of a language and
region (e.g., `1500` becomes `"1,5 kB"` with `locale="de"`).

The [*Byte Size Formatting*](../user-guide/more-formatting.md#byte-size-formatting) section of
the **User Guide** has more examples.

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
    numbers (`100,000`). When a locale is in effect (through `locale=` or a locale set in
    [GT()](GT.md#great_tables.GT)), the locale's own minimum grouping digits value is used instead (it's `2` for
    locales like `"es"` and `"pl"`).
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

* `GT`
  - The GT object is returned. This is the same object that the method is called on so that we
    can facilitate method chaining.

:::

## Compatibility Of Formatting Function With Data Values

[`fmt_bytes()`](GT.fmt_bytes.md#great_tables.GT.fmt_bytes) is compatible with body cells that hold numbers
(`int`, `float`, and `Decimal` values, as found in the integer, floating-point, and decimal
columns of Pandas and Polars DataFrames). Any other types of body cells are ignored during
formatting. This is to say that cells of incompatible data types may be targeted, but there will
be no attempt to format them. Boolean values aren't taken to be numbers, so `True` and `False`
are left as they are, as are numbers and sizes stored as strings (like `"1500"` or `"1.5 kB"`).

An ignored cell keeps the output of any formatter applied to it earlier, which means that a
column with mixed types can be formatted by several formatters in turn. Missing values are left
unformatted as well, and they can be replaced with
[`sub_missing()`](GT.sub_missing.md#great_tables.GT.sub_missing).

## Adapting Output To A Specific `locale`

This formatting method can adapt outputs according to a provided `locale` value. Examples
include `"en"` for English (United States) and `"fr"` for French (France). The use of a valid
locale ID here means separator and decimal marks will be correct for the given locale (e.g.,
`1500` is `"1,5 kB"` with `locale="fr"`). Should any values be provided in `sep_mark` or
`dec_mark`, they will be overridden by the locale's preferred values. The unit symbols are the
same in every locale, as they are international symbols.

Note that a `locale` value provided here will override any global locale setting performed in
[`GT()`](GT.md#great_tables.GT)\'s own `locale` argument (it is settable there as a value received by
all other methods that have a `locale` argument). More on this can be found in the
[*Locales*](../user-guide/formatting-values.md#locales) section of the **User Guide**.

## Examples

Let's use a single column from the [exibble](data.exibble.md#great_tables.data.exibble) dataset and create a new table. We'll format the
`num` column to display as byte sizes in the decimal standard through use of the
[`fmt_bytes()`](GT.fmt_bytes.md#great_tables.GT.fmt_bytes) method.

```{.python .cell-code}
from great_tables import GT, exibble

(
    GT(exibble[["num"]])
    .fmt_bytes(columns="num", standard="decimal")
)
```

*\[Rich HTML output --- view on the documentation site\]*
