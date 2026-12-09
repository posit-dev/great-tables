# vals.fmt\_index()

Format values as index characters.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_formats_vals.py#L1565-L1631)

```python
vals.fmt_index(
    x,
    case="upper",
    index_algo="repeat",
    pattern="{x}",
    locale=None,
)
```

Items are often labeled with letters rather than numbers, as A, B, C, and text that refers to
them needs the same labels. The [vals.fmt\_index()](vals.fmt_index.md#great_tables.vals.fmt_index) function turns numbers into letters and gives
them back as strings, so that `vals.fmt_index(3)` is `["C"]`.

With numeric values in a list, we can transform those to index values based on letters. The
value `1` maps to `"A"`, `2` to `"B"`, and so on through the alphabet. When values exceed 26,
the `index_algo` parameter controls how additional characters are generated.

Like the other `vals.fmt_*()` functions, [vals.fmt\_index()](vals.fmt_index.md#great_tables.vals.fmt_index) takes a single value, a list of
values, or a Pandas or Polars Series, and returns a list of strings, one for each value. Given a
Polars expression, it returns an expression that formats the values (as in
`df.with_columns(vals.fmt_index(pl.col("x")))`).

The [`fmt_index()`](GT.fmt_index.md#great_tables.GT.fmt_index) method formats the cells of a table's columns
in the same way, and says more about the options. The User Guide has more on this in [Formatting
Values Outside a Table](../user-guide/formatting-values.md#formatting-values-outside-a-table).

## Parameters

::: {.definition-list}

* `x: X`
  - A list of numeric values to be formatted as index characters.
* `case: str = "upper"`
  - The case of the resulting characters. `"upper"` (default) or `"lower"`.
* `index_algo: str = "repeat"`
  - The algorithm for values exceeding the character set size. `"repeat"` (default) repeats
    characters whereas `"excel"` uses Excel-style column naming.
* `pattern: str = "{x}"`
  - A formatting pattern; `{x}` is the formatted value placeholder.
* `locale: str | None = None`
  - An optional locale ID. Currently reserved for future use.

:::

## Returns

::: {.definition-list}

* `list[str]`
  - A list of formatted values is returned.

:::

## Examples

```{.python .cell-code}
from great_tables import vals

vals.fmt_index([1, 2, 3, 26, 27])
```

```
['A', 'B', 'C', 'Z', 'AA']
```
