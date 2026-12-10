# loc.subtitle

Target the table subtitle.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_locations.py#L203-L247)

```python
loc.subtitle()
```

The subtitle is the second line of the table's header, added with the `subtitle=` argument of
[`tab_header()`](GT.tab_header.md#great_tables.GT.tab_header). The [loc.subtitle()](loc.subtitle.md#great_tables.loc.subtitle) location targets it, for
use in the `locations=` argument of [`tab_style()`](GT.tab_style.md#great_tables.GT.tab_style) or of
[`tab_footnote()`](GT.tab_footnote.md#great_tables.GT.tab_footnote) (to put a footnote mark after it).

A style can be set before the header is added, and it applies once there is one; on a table
without a subtitle, it has no effect. The title is targeted with
[`loc.title()`](loc.title.md#great_tables.loc.title), and both together with
[`loc.header()`](loc.header.md#great_tables.loc.header). The User Guide has more on this in [Location
Selection](../user-guide/location-selection.md).

## Returns

::: {.definition-list}

* `LocSubTitle`
  - A LocSubTitle object, which is used for a `locations=` argument if specifying the subtitle
    of the table.

:::

## Examples

Let's use a subset of the [gtcars](data.gtcars.md#great_tables.data.gtcars) dataset in a new table. We will style only the 'subtitle'
part of the table header (leaving the 'title' part unaffected). This can be done by using
`locations=loc.subtitle()` within [`tab_style()`](GT.tab_style.md#great_tables.GT.tab_style).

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
        style=style.fill(color="lightblue"),
        locations=loc.subtitle()
    )
    .fmt_currency(columns="msrp", decimals=0)
)
```

*\[Rich HTML output --- view on the documentation site\]*
