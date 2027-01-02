# GT.sub\_values()

Substitute targeted values in the table body.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_substitution.py#L524-L668)

```python
GT.sub_values(
    columns=None,
    rows=None,
    values=None,
    pattern=None,
    fn=None,
    replacement=None,
)
```

Data often holds placeholder values that shouldn't be shown as they are, like a `-99` for an
unrecorded reading, a code like `"NR"` for "not reported", or a sentinel date. The
[`sub_values()`](GT.sub_values.md#great_tables.GT.sub_values) method replaces particular values in the
targeted cells with a `replacement=` text, so `values=-99` with `replacement="n/a"` turns every
`-99` into `"n/a"`. Where [`sub_missing()`](GT.sub_missing.md#great_tables.GT.sub_missing) and
[`sub_zero()`](GT.sub_zero.md#great_tables.GT.sub_zero) each replace one kind of value, this method replaces
whichever values we pick out, in one of three ways.

With `values=`, a value (or a list of values) is compared with each cell's value in the data
(before any formatting), so `values=[74, 500]` replaces `74`, `74.0`, and `500`, but not the
string `"74"`. Booleans aren't taken to be numbers, so `values=1` doesn't replace `True`. With
`pattern=`, a regular expression is searched for in string values, so `pattern="^NR"` replaces
any text that starts with `"NR"` (numbers and other values that aren't strings are never matched
by a pattern). For any other rule, `fn=` takes a function that gets each value and returns
`True` for those that should be replaced, as in
`fn=lambda x: isinstance(x, float) and x < 0` for the negative floats. If more than one of these
is given, `fn=` is used over `pattern=`, and `pattern=` is used over `values=`.

The replacement is converted to a string (so `replacement=0` gives `"0"`) and is escaped for the
output. This is a substitution, so it's applied after all of the `fmt_*()` formatters, no matter
the order in which the methods are called, and the values are always matched against the data
rather than against the formatted text. The
[*General Value Substitution*](../user-guide/substituting-values.md#general-value-substitution)
section of the **User Guide** has more examples. To change the text of cells after they have
been formatted (rather than replace values), use
[`text_case_match()`](GT.text_case_match.md#great_tables.GT.text_case_match) or
[`text_replace()`](GT.text_replace.md#great_tables.GT.text_replace).

## Parameters

::: {.definition-list}

* `columns: SelectExpr = None`
  - The columns to target. Can either be a single column name or a series of column names
    provided in a list.
* `rows: RowSelectExpr = None`
  - In conjunction with `columns=`, we can specify which of their rows should be targeted for
    substitution. The default is all rows, resulting in all rows in all targeted columns being
    considered for this substitution. Alternatively, we can supply a row index, a list of row
    indices, a Narwhals expression such as `nw.col("x") > 0`, or (for Polars DataFrames) a
    Polars expression such as `pl.col("x") > 0`.
* `values: list[Any] | Any | None = None`
  - The specific value or values that should be replaced with a `replacement` value. If
    `pattern` is also supplied then `values` will be ignored. Missing values (e.g., `None`,
    `NaN`, `pd.NA`) are never replaced, even when listed in `values`; use
    [`sub_missing()`](GT.sub_missing.md#great_tables.GT.sub_missing) to replace them.
* `pattern: str | None = None`
  - A regex pattern that can target solely those values in character-based columns. If `values`
    is also supplied, `pattern` will take precedence.
* `fn: Callable[[Any], bool] | None = None`
  - A supplied function that operates on each cell value `x` and should return a boolean
    indicating whether that value should be replaced. It gets missing values (`NaN`, `NaT`,
    `pd.NA`) too, as `None`, so `fn=lambda x: x is None` targets them. A value for which `fn`
    raises a `TypeError` or `ValueError` isn't replaced. If either of `values` or `pattern` is
    also supplied, `fn` will take precedence.
* `replacement: str | float | Text | None = None`
  - The replacement value for any cell values matched by either `values`, `pattern`, or `fn`.
    Must be a string or numeric value. We can optionally use the [`md()`](md.md#great_tables.md) or
    [`html()`](html.md#great_tables.md) helper functions to style the text as Markdown or to retain
    HTML elements in the text.

:::

## Returns

::: {.definition-list}

* `GT`
  - The GT object is returned. This is the same object that the method is called on so that we
    can facilitate method chaining.

:::

## Compatibility Of Substitution With Data Values

[`sub_values()`](GT.sub_values.md#great_tables.GT.sub_values) is compatible with body cells of any type, since
`values=` and `fn=` can match any value (`pattern=` only matches strings). Missing values
(`None`, `NaN`, `NaT`, and `pd.NA`) are never matched by `values=` or `pattern=`, even when
they are listed in `values=`, but they are given to an `fn=` function as `None`. A value for
which the comparison or the function raises a `TypeError` or `ValueError` (like comparing a
string with a number in `fn=lambda x: x > 10`) isn't replaced. When more than one substitution
replaces the same cell, the one called last is used.

## Examples

Let's create an input table with three columns containing an assortment of values that could
potentially undergo some substitution via [sub\_values()](GT.sub_values.md#great_tables.GT.sub_values).

```{.python .cell-code}
from great_tables import GT
import polars as pl

tbl = pl.DataFrame(
    {
        "num_1": [-0.01, 74.0, None, 0.0, 500.0, 0.001, 84.3],
        "int_1": [1, -100000, 800, 5, None, 1, -32],
        "lett": ["A", "B", "C", "D", "E", "F", "G"],
    }
)

GT(tbl).sub_values(values=[74, 500], replacement="--")
```

*\[Rich HTML output --- view on the documentation site\]*

For the most flexibility, use the `fn` argument. The function you provide should accept a cell
value and return a boolean indicating whether it should be replaced.

```{.python .cell-code}
from great_tables import GT
import polars as pl

tbl = pl.DataFrame(
    {
        "num_1": [-0.01, 74.0, None, 0.0, 500.0, 0.001, 84.3],
        "int_1": [1, -100000, 800, 5, None, 1, -32],
        "lett": ["A", "B", "C", "D", "E", "F", "G"],
    }
)

(
    GT(tbl)
    .sub_values(
        fn=lambda x: isinstance(x, (int, float)) and x >= 0 and x < 50,
        replacement="small"
    )
)
```

*\[Rich HTML output --- view on the documentation site\]*
