# GT.rm_spanners()

Remove column spanners.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_rm.py#L248-L331)

``` python
GT.rm_spanners(
    spanners=None,
    levels=None,
)
```

Spanners group columns under shared labels, and a table built by other code may group them in a way that doesn't fit your use: a spanner might repeat what the title says, or one level of a hierarchy might be more detail than a reader needs. The [rm_spanners()](../reference/GT.rm_spanners.md#great_tables.GT.rm_spanners) method removes spanners, made with [`tab_spanner()`](../reference/GT.tab_spanner.md#great_tables.GT.tab_spanner) or [`tab_spanner_delim()`](../reference/GT.tab_spanner_delim.md#great_tables.GT.tab_spanner_delim), and leaves the columns themselves in place.

With no arguments, every spanner is removed. The `spanners=` argument picks spanners by their IDs (a spanner's ID is its label unless `id=` was given), and `levels=` picks every spanner on the given levels, counting from `0` for the level closest to the column labels. With both, only spanners matching both are removed. An ID or a level that isn't in the table raises a `ValueError`, while a table without spanners is left unchanged. Only the levels still in use are drawn, so removing the only level-`0` spanner leaves no empty row: the spanner above it then sits right over the column labels.

To relabel spanners instead, use [`tab_spanner_label_with()`](../reference/GT.tab_spanner_label_with.md#great_tables.GT.tab_spanner_label_with). The other parts of a table can be removed with [`rm_header()`](../reference/GT.rm_header.md#great_tables.GT.rm_header), [`rm_stubhead()`](../reference/GT.rm_stubhead.md#great_tables.GT.rm_stubhead), [`rm_footnotes()`](../reference/GT.rm_footnotes.md#great_tables.GT.rm_footnotes) and [`rm_source_notes()`](../reference/GT.rm_source_notes.md#great_tables.GT.rm_source_notes).

## Parameters

`spanners: str | list[str] | None = None`  
The spanners to remove. Supplied as a single spanner ID or a list of spanner ID values. If `None` (the default), then all spanners will be considered for removal (subject to any constraint imposed by `levels=`).

`levels: int | list[int] | None = None`  
The spanner levels to remove, supplied as a single level or a list of levels. Spanners are placed on levels starting from `0` (the level closest to the column labels). If `None` (the default), then no levels-based constraint is applied. When supplied, only spanners residing on the specified levels (and also matching `spanners=`) are removed.

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Examples

Using a subset of the [gtcars](../reference/data.gtcars.md#great_tables.data.gtcars) dataset, let's create a table with two spanners. We then remove the spanner with the ID `"performance"` while leaving the other spanner in place.

``` python
from great_tables import GT
from great_tables.data import gtcars

gtcars_mini = gtcars[["mfr", "model", "hp", "trq", "mpg_c"]].head(5)

(
    GT(gtcars_mini)
    .tab_spanner(label="performance", columns=["hp", "trq"])
    .tab_spanner(label="economy", columns=["mpg_c"])
    .rm_spanners(spanners="performance")
)
```

| mfr     | model        | hp    | trq   | economy |
|---------|--------------|-------|-------|---------|
|         |              |       |       | mpg_c   |
| Ford    | GT           | 647.0 | 550.0 | 11.0    |
| Ferrari | 458 Speciale | 597.0 | 398.0 | 13.0    |
| Ferrari | 458 Spider   | 562.0 | 398.0 | 13.0    |
| Ferrari | 458 Italia   | 562.0 | 398.0 | 13.0    |
| Ferrari | 488 GTB      | 661.0 | 561.0 | 15.0    |

## See Also

[`tab_spanner()`](../reference/GT.tab_spanner.md#great_tables.GT.tab_spanner)  
Add a spanner to a table.
