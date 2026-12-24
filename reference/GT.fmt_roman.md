# GT.fmt\_roman()

Format values as Roman numerals.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_formats.py#L3306-L3401)

```python
GT.fmt_roman(
    columns=None,
    rows=None,
    case="upper",
    pattern="{x}",
)
```

Roman numerals are still used for things like regnal and event numbers, volume and chapter
numbers, the front matter pages of books, and copyright years in film credits. The
[`fmt_roman()`](GT.fmt_roman.md#great_tables.GT.fmt_roman) method transforms numeric values to Roman numerals,
so `2026` becomes `"MMXXVI"` and `3899` (the largest value that can be written) becomes
`"MMMDCCCXCIX"`.

Values that aren't whole numbers are first rounded to the nearest integer, with halves rounded
up (`3.7` gives `"IV"` and `2.5` gives `"III"`). Since there are no negative Roman numerals, the
sign of a negative value is dropped and its absolute value is used, so `-5` becomes `"V"`. Zero
is written as `"N"` (for *nulla*, as used in medieval tables), and values of `3900` or more are
shown as `"ex terminis"` since they can't be represented with the standard set of numerals.

The numerals are uppercase by default, and `case="lower"` gives lowercase numerals (`14` becomes
`"xiv"`), which are often used for list items and page numbers. Finally, `pattern=` decorates
the result with other text, so that `pattern="Chapter {x}"` turns `4` into `"Chapter IV"`.

To label rows with letters instead (as in `"A"`, `"B"`, `"C"`), use
[`fmt_index()`](GT.fmt_index.md#great_tables.GT.fmt_index). The
[*Roman Numeral Formatting*](../user-guide/more-formatting.md#roman-numeral-formatting) section
of the **User Guide** has more examples.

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

* `GT`
  - The GT object is returned. This is the same object that the method is called on so that we
    can facilitate method chaining.

:::

## Compatibility Of Formatting Function With Data Values

[`fmt_roman()`](GT.fmt_roman.md#great_tables.GT.fmt_roman) is compatible with body cells that hold numbers
(`int`, `float`, and `Decimal` values, as found in the integer, floating-point, and decimal
columns of Pandas and Polars DataFrames). Any other types of body cells are ignored during
formatting. This is to say that cells of incompatible data types may be targeted, but there will
be no attempt to format them. Boolean values aren't taken to be numbers, so `True` and `False`
are left as they are, as are numbers stored as strings (like `"14"`).

An ignored cell keeps the output of any formatter applied to it earlier, which means that a
column with mixed types can be formatted by several formatters in turn. Missing values are left
unformatted as well, and they can be replaced with
[`sub_missing()`](GT.sub_missing.md#great_tables.GT.sub_missing).

## Examples

Let's first create a DataFrame containing small numeric values and then introduce that to
[`GT()`](GT.md#great_tables.GT). We'll then format the `roman` column to appear as Roman numerals
with the [`fmt_roman()`](GT.fmt_roman.md#great_tables.GT.fmt_roman) method.

```{.python .cell-code}
import pandas as pd
from great_tables import GT

numbers_tbl = pd.DataFrame({"arabic": [1, 8, 24, 85], "roman": [1, 8, 24, 85]})

(
    GT(numbers_tbl, rowname_col="arabic")
    .fmt_roman(columns="roman")
)
```

*\[Rich HTML output --- view on the documentation site\]*
