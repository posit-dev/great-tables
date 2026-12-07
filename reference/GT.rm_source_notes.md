# GT.rm_source_notes()

Remove table source notes.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_rm.py#L115-L179)

``` python
GT.rm_source_notes(source_notes=None)
```

Source notes, added to the table's footer with [`tab_source_note()`](../reference/GT.tab_source_note.md#great_tables.GT.tab_source_note), sometimes need to go: a table built by shared code may cite a source that doesn't apply to your data, or carry a note meant for a different audience. The [rm_source_notes()](../reference/GT.rm_source_notes.md#great_tables.GT.rm_source_notes) method removes all of the source notes at once or, with the `source_notes=` argument, only some of them.

The notes are numbered from `0` in the order they were added, so with two notes, `rm_source_notes(0)` keeps only the second. An index that doesn't match a note (including a negative one) raises a `ValueError`, and an empty list removes nothing. Since the notes are shown in the order they were added, a note can't be replaced in place: remove the notes and add them back in the order you want.

The other parts of a table can be removed with [`rm_header()`](../reference/GT.rm_header.md#great_tables.GT.rm_header), [`rm_stubhead()`](../reference/GT.rm_stubhead.md#great_tables.GT.rm_stubhead), [`rm_spanners()`](../reference/GT.rm_spanners.md#great_tables.GT.rm_spanners) and [`rm_footnotes()`](../reference/GT.rm_footnotes.md#great_tables.GT.rm_footnotes).

## Parameters

`source_notes: int | list[int] | None = None`  
The source notes to remove. Supplied as a single index or a list of indices (`0`-based, in the order the source notes were added). If `None` (the default), then all source notes will be removed.

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Examples

Using a subset of the [gtcars](../reference/data.gtcars.md#great_tables.data.gtcars) dataset, let's create a table with two source notes. We then remove the first of the two with the `source_notes=` argument.

``` python
from great_tables import GT
from great_tables.data import gtcars

gtcars_mini = gtcars[["mfr", "model", "msrp"]].head(5)

(
    GT(gtcars_mini)
    .tab_source_note(source_note="From edmunds.com")
    .tab_source_note(source_note="Prices in USD.")
    .rm_source_notes(source_notes=0)
)
```

| mfr            | model        | msrp     |
|----------------|--------------|----------|
| Ford           | GT           | 447000.0 |
| Ferrari        | 458 Speciale | 291744.0 |
| Ferrari        | 458 Spider   | 263553.0 |
| Ferrari        | 458 Italia   | 233509.0 |
| Ferrari        | 488 GTB      | 245400.0 |
| Prices in USD. |              |          |

## See Also

[`tab_source_note()`](../reference/GT.tab_source_note.md#great_tables.GT.tab_source_note)  
Add a source note to a table.
