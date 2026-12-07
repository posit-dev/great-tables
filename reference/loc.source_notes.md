# loc.source_notes

Target the source notes.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_locations.py#L1159-L1198)

``` python
loc.source_notes()
```

Source notes, added with [`tab_source_note()`](../reference/GT.tab_source_note.md#great_tables.GT.tab_source_note), sit at the bottom of the table's footer, below any footnotes. The [loc.source_notes()](../reference/loc.source_notes.md#great_tables.loc.source_notes) location targets them, for use in the `locations=` argument of [`tab_style()`](../reference/GT.tab_style.md#great_tables.GT.tab_style).

The style applies to all of the source notes together; on a table without source notes, it has no effect. The footnotes are targeted with [`loc.footnotes()`](../reference/loc.footnotes.md#great_tables.loc.footnotes), and both sections together with [`loc.footer()`](../reference/loc.footer.md#great_tables.loc.footer). The User Guide has more on this in [Styling the Whole Table](../user-guide/styling-the-whole-table.md#footer).

## Returns

`LocSourceNotes`  
A `LocSourceNotes` object, which is used for a `locations=` argument if specifying the source notes.

## Examples

Let's use a subset of the [gtcars](../reference/data.gtcars.md#great_tables.data.gtcars) dataset in a new table. Add a source note (with [`tab_source_note()`](../reference/GT.tab_source_note.md#great_tables.GT.tab_source_note) and style the source notes section inside [`tab_style()`](../reference/GT.tab_style.md#great_tables.GT.tab_style) with `locations=loc.source_notes()`.

``` python
from great_tables import GT, style, loc
from great_tables.data import gtcars

(
    GT(gtcars[["mfr", "model", "msrp"]].head(5))
    .tab_source_note(source_note="From edmunds.com")
    .tab_style(
        style=style.text(color="blue", size="small", weight="bold"),
        locations=loc.source_notes()
    )
)
```

| mfr              | model        | msrp     |
|------------------|--------------|----------|
| Ford             | GT           | 447000.0 |
| Ferrari          | 458 Speciale | 291744.0 |
| Ferrari          | 458 Spider   | 263553.0 |
| Ferrari          | 458 Italia   | 233509.0 |
| Ferrari          | 488 GTB      | 245400.0 |
| From edmunds.com |              |          |
