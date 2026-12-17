"""The tables in a model's reply, as GT tables, in a shinychat app.

It needs the shinychat package: `pip install "great_tables[shinychat]"`.
"""

from __future__ import annotations

from collections.abc import AsyncIterable, AsyncIterator, Callable, Iterable
from typing import TYPE_CHECKING, Any

try:
    # (htmltools is a dependency of shiny, which shinychat needs, not of great_tables)
    from htmltools import HTML
    from shinychat import Chat
except ImportError as e:  # pragma: no cover
    raise ImportError(
        "The great_tables.shinychat module needs the shinychat package: "
        'pip install "great_tables[shinychat]"'
    ) from e

from multimark import Table, extract_tables

if TYPE_CHECKING:
    from .gt import GT

__all__ = ["gt_tables"]


async def gt_tables(
    stream: Iterable[Any] | AsyncIterable[Any],
    chat: Chat,
    *,
    fn: Callable[[GT], GT] | None = None,
) -> AsyncIterator[Any]:
    """
    Show the tables in a model's reply as GT tables, in a shinychat app.

    A model writes a table in its reply in Markdown, which a chat shows as a plain table. Give
    `chat.append_message_stream()` the model's stream through `gt_tables()`, and the reply streams
    in as before, with each table shown in Markdown as it grows. Once a table is done (something
    after it starts, or the reply ends), it's swapped for a GT table, made by
    [`GT.from_markdown()`](`great_tables.GT.from_markdown`). The GT table has the Markdown table's
    cells, alignment, and formatting, and whatever a `<!-- gt: -->` directive before the table
    says (a title, spanners, footnotes, and the rest).

    The rest of the stream (a chatlas tool call and its result, or a model's thinking) is shown as
    it would be without `gt_tables()`. A table that can't be made into a GT table, or one inside a
    list or a quote, stays as it is. A GT table's data is a Polars DataFrame (or a Pandas one,
    without Polars), so the app needs one of them installed.

    Parameters
    ----------
    stream
        The model's stream: an iterable or an async iterable of chunks, like the one from
        chatlas's `chat.stream_async()`.
    chat
        The shinychat chat that the stream is appended to.
    fn
        A function that's given each GT table and returns the one to show, to style the tables
        or format their columns (like `lambda gt: gt.opt_stylize(style=2)`).

    Returns
    -------
    AsyncIterator
        A stream for `chat.append_message_stream()`. It yields nothing: it shows the reply in a
        `chat.message_stream_context()` of its own, so that a table can be swapped.

    Examples
    --------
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
    """
    reply = _Reply(fn)
    async with chat.message_stream_context() as message:
        reply.message = message
        async for chunk in _aiter(stream):
            await reply.add(chunk)
        await reply.swap(done=True)
    return
    yield  # (so that this is an async generator)


async def _aiter(stream: Iterable[Any] | AsyncIterable[Any]) -> AsyncIterator[Any]:
    if isinstance(stream, AsyncIterable):
        async for chunk in stream:
            yield chunk
    else:
        for chunk in stream:
            yield chunk


class _Reply:
    """A reply as it streams. A swap replaces the whole reply (shinychat's `.replace()` goes back
    to where its context began, which must have one type of content), so it's kept as `parts`
    (the text up to the last table swapped, the GT tables, and the other chunks, in order) and
    `text` (the text since)."""

    def __init__(self, fn: Callable[[GT], GT] | None):
        self.fn = fn
        self.parts: list[Any] = []
        self.text = ""
        self.message: Any = None

    async def add(self, chunk: Any) -> None:
        # (Only a string is Markdown: an `HTML` string isn't a `str`, and the rest are objects)
        if not isinstance(chunk, str):
            # (A table before the chunk is done)
            await self.swap(done=True)
            self.parts.extend([self.text, chunk])
            self.text = ""
            await self.message.append(chunk)
            return
        self.text += chunk
        await self.message.append(chunk)
        if "\n" in chunk:
            await self.swap(done=False)

    async def swap(self, done: bool) -> None:
        """Swap each table in `text` that's done (each one, if `done`) for a GT table."""
        lines = self.text.splitlines(keepends=True)
        found: list[tuple[int, int, HTML]] = []
        # (With `partial=True`, the start of what might be a table, like a row with no line under
        # it, is a table too, but not a complete one)
        for table in extract_tables(self.text, partial=not done):
            if not (table.complete or done):
                continue
            start = _start(table, lines)
            if lines[start][:1] in (" ", "\t", ">"):
                # (A table in a list or a quote: swapping it would break the list or quote)
                continue
            if (html := self._html(table)) is not None:
                found.append((start, table.end_line, html))
        if not found:
            return
        at = 0
        for start, end, html in found:
            self.parts.extend(["".join(lines[at:start]), html])
            at = end
        self.text = "".join(lines[at:])
        parts = [part for part in [*self.parts, self.text] if not isinstance(part, str) or part]
        await self.message.replace(parts[0])
        for part in parts[1:]:
            await self.message.append(part)

    def _html(self, table: Table) -> HTML | None:
        try:
            gt = table.to_gt()
            if self.fn is not None:
                gt = self.fn(gt)
            return HTML(gt.as_raw_html())
        except ImportError:
            # (No Polars or Pandas for the table's data: no table could be made)
            raise
        except Exception:  # noqa: BLE001 (a table that can't be made stays as Markdown)
            return None


def _start(table: Table, lines: list[str]) -> int:
    """The index of the table's first line, or of its directive's first line."""
    start = table.start_line - 1
    if table.directive is None:
        return start
    for i in range(start - 1, -1, -1):
        if "<!--" in lines[i]:
            return i if "gt:" in lines[i][lines[i].index("<!--") :] else start
    return start
