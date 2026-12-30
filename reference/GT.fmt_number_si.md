# GT.fmt\_number\_si()

Format values with SI (metric) prefixes.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_formats.py#L1757-L2043)

```python
GT.fmt_number_si(
    columns=None,
    rows=None,
    unit=None,
    decimals=2,
    n_sigfig=None,
    drop_trailing_zeros=False,
    drop_trailing_dec_mark=True,
    scale_by=1,
    prefix_mode="engineering",
    pattern="{x}",
    sep_mark=",",
    dec_mark=".",
    force_sign=False,
    incl_space=True,
    locale=None,
)
```

Measured quantities are usually reported with an SI prefix (the *k* in *kW* or the *n* in *ng*)
rather than with long runs of digits or a power of ten, since the prefix keeps the number short
while still giving its magnitude. The [`fmt_number_si()`](GT.fmt_number_si.md#great_tables.GT.fmt_number_si)
method chooses the prefix for each value that brings its number into a readable range, and then
writes the number, the prefix symbol, and an optional unit given in `unit=`. With `unit="W"`,
`5200` becomes `"5.20 kW"`, and with other units `0.0000000038` becomes `"3.80 ng"` (`unit="g"`)
and `1200000000` becomes `"1.20 GHz"` (`unit="Hz"`).

Every prefix from quecto (*q*, 10⁻³⁰) to quetta (*Q*, 10³⁰) is available, and values that need
no prefix are written with the unit alone (`12.5` becomes `"12.50 W"`). By default, only the
prefixes for powers of 1000 are used, but `prefix_mode="decimal"` adds hecto, deca, deci, and
centi, so that `0.05` with `unit="m"` becomes `"5.00 cm"` instead of `"50.00 mm"`.

The precision is set with `decimals=` (two places by default) or with `n_sigfig=`, as in
`"5.2 kW"` with `n_sigfig=2`, and `drop_trailing_zeros=True` removes any zeros at the end. A
space separates the number from the prefix and unit (as the SI convention recommends) and
`incl_space=False` removes it (giving `"5.20kW"`). Values can also be converted to the base unit
with `scale_by=` before they're formatted (e.g., kilograms to grams with `scale_by=1000`),
`force_sign=True` adds plus signs to positive values, `pattern=` decorates the result with text,
and a `locale=` value sets the decimal mark and the digit separator (`"5,20 kW"` with
`locale="de"`).

The *SI prefix modes* section below lists all of the prefixes. When a power of ten is wanted
instead of a prefix symbol, [`fmt_engineering()`](GT.fmt_engineering.md#great_tables.GT.fmt_engineering) gives the
same scaling in a numeric form.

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
* `unit: str | None = None`
  - A character string specifying the unit to append after the SI prefix (e.g., `"g"` for
    grams, `"W"` for watts, `"Hz"` for hertz, `"m"` for meters). If `None`, only the prefix
    will be shown.
* `decimals: int = 2`
  - The `decimals=` values corresponds to the exact number of decimal places to use. A value such
    as `2.34` can, for example, be formatted with `0` decimal places and it would result in
    `"2"`. With `4` decimal places, the formatted value becomes `"2.3400"`. The trailing zeros
    can be removed with `drop_trailing_zeros=True`. If `n_sigfig` is provided, `decimals` is
    ignored.
* `n_sigfig: int | None = None`
  - An option to format numbers to *n* significant figures. By default, this is `None` and thus
    number values will be formatted according to the number of decimal places set via
    `decimals=`. If opting to format according to the rules of significant figures, `n_sigfig=`
    must be a number greater than or equal to `1`. Any values passed to the `decimals=` and
    `drop_trailing_zeros=` arguments will be ignored.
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
    value is supplied. This is useful for unit conversions (e.g., converting metric tons to
    grams by using `scale_by=1_000_000`).
* `prefix_mode: str = "engineering"`
  - The type of SI prefixes to use. Use `"engineering"` (the default) for prefixes that
    correspond to powers of 1000 only. Use `"decimal"` to include all SI prefixes (also those
    for powers of 10 and 100). See the *SI prefix modes* section for details.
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
  - An option for whether to include a space between the numerical value and the SI prefix +
    unit (e.g., `True` for `"1.5 kW"`, `False` for `"1.5kW"`). Per SI convention, there should
    be a space between the value and the unit symbol. The default is `True`.
* `locale: str | None = None`
  - An optional locale identifier that can be used for formatting values according the locale's
    rules. Examples include `"en"` for English (United States) and `"fr"` for French (France).
    When provided, overrides `sep_mark` and `dec_mark` with locale-appropriate values.

:::

## Returns

::: {.definition-list}

* `GT`
  - The GT object is returned. This is the same object that the method is called on so that we
    can facilitate method chaining.

:::

## Compatibility Of Formatting Function With Data Values

[`fmt_number_si()`](GT.fmt_number_si.md#great_tables.GT.fmt_number_si) is compatible with body cells that hold
numbers (`int`, `float`, and `Decimal` values, as found in the integer, floating-point, and
decimal columns of Pandas and Polars DataFrames). Any other types of body cells are ignored
during formatting. This is to say that cells of incompatible data types may be targeted, but
there will be no attempt to format them. Boolean values aren't taken to be numbers, so `True`
and `False` are left as they are, as are numbers stored as strings (like `"5200"`).

An ignored cell keeps the output of any formatter applied to it earlier, which means that a
column with mixed types can be formatted by several formatters in turn. Missing values are left
unformatted as well, and they can be replaced with
[`sub_missing()`](GT.sub_missing.md#great_tables.GT.sub_missing).

## Si Prefix Modes

The `prefix_mode=` argument controls which SI prefixes are used. With `"engineering"` (the
default), only the prefixes for powers of 1000 are used, which is the usual convention in
science and engineering. With `"decimal"`, the prefixes for 10, 100, 0.1, and 0.01 (*da*, *h*,
*d*, and *c*) are used as well, following the complete set of SI prefixes; this is common for
lengths and volumes (as in centimeters and deciliters) but rare elsewhere. The following table
lists every prefix, along with the output for a value of that size with `unit="g"`.

| Prefix | Symbol | Factor     | Output       | Prefix mode                  |
| ------ | ------ | ---------- | ------------ | ---------------------------- |
| quetta | `Q`    | 10³⁰       | `"1.00 Qg"`  | `"engineering"`, `"decimal"` |
| ronna  | `R`    | 10²⁷       | `"1.00 Rg"`  | `"engineering"`, `"decimal"` |
| yotta  | `Y`    | 10²⁴       | `"1.00 Yg"`  | `"engineering"`, `"decimal"` |
| zetta  | `Z`    | 10²¹       | `"1.00 Zg"`  | `"engineering"`, `"decimal"` |
| exa    | `E`    | 10¹⁸       | `"1.00 Eg"`  | `"engineering"`, `"decimal"` |
| peta   | `P`    | 10¹⁵       | `"1.00 Pg"`  | `"engineering"`, `"decimal"` |
| tera   | `T`    | 10¹²       | `"1.00 Tg"`  | `"engineering"`, `"decimal"` |
| giga   | `G`    | 10⁹        | `"1.00 Gg"`  | `"engineering"`, `"decimal"` |
| mega   | `M`    | 10⁶        | `"1.00 Mg"`  | `"engineering"`, `"decimal"` |
| kilo   | `k`    | 10³        | `"1.00 kg"`  | `"engineering"`, `"decimal"` |
| hecto  | `h`    | 10²        | `"1.00 hg"`  | `"decimal"`                  |
| deca   | `da`   | 10¹        | `"1.00 dag"` | `"decimal"`                  |
| deci   | `d`    | 10⁻¹       | `"1.00 dg"`  | `"decimal"`                  |
| centi  | `c`    | 10⁻²       | `"1.00 cg"`  | `"decimal"`                  |
| milli  | `m`    | 10⁻³       | `"1.00 mg"`  | `"engineering"`, `"decimal"` |
| micro  | `µ`    | 10⁻⁶       | `"1.00 µg"`  | `"engineering"`, `"decimal"` |
| nano   | `n`    | 10⁻⁹       | `"1.00 ng"`  | `"engineering"`, `"decimal"` |
| pico   | `p`    | 10⁻¹²      | `"1.00 pg"`  | `"engineering"`, `"decimal"` |
| femto  | `f`    | 10⁻¹⁵      | `"1.00 fg"`  | `"engineering"`, `"decimal"` |
| atto   | `a`    | 10⁻¹⁸      | `"1.00 ag"`  | `"engineering"`, `"decimal"` |
| zepto  | `z`    | 10⁻²¹      | `"1.00 zg"`  | `"engineering"`, `"decimal"` |
| yocto  | `y`    | 10⁻²⁴      | `"1.00 yg"`  | `"engineering"`, `"decimal"` |
| ronto  | `r`    | 10⁻²⁷      | `"1.00 rg"`  | `"engineering"`, `"decimal"` |
| quecto | `q`    | 10⁻³⁰      | `"1.00 qg"`  | `"engineering"`, `"decimal"` |

Values beyond the largest prefix keep it and show a larger number (`5e33` becomes
`"5,000.00 Qg"`), and the value zero is shown without a prefix (`"0.00 g"`).

## Adapting Output To A Specific `locale`

This formatting method can adapt outputs according to a provided `locale` value. Examples
include `"en"` for English (United States) and `"fr"` for French (France). The use of a valid
locale ID here means separator and decimal marks will be correct for the given locale (e.g.,
`5200` with `unit="W"` is `"5,20 kW"` with `locale="de"`). Should any values be provided in
`sep_mark` or `dec_mark`, they will be overridden by the locale's preferred values. The prefix
symbols are the same in every locale.

Note that a `locale=` value provided here will override any global locale setting performed in
[`GT()`](GT.md#great_tables.GT)\'s own `locale=` argument (it is settable there as a value received
by all other methods that have a `locale=` argument). More on this can be found in the
[*Locales*](../user-guide/formatting-values.md#locales) section of the **User Guide**.

## Examples

Create a table showing the masses of obelisks located in Rome. The masses are initially in
metric tons, which we'll convert to grams using `scale_by=1_000_000`. The resulting values are
then formatted with SI prefixes, which are all here as `M` (mega).

```{.python .cell-code}
import polars as pl
from great_tables import GT

obelisks_df = pl.DataFrame(
    {
        "obelisk": [
            "Lateran Obelisk",
            "Vatican Obelisk",
            "Flaminio Obelisk",
            "Pantheon Obelisk",
        ],
        "mass_ton": [455, 331, 235, 30],
    }
)

(
    GT(obelisks_df)
    .fmt_number_si(
        columns="mass_ton",
        unit="g",
        decimals=0,
        scale_by=1_000_000,
    )
    .cols_label(obelisk="Obelisk", mass_ton="Mass")
)
```

*\[Rich HTML output --- view on the documentation site\]*

Create a table showing measurements of different substances. Each value is formatted with the
appropriate SI prefix and unit.

```{.python .cell-code}
substances_df = pl.DataFrame(
    {
        "substance": ["Glucose", "Vitamin C", "Caffeine"],
        "amount": [0.0051, 0.000075, 0.0002],
    }
)

(
    GT(substances_df)
    .fmt_number_si(columns="amount", unit="g", n_sigfig=2)
)
```

*\[Rich HTML output --- view on the documentation site\]*

Without a `unit=`, only the SI prefix is written after each number. This is useful when the
units differ from row to row and are kept in a column of their own.

```{.python .cell-code}
measurements_df = pl.DataFrame(
    {
        "measurement": ["Power", "Resistance", "Energy", "Fall Velocity"],
        "value": [1500.0, 2400000.0, 3600000.0, 0.033],
        "unit": ["W", "Ω", "J", "m/s"],
    }
)

(
    GT(measurements_df)
    .fmt_number_si(columns="value", decimals=1)
)
```

*\[Rich HTML output --- view on the documentation site\]*

We can control the space between the number and prefix/unit with `incl_space`.

```{.python .cell-code}
freqs_df = pl.DataFrame({"frequency": [2.4e9, 5.0e9, 900e6]})

(
    GT(freqs_df)
    .fmt_number_si(columns="frequency", unit="Hz", incl_space=False, decimals=1)
)
```

*\[Rich HTML output --- view on the documentation site\]*
