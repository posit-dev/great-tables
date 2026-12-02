# style.css

A style specification for custom CSS rules.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_styles.py#L147-L190)

``` python
style.css(rule)
```

The [style.css()](../reference/style.css.md#great_tables.style.css) class is to be used with the [tab_style()](../reference/GT.tab_style.md#great_tables.GT.tab_style) method, which itself allows for the setting of custom styles to one or more cells. With [style.css()](../reference/style.css.md#great_tables.style.css), you can specify any CSS rule that you would like to apply to the targeted cells.

## Parameters

`rule: str`  
The CSS rule to apply to the targeted cells. This can be any valid CSS rule, such as `background-color: red;` or `font-size: 14px;`.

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
