# GTI in Apps

The same interactive table of cars is shown four ways: as a widget in a notebook, in a marimo
notebook, and in Streamlit and Panel apps. Each runs in the browser, with nothing to install. The
cars selected reach Python, which shows them as a table of their own, and Python sorts the table
by horsepower.

[![The Streamlit app: a GTI table of cars, two of them selected, and a bar chart of their horsepower.](../../../assets/demos/streamlit.webp){.light-content .img-fluid}](../../../demos/streamlit/)
[![The Streamlit app: a GTI table of cars, two of them selected, and a bar chart of their horsepower.](../../../assets/demos/streamlit-dark.webp){.dark-content .img-fluid}](../../../demos/streamlit/)

# The demos

* [The notebook](../../../user-guide/gti-in-python-and-apps.md#using-the-table-from-python), in
  JupyterLite, where [i\_as\_widget()](../../../reference/GTI.i_as_widget.md#great_tables.GTI.i_as_widget) shows the table as a widget whose view and selection
  Python can read and set.
* [The marimo notebook](../../../demos/marimo/), where `mo_gti()` makes the table a UI element,
  so the cells that read it run again with each change.
* [The Streamlit app](../../../demos/streamlit/), where [st\_gti()](../../../reference/streamlit.st_gti.md#great_tables.streamlit.st_gti) gives the table's state each
  time the app runs, and [update\_gti()](../../../reference/streamlit.update_gti.md#great_tables.streamlit.update_gti) changes it from a button's
  callback.
* [The Panel app](../../../demos/panel/), where [GTIPane](../../../reference/panel.GTIPane.md#great_tables.panel.GTIPane) makes the table a pane whose rows,
  selection and sort are parameters that Panel can watch and set.

# How it's built

1.  **The table is the same everywhere.** Each demo makes one [GTI](../../../reference/GTI.md#great_tables.GTI) table from five columns of
    [gtcars](../../../reference/data.gtcars.md#great_tables.data.gtcars), with [i\_cols\_filter()](../../../reference/GTI.i_cols_filter.md#great_tables.GTI.i_cols_filter) for a facet on the maker and [i\_selection()](../../../reference/GTI.i_selection.md#great_tables.GTI.i_selection) for
    choosing several rows. A [GT](../../../reference/GT.md#great_tables.GT) table with [opt\_interactive()](../../../reference/GT.opt_interactive.md#great_tables.GT.opt_interactive) works the same way.
2.  **The table scrolls on a narrow screen.** [i\_responsive()](../../../reference/GTI.i_responsive.md#great_tables.GTI.i_responsive) set to `"scroll"` keeps the
    columns side by side, rather than stacking each row as a card.
3.  **Python sees what the reader does.** Each venue gives the table's search, filters, sort, the
    rows that leaves and the rows selected, and the selected rows are shown with [GT](../../../reference/GT.md#great_tables.GT).
4.  **Python can change the table.** Setting the sort (to `"-hp"`, the most powerful first) and
    clearing the selection come from Python, not the browser.

# The code

The code for each of these, and for Shiny, Solara and Flask apps, is in the User Guide on
[GTI in Python and apps](../../../user-guide/gti-in-python-and-apps.md).

# API used

* [i\_as\_widget()](../../../reference/GTI.i_as_widget.md#great_tables.GTI.i_as_widget), [i\_cols\_filter()](../../../reference/GTI.i_cols_filter.md#great_tables.GTI.i_cols_filter), [i\_selection()](../../../reference/GTI.i_selection.md#great_tables.GTI.i_selection),
  [i\_responsive()](../../../reference/GTI.i_responsive.md#great_tables.GTI.i_responsive)
* [opt\_interactive()](../../../reference/GT.opt_interactive.md#great_tables.GT.opt_interactive)

See also the User Guide on [GTI tables](../../../user-guide/gti-tables.md) and
[interactive tables](../../../user-guide/interactive-tables.md).
