# vals.fmt\_chem()

Format chemical formulas.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_formats_vals.py#L1502-L1553)

```python
vals.fmt_chem(x)
```

A chemical formula in text needs its numbers as subscripts and its charges as superscripts,
which a plain string can't have. The [vals.fmt\_chem()](vals.fmt_chem.md#great_tables.vals.fmt_chem) function typesets formulas and gives them
back as strings, so that `vals.fmt_chem("CO2")` is CO₂.

With string values in a list, we can transform chemical formula notation into properly typeset
HTML with subscripted numbers, superscripted charges, reaction arrows, and more. The input text
should conform to the chemistry notation described in
[`fmt_chem()`](GT.fmt_chem.md#great_tables.GT.fmt_chem).

Like the other `vals.fmt_*()` functions, [vals.fmt\_chem()](vals.fmt_chem.md#great_tables.vals.fmt_chem) takes a single value, a list of
values, or a Pandas or Polars Series, and returns a list of strings, one for each value. Given a
Polars expression, it returns an expression that formats the values (as in
`df.with_columns(vals.fmt_chem(pl.col("x")))`). The strings are HTML (for the subscripts and
superscripts), so they go into a table's title or notes as [`html()`](html.md#great_tables.md) text.

The [`fmt_chem()`](GT.fmt_chem.md#great_tables.GT.fmt_chem) method formats the cells of a table's columns in
the same way, and says more about the options. The User Guide has more on this in [Formatting
Values Outside a Table](../user-guide/formatting-values.md#formatting-values-outside-a-table).

## Parameters

::: {.definition-list}

* `x: X`
  - A list of string values to be formatted as chemical formulas.

:::

## Returns

::: {.definition-list}

* `list[str]`
  - A list of formatted values is returned.

:::

## Examples

```{.python .cell-code}
from great_tables import vals

vals.fmt_chem(["C6H12O6", "H2O", "CH4 + 2 O2 -> CO2 + 2 H2O"])
```

```
['C<span style="white-space:nowrap;"><sub style="line-height:0;">6</sub></span>H<span style="white-space:nowrap;"><sub style="line-height:0;">12</sub></span>O<span style="white-space:nowrap;"><sub style="line-height:0;">6</sub></span>',
 'H<span style="white-space:nowrap;"><sub style="line-height:0;">2</sub></span>O',
 'CH<span style="white-space:nowrap;"><sub style="line-height:0;">4</sub></span> + 2&#8201;O<span style="white-space:nowrap;"><sub style="line-height:0;">2</sub></span> &#8594; CO<span style="white-space:nowrap;"><sub style="line-height:0;">2</sub></span> + 2&#8201;H<span style="white-space:nowrap;"><sub style="line-height:0;">2</sub></span>O']
```
