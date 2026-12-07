# style.fill

A style specification for the background fill of targeted cells.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_styles.py#L399-L481)

``` python
style.fill(color)
```

A background color draws the eye: it can mark the rows that matter, set a column apart, or show what a value means (red for a loss, say). The [style.fill()](../reference/style.fill.md#great_tables.style.fill) class gives targeted cells a background color, for use in the `style=` argument of [`tab_style()`](../reference/GT.tab_style.md#great_tables.GT.tab_style), with the cells chosen by its `locations=`.

The `color=` argument takes any CSS color (a name like `"lightyellow"`, a hexadecimal code, or an `rgb()` value), or the colors in a column of the data, with [`from_column()`](../reference/from_column.md#great_tables.from_column) or a Polars expression, so that each cell gets the color in its row. Unless a text color is also set for the cells (with [`style.text()`](../reference/style.text.md#great_tables.style.text)), the text is given a light or a dark color to stand out against the fill, so that `"red"` gets light text and `"yellow"` dark text.

A fill can be combined with other styles by giving [tab_style()](../reference/GT.tab_style.md#great_tables.GT.tab_style) a list, as in `[style.fill("lightyellow"), style.text(weight="bold")]`. To color cells along a scale by their values, use [`data_color()`](../reference/GT.data_color.md#great_tables.GT.data_color) instead, and to color whole parts of the table (like the column labels), use the background options of [`tab_options()`](../reference/GT.tab_options.md#great_tables.GT.tab_options). The User Guide has more on this in [Styling the Table Body](../user-guide/styling-the-table-body.md).

## Parameters

`color: str | ColumnExpr`  
The color to use for the cell background fill. This can be any valid CSS color value, such as a hex code, a named color, or an RGB value. It can also take its values from a column, with [`from_column()`](../reference/from_column.md#great_tables.from_column) (or, for a Polars DataFrame, a Polars expression), so that each targeted cell gets the color in its row.

## Returns

`CellStyleFill`  
A CellStyleFill object, which is used for a `style=` argument if specifying a cell fill value.

## Examples

Here, [style.fill()](../reference/style.fill.md#great_tables.style.fill) gives the rows with a `num` value above `100` a light yellow background.

``` python
from great_tables import GT, exibble, loc, style

(
    GT(exibble[["num", "char", "fctr"]].head(6))
    .tab_style(
        style=style.fill(color="lightyellow"),
        locations=loc.body(rows=lambda df: df["num"] > 100),
    )
)
```

| num    | char    | fctr  |
|--------|---------|-------|
| 0.1111 | apricot | one   |
| 2.222  | banana  | two   |
| 33.33  | coconut | three |
| 444.4  | durian  | four  |
| 5550.0 | None    | five  |
| None   | fig     | six   |

The color can also come from a column of the data, with [`from_column()`](../reference/from_column.md#great_tables.from_column). Here, each `color` cell is filled with the color it names, and the `color` column is then hidden from the table.

``` python
import polars as pl
from great_tables import GT, from_column, loc, style

df = pl.DataFrame(
    {"fruit": ["apple", "banana", "plum"], "color": ["#F8C9C9", "#FFF3B0", "#D9C8F0"]}
)

(
    GT(df)
    .tab_style(
        style=style.fill(color=from_column("color")),
        locations=loc.body(columns="fruit"),
    )
    .cols_hide(columns="color")
)
```

| fruit  |
|--------|
| apple  |
| banana |
| plum   |

See [`GT.tab_style()`](../reference/GT.tab_style.md#great_tables.GT.tab_style) for more examples.
