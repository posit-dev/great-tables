# GT.cols\_merge\_range()

Merge two columns to a value range column.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_spanners.py#L1905-L2067)

```python
GT.cols_merge_range(
    col_begin,
    col_end,
    rows=None,
    sep=None,
    autohide=True,
    locale=None,
)
```

A range is often stored as two columns, like the low and high temperatures of a day or the city
and highway fuel economy of a car, but it reads best as a single value such as `28-35`. The
[cols\_merge\_range()](GT.cols_merge_range.md#great_tables.GT.cols_merge_range) method merges the two columns into one, so you don't need to write a
pattern for [`cols_merge()`](GT.cols_merge.md#great_tables.GT.cols_merge) or handle its missing values
yourself.

The merged text goes into the `col_begin=` column, with the `col_end=` value after it and the
range separator of the locale between them, so `28` and `35` become `"28-35"` with the en dash
of the default `"en"` locale and `"28～35"` with `locale="ja"`. Use `sep="---"` for an em dash
(`"28--35"`), or any other text, like `sep=" to "` (`"28 to 35"`). Formatting is kept, so format
both columns first to control how the values look. When one side of the range is missing, the
other value is shown on its own, without a separator; when both are missing, the cell is empty.

The `col_end=` column is hidden once merged, unless `autohide=False` is set. For a value with
its uncertainty or a count with a percentage, see
[`cols_merge_uncert()`](GT.cols_merge_uncert.md#great_tables.GT.cols_merge_uncert) and
[`cols_merge_n_pct()`](GT.cols_merge_n_pct.md#great_tables.GT.cols_merge_n_pct). The User Guide has more on this in
[Merging a Range](../user-guide/merging-columns.md#merging-a-range).

## Parameters

::: {.definition-list}

* `col_begin: SelectExpr`
  - The column that contains values for the start of the range. While column selection
    expressions can be used, it's recommended that a single column name be used to ensure that
    exactly one column is provided here.
* `col_end: SelectExpr`
  - The column that contains values for the end of the range. While column selection
    expressions can be used, it's recommended that a single column name be used to ensure that
    exactly one column is provided here.
* `rows: RowSelectExpr = None`
  - In conjunction with `col_begin`, we can specify which rows should participate in the merging
    process. The default is all rows. Alternatively, we can supply a row index, a list of row
    indices, a Narwhals expression such as `nw.col("x") > 0`, or (for Polars DataFrames) a
    Polars expression such as `pl.col("x") > 0`.
* `sep: str | None = None`
  - The separator text that indicates the values are ranged. If not provided, the separator
    of the locale's range pattern is used, which is an en dash (`"-"`) for the default `"en"`
    locale. You can use `"--"` for an en dash or `"---"` for an em dash.
* `autohide: bool = True`
  - An option to automatically hide the column specified as `col_end`. Any columns with their
    state changed to hidden will behave the same as before, they just won't be displayed in
    the finalized table. Defaults to `True`.
* `locale: str | None = None`
  - An optional locale identifier that can be used for applying a separator pattern specific to
    a locale's rules (e.g., `"～"` for the `"ja"` locale). It's used only when `sep=` isn't
    provided, and if not set, the locale set in `GT(locale=...)` is used.

:::

## Returns

::: {.definition-list}

* `GT`
  - The GT object is returned. This is the same object that the method is called on so that we
    can facilitate method chaining.

:::

## How Missing Values Are Handled

This method handles missing values differently from the generic [cols\_merge()](GT.cols_merge.md#great_tables.GT.cols_merge):

1.  Missing values in `col_begin` (but not `col_end`) result in a display of only the
    `col_end` value
2.  Missing values in `col_end` (but not `col_begin`) result in a display of only the
    `col_begin` value
3.  Missing values in both `col_begin` and `col_end` result in missing values for the merged
    column

## Examples

Use a subset of the [gtcars](data.gtcars.md#great_tables.data.gtcars) dataset to create a table. Merge the `mpg_c` and `mpg_h` columns
together as a range.

```{.python .cell-code}
from great_tables import GT, data
import polars as pl

gtcars_mini = (
    data.pl.gtcars
    .select("model", "mpg_c", "mpg_h")
    .slice(0, 8)
)

(
    GT(gtcars_mini)
    .cols_merge_range(col_begin="mpg_c", col_end="mpg_h")
    .cols_label(mpg_c="MPG")
)
```

*\[Rich HTML output --- view on the documentation site\]*

When there are missing values, the merged result gracefully degrades: if only one side is
missing, the other value is shown alone (without a separator). A custom separator can be
provided via the `sep=` argument.

```{.python .cell-code}
df = pl.DataFrame({
    "city": ["NYC", "LA", "CHI", "HOU"],
    "temp_low": [28, 55, None, 45],
    "temp_high": [35, None, 50, 60],
})

(
    GT(df)
    .cols_merge_range(col_begin="temp_low", col_end="temp_high", sep=" to ")
    .cols_label(temp_low="Temp. Range (°F)")
)
```

*\[Rich HTML output --- view on the documentation site\]*
