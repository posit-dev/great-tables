# GTI.i\_link()

Link the table to others on the page, so that the rows selected in one filter the others.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/gti.py#L2121-L2209)

```python
GTI.i_link(
    group,
    on=None,
)
```

A summary table and a detailed one (makes and their cars, regions and their towns) are often
shown together. Linked, the summary becomes a way into the details: selecting a row of one
shows the rows of the other that belong to it.

Tables with the same `group=` are linked by their `on=` column, which each of them has in
its data (it can be a hidden one). When a reader selects rows in one of them (which
[`i_selection()`](GTI.i_selection.md#great_tables.GTI.i_selection) lets them do), each of the others
shows only its rows whose value in that column is one of the selected rows\' values;
clearing the selection shows them all again. A row with a missing value in the column
isn't linked to any. A table whose rows can't be selected is only filtered, and tables
whose rows can be filter each other (but not themselves). The tables link in the browser,
without a server: in a Quarto document, a notebook (but not across the frames some show
each cell's output in, as Colab does), or an HTML page with the tables in it.

A table filtered by another's selection says so in its control bar, with a token
("Selected in Makes: Ferrari, Lamborghini") that shows the rows again (until the
selection changes), and in its info panel. The tables are named after their titles (see
[`tab_header()`](GT.tab_header.md#great_tables.GT.tab_header)), or else their IDs. The filter is on top
of the table's own search and filters, and isn't part of its view: it isn't kept with the
view (see [`i_view_state()`](GTI.i_view_state.md#great_tables.GTI.i_view_state)), undone, or in the code
an export copies.

The [*Linked Tables*](../user-guide/gti-tables.md#linked-tables) section of the **User
Guide** has more examples.

## Parameters

::: {.definition-list}

* `group: str | None`
  - The name of the tables\' group: tables with the same one are linked. With `None`, the
    table isn't linked.
* `on: str | None = None`
  - The column of the table's data whose values link its rows to those of the others in
    the group (each of which has a column of that name).

:::

## Returns

::: {.definition-list}

* `GTI`
  - The GTI object is returned.

:::

## Examples

Here are two tables of cars, one of their makes and one of the cars themselves, linked
by the make. Select some makes in the first, and the second shows only their cars.

```{.python .cell-code}
from great_tables import GTI
from great_tables.data import gtcars

cars = gtcars[["mfr", "model", "year", "hp", "msrp"]]
makes = cars.groupby("mfr", as_index=False).agg(models=("model", "count"))

(
    GTI(makes, rowname_col="mfr")
    .tab_header(title="Makes")
    .i_selection("multiple")
    .i_link("cars", on="mfr")
)
```

*\[Rich HTML output --- view on the documentation site\]*

```{.python .cell-code}
(
    GTI(cars, rowname_col="model")
    .tab_header(title="Cars")
    .fmt_integer(columns=["year", "hp"], use_seps=False)
    .fmt_currency(columns="msrp", decimals=0)
    .i_link("cars", on="mfr")
)
```

*\[Rich HTML output --- view on the documentation site\]*
