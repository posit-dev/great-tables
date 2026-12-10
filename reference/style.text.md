# style.text

A style specification for cell text.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_styles.py#L229-L404)

```python
style.text(
    color=None,
    font=None,
    size=None,
    align=None,
    v_align=None,
    style=None,
    weight=None,
    stretch=None,
    decorate=None,
    transform=None,
    whitespace=None,
)
```

The text of a cell says as much through its look as through its words: bold for a total,
italics for an estimate, a muted color for a value that matters less. The [style.text()](style.text.md#great_tables.style.text) class
sets how the text of targeted cells looks, for use in the `style=` argument of
[`tab_style()`](GT.tab_style.md#great_tables.GT.tab_style), with the cells chosen by its `locations=`.

It covers the text's color, font, size, alignment (horizontal and vertical), style, weight,
stretch, decoration, case and white-space handling, and only the arguments that are given are
set. Each is written as the matching CSS property, so the values are those CSS takes, and
they aren't checked. A font from [`google_font()`](google_font.md#great_tables.google_font) also adds the
import that loads it. Each argument can take its values from a column, with
[`from_column()`](from_column.md#great_tables.from_column) (or, for a Polars DataFrame, a Polars
expression), so that each targeted cell gets the value in its row.

A text style can be combined with others by giving [tab\_style()](GT.tab_style.md#great_tables.GT.tab_style) a list, as in
`[style.text(weight="bold"), style.fill("lightyellow")]`, and a text color given here takes
the place of the one that [`style.fill()`](style.fill.md#great_tables.style.fill) would choose. For a CSS
property that isn't covered here, use [`style.css()`](style.css.md#great_tables.style.css), and to set the
font of the whole table, use [`opt_table_font()`](GT.opt_table_font.md#great_tables.GT.opt_table_font). The User
Guide has more on this in [Customizing
Text](../user-guide/styling-the-table-body.md#customizing-text).

## Parameters

::: {.definition-list}

* `color: str | ColumnExpr | None = None`
  - The text color can be modified through the `color` argument. This can be any valid CSS color
    value, such as a hex code, a named color, or an RGB value.
* `font: str | list[str | GoogleFont] | ColumnExpr | GoogleFont | None = None`
  - The font family, as a CSS `font-family` value (e.g., `"Georgia, serif"`, where the names
    after the first are fallbacks), a Google Font from
    [`google_font()`](google_font.md#great_tables.google_font), or a list of font names and Google Fonts
    (e.g., a themed font stack from [`system_fonts()`](system_fonts.md#great_tables.system_fonts)), in order
    of preference.
* `size: str | ColumnExpr | None = None`
  - The size of the font, as a CSS length (e.g., `"14px"`, which the
    [`px()`](px.md#great_tables.px) helper function gives for `px(14)`, or `"80%"`). We can also use
    one of the following absolute size keywords: `"xx-small"`, `"x-small"`, `"small"`,
    `"medium"`, `"large"`, `"x-large"`, or `"xx-large"`.
* `align: Literal["center", "left", "right", "justify"] | ColumnExpr | None = None`
  - The text in a cell can be horizontally aligned though one of the following options:
    `"center"`, `"left"`, `"right"`, or `"justify"`.
* `v_align: Literal["middle", "top", "bottom"] | ColumnExpr | None = None`
  - The vertical alignment of the text in the cell can be modified through the options
    `"middle"`, `"top"`, or `"bottom"`.
* `style: Literal["normal", "italic", "oblique"] | ColumnExpr | None = None`
  - Can be one of either `"normal"`, `"italic"`, or `"oblique"`.
* `weight: Literal["normal", "bold", "bolder", "lighter"] | ColumnExpr | None = None`
  - The weight of the font can be modified through a text-based option such as `"normal"`,
    `"bold"`, `"lighter"`, `"bolder"`, or, a numeric value between `1` and `1000`, inclusive.
    Note that only variable fonts may support the numeric mapping of weight.
* `stretch: (     Literal[         "normal",         "condensed",         "ultra-condensed",         "extra-condensed",         "semi-condensed",         "semi-expanded",         "expanded",         "extra-expanded",         "ultra-expanded",     ]     | ColumnExpr     | None ) = None`
  - Allows for text to either be condensed or expanded. We can use one of the following
    text-based keywords to describe the degree of condensation/expansion: `"ultra-condensed"`,
    `"extra-condensed"`, `"condensed"`, `"semi-condensed"`, `"normal"`, `"semi-expanded"`,
    `"expanded"`, `"extra-expanded"`, or `"ultra-expanded"`. Alternatively, we can supply
    percentage values from `0%` to `200%`, inclusive. Negative percentage values are not
    allowed.
* `decorate: (     Literal["overline", "line-through", "underline", "underline overline"]     | ColumnExpr     | None ) = None`
  - Allows for text decoration effect to be applied. Here, we can use `"overline"`,
    `"line-through"`, or `"underline"`.
* `transform: Literal["uppercase", "lowercase", "capitalize"] | ColumnExpr | None = None`
  - Allows for the transformation of text. Options are `"uppercase"`, `"lowercase"`, or
    `"capitalize"`.
* `whitespace: (     Literal["normal", "nowrap", "pre", "pre-wrap", "pre-line", "break-spaces"]     | ColumnExpr     | None ) = None`
  - A white-space preservation option. By default, runs of white-space will be collapsed into
    single spaces but several options exist to govern how white-space is collapsed and how lines
    might wrap at soft-wrap opportunities. The options are `"normal"`, `"nowrap"`, `"pre"`,
    `"pre-wrap"`, `"pre-line"`, and `"break-spaces"`.

:::

## Returns

::: {.definition-list}

* `CellStyleText`
  - A CellStyleText object, which is used for a `style=` argument if specifying any cell text
    properties.

:::

## Examples

Here, [style.text()](style.text.md#great_tables.style.text) sets the `num` column's values in a bold, dark blue font, and the `char`
column's values in italics, aligned to the right.

```{.python .cell-code}
from great_tables import GT, exibble, loc, style

(
    GT(exibble[["num", "char", "fctr"]].head(4))
    .tab_style(
        style=style.text(color="darkblue", weight="bold"),
        locations=loc.body(columns="num"),
    )
    .tab_style(
        style=style.text(style="italic", align="right"),
        locations=loc.body(columns="char"),
    )
)
```

*\[Rich HTML output --- view on the documentation site\]*

See [`GT.tab_style()`](GT.tab_style.md#great_tables.GT.tab_style) for more examples.
