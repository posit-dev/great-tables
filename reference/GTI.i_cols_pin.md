# GTI.i\_cols\_pin()

Pin columns to a side of the table, so they stay in view as it scrolls sideways.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/gti.py#L1346-L1422)

```python
GTI.i_cols_pin(
    columns=None,
    side="left",
)
```

In a wide table, a reader who scrolls to the columns on the right can lose sight of the ones
that say what each row is, or that they're comparing the others with. Pinned columns stay in
view, by the stub or at the other side.

A table wider than its container scrolls sideways, with its stub (and the row group
column, if row groups are shown as one) pinned to the left, in view. This pins other
columns too: to the left, after the stub, or to the right. Pinned columns have to be next
to their side of the table (with only other columns pinned there between them and it), so
a column further in has to be moved there first, with
[`cols_move_to_start()`](GT.cols_move_to_start.md#great_tables.GT.cols_move_to_start) or
[`cols_move_to_end()`](GT.cols_move_to_end.md#great_tables.GT.cols_move_to_end); this is checked when the
table is made, after any moves. Hidden columns don't count. A spanner over columns on
both sides of a pinned edge isn't pinned, and neither is the footer.

Pinned columns can't take up more than half of the table's container: in a narrower one,
only the stub stays pinned (until the container is wide enough again).

The sides are those of the columns\' order: the left is the stub's side, and the right is
the other. A table shown right to left (in a page that's written that way) has its stub on
the right, and so its columns pinned to the "left" are on the right, by the stub.

Each call pins (or unpins) the columns it's given, so that some columns can be pinned to
one side, and others to the other; a later call for a column replaces what an earlier one
set.

The [*Pinned Columns*](../user-guide/gti-tables.md#pinned-columns) section of the **User
Guide** has more examples, and [*Wide Tables*](../user-guide/gti-tables.md#wide-tables)
shows how a wide table scrolls.

## Parameters

::: {.definition-list}

* `columns: SelectExpr = None`
  - The columns to pin: a column name, a list of them, or a selector (e.g., Polars\'
    `cs.numeric()`). With `None` (the default), every column but the stub. The stub and
    the row group column are always pinned (naming them does nothing).
* `side: PinSide | None = "left"`
  - The side to pin the columns to: `"left"` (the stub's) or `"right"`. With `None`, the
    columns are unpinned.

:::

## Returns

::: {.definition-list}

* `GTI`
  - The GTI object is returned.

:::

## Examples

Here's a wide table of Ontario's municipalities that keeps each one's status in view, by
its name, and its latest population at the other side.

```{.python .cell-code}
from great_tables import GTI
from great_tables.data import towny

(
    GTI(towny.drop(columns="website").head(10), rowname_col="name")
    .cols_move_to_end(columns="population_2021")
    .fmt_integer(columns=["population_1996", "population_2021"])
    .i_cols_pin(columns="status")
    .i_cols_pin(columns="population_2021", side="right")
)
```

*\[Rich HTML output --- view on the documentation site\]*
