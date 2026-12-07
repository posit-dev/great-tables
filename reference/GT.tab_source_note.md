# GT.tab_source_note()

Add a source note citation.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_source_notes.py#L10-L68)

``` python
GT.tab_source_note(source_note)
```

A table that presents data should say where the data came from, and the footer below the table body is the conventional place for it. The [tab_source_note()](../reference/GT.tab_source_note.md#great_tables.GT.tab_source_note) method adds a source note there: a citation, a link to the original data, or any other text that applies to the table as a whole rather than to a particular cell.

Each call adds one note, and the notes appear in the order they were added. Plain strings are shown as they are, with markup characters escaped (`"One & two"` shows as "One & two"), and [`md()`](../reference/md.md#great_tables.md) or [`html()`](../reference/html.md#great_tables.md) allow Markdown or HTML, as in `md("Data from [Edmunds](https://www.edmunds.com)")`. By default, each note goes on a line of its own. With the `source_notes_multiline=False` option of [`tab_options()`](../reference/GT.tab_options.md#great_tables.GT.tab_options), the notes run together on one line, joined by `source_notes_sep=` (a space by default). Source notes appear in LaTeX output as well, below the table.

For a note attached to a specific cell, with a mark in the table, use [`tab_footnote()`](../reference/GT.tab_footnote.md#great_tables.GT.tab_footnote) instead. Source notes can be styled with [`tab_style()`](../reference/GT.tab_style.md#great_tables.GT.tab_style) and [`loc.source_notes()`](../reference/loc.source_notes.md#great_tables.loc.source_notes), and removed with [`rm_source_notes()`](../reference/GT.rm_source_notes.md#great_tables.GT.rm_source_notes). The User Guide has more on this in [Adding Source Notes](../user-guide/header-footer-stub.md#adding-source-notes).

## Parameters

`source_note: str | Text`  
Text to be used in the source note. We can optionally use the [`md()`](../reference/md.md#great_tables.md) or [`html()`](../reference/html.md#great_tables.md) helper functions to style the text as Markdown or to retain HTML elements in the text.

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Examples

With three columns from the [gtcars](../reference/data.gtcars.md#great_tables.data.gtcars) dataset, let's create a new table. We can use the [tab_source_note()](../reference/GT.tab_source_note.md#great_tables.GT.tab_source_note) method to add a source note to the table footer. Here we are citing the data source but this method can be used for any text you'd prefer to display in the footer component of the table.

``` python
from great_tables import GT
from great_tables.data import gtcars

gtcars_mini = gtcars[["mfr", "model", "msrp"]].head(5)

(
    GT(gtcars_mini, rowname_col="model")
    .tab_source_note(source_note="From edmunds.com")
)
```

|                  | mfr     | msrp     |
|------------------|---------|----------|
| GT               | Ford    | 447000.0 |
| 458 Speciale     | Ferrari | 291744.0 |
| 458 Spider       | Ferrari | 263553.0 |
| 458 Italia       | Ferrari | 233509.0 |
| 488 GTB          | Ferrari | 245400.0 |
| From edmunds.com |         |          |
