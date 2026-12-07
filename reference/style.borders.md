# style.borders

A style specification for cell borders.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_styles.py#L490-L599)

``` python
style.borders(
    sides="all",
    color="#000000",
    style="solid",
    weight="1px",
)
```

Lines can divide a table where its content changes: below a header row of data, between a group of columns and the next, or around a cell that needs attention. The [style.borders()](../reference/style.borders.md#great_tables.style.borders) class draws lines on the sides of targeted cells, for use in the `style=` argument of [`tab_style()`](../reference/GT.tab_style.md#great_tables.GT.tab_style), with the cells chosen by its `locations=`.

The `sides=` argument picks the sides, as `"top"`, `"bottom"`, `"left"`, `"right"` or a list of them, or `"all"` (the default) for all four; another side raises a `ValueError` when the table is rendered. The line is a solid, black, `1px` one unless `color=`, `style=` and `weight=` say otherwise, where a number for `weight=` is taken as pixels. Each of these can also take its values from a column, with [`from_column()`](../reference/from_column.md#great_tables.from_column) or a Polars expression.

A line drawn this way is on the targeted cells only, so a line under a whole row needs `loc.body(rows=...)` (and, for the row label, [`loc.stub()`](../reference/loc.stub.md#great_tables.loc.stub) too). For the lines of the table's own parts (like the line under the column labels, or the outline), use the border options of [`tab_options()`](../reference/GT.tab_options.md#great_tables.GT.tab_options) or [`opt_table_outline()`](../reference/GT.opt_table_outline.md#great_tables.GT.opt_table_outline). The User Guide has more on this in [Customizing Borders](../user-guide/styling-the-table-body.md#customizing-borders).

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
