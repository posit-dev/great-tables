# vals.fmt\_url()

Format values as URL links.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_formats_vals.py#L1627-L1734)

```python
vals.fmt_url(
    x,
    label=None,
    as_button=False,
    color="auto",
    show_underline="auto",
    button_fill="auto",
    button_width=None,
    button_outline=None,
    target="_blank",
)
```

A link in a table's title or notes has to be written as HTML. The [vals.fmt\_url()](vals.fmt_url.md#great_tables.vals.fmt_url) function
makes clickable links from URLs, styled as the links of a table's cells, and gives them back as
strings. It's the standalone version of [`GT.fmt_url()`](GT.fmt_url.md#great_tables.GT.fmt_url), which
says more about the options.

Like the other `vals.fmt_*()` functions, [vals.fmt\_url()](vals.fmt_url.md#great_tables.vals.fmt_url) takes a single value, a list of
values, or a Pandas or Polars Series, and returns a list of strings, one for each value. Given a
Polars expression, it returns an expression that formats the values (as in
`df.with_columns(vals.fmt_url(pl.col("x")))`). The strings are HTML (for the `<a>` elements of
the links), so they go into a table's title or notes as [`html()`](html.md#great_tables.md) text.

The User Guide has more on this in [Formatting Values Outside a
Table](../user-guide/formatting-values.md#formatting-values-outside-a-table).

## Parameters

::: {.definition-list}

* `x: X`
  - A list of URL strings (or a single URL string) to be formatted.
* `label: str | BaseText | Callable[[str], str | BaseText] | None = None`
  - An optional label to use for the link. If a string is provided, it will be used as the
    visible text for all links. If a callable is provided, it will be called with the URL string
    and should return the display label. By default, the URL itself is the label. The label is
    escaped, so any HTML in it is shown as text, unless it's wrapped in [html()](html.md#great_tables.md) (which a
    callable can also return).
* `as_button: bool = False`
  - Should the link be styled as a button? By default this is `False`.
* `color: str = "auto"`
  - The color of the link text. The default `"auto"` gives regular links the color of the text
    around them (so that a page's link color doesn't reach them) and buttons `"#FFFFFF"`
    (white). Any CSS color name or hex value can be used.
* `show_underline: str | bool = "auto"`
  - Should the link be underlined? The default `"auto"` uses `True` for regular links and
    `False` for buttons. Set explicitly to `True` or `False` to override.
* `button_fill: str = "auto"`
  - The background color for button-style links. The default `"auto"` uses `"#4682B4"` (steel
    blue). Only used when `as_button=True`.
* `button_width: str | None = None`
  - The width of the button. Should be a CSS width string (e.g., `"150px"`). By default buttons
    size to their content.
* `button_outline: str | None = None`
  - The CSS outline for the button (e.g., `"2px solid #ccc"`). By default, a light gray outline
    is automatically added when the button fill color is very light, and hidden otherwise.
* `target: str | None = "_blank"`
  - The `target` attribute for the anchor element. Defaults to `"_blank"` to open links in a new
    tab. Set to `None` to open in the same tab.

:::

## Returns

::: {.definition-list}

* `list[str]`
  - A list of formatted values is returned.

:::

## Examples

By default, each URL is its own label. A string given to `label=` is the label of every link.

```{.python .cell-code}
from great_tables import vals

vals.fmt_url(
    ["https://posit-dev.github.io/great-tables/", "https://posit.co"],
    label="Visit",
)
```

```
['<span style="white-space:pre;"><a href="https://posit-dev.github.io/great-tables/" target="_blank" rel="noopener noreferrer" style="color:inherit;text-decoration:underline;text-underline-position:under;display:inline-block">Visit</a></span>',
 '<span style="white-space:pre;"><a href="https://posit.co" target="_blank" rel="noopener noreferrer" style="color:inherit;text-decoration:underline;text-underline-position:under;display:inline-block">Visit</a></span>']
```

A function given to `label=` makes each link's label from its URL, and `as_button=True` styles
the link as a button.

```{.python .cell-code}
vals.fmt_url(
    "https://posit.co",
    label=lambda url: url.removeprefix("https://"),
    as_button=True,
)
```

```
['<span style="white-space:pre;"><a href="https://posit.co" target="_blank" rel="noopener noreferrer" style="color:#FFFFFF;text-decoration:none;display:inline-block;background-color:#4682B4;padding:8px 12px;border-radius:4px;outline-style:none">posit.co</a></span>']
```
