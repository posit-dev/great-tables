# style.css

A style specification for custom CSS rules.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_styles.py#L169-L225)

``` python
style.css(rule)
```

The other style classes cover the common CSS properties, but CSS has many more: letter spacing, small capitals, text shadows, padding, and so on. The [style.css()](../reference/style.css.md#great_tables.style.css) class applies CSS declarations of your own to targeted cells, for use in the `style=` argument of [`tab_style()`](../reference/GT.tab_style.md#great_tables.GT.tab_style), with the cells chosen by its `locations=`.

The `rule=` argument takes one or more CSS declarations, written as they would be in a `style` attribute, like `"letter-spacing: 0.05em; font-variant: small-caps;"`. It's added to the cells as it is, without being checked, so end each declaration with a semicolon (including the last, if other styles go with it in a list).

For the properties they cover, [`style.text()`](../reference/style.text.md#great_tables.style.text), [`style.fill()`](../reference/style.fill.md#great_tables.style.fill) and [`style.borders()`](../reference/style.borders.md#great_tables.style.borders) are simpler, and can take their values from a column. To add CSS rules for the whole table (with selectors, hover effects and so on), use [`opt_css()`](../reference/GT.opt_css.md#great_tables.GT.opt_css). The User Guide has more on this in [Styling the Table Body](../user-guide/styling-the-table-body.md).

## Parameters

`rule: str`  
The CSS declarations to apply to the targeted cells, such as `"background-color: red;"` or `"font-size: 14px;"`. Each declaration should end with a semicolon.

## Returns

`CellStyleCss`  
A CellStyleCss object, which is used for a `style=` argument if specifying a custom CSS rule.

## Examples

Here, [style.css()](../reference/style.css.md#great_tables.style.css) sets the `char` column's values in small capitals, a CSS property that [`style.text()`](../reference/style.text.md#great_tables.style.text) doesn't have.

``` python
from great_tables import GT, exibble, loc, style

(
    GT(exibble[["num", "char", "fctr"]].head(4))
    .tab_style(
        style=style.css("font-variant: small-caps; letter-spacing: 0.05em;"),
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

See [`GT.tab_style()`](../reference/GT.tab_style.md#great_tables.GT.tab_style) for more examples.
