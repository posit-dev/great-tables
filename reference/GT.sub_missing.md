# GT.sub\_missing()

Substitute missing values in the table body.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_substitution.py#L37-L128)

```python
GT.sub_missing(
    columns=None,
    rows=None,
    missing_text=None,
)
```

Most real-world data has gaps, and a table should make clear where a value is missing without
drawing too much attention to it. Left as they are, missing values are shown as `"None"` in the
rendered table, which is rarely what we want readers to see. The
[`sub_missing()`](GT.sub_missing.md#great_tables.GT.sub_missing) method replaces the missing values in the
targeted cells with other text, and by default that text is an em dash (`"--"`), a common way of
marking a missing value in a table.

Values count as missing when they are `None`, `NaN`, `NaT`, or `pd.NA`, which covers the missing
values of Pandas and Polars DataFrames (including the null values and the `NaN` values of
Polars float columns). Any other text can be given to `missing_text=`, like `"n/a"` or
`"not measured"`, and the text is escaped for the output, so `"<n/a>"` is shown as it's written.
For text with formatting, use the [`md()`](md.md#great_tables.md) or
[`html()`](html.md#great_tables.md) helper functions (as in `missing_text=md("*n/a*")`).

Like the other `sub_*()` methods, this is a substitution, which is applied after all of the
`fmt_*()` formatters, no matter the order in which the methods are called. The formatters leave
missing values as they are, so formatting a column with
[`fmt_number()`](GT.fmt_number.md#great_tables.GT.fmt_number) and calling [sub\_missing()](GT.sub_missing.md#great_tables.GT.sub_missing) on it gives formatted
numbers alongside dashes. The [*Substituting Missing
Values*](../user-guide/substituting-values.md#substituting-missing-values) section of the
**User Guide** has more examples. To replace zeros instead, use
[`sub_zero()`](GT.sub_zero.md#great_tables.GT.sub_zero), and to replace any other particular values, use
[`sub_values()`](GT.sub_values.md#great_tables.GT.sub_values).

## Parameters

::: {.definition-list}

* `columns: SelectExpr = None`
  - The columns to target. Can either be a single column name or a series of column names
    provided in a list.
* `rows: RowSelectExpr = None`
  - In conjunction with `columns=`, we can specify which of their rows should be scanned for
    missing values. The default is all rows, resulting in all rows in all targeted columns being
    considered for this substitution. Alternatively, we can supply a row index, a list of row
    indices, a Narwhals expression such as `nw.col("x") > 0`, or (for Polars DataFrames) a
    Polars expression such as `pl.col("x") > 0`.
* `missing_text: str | Text | None = None`
  - The text to be used in place of missing values in the rendered table. We can optionally use
    the [`md()`](md.md#great_tables.md) or [`html()`](html.md#great_tables.md) helper functions to style
    the text as Markdown or to retain HTML elements in the text.

:::

## Returns

::: {.definition-list}

* `GT`
  - The GT object is returned. This is the same object that the method is called on so that we
    can facilitate method chaining.

:::

## Compatibility Of Substitution With Data Values

[`sub_missing()`](GT.sub_missing.md#great_tables.GT.sub_missing) is compatible with body cells of any type.
Every targeted cell that holds a missing value is replaced, and all other cells keep their
values (or the output of any formatter applied to them). When more than one substitution
replaces the same cell, the one called last is used, so calling [sub\_missing()](GT.sub_missing.md#great_tables.GT.sub_missing) with
`missing_text="A"` and then with `missing_text="B"` on the same columns gives `"B"`.

## Examples

Using a subset of the [exibble](data.exibble.md#great_tables.data.exibble) dataset, let's create a new table. The missing values in two
selections of columns will be given different variations of replacement text (across two
separate calls of [sub\_missing()](GT.sub_missing.md#great_tables.GT.sub_missing)).

```{.python .cell-code}
from great_tables import GT, data, md, html
import polars as pl
import polars.selectors as cs

exibble_mini = data.pl.exibble.drop("row", "group", "fctr").slice(4, 8)

(
    GT(exibble_mini)
    .sub_missing(
        columns=["num", "char"],
        missing_text="missing"
    )
    .sub_missing(
        columns=cs.contains(("date", "time")) | cs.by_name("currency"),
        missing_text="nothing"
    )
)
```

*\[Rich HTML output --- view on the documentation site\]*
