# Location Selection

The `loc` module is what connects your styling intentions to specific parts of the table. Each
location specifier identifies a region of the table (such as the header, body, stub, or footer) and
many of them also support targeting specific columns or rows within that region. This page provides
a comprehensive overview of all available location specifiers and how to use them effectively.

Understanding the `loc` module is valuable because it provides a single, consistent vocabulary for
addressing any part of the table. Rather than learning separate APIs for styling the header vs. the
body vs. the stub, you use the same `loc.*()` specifiers everywhere. This means that once you know
how to style a column label, the pattern for styling a row group label or a source note is
immediately familiar.

# Overview

**Great Tables** uses the `loc` module to specify locations for styling in [tab\_style()](../reference/GT.tab_style.md#great_tables.GT.tab_style). Some
location specifiers also allow selecting specific columns and rows of data.

For example, you might style a particular row name, group, column, or spanner label.

The table below shows the different location specifiers, along with the types of column or row
selection they allow.

*\[Rich HTML output --- view on the documentation site\]*

Note that composite specifiers are ones that target multiple locations. For example, [loc.header()](../reference/loc.header.md#great_tables.loc.header)
specifies both [loc.title()](../reference/loc.title.md#great_tables.loc.title) and [loc.subtitle()](../reference/loc.subtitle.md#great_tables.loc.subtitle).

# Setting Up the Data

The examples below will use this small dataset to show selecting different locations, as well as
specific rows and columns within a location (where supported).

```{.python .cell-code}
import polars as pl
import polars.selectors as cs

from great_tables import GT, data, loc, style

pl_exibble = data.pl.exibble[[0, 1, 4], ["num", "char", "group"]]

pl_exibble
```

*\[Rich HTML output --- view on the documentation site\]*

This small three-row, three-column dataset gives us enough structure to demonstrate row and column
targeting without cluttering the output.

# Simple Locations

Simple locations don't take any arguments.

For example, styling the title uses [loc.title()](../reference/loc.title.md#great_tables.loc.title).

```{.python .cell-code}
(
    GT(pl_exibble)
    .tab_header("A title", "A subtitle")
    .tab_style(
        style.fill("yellow"),
        loc.title(),
    )
)
```

*\[Rich HTML output --- view on the documentation site\]*

Only the title receives the yellow fill; the subtitle and the rest of the table remain unstyled.
Simple locations are useful when you want precise control over a single element.

# Composite Locations

Composite locations target multiple simple locations.

For example, [loc.header()](../reference/loc.header.md#great_tables.loc.header) includes both [loc.title()](../reference/loc.title.md#great_tables.loc.title) and [loc.subtitle()](../reference/loc.subtitle.md#great_tables.loc.subtitle).

```{.python .cell-code}
(
    GT(pl_exibble)
    .tab_header("A title", "A subtitle")
    .tab_style(
        style.fill("yellow"),
        loc.header(),
    )
)
```

*\[Rich HTML output --- view on the documentation site\]*

Both the title and subtitle are filled with yellow because [loc.header()](../reference/loc.header.md#great_tables.loc.header) targets the entire header
region. Composite locations are a convenient shorthand when you want the same style on all
sub-parts.

# Body Columns, Rows, and Mask

Use `columns=` and `rows=` in [loc.body()](../reference/loc.body.md#great_tables.loc.body) to style specific cells in the table body.

```{.python .cell-code}
(
    GT(pl_exibble).tab_style(
        style.fill("yellow"),
        loc.body(
            columns=cs.starts_with("cha"),
            rows=pl.col("char").str.contains("a"),
        ),
    )
)
```

*\[Rich HTML output --- view on the documentation site\]*

Alternatively, use `mask=` in [loc.body()](../reference/loc.body.md#great_tables.loc.body) to apply conditional styling to rows on a per-column
basis.

```{.python .cell-code}
(
    GT(pl_exibble).tab_style(
        style.fill("yellow"),
        loc.body(mask=cs.string().str.contains("p")),
    )
)
```

*\[Rich HTML output --- view on the documentation site\]*

This is discussed in detail in [Styling the Table Body](styling-the-table-body.md).

# Column Labels

Locations like [loc.spanner\_labels()](../reference/loc.spanner_labels.md#great_tables.loc.spanner_labels) and [loc.column\_labels()](../reference/loc.column_labels.md#great_tables.loc.column_labels) can select specific column and
spanner labels.

You can use name strings, index positions, or Polars selectors.

```{.python .cell-code}
GT(pl_exibble).tab_style(
    style.fill("yellow"),
    loc.column_labels(
        cs.starts_with("cha"),
    ),
)
```

*\[Rich HTML output --- view on the documentation site\]*

The same goes for [loc.spanner\_labels()](../reference/loc.spanner_labels.md#great_tables.loc.spanner_labels), except that it selects spanners by their IDs.

```{.python .cell-code}
(
    GT(pl_exibble)
    .tab_spanner("numbers", ["num"])
    .tab_spanner("labels", ["char", "group"])
    .tab_style(style.fill("yellow"), loc.spanner_labels(cs.starts_with("lab")))
)
```

*\[Rich HTML output --- view on the documentation site\]*

# Row and Group Names

Row and group names in [loc.stub()](../reference/loc.stub.md#great_tables.loc.stub) and [loc.row\_groups()](../reference/loc.row_groups.md#great_tables.loc.row_groups) may be specified three ways:

* by name
* by index
* by Polars expression

```{.python .cell-code}
gt_stub = GT(pl_exibble).tab_stub(
    rowname_col="char",
    groupname_col="group",
)

gt_stub.tab_style(style.fill("yellow"), loc.stub())
```

*\[Rich HTML output --- view on the documentation site\]*

All row labels in the stub are highlighted in yellow.

```{.python .cell-code}
gt_stub.tab_style(style.fill("yellow"), loc.stub("banana"))
```

*\[Rich HTML output --- view on the documentation site\]*

Only the `"banana"` row label is styled, demonstrating name-based targeting.

```{.python .cell-code}
gt_stub.tab_style(style.fill("yellow"), loc.stub(["apricot", 2]))
```

*\[Rich HTML output --- view on the documentation site\]*

You can mix names and integer indices in a list to target multiple specific rows at once.

A name is always given as text, since an integer is an index. When the names are numbers, booleans
or dates, use the text that the label shows before any formatting: `"2022"` for `2022`, `"1.50"` for
`Decimal("1.50")`, or `"2024-01-01"` for a date. A datetime includes its time (and its offset, if it
has a time zone), as in `"2024-01-01 09:30:00+02:00"`. If another name is exactly that text, only
that name is matched.

## Groups by Name and Position

Note that for specifying row groups, the group corresponding to the group name or row number in the
original data is used.

For example, the code below styles the group corresponding to the row at index 1 (i.e., the second
row) in the data.

```{.python .cell-code}
gt_stub.tab_style(
    style.fill("yellow"),
    loc.row_groups(1),
)
```

*\[Rich HTML output --- view on the documentation site\]*

Since the second row (starting with "banana") is in "grp\_a", that is the group that gets styled.

This means you can use a Polars expression to select groups:

```{.python .cell-code}
gt_stub.tab_style(
    style.fill("yellow"),
    loc.row_groups(pl.col("group") == "grp_b"),
)
```

*\[Rich HTML output --- view on the documentation site\]*

You can also specify group names using a string (or list of strings). A group of numbers, booleans or
dates is given by its text, as a row name is. If more than one group has that text (such as `"0.1"`
for both `0.1` and `Decimal("0.1")`), it matches none of them, unless a group name is exactly that
text.

```{.python .cell-code}
gt_stub.tab_style(
    style.fill("yellow"),
    loc.row_groups("grp_b"),
)
```

*\[Rich HTML output --- view on the documentation site\]*

The `loc` module provides a complete vocabulary for addressing any part of your table. By combining
location specifiers with column selectors, row filters, and Polars expressions, you can apply styles
to exactly the right cells. For more details on styling itself, see
[Styling the Table Body](styling-the-table-body.md) and
[Styling the Whole Table](styling-the-whole-table.md).

The next page, [Exporting and Saving Tables](exporting-and-saving.md), covers getting a
finished table out of Python: as HTML, as LaTeX, and as an image or a document.
