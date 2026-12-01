# Styling the Table Body

Visual styling helps draw attention to important values and makes patterns in your data easier to spot. **Great Tables** provides a flexible system for applying fills, borders, and text styles to cells in the table body. This page covers the fundamentals of cell-level styling, from targeting specific cells to using column values and expressions to drive dynamic styles.

Targeted styling is most effective when used sparingly to draw attention to specific values (outliers, thresholds, or key comparisons). Overusing color and borders can make a table harder to read rather than easier. A good rule of thumb: if everything is highlighted, nothing is. Start with the most important insight you want the reader to take away, and style just enough to guide their eye there.

**Great Tables** can add styles (like color, text properties, and borders) on many different parts of the displayed table. The following set of examples shows how to set styles on the body of the table, where the data cells are located.

For the examples on this page, we'll use the included [gibraltar](../reference/data.gibraltar.md#great_tables.data.gibraltar) weather dataset (as a **Polars** DataFrame) to set up a [GT](../reference/GT.md#great_tables.GT) object.

``` python
import polars as pl
from great_tables import GT, data, from_column, loc, style

weather_head = data.pl.gibraltar.head().select(
    "date", "time", "temp", "humidity", "wind_speed", "pressure"
)

gt_weather = GT(weather_head)
```

> **Note**
>
> When using Great Tables with VS Code, the IDE suppresses some forms of table styling displayed in notebooks. For example, border styles might not appear. Use `.show("browser")` to see the styled GT table in a separate browser window.

## Style Basics

We use the [tab_style()](../reference/GT.tab_style.md#great_tables.GT.tab_style) method in combination with [loc.body()](../reference/loc.body.md#great_tables.loc.body) to set styles on cells of data in the table body. For example, the table-making code below applies a yellow background color to specific cells.

``` python
gt_weather.tab_style(
    style=style.fill(color="yellow"),
    locations=loc.body(columns="temp", rows=[1, 2])
)
```

| date       | time  | temp | humidity | wind_speed | pressure |
|------------|-------|------|----------|------------|----------|
| 2023-05-01 | 00:20 | 18.9 | 0.68     | 6.7        | 1015.2   |
| 2023-05-01 | 00:50 | 18.9 | 0.73     | 7.2        | 1015.2   |
| 2023-05-01 | 01:20 | 17.8 | 0.77     | 6.7        | 1014.6   |
| 2023-05-01 | 01:50 | 18.9 | 0.73     | 6.7        | 1014.6   |
| 2023-05-01 | 02:20 | 18.9 | 0.68     | 6.7        | 1014.6   |

There are two important arguments to [tab_style()](../reference/GT.tab_style.md#great_tables.GT.tab_style): `style=` and `locations=`. We are calling a specific function for each of these:

- [style.fill()](../reference/style.fill.md#great_tables.style.fill): the type of style to apply. In this case the *fill* (or background color).
- [loc.body()](../reference/loc.body.md#great_tables.loc.body): the area we want to style. In this case, it's the table body with specific columns and rows specified.

In addition to [style.fill()](../reference/style.fill.md#great_tables.style.fill), several other styling functions exist. We'll look at styling borders and text in the following sections.

### Customizing Borders

Let's use [style.borders()](../reference/style.borders.md#great_tables.style.borders) to place borders around targeted cells. In this next example, the table has a red dashed border above two rows.

``` python
gt_weather.tab_style(
    style=style.borders(sides="top", color="red", style="dashed", weight="3px"),
    locations=loc.body(rows=[1, 2])
)
```

| date       | time  | temp | humidity | wind_speed | pressure |
|------------|-------|------|----------|------------|----------|
| 2023-05-01 | 00:20 | 18.9 | 0.68     | 6.7        | 1015.2   |
| 2023-05-01 | 00:50 | 18.9 | 0.73     | 7.2        | 1015.2   |
| 2023-05-01 | 01:20 | 17.8 | 0.77     | 6.7        | 1014.6   |
| 2023-05-01 | 01:50 | 18.9 | 0.73     | 6.7        | 1014.6   |
| 2023-05-01 | 02:20 | 18.9 | 0.68     | 6.7        | 1014.6   |

The red dashed border appears above rows 1 and 2, providing a visual separator. You can control the side (`"top"`, `"bottom"`, `"left"`, `"right"`), color, style, and weight of the border.

### Customizing Text

We can style text by using the [style.text()](../reference/style.text.md#great_tables.style.text) function. This gives us many customization possibilities for any text we target. For example, the `humidity` column below has green, bolded text in a custom font.

``` python
gt_weather.tab_style(
    style=style.text(color="green", font="Times New Roman", weight="bold"),
    locations=loc.body(columns="humidity")
)
```

| date       | time  | temp | humidity | wind_speed | pressure |
|------------|-------|------|----------|------------|----------|
| 2023-05-01 | 00:20 | 18.9 | 0.68     | 6.7        | 1015.2   |
| 2023-05-01 | 00:50 | 18.9 | 0.73     | 7.2        | 1015.2   |
| 2023-05-01 | 01:20 | 17.8 | 0.77     | 6.7        | 1014.6   |
| 2023-05-01 | 01:50 | 18.9 | 0.73     | 6.7        | 1014.6   |
| 2023-05-01 | 02:20 | 18.9 | 0.68     | 6.7        | 1014.6   |

The `humidity` column text appears in green, bold, and in the Times New Roman font. The [style.text()](../reference/style.text.md#great_tables.style.text) function supports additional options like `size=`, `style=` (italic), and `decorate=` (underline, line-through).

## Column-Based Styles

In addition to setting styles to specific values (e.g., a `"yellow"` background fill), you can also use parameter values from table columns to specify styles. The way to do this is to use the [from_column()](../reference/from_column.md#great_tables.from_column) helper function to access those values.

Column-based styling is powerful because it lets the data itself drive the visual presentation. Instead of manually specifying which cells to highlight, you define a rule and let it apply automatically. This is especially valuable for tables that are regenerated with updated data, since the styling adapts without any code changes.

``` python
df = pl.DataFrame({"x": [1, 2], "background": ["lightyellow", "lightblue"]})

(
    GT(df)
    .tab_style(
        style=style.fill(color=from_column(column="background")),
        locations=loc.body(columns="x")
    )
)
```

| x   | background  |
|-----|-------------|
| 1   | lightyellow |
| 2   | lightblue   |

Notice that in the code above, we used values from the `background` column to specify the fill color for each styled row.

In the next few sections, we'll first show how this combines nicely with the [cols_hide()](../reference/GT.cols_hide.md#great_tables.GT.cols_hide) method, then we'll demonstrate how to use **Polars** expressions to do everything much more simply.

### Combining Styling with `cols_hide()`

One common approach is to specify a style from a column, and then hide that column in the final output. For example, we can add a background column to our [gibraltar](../reference/data.gibraltar.md#great_tables.data.gibraltar) data:

``` python
color_map = {
    True: "lightyellow",
    False: "lightblue"
}

with_color = weather_head.with_columns(
    background=(pl.col("temp") > 18.5).replace_strict(color_map)
)

with_color
```

shape: (5, 7)

| date         | time    | temp | humidity | wind_speed | pressure | background    |
|--------------|---------|------|----------|------------|----------|---------------|
| str          | str     | f64  | f64      | f64        | f64      | str           |
| "2023-05-01" | "00:20" | 18.9 | 0.68     | 6.7        | 1015.2   | "lightyellow" |
| "2023-05-01" | "00:50" | 18.9 | 0.73     | 7.2        | 1015.2   | "lightyellow" |
| "2023-05-01" | "01:20" | 17.8 | 0.77     | 6.7        | 1014.6   | "lightblue"   |
| "2023-05-01" | "01:50" | 18.9 | 0.73     | 6.7        | 1014.6   | "lightyellow" |
| "2023-05-01" | "02:20" | 18.9 | 0.68     | 6.7        | 1014.6   | "lightyellow" |

Notice that the dataset now has a `background` column set to either `"lightyellow"` or `"lightblue"`, depending on whether `temp` is above `18.5`.

We can then use this `background` column to set the fill color of certain body cells, and then hide the `background` column since we don't need that in our finalized display table:

``` python
(
    GT(with_color)
    .tab_style(
        style=style.fill(color=from_column(column="background")),
        locations=loc.body(columns="temp")
    )
    .cols_hide(columns="background")
)
```

| date       | time  | temp | humidity | wind_speed | pressure |
|------------|-------|------|----------|------------|----------|
| 2023-05-01 | 00:20 | 18.9 | 0.68     | 6.7        | 1015.2   |
| 2023-05-01 | 00:50 | 18.9 | 0.73     | 7.2        | 1015.2   |
| 2023-05-01 | 01:20 | 17.8 | 0.77     | 6.7        | 1014.6   |
| 2023-05-01 | 01:50 | 18.9 | 0.73     | 6.7        | 1014.6   |
| 2023-05-01 | 02:20 | 18.9 | 0.68     | 6.7        | 1014.6   |

Note the two methods used above:

- [tab_style()](../reference/GT.tab_style.md#great_tables.GT.tab_style): uses [from_column()](../reference/from_column.md#great_tables.from_column) to set the color using the values of the `background` column.
- [cols_hide()](../reference/GT.cols_hide.md#great_tables.GT.cols_hide): prevents the `background` column from being displayed in the output.

### Using **Polars** Expressions

Styles can also be specified using **Polars** expressions. For example, the code below uses the `temp` column to set color to `"lightyellow"` or `"lightblue"`.

``` python
# A Polars expression defines color based on `temp`
temp_color = (
    pl.when(pl.col("temp") > 18.5)
    .then(pl.lit("lightyellow"))
    .otherwise(pl.lit("lightblue"))
)

gt_weather.tab_style(
    style=style.fill(color=temp_color),
    locations=loc.body("temp")
)
```

| date       | time  | temp | humidity | wind_speed | pressure |
|------------|-------|------|----------|------------|----------|
| 2023-05-01 | 00:20 | 18.9 | 0.68     | 6.7        | 1015.2   |
| 2023-05-01 | 00:50 | 18.9 | 0.73     | 7.2        | 1015.2   |
| 2023-05-01 | 01:20 | 17.8 | 0.77     | 6.7        | 1014.6   |
| 2023-05-01 | 01:50 | 18.9 | 0.73     | 6.7        | 1014.6   |
| 2023-05-01 | 02:20 | 18.9 | 0.68     | 6.7        | 1014.6   |

The Polars expression evaluates per row and produces a color string for each cell. This approach avoids creating and hiding an extra column, keeping the code concise.

### Using Functions

You can also use a function that takes the DataFrame and returns a Series with a style value for each row. This is shown below on a **Pandas** DataFrame, the Pandas version of the same weather data.

``` python
weather_head_pd = data.pd.gibraltar.head()[
    ["date", "time", "temp", "humidity", "wind_speed", "pressure"]
]

gt_weather_pd = GT(weather_head_pd)

def map_color(df):
    return (df["temp"] > 18.5).map(
        {True: "lightyellow", False: "lightblue"}
    )

gt_weather_pd.tab_style(
    style=style.fill(color=map_color),
    locations=loc.body("temp")
)
```

| date       | time  | temp | humidity | wind_speed | pressure |
|------------|-------|------|----------|------------|----------|
| 2023-05-01 | 00:20 | 18.9 | 0.68     | 6.7        | 1015.2   |
| 2023-05-01 | 00:50 | 18.9 | 0.73     | 7.2        | 1015.2   |
| 2023-05-01 | 01:20 | 17.8 | 0.77     | 6.7        | 1014.6   |
| 2023-05-01 | 01:50 | 18.9 | 0.73     | 6.7        | 1014.6   |
| 2023-05-01 | 02:20 | 18.9 | 0.68     | 6.7        | 1014.6   |

The function receives the full DataFrame and returns a Series of color values aligned with the rows. This pattern works well with Pandas when you want to derive styles from data logic without Polars expressions.

Each of the three approaches ([from_column()](../reference/from_column.md#great_tables.from_column) with [cols_hide()](../reference/GT.cols_hide.md#great_tables.GT.cols_hide), Polars expressions, and functions) has its strengths. Polars expressions are the most concise for Polars DataFrames and keep the styling logic self-contained. The [from_column()](../reference/from_column.md#great_tables.from_column) approach works with both Pandas and Polars backends but requires an extra column. Functions are the most flexible option for Pandas workflows. Choose whichever matches your data library and preference.

## Specifying Columns and Rows

### Using Polars Selectors

If you are using **Polars**, you can use column selectors and expressions for selecting specific columns and rows:

``` python
import polars.selectors as cs

gt_weather.tab_style(
    style=style.fill(color="yellow"),
    locations=loc.body(
        columns=cs.starts_with("te"),
        rows=pl.col("temp") > 18.5
    )
)
```

| date       | time  | temp | humidity | wind_speed | pressure |
|------------|-------|------|----------|------------|----------|
| 2023-05-01 | 00:20 | 18.9 | 0.68     | 6.7        | 1015.2   |
| 2023-05-01 | 00:50 | 18.9 | 0.73     | 7.2        | 1015.2   |
| 2023-05-01 | 01:20 | 17.8 | 0.77     | 6.7        | 1014.6   |
| 2023-05-01 | 01:50 | 18.9 | 0.73     | 6.7        | 1014.6   |
| 2023-05-01 | 02:20 | 18.9 | 0.68     | 6.7        | 1014.6   |

See [Column Selection](column-selection.md) for details on selecting columns.

### Using a Function

For tools like **Pandas**, you can use a function (or lambda) to select rows. The function should take a DataFrame, and output a boolean Series. Columns can be selected with a function too, which receives each column name and returns `True` for the columns to keep.

``` python
gt_weather_pd.tab_style(
    style=style.fill(color="yellow"),
    locations=loc.body(
        columns=lambda col_name: col_name.startswith("te"),
        rows=lambda D: D["temp"] > 18.5,
    )
)
```

| date       | time  | temp | humidity | wind_speed | pressure |
|------------|-------|------|----------|------------|----------|
| 2023-05-01 | 00:20 | 18.9 | 0.68     | 6.7        | 1015.2   |
| 2023-05-01 | 00:50 | 18.9 | 0.73     | 7.2        | 1015.2   |
| 2023-05-01 | 01:20 | 17.8 | 0.77     | 6.7        | 1014.6   |
| 2023-05-01 | 01:50 | 18.9 | 0.73     | 6.7        | 1014.6   |
| 2023-05-01 | 02:20 | 18.9 | 0.68     | 6.7        | 1014.6   |

The function-based row selection gives you full flexibility: any callable that takes a DataFrame and returns a boolean Series can serve as a row filter.

## Multiple Styles and Locations

We can use a list within `style=` to apply multiple styles at once. For example, the code below sets fill and border styles on the same set of body cells.

``` python
gt_weather.tab_style(
    style=[style.fill(color="yellow"), style.borders(sides="all")],
    locations=loc.body(columns="temp", rows=[1, 2]),
)
```

| date       | time  | temp | humidity | wind_speed | pressure |
|------------|-------|------|----------|------------|----------|
| 2023-05-01 | 00:20 | 18.9 | 0.68     | 6.7        | 1015.2   |
| 2023-05-01 | 00:50 | 18.9 | 0.73     | 7.2        | 1015.2   |
| 2023-05-01 | 01:20 | 17.8 | 0.77     | 6.7        | 1014.6   |
| 2023-05-01 | 01:50 | 18.9 | 0.73     | 6.7        | 1014.6   |
| 2023-05-01 | 02:20 | 18.9 | 0.68     | 6.7        | 1014.6   |

Note that you can also pass a list to `locations=`!

``` python
gt_weather.tab_style(
    style=style.fill(color="yellow"),
    locations=[
        loc.body(columns="temp", rows=[1, 2]),
        loc.body(columns="wind_speed", rows=[0])
    ]
)
```

| date       | time  | temp | humidity | wind_speed | pressure |
|------------|-------|------|----------|------------|----------|
| 2023-05-01 | 00:20 | 18.9 | 0.68     | 6.7        | 1015.2   |
| 2023-05-01 | 00:50 | 18.9 | 0.73     | 7.2        | 1015.2   |
| 2023-05-01 | 01:20 | 17.8 | 0.77     | 6.7        | 1014.6   |
| 2023-05-01 | 01:50 | 18.9 | 0.73     | 6.7        | 1014.6   |
| 2023-05-01 | 02:20 | 18.9 | 0.68     | 6.7        | 1014.6   |

You can also combine **Polars** selectors with a row filtering expression, in order to select a combination of columns and rows.

``` python
gt_weather.tab_style(
    style=style.fill(color="yellow"),
    locations=loc.body(
        columns=cs.exclude(["date", "time"]),
        rows=pl.col("temp") == pl.col("temp").max()
    )
)
```

| date       | time  | temp | humidity | wind_speed | pressure |
|------------|-------|------|----------|------------|----------|
| 2023-05-01 | 00:20 | 18.9 | 0.68     | 6.7        | 1015.2   |
| 2023-05-01 | 00:50 | 18.9 | 0.73     | 7.2        | 1015.2   |
| 2023-05-01 | 01:20 | 17.8 | 0.77     | 6.7        | 1014.6   |
| 2023-05-01 | 01:50 | 18.9 | 0.73     | 6.7        | 1014.6   |
| 2023-05-01 | 02:20 | 18.9 | 0.68     | 6.7        | 1014.6   |

Lastly, you can use **Polars** selectors or expressions to conditionally select rows on a per-column basis.

``` python
gt_weather.tab_style(
    style=style.fill(color="yellow"),
    locations=loc.body(mask=cs.numeric().eq(cs.numeric().max())),
)
```

| date       | time  | temp | humidity | wind_speed | pressure |
|------------|-------|------|----------|------------|----------|
| 2023-05-01 | 00:20 | 18.9 | 0.68     | 6.7        | 1015.2   |
| 2023-05-01 | 00:50 | 18.9 | 0.73     | 7.2        | 1015.2   |
| 2023-05-01 | 01:20 | 17.8 | 0.77     | 6.7        | 1014.6   |
| 2023-05-01 | 01:50 | 18.9 | 0.73     | 6.7        | 1014.6   |
| 2023-05-01 | 02:20 | 18.9 | 0.68     | 6.7        | 1014.6   |

The `mask=` argument applies row/column logic jointly, highlighting only the cells where a column's value equals its own maximum (here, among the numeric columns). This is a powerful way to perform per-column conditional formatting in a single statement.

## Value-Driven Styling with `tab_style_body()`

While [tab_style()](../reference/GT.tab_style.md#great_tables.GT.tab_style) targets cells by their *position* (specific rows and columns), [tab_style_body()](../reference/GT.tab_style_body.md#great_tables.GT.tab_style_body) targets cells by their *values*. This is useful when you want to style cells that meet a condition without having to figure out which rows and columns contain those values ahead of time.

Three matching strategies are available, in order of precedence:

1.  `fn=`: a predicate function that receives each cell's value and returns `True` or `False`
2.  `pattern=`: a regex matched against the string representation of each cell
3.  `values=`: a list of exact values to match

### Highlighting Specific Values

The simplest use case involves passing a list of values, where any cell containing one of those values gets styled. These examples use a few columns of the [exibble](../reference/data.exibble.md#great_tables.data.exibble) dataset.

``` python
exibble_mini = data.pl.exibble.select("num", "char", "currency", "row", "group")

(
    GT(exibble_mini, rowname_col="row", groupname_col="group")
    .tab_style_body(
        style=style.fill(color="orange"),
        values=[49.95, 33.33],
    )
)
```

|       | num       | char       | currency |
|-------|-----------|------------|----------|
| grp_a |           |            |          |
| row_1 | 0.1111    | apricot    | 49.95    |
| row_2 | 2.222     | banana     | 17.95    |
| row_3 | 33.33     | coconut    | 1.39     |
| row_4 | 444.4     | durian     | 65100.0  |
| grp_b |           |            |          |
| row_5 | 5550.0    | None       | 1325.81  |
| row_6 | None      | fig        | 13.255   |
| row_7 | 777000.0  | grapefruit | None     |
| row_8 | 8880000.0 | honeydew   | 0.44     |

### Using a Predicate Function

For more flexibility, pass a function to `fn=`. The function receives the cell value and should return `True` to apply the style. Missing values (`NaN`, `NaT`, or `pd.NA`, depending on the DataFrame library and column type) reach your function as `None`, so `x is None` finds them.

``` python
(
    GT(exibble_mini, rowname_col="row", groupname_col="group")
    .tab_style_body(
        style=style.text(color="red"),
        fn=lambda x: x is None,
    )
    .sub_missing(missing_text="NA")
)
```

|       | num       | char       | currency |
|-------|-----------|------------|----------|
| grp_a |           |            |          |
| row_1 | 0.1111    | apricot    | 49.95    |
| row_2 | 2.222     | banana     | 17.95    |
| row_3 | 33.33     | coconut    | 1.39     |
| row_4 | 444.4     | durian     | 65100.0  |
| grp_b |           |            |          |
| row_5 | 5550.0    | NA         | 1325.81  |
| row_6 | NA        | fig        | 13.255   |
| row_7 | 777000.0  | grapefruit | NA       |
| row_8 | 8880000.0 | honeydew   | 0.44     |

The predicate function is the most flexible option. Here we style all numeric cells with a value under 50:

``` python
(
    GT(exibble_mini, rowname_col="row", groupname_col="group")
    .tab_style_body(
        style=style.fill(color="lightgreen"),
        fn=lambda x: x >= 0 and x < 50,
    )
)
```

|       | num       | char       | currency |
|-------|-----------|------------|----------|
| grp_a |           |            |          |
| row_1 | 0.1111    | apricot    | 49.95    |
| row_2 | 2.222     | banana     | 17.95    |
| row_3 | 33.33     | coconut    | 1.39     |
| row_4 | 444.4     | durian     | 65100.0  |
| grp_b |           |            |          |
| row_5 | 5550.0    | None       | 1325.81  |
| row_6 | None      | fig        | 13.255   |
| row_7 | 777000.0  | grapefruit | None     |
| row_8 | 8880000.0 | honeydew   | 0.44     |

If the function raises an exception for a cell (e.g., comparing a string with `>=`), that cell is silently skipped.

### Using a Regex Pattern

The `pattern=` argument matches against the string representation of each cell. Missing values are skipped.

``` python
(
    GT(exibble_mini, rowname_col="row", groupname_col="group")
    .tab_style_body(
        style=style.fill(color="lightyellow"),
        pattern="^[a-d]",
    )
)
```

|       | num       | char       | currency |
|-------|-----------|------------|----------|
| grp_a |           |            |          |
| row_1 | 0.1111    | apricot    | 49.95    |
| row_2 | 2.222     | banana     | 17.95    |
| row_3 | 33.33     | coconut    | 1.39     |
| row_4 | 444.4     | durian     | 65100.0  |
| grp_b |           |            |          |
| row_5 | 5550.0    | None       | 1325.81  |
| row_6 | None      | fig        | 13.255   |
| row_7 | 777000.0  | grapefruit | None     |
| row_8 | 8880000.0 | honeydew   | 0.44     |

### Scoping with `columns=` and `rows=`

You can restrict which cells are considered for matching by providing `columns=` and `rows=`, exactly as you would with [loc.body()](../reference/loc.body.md#great_tables.loc.body).

``` python
(
    GT(exibble_mini, rowname_col="row", groupname_col="group")
    .tab_style_body(
        style=style.fill(color="lightcyan"),
        fn=lambda x: x >= 0 and x < 50,
        columns="num",
    )
)
```

|       | num       | char       | currency |
|-------|-----------|------------|----------|
| grp_a |           |            |          |
| row_1 | 0.1111    | apricot    | 49.95    |
| row_2 | 2.222     | banana     | 17.95    |
| row_3 | 33.33     | coconut    | 1.39     |
| row_4 | 444.4     | durian     | 65100.0  |
| grp_b |           |            |          |
| row_5 | 5550.0    | None       | 1325.81  |
| row_6 | None      | fig        | 13.255   |
| row_7 | 777000.0  | grapefruit | None     |
| row_8 | 8880000.0 | honeydew   | 0.44     |

### Expanding matches with `targets=`

By default, only the matched cell itself is styled (`targets="cell"`). You can expand the styling to entire rows or columns that contain a match:

- `targets="row"`: style the full row of each match
- `targets="column"`: style the full column of each match
- `targets=["row", "column"]`: both

``` python
(
    GT(exibble_mini, rowname_col="row", groupname_col="group")
    .tab_style_body(
        style=style.fill(color="lightblue"),
        values=[49.95],
        targets="row",
    )
    .tab_style_body(
        style=style.fill(color="bisque"),
        values=[33.33],
        targets="column",
    )
)
```

|       | num       | char       | currency |
|-------|-----------|------------|----------|
| grp_a |           |            |          |
| row_1 | 0.1111    | apricot    | 49.95    |
| row_2 | 2.222     | banana     | 17.95    |
| row_3 | 33.33     | coconut    | 1.39     |
| row_4 | 444.4     | durian     | 65100.0  |
| grp_b |           |            |          |
| row_5 | 5550.0    | None       | 1325.81  |
| row_6 | None      | fig        | 13.255   |
| row_7 | 777000.0  | grapefruit | None     |
| row_8 | 8880000.0 | honeydew   | 0.44     |

### Projecting into the stub with `extents=`

When your table has a stub (row labels), you can extend the styling into it with `extents=["body", "stub"]`. This is especially useful with `targets="row"` to highlight an entire row including its label.

``` python
(
    GT(exibble_mini, rowname_col="row", groupname_col="group")
    .tab_style_body(
        style=style.fill(color="lightblue"),
        values=[49.95],
        targets="row",
        extents=["body", "stub"],
    )
)
```

|       | num       | char       | currency |
|-------|-----------|------------|----------|
| grp_a |           |            |          |
| row_1 | 0.1111    | apricot    | 49.95    |
| row_2 | 2.222     | banana     | 17.95    |
| row_3 | 33.33     | coconut    | 1.39     |
| row_4 | 444.4     | durian     | 65100.0  |
| grp_b |           |            |          |
| row_5 | 5550.0    | None       | 1325.81  |
| row_6 | None      | fig        | 13.255   |
| row_7 | 777000.0  | grapefruit | None     |
| row_8 | 8880000.0 | honeydew   | 0.44     |

## Learning More

The combination of [tab_style()](../reference/GT.tab_style.md#great_tables.GT.tab_style), [tab_style_body()](../reference/GT.tab_style_body.md#great_tables.GT.tab_style_body), location specifiers, and the various style functions gives you precise control over the visual presentation of your table body. Whether you are highlighting outliers, applying conditional formatting, or using column-driven styles, these tools let you communicate data insights through visual cues that complement the numeric values themselves.

The next page, [Styling the Whole Table](styling-the-whole-table.md), uses [tab_style()](../reference/GT.tab_style.md#great_tables.GT.tab_style) on the other parts of the table: the header, column labels, stub, and footer. To color many cells by their values, with a palette or a gradient rather than one style per condition, see [Colorizing with Data](colorizing-with-data.md).

For further reference, consult the API documentation:

- API Docs:
  - [tab_style()](../reference/GT.tab_style.md#great_tables.GT.tab_style)
  - [tab_style_body()](../reference/GT.tab_style_body.md#great_tables.GT.tab_style_body)
  - [`style.*` and `loc.*` functions](../reference/index.md#location-targeting-and-styling-classes)
  - [from_column()](../reference/from_column.md#great_tables.from_column)
