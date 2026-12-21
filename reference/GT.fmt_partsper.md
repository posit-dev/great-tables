# GT.fmt\_partsper()

Format values as parts-per quantities.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_formats.py#L2551-L2770)

```python
GT.fmt_partsper(
    columns=None,
    rows=None,
    to_units="per-mille",
    symbol="auto",
    decimals=2,
    drop_trailing_zeros=False,
    drop_trailing_dec_mark=True,
    scale_values=True,
    use_seps=True,
    pattern="{x}",
    sep_mark=",",
    dec_mark=".",
    force_sign=False,
    incl_space="auto",
    locale=None,
)
```

Very small proportions, like the concentration of a trace gas in air or of a contaminant in
water, are awkward to read as percentages, and they are usually given in parts per thousand, per
million, or per billion instead. The [`fmt_partsper()`](GT.fmt_partsper.md#great_tables.GT.fmt_partsper) method
takes each value to be a proportion, scales it to the quantity chosen in `to_units=`, and adds
the matching symbol or abbreviation. By default, values are given in per mille, so `0.0045`
becomes `"4.50‰"`, and with `to_units="ppm"` a value of `0.0000045` becomes `"4.50 ppm"`.

The other quantities are per myriad (`"per-myriad"`, giving `"‱"`), per cent mille (`"pcm"`),
and parts per billion, trillion, and quadrillion (`"ppb"`, `"ppt"`, and `"ppq"`), as listed in
the *Parts-per quantities* section below. When the values are already in the chosen quantity,
`scale_values=False` leaves them unscaled, so `4.5` with `to_units="ppm"` becomes `"4.50 ppm"`.
The symbol can be replaced with `symbol=`, which is helpful for conventions such as volume-based
units (`symbol="ppbV"`) or mass ratios (`symbol="μg/g"` gives `"4.50 μg/g"` for the earlier ppm
value).

The space between the value and the symbol is set automatically, with none before `‰` and `‱`
and one before text abbreviations like `ppm`, and `incl_space=` can turn it on or off for every
quantity. The number of decimal places is set with `decimals=` (two by default) and
`drop_trailing_zeros=True` removes zeros at the end, while `sep_mark=`, `dec_mark=`,
`use_seps=`, `force_sign=`, and `pattern=` work as they do in the other numeric formatters. A
`locale=` value applies the number conventions of a language and region (e.g., `0.0045` becomes
`"4,50‰"` with `locale="de"`).

For proportions that are better shown as percentages, there is
[`fmt_percent()`](GT.fmt_percent.md#great_tables.GT.fmt_percent). The
[*Parts-Per Formatting*](../user-guide/more-formatting.md#parts-per-formatting) section of the
**User Guide** has more examples.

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
* `to_units: str = "per-mille"`
  - A keyword that signifies the desired output quantity. This can be any from the following
    set: `"per-mille"`, `"per-myriad"`, `"pcm"`, `"ppm"`, `"ppb"`, `"ppt"`, or `"ppq"`.
* `symbol: str = "auto"`
  - The symbol/units to use for the quantity. By default, this is set to `"auto"` and the
    appropriate symbol will be chosen based on the `to_units` keyword and the output context.
    This can be changed by supplying a string (e.g., using `symbol="ppbV"` when
    `to_units="ppb"`).
* `decimals: int = 2`
  - The `decimals` values corresponds to the exact number of decimal places to use. A value such
    as `2.34` can, for example, be formatted with `0` decimal places and it would result in
    `"2"`. With `4` decimal places, the formatted value becomes `"2.3400"`. The trailing zeros
    can be removed with `drop_trailing_zeros=True`.
* `drop_trailing_zeros: bool = False`
  - A boolean value that allows for removal of trailing zeros (those redundant zeros after the
    decimal mark).
* `drop_trailing_dec_mark: bool = True`
  - A boolean value that determines whether decimal marks should always appear even if there are
    no decimal digits to display after formatting (e.g., `23` becomes `23.` if `False`). By
    default trailing decimal marks are not shown.
* `scale_values: bool = True`
  - Should the values be scaled through multiplication according to the keyword set in
    `to_units`? By default this is `True` since the expectation is that normally values are
    proportions. Setting to `False` signifies that the values are already scaled and require
    only the appropriate symbol/units when formatted.
* `use_seps: bool = True`
  - The `use_seps` option allows for the use of digit group separators. The type of digit group
    separator is set by `sep_mark` and overridden if a locale ID is provided to `locale`. This
    setting is `True` by default.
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
* `incl_space: str | bool = "auto"`
  - An option for whether to include a space between the value and the symbol/units. The default
    is `"auto"` which provides spacing dependent on the mark itself (symbols like `‰` get no
    space; text abbreviations like `ppm` get a space). This can be directly controlled by using
    either `True` or `False`.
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

[`fmt_partsper()`](GT.fmt_partsper.md#great_tables.GT.fmt_partsper) is compatible with body cells that hold
numbers (`int`, `float`, and `Decimal` values, as found in the integer, floating-point, and
decimal columns of Pandas and Polars DataFrames). Any other types of body cells are ignored
during formatting. This is to say that cells of incompatible data types may be targeted, but
there will be no attempt to format them. Boolean values aren't taken to be numbers, so `True`
and `False` are left as they are, as are numbers stored as strings (like `"4.5 ppm"`).

An ignored cell keeps the output of any formatter applied to it earlier, which means that a
column with mixed types can be formatted by several formatters in turn. Missing values are left
unformatted as well, and they can be replaced with
[`sub_missing()`](GT.sub_missing.md#great_tables.GT.sub_missing).

## Parts-Per Quantities

The following table lists the keywords for `to_units=`, the number of parts that the whole is
divided into (a proportion is multiplied by this factor when `scale_values=True`), and an
example input with its output (using the default `symbol="auto"` and `incl_space="auto"`).

| Keyword        | Quantity              | 1 part in | Input     | Output       |
| -------------- | --------------------- | --------- | --------- | ------------ |
| `"per-mille"`  | per mille             | 10³       | `0.0045`  | `"4.50‰"`    |
| `"per-myriad"` | per myriad            | 10⁴       | `0.00045` | `"4.50‱"`    |
| `"pcm"`        | per cent mille        | 10⁵       | `4.5e-05` | `"4.50 pcm"` |
| `"ppm"`        | parts per million     | 10⁶       | `4.5e-06` | `"4.50 ppm"` |
| `"ppb"`        | parts per billion     | 10⁹       | `4.5e-09` | `"4.50 ppb"` |
| `"ppt"`        | parts per trillion    | 10¹²      | `4.5e-12` | `"4.50 ppt"` |
| `"ppq"`        | parts per quadrillion | 10¹⁵      | `4.5e-15` | `"4.50 ppq"` |

## Adapting Output To A Specific `locale`

This formatting method can adapt outputs according to a provided `locale` value. Examples
include `"en"` for English (United States) and `"fr"` for French (France). The use of a valid
locale ID here means separator and decimal marks will be correct for the given locale (e.g.,
`0.0045` is `"4,50‰"` with `locale="de"`). Should any values be provided in `sep_mark` or
`dec_mark`, they will be overridden by the locale's preferred values. The locale also sets the
minimum number of digits needed for digit grouping, though the symbols and abbreviations of the
quantities are the same in every locale.

Note that a `locale` value provided here will override any global locale setting performed in
[`GT()`](GT.md#great_tables.GT)\'s own `locale` argument (it is settable there as a value received by
all other methods that have a `locale` argument). More on this can be found in the
[*Locales*](../user-guide/formatting-values.md#locales) section of the **User Guide**.

## Examples

Let's use a small dataset with proportional values and format them as parts-per-mille values.

```{.python .cell-code}
from great_tables import GT
import pandas as pd

df = pd.DataFrame({"x": [0.001, 0.0001, 0.00001, 0.5, -0.005]})

GT(df).fmt_partsper(columns="x", to_units="per-mille")
```

*\[Rich HTML output --- view on the documentation site\]*

We can also format values as parts per million (ppm) using a Polars DataFrame:

```{.python .cell-code}
import polars as pl
from great_tables import GT

df = pl.DataFrame({"x": [0.0000015, 0.00035, 0.0001]})

GT(df).fmt_partsper(columns="x", to_units="ppm")
```

*\[Rich HTML output --- view on the documentation site\]*

If the values are already scaled (not proportions), set `scale_values=False` and use a custom
symbol:

```{.python .cell-code}
import polars as pl
from great_tables import GT

concentrations = pl.DataFrame({"gas": ["CO", "NO2", "O3"], "conc": [1.5, 35.0, 120.0]})

GT(concentrations).fmt_partsper(columns="conc", to_units="ppb", scale_values=False, symbol="ppbV")
```

*\[Rich HTML output --- view on the documentation site\]*
