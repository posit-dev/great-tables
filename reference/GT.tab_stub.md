# GT.tab\_stub()

Add a table stub, to emphasize row and group information.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_modify_rows.py#L117-L231)

```python
GT.tab_stub(
    rowname_col=None,
    groupname_col=None,
)
```

Many tables have a column that names each row, like a country, a product, or a date, and the
rest of the columns hold values about it. Placing that column in the stub, the area to the left
of the table body, sets the row labels apart from the data, with a vertical line between them.
Rows can also be gathered into row groups, each under a heading of its own. The [tab\_stub()](GT.tab_stub.md#great_tables.GT.tab_stub)
method sets up both.

The `rowname_col=` column becomes the stub, and its values become the row labels. A list of
columns makes a hierarchical stub: the last column holds the row labels, and the columns
before it are outer levels, with repeated values merged across adjacent rows. The
`groupname_col=` column splits the rows into groups, with one row group per distinct value,
in the order the values first appear (see
[`row_group_order()`](GT.row_group_order.md#great_tables.GT.row_group_order) to change it). These are the same
settings as the `rowname_col=` and `groupname_col=` arguments of [GT()](GT.md#great_tables.GT), which are the usual
place for them; [tab\_stub()](GT.tab_stub.md#great_tables.GT.tab_stub) is handy when a [GT](GT.md#great_tables.GT) object is already made. Each call sets both
arguments, so a call that leaves one out removes that part of the stub, and [tab\_stub()](GT.tab_stub.md#great_tables.GT.tab_stub) with
no arguments removes the stub and the row groups altogether. The order given to the row groups
is kept if `groupname_col=` stays the same, and the rows\' indentation is kept if the table had
row labels before the call and still has them after it.

The stub can be labeled with [`tab_stubhead()`](GT.tab_stubhead.md#great_tables.GT.tab_stubhead), its labels
indented with [`tab_stub_indent()`](GT.tab_stub_indent.md#great_tables.GT.tab_stub_indent), and styled with
[`tab_style()`](GT.tab_style.md#great_tables.GT.tab_style) and [`loc.stub()`](loc.stub.md#great_tables.loc.stub). The
User Guide has more on this in [The Stub: Row
Labels](../user-guide/header-footer-stub.md#the-stub-row-labels) and [Row
Groups](../user-guide/header-footer-stub.md#row-groups).

## Parameters

::: {.definition-list}

* `rowname_col: str | list[str] | None = None`
  - The column to use for row names. By default, no row names added. A list of columns
    creates a hierarchical stub: the last column holds the row names, and the columns before
    it are outer levels (outermost first), with repeated values merged across adjacent rows.
* `groupname_col: str | None = None`
  - The column to use for group names. By default no group names added.

:::

## Returns

::: {.definition-list}

* `GT`
  - The GT object is returned. This is the same object that the method is called on so that we
    can facilitate method chaining.

:::

## Examples

By default, all data is together in the body of the table.

```{.python .cell-code}
from great_tables import GT, exibble

GT(exibble)
```

*\[Rich HTML output --- view on the documentation site\]*

The table stub separates row names with a vertical line, and puts group names
on their own line.

```{.python .cell-code}
GT(exibble).tab_stub(rowname_col="row", groupname_col="group")
```

*\[Rich HTML output --- view on the documentation site\]*

Passing a list of columns to `rowname_col=` creates a hierarchical stub. Here, the rows are
labeled by `"group"` and then `"row"`, and the repeated group values are merged.

```{.python .cell-code}
GT(exibble[["group", "row", "num", "char"]]).tab_stub(rowname_col=["group", "row"])
```

*\[Rich HTML output --- view on the documentation site\]*
