# chatlas.table\_tool()

A chatlas tool that makes a table from a spec.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/chatlas.py#L36-L184)

```python
chatlas.table_tool(
    data=None,
    *,
    name="make_table",
    output="png",
    auto_format=True,
    max_rows=MAX_ROWS,
    max_size=MAX_SIZE,
    renderer=None,
    block_network=True,
    display=True,
)
```

Register the tool with a chatlas chat (`chat.register_tool(table_tool())`), and the model can
make a table by writing its spec: the data, the arguments for [`GT()`](GT.md#great_tables.GT), and
the GT methods to call. The tool's description tells the model how to write one. The model is
given the table back (as an image, with the table as Markdown and in words) so it can check
what it made, and a spec with a mistake gets an error that says what to fix. In a shinychat
app, the person sees the table itself, in the tool's result.

The model can give the data in the spec, but it's better to give the tool the data you have,
with `data=`: a dictionary of DataFrames by name. The tool's description lists them (their
names, their numbers of rows, and their columns\' types), and a spec uses one with
`{"dataset": name}`. The model sees no more of the data than the tables it makes show, and
the tool never reads a file. A spec can't filter, sort, or add to a dataset's rows, so give the
tool the data as its tables should show it.

## Parameters

::: {.definition-list}

* `data: Mapping[str, Any] | None = None`
  - The datasets that a spec can name, as a dictionary of DataFrames (Pandas, Polars, or
    another kind that [`GT()`](GT.md#great_tables.GT) takes) by name. A name is used over a
    packaged dataset of the same name.
* `name: str = "make_table"`
  - The tool's name, as the model sees it.
* `output: Output = "png"`
  - What the model is given back: `"png"` (an image of the table, with the table as Markdown
    and in words), `"markdown"`, `"text"` (the table as a terminal shows it) or `"html"`. With
    `"png"`, a table is drawn with Chrome (by nokap), or by gridwell if no browser starts and
    gridwell is installed; without either, the model is given the table as Markdown instead.
* `auto_format: bool = True`
  - Whether each column is formatted for its data (with
    [`fmt_auto()`](GT.fmt_auto.md#great_tables.GT.fmt_auto)) before the spec's calls.
* `max_rows: int = MAX_ROWS`
  - The most rows of a dataset that a table shows. A table of a dataset with more rows shows
    the first `max_rows`, and gets a source note that says so.
* `max_size: int = MAX_SIZE`
  - The longest an image's width or height may be, in pixels (about 1568 suits a vision
    model, which scales down a bigger image).
* `renderer: Renderer | None = None`
  - The `nokap.Renderer` (a browser) that draws the tables. By default, nokap's shared one is
    used, which is started by the first table.
* `block_network: bool = True`
  - Whether the browser that draws a table is kept from loading anything a table links to
    (like an image or a font on the web). A spec is written by a model, so this is `True` by
    default.
* `display: bool = True`
  - Whether the person sees the table in the tool's result, as a shinychat app shows it. With
    `display=False` (for a chat in a terminal, say), the model is told to give the table in
    its reply.

:::

## Returns

::: {.definition-list}

* `Tool`
  - A chatlas tool, for `chat.register_tool()`.

:::

## Examples

A chat with a model that can make tables of an app's sales data:

```python
import chatlas
import polars as pl
from great_tables.chatlas import table_tool

sales = pl.read_csv("sales.csv")

chat = chatlas.ChatAnthropic()
chat.register_tool(table_tool(data={"sales": sales}))
```

Asked for a table of the sales in dollars, the model calls the tool with a spec like this one:

```json
{
  "spec": "great_tables/1",
  "data": {"dataset": "sales"},
  "gt": {"rowname_col": "region"},
  "calls": [
    ["tab_header", {"title": "Sales by Region"}],
    ["fmt_currency", {"columns": ["q2_revenue", "q3_revenue"]}]
  ]
}
```

In a [shinychat](https://posit-dev.github.io/shinychat/) app, the table shows in the tool's
result, which is open from the start. The app streams the chat with `content="all"`, so that
the tool's results are shown:

```python
from shiny.express import ui
from shinychat.express import Chat

chat = Chat(id="chat")
chat.ui()

@chat.on_user_submit
async def _(user_input: str):
    stream = await client.stream_async(user_input, content="all")
    await chat.append_message_stream(stream)
```

Here `client` is the chatlas chat that the tool is registered with.
