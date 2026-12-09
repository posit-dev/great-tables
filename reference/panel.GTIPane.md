# panel.GTIPane

An interactive table in a Panel app or notebook, whose view and selection are parameters.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/panel.py#L128-L474)

```python
panel.GTIPane(
    table,
    **params,
)
```

The table (a [GTI](GTI.md#great_tables.GTI) table, or a [GT](GT.md#great_tables.GT) table with [opt\_interactive()](GT.opt_interactive.md#great_tables.GT.opt_interactive)) is shown as a Panel
component, and its state is in its parameters: [query](streamlit.GTIState.md#great_tables.streamlit.GTIState.query), [search](streamlit.GTIState.md#great_tables.streamlit.GTIState.search) and [sort](streamlit.GTIState.md#great_tables.streamlit.GTIState.sort) (its view),
`rows` (the rows the view keeps) and `selection` (the rows selected). Each change the reader
makes to them sets them, so that they can be watched (with `pn.bind()`, `param.depends()` or
`.param.watch()`) like any other Panel parameter; and setting [query](streamlit.GTIState.md#great_tables.streamlit.GTIState.query), [search](streamlit.GTIState.md#great_tables.streamlit.GTIState.search), [sort](streamlit.GTIState.md#great_tables.streamlit.GTIState.sort) or
`selection` changes the table, as if the reader had. Its [data()](panel.GTIPane.md#great_tables.panel.GTIPane.data) method gives the table's
data with the rows its view keeps (or with `selected=True`, those selected).

A [GTI](GTI.md#great_tables.GTI) table with more rows than the browser is quick with keeps them in Python instead (see
[`i_scale()`](GTI.i_scale.md#great_tables.GTI.i_scale)), and sends the browser a page at a time. Then
`rows` is found in Python (without linked tables\' selections).

The [*Using the Table in a Panel
App*](../user-guide/gti-in-python-and-apps.md#using-the-table-in-a-panel-app) section of the
**User Guide** has an app, which can be run there in the browser, that shows the rows a reader
selects as a table of their own.

## Parameters

::: {.definition-list}

* `table: GT`
  - The table to show: a [GTI](GTI.md#great_tables.GTI) table, or a [GT](GT.md#great_tables.GT) table with [opt\_interactive()](GT.opt_interactive.md#great_tables.GT.opt_interactive).
* `**params: Any`
  - Panel's parameters of a component (e.g., `margin=`, `visible=`), and the pane's own
    `query=`, `search=`, `sort=` and `selection=`, which are set after the table's own view
    and selection (as if they were set once the pane's made), and checked as they are then.

:::

## Examples

```python
import panel as pn
from great_tables import GTI, exibble
from great_tables.panel import GTIPane

pn.extension()

table = GTIPane(
    GTI(exibble).i_cols_filter(columns="fctr", type="facet").i_selection("multiple")
)


def selected(selection):
    return exibble.iloc[selection]


pn.Column(table, pn.bind(selected, table.param.selection)).servable()
```

## Methods

| Name                                       | Description                                                                                                                                                                                              |
| ------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [data()](#great_tables.panel.GTIPane.data) | The table's data, with the rows its view keeps, in the order shown (see `rows`), or with `selected=True`, the rows selected (in data order): a DataFrame of the data's library, with all of its columns. |

:  {.gd-summary-table .caption-top .table}

### data()

The table's data, with the rows its view keeps, in the order shown (see `rows`), or with `selected=True`, the rows selected (in data order): a DataFrame of the data's library, with all of its columns.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/panel.py#L422-L454)

```python
data(selected=False)
```

#### Parameters

::: {.definition-list}

* `selected: bool = False`
  - Whether to give the rows selected, rather than those the view keeps.

:::

#### Returns

::: {.definition-list}

* `DataFrameLike`
  - The table's data (a Pandas or a Polars DataFrame, as it was given), with those rows.

:::

#### Raises

::: {.definition-list}

* `RuntimeError`
  - If the rows the view keeps aren't known yet, as before the browser has shown the
    table.

:::
