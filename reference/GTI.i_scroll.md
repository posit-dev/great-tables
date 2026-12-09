# GTI.i\_scroll()

Make the table's body scroll, within a height.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/gti.py#L627-L680)

```python
GTI.i_scroll(height)
```

A long table pushes whatever comes after it down the page. Given a height, it takes up that
much room, wherever it is (in a dashboard, or beside other output), and its rows scroll
within it.

The table takes up no more than `height`, and its body scrolls within it, with the column
labels (and the table's header) staying in view. By default, a table grows with its rows.

With the control bar, readers can drag the foot of the body down or up (or use the arrow
keys and Page Up and Page Down on it) for a taller or shorter one: from a row's height to
all of the rows. Double-clicking it (or pressing Enter) puts `height` back, as resetting
the view does; the height is kept with the view (see
[`i_view_state()`](GTI.i_view_state.md#great_tables.GTI.i_view_state)).

Each row group's heading sticks below the column labels while its rows go by, and the grand
summary rows stick to the bottom; the footnotes and source notes scroll with the body. With
pages (see [`i_pagination()`](GTI.i_pagination.md#great_tables.GTI.i_pagination)), each page scrolls within
the height. The [*Scrolling in Place*](../user-guide/gti-tables.md#scrolling-in-place)
section of the **User Guide** has more examples.

## Parameters

::: {.definition-list}

* `height: str | float | None`
  - The most the table can take up: a CSS length (e.g., `"400px"` or `"60vh"`) or a number
    of pixels. With `None` (or `"auto"`), the table grows with its rows.

:::

## Returns

::: {.definition-list}

* `GTI`
  - The GTI object is returned.

:::

## Examples

Here's a table of all its rows, in a body that scrolls.

```{.python .cell-code}
from great_tables import GTI
from great_tables.data import towny

GTI(towny[["name", "population_2021"]]).i_pagination(False).i_scroll(400)
```

*\[Rich HTML output --- view on the documentation site\]*
