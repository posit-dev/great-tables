# GTI.i\_row\_details()

Let readers show more about each row, under it.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/gti.py#L2006-L2119)

```python
GTI.i_row_details(content)
```

Some rows have more to them than fits in a column: a description, notes, or a small table of
their own. Kept as details, it's there for the reader who wants it, without making every row
taller or the table wider.

Each row with details gets a button (in its first cell) that shows them under the row,
across the table, and hides them again; on a touch screen, tapping the row does too (with
[`i_selection()`](GTI.i_selection.md#great_tables.GTI.i_selection), its checkbox selects it then). A row's
details are a table (a [GT](GT.md#great_tables.GT) table, shown as it is on its own) or text ([html()](html.md#great_tables.md) or [md()](md.md#great_tables.md)
text, or a string, shown as it is). They're made from `content=`: a function, which gets
each row's values and returns the row's details, or the name of a column with each row's
details in it, which is left out of the table. The info panel (from the (i) button in the
control bar) has buttons that show and hide the details of every row.

The function gets a row's values as the data has them (not as they're formatted), as a
dict of the data's column names to the row's values, with those of the columns the table
hides (with [`cols_hide()`](GT.cols_hide.md#great_tables.GT.cols_hide)), so they can be what the
details are made of. With `None` (or, in a column, a missing value or an empty string), a
row has no details, and no button.

The details are made as the table is rendered, and are in its HTML, but aren't shown until
a reader opens them (nor without the table's script running); they aren't searched,
filtered, or exported. Open details follow their row as the rows are sorted, filtered and
paged. They're shown apart from the page's styles (in a shadow root), so that a table in
them looks as it does on its own, in the table's font and text color. Each [GT](GT.md#great_tables.GT) table has
its own CSS, so a table with many of them in its rows\' details is a larger page. In a
table that drops columns to fit a narrow container (see
[`i_responsive()`](GTI.i_responsive.md#great_tables.GTI.i_responsive)), the details are under the columns
dropped from the row.

The [*Row Details*](../user-guide/gti-tables.md#row-details) section of the **User Guide**
has more examples.

## Parameters

::: {.definition-list}

* `content: Callable[[dict[str, Any]], Any] | str | None`
  - A function that takes a row's values (a dict) and returns its details: a [GT](GT.md#great_tables.GT) table
    (not an interactive one), [html()](html.md#great_tables.md) or [md()](md.md#great_tables.md) text, a string, or `None` (no details).
    Or the name of a column with each row's details in it. With `None`, the rows have no
    details.

:::

## Returns

::: {.definition-list}

* `GTI`
  - The GTI object is returned.

:::

## Examples

Here's a table of cars, each with a sentence about its engine under it, made from columns
that the table hides.

```{.python .cell-code}
from great_tables import GTI, md
from great_tables.data import gtcars

cars = gtcars[["mfr", "model", "year", "trim", "hp", "hp_rpm", "trq", "msrp"]].head(10)


def engine(row):
    return md(
        f"The **{row['trim']}** makes {row['hp']:.0f} hp at {row['hp_rpm']:,.0f} rpm, "
        f"and {row['trq']:.0f} lb-ft of torque."
    )


(
    GTI(cars, rowname_col="model")
    .cols_hide(columns=["trim", "hp", "hp_rpm", "trq"])
    .fmt_currency(columns="msrp", decimals=0)
    .i_row_details(engine)
)
```

*\[Rich HTML output --- view on the documentation site\]*

A row's details can be a table of their own. Here, each of Ontario's ten largest
municipalities has a table of its population at each census.

```{.python .cell-code}
import pandas as pd
from great_tables import GT
from great_tables.data import towny

years = [1996, 2001, 2006, 2011, 2016, 2021]
counts = [f"population_{year}" for year in years]
largest = towny.nlargest(10, "population_2021")[["name", "status", *counts]]


def populations(row):
    census = pd.DataFrame({"census": years, "population": [row[c] for c in counts]})
    return (
        GT(census)
        .cols_label(census="Census", population="Population")
        .fmt_integer(columns="population")
    )


(
    GTI(largest, rowname_col="name")
    .cols_hide(columns=counts[:-1])
    .fmt_integer(columns="population_2021")
    .i_row_details(populations)
)
```

*\[Rich HTML output --- view on the documentation site\]*
