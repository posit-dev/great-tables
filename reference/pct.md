# pct()

Helper for providing a CSS length value as a percentage.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_helpers.py#L304-L353)

``` python
pct(x)
```

Some sizes are best given relative to something else: a table as wide as 60% of the page, or text at 80% of the size it would otherwise have. The [pct()](../reference/pct.md#great_tables.pct) helper writes a number as a CSS percentage, so that `pct(80)` is `"80%"` and `pct(12.5)` is `"12.5%"`, for arguments that take a CSS length as a string.

What a percentage is relative to depends on the property: for a font size (as in [`style.text()`](../reference/style.text.md#great_tables.style.text)) it's the size of the surrounding text, and for a width (as in `table_width=` of [`tab_options()`](../reference/GT.tab_options.md#great_tables.GT.tab_options)) it's the width of the container. For a fixed size, use the analogous [`px()`](../reference/px.md#great_tables.px) helper.

## Parameters

`x: float`  
The integer or float value to format as a string-based percentage value for some arguments that can take percentage values.

## Returns

`str`  
The value as a CSS percentage (e.g., `"80%"`).

## Examples

The [pct()](../reference/pct.md#great_tables.pct) helper turns a number into a CSS percentage.

``` python
from great_tables import pct

pct(80)
```

    '80%'

Here, [pct()](../reference/pct.md#great_tables.pct) sets the table's width to 60% of the width of its container, and the font size of the `char` column's values to 80% of the size they'd otherwise have.

``` python
from great_tables import GT, exibble, loc, style

(
    GT(exibble[["num", "char"]].head(3))
    .tab_options(table_width=pct(60))
    .tab_style(style=style.text(size=pct(80)), locations=loc.body(columns="char"))
)
```

| num    | char    |
|--------|---------|
| 0.1111 | apricot |
| 2.222  | banana  |
| 33.33  | coconut |
