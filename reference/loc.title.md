# loc.title

Target the table title.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_locations.py#L154-L199)

```python
loc.title()
```

The title is the first line of the table's header, added with
[`tab_header()`](GT.tab_header.md#great_tables.GT.tab_header). The [loc.title()](loc.title.md#great_tables.loc.title) location targets it, for use
in the `locations=` argument of [`tab_style()`](GT.tab_style.md#great_tables.GT.tab_style) (to change its
font, color or background, say) or of [`tab_footnote()`](GT.tab_footnote.md#great_tables.GT.tab_footnote) (to
put a footnote mark after it).

A style can be set before the header is added, and it applies once there is one; on a table
without a title, it has no effect. The subtitle is targeted with
[`loc.subtitle()`](loc.subtitle.md#great_tables.loc.subtitle), and both together with
[`loc.header()`](loc.header.md#great_tables.loc.header). The User Guide has more on this in [Location
Selection](../user-guide/location-selection.md).

## Returns

::: {.definition-list}

* `LocTitle`
  - A LocTitle object, which is used for a `locations=` argument if specifying the title of the
    table.

:::

## Examples

Let's use a subset of the [gtcars](data.gtcars.md#great_tables.data.gtcars) dataset in a new table. We will style only the 'title' part
of the table header (leaving the 'subtitle' part unaffected). This can be done by using
`locations=loc.title()` within [`tab_style()`](GT.tab_style.md#great_tables.GT.tab_style).

```{.python .cell-code}
from great_tables import GT, style, loc
from great_tables.data import gtcars

(
    GT(gtcars[["mfr", "model", "msrp"]].head(5))
    .tab_header(
        title="Select Cars from the gtcars Dataset",
        subtitle="Only the first five cars are displayed"
    )
    .tab_style(
        style=style.text(color="blue", size="large", weight="bold"),
        locations=loc.title()
    )
    .fmt_currency(columns="msrp", decimals=0)
)
```

*\[Rich HTML output --- view on the documentation site\]*
