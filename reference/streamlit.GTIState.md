# streamlit.GTIState

An interactive table's state in a Streamlit app, as [st\_gti()](streamlit.st_gti.md#great_tables.streamlit.st_gti) gives it.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/streamlit.py#L122-L189)

```python
streamlit.GTIState(
    view,
    rows,
    selection,
)
```

The state is a frozen dataclass, made by [`st_gti()`](streamlit.st_gti.md#great_tables.streamlit.st_gti) rather
than by the app. Its [query](streamlit.GTIState.md#great_tables.streamlit.GTIState.query), [search](streamlit.GTIState.md#great_tables.streamlit.GTIState.search) and [sort](streamlit.GTIState.md#great_tables.streamlit.GTIState.sort) properties give those parts of its `view`
directly. To change the table's state from the app, use
[`update_gti()`](streamlit.update_gti.md#great_tables.streamlit.update_gti).

The [*Using the Table in a Streamlit
App*](../user-guide/gti-in-python-and-apps.md#using-the-table-in-a-streamlit-app) section of
the **User Guide** has an app that charts the rows a reader selects.

## Attributes

::: {.definition-list}

* `view: dict[str, Any]`
  - The table's view: a dict with its filters as a query in text (`"query"`), its `"search"`,
    its `"sort"` (columns, with a `-` before those in descending order), its `"page"` and
    `"page_size"`, its `"hidden"` columns and the column its rows are grouped by
    (`"group_by"`).
* `rows: list[int] | None`
  - The data rows its search and filters keep (and linked tables\' selections), in the order
    shown, on every page, numbered by position in the data (from 0); or `None` until the
    browser has found them (when the app is run again).
* `selection: list[int]`
  - The data rows selected, in data order.

:::

## Examples

The state's rows and selection are positions in the data, so they pick the rows of the
DataFrame the table was made from. Here the app shows the rows the reader's search keeps, and
the selected ones, as Streamlit DataFrames.

```python
import streamlit as st
from great_tables import GTI, exibble
from great_tables.streamlit import st_gti

state = st_gti(GTI(exibble).i_search().i_selection("multiple"), key="table")

if state.search:
    st.write(f"Rows with {state.search!r}:")
    st.dataframe(exibble.iloc[state.rows or []])
if state.selection:
    st.write("Selected rows:")
    st.dataframe(exibble.iloc[state.selection])
```

## Attributes

| Name                                              | Description                                                                           |
| ------------------------------------------------- | ------------------------------------------------------------------------------------- |
| [query](#great_tables.streamlit.GTIState.query)   | The table's filters, as a query in text (`""` without any).                           |
| [search](#great_tables.streamlit.GTIState.search) | The table's search (`""` without one).                                                |
| [sort](#great_tables.streamlit.GTIState.sort)     | The table's sort: its columns, each with a `-` before it if it's in descending order. |

:  {.gd-summary-table .caption-top .table}

### query

The table's filters, as a query in text (`""` without any).

`query: str`

### search

The table's search (`""` without one).

`search: str`

### sort

The table's sort: its columns, each with a `-` before it if it's in descending order.

`sort: list[str]`
