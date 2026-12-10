# loc.footer

Target the entire table footer.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_locations.py#L1041-L1084)

```python
loc.footer()
```

The footer, below the table body, holds the footnotes (added with
[`tab_footnote()`](GT.tab_footnote.md#great_tables.GT.tab_footnote)) and the source notes (added with
[`tab_source_note()`](GT.tab_source_note.md#great_tables.GT.tab_source_note)). The [loc.footer()](loc.footer.md#great_tables.loc.footer) location targets
both sections at once, for use in the `locations=` argument of
[`tab_style()`](GT.tab_style.md#great_tables.GT.tab_style), so that the notes can be set in a smaller or
lighter style than the data, say.

On a table without notes, a style here has no effect. To target only one of the two sections,
use [`loc.footnotes()`](loc.footnotes.md#great_tables.loc.footnotes) or
[`loc.source_notes()`](loc.source_notes.md#great_tables.loc.source_notes). The footer locations are for styling:
a footnote mark needs a title, label or cell to go on, so they aren't places for
[tab\_footnote()](GT.tab_footnote.md#great_tables.GT.tab_footnote). The User Guide has more on this in [Styling the Whole
Table](../user-guide/styling-the-whole-table.md#footer).

## Returns

::: {.definition-list}

* `LocFooter`
  - A `LocFooter` object, which is used for a `locations=` argument if specifying the footer of
    the table.

:::

## Examples

Let's use a subset of the [gtcars](data.gtcars.md#great_tables.data.gtcars) dataset in a new table. Add a source note (with
[`tab_source_note()`](GT.tab_source_note.md#great_tables.GT.tab_source_note)) and style the entire footer section
inside of [`tab_style()`](GT.tab_style.md#great_tables.GT.tab_style) with `locations=loc.footer()`.

```{.python .cell-code}
from great_tables import GT, style, loc
from great_tables.data import gtcars

(
    GT(gtcars[["mfr", "model", "msrp"]].head(5))
    .tab_source_note(source_note="From edmunds.com")
    .tab_style(
        style=style.text(color="blue", size="small", weight="bold"),
        locations=loc.footer()
    )
)
```

*\[Rich HTML output --- view on the documentation site\]*
