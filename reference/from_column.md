# from_column

Specify that a style value should be fetched from a column in the data.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_styles.py#L23-L103)

``` python
from_column(
    column,
    na_value=None,
    fn=None,
)
```

A style set with a single value gives every targeted cell the same look. Often, though, the look should differ by row: each country's row in its flag's color, a status column that says which rows to highlight, a size that grows with a value. With [from_column()](../reference/from_column.md#great_tables.from_column), a style takes its value for each cell from a column of the data, in the cell's row, so that `style.fill(color=from_column("color"))` gives each cell the color in the `color` column.

It works for any argument of [`style.text()`](../reference/style.text.md#great_tables.style.text), [`style.fill()`](../reference/style.fill.md#great_tables.style.fill) and [`style.borders()`](../reference/style.borders.md#great_tables.style.borders), with the cells chosen by [`loc.body()`](../reference/loc.body.md#great_tables.loc.body) (the other locations have no rows of data to take values from). The column can be hidden with [`cols_hide()`](../reference/GT.cols_hide.md#great_tables.GT.cols_hide) and still be used, so the data can carry styling that isn't shown. The column's values are used as they are, unless `fn=` is given to turn each value into a style value (as with `fn=px` for sizes), which is how a missing value (given to `fn=` as `None`) can be given a style of its own.

With a Polars DataFrame, a Polars expression (like `pl.col("color")`, or one that works out the values) can be given instead. The images of [`fmt_image()`](../reference/GT.fmt_image.md#great_tables.GT.fmt_image) and the plots of [`fmt_nanoplot()`](../reference/GT.fmt_nanoplot.md#great_tables.GT.fmt_nanoplot) can also take their alternative text from a column with [from_column()](../reference/from_column.md#great_tables.from_column), in `alt=`. The User Guide has more on this in [Column-Based Styles](../user-guide/styling-the-table-body.md#column-based-styles).

## Parameters

`column: str`  
A column name in the data containing the styling information.

`na_value: Any | None = None`  
A single value to replace any NA values in the column (currently not supported).

`fn: Callable[[Any], Any] | None = None`  
A callable applied to transform each value extracted from `column=`. In [tab_style()](../reference/GT.tab_style.md#great_tables.GT.tab_style), it gets a missing value (`NaN`, `NaT`, `pd.NA`) as `None`.

## Examples

This example demonstrates styling the `"x"` column.

Style the text color using the `"color"` column:

``` python
import pandas as pd
import polars as pl
from great_tables import GT, from_column, loc, style, px

df = pd.DataFrame({"x": [15, 20], "color": ["red", "blue"]})

(GT(df).tab_style(style=style.text(color=from_column("color")), locations=loc.body(columns=["x"])))
```

| x   | color |
|-----|-------|
| 15  | red   |
| 20  | blue  |

With polars, you can pass expressions directly:

``` python
df_polars = pl.from_pandas(df)

(
    GT(df_polars).tab_style(
        style=style.text(color=pl.col("color")), locations=loc.body(columns=["x"])
    )
)
```

| x   | color |
|-----|-------|
| 15  | red   |
| 20  | blue  |

Style the text size using values from the `"x"` column, with the [px()](../reference/px.md#great_tables.px) helper function as the `fn=` parameter:

``` python
(
    GT(df).tab_style(
        style=style.text(color=from_column("color"), size=from_column("x", fn=px)),
        locations=loc.body(columns=["x"]),
    )
)
```

| x   | color |
|-----|-------|
| 15  | red   |
| 20  | blue  |
