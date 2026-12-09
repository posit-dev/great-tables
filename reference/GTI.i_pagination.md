# GTI.i\_pagination()

Split the table's rows into pages.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/gti.py#L504-L577)

```python
GTI.i_pagination(
    enabled=True,
    *,
    page_size=10,
    page_sizes=(10, 25, 50, 100),
    info=True,
)
```

Pages keep a long table to a height that fits on the screen, so that readers can see its
column labels and its controls as they read, and so that the page the table is on doesn't
run on for as many screens as the table has rows.

With pagination, readers see a page of rows at a time, with arrows in the control bar below
the table to go from page to page (as do the arrow keys, Page Up and Page Down, and Home and
End, with the table clicked or focus in it). Between the arrows is the page and the number
of pages, which can be clicked to type the page to go to. Each page is as tall as a full
one, so the controls stay in place. The (i) button at the end of the bar opens the table's
info panel, which says which rows are shown and has the choice of page size. Readers can
also drag the foot of the page's rows (the line between the last row and the grand summary
rows or footer) down or up, for a row more or fewer on each page, from one row to all of
them, or focus it and use the arrow keys; Enter or a double click on it goes back to
`page_size`, as does the bar's reset. Pagination is on by default, with ten rows to a page.

Without pages, every row is shown at once, which suits a short table, or one that scrolls
within a height of its own (see [`i_scroll()`](GTI.i_scroll.md#great_tables.GTI.i_scroll); with both, each
page scrolls within the height). A table whose rows are kept in Python (see
[`i_scale()`](GTI.i_scale.md#great_tables.GTI.i_scale)) always has pages. The **User Guide** shows the
page controls in [*The Parts of a `GTI`
Table*](../user-guide/gti-tables.md#the-parts-of-a-gti-table).

## Parameters

::: {.definition-list}

* `enabled: bool = True`
  - Whether the rows are split into pages. Without pagination, all of the rows are shown.
* `page_size: int = 10`
  - How many rows are on a page, to begin with.
* `page_sizes: list[int] | tuple[int, …] | None = (10, 25, 50, 100)`
  - The page sizes readers can choose from, in the info panel (as well as `page_size`).
    With `None` (or none at all), readers can't change the page size (and there's no
    handle to drag at the foot of the rows).
* `info: bool = True`
  - Whether the info panel says which rows are shown (as in "21--30 of 215 rows").

:::

## Returns

::: {.definition-list}

* `GTI`
  - The GTI object is returned.

:::

## Examples

Here's a table with 20 rows to a page, which readers can change to 50.

```{.python .cell-code}
from great_tables import GTI
from great_tables.data import towny

GTI(towny[["name", "population_2021"]]).i_pagination(page_size=20, page_sizes=[20, 50])
```

*\[Rich HTML output --- view on the documentation site\]*
