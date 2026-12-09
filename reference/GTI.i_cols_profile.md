# GTI.i\_cols\_profile()

Show how the columns\' values are spread, in a small plot under their labels.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/gti.py#L1491-L1606)

```python
GTI.i_cols_profile(
    columns=None,
    plot="auto",
)
```

Before readers sort or filter a column, a profile shows them what's in it: the range of its
numbers or dates and where most of them are, its most common values, and how many are
missing, so that they can see where to start.

A column's profile is a plot under its label of the values in the rows the table shows: a
histogram of its numbers or dates (`"histogram"`: how many rows have a value in each of up
to 20 equal ranges, from the column's lowest value to its highest; or one per value, for
whole numbers or days a few apart), or a strip of its most common values (`"top"`: each
value's segment as wide as its share of the column's rows, and named in it if the name fits;
the 5 that most rows have, with a segment for the other values in more than one row and one
for the values in one row each). A column with missing values has a red bar of them too,
last (marked "∅" under a histogram), and a column whose values are each in one row (with
more than 6 of them) says how many there are rather than drawing a strip. Under the plot are
the lowest and highest values the rows show (for a histogram) or the number of values they
have (for the others), as the table formats them, and the share of the rows with a missing
value. Pointing at a bar shows its values and its number of rows. As the reader searches and
filters the table, the profiles show only the rows that are left (their ranges and values
stay the same, so that they're easy to compare), but not as the table is sorted, or paged.
Profiles are off by default, and aren't shown in a table stacked as cards.

Each call sets the profiles of the columns it's given, so that some columns can have one
plot, and others another; a later call for a column replaces what an earlier one set.

A double click or a double tap on a profile (or Enter on it) opens a larger view of it,
under its column's label: its whole caption, and its plot, with axes and the number of rows
in each bar. The [*Column Profiles*](../user-guide/gti-tables.md#column-profiles) section
of the **User Guide** has more examples.

## Parameters

::: {.definition-list}

* `columns: SelectExpr = None`
  - The columns to profile: a column name, a list of them, or a selector (e.g., Polars\'
    `cs.numeric()`). With `None` (the default), every column but the stub (which can be
    named). The row group column can't be profiled, and neither can a column left out of
    the table.
* `plot: ProfilePlot | None = "auto"`
  - The plot: `"histogram"` (for columns of numbers, dates, or dates and times), or
    `"top"` (the most common values), or `"auto"` to choose by the column: a histogram for
    numbers and dates, and the most common values otherwise. With `None`, the columns
    have no profile.

:::

## Returns

::: {.definition-list}

* `GTI`
  - The GTI object is returned.

:::

## Examples

Here's a table of Ontario's municipalities with a profile of their statuses (their most
common ones) and of their populations (a histogram), which follow the rows a search or a
filter leaves (try searching for "county").

```{.python .cell-code}
from great_tables import GTI
from great_tables.data import towny

(
    GTI(
        towny[["name", "status", "density_2021", "population_2021"]],
        rowname_col="name",
    )
    .fmt_integer(columns=["density_2021", "population_2021"])
    .i_cols_filter(columns="status")
    .i_cols_profile(columns=["status", "density_2021", "population_2021"])
)
```

*\[Rich HTML output --- view on the documentation site\]*

A column of dates (here, made from the dataset's text) has a histogram of them, from its
first date to its last.

```{.python .cell-code}
import pandas as pd
from great_tables.data import sp500

sp500_2025 = sp500[sp500["date"] >= "2025-01-01"].assign(
    date=lambda df: pd.to_datetime(df["date"])
)

(
    GTI(sp500_2025[["date", "open", "close", "volume"]])
    .fmt_date(columns="date", date_style="month_day_year")
    .fmt_currency(columns=["open", "close"])
    .fmt_number(columns="volume", compact=True)
    .i_cols_profile()
)
```

*\[Rich HTML output --- view on the documentation site\]*
