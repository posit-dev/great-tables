# GT.rm_footnotes()

Remove table footnotes.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_rm.py#L182-L245)

``` python
GT.rm_footnotes(footnotes=None)
```

Footnotes, added with [`tab_footnote()`](../reference/GT.tab_footnote.md#great_tables.GT.tab_footnote), explain particular values in a table, and a table reused for a new purpose may carry explanations that no longer apply. The [rm_footnotes()](../reference/GT.rm_footnotes.md#great_tables.GT.rm_footnotes) method removes all of the footnotes at once (both the marks in the table and the notes in the footer) or, with the `footnotes=` argument, only some of them.

The footnotes are numbered from `0` in the order they were added, and each place a footnote was put counts on its own: a [tab_footnote()](../reference/GT.tab_footnote.md#great_tables.GT.tab_footnote) call with `loc.body(columns="a", rows=[0, 1])`, or with a list of two locations, adds two footnotes, and removing one of them leaves the note and its mark on the other. Footnotes without a mark count too. An index that doesn't match a footnote (including a negative one) raises a `ValueError`. Once footnotes are removed, the marks of the ones that remain are renumbered in reading order.

The other parts of a table can be removed with [`rm_header()`](../reference/GT.rm_header.md#great_tables.GT.rm_header), [`rm_stubhead()`](../reference/GT.rm_stubhead.md#great_tables.GT.rm_stubhead), [`rm_spanners()`](../reference/GT.rm_spanners.md#great_tables.GT.rm_spanners) and [`rm_source_notes()`](../reference/GT.rm_source_notes.md#great_tables.GT.rm_source_notes).

## Parameters

`footnotes: int | list[int] | None = None`  
The footnotes to remove. Supplied as a single index or a list of indices (`0`-based, in the order the footnotes were added, with one footnote for each place a footnote was put). If `None` (the default), then all footnotes will be removed.

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Examples

Using a subset of the [gtcars](../reference/data.gtcars.md#great_tables.data.gtcars) dataset, let's create a table with two footnotes. We then remove all footnotes by calling [rm_footnotes()](../reference/GT.rm_footnotes.md#great_tables.GT.rm_footnotes) without any arguments.

``` python
from great_tables import GT
from great_tables.loc import body
from great_tables.data import gtcars

gtcars_mini = gtcars[["mfr", "model", "msrp"]].head(5)

(
    GT(gtcars_mini)
    .tab_footnote(footnote="Manufacturer.", locations=body(columns="mfr", rows=[0]))
    .tab_footnote(footnote="Price.", locations=body(columns="msrp", rows=[0]))
    .rm_footnotes()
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

[`tab_footnote()`](../reference/GT.tab_footnote.md#great_tables.GT.tab_footnote)  
Add a footnote to a table.
