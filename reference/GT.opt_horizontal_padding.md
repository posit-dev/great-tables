# GT.opt\_horizontal\_padding()

Option to scale the horizontal padding of the table.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_options.py#L1305-L1410)

```python
GT.opt_horizontal_padding(scale=1.0)
```

The space to the left and right of the text in each cell keeps neighboring columns apart. A
table with many columns may need less of it to fit the page, while a table of short values can
look cramped without more. The [opt\_horizontal\_padding()](GT.opt_horizontal_padding.md#great_tables.GT.opt_horizontal_padding) method changes this space throughout
the table at once, by scaling it with a single factor.

The `scale=` factor multiplies the current left and right padding of the heading, the column
labels, the body cells, the summary rows, the row group labels and the source notes, which are
all `5px` by default: `scale=0.5` makes them `2.5px` and `scale=2` makes them `10px`. Since the
factor applies to the current values, calls add up. The factor must be between `0` and `3`, and
the padding values being scaled must be in pixels (a value set in other units with
[`tab_options()`](GT.tab_options.md#great_tables.GT.tab_options) raises a `ValueError`).

This method is a shortcut for setting the `heading_padding_horizontal=`,
`column_labels_padding_horizontal=`, `data_row_padding_horizontal=`,
`row_group_padding_horizontal=`, `summary_row_padding_horizontal=`,
`grand_summary_row_padding_horizontal=` and `source_notes_padding_horizontal=` options of
[`tab_options()`](GT.tab_options.md#great_tables.GT.tab_options), which can also set any of them on its own.
The space above and below the text is scaled with
[`opt_vertical_padding()`](GT.opt_vertical_padding.md#great_tables.GT.opt_vertical_padding), and the widths of
particular columns are set with [`cols_width()`](GT.cols_width.md#great_tables.GT.cols_width). The User Guide
has more on this in [Reduce or Expand
Padding](../user-guide/table-options.md#reduce-or-expand-padding).

## Parameters

::: {.definition-list}

* `scale: float = 1.0`
  - The factor by which to scale the horizontal padding. The default value is `1.0`. A value
    less than `1.0` will reduce the padding, and a value greater than `1.0` will increase the
    padding. The value must be between `0` and `3`.

:::

## Returns

::: {.definition-list}

* `GT`
  - The GT object is returned. This is the same object that the method is called on so that we
    can facilitate method chaining.

:::

## Examples

Using select columns from the [exibble](data.exibble.md#great_tables.data.exibble) dataset, let's create a table with a number of
components added. Following that, we'll scale the horizontal padding of the table by a factor of
`3` using the [opt\_horizontal\_padding()](GT.opt_horizontal_padding.md#great_tables.GT.opt_horizontal_padding) method.

```{.python .cell-code}
from great_tables import GT, exibble, md

gt_tbl = (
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
)

gt_tbl.opt_horizontal_padding(scale=3)
```

*\[Rich HTML output --- view on the documentation site\]*

The overall effect of scaling the horizontal padding is that the table will appear wider or
and there will added buffer space between the table elements. The overall look of the table will
be more spacious and neighboring pieces of text will be less cramped.

Let's go the other way and scale the horizontal padding of the table by a factor of `0.5` using
the [opt\_horizontal\_padding()](GT.opt_horizontal_padding.md#great_tables.GT.opt_horizontal_padding) method.

```{.python .cell-code}
gt_tbl.opt_horizontal_padding(scale=0.5)
```

*\[Rich HTML output --- view on the documentation site\]*

What you get in this case is more condensed text across the horizontal axis. This may not always
be desired when cells consist mainly of text, but it could be useful when the table is more
visual and the cells are filled with graphics or other non-textual elements.
