# GT.opt\_align\_table\_header()

Option to align the table header.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_options.py#L1137-L1199)

```python
GT.opt_align_table_header(align="center")
```

A table header, added with [`tab_header()`](GT.tab_header.md#great_tables.GT.tab_header), is centered over
the table by default. A left-aligned title often reads better, though: it lines up with the
first column and with left-aligned text around the table, as in many reports and
publications. The [opt\_align\_table\_header()](GT.opt_align_table_header.md#great_tables.GT.opt_align_table_header) method sets the alignment of the title and the
subtitle together.

The `align=` argument takes `"left"`, `"center"` (the default) or `"right"`, and any other
value raises a `ValueError`. The alignment is stored with the table's options, so it can be set
before or after the header is added, and it applies to HTML output (in LaTeX output, the
header becomes the table's caption).

This method is a shortcut for `tab_options(heading_align=)`. To align only the title or only
the subtitle, use [`tab_style()`](GT.tab_style.md#great_tables.GT.tab_style) with
`style.text(align="left")` and [`loc.title()`](loc.title.md#great_tables.loc.title) or
[`loc.subtitle()`](loc.subtitle.md#great_tables.loc.subtitle). The User Guide has more on this in [Align
the Table Header](../user-guide/table-options.md#align-the-table-header).

## Parameters

::: {.definition-list}

* `align: str = "center"`
  - The alignment of the title and subtitle elements in the table header. Options are `"center"`
    (the default), `"left"`, or `"right"`.

:::

## Returns

::: {.definition-list}

* `GT`
  - The GT object is returned. This is the same object that the method is called on so that we
    can facilitate method chaining.

:::

## Examples

Using select columns from the [exibble](data.exibble.md#great_tables.data.exibble) dataset, let's create a table with a number of
components added. Following that, we'll align the header contents (consisting of the title and
the subtitle) to the left with the [opt\_align\_table\_header()](GT.opt_align_table_header.md#great_tables.GT.opt_align_table_header) method.

```{.python .cell-code}
from great_tables import GT, exibble, md

(
  GT(
    exibble[["num", "char", "currency", "row", "group"]],
    rowname_col="row",
    groupname_col="group"
  )
  .tab_header(
    title=md("Data listing from **exibble**"),
    subtitle=md("`exibble` is a **Great Tables** dataset.")
  )
  .fmt_number(columns="num")
  .fmt_currency(columns="currency")
  .tab_source_note(source_note="This is only a subset of the dataset.")
  .opt_align_table_header(align="left")
)
```

*\[Rich HTML output --- view on the documentation site\]*
