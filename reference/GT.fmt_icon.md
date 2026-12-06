# GT.fmt_icon()

Use icons within a table's body cells.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_formats.py#L9457-L9699)

``` python
GT.fmt_icon(
    columns=None,
    rows=None,
    height=None,
    sep=" ",
    stroke_color=None,
    stroke_width=None,
    stroke_alpha=None,
    fill_color=None,
    fill_alpha=None,
    margin_left=None,
    margin_right=None,
    a11y="semantic",
)
```

Icons are a compact way to show categories, states, or directions in a table, like a city or a house for a type of municipality, a check mark for a passed test, or an arrow for a rising or falling value. The [`fmt_icon()`](../reference/GT.fmt_icon.md#great_tables.GT.fmt_icon) method replaces the icon names in the targeted cells with the icons themselves, drawing from the thousands of icons of Font Awesome (version 7).

A cell holds the short name of an icon, like `"star"` or `"city"`, and a cell can hold several names separated by commas (like `"hard-drive,clock"`), so that its icons are placed side by side with the string in `sep=` (a space by default) between them. Some icons come in both a regular and a solid style, and for these the regular icon is used, though a full name like `"fas fa-star"` (or `"far fa-star"`) can be given to choose the style, and earlier names for icons are accepted as well (so `"user-large"` gives the `"user"` icon).

The icons are 1em tall by default, the height of a line of text, and `height=` can make them larger or smaller (as with `height="2em"`). Their fill color follows the color of the text unless one is set in `fill_color=`, either as a single color for all icons or as a dictionary that maps icon names to colors (like `{"arrow-up": "green", "arrow-down": "red"}`), and they can also be given an outline with `stroke_color=` and `stroke_width=`, transparency with `fill_alpha=` and `stroke_alpha=`, and space around them with `margin_left=` and `margin_right=`. The icons are drawn as inline SVG, and the icon data is included in **Great Tables**, so no web requests are made to get them.

Each icon is named after its Font Awesome label (so `"circle-check"` is announced by screen readers as "Circle Check", and the label is shown as a tooltip), while `a11y="decorative"` hides the icons from screen readers, for icons whose meaning is already given in text. The [*Icons in Cells*](../user-guide/more-formatting.md#icons-in-cells) section of the **User Guide** has more on this method, and the [*Images, Icons, Flags, and Nanoplots*](../user-guide/accessibility.md#images-icons-flags-and-nanoplots) section covers the accessibility of the icons. Font Awesome Free icons are licensed under CC BY 4.0 (<https://fontawesome.com/license/free>).

## Parameters

`columns: SelectExpr = None`  
The columns to target. Can either be a single column name or a series of column names provided in a list.

`rows: RowSelectExpr = None`  
In conjunction with `columns=`, we can specify which of their rows should undergo formatting. The default is all rows, resulting in all rows in targeted columns being formatted. Alternatively, we can supply a row index, a list of row indices, or (for Polars DataFrames) a Polars expression such as `pl.col("x") > 0`.

`height: str | None = None`  
The absolute height of the icon in the table cell. By default, this is set to "1em".

`sep: str = " "`  
In the output of icons within a body cell, `sep=` provides the separator between each icon.

`stroke_color: str | None = None`  
The icon stroke is essentially the outline of the icon. The color of the stroke can be modified by applying a single color here. If not provided then no stroke is drawn.

`stroke_width: str | int | None = None`  
The `stroke_width=` option allows for setting the width of the icon outline stroke. By default, the stroke width is very small at "1px" so a size adjustment here can sometimes be useful. If an integer value is provided then it is assumed to be in pixels.

`stroke_alpha: float | None = None`  
The level of transparency for the icon stroke can be controlled with a decimal value between `0` and `1`.

`fill_color: str | dict[str, str] | None = None`  
The fill color of the icon can be set with `fill_color=`; providing a single color here will change the color of the fill but not of the icon's 'stroke' or outline (use `stroke_color=` to modify that). A dictionary comprising the icon names with corresponding fill colors can alternatively be used here (e.g., `{"circle-check": "green", "circle-xmark": "red"}`). If nothing is provided then the default value of `"currentColor"` is applied so that the fill matches the color of the parent HTML element's color attribute.

`fill_alpha: float | None = None`  
The level of transparency for the icon fill can be controlled with a decimal value between `0` and `1`.

`margin_left: str | None = None`  
The length value for the margin that's to the left of the icon. By default, `"auto"` is used for this but if space is needed on the left-hand side then a length of `"0.2em"` is recommended as a starting point.

`margin_right: str | None = None`  
The length value for the margin right of the icon. By default, `"auto"` is used but if space is needed on the right-hand side then a length of `"0.2em"` is recommended as a starting point.

`a11y: Literal["semantic", "decorative", "none"] = "semantic"`  
The accessibility mode of the icons. With `"semantic"` (the default) each icon is given its Font Awesome label as a name (an `aria-label` and a `<title>`) and `role="img"`, so that screen readers announce it. With `"decorative"` the icons are hidden from screen readers (with `aria-hidden="true"`), and with `"none"` no accessibility attributes are added.

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Compatibility Of Formatting Function With Data Values

[`fmt_icon()`](../reference/GT.fmt_icon.md#great_tables.GT.fmt_icon) is compatible with body cells that hold strings (as found in the string columns of Pandas and Polars DataFrames), and every string is taken to be one or more icon names. A name that isn't that of a Font Awesome icon raises an error. Any other types of body cells are ignored during formatting. This is to say that cells of incompatible data types may be targeted, but there will be no attempt to format them, so a number like `12` is left as it is.

An ignored cell keeps the output of any formatter applied to it earlier, which means that a column with mixed types can be formatted by several formatters in turn. Missing values are left unformatted as well, and they can be replaced with [`sub_missing()`](../reference/GT.sub_missing.md#great_tables.GT.sub_missing). The icons are only shown in HTML output, since this method isn't implemented for LaTeX output (where it leaves the icon names as they are, with a warning).

## Examples

For this first example of generating icons with [fmt_icon()](../reference/GT.fmt_icon.md#great_tables.GT.fmt_icon), let's make a simple DataFrame that has two columns of Font Awesome icon names. We separate multiple icons per cell with commas. By default, the icons are 1 em in height; we're going to make the icons slightly larger here (so we can see the fine details of them) by setting height = "4em".

``` python
import pandas as pd
from great_tables import GT

animals_foods_df = pd.DataFrame(
    {
        "animals": ["hippo", "fish,spider", "mosquito,locust,frog", "dog,cat", "kiwi-bird"],
        "foods": ["bowl-rice", "egg,pizza-slice", "burger,lemon,cheese", "carrot,hotdog", "bacon"],
    }
)

(
    GT(animals_foods_df)
    .fmt_icon(
        columns=["animals", "foods"],
        height="4em"
    )
    .cols_align(
        align="center",
        columns=["animals", "foods"]
    )
)
```

| animals               | foods                |
|-----------------------|----------------------|
| Hippo                 | Bowl Rice            |
| Fish Spider           | Egg Pizza Slice      |
| Mosquito Locust Frog  | Burger Lemon Cheese  |
| Dog Cat               | Carrot Hotdog        |
| Kiwi Bird             | Bacon                |

Let's take a few rows from the towny dataset and make it so the `csd_type` column contains *Font Awesome* icon names (we want only the `"city"` and `"house-chimney"` icons here). After using [fmt_icon()](../reference/GT.fmt_icon.md#great_tables.GT.fmt_icon) to format the `csd_type` column, we get icons that are representative of the two categories of municipality for this subset of data.

``` python
import polars as pl
from great_tables import data

towny_mini = (
    data.pl.towny[[323, 14, 26, 235]]
    .select(["name", "csd_type", "population_2021"])
    .with_columns(
       csd_type = pl.when(pl.col("csd_type") == "town")
       .then(pl.lit("house-chimney"))
       .otherwise(pl.lit("city"))
    )
)

(
   GT(towny_mini)
   .fmt_integer(columns="population_2021")
   .fmt_icon(columns="csd_type")
   .cols_label(
       csd_type="",
       name="City/Town",
       population_2021="Population"
   )
)
```

| City/Town |                | Population |
|-----------|----------------|------------|
| Sarnia    | City           | 72,047     |
| Arnprior  | House Chimney  | 9,629      |
| Barrie    | City           | 147,829    |
| Milton    | House Chimney  | 132,979    |

A fairly common thing to do with icons in tables is to indicate whether a quantity is either higher or lower than another. Up and down arrow symbols can serve as good visual indicators for this purpose. We can make use of the `"arrow-up"` and `"arrow-down"` icons here. As those strings are available in the `dir` column of the table derived from the [sp500](../reference/data.sp500.md#great_tables.data.sp500) dataset, [fmt_icon()](../reference/GT.fmt_icon.md#great_tables.GT.fmt_icon) can be used. We set the `fill_color` argument with a dictionary that indicates which color should be used for each icon.

``` python
from great_tables import data

sp500_mini = (
    data.pl.sp500
    .head(10)
    .select(["date", "open", "close"])
    .sort("date", descending=False)
    .with_columns(
        dir = pl.when(pl.col("close") >= pl.col("open")).then(
            pl.lit("arrow-up")).otherwise(pl.lit("arrow-down"))
    )
)

(
    GT(sp500_mini, rowname_col="date")
    .fmt_icon(
        columns="dir",
        fill_color={"arrow-up": "green", "arrow-down": "red"}
    )
    .cols_label(
        open="Opening Value",
        close="Closing Value",
        dir=""
    )
    .opt_stylize(style=1, color="gray")
)
```

|            | Opening Value | Closing Value |             |
|------------|---------------|---------------|-------------|
| 2025-12-17 | 6802.8799     | 6721.4302     | Arrow Down  |
| 2025-12-18 | 6778.0601     | 6774.7598     | Arrow Down  |
| 2025-12-19 | 6792.6201     | 6834.5        | Arrow Up    |
| 2025-12-22 | 6865.21       | 6878.4902     | Arrow Up    |
| 2025-12-23 | 6872.4102     | 6909.79       | Arrow Up    |
| 2025-12-24 | 6904.9102     | 6932.0498     | Arrow Up    |
| 2025-12-26 | 6936.02       | 6929.9399     | Arrow Down  |
| 2025-12-29 | 6903.6001     | 6905.7402     | Arrow Up    |
| 2025-12-30 | 6900.4399     | 6896.2402     | Arrow Down  |
| 2025-12-31 | 6898.8198     | 6845.5        | Arrow Down  |
