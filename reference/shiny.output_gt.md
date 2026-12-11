# shiny.output\_gt()

Output UI for a great\_tables table.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/shiny.py#L104-L161)

```python
shiny.output_gt(
    id,
    placeholder=None,
)
```

The place in a Shiny app's UI where a table is shown: the table that the server's function
with the same name, decorated with [`render_gt()`](shiny.render_gt.md#great_tables.shiny.render_gt), returns.
(In Shiny Express, a function decorated with [render\_gt()](shiny.render_gt.md#great_tables.shiny.render_gt) is shown where it's defined, so
[output\_gt()](shiny.output_gt.md#great_tables.shiny.output_gt) isn't needed.)

An interactive table's inputs (see [render\_gt()](shiny.render_gt.md#great_tables.shiny.render_gt)) are named after the same id, as
`input.<id>_view()` is. The [*Using the Table in a Shiny
App*](../user-guide/gti-in-python-and-apps.md#using-the-table-in-a-shiny-app) section of the
**User Guide** has an app with an interactive table.

## Parameters

::: {.definition-list}

* `id: str`
  - An output id, which is the name of the server's function that renders the table.
* `placeholder: bool | None = None`
  - Deprecated and has no effect. This argument was never implemented and will be removed in a
    future release.

:::

## Returns

::: {.definition-list}

* `Tag`
  - A `<div>` for the app's UI, which the rendered table fills.

:::

## Examples

The UI has an output with id `"table"`, which the server's `table()` function renders.

```python
from shiny import App, ui
from great_tables import GT, exibble
from great_tables.shiny import output_gt, render_gt

app_ui = ui.page_fluid(output_gt("table"))


def server(input, output, session):
    @render_gt
    def table():
        return GT(exibble)


app = App(app_ui, server)
```
