# GTI.i\_view()

Show the table filtered and sorted, as readers first see it.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/gti.py#L1608-L1823)

```python
GTI.i_view(
    filter=None,
    sort=None,
    hidden=None,
    group_by=None,
)
```

A table is often best first seen from one angle (the latest year, the largest values first,
one category) while readers can still see the rest. Filtering and sorting the data before
making the table would leave readers only those rows, in that order; with [i\_view()](GTI.i_view.md#great_tables.GTI.i_view), the
table starts there, and the rest is a click away.

The table is first shown with the rows that `filter=` keeps, in the order `sort=` gives
them, without the columns `hidden=` hides, and with the rows grouped by the column
`group_by=` names, which readers can then change (with the column filters, sort buttons,
and the bar's "Columns" and "Group rows" panels) or clear. Rows stay within
their row groups, as they do when readers sort the table, and a table whose stub has cells
merged across rows is shown as it is. Without arguments, the table is shown with all its
rows and columns, in order (the default).

The view is checked against the table when it's rendered, so [i\_view()](GTI.i_view.md#great_tables.GTI.i_view) can come before or
after the methods it depends on (as [`i_cols_filter()`](GTI.i_cols_filter.md#great_tables.GTI.i_cols_filter));
a clause on a column without a filter of its type, or a sort by a column the table can't be
sorted by, is then an error. The [*Filtering the
Rows*](../user-guide/gti-tables.md#filtering-the-rows) section of the **User Guide** has
more on the query, and [*Sorting by Several Columns, and the
Keyboard*](../user-guide/gti-tables.md#sorting-by-several-columns-and-the-keyboard) on the
sort.

## Parameters

::: {.definition-list}

* `filter: str | dict[str, Any] | None = None`
  - The filters, as a query: `{"and": [clauses]}`, where a clause is a dictionary with a
    column (`"col"`), an operation (`"op"`), and a value (`"value"`), and keeps the rows
    that it's true of. A clause's column needs a filter (see
    [`i_cols_filter()`](GTI.i_cols_filter.md#great_tables.GTI.i_cols_filter)) of a type that has its
    operation: `"contains"` for a text filter (the value is the text, matched as readers\'
    typing is), or `"matches"` (the value is a regular expression, which has a match in
    the text a cell shows, as it is: with its case and accents), `"in"` for a facet (a
    list of values, with `None` for a missing value), and `"gte"` (at least), `"lte"` (at
    most), `"gt"` (more than) and `"lt"` (less than) for a range (a number) or a date
    filter (a date, as `"2015-06-15"`: for a column of dates and times, its midnight, so
    `"gt"` keeps 09:30 that day). A range or date filter has `"top_n"` and `"bottom_n"`
    too, whose value is a whole number, n, at least 1: they keep the rows with the n
    largest (or smallest) values of all the table's rows, and those tied with the n-th
    (so `{"col": "population_2021", "op": "top_n", "value": 10}` keeps the ten most
    populous, and any tied with the tenth), but not a missing value, NaN or an infinity.
    A `"matches"` pattern is in the part of regular
    expressions\' syntax that the browser, Polars, Pandas and PyArrow read alike:
    characters (`\` before punctuation for the character itself), `.`, `^` and `$` (the
    start and end of the text), classes as `[a-z]` and `[^0-9]`, `\d`, `\w` and `\s`
    (ASCII's), groups (`(...)` or `(?:...)`) and `|`, and repeats (`*`, `+`, `?`, and
    `{n,m}`); a pattern starting with `(?i)` ignores case. A clause
    `{"col": ..., "op": "is_null"}`, without a value, keeps the rows whose value is missing
    (`None`, or NaN in a column of floats), in a column with any type of filter. A column
    can have one clause of each operation. With `None` (the default), the rows aren't
    filtered.

    A part of the query can be a group instead of a clause: `{"or": [parts]}` keeps the
    rows that any of its parts keeps, `{"and": [parts]}` those that all of them keep, and
    `{"not": part}` those that its part doesn't keep (a row whose value is missing, which
    a clause doesn't keep, is kept by `"not"`). Groups can be in groups, and a column can
    have one clause of each operation in each `"and"`. The column filters show the
    query's clauses, and the bar below the table shows each group (and each `"is_null"`,
    `"matches"`, `"gt"`, `"lt"`, `"top_n"` and `"bottom_n"` clause), which readers can
    edit as text, or remove.

    The query can be written as text instead: clauses joined by `and`, each a column name
    and then `contains` and a string, `matches` and a pattern between slashes, `in` and
    values in parentheses, `>=`, `<=`, `>` or `<` and a number (or a date in double
    quotes), `top` or `bottom` and a whole number, or `is null` (e.g.,
    `'status in ("single-tier") and population_2021 >= 10000'`, `"name matches /^st\./i"`,
    `"population_2021 top 10"`, or `"population_2016 is null"`; `is not null` is `not`
    and `is null`, and so are `not in`, `not contains` and `not matches`, as in
    `'status not in ("city")'`). Strings
    are in double quotes, and values are written as in JSON (`null` for a missing value,
    `true` and `false`). A pattern's flag `i` is its `(?i)`, and a `/` in it is escaped
    (`\/`) but in a class. A column name that isn't letters, digits and underscores goes in
    backticks (`` `Name of town` ``). Groups are written with `or`, `not` and parentheses,
    `not` binding tighter than `and`, and `and` tighter than `or` (e.g.,
    `'population_2021 >= 10000 and (status in ("lower-tier") or not name contains "ton")'`).
* `sort: str | list[str] | None = None`
  - The columns to sort by: a column name, or a list of them (the first sorts the rows,
    the next sorts the rows that tie, and so on), each in ascending order, or descending
    with a `-` before its name (e.g., `"-population_2021"`). Missing values are last. The
    columns can be sorted even if readers can't sort them
    ([`i_sorting(False)`](GTI.i_sorting.md#great_tables.GTI.i_sorting), or
    [`i_cols_controls(sortable=False)`](GTI.i_cols_controls.md#great_tables.GTI.i_cols_controls)). With `None`
    (the default), the rows keep their order.
* `hidden: SelectExpr = None`
  - The columns to hide, which readers can show again: a column name, a list of them, or a
    selector (e.g., Polars\' `cs.numeric()`). Readers have to be able to hide them (see
    [`i_cols_controls(hideable=True)`](GTI.i_cols_controls.md#great_tables.GTI.i_cols_controls)). With `None`
    (the default), none are hidden.
* `group_by: str | None = None`
  - The column to group the rows by, which readers can change: a column name. Readers have
    to be able to group the rows by it (see
    [`i_cols_controls(groupable=True)`](GTI.i_cols_controls.md#great_tables.GTI.i_cols_controls)). With `None`
    (the default), the rows aren't grouped.

:::

## Returns

::: {.definition-list}

* `GTI`
  - The GTI object is returned.

:::

## Examples

Here's a table of Ontario's municipalities, first showing the single-tier ones with at
least 10,000 people, most populous first. Readers can change the filters (or clear them)
in the column labels or the bar below the table, and the sort with the sort buttons.

```{.python .cell-code}
from great_tables import GTI
from great_tables.data import towny

(
    GTI(towny[["name", "status", "population_2021"]], rowname_col="name")
    .fmt_integer(columns="population_2021")
    .i_cols_filter(columns=["status", "population_2021"])
    .i_view(
        filter={
            "and": [
                {"col": "status", "op": "in", "value": ["single-tier"]},
                {"col": "population_2021", "op": "gte", "value": 10000},
            ]
        },
        sort="-population_2021",
    )
)
```

*\[Rich HTML output --- view on the documentation site\]*

The same view, with its filter written as text:

```{.python .cell-code}
(
    GTI(towny[["name", "status", "population_2021"]], rowname_col="name")
    .fmt_integer(columns="population_2021")
    .i_cols_filter(columns=["status", "population_2021"])
    .i_view(
        filter='status in ("single-tier") and population_2021 >= 10000',
        sort="-population_2021",
    )
)
```

*\[Rich HTML output --- view on the documentation site\]*

The single-tier municipalities with at least 100,000 people, and the lower-tier ones with
at least 50,000, with an `or` group (which the bar shows, as it isn't one column's
filter):

```{.python .cell-code}
(
    GTI(towny[["name", "status", "population_2021"]], rowname_col="name")
    .fmt_integer(columns="population_2021")
    .i_cols_filter(columns=["status", "population_2021"])
    .i_view(
        filter=(
            'status in ("single-tier") and population_2021 >= 100000 '
            'or status in ("lower-tier") and population_2021 >= 50000'
        ),
        sort="-population_2021",
    )
)
```

*\[Rich HTML output --- view on the documentation site\]*

A table first shown with only the latest census year, whose readers can show the others
from the "Columns" button in the control bar:

```{.python .cell-code}
years = [f"population_{year}" for year in range(1996, 2022, 5)]

(
    GTI(towny[["name", *years]].head(10), rowname_col="name")
    .fmt_integer(columns=years)
    .i_cols_controls(columns=years, hideable=True)
    .i_view(hidden=years[:-1])
)
```

*\[Rich HTML output --- view on the documentation site\]*

A table first shown with the municipalities grouped by their status, most populous first
in each group, which readers can group otherwise (or not at all) from the "Group rows"
button in the control bar:

```{.python .cell-code}
(
    GTI(towny[["name", "status", "population_2021"]], rowname_col="name")
    .fmt_integer(columns="population_2021")
    .i_cols_controls(columns="status", groupable=True)
    .i_view(sort="-population_2021", group_by="status")
)
```

*\[Rich HTML output --- view on the documentation site\]*
