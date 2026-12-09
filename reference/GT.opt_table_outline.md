# GT.opt\_table\_outline()

Option to wrap an outline around the entire table.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_options.py#L1613-L1704)

```python
GT.opt_table_outline(
    style="solid",
    width="3px",
    color="#D3D3D3",
)
```

By default, a table has lines above and below it but none at its sides, which suits a table
that sits within running text. When a table stands on its own (in a dashboard, beside other
tables, or on a slide), a full outline can frame it better. The [opt\_table\_outline()](GT.opt_table_outline.md#great_tables.GT.opt_table_outline) method
draws a line of the same style, width and color on all four sides of the table.

The `style=` argument takes `"solid"` (the default), `"dashed"`, `"dotted"` or `"none"`, and
any other value raises a `ValueError`; `"none"` removes the outline on all four sides,
including the default top and bottom lines. The `width=` argument takes a CSS length, like
`"4px"` or `"0.25em"`. The defaults draw a solid `3px` line in light gray (`#D3D3D3`), which
replaces the table's default `2px` top and bottom lines.

This method is a shortcut for setting the `table_border_*_style=`, `table_border_*_width=` and
`table_border_*_color=` options of [`tab_options()`](GT.tab_options.md#great_tables.GT.tab_options) for the
top, bottom, left and right sides, so [tab\_options()](GT.tab_options.md#great_tables.GT.tab_options) can set a side on its own. Lines inside
the table are styled with [`tab_style()`](GT.tab_style.md#great_tables.GT.tab_style) and
[`style.borders()`](style.borders.md#great_tables.style.borders). The User Guide has more on this in [Set a
Table Outline](../user-guide/table-options.md#set-a-table-outline).

## Parameters

::: {.definition-list}

* `style: str = "solid"`
  - The style of the table outline. The default value is `"solid"`. The valid values are
    `"solid"`, `"dashed"`, `"dotted"`, and `"none"`.
* `width: str = "3px"`
  - The width of the table outline. The default value is `"3px"`. The value can be any CSS
    length, like `"4px"` or `"0.25em"`.
* `color: str = "#D3D3D3"`
  - The color of the table outline, where the default is `"#D3D3D3"`. The value must be either
    a hexadecimal color code or a color name.

:::

## Returns

::: {.definition-list}

* `GT`
  - The GT object is returned. This is the same object that the method is called on so that we
    can facilitate method chaining.

:::

## Examples

Using select columns from the [exibble](data.exibble.md#great_tables.data.exibble) dataset, let's create a table with a number of
components added. Following that, we'll put an outline around the entire table using the
[opt\_table\_outline()](GT.opt_table_outline.md#great_tables.GT.opt_table_outline) method.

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
  .opt_table_outline()
)
```

*\[Rich HTML output --- view on the documentation site\]*
