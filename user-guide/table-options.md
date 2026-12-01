# Table Options

When you need to change how a whole part of the table looks (all of the column labels, the heading, the lines between body rows), [tab_options()](../reference/GT.tab_options.md#great_tables.GT.tab_options) is the right tool. Rather than styling individual cells or specific locations, this method lets you set colors, fonts, borders, and spacing for entire table parts in a single call. This page explains the structure of option names, demonstrates how to style different parts, and covers the `opt_*()` methods, which are shortcuts for common sets of options.

A useful way to think about the relationship between [tab_options()](../reference/GT.tab_options.md#great_tables.GT.tab_options) and [tab_style()](../reference/GT.tab_style.md#great_tables.GT.tab_style): use [tab_options()](../reference/GT.tab_options.md#great_tables.GT.tab_options) when you want to set broad defaults for entire table parts (e.g., "all column labels should have this background color"). Use [tab_style()](../reference/GT.tab_style.md#great_tables.GT.tab_style) when you need to target specific cells, columns, or rows. The two work together naturally: [tab_options()](../reference/GT.tab_options.md#great_tables.GT.tab_options) sets the base look, and [tab_style()](../reference/GT.tab_style.md#great_tables.GT.tab_style) applies targeted overrides on top of it. Both methods target parts of the table, as shown in the diagram below.

![A diagram of the parts of a table: the Table Header, the Stub and Stub Head, the Column Labels, the Table Body, and the Table Footer.](../assets/gt_parts_of_a_table.svg)

A diagram of the parts of a table: the Table Header, the Stub and Stub Head, the Column Labels, the Table Body, and the Table Footer.

We'll use the basic GT object below for most examples, since it marks some of the table parts.

``` python
import polars as pl
from great_tables import GT, data

gt_ex = (
    GT(data.pl.exibble.head(5), rowname_col="row", groupname_col="group")
    .tab_header("THE HEADING", "(a subtitle)")
    .tab_stubhead("THE STUBHEAD")
    .tab_source_note("THE SOURCE NOTE")
    .grand_summary_rows(fns={"GRAND SUMMARY ROW": pl.col("num", "currency").sum()})
)

gt_ex
```

| THE HEADING |  |  |  |  |  |  |  |
|----|----|----|----|----|----|----|----|
| (a subtitle) |  |  |  |  |  |  |  |
| THE STUBHEAD | num | char | fctr | date | time | datetime | currency |
| grp_a |  |  |  |  |  |  |  |
| row_1 | 0.1111 | apricot | one | 2015-01-15 | 13:35 | 2018-01-01 02:22 | 49.95 |
| row_2 | 2.222 | banana | two | 2015-02-15 | 14:40 | 2018-02-02 14:33 | 17.95 |
| row_3 | 33.33 | coconut | three | 2015-03-15 | 15:45 | 2018-03-03 03:44 | 1.39 |
| row_4 | 444.4 | durian | four | 2015-04-15 | 16:50 | 2018-04-04 15:55 | 65100.0 |
| grp_b |  |  |  |  |  |  |  |
| row_5 | 5550.0 | None | five | 2015-05-15 | 17:55 | 2018-05-05 04:00 | 1325.81 |
| GRAND SUMMARY ROW | 6030.0631 | --- | --- | --- | --- | --- | 66495.1 |
| THE SOURCE NOTE |  |  |  |  |  |  |  |

## Table Option Parts

As the diagram above showed, tables are made of many parts. These include the heading, column labels, and the stub. [tab_options()](../reference/GT.tab_options.md#great_tables.GT.tab_options) organizes options based on table part.

The code below illustrates the table parts [tab_options()](../reference/GT.tab_options.md#great_tables.GT.tab_options) can target, by setting the background color for various parts.

``` python
(
    gt_ex
    .tab_options(
        container_width="100%",
        table_background_color="lightblue",
        heading_background_color="gold",
        column_labels_background_color="aquamarine",
        row_group_background_color="lightyellow",
        stub_background_color="lightgreen",
        source_notes_background_color="#f1e2af",
        grand_summary_row_background_color="lightpink",
    )
)
```

| THE HEADING |  |  |  |  |  |  |  |
|----|----|----|----|----|----|----|----|
| (a subtitle) |  |  |  |  |  |  |  |
| THE STUBHEAD | num | char | fctr | date | time | datetime | currency |
| grp_a |  |  |  |  |  |  |  |
| row_1 | 0.1111 | apricot | one | 2015-01-15 | 13:35 | 2018-01-01 02:22 | 49.95 |
| row_2 | 2.222 | banana | two | 2015-02-15 | 14:40 | 2018-02-02 14:33 | 17.95 |
| row_3 | 33.33 | coconut | three | 2015-03-15 | 15:45 | 2018-03-03 03:44 | 1.39 |
| row_4 | 444.4 | durian | four | 2015-04-15 | 16:50 | 2018-04-04 15:55 | 65100.0 |
| grp_b |  |  |  |  |  |  |  |
| row_5 | 5550.0 | None | five | 2015-05-15 | 17:55 | 2018-05-05 04:00 | 1325.81 |
| GRAND SUMMARY ROW | 6030.0631 | --- | --- | --- | --- | --- | 66495.1 |
| THE SOURCE NOTE |  |  |  |  |  |  |  |

Notice two important pieces:

- The argument `heading_background_color="gold"` sets the heading part's background to gold.
- Parts like `container` and `table` are the broadest. They cover all the other parts of the table.

## Finding Options: Part, Type, Attribute

Option names in [tab_options()](../reference/GT.tab_options.md#great_tables.GT.tab_options) follow a consistent naming convention. Understanding the pattern makes it easy to find the exact option you need without searching through documentation. The format is:

``` text
{part name}_{type}_{attribute}
```

For example, the option `row_group_border_top_color` has these pieces:

- **part**: `row_group`
- **type**: `border_top`
- **attribute**: `color`

> **Note**
>
> Here are the parts supported in [tab_options()](../reference/GT.tab_options.md#great_tables.GT.tab_options):
>
> - `container`, `table`
> - `heading`, [column_labels](../reference/loc.column_labels.md#great_tables.loc.column_labels), `row_group`
> - [stub](../reference/loc.stub.md#great_tables.loc.stub), `stub_row`, `table_body`, `data_row`
> - `summary_row`, `grand_summary_row`
> - [footnotes](../reference/loc.footnotes.md#great_tables.loc.footnotes), [source_notes](../reference/loc.source_notes.md#great_tables.loc.source_notes)
> - `row_striping`
>
> There are also `quarto` and `ihtml` options, which control Quarto integration and interactive tables rather than a visible table part.

## Styling Borders

Many table parts support customizing border colors and style. This is shown below for column labels.

``` python
gt_ex.tab_options(
    column_labels_border_top_color="blue",
    column_labels_border_top_style="solid",
    column_labels_border_top_width="5px"
)
```

| THE HEADING |  |  |  |  |  |  |  |
|----|----|----|----|----|----|----|----|
| (a subtitle) |  |  |  |  |  |  |  |
| THE STUBHEAD | num | char | fctr | date | time | datetime | currency |
| grp_a |  |  |  |  |  |  |  |
| row_1 | 0.1111 | apricot | one | 2015-01-15 | 13:35 | 2018-01-01 02:22 | 49.95 |
| row_2 | 2.222 | banana | two | 2015-02-15 | 14:40 | 2018-02-02 14:33 | 17.95 |
| row_3 | 33.33 | coconut | three | 2015-03-15 | 15:45 | 2018-03-03 03:44 | 1.39 |
| row_4 | 444.4 | durian | four | 2015-04-15 | 16:50 | 2018-04-04 15:55 | 65100.0 |
| grp_b |  |  |  |  |  |  |  |
| row_5 | 5550.0 | None | five | 2015-05-15 | 17:55 | 2018-05-05 04:00 | 1325.81 |
| GRAND SUMMARY ROW | 6030.0631 | --- | --- | --- | --- | --- | 66495.1 |
| THE SOURCE NOTE |  |  |  |  |  |  |  |

The column labels section now has a thick blue border on top. Each border option follows the same triplet of `color`, `style`, and `width` attributes, which you can combine to create the exact look you want.

## Styling Background Color

``` python
gt_ex.tab_options(
    heading_background_color="purple"
)
```

| THE HEADING |  |  |  |  |  |  |  |
|----|----|----|----|----|----|----|----|
| (a subtitle) |  |  |  |  |  |  |  |
| THE STUBHEAD | num | char | fctr | date | time | datetime | currency |
| grp_a |  |  |  |  |  |  |  |
| row_1 | 0.1111 | apricot | one | 2015-01-15 | 13:35 | 2018-01-01 02:22 | 49.95 |
| row_2 | 2.222 | banana | two | 2015-02-15 | 14:40 | 2018-02-02 14:33 | 17.95 |
| row_3 | 33.33 | coconut | three | 2015-03-15 | 15:45 | 2018-03-03 03:44 | 1.39 |
| row_4 | 444.4 | durian | four | 2015-04-15 | 16:50 | 2018-04-04 15:55 | 65100.0 |
| grp_b |  |  |  |  |  |  |  |
| row_5 | 5550.0 | None | five | 2015-05-15 | 17:55 | 2018-05-05 04:00 | 1325.81 |
| GRAND SUMMARY ROW | 6030.0631 | --- | --- | --- | --- | --- | 66495.1 |
| THE SOURCE NOTE |  |  |  |  |  |  |  |

The heading area (title and subtitle) is now purple. Background color options are available for every table part, letting you assign a distinct visual identity to each region.

## Styling Body Cells

The table body can style the lines between individual cells. Use the `hlines` and `vlines` option types to specify cell line color, style, and width.

For example, the code below changes horizontal lines (`hlines`) between cells to be red, dashed lines.

``` python
gt_ex.tab_options(
    table_body_hlines_color="red",
    table_body_hlines_style="dashed",
    table_body_hlines_width="4px",
)
```

| THE HEADING |  |  |  |  |  |  |  |
|----|----|----|----|----|----|----|----|
| (a subtitle) |  |  |  |  |  |  |  |
| THE STUBHEAD | num | char | fctr | date | time | datetime | currency |
| grp_a |  |  |  |  |  |  |  |
| row_1 | 0.1111 | apricot | one | 2015-01-15 | 13:35 | 2018-01-01 02:22 | 49.95 |
| row_2 | 2.222 | banana | two | 2015-02-15 | 14:40 | 2018-02-02 14:33 | 17.95 |
| row_3 | 33.33 | coconut | three | 2015-03-15 | 15:45 | 2018-03-03 03:44 | 1.39 |
| row_4 | 444.4 | durian | four | 2015-04-15 | 16:50 | 2018-04-04 15:55 | 65100.0 |
| grp_b |  |  |  |  |  |  |  |
| row_5 | 5550.0 | None | five | 2015-05-15 | 17:55 | 2018-05-05 04:00 | 1325.81 |
| GRAND SUMMARY ROW | 6030.0631 | --- | --- | --- | --- | --- | 66495.1 |
| THE SOURCE NOTE |  |  |  |  |  |  |  |

In order to define the vertical lines between cells, set `vlines` styles. For example, the code below makes both horizontal and vertical lines between cells solid.

``` python
gt_ex.tab_options(
    table_body_hlines_style="solid",
    table_body_vlines_style="solid",
)
```

| THE HEADING |  |  |  |  |  |  |  |
|----|----|----|----|----|----|----|----|
| (a subtitle) |  |  |  |  |  |  |  |
| THE STUBHEAD | num | char | fctr | date | time | datetime | currency |
| grp_a |  |  |  |  |  |  |  |
| row_1 | 0.1111 | apricot | one | 2015-01-15 | 13:35 | 2018-01-01 02:22 | 49.95 |
| row_2 | 2.222 | banana | two | 2015-02-15 | 14:40 | 2018-02-02 14:33 | 17.95 |
| row_3 | 33.33 | coconut | three | 2015-03-15 | 15:45 | 2018-03-03 03:44 | 1.39 |
| row_4 | 444.4 | durian | four | 2015-04-15 | 16:50 | 2018-04-04 15:55 | 65100.0 |
| grp_b |  |  |  |  |  |  |  |
| row_5 | 5550.0 | None | five | 2015-05-15 | 17:55 | 2018-05-05 04:00 | 1325.81 |
| GRAND SUMMARY ROW | 6030.0631 | --- | --- | --- | --- | --- | 66495.1 |
| THE SOURCE NOTE |  |  |  |  |  |  |  |

With both `hlines` and `vlines` set to solid, the table body displays a classic grid appearance. Setting either to `"none"` removes those lines entirely for a cleaner, minimal look.

## Set Options Across Table Parts

Some options starting with `table_` apply to all parts of the table. For example, fonts and background color apply everywhere.

``` python
gt_ex.tab_options(
    table_background_color="green",
    table_font_color="darkblue",
    table_font_style="italic",
    table_font_names="Times New Roman"
)
```

| THE HEADING |  |  |  |  |  |  |  |
|----|----|----|----|----|----|----|----|
| (a subtitle) |  |  |  |  |  |  |  |
| THE STUBHEAD | num | char | fctr | date | time | datetime | currency |
| grp_a |  |  |  |  |  |  |  |
| row_1 | 0.1111 | apricot | one | 2015-01-15 | 13:35 | 2018-01-01 02:22 | 49.95 |
| row_2 | 2.222 | banana | two | 2015-02-15 | 14:40 | 2018-02-02 14:33 | 17.95 |
| row_3 | 33.33 | coconut | three | 2015-03-15 | 15:45 | 2018-03-03 03:44 | 1.39 |
| row_4 | 444.4 | durian | four | 2015-04-15 | 16:50 | 2018-04-04 15:55 | 65100.0 |
| grp_b |  |  |  |  |  |  |  |
| row_5 | 5550.0 | None | five | 2015-05-15 | 17:55 | 2018-05-05 04:00 | 1325.81 |
| GRAND SUMMARY ROW | 6030.0631 | --- | --- | --- | --- | --- | 66495.1 |
| THE SOURCE NOTE |  |  |  |  |  |  |  |

Options set across the whole table can be overridden by styling a specific part.

``` python
gt_ex.tab_options(
    table_background_color="orange",
    heading_background_color="pink"
)
```

| THE HEADING |  |  |  |  |  |  |  |
|----|----|----|----|----|----|----|----|
| (a subtitle) |  |  |  |  |  |  |  |
| THE STUBHEAD | num | char | fctr | date | time | datetime | currency |
| grp_a |  |  |  |  |  |  |  |
| row_1 | 0.1111 | apricot | one | 2015-01-15 | 13:35 | 2018-01-01 02:22 | 49.95 |
| row_2 | 2.222 | banana | two | 2015-02-15 | 14:40 | 2018-02-02 14:33 | 17.95 |
| row_3 | 33.33 | coconut | three | 2015-03-15 | 15:45 | 2018-03-03 03:44 | 1.39 |
| row_4 | 444.4 | durian | four | 2015-04-15 | 16:50 | 2018-04-04 15:55 | 65100.0 |
| grp_b |  |  |  |  |  |  |  |
| row_5 | 5550.0 | None | five | 2015-05-15 | 17:55 | 2018-05-05 04:00 | 1325.81 |
| GRAND SUMMARY ROW | 6030.0631 | --- | --- | --- | --- | --- | 66495.1 |
| THE SOURCE NOTE |  |  |  |  |  |  |  |

The orange background applies everywhere except the heading, which overrides it with pink. This layered approach means you can set sensible table-wide defaults and then customize individual parts as needed.

## `opt_*()` Shortcuts

Some looks take several options at once. The `opt_*()` methods set those options for you from a single call, so you don't need to remember the option names. Each one is a shortcut for [tab_options()](../reference/GT.tab_options.md#great_tables.GT.tab_options), and what it sets can still be changed with [tab_options()](../reference/GT.tab_options.md#great_tables.GT.tab_options) directly.

### Align the Table Header

``` python
gt_ex.opt_align_table_header(align="left")
```

| THE HEADING |  |  |  |  |  |  |  |
|----|----|----|----|----|----|----|----|
| (a subtitle) |  |  |  |  |  |  |  |
| THE STUBHEAD | num | char | fctr | date | time | datetime | currency |
| grp_a |  |  |  |  |  |  |  |
| row_1 | 0.1111 | apricot | one | 2015-01-15 | 13:35 | 2018-01-01 02:22 | 49.95 |
| row_2 | 2.222 | banana | two | 2015-02-15 | 14:40 | 2018-02-02 14:33 | 17.95 |
| row_3 | 33.33 | coconut | three | 2015-03-15 | 15:45 | 2018-03-03 03:44 | 1.39 |
| row_4 | 444.4 | durian | four | 2015-04-15 | 16:50 | 2018-04-04 15:55 | 65100.0 |
| grp_b |  |  |  |  |  |  |  |
| row_5 | 5550.0 | None | five | 2015-05-15 | 17:55 | 2018-05-05 04:00 | 1325.81 |
| GRAND SUMMARY ROW | 6030.0631 | --- | --- | --- | --- | --- | 66495.1 |
| THE SOURCE NOTE |  |  |  |  |  |  |  |

The title and subtitle are now left-aligned rather than centered, which works well for tables embedded in text-heavy documents.

### Make Text ALL CAPS

``` python
gt_ex.opt_all_caps()
```

| THE HEADING |  |  |  |  |  |  |  |
|----|----|----|----|----|----|----|----|
| (a subtitle) |  |  |  |  |  |  |  |
| THE STUBHEAD | num | char | fctr | date | time | datetime | currency |
| grp_a |  |  |  |  |  |  |  |
| row_1 | 0.1111 | apricot | one | 2015-01-15 | 13:35 | 2018-01-01 02:22 | 49.95 |
| row_2 | 2.222 | banana | two | 2015-02-15 | 14:40 | 2018-02-02 14:33 | 17.95 |
| row_3 | 33.33 | coconut | three | 2015-03-15 | 15:45 | 2018-03-03 03:44 | 1.39 |
| row_4 | 444.4 | durian | four | 2015-04-15 | 16:50 | 2018-04-04 15:55 | 65100.0 |
| grp_b |  |  |  |  |  |  |  |
| row_5 | 5550.0 | None | five | 2015-05-15 | 17:55 | 2018-05-05 04:00 | 1325.81 |
| GRAND SUMMARY ROW | 6030.0631 | --- | --- | --- | --- | --- | 66495.1 |
| THE SOURCE NOTE |  |  |  |  |  |  |  |

Column labels, row labels in the stub, and row group labels are rendered in uppercase (and in a smaller, bolder font), giving the table a more formal, structured appearance.

### Reduce or Expand Padding

``` python
gt_ex.opt_vertical_padding(scale=0.3)
```

| THE HEADING |  |  |  |  |  |  |  |
|----|----|----|----|----|----|----|----|
| (a subtitle) |  |  |  |  |  |  |  |
| THE STUBHEAD | num | char | fctr | date | time | datetime | currency |
| grp_a |  |  |  |  |  |  |  |
| row_1 | 0.1111 | apricot | one | 2015-01-15 | 13:35 | 2018-01-01 02:22 | 49.95 |
| row_2 | 2.222 | banana | two | 2015-02-15 | 14:40 | 2018-02-02 14:33 | 17.95 |
| row_3 | 33.33 | coconut | three | 2015-03-15 | 15:45 | 2018-03-03 03:44 | 1.39 |
| row_4 | 444.4 | durian | four | 2015-04-15 | 16:50 | 2018-04-04 15:55 | 65100.0 |
| grp_b |  |  |  |  |  |  |  |
| row_5 | 5550.0 | None | five | 2015-05-15 | 17:55 | 2018-05-05 04:00 | 1325.81 |
| GRAND SUMMARY ROW | 6030.0631 | --- | --- | --- | --- | --- | 66495.1 |
| THE SOURCE NOTE |  |  |  |  |  |  |  |

Reducing vertical padding creates a more compact table that fits more data into less vertical space.

``` python
gt_ex.opt_horizontal_padding(scale=3)
```

| THE HEADING |  |  |  |  |  |  |  |
|----|----|----|----|----|----|----|----|
| (a subtitle) |  |  |  |  |  |  |  |
| THE STUBHEAD | num | char | fctr | date | time | datetime | currency |
| grp_a |  |  |  |  |  |  |  |
| row_1 | 0.1111 | apricot | one | 2015-01-15 | 13:35 | 2018-01-01 02:22 | 49.95 |
| row_2 | 2.222 | banana | two | 2015-02-15 | 14:40 | 2018-02-02 14:33 | 17.95 |
| row_3 | 33.33 | coconut | three | 2015-03-15 | 15:45 | 2018-03-03 03:44 | 1.39 |
| row_4 | 444.4 | durian | four | 2015-04-15 | 16:50 | 2018-04-04 15:55 | 65100.0 |
| grp_b |  |  |  |  |  |  |  |
| row_5 | 5550.0 | None | five | 2015-05-15 | 17:55 | 2018-05-05 04:00 | 1325.81 |
| GRAND SUMMARY ROW | 6030.0631 | --- | --- | --- | --- | --- | 66495.1 |
| THE SOURCE NOTE |  |  |  |  |  |  |  |

Increasing horizontal padding adds breathing room between columns, which improves readability when columns contain long values.

### Set a Table Outline

``` python
gt_ex.opt_table_outline()
```

| THE HEADING |  |  |  |  |  |  |  |
|----|----|----|----|----|----|----|----|
| (a subtitle) |  |  |  |  |  |  |  |
| THE STUBHEAD | num | char | fctr | date | time | datetime | currency |
| grp_a |  |  |  |  |  |  |  |
| row_1 | 0.1111 | apricot | one | 2015-01-15 | 13:35 | 2018-01-01 02:22 | 49.95 |
| row_2 | 2.222 | banana | two | 2015-02-15 | 14:40 | 2018-02-02 14:33 | 17.95 |
| row_3 | 33.33 | coconut | three | 2015-03-15 | 15:45 | 2018-03-03 03:44 | 1.39 |
| row_4 | 444.4 | durian | four | 2015-04-15 | 16:50 | 2018-04-04 15:55 | 65100.0 |
| grp_b |  |  |  |  |  |  |  |
| row_5 | 5550.0 | None | five | 2015-05-15 | 17:55 | 2018-05-05 04:00 | 1325.81 |
| GRAND SUMMARY ROW | 6030.0631 | --- | --- | --- | --- | --- | 66495.1 |
| THE SOURCE NOTE |  |  |  |  |  |  |  |

The outline's `style=`, `width=`, and `color=` can all be changed from their defaults (a solid, `3px`, light gray line).

### Stripe the Rows

``` python
gt_ex.opt_row_striping()
```

| THE HEADING |  |  |  |  |  |  |  |
|----|----|----|----|----|----|----|----|
| (a subtitle) |  |  |  |  |  |  |  |
| THE STUBHEAD | num | char | fctr | date | time | datetime | currency |
| grp_a |  |  |  |  |  |  |  |
| row_1 | 0.1111 | apricot | one | 2015-01-15 | 13:35 | 2018-01-01 02:22 | 49.95 |
| row_2 | 2.222 | banana | two | 2015-02-15 | 14:40 | 2018-02-02 14:33 | 17.95 |
| row_3 | 33.33 | coconut | three | 2015-03-15 | 15:45 | 2018-03-03 03:44 | 1.39 |
| row_4 | 444.4 | durian | four | 2015-04-15 | 16:50 | 2018-04-04 15:55 | 65100.0 |
| grp_b |  |  |  |  |  |  |  |
| row_5 | 5550.0 | None | five | 2015-05-15 | 17:55 | 2018-05-05 04:00 | 1325.81 |
| GRAND SUMMARY ROW | 6030.0631 | --- | --- | --- | --- | --- | 66495.1 |
| THE SOURCE NOTE |  |  |  |  |  |  |  |

Alternating row backgrounds help the eye follow a row across a wide table.

### Set the Table Font

``` python
gt_ex.opt_table_font(stack="humanist")
```

| THE HEADING |  |  |  |  |  |  |  |
|----|----|----|----|----|----|----|----|
| (a subtitle) |  |  |  |  |  |  |  |
| THE STUBHEAD | num | char | fctr | date | time | datetime | currency |
| grp_a |  |  |  |  |  |  |  |
| row_1 | 0.1111 | apricot | one | 2015-01-15 | 13:35 | 2018-01-01 02:22 | 49.95 |
| row_2 | 2.222 | banana | two | 2015-02-15 | 14:40 | 2018-02-02 14:33 | 17.95 |
| row_3 | 33.33 | coconut | three | 2015-03-15 | 15:45 | 2018-03-03 03:44 | 1.39 |
| row_4 | 444.4 | durian | four | 2015-04-15 | 16:50 | 2018-04-04 15:55 | 65100.0 |
| grp_b |  |  |  |  |  |  |  |
| row_5 | 5550.0 | None | five | 2015-05-15 | 17:55 | 2018-05-05 04:00 | 1325.81 |
| GRAND SUMMARY ROW | 6030.0631 | --- | --- | --- | --- | --- | 66495.1 |
| THE SOURCE NOTE |  |  |  |  |  |  |  |

The `font=` argument takes one or more font names (or a Google Font via [google_font()](../reference/google_font.md#great_tables.google_font)), and `stack=` takes the name of one of fifteen themed font stacks, like `"humanist"` or `"monospace-code"`, that have been tested to work across a wide range of systems.

## Going Further

With [tab_options()](../reference/GT.tab_options.md#great_tables.GT.tab_options) and the `opt_*()` methods, you can define the visual identity of a table at a broad level. The structured naming convention makes it straightforward to find and set the options you need.

When the option you need doesn't exist, [opt_css()](../reference/GT.opt_css.md#great_tables.GT.opt_css) lets you add your own CSS rules to the table. Give the table an ID with [with_id()](../reference/GT.with_id.md#great_tables.GT.with_id) (or `GT(id=...)`) so that the rules can be scoped to it without affecting other tables on the page.

Options set this way belong to one table. To give many tables the same look, put the options in a [Theme](../reference/Theme.md#great_tables.Theme) and apply it with [opt_theme()](../reference/GT.opt_theme.md#great_tables.GT.opt_theme), or start from one of the premade looks of [opt_stylize()](../reference/GT.opt_stylize.md#great_tables.GT.opt_stylize). The next page, [Themes](themes.md), covers both.
