# GT.cols_merge()

Merge data from two or more columns into a single column.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_spanners.py#L1445-L1651)

``` python
GT.cols_merge(
    columns,
    hide_columns=None,
    rows=None,
    pattern=None,
)
```

Values that belong together are often stored in separate columns: the low and high of a range, a measurement and its unit, or a first and last name. Showing them side by side in one column reads better than spreading them across several, and it saves width too. The [cols_merge()](../reference/GT.cols_merge.md#great_tables.GT.cols_merge) method combines the values of two or more columns into one, following a pattern that you provide.

The first column in `columns=` is the target, the one whose cells get the merged text, and the others supply values to it. In `pattern=`, `{0}` stands for the value of the first column, `{1}` for the second, and so on, in the order of `columns=`. So with the columns `["v", "lo", "hi"]`, the pattern `"{0} ({1}-{2})"` turns the values `38.2`, `3` and `8` into `"38.2 (3-8)"`. Without a pattern, the values are joined with spaces (`"38.2 3 8"`). Merging happens after formatting, so each value appears as its own column's formatting made it (with [`fmt_number()`](../reference/GT.fmt_number.md#great_tables.GT.fmt_number) and `decimals=2` on `v`, the result starts with `"38.20"`). Since the order of columns matters, a list of names is preferred over a selector here.

By default, every column other than the target is hidden once its values are merged in; use `hide_columns=` to hide only some of them, or `False` to keep all of them in view. The `rows=` argument limits the merge to some rows, and the target cells of the other rows keep their own value. A missing value appears as `NA` in the merged text, so the pattern can wrap any part that should disappear with a missing value in `<<` and `>>`, as described in the section on patterns below. The pattern's own text goes into HTML output as is, so an HTML entity like `&mdash;` only works there; typing the character itself (`--`) works everywhere. In LaTeX output, the special characters in the pattern's text (like `&`, `%` or `_`) are escaped, while the `{n}` placeholders and the `<<`/`>>` markers are left as is, so a pattern can't hold raw LaTeX commands.

For common pairings, there are methods that take care of the pattern and of missing values for you: [`cols_merge_uncert()`](../reference/GT.cols_merge_uncert.md#great_tables.GT.cols_merge_uncert) for a value and its uncertainty, [`cols_merge_range()`](../reference/GT.cols_merge_range.md#great_tables.GT.cols_merge_range) for a range, and [`cols_merge_n_pct()`](../reference/GT.cols_merge_n_pct.md#great_tables.GT.cols_merge_n_pct) for a count and a percentage. The User Guide has more on all of them in [Merging Columns](../user-guide/merging-columns.md#merging-with-a-pattern).

## Parameters

`columns: SelectExpr`  
The columns for which the merging operations should be applied. The first column name resolved will be the target column (i.e., undergo mutation) and the other columns will serve to provide input. Can be a list of column names or a selection expression, though a list is preferred here to ensure the order of columns is exactly as intended (since order matters for the `pattern=` parameter). At least two columns are needed.

`hide_columns: SelectExpr | Literal[False] = None`  
The columns to hide once the merge is set up (through [`cols_hide()`](../reference/GT.cols_hide.md#great_tables.GT.cols_hide)). This is convenient if the only purpose of these columns is to provide values to the target column. Only columns that are part of `columns=` are hidden here (others raise a warning, and need a separate [cols_hide()](../reference/GT.cols_hide.md#great_tables.GT.cols_hide) call). To suppress any hiding of columns, `False` can be used here. By default, all columns other than the first one specified in `columns=` will be hidden.

`rows: RowSelectExpr = None`  
In conjunction with `columns=`, we can specify which of their rows should participate in the merging process. The default is all rows. Alternatively, we can supply a row index, a list of row indices, or (for Polars DataFrames) a Polars expression such as `pl.col("x") > 0`.

`pattern: str | None = None`  
A formatting pattern that specifies the arrangement of the column values and any string literals. The pattern uses numbers (within `{}`) that correspond to the indices of columns provided in `columns=`, counting from `0`. If two columns are provided in `columns=` and we would like to combine the cell data onto the first column, `"{0} {1}"` could be used. If a pattern isn't provided then a space-separated pattern that includes all columns will be generated automatically. The pattern can also use `<<`/`>>` to surround spans of text that will be removed if any of the contained `{}` yields a missing value. Further details are provided in the *How the pattern works* section.

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## How The Pattern Works

There are two types of templating for the `pattern` string:

- `{` `}` for arranging single column values in a row-wise fashion
- `<<` `>>` to surround spans of text that will be removed if any of the contained `{` `}` yields a missing value

Integer values are placed in `{}` and those values correspond to the columns involved in the merge, in the order they are provided in the `columns=` argument. So the pattern `"{0} ({1}-{2})"` corresponds to the target column value listed first in `columns` and the second and third columns cited (formatted as a range in parentheses). With hypothetical values, this might result as the merged string `"38.2 (3-8)"`.

Because some values involved in merging may be missing, it is likely that something like `"38.2 (3-NA)"` would be undesirable. For such cases, placing sections of text in `<<>>` results in the entire span being eliminated if there were to be a missing value (arising from `{}` values). We could instead opt for a pattern like `"{0}<< ({1}-{2})>>"`, which results in `"38.2"` if either columns `{1}` or `{2}` have a missing value. We can even use a more complex nesting pattern like `"{0}<< ({1}-<<{2}>>)>>"` to retain a lower limit in parentheses (where `{2}` is missing) but remove the range altogether if `{1}` is missing.

One more thing to note here is that if [`sub_missing()`](../reference/GT.sub_missing.md#great_tables.GT.sub_missing) is used on values in a column, those specific values affected won't be considered truly missing by [cols_merge()](../reference/GT.cols_merge.md#great_tables.GT.cols_merge) (since they have been explicitly handled with substitute text).

## Examples

Let's use a subset of the [sp500](../reference/data.sp500.md#great_tables.data.sp500) dataset to create a table. We'll merge the `open` & `close` columns together, and the `low` & `high` columns (putting an em dash between both).

``` python
from great_tables import GT, data
import polars as pl

sp500_mini = (
    data.pl.sp500
    .slice(49, 6)
    .select("open", "close", "low", "high")
)

(
    GT(sp500_mini)
    .fmt_number(
        columns=["open", "close", "low", "high"],
        decimals=2,
        use_seps=False
    )
    .cols_merge(columns=["open", "close"], pattern="{0}--{1}")
    .cols_merge(columns=["low", "high"], pattern="{0}--{1}")
    .cols_label(open="open/close", low="low/high")
)
```

| open/close      | low/high        |
|-----------------|-----------------|
| 6736.75--6735.35 | 6722.03--6752.16 |
| 6690.05--6735.13 | 6690.05--6744.35 |
| 6613.27--6664.01 | 6603.76--6678.88 |
| 6689.02--6629.07 | 6593.99--6709.34 |
| 6688.27--6671.06 | 6612.11--6724.12 |
| 6602.49--6644.31 | 6555.07--6680.70 |

Now we'll use a portion of the [gtcars](../reference/data.gtcars.md#great_tables.data.gtcars) for the next example that accounts for missing values in the `pattern=` parameter. Use the `.cols_merge()` method twice to merge together the: (1) `trq` and `trq_rpm` columns, and (2) `mpg_c` & `mpg_h` columns. Given the presence of missing values, we can use patterns with `<<`/`>>` to create conditional text spans, avoiding results where any of the merged columns have missing values.

``` python
from great_tables import data
import polars.selectors as cs

gtcars_pl = (
    data.pl.gtcars
    .filter(pl.col("year") == 2017)
    .select(["mfr", "model", "trq", "trq_rpm", "mpg_c", "mpg_h"])
)

(
    GT(gtcars_pl)
    .fmt_integer(columns=[cs.starts_with("trq"), cs.starts_with("mpg")])
    .cols_merge(columns=["trq", "trq_rpm"], pattern="{0}<< ({1} rpm)>>")
    .cols_merge(columns=["mpg_c", "mpg_h"], pattern="<<{0} city<</{1} hwy>>>>")
    .cols_label(mfr="Manufacturer", model="Car Model", trq="Torque", mpg_c="MPG")
)
```

| Manufacturer | Car Model   | Torque          | MPG            |
|--------------|-------------|-----------------|----------------|
| Ford         | GT          | 550 (5,900 rpm) | 11 city/18 hwy |
| Ferrari      | GTC4Lusso   | 514 (5,750 rpm) | 12 city/17 hwy |
| Acura        | NSX         | 476 (2,000 rpm) | 21 city/22 hwy |
| Aston Martin | DB11        | 516 (1,500 rpm) | 15 city/21 hwy |
| Dodge        | Viper       | 600 (5,000 rpm) | 12 city/19 hwy |
| Lotus        | Evora       | 302 (3,500 rpm) | 16 city/24 hwy |
| Tesla        | Model S     | 243             |                |
| Porsche      | 718 Boxster | 280 (1,950 rpm) | 21 city/28 hwy |
| Porsche      | 718 Cayman  | 280 (1,950 rpm) | 20 city/29 hwy |
