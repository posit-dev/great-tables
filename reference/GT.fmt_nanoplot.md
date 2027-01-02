# GT.fmt\_nanoplot()

Format data for nanoplot visualizations.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_formats.py#L11109-L11633)

```python
GT.fmt_nanoplot(
    columns=None,
    rows=None,
    plot_type="line",
    plot_height="2em",
    missing_vals="gap",
    autoscale=False,
    reference_line=None,
    reference_area=None,
    expand_x=None,
    expand_y=None,
    options=None,
    alt=None,
)
```

A table can show many values per row, like a year of monthly sales or a series of measurements,
but a long run of numbers is hard to read, while a small plot shows its shape at a glance. The
[`fmt_nanoplot()`](GT.fmt_nanoplot.md#great_tables.GT.fmt_nanoplot) method draws a nanoplot (a small plot that
fits in a table cell) from the values in each cell of a column.

With `plot_type=`, a nanoplot can be a line plot (`"line"`, the default), a bar plot (`"bar"`),
or a box plot that summarizes the distribution of the values (`"boxplot"`). The values in a cell
can be a list (as in a list column of a Polars DataFrame) or a string of numbers separated by
spaces or commas (like `"20 23 6 7 37"`), and a dictionary of `"x"` and `"y"` lists gives a line
plot with paired *x* and *y* values, where the *x* values can also be strings with ISO 8601 dates
or datetimes. A column with a single number per cell gives horizontal bars or lines that are all
on one scale, so the cells can be compared like the bars of a bar chart.

Each nanoplot can have a reference line or a reference area, set from a number or from a
statistic of the values (like `reference_line="mean"` or `reference_area=["q1", "q3"]`, or a
Polars expression like `pl.element().quantile(0.9)`), and with `autoscale=True` every nanoplot
in the column shares one scale. Missing values can be shown as gaps (the default), as markers,
as zeros, or be removed, as chosen in `missing_vals=`, and the size, colors, and layers of the
nanoplots can be changed through the [`nanoplot_options()`](nanoplot_options.md#great_tables.nanoplot_options)
helper function.

In HTML output, hovering over a nanoplot shows its values, which are formatted compactly, and
every nanoplot has alternative text for screen readers, which describes its values by default
(as in `"Line plot of 10 values from 4.00 to 37.0, ending at 16.0"`) and which can be set with
`alt=`.

The [*Nanoplots*](../user-guide/nanoplots.md) page of the **User Guide** goes through all of
the plot types and options of this method, and the [*Images, Icons, Flags,
and Nanoplots*](../user-guide/accessibility.md#images-icons-flags-and-nanoplots)
section covers their alternative text.

`<i class="callout-icon"></i>`{=html}

Warning

[fmt\_nanoplot()](GT.fmt_nanoplot.md#great_tables.GT.fmt_nanoplot) is still experimental.

## Parameters

::: {.definition-list}

* `columns: str | None = None`
  - The column to target. Currently, this needs to be a single column name.
* `rows: RowSelectExpr = None`
  - In conjunction with `columns=`, we can specify which of their rows should undergo
    formatting. The default is all rows, resulting in all rows in targeted columns being
    formatted. Alternatively, we can supply a row index, a list of row indices, a Narwhals
    expression such as `nw.col("x") > 0`, or (for Polars DataFrames) a Polars expression such as
    `pl.col("x") > 0`.
* `plot_type: PlotType = "line"`
  - Nanoplots can either take the form of a line plot (using `"line"`), a bar plot (with
    `"bar"`), or a box plot (with `"boxplot"`). A line plot, by default, contains layers for a
    data line, data points, and a data area. With a bar plot, the always visible layer is that
    of the data bars. A box plot summarizes the distribution of each row's values (see the Box
    plots section below); like bar plots, box plots don't use *x* values.
* `plot_height: str = "2em"`
  - The height of the nanoplots. The default here is a sensible value of `"2em"`.
* `missing_vals: MissingVals = "gap"`
  - If missing values are encountered within the input data, there are four strategies
    available for their handling: (1) `"gap"` will show data gaps at the sites of missing data,
    where data lines will have discontinuities and bar plots will have missing bars; (2)
    `"marker"` will behave like `"gap"` but show prominent visual marks at the missing data
    locations; (3) `"zero"` will replace missing values with zero values; and (4) `"remove"`
    will remove any incoming missing values. Box plots leave missing values out, unless
    `"zero"` is used. These strategies apply to missing *y* values. In a line plot with paired
    *x* and *y* values, a missing *x* value is always removed along with its *y* value,
    whichever strategy is used.
* `autoscale: bool = False`
  - Using `autoscale=True` will ensure that the bounds of all nanoplots produced are based on
    the limits of data combined from all input rows. This will result in a shared scale across
    all of the nanoplots (for *y*- and *x*-axis data), which is useful in those cases where the
    nanoplot data should be compared across rows. Box plots always share a scale.
* `reference_line: str | float | PlExpr | Callable[[list[float]], float] | None = None`
  - A reference line requires a single input to define the line. It could be a numeric value,
    applied to all nanoplots generated. Or, the input can be one of the following for generating
    the line from the underlying data: (1) `"mean"`, (2) `"median"`, (3) `"min"`, (4)
    `"max"`, (5) `"q1"`, (6) `"q3"`, (7) `"first"`, or (8) `"last"`. The quartiles (`"q1"`
    and `"q3"`) are interpolated between data values, as with the default method of R's
    `quantile()`. For any other statistic, the line can be computed with a Polars expression on
    `pl.element()` (like `pl.element().quantile(0.9)`), which is evaluated with the values of
    the nanoplot as the elements of a list, or with a function that takes a list of the values
    and returns a number. Missing values are left out of the values that keywords,
    expressions, and functions are computed from (and with single-value plots, these are the
    values of all of the rows).
* `reference_area: list[Any] | None = None`
  - A reference area requires a list of two values for defining bottom and top boundaries (in
    the *y* direction) for a rectangular area. Each value can be any of those that
    `reference_line=` takes: a numeric value, one of the keywords (`"mean"`, `"median"`,
    `"min"`, `"max"`, `"q1"`, `"q3"`, `"first"`, or `"last"`), a Polars expression on
    `pl.element()`, or a function of the values. Input can either be a list or a tuple with two
    elements.
* `expand_x: list[int] | list[float] | list[int | float] | None = None`
  - Should you need to have plots expand in the *x* direction, provide one or more values to
    `expand_x=`. Any values provided that are outside of the range of *x*-value data provided to
    the plot will result in a *x*-scale expansion.
* `expand_y: list[int] | list[float] | list[int | float] | None = None`
  - Similar to `expand_x=`, one can have plots expand in the *y* direction. To make this happen,
    provide one or more values to `expand_y=`. If any of the provided values are outside of the
    range of *y*-value data provided, the plot will result in a *y*-scale expansion.
* `options: dict[str, Any] | None = None`
  - By using the [`nanoplot_options()`](nanoplot_options.md#great_tables.nanoplot_options) helper function here,
    you can alter the layout and styling of the nanoplots in the new column.
* `alt: str | FromColumn | None = None`
  - Alternative text for the nanoplots, which screen readers announce in place of the plot. By
    default, each nanoplot is described by a summary of its values (e.g., `"Line plot of 8 values from 12.0 to 47.0, ending at 30.0"`). A string replaces that summary, with any `{x}`
    replaced by it (e.g., `"Weekly sales: {x}"`), and
    [`from_column()`](from_column.md#great_tables.from_column) takes each row's text from a column.

:::

## Returns

::: {.definition-list}

* `GT`
  - The GT object is returned. This is the same object that the method is called on so that we
    can facilitate method chaining.

:::

## Compatibility Of Formatting Function With Data Values

[`fmt_nanoplot()`](GT.fmt_nanoplot.md#great_tables.GT.fmt_nanoplot) is compatible with body cells that hold
numbers, lists of numbers (as found in the list columns of Pandas and Polars DataFrames),
strings of numbers separated by spaces or commas, and dictionaries of `"x"` and `"y"` lists. A
string with values that aren't numbers (other than `"NA"` for a missing value) raises an error.
Any other types of body cells are ignored during formatting. This is to say that cells of
incompatible data types may be targeted, but there will be no attempt to format them, so a
boolean value like `True` is left as it is.

An ignored cell keeps the output of any formatter applied to it earlier, which means that a
column with mixed types can be formatted by several formatters in turn. A missing cell is left
unformatted as well, and it can be replaced with
[`sub_missing()`](GT.sub_missing.md#great_tables.GT.sub_missing), while missing values within a cell are handled
as set in `missing_vals=`. Nanoplots are only available in HTML output, and rendering a table
with them as LaTeX raises an error.

## Compatibility Of Arguments With The `from_column()` Helper Function

[`from_column()`](from_column.md#great_tables.from_column) can be used with the `alt=` argument of
[`fmt_nanoplot()`](GT.fmt_nanoplot.md#great_tables.GT.fmt_nanoplot) to obtain the alternative text of each row
from a column in the table, so that every nanoplot can be described in its own way (perhaps to
state a trend that the default description doesn't capture). The column needs to hold strings
(or values that can be converted to strings), and the `fn=` argument of
[`from_column()`](from_column.md#great_tables.from_column) can transform them first.

A missing value in the column gives that row's nanoplot its default description. The column with
the alternative text can be hidden from the final display with
[`cols_hide()`](GT.cols_hide.md#great_tables.GT.cols_hide). The other arguments of this method don't support
[`from_column()`](from_column.md#great_tables.from_column), and Narwhals or Polars expressions (like
`pl.col("name")`) can't be used in place of it.

## Details

Nanoplots try to show individual data with reasonably good visibility. Interactivity is included
as a basic feature so one can hover over the data points and vertical guides will display the
value ascribed to each data point. Because **Great Tables** knows all about numeric formatting,
values will be compactly formatted so as to not take up valuable real estate.

While basic customization options are present in [fmt\_nanoplot()](GT.fmt_nanoplot.md#great_tables.GT.fmt_nanoplot), many more opportunities for
customizing nanoplots on a more granular level are possible with the aforementioned
[`nanoplot_options()`](nanoplot_options.md#great_tables.nanoplot_options) helper function. With that, layers of
the nanoplots can be selectively removed and the aesthetics of the remaining plot components can
be modified.

## Box Plots

With `plot_type="boxplot"`, each row's values are summarized as a horizontal box-and-whisker
diagram. The box spans the first to the third quartile (with a line at the median), and the
whiskers extend to the most extreme values within 1.5 times the interquartile range of the box;
any values beyond the whiskers are outliers. Rows with fewer than 20 values show every value as
a faint point, and rows with more show only their outliers. All of the box plots share a scale,
so they can be compared across rows, and hovering over a box shows its statistics.

A reference line or area is drawn vertically, with keywords (e.g., `"mean"`), expressions, and
functions computed from each row's values, and `expand_y=` extends the (horizontal) scale. In
[`nanoplot_options()`](nanoplot_options.md#great_tables.nanoplot_options), `data_bar_stroke_color=` and
`data_bar_stroke_width=` style the box and whiskers, `data_point_radius=` sets the box's
thickness (six times the radius), `show_data_points=False` hides the points, and
`y_val_fmt_fn=` formats the statistics.

## Examples

Let's create a nanoplot from a Polars DataFrame containing multiple numbers per cell. The
numbers are represented here as strings, where spaces separate the values, and the same values
are present in two columns: `lines` and `bars`. We will use the [fmt\_nanoplot()](GT.fmt_nanoplot.md#great_tables.GT.fmt_nanoplot) method twice
to create a line plot and a bar plot from the data in their respective columns.

```{.python .cell-code}
from great_tables import GT
import polars as pl

random_numbers_df = pl.DataFrame(
    {
        "i": range(1, 5),
        "lines": [
            "20 23 6 7 37 23 21 4 7 16",
            "2.3 6.8 9.2 2.42 3.5 12.1 5.3 3.6 7.2 3.74",
            "-12 -5 6 3.7 0 8 -7.4",
            "2 0 15 7 8 10 1 24 17 13 6",
        ],
    }
).with_columns(bars=pl.col("lines"))

(
    GT(random_numbers_df, rowname_col="i")
    .fmt_nanoplot(columns="lines")
    .fmt_nanoplot(columns="bars", plot_type="bar")
)
```

*\[Rich HTML output --- view on the documentation site\]*

We can always represent the input DataFrame in a different way (with list columns) and
[fmt\_nanoplot()](GT.fmt_nanoplot.md#great_tables.GT.fmt_nanoplot) will still work. While the input data is the same as in the previous example,
we'll take the opportunity here to add a reference line and a reference area to the line plot
and also to the bar plot.

```{.python .cell-code}
random_numbers_df = pl.DataFrame(
    {
        "i": range(1, 5),
        "lines": [
            { "val": [20.0, 23.0, 6.0, 7.0, 37.0, 23.0, 21.0, 4.0, 7.0, 16.0] },
            { "val": [2.3, 6.8, 9.2, 2.42, 3.5, 12.1, 5.3, 3.6, 7.2, 3.74] },
            { "val": [-12.0, -5.0, 6.0, 3.7, 0.0, 8.0, -7.4] },
            { "val": [2.0, 0.0, 15.0, 7.0, 8.0, 10.0, 1.0, 24.0, 17.0, 13.0, 6.0] },
        ],
    }
).with_columns(bars=pl.col("lines"))

(
    GT(random_numbers_df, rowname_col="i")
    .fmt_nanoplot(
        columns="lines",
        reference_line="mean",
        reference_area=["min", "q1"]
    )
    .fmt_nanoplot(
        columns="bars",
        plot_type="bar",
        reference_line="max",
        reference_area=["max", "median"])
)
```

*\[Rich HTML output --- view on the documentation site\]*

For a statistic that the keywords don't cover, a Polars expression on `pl.element()` computes
the reference line or the bounds of the reference area from each row's values. Here, the
reference area spans one standard deviation on either side of the mean.

```{.python .cell-code}
mean, sd = pl.element().mean(), pl.element().std()

(
    GT(random_numbers_df.select("i", "lines"), rowname_col="i")
    .fmt_nanoplot(columns="lines", reference_line="mean", reference_area=[mean - sd, mean + sd])
)
```

*\[Rich HTML output --- view on the documentation site\]*

Here's an example to adjust some of the options using
[`nanoplot_options()`](nanoplot_options.md#great_tables.nanoplot_options).

```{.python .cell-code}
from great_tables import nanoplot_options

(
    GT(random_numbers_df, rowname_col="i")
    .fmt_nanoplot(
        columns="lines",
        reference_line="mean",
        reference_area=["min", "q1"],
        options=nanoplot_options(
            data_point_radius=8,
            data_point_stroke_color="black",
            data_point_stroke_width=2,
            data_point_fill_color="white",
            data_line_type="straight",
            data_line_stroke_color="brown",
            data_line_stroke_width=2,
            data_area_fill_color="orange",
            vertical_guide_stroke_color="green",
        ),
    )
    .fmt_nanoplot(
        columns="bars",
        plot_type="bar",
        reference_line="max",
        reference_area=["max", "median"],
        options=nanoplot_options(
            data_bar_stroke_color="gray",
            data_bar_stroke_width=2,
            data_bar_fill_color="orange",
            data_bar_negative_stroke_color="blue",
            data_bar_negative_stroke_width=1,
            data_bar_negative_fill_color="lightblue",
            reference_line_color="pink",
            reference_area_fill_color="bisque",
            vertical_guide_stroke_color="blue",
        ),
    )
)
```

*\[Rich HTML output --- view on the documentation site\]*

Single-value bar plots and line plots can be made with [fmt\_nanoplot()](GT.fmt_nanoplot.md#great_tables.GT.fmt_nanoplot). These run in the
horizontal direction, which is ideal for tabular presentation. The key thing here is that
[fmt\_nanoplot()](GT.fmt_nanoplot.md#great_tables.GT.fmt_nanoplot) expects a column of numeric values. These plots are meant for comparison
across rows so the method automatically scales the horizontal bars to facilitate this type of
display. The following example shows how [fmt\_nanoplot()](GT.fmt_nanoplot.md#great_tables.GT.fmt_nanoplot) can be used to create single-value bar
and line plots.

```{.python .cell-code}
single_vals_df = pl.DataFrame(
    {
        "i": range(1, 6),
        "bars": [4.1, 1.3, -5.3, 0, 8.2],
        "lines": [12.44, 6.34, 5.2, -8.2, 9.23]
    }
)
(
    GT(single_vals_df, rowname_col="i")
    .fmt_nanoplot(columns="bars", plot_type="bar")
    .fmt_nanoplot(columns="lines", plot_type="line")
)
```

*\[Rich HTML output --- view on the documentation site\]*

Box plots are a good way to compare distributions across rows. Here, we collect the horsepower
ratings of the cars in the [gtcars](data.gtcars.md#great_tables.data.gtcars) dataset by body style and show each group as a box plot (all
of them on the same scale). Hover over any box to see its quartiles and whiskers.

```{.python .cell-code}
from great_tables import data

hp_by_body_style = (
    data.pl.gtcars
    .group_by("bdy_style")
    .agg(n=pl.len(), hp=pl.col("hp"))
    .sort("bdy_style")
)

(
    GT(hp_by_body_style, rowname_col="bdy_style")
    .fmt_nanoplot(columns="hp", plot_type="boxplot")
    .cols_label(n="Cars", hp="Horsepower")
)
```

*\[Rich HTML output --- view on the documentation site\]*
