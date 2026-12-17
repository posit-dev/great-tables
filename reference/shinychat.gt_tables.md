# shinychat.gt\_tables()

Show the tables in a model's reply as GT tables, in a shinychat app.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/shinychat.py#L29-L96)

```python
shinychat.gt_tables(
    stream,
    chat,
    *,
    fn=None,
)
```

A model writes a table in its reply in Markdown, which a chat shows as a plain table. Give
`chat.append_message_stream()` the model's stream through [gt\_tables()](shinychat.gt_tables.md#great_tables.shinychat.gt_tables), and the reply streams
in as before, with each table shown in Markdown as it grows. Once a table is done (something
after it starts, or the reply ends), it's swapped for a GT table, made by
[`GT.from_markdown()`](GT.from_markdown.md#great_tables.GT.from_markdown). The GT table has the Markdown table's
cells, alignment, and formatting, and whatever a `<!-- gt: -->` directive before the table
says (a title, spanners, footnotes, and the rest).

The rest of the stream (a chatlas tool call and its result, or a model's thinking) is shown as
it would be without [gt\_tables()](shinychat.gt_tables.md#great_tables.shinychat.gt_tables). A table that can't be made into a GT table, or one inside a
list or a quote, stays as it is. A GT table's data is a Polars DataFrame (or a Pandas one,
without Polars), so the app needs one of them installed.

## Parameters

::: {.definition-list}

* `stream: Iterable[Any] | AsyncIterable[Any]`
  - The model's stream: an iterable or an async iterable of chunks, like the one from
    chatlas's `chat.stream_async()`.
* `chat: Chat`
  - The shinychat chat that the stream is appended to.
* `fn: Callable[[GT], GT] | None = None`
  - A function that's given each GT table and returns the one to show, to style the tables
    or format their columns (like `lambda gt: gt.opt_stylize(style=2)`).

:::

## Returns

::: {.definition-list}

* `AsyncIterator`
  - A stream for `chat.append_message_stream()`. It yields nothing: it shows the reply in a
    `chat.message_stream_context()` of its own, so that a table can be swapped.

:::

## Examples

A shinychat app whose model's tables are GT tables:

```python
import chatlas
from shinychat.express import Chat

from great_tables.shinychat import gt_tables

client = chatlas.ChatAnthropic()

chat = Chat(id="chat")
chat.ui()

@chat.on_user_submit
async def _(user_input: str):
    stream = await client.stream_async(user_input, content="all")
    await chat.append_message_stream(gt_tables(stream, chat))
```
