# px()

Helper for providing a CSS length value in pixels.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_helpers.py#L249-L301)

```python
px(x)
```

Many arguments take a CSS length as a string, like font sizes (in
[`style.text()`](style.text.md#great_tables.style.text)), line widths (in
[`style.borders()`](style.borders.md#great_tables.style.borders)), or the many sizes of
[`tab_options()`](GT.tab_options.md#great_tables.GT.tab_options). The [px()](px.md#great_tables.px) helper writes a number as a length
in pixels, so that `px(12)` is `"12px"` and `px(1.5)` is `"1.5px"`, which reads better than
the string when the number is worked out in code.

A length in pixels is a fixed size, whatever the size around it. For a size relative to
something else (like a width relative to the table's container), use the analogous
[`pct()`](pct.md#great_tables.pct) helper.

## Parameters

::: {.definition-list}

* `x: float`
  - The integer or float value to format as a string (e.g., `"12px"`) for some arguments that
    can take values as units of pixels.

:::

## Returns

::: {.definition-list}

* `str`
  - The value as a CSS length in pixels (e.g., `"12px"`).

:::

## Examples

The [px()](px.md#great_tables.px) helper turns a number into a CSS length in pixels.

```{.python .cell-code}
from great_tables import px

px(12)
```

```
'12px'
```

Here, [px()](px.md#great_tables.px) gives the font size of the `num` column's values and the thickness of the line
under the `char` column's values.

```{.python .cell-code}
from great_tables import GT, exibble, loc, style

(
    GT(exibble[["num", "char"]].head(3))
    .tab_style(style=style.text(size=px(18)), locations=loc.body(columns="num"))
    .tab_style(
        style=style.borders(sides="bottom", color="steelblue", weight=px(3)),
        locations=loc.body(columns="char"),
    )
)
```

*\[Rich HTML output --- view on the documentation site\]*
