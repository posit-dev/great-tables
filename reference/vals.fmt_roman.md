# vals.fmt\_roman()

Format values as Roman numerals.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_formats_vals.py#L1363-L1421)

```python
vals.fmt_roman(
    x,
    case="upper",
    pattern="{x}",
)
```

Roman numerals still number things like volumes, acts and events, and text about them may need
the same numerals as the table. The [vals.fmt\_roman()](vals.fmt_roman.md#great_tables.vals.fmt_roman) function formats numbers as Roman
numerals and gives them back as strings, so that `vals.fmt_roman(2026)` is `["MMXXVI"]`.

With numeric values we can transform those to Roman numerals, rounding values as necessary.

Like the other `vals.fmt_*()` functions, [vals.fmt\_roman()](vals.fmt_roman.md#great_tables.vals.fmt_roman) takes a single value, a list of
values, or a Pandas or Polars Series, and returns a list of strings, one for each value. Given a
Polars expression, it returns an expression that formats the values (as in
`df.with_columns(vals.fmt_roman(pl.col("x")))`).

The [`fmt_roman()`](GT.fmt_roman.md#great_tables.GT.fmt_roman) method formats the cells of a table's columns
in the same way, and says more about the options. The User Guide has more on this in [Formatting
Values Outside a Table](../user-guide/formatting-values.md#formatting-values-outside-a-table).

## Parameters

::: {.definition-list}

* `x: X`
  - A list of values to be formatted.
* `case: str = "upper"`
  - Should Roman numerals should be rendered as uppercase (`"upper"`) or lowercase (`"lower"`)
    letters? By default, this is set to `"upper"`.
* `pattern: str = "{x}"`
  - A formatting pattern that allows for decoration of the formatted value. The formatted value
    is represented by the `{x}` (which can be used multiple times, if needed) and all other
    characters will be interpreted as string literals.

:::

## Returns

::: {.definition-list}

* `list[str]`
  - A list of formatted values is returned.

:::

## Examples

```{.python .cell-code}
from great_tables import vals

vals.fmt_roman([3, 5])
```

```
['III', 'V']
```
