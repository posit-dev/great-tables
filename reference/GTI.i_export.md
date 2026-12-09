# GTI.i\_export()

Let readers export the table's rows.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/gti.py#L1903-L2004)

```python
GTI.i_export(
    formats=("csv", "clipboard"),
    *,
    filename=None,
)
```

Readers who've found the rows they want often want to take them elsewhere: into a
spreadsheet, a document, a message, or code of their own. Exports give them those rows, as
they see them, rather than all of the data.

An export button in the control bar below the table opens a panel that copies the rows
(`"clipboard"`) or downloads them as a CSV, TSV or JSON file (`"csv"`, `"tsv"`, `"json"`).
It exports the rows readers see: every row the search and filters keep (on every page, not
only the one shown), in the order shown, with the columns\' text as the table shows it
(formatted, without footnote marks). The column labels are the first row, each after its
spanners\' labels (as in "Revenue -- gross"), and with row groups, the group's label is a
column before the others. With [`i_selection()`](GTI.i_selection.md#great_tables.GTI.i_selection), readers
can export the rows they've selected instead.

A copy has the rows both as a table, with the cells\' styles (for pasting into a document
or a spreadsheet), and as text, with tabs between the cells; a TSV file has them as that
text does, with a cell's tabs and line breaks as spaces. In a CSV or TSV file, a cell a
spreadsheet would read as a formula (one starting with `=`, `+`, `-` or `@`, but not a
number) starts with a `'`, so that it's read as text. A JSON file has an object for each
row instead of the labels, with each cell's text under its column's name in the data, and
the row's group label first, under `"group"` (with a `_` before it if a column has that
name). Exporting is off by default.

With `"code"`, readers can also copy code that filters and sorts the table's data (as
`df`) as their view of it does, for Polars, Pandas, or Narwhals (the library of the
data, at first). The code works on the data's values, so it leaves out the search, and
a `contains` or `matches` match is of a column's values as text (not of the text the
table shows; and `contains` ignores case, but not accents); it doesn't keep rows within
their row groups.

The [*Exporting the Rows*](../user-guide/gti-tables.md#exporting-the-rows) section of the
**User Guide** has more examples.

## Parameters

::: {.definition-list}

* `formats: ExportFormat | list[ExportFormat] | tuple[ExportFormat, …] | None = ("csv", "clipboard")`
  - How readers can export the rows: `"csv"`, `"tsv"`, `"json"`, `"clipboard"`, `"code"`,
    or a list of them (in the order of their buttons in the panel). With `None` (or none
    at all), they can't.
* `filename: str | None = None`
  - The name of the file a download makes (`".csv"`, `".tsv"` or `".json"` is added to
    it). By default, `"table"`.

:::

## Returns

::: {.definition-list}

* `GTI`
  - The GTI object is returned.

:::

## Examples

Here's a table of Ontario's municipalities that readers can filter, then download what's
left as a CSV or JSON file (`towny.csv` or `towny.json`), or copy, or copy the Pandas code
that filters the data as they have.

```{.python .cell-code}
from great_tables import GTI
from great_tables.data import towny

(
    GTI(towny[["name", "status", "population_2021"]], rowname_col="name")
    .fmt_integer(columns="population_2021")
    .i_cols_filter(columns=["status", "population_2021"])
    .i_export(["csv", "json", "clipboard", "code"], filename="towny")
)
```

*\[Rich HTML output --- view on the documentation site\]*
