# shiny.render_gt()

Render a great_tables table.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/shiny.py#L211-L309)

``` python
shiny.render_gt() -> GtTransformer.OutputRendererDecorator
shiny.render_gt(_fn: GtTransformer.ValueFn) -> GtTransformer.OutputRenderer
```

A decorator for a function in a Shiny app's server that returns a [GT](../reference/GT.md#great_tables.GT) table (or a [GTI](../reference/GTI.md#great_tables.GTI) table), which is shown in the UI's output with the function's name as its id (see [`output_gt()`](../reference/shiny.output_gt.md#great_tables.shiny.output_gt)). Like Shiny's own render functions, the function is run again, and the table rendered again, whenever an input it reads changes. If it returns `None`, the output is empty.

An interactive table (a [GTI](../reference/GTI.md#great_tables.GTI) table, or a [GT](../reference/GT.md#great_tables.GT) table with [opt_interactive()](../reference/GT.opt_interactive.md#great_tables.GT.opt_interactive)) gives the app its state as inputs, for an output with id `id`:

- `input.<id>_view()`: the table's view, a dict with its filters as a query in text (`"query"`), its `"search"`, its `"sort"` (columns, with a `-` before those in descending order), its `"page"` and `"page_size"`, its `"hidden"` columns and the column its rows are grouped by (`"group_by"`);
- `input.<id>_rows()`: the data rows its search and filters keep (and linked tables' selections), in the order shown, on every page, numbered by position in the data (from 0);
- `input.<id>_selection()`: the data rows selected, in data order.

They're set once the table is shown, then after each change to them, whether the reader makes it or the server does, with [`update_gti()`](../reference/shiny.update_gti.md#great_tables.shiny.update_gti). A table rendered again starts again with the view it's given.

A [GTI](../reference/GTI.md#great_tables.GTI) table with more rows than the browser is quick with keeps them on the server instead (see [`i_scale()`](../reference/GTI.i_scale.md#great_tables.GTI.i_scale)), which sends the browser a page at a time: then `input.<id>_rows()` is found on the server, from the table's view (without linked tables' selections).

The [*Using the Table in a Shiny App*](../user-guide/gti-in-python-and-apps.md#using-the-table-in-a-shiny-app) section of the **User Guide** has an app whose button sorts an interactive table, and which shows how many of its rows are selected.

## Parameters

`_fn: GtTransformer.ValueFn | None = None`  
The function to decorate, which returns a [GT](../reference/GT.md#great_tables.GT) table or `None`. [render_gt](../reference/shiny.render_gt.md#great_tables.shiny.render_gt) can be used with parentheses (`@render_gt()`) or without (`@render_gt`).

## Returns

`OutputRenderer`  
The output renderer, for Shiny to call when the table is to be rendered. A function that returns something other than a [GT](../reference/GT.md#great_tables.GT) table or `None` raises a `TypeError` when it's rendered.

## Examples

Here a slider sets how many rows of [exibble](../reference/data.exibble.md#great_tables.data.exibble) the table has, so the table is rendered again each time the slider is moved.

``` python
from shiny import App, ui
from great_tables import GT, exibble
from great_tables.shiny import output_gt, render_gt

app_ui = ui.page_fluid(
    ui.input_slider("n", "Number of rows", min=1, max=8, value=4),
    output_gt("table"),
)


def server(input, output, session):
    @render_gt
    def table():
        return GT(exibble.head(input.n())).tab_header(title="The first rows of exibble")


app = App(app_ui, server)
```

An interactive table's inputs can be read like any other input. Here a text output shows how many rows the reader's search and filters keep.

``` python
from shiny import App, render, ui
from great_tables import GTI, exibble
from great_tables.shiny import output_gt, render_gt

app_ui = ui.page_fluid(output_gt("table"), ui.output_text("kept"))


def server(input, output, session):
    @render_gt
    def table():
        return GTI(exibble).i_search().i_cols_filter(columns="fctr")

    @render.text
    def kept():
        return f"{len(input.table_rows())} of {len(exibble)} rows shown"


app = App(app_ui, server)
```
