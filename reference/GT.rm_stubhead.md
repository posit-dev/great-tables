# GT.rm\_stubhead()

Remove the stubhead label.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_rm.py#L66-L112)

```python
GT.rm_stubhead()
```

The stubhead label sits above the stub, naming the row labels below it. When a table comes
with one you don't want (say, because the row labels speak for themselves, or because the
column labels already say what they are), the [rm\_stubhead()](GT.rm_stubhead.md#great_tables.GT.rm_stubhead) method removes it.

The stubhead cell stays in the table, empty, since the stub is still there; a table without
a stubhead label is left unchanged. With a hierarchical stub, every stub column's label is
removed. To change the label instead, call
[`tab_stubhead()`](GT.tab_stubhead.md#great_tables.GT.tab_stubhead) again, which replaces it. The other parts
of a table can be removed with [`rm_header()`](GT.rm_header.md#great_tables.GT.rm_header),
[`rm_spanners()`](GT.rm_spanners.md#great_tables.GT.rm_spanners),
[`rm_footnotes()`](GT.rm_footnotes.md#great_tables.GT.rm_footnotes) and
[`rm_source_notes()`](GT.rm_source_notes.md#great_tables.GT.rm_source_notes).

## Returns

::: {.definition-list}

* `GT`
  - The GT object is returned. This is the same object that the method is called on so that we
    can facilitate method chaining.

:::

## Examples

Using a subset of the [gtcars](data.gtcars.md#great_tables.data.gtcars) dataset, we create a table with a stub and a stubhead label. The
label is then removed with the [rm\_stubhead()](GT.rm_stubhead.md#great_tables.GT.rm_stubhead) method.

```{.python .cell-code}
from great_tables import GT
from great_tables.data import gtcars

gtcars_mini = gtcars[["model", "mfr", "msrp"]].head(5)

(
    GT(gtcars_mini, rowname_col="model")
    .tab_stubhead(label="car")
    .rm_stubhead()
)
```

*\[Rich HTML output --- view on the documentation site\]*

## See Also

::: {.definition-list}

* [`tab_stubhead()`](GT.tab_stubhead.md#great_tables.GT.tab_stubhead)
  - Add a stubhead label to a table.

:::
