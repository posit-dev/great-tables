# GT.cols\_label\_with()

Relabel one or more columns using a function.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_boxhead.py#L176-L273)

```python
GT.cols_label_with(
    columns=None,
    fn=None,
)
```

When the column labels should all be changed in the same way (made uppercase, stripped of a
prefix, or have their underscores replaced with spaces), writing them out one by one with
[`cols_label()`](GT.cols_label.md#great_tables.GT.cols_label) is tedious. The
[`cols_label_with()`](GT.cols_label_with.md#great_tables.GT.cols_label_with) method relabels columns with a
function instead: the function is called with each column's label and returns its new label.
With `fn=str.upper`, the label `"adj_close"` becomes `"ADJ_CLOSE"`, and with
`fn=lambda x: x.replace("_", " ").title()`, it becomes `"Adj Close"`.

By default, every column is relabeled, and `columns=` limits the change to some of them. The
function receives each column's current label, which is the column name unless an earlier
[`cols_label()`](GT.cols_label.md#great_tables.GT.cols_label) call changed it, so the two methods can be
combined. It can return a plain string or a label made with [`md()`](md.md#great_tables.md) or
[`html()`](html.md#great_tables.md) (as in `fn=lambda x: md(f"**{x}**")` for bold labels). Only
plain-text labels are passed to the function: a label that was already made with [md()](md.md#great_tables.md) or
[html()](html.md#great_tables.md), or that uses units notation, is left as it is.

As with [`cols_label()`](GT.cols_label.md#great_tables.GT.cols_label), relabeling a column doesn't rename it,
so other methods still refer to the column by its name in the data. The [*Moving and
Relabeling Columns*](../user-guide/column-labels.md#moving-and-relabeling-columns) section
of the **User Guide** has more examples.

## Parameters

::: {.definition-list}

* `columns: SelectExpr = None`
  - The columns to target. Can either be a single column name or a series of column names
    provided in a list.
* `fn: Callable[[str], str | BaseText] | None = None`
  - A function that accepts a column label as input and returns a new label as output. It can
    return a string or a label made with the [`md()`](md.md#great_tables.md) or
    [`html()`](html.md#great_tables.md) helper functions.

:::

## Returns

::: {.definition-list}

* `GT`
  - The GT object is returned. This is the same object that the method is called on so that we
    can facilitate method chaining.

:::

## Examples

Let's use a subset of the [sp500](data.sp500.md#great_tables.data.sp500) dataset to create a table.

```{.python .cell-code}
from great_tables import GT, md
from great_tables.data import sp500

gt_tbl = GT(sp500.head())
gt_tbl
```

*\[Rich HTML output --- view on the documentation site\]*

We can pass `str.upper` to the `fn` parameter to convert all column labels to uppercase.

```{.python .cell-code}
gt_tbl.cols_label_with(fn=str.upper)
```

*\[Rich HTML output --- view on the documentation site\]*

One useful use case is using [`md()`](md.md#great_tables.md), provided by **Great Tables**, to
format column labels. For example, the following code demonstrates how to make the `date` and
`adj_close` column labels bold using Markdown syntax.

```{.python .cell-code}
gt_tbl.cols_label_with(["date", "adj_close"], lambda x: md(f"**{x}**"))
```

*\[Rich HTML output --- view on the documentation site\]*
