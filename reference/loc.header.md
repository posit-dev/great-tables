# loc.header

Target the table header (title and subtitle).

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_locations.py#L107-L152)

```python
loc.header()
```

The header, added with [`tab_header()`](GT.tab_header.md#great_tables.GT.tab_header), holds the table's title
and subtitle. The [loc.header()](loc.header.md#great_tables.loc.header) location targets both of them at once, for use in the
`locations=` argument of [`tab_style()`](GT.tab_style.md#great_tables.GT.tab_style): a fill or a font set
this way applies to the title and the subtitle alike.

To style only one of the two, use [`loc.title()`](loc.title.md#great_tables.loc.title) or
[`loc.subtitle()`](loc.subtitle.md#great_tables.loc.subtitle). A style can be set before the header is
added, and it applies once there is one. Since a footnote mark needs a particular piece of
text to go on, [`tab_footnote()`](GT.tab_footnote.md#great_tables.GT.tab_footnote) takes [loc.title()](loc.title.md#great_tables.loc.title) or
[loc.subtitle()](loc.subtitle.md#great_tables.loc.subtitle) rather than [loc.header()](loc.header.md#great_tables.loc.header). The User Guide has more on this in [Location
Selection](../user-guide/location-selection.md).

## Returns

::: {.definition-list}

* `LocHeader`
  - A LocHeader object, which is used for a `locations=` argument if specifying the title of the
    table.

:::

## Examples

Let's use a subset of the [gtcars](data.gtcars.md#great_tables.data.gtcars) dataset in a new table. We will style the entire table header
(the 'title' and 'subtitle' parts. This can be done by using `locations=loc.header()` within
[`tab_style()`](GT.tab_style.md#great_tables.GT.tab_style).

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
        locations=loc.header()
    )
    .fmt_currency(columns="msrp", decimals=0)
)
```

*\[Rich HTML output --- view on the documentation site\]*
