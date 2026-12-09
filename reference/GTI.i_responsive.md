# GTI.i\_responsive()

Set how the table fits a narrow container.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/gti.py#L682-L773)

```python
GTI.i_responsive(
    mode="auto",
    *,
    stack_below=420,
)
```

A table made for a wide page often has to be read in a narrow one too: on a phone, in a
sidebar, or in a notebook's narrow output. This sets how it fits, without its having to be
made again for each.

A table wider than its container can scroll sideways, with its stub (and any pinned
columns) staying in view (`"scroll"`). Or, in a container narrower than `stack_below`
pixels (on a phone, say), it can be stacked (`"stack"`): each row becomes a card, titled by
its stub, with each column's label next to its value (labels under a spanner are prefixed
with it). Row groups become headings between the cards, and summary rows become cards of
their own. The table is stacked by its CSS alone, so it's stacked before its script runs
(or without it); once it runs, the column labels are shown above the cards as chips, which
readers can sort and filter by as with the labels themselves.

Or it can drop columns until it fits (`"collapse"`): those without a priority first (from
the last), then those with the highest numbers, as
[`i_cols_priority()`](GTI.i_cols_priority.md#great_tables.GTI.i_cols_priority) set them. Each row then has a
button by its first cell that shows the columns dropped from it, under it, as labels and
values. Columns come back as the container widens. A column is never dropped if it has
priority 1, nor the stub (or the row group column); with only those left, the table
scrolls. Dropped columns are still searched, filtered and exported, and they're dropped by
the table's script, so without it the table scrolls.

With `"auto"` (the default), the table drops columns if any have a priority, and scrolls
otherwise: it's only stacked with `"stack"`. With `"stack"`, a table in a container as wide
as `stack_below` or wider is as with `"scroll"`. So is one in a container that's only as
wide as what's in it (a table's cell, or an inline block), once its script runs: before
that, such a table has no width.

Whatever the mode, in a container narrower than 30em (480 pixels, at 16px text), the control
bar folds its search, its filters as text and its "Columns" button into one "Filter & sort"
button, which opens a sheet from the foot of the window with all of them, and the table's
sort and filters; on a touch screen, so does a bar that's 30em wide or less. A search stays
in the sheet (the button is then in the accent color), and the keyboard shortcuts and the
naming of the table's parts are left out. There, a long press on a column's label opens a
sheet for that column (to sort it, filter it, or hide it), while a tap still sorts by it.

The [*Wide Tables*](../user-guide/gti-tables.md#wide-tables) and [*Narrow
Containers*](../user-guide/gti-tables.md#narrow-containers) sections of the **User Guide**
show each of these.

## Parameters

::: {.definition-list}

* `mode: ResponsiveMode = "auto"`
  - How the table fits a narrow container: `"scroll"`, `"stack"`, `"collapse"`, or
    `"auto"`.
* `stack_below: float = 420`
  - The container width (in pixels) below which the table is stacked, with `"stack"`.

:::

## Returns

::: {.definition-list}

* `GTI`
  - The GTI object is returned.

:::

## Examples

Here's a table that's stacked in a container narrower than 420 pixels (narrow the window
to see its cards).

```{.python .cell-code}
from great_tables import GTI
from great_tables.data import towny

towny_mini = towny[["name", "status", "population_2021", "density_2021"]]

GTI(towny_mini, rowname_col="name").i_responsive("stack")
```

*\[Rich HTML output --- view on the documentation site\]*

And a wider one that drops its columns from the last as the window narrows, keeping the
latest population (narrow the window, then use a row's button to see what it dropped).

```{.python .cell-code}
years = [f"population_{year}" for year in (1996, 2001, 2006, 2011, 2016, 2021)]

(
    GTI(towny[["name", "status", *years]].head(10), rowname_col="name")
    .fmt_integer(columns=years)
    .i_cols_priority(columns="population_2021")
    .i_responsive("collapse")
)
```

*\[Rich HTML output --- view on the documentation site\]*
