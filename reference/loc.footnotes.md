# loc.footnotes

Target the footnotes section of the footer.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_locations.py#L1087-L1161)

```python
loc.footnotes()
```

Footnotes, added with [`tab_footnote()`](GT.tab_footnote.md#great_tables.GT.tab_footnote), are listed in the
table's footer, each with its mark. The [loc.footnotes()](loc.footnotes.md#great_tables.loc.footnotes) location targets this list (and not
the source notes below it), for use in the `locations=` argument of
[`tab_style()`](GT.tab_style.md#great_tables.GT.tab_style).

The style applies to all of the footnotes together, those with marks and those without; on a
table without footnotes, it has no effect. The source notes are targeted with
[`loc.source_notes()`](loc.source_notes.md#great_tables.loc.source_notes), and both sections together with
[`loc.footer()`](loc.footer.md#great_tables.loc.footer). The marks themselves are styled with
[`opt_footnote_spec()`](GT.opt_footnote_spec.md#great_tables.GT.opt_footnote_spec). The User Guide has more on this
in [Styling the Whole Table](../user-guide/styling-the-whole-table.md#footer).

## Returns

::: {.definition-list}

* `LocFootnotes`
  - A `LocFootnotes` object, which is used for a `locations=` argument if specifying the
    footnotes section.

:::

## Examples

Let's use a subset of the [gtcars](data.gtcars.md#great_tables.data.gtcars) dataset in a new table. We'll add a footnote (with
[`tab_footnote()`](GT.tab_footnote.md#great_tables.GT.tab_footnote)) and a source note, then style only the
footnotes section inside [`tab_style()`](GT.tab_style.md#great_tables.GT.tab_style) with
`locations=loc.footnotes()`.

```{.python .cell-code}
from great_tables import GT, style, loc
from great_tables.data import gtcars

gtcars_mini = gtcars[["mfr", "model", "msrp"]].head(5)

(
    GT(gtcars_mini)
    .tab_footnote(
        footnote="Prices in USD.",
        locations=loc.column_labels(columns="msrp")
    )
    .tab_source_note(source_note="From edmunds.com")
    .tab_style(
        style=style.fill(color="#FFFFDD"),
        locations=loc.footnotes()
    )
)
```

*\[Rich HTML output --- view on the documentation site\]*

Styling footnotes separately from source notes lets you visually distinguish the two sections.
Here we apply different background fills to each.

```{.python .cell-code}
(
    GT(gtcars_mini)
    .tab_footnote(
        footnote="Prices in USD.",
        locations=loc.column_labels(columns="msrp")
    )
    .tab_footnote(
        footnote="All models from 2017.",
        locations=None
    )
    .tab_source_note(source_note="From edmunds.com")
    .tab_style(
        style=style.fill(color="#FFFFDD"),
        locations=loc.footnotes()
    )
    .tab_style(
        style=style.fill(color="#DDECFF"),
        locations=loc.source_notes()
    )
)
```

*\[Rich HTML output --- view on the documentation site\]*
