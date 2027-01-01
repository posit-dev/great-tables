# GT.fmt\_units()

Format measurement units.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_formats.py#L8069-L8263)

```python
GT.fmt_units(
    columns=None,
    rows=None,
    pattern="{x}",
)
```

Measurement units are a part of many scientific and technical tables, and they are best shown
with proper typography (superscript exponents, subscripts, and symbols like `"µ"` and `"Ω"`),
yet a column of units in a DataFrame is usually written in plain text. The
[`fmt_units()`](GT.fmt_units.md#great_tables.GT.fmt_units) method formats text written in the **Great Tables**
*units notation*, a shorthand that is quick to type and that reads well before it is formatted.

In the notation, units are separated by spaces, an exponent follows a `"^"`, and a subscript
follows a `"_"`, so `"m s^-1"` gives "m s⁻¹" and `"J Hz^-1 mol^-1"` gives the units of the
*molar Planck constant*, "J Hz⁻¹ mol⁻¹". A unit that follows a `"/"` with a space before it (as
in `"m /s"`) is given a negative exponent as well, while `"m/s"` and `"m / s"` both keep the
slash ("m/s").

Some units that are hard to type are converted to their proper symbols, so `"ug"` gives "µg" and
`"degC"` gives "°C", and symbols and Greek letters can be named between colons, as in `":ohm:"`
for "Ω" and `":beta:"` for "β". A chemical formula can be part of the units when it is put
between `"%"` characters, so `"g/L %C6H12O6%"` gives "g/L C₆H₁₂O₆", and any part of the units
can be italicized or emboldened with `"*"` and `"**"`. The result can be decorated with other
text through `pattern=`, so `pattern="({x})"` puts the units in parentheses, and the units are
formatted for LaTeX output as well when the table is rendered with
[`as_latex()`](GT.as_latex.md#great_tables.GT.as_latex).

The notation is described in full in the *How to use units notation* section, and the
[*Scientific Units*](../user-guide/more-formatting.md#scientific-units) section of the
**User Guide** has more examples. The same notation can be used in column labels and other
parts of the table by enclosing it in `"{{ }}"` (as in `"Speed, {{m s^-1}}"`), and in body
cells with Markdown through [`fmt_markdown()`](GT.fmt_markdown.md#great_tables.GT.fmt_markdown). Chemical
formulas on their own can be formatted with [`fmt_chem()`](GT.fmt_chem.md#great_tables.GT.fmt_chem).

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
* `pattern: str = "{x}"`
  - A formatting pattern that allows for decoration of the formatted value. The formatted value
    is represented by the `{x}` (which can be used multiple times, if needed) and all other
    characters will be interpreted as string literals.

:::

## Returns

::: {.definition-list}

* `GT`
  - The GT object is returned. This is the same object that the method is called on so that we
    can facilitate method chaining.

:::

## Compatibility Of Formatting Function With Data Values

[`fmt_units()`](GT.fmt_units.md#great_tables.GT.fmt_units) is compatible with body cells that hold strings (as
found in the string columns of Pandas and Polars DataFrames). Any other types of body cells are
ignored during formatting. This is to say that cells of incompatible data types may be targeted,
but there will be no attempt to format them, so a number like `12` is left as it is.

An ignored cell keeps the output of any formatter applied to it earlier, which means that a
column with mixed types can be formatted by several formatters in turn. Missing values are left
unformatted as well, and they can be replaced with
[`sub_missing()`](GT.sub_missing.md#great_tables.GT.sub_missing).

## How To Use Units Notation

The **Great Tables** units notation involves a shorthand of writing units that feels familiar
and is fine-tuned for the task at hand. Each unit is treated as a separate entity (parentheses
and other symbols included) and the addition of subscript text and exponents is flexible and
relatively easy to formulate. The following table shows the features of the notation.

| Feature           | Input                                   | Displayed as                   |
| ----------------- | --------------------------------------- | ------------------------------ |
| Division          | `"m/s"`, `"m / s"`                      | m/s                            |
| Exponents         | `"m^2"`, `"m s^-1"`, `"m /s"`           | m², m s⁻¹, m s⁻¹               |
| Subscripts        | `"E_h"`, `"t_i^2.5"`                    | Eₕ, tᵢ with a 2.5 exponent     |
| Stacked scripts   | `"m[_0^2]"`                             | m with ² set above ₀           |
| Chemical formulas | `"g/L %C6H12O6%"`                       | g/L C₆H₁₂O₆                    |
| Micro prefix      | `"ug"`, `"um"`, `"uL"`, `"umol"`        | µg, µm, µL, µmol               |
| Temperatures      | `"degC"`, `"degF"`                      | °C, °F                         |
| Named symbols     | `":angstrom:"`, `":ohm:"`, `":micro:g"` | Å, Ω, µg                       |
| Greek letters     | `":beta:"`, `":sigma:"`, `":Alpha:"`    | β, σ, Α                        |
| Multiplication    | `"x10^9 / L"`                           | ×10⁹/L                         |
| Emphasis          | `"*m*"`, `"**m**"`, `"m_*e*"`           | *m*, **m**, mₑ (italic ₑ)      |

A space separates one unit from the next, so it matters where spaces go: `"m /s"` gives a
negative exponent to the `"s"` while `"m/s"` and `"m / s"` keep the slash. A slash is written
without spaces around it (`"kg m / s^2"` gives "kg m/s²"), and it ends a numeric exponent or
subscript, so `"x10^9/L"` gives "×10⁹/L". A fraction stays whole, so `"m^1/2"`, `"V Hz^-1/2"`
and `"t_1/2"` keep "1/2" in the exponent or subscript. Greek letters are named in lowercase
(like `":sigma:"`) for the lowercase letters and with an initial capital (like `":Alpha:"`)
for the uppercase ones.

## Examples

Let's use the [illness](data.illness.md#great_tables.data.illness) dataset and create a new table. The `units` column happens to contain
string values in *units notation* (e.g., `"x10^9 / L"`). Using the [fmt\_units()](GT.fmt_units.md#great_tables.GT.fmt_units) method here
will improve the formatting of those measurement units.

```{.python .cell-code}
from great_tables import GT, style, loc
from great_tables.data import illness

(
    GT(illness, rowname_col="test")
    .fmt_units(columns="units")
    .fmt_number(columns=lambda x: x.startswith("day"), decimals=2, drop_trailing_zeros=True)
    .tab_header(title="Laboratory Findings for the YF Patient")
    .tab_spanner(label="Day", columns=lambda x: x.startswith("day"))
    .tab_spanner(label="Normal Range", columns=lambda x: x.startswith("norm"))
    .cols_label(
      norm_l="Lower",
      norm_u="Upper",
      units="Units"
    )
    .opt_vertical_padding(scale=0.4)
    .opt_align_table_header(align="left")
    .tab_options(heading_padding="10px")
    .tab_style(
        locations=loc.body(columns="norm_l"),
        style=style.borders(sides="left")
    )
    .opt_vertical_padding(scale=0.5)
)
```

*\[Rich HTML output --- view on the documentation site\]*

The [constants](data.constants.md#great_tables.data.constants) dataset contains values for hundreds of fundamental physical constants. We'll
take a subset of values that have some molar basis and generate a new display table from that.
Like the [illness](data.illness.md#great_tables.data.illness) dataset, this one has a `units` column so, again, the [fmt\_units()](GT.fmt_units.md#great_tables.GT.fmt_units) method
will be used to format those units. Here, the preference for typesetting measurement units is to
have positive and negative exponents (e.g., not `"<unit_1> / <unit_2>"` but rather
`"<unit_1> <unit_2>^-1"`).

```{.python .cell-code}
from great_tables import data
import polars as pl
import polars.selectors as cs

constants_mini = (
    data.pl.constants
    .filter(pl.col("name").str.contains("molar")).sort("value")
    .with_columns(
        name=pl.col("name")
        .str.to_titlecase()
        .str.replace("Kpa", "kpa")
        .str.replace("Of", "of")
    )
)

(
    GT(constants_mini)
    .cols_hide(columns=["uncert", "sf_value", "sf_uncert"])
    .fmt_units(columns="units")
    .fmt_scientific(columns="value", decimals=3)
    .tab_header(title="Physical Constants Having a Molar Basis")
    .tab_options(column_labels_hidden=True)
)
```

*\[Rich HTML output --- view on the documentation site\]*
