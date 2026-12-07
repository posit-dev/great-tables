# GT.rm_stubhead()

Remove the stubhead label.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_rm.py#L66-L112)

``` python
GT.rm_stubhead()
```

The stubhead label sits above the stub, naming the row labels below it. When a table comes with one you don't want (say, because the row labels speak for themselves, or because the column labels already say what they are), the [rm_stubhead()](../reference/GT.rm_stubhead.md#great_tables.GT.rm_stubhead) method removes it.

The stubhead cell stays in the table, empty, since the stub is still there; a table without a stubhead label is left unchanged. With a hierarchical stub, every stub column's label is removed. To change the label instead, call [`tab_stubhead()`](../reference/GT.tab_stubhead.md#great_tables.GT.tab_stubhead) again, which replaces it. The other parts of a table can be removed with [`rm_header()`](../reference/GT.rm_header.md#great_tables.GT.rm_header), [`rm_spanners()`](../reference/GT.rm_spanners.md#great_tables.GT.rm_spanners), [`rm_footnotes()`](../reference/GT.rm_footnotes.md#great_tables.GT.rm_footnotes) and [`rm_source_notes()`](../reference/GT.rm_source_notes.md#great_tables.GT.rm_source_notes).

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Examples

Using a subset of the [gtcars](../reference/data.gtcars.md#great_tables.data.gtcars) dataset, we create a table with a stub and a stubhead label. The label is then removed with the [rm_stubhead()](../reference/GT.rm_stubhead.md#great_tables.GT.rm_stubhead) method.

``` python
from great_tables import GT
from great_tables.data import gtcars

gtcars_mini = gtcars[["model", "mfr", "msrp"]].head(5)

(
    GT(gtcars_mini, rowname_col="model")
    .tab_stubhead(label="car")
    .rm_stubhead()
)
```

|              | mfr     | msrp     |
|--------------|---------|----------|
| GT           | Ford    | 447000.0 |
| 458 Speciale | Ferrari | 291744.0 |
| 458 Spider   | Ferrari | 263553.0 |
| 458 Italia   | Ferrari | 233509.0 |
| 488 GTB      | Ferrari | 245400.0 |

## See Also

[`tab_stubhead()`](../reference/GT.tab_stubhead.md#great_tables.GT.tab_stubhead)  
Add a stubhead label to a table.
