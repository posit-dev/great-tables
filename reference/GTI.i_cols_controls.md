# GTI.i\_cols\_controls()

Choose which columns readers can sort by, search, resize, hide, move, and group the rows by, which are only for querying, and whose colors follow the rows kept.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/gti.py#L1111-L1344)

```python
GTI.i_cols_controls(
    columns=None,
    *,
    sortable=None,
    searchable=None,
    resizable=None,
    hideable=None,
    reorderable=None,
    groupable=None,
    display=None,
    data_color=None,
)
```

Where the table lets readers sort it ([`i_sorting()`](GTI.i_sorting.md#great_tables.GTI.i_sorting)),
search it ([`i_search()`](GTI.i_search.md#great_tables.GTI.i_search)), and resize its columns
([`i_resizing()`](GTI.i_resizing.md#great_tables.GTI.i_resizing)), they can do so with every column, by
default. This leaves some columns out: an unsortable column's label has no sort button
(though the column can still be filtered, and [`i_view()`](GTI.i_view.md#great_tables.GTI.i_view)
can still sort by it), the search doesn't look in (or highlight) an unsearchable column's
cells (though its own filter does), and an unresizable column's label has no handle.

Readers can't hide any column, by default. Making some hideable puts a "Columns" button in
the control bar, whose panel has a checkbox for each of them, to hide it or show it again.
A hidden column's cells are hidden in every row (with a spanner over only hidden columns),
the search doesn't look in it, and exports leave it out, but a filter on it still keeps
the rows it keeps. The stub and the row group column can't be hidden (naming them for
`hideable=` does nothing), and neither can columns
[`cols_hide()`](GT.cols_hide.md#great_tables.GT.cols_hide) hid, which aren't in the table at all.

Nor can readers move any column, by default. Making some reorderable lists them in the
"Columns" panel too, in the order shown, where each can be dragged to another place, or
moved one place at a time with its arrow buttons (or Alt+↑ and Alt+↓). A column's cells
move in every row, and exports have the columns in the order shown. A column moves only
among the reorderable columns next to it with the same spanners over them (and pinned to
the same side, if pinned): it can't leave its spanner, or pass a column readers can't move.
The author's order (as [`cols_move()`](GT.cols_move.md#great_tables.GT.cols_move) and the like set it)
is the one the table is first shown in, and the one resetting the view goes back to. The
stub and the row group column can't be moved (naming them for `reorderable=` does
nothing).

Nor can readers group the rows by any column, by default. Making some groupable puts a
"Group rows" button in the control bar, whose panel lists them (and "None"), to group the
rows by one of them: each of its values gets a heading (with its text, as its first row's
cell shows it, and the number of rows the search and filters keep), and the rows with it
come under it, sorted as the table is. The groups are in the order of their values
(ascending, or descending if the table is sorted by the column so), with the rows missing
a value last, under "(Missing)". On a page, each group with rows on it has its heading. The
grouping is part of the view, as [`i_view()`](GTI.i_view.md#great_tables.GTI.i_view) can set it. A
column the table can't be sorted by (one of images, say) can't be grouped by, nor can the
stub (naming them for `groupable=` does nothing), and a table with row groups or summary
rows can't have any groupable column.

A column can also be left out of the table but kept for querying, with `display=False`.
It isn't shown (as with [`cols_hide()`](GT.cols_hide.md#great_tables.GT.cols_hide), and readers can't
show it), but a filter on it ([`i_cols_filter()`](GTI.i_cols_filter.md#great_tables.GTI.i_cols_filter))
works, from the query bar, and the table can be sorted by it, as by an unsortable column
(with [`i_view()`](GTI.i_view.md#great_tables.GTI.i_view), or by a view kept in the URL). Its filter
goes by the text its cells would show (a facet lists its values with that text, too). The
search doesn't look in it, and exports leave it out, but the code copied for the view
filters and sorts by it. This is also how a column that [cols\_hide()](GT.cols_hide.md#great_tables.GT.cols_hide) hid can be kept for
querying. The stub and the row group column can't be left out (naming them for
`display=False` is an error), and neither can every column of a table without a stub.

A column's colors from [`data_color()`](GT.data_color.md#great_tables.GT.data_color) are made from
all of its rows, and stay as they are when the rows are searched or filtered, by default
(`data_color="keep"`). With `data_color="recompute"`, they're made again from the rows the
search and filters keep (and a linked table's selection, with
[`i_link()`](GTI.i_link.md#great_tables.GTI.i_link)), as [data\_color()](GT.data_color.md#great_tables.GT.data_color) would make them from those rows
alone, so that its whole palette is spread over them (the table's first colors come back
once every row is shown again). Sorting the rows or turning the page doesn't change them.
Only colors that depend on the rows can change: those [data\_color()](GT.data_color.md#great_tables.GT.data_color) made down a column
(not with `direction="row"`), from a domain it found in the values (not with `domain=`,
nor from an ordered categorical's levels), and without `fn=`. A missing value keeps its
`na_color=`, and a cell a later style colors (with [tab\_style()](GT.tab_style.md#great_tables.GT.tab_style), or another
[data\_color()](GT.data_color.md#great_tables.GT.data_color)) keeps that style's colors.

Each call sets what it's given for the columns it's given, so that some columns can be
left out of one thing, and others another; a later call for a column replaces what an
earlier one set.

The [*Choosing What Readers Can Do with Each
Column*](../user-guide/gti-tables.md#choosing-what-readers-can-do-with-each-column),
[*Grouping Rows*](../user-guide/gti-tables.md#grouping-rows) and [*Colors from the Rows
Kept*](../user-guide/gti-tables.md#colors-from-the-rows-kept) sections of the **User
Guide** have more examples.

## Parameters

::: {.definition-list}

* `columns: SelectExpr = None`
  - The columns: a column name, a list of them, or a selector (e.g., Polars\'
    `cs.numeric()`). With `None` (the default), every column but the stub (which can be
    named). The row group column can't be one of them.
* `sortable: bool | None = None`
  - Whether readers can sort by the columns, search them, resize them, hide them, move
    them, and group the rows by them. With `None` (the default), the columns are left as
    they are.
* `searchable: bool | None = None`
  - Whether readers can sort by the columns, search them, resize them, hide them, move
    them, and group the rows by them. With `None` (the default), the columns are left as
    they are.
* `resizable: bool | None = None`
  - Whether readers can sort by the columns, search them, resize them, hide them, move
    them, and group the rows by them. With `None` (the default), the columns are left as
    they are.
* `hideable: bool | None = None`
  - Whether readers can sort by the columns, search them, resize them, hide them, move
    them, and group the rows by them. With `None` (the default), the columns are left as
    they are.
* `reorderable: bool | None = None`
  - Whether readers can sort by the columns, search them, resize them, hide them, move
    them, and group the rows by them. With `None` (the default), the columns are left as
    they are.
* `groupable: bool | None = None`
  - Whether readers can sort by the columns, search them, resize them, hide them, move
    them, and group the rows by them. With `None` (the default), the columns are left as
    they are.
* `display: bool | None = None`
  - Whether the columns are in the table (`True`), or left out of it and kept only for
    querying (`False`). With `None` (the default), the columns are left as they are.
* `data_color: DataColorMode | None = None`
  - Whether the columns\' colors from [data\_color()](GT.data_color.md#great_tables.GT.data_color) stay as they are when the rows are
    searched or filtered (`"keep"`), or are made again from the rows kept (`"recompute"`).
    With `None` (the default), the columns are left as they are.

:::

## Returns

::: {.definition-list}

* `GTI`
  - The GTI object is returned.

:::

## Examples

Here's a table of Ontario's municipalities whose search looks only at their names, and
that can't be sorted by status.

```{.python .cell-code}
from great_tables import GTI
from great_tables.data import towny

(
    GTI(towny[["name", "status", "population_2021"]], rowname_col="name")
    .fmt_integer(columns="population_2021")
    .i_cols_controls(columns=["status", "population_2021"], searchable=False)
    .i_cols_controls(columns="status", sortable=False)
)
```

*\[Rich HTML output --- view on the documentation site\]*

A wider table whose readers can hide any of its census years, from the "Columns" button
in the control bar:

```{.python .cell-code}
years = [f"population_{year}" for year in range(1996, 2022, 5)]

(
    GTI(towny[["name", *years]].head(10), rowname_col="name")
    .fmt_integer(columns=years)
    .i_cols_controls(columns=years, hideable=True)
)
```

*\[Rich HTML output --- view on the documentation site\]*

The same years, which readers can put in another order (but not the municipality's status,
which stays first):

```{.python .cell-code}
(
    GTI(towny[["name", "status", *years]].head(10), rowname_col="name")
    .fmt_integer(columns=years)
    .i_cols_controls(columns=years, reorderable=True)
)
```

*\[Rich HTML output --- view on the documentation site\]*

A table whose readers can group the municipalities by their status, from the "Group rows"
button in the control bar:

```{.python .cell-code}
(
    GTI(towny[["name", "status", "population_2021"]], rowname_col="name")
    .fmt_integer(columns="population_2021")
    .i_cols_controls(columns="status", groupable=True)
)
```

*\[Rich HTML output --- view on the documentation site\]*

A table of the municipalities\' names and populations that can be filtered by their status,
which it doesn't show (the filter is in the query bar, from the `{ }` button in the control
bar):

```{.python .cell-code}
(
    GTI(towny[["name", "status", "population_2021"]], rowname_col="name")
    .fmt_integer(columns="population_2021")
    .i_cols_controls(columns="status", display=False)
    .i_cols_filter(columns="status")
    .i_view(filter='status in ("single-tier")')
)
```

*\[Rich HTML output --- view on the documentation site\]*

A table whose populations are colored from the rows the search keeps: search for "lake",
and the darkest blue goes to the most populous of the municipalities named for one
(Kawartha Lakes), rather than to Toronto.

```{.python .cell-code}
(
    GTI(towny[["name", "status", "population_2021"]], rowname_col="name")
    .fmt_integer(columns="population_2021")
    .data_color(columns="population_2021", palette="Blues")
    .i_cols_controls(columns="population_2021", data_color="recompute")
)
```

*\[Rich HTML output --- view on the documentation site\]*
