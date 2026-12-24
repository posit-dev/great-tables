# GT.fmt\_tf()

Format True and False values.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_formats.py#L7457-L7621)

```python
GT.fmt_tf(
    columns=None,
    rows=None,
    tf_style="true-false",
    pattern="{x}",
    true_val=None,
    false_val=None,
    na_val=None,
    colors=None,
)
```

Boolean values are useful in a display table, where they can say whether a target was met,
whether a feature is supported, or which way a value moved, but the bare `True` and `False` of
Python don't read well there. The [`fmt_tf()`](GT.fmt_tf.md#great_tables.GT.fmt_tf) method maps them to
words or to pairs of complementary symbols chosen with one of ten `tf_style=` presets.

The default `"true-false"` style gives the words `"true"` and `"false"`, and the `"yes-no"` and
`"up-down"` styles give `"yes"` and `"no"` and `"up"` and `"down"`. The other styles give
symbols, such as a check mark and a cross (`"✔"` and `"✘"` with `"check-mark"`), filled and open
shapes (`"●"` and `"⭘"` with `"circles"`), or arrows (`"↑"` and `"↓"` with `"arrows"`), which
make a column of booleans quick to scan.

Our own text can replace that of a style through `true_val=` and `false_val=` (either one, or
both), so `true_val="Pass"` gives `"Pass"` for `True` while `False` keeps the style's `"false"`.
Missing values are left alone by the styles, but they can be given a text of their own with
`na_val=`. With `colors=`, the formatted values are colored, where one color applies to every
value, two colors apply to the `True` and `False` values in turn, and a third color applies to
the `na_val=` text, so `colors=["green", "red"]` with the `"arrows"` style gives green up arrows
and red down arrows. The result can be decorated with other text through `pattern=`, so
`pattern="({x})"` with the `"yes-no"` style gives `"(yes)"` for `True`.

The [*True/False Formatting*](../user-guide/more-formatting.md#truefalse-formatting) section
of the **User Guide** shows the styles in use, and the symbols can be made more prominent by
styling them through [`tab_style()`](GT.tab_style.md#great_tables.GT.tab_style).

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
* `tf_style: str = "true-false"`
  - The `True`/`False` mapping style to use. By default this is the short name `"true-false"`
    which corresponds to the words `"true"` and `"false"`. Two other `tf_style=` values produce
    words: `"yes-no"` and `"up-down"`. The remaining options involve pairs of symbols (e.g.,
    `"check-mark"` displays a check mark for `True` and an ✘ symbol for `False`).
* `pattern: str = "{x}"`
  - A formatting pattern that allows for decoration of the formatted value. The formatted value
    is represented by the `{x}` (which can be used multiple times, if needed) and all other
    characters will be interpreted as string literals.
* `true_val: str | None = None`
  - While the choice of a `tf_style=` will typically supply the `true_val=` and `false_val=`
    text, we could override this and supply text for any `True` values. This doesn't need to be
    used in conjunction with `false_val=`.
* `false_val: str | None = None`
  - While the choice of a `tf_style=` will typically supply the `true_val=` and `false_val=`
    text, we could override this and supply text for any `False` values. This doesn't need to be
    used in conjunction with `true_val=`.
* `na_val: str | None = None`
  - None of the `tf_style` presets will replace any missing values encountered in the targeted
    cells. While we always have the option to use [sub\_missing()](GT.sub_missing.md#great_tables.GT.sub_missing) for NA replacement, we have
    the opportunity handle missing values here with the `na_val=` option. This is useful because
    we also have the means to add color to the `na_val=` text or symbol and doing that requires
    that a replacement value for NAs is specified here. In LaTeX output, special characters in
    the `true_val=`, `false_val=`, and `na_val=` text are escaped, so the text can't hold raw
    LaTeX commands (use [`fmt()`](GT.fmt.md#great_tables.GT.fmt) for those).
* `colors: list[str] | None = None`
  - Providing a list of color values to colors will progressively add color to the formatted
    result depending on the number of colors provided. With a single color, all formatted values
    will be in that color. Using two colors results in `True` values being the first color, and
    `False` values receiving the second. With the three-color option, the final color will be
    given to any missing values replaced through `na_val=`.

:::

## Returns

::: {.definition-list}

* `GT`
  - The GT object is returned. This is the same object that the method is called on so that we
    can facilitate method chaining.

:::

## Compatibility Of Formatting Function With Data Values

[`fmt_tf()`](GT.fmt_tf.md#great_tables.GT.fmt_tf) is compatible with body cells that hold boolean values
(as found in the boolean columns of Pandas and Polars DataFrames). Any other types of body cells
are ignored during formatting. This is to say that cells of incompatible data types may be
targeted, but there will be no attempt to format them, so the numbers `1` and `0` and the string
`"True"` are left as they are.

An ignored cell keeps the output of any formatter applied to it earlier, which means that a
column with mixed types can be formatted by several formatters in turn. Missing values are left
unformatted unless `na_val=` is given, and they can otherwise be replaced with
[`sub_missing()`](GT.sub_missing.md#great_tables.GT.sub_missing).

## Formatting With The `tf_style=` Argument

We need to supply a preset `tf_style=` value. The following table provides a listing of all
`tf_style=` values and their output `True` and `False` values.

|     | TF Style         | Output for `True` | Output for `False` |
| --- | ---------------- | ----------------- | ------------------ |
| 1   | `"true-false"`   | `"true"`          | `"false"`          |
| 2   | `"yes-no"`       | `"yes"`           | `"no"`             |
| 3   | `"up-down"`      | `"up"`            | `"down"`           |
| 4   | `"check-mark"`   | `"✔"`             | `"✘"`              |
| 5   | `"circles"`      | `"●"`             | `"⭘"`              |
| 6   | `"squares"`      | `"■"`             | `"□"`              |
| 7   | `"diamonds"`     | `"◆"`             | `"◇"`              |
| 8   | `"arrows"`       | `"↑"`             | `"↓"`              |
| 9   | `"triangles"`    | `"▲"`             | `"▼"`              |
| 10  | `"triangles-lr"` | `"▶"`             | `"◀"`              |

## Examples

Let's use a subset of the [sp500](data.sp500.md#great_tables.data.sp500) dataset to create a small table containing opening and closing
price data for the last few days in 2015. We added a boolean column (`dir`) where `True`
indicates a price increase from opening to closing and `False` is the opposite. Using [fmt\_tf()](GT.fmt_tf.md#great_tables.GT.fmt_tf)
generates up and down arrows in the `dir` column. We elect to use green upward arrows and red
downward arrows (through the `colors=` option).

```{.python .cell-code}
from great_tables import GT, data
import polars as pl

sp500_mini = (
    data.pl.sp500
    .slice(0, 5)
    .drop(["volume", "adj_close", "high", "low"])
    .with_columns(dir = pl.col("close") > pl.col("open"))
)

(
    GT(sp500_mini, rowname_col="date")
    .fmt_tf(columns="dir", tf_style="arrows", colors=["green", "red"])
    .fmt_currency(columns=["open", "close"])
    .cols_label(
        open="Opening",
        close="Closing",
        dir=""
    )
)
```

*\[Rich HTML output --- view on the documentation site\]*
