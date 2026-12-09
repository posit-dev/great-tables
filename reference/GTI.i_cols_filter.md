# GTI.i\_cols\_filter()

Let readers filter the table by its columns.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/gti.py#L964-L1109)

```python
GTI.i_cols_filter(
    columns=None,
    type="auto",
)
```

A search looks for text anywhere in a row; filters let readers narrow the table by what's in
a column: a range of numbers or dates, a choice of its values, or text in it alone.
Together, they can keep the rows a question is about (the single-tier municipalities of over
10,000 people, say).

A filtered column has a filter button in its label, which opens the column's filter. Its
rows are filtered by the text they show (`"text"`: those with a cell containing what's
typed, ignoring case and accents, as the search does), by a choice of the column's values
(`"facet"`: a checklist of them, each with the number of rows that have it, given the
other filters and the search), by a range of its numbers (`"range"`: at least one value,
and at most another), by a range of its dates (`"date"`: from one date, to another,
picked in date fields, or date and time fields for a column with times), or by one of its
booleans (`"bool"`: any value, true, false, or missing, with the number of rows that have
each, and their text as the table shows it). The facets, ranges, date ranges and booleans
go by the column's values, not by how they're formatted. Rows are shown when they
pass every filter, and the search; the info panel (from the (i) button in the control bar)
says how many filters there are, and can clear them. The bar also shows the filters that
are on, and its `{ }` button opens them as text, a query as
[`i_view()`](GTI.i_view.md#great_tables.GTI.i_view) takes it, which readers can edit (with suggestions
as they type, and a column's label in place of its name, which is put there for it).
Filters are off by default.

Each call sets the filters of the columns it's given, so that some columns can be filtered
one way, and others another; a later call for a column replaces what an earlier one set.

The [*Filtering the Rows*](../user-guide/gti-tables.md#filtering-the-rows) section of the
**User Guide** has more examples, and the query that the filters can be written as.

## Parameters

::: {.definition-list}

* `columns: SelectExpr = None`
  - The columns to filter by: a column name, a list of them, or a selector (e.g., Polars\'
    `cs.numeric()`). With `None` (the default), every column but the stub (which can be
    named). The row group column can't be filtered.
* `type: FilterType | None = "auto"`
  - How the columns are filtered: `"text"`, `"facet"`, `"range"` (for columns of
    numbers), `"date"` (for columns of dates, or dates and times without a time zone), or
    `"bool"` (for columns of booleans), or `"auto"` to choose by the column: a range for
    numbers, a date range for dates, a bool filter for booleans, a facet for categories
    (and text columns with only a few values, each repeated), and text otherwise. With
    `None`, the columns aren't filtered.

:::

## Returns

::: {.definition-list}

* `GTI`
  - The GTI object is returned.

:::

## Examples

Here's a table of Ontario's municipalities that can be filtered by status (a facet, as
there are only a few of them) and population (a range).

```{.python .cell-code}
from great_tables import GTI
from great_tables.data import towny

(
    GTI(towny[["name", "status", "population_2021"]], rowname_col="name")
    .fmt_integer(columns="population_2021")
    .i_cols_filter(columns=["status", "population_2021"])
)
```

*\[Rich HTML output --- view on the documentation site\]*

A column of dates (here, made from the dataset's text) is filtered by a date range, from
one date to another.

```{.python .cell-code}
import pandas as pd
from great_tables.data import sp500

sp500_2025 = sp500[sp500["date"] >= "2025-01-01"].assign(
    date=lambda df: pd.to_datetime(df["date"])
)

(
    GTI(sp500_2025[["date", "open", "close"]])
    .fmt_date(columns="date", date_style="month_day_year")
    .fmt_currency(columns=["open", "close"])
    .i_cols_filter(columns="date")
)
```

*\[Rich HTML output --- view on the documentation site\]*

A column of booleans (here, whether a nuclide is stable) is filtered by one of its values,
shown as the table shows them.

```{.python .cell-code}
from great_tables.data import nuclides

nuclides_mini = nuclides[["nuclide", "z", "n", "is_stable"]].head(20).assign(
    is_stable=lambda df: df["is_stable"] == "TRUE"
)

(
    GTI(nuclides_mini)
    .fmt_tf(columns="is_stable", tf_style="yes-no")
    .i_cols_filter(columns="is_stable")
)
```

*\[Rich HTML output --- view on the documentation site\]*
