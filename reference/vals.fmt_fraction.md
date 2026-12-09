# vals.fmt\_fraction()

Format values as mixed fractions.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_formats_vals.py#L1424-L1510)

```python
vals.fmt_fraction(
    x,
    accuracy="low",
    simplify=True,
    layout="inline",
    use_seps=True,
    pattern="{x}",
    sep_mark=",",
    locale=None,
)
```

Some quantities, like recipe amounts and measurements in inches, are read as fractions rather
than decimals. The [vals.fmt\_fraction()](vals.fmt_fraction.md#great_tables.vals.fmt_fraction) function formats numbers as mixed fractions and gives
them back as strings, so that `vals.fmt_fraction(1.25)` is `["1 1/4"]`.

With numeric values we can perform mixed-fraction-based formatting. The `accuracy` parameter
controls the type of fractions generated: use a keyword (`"low"`, `"med"`, `"high"`) to get
denominators of up to 1, 2, or 3 digits, or supply a positive integer to fix the denominator
(e.g., `2` for halves, `4` for quarters).

Like the other `vals.fmt_*()` functions, [vals.fmt\_fraction()](vals.fmt_fraction.md#great_tables.vals.fmt_fraction) takes a single value, a list of
values, or a Pandas or Polars Series, and returns a list of strings, one for each value. Given a
Polars expression, it returns an expression that formats the values (as in
`df.with_columns(vals.fmt_fraction(pl.col("x")))`).

The [`fmt_fraction()`](GT.fmt_fraction.md#great_tables.GT.fmt_fraction) method formats the cells of a table's
columns in the same way, and says more about the options. The User Guide has more on this in
[Formatting Values Outside a
Table](../user-guide/formatting-values.md#formatting-values-outside-a-table).

## Parameters

::: {.definition-list}

* `x: X`
  - A list of values to be formatted.
* `accuracy: str | int = "low"`
  - The accuracy of the fraction. Use `"low"` for denominators up to 1 digit (e.g., halves,
    thirds, quarters, etc.), `"med"` for up to 2-digit denominators, `"high"` for up to 3-digit
    denominators, or a positive integer for a fixed denominator. The default is `"low"`.
* `simplify: bool = True`
  - When `accuracy` is an integer, should the fraction be simplified via GCD reduction? For
    example, with `accuracy=4` and a value of `0.5`, `simplify=True` yields `"1/2"` while
    `simplify=False` yields `"2/4"`. The default is `True`.
* `layout: str = "inline"`
  - `"inline"` for baseline fractions with a standard slash (e.g., `3/4`), `"diagonal"` for
    raised/lowered numerals with a fraction slash character (HTML only). The default is
    `"inline"`.
* `use_seps: bool = True`
  - Whether to use digit grouping separators in the whole-number part. The default is `True`.
* `pattern: str = "{x}"`
  - A formatting pattern that allows for decoration of the formatted value. The formatted value
    is represented by the `{x}` and all other characters are interpreted as string literals.
* `sep_mark: str = ","`
  - The mark to use as a thousands separator. The default is `","`.
* `locale: str | None = None`
  - An optional locale ID that can be used for applying a locale-specific thousands separator.

:::

## Returns

::: {.definition-list}

* `list[str]`
  - A list of formatted values is returned.

:::

## Examples

```{.python .cell-code}
from great_tables import vals

vals.fmt_fraction([1.5, 0.25, 3.75])
```

```
['1 1/2', '1/4', '3 3/4']
```
