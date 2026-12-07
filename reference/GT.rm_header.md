# GT.rm_header()

Remove the table header.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_rm.py#L12-L63)

``` python
GT.rm_header()
```

A table often comes from code you don't control (a function that builds a standard table, or a template shared by a team), and its header may not suit the place you're putting it: a report page might have its own heading, or the title might belong in a caption. The [rm_header()](../reference/GT.rm_header.md#great_tables.GT.rm_header) method removes the header, the part above the column labels that holds the title and the subtitle.

Both the title and the subtitle are removed, and a table without a header is left unchanged. Footnotes placed on the title or subtitle are no longer shown, since their marks have nowhere to go. Styles set on the header with [`tab_style()`](../reference/GT.tab_style.md#great_tables.GT.tab_style) are kept, so they apply to a header added later with [`tab_header()`](../reference/GT.tab_header.md#great_tables.GT.tab_header), which also replaces an existing header directly.

The other parts of a table can be removed in the same way, with [`rm_stubhead()`](../reference/GT.rm_stubhead.md#great_tables.GT.rm_stubhead), [`rm_spanners()`](../reference/GT.rm_spanners.md#great_tables.GT.rm_spanners), [`rm_footnotes()`](../reference/GT.rm_footnotes.md#great_tables.GT.rm_footnotes) and [`rm_source_notes()`](../reference/GT.rm_source_notes.md#great_tables.GT.rm_source_notes).

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Examples

Let's use a subset of the [gtcars](../reference/data.gtcars.md#great_tables.data.gtcars) dataset to create a table with a header. We can then remove that header with the [rm_header()](../reference/GT.rm_header.md#great_tables.GT.rm_header) method.

``` python
from great_tables import GT, md
from great_tables.data import gtcars

gtcars_mini = gtcars[["mfr", "model", "msrp"]].head(5)

(
    GT(gtcars_mini)
    .tab_header(title=md("Data listing from **gtcars**"), subtitle="Just five cars")
    .rm_header()
)
```

| mfr     | model        | msrp     |
|---------|--------------|----------|
| Ford    | GT           | 447000.0 |
| Ferrari | 458 Speciale | 291744.0 |
| Ferrari | 458 Spider   | 263553.0 |
| Ferrari | 458 Italia   | 233509.0 |
| Ferrari | 488 GTB      | 245400.0 |

## See Also

[`tab_header()`](../reference/GT.tab_header.md#great_tables.GT.tab_header)  
Add a header to a table.
