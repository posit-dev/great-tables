# style.borders

A style specification for cell borders.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_styles.py#L429-L524)

``` python
style.borders(
    sides="all",
    color="#000000",
    style="solid",
    weight="1px",
)
```

The [style.borders()](../reference/style.borders.md#great_tables.style.borders) class is to be used with the [`tab_style()`](../reference/GT.tab_style.md#great_tables.GT.tab_style) method, which itself allows for the setting of custom styles to one or more cells. The `sides` argument is where we define which borders should be modified (e.g., `"left"`, `"right"`, etc.). With that selection, the `color`, `style`, and `weight` of the selected borders can then be modified.

## Parameters

`sides: (     Literal["all", "top", "bottom", "left", "right"]     | list[Literal["all", "top", "bottom", "left", "right"]] ) = "all"`  
The border sides to be modified. Options include `"left"`, `"right"`, `"top"`, and `"bottom"`, or a list of them. For all borders surrounding the selected cells, we can use the `"all"` option (the default).

`color: str | ColumnExpr = "#000000"`  
The border `color` can be defined with any valid CSS color value, such as a hex code, a named color, or an RGB value. The default `color` value is `"#000000"` (black).

`style: str | ColumnExpr = "solid"`  
The border `style` can be one of either `"solid"` (the default), `"dashed"`, `"dotted"`, `"hidden"`, or `"double"`.

`weight: str | ColumnExpr = "1px"`  
The thickness of the borders, as a CSS length (e.g., `"2px"`, which the [`px()`](../reference/px.md#great_tables.px) helper function gives for `px(2)`). The default value for `weight` is `"1px"` and higher values will become more visually prominent.

## Returns

`CellStyleBorders`  
A CellStyleBorders object, which is used for a `style=` argument if specifying cell borders.

## Examples

Here, [style.borders()](../reference/style.borders.md#great_tables.style.borders) draws a thick red line below the third row, and dashed lines on either side of the `char` column's values.

``` python
from great_tables import GT, exibble, loc, style

(
    GT(exibble[["num", "char", "fctr"]].head(5))
    .tab_style(
        style=style.borders(sides="bottom", color="red", weight="3px"),
        locations=loc.body(rows=[2]),
    )
    .tab_style(
        style=style.borders(sides=["left", "right"], style="dashed"),
        locations=loc.body(columns="char"),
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

See [`GT.tab_style()`](../reference/GT.tab_style.md#great_tables.GT.tab_style) for more examples.
