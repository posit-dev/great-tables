"""A model's tables as GT tables in a shinychat app (`great_tables.shinychat`)."""

from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
from typing import Any

import pytest

pytest.importorskip("shinychat")

import multimark  # noqa: E402
from htmltools import HTML  # noqa: E402

from great_tables.shinychat import gt_tables  # noqa: E402

TABLE = "| Plan | Price |\n|:-----|------:|\n| Free |     0 |\n| Pro  |    12 |\n"


class FakeChat:
    """A chat that records what's appended to its message, and what's replaced."""

    def __init__(self):
        self.events: list[tuple[str, Any]] = []

    @asynccontextmanager
    async def message_stream_context(self):
        yield self

    async def append(self, chunk: Any) -> None:
        self.events.append(("append", chunk))

    async def replace(self, chunk: Any) -> None:
        self.events.append(("replace", chunk))

    def shown(self) -> list[Any]:
        """The message as it's shown at the end, with the text between other chunks joined."""
        found: list[Any] = []
        for kind, chunk in self.events:
            if kind == "replace":
                found = []
            if isinstance(chunk, str) and found and isinstance(found[-1], str):
                found[-1] += chunk
            else:
                found.append(chunk)
        return found

    def replaces(self) -> int:
        return sum(kind == "replace" for kind, _ in self.events)


def run(stream: Any, **kwargs: Any) -> FakeChat:
    chat = FakeChat()

    async def main():
        assert [x async for x in gt_tables(stream, chat, **kwargs)] == []

    asyncio.run(main())
    return chat


async def words(text: str, size: int = 5):
    for i in range(0, len(text), size):
        yield text[i : i + size]


def is_gt(x: Any) -> bool:
    return isinstance(x, HTML) and 'class="gt_table"' in str(x)


def test_a_table_is_swapped_for_a_gt_table_once_its_done():
    chat = run(words(f"The plans:\n\n{TABLE}\nBoth can be canceled at any time.\n"))
    intro, table, after = chat.shown()
    assert intro == "The plans:\n\n"
    assert is_gt(table) and ">Free<" in str(table) and "| Free |" not in str(table)
    assert after == "\nBoth can be canceled at any time.\n"
    # (The table is swapped as the reply streams, not at its end)
    first = next(i for i, (kind, _) in enumerate(chat.events) if kind == "replace")
    assert "".join(c for _, c in chat.events[first:] if isinstance(c, str)).endswith("time.\n")
    assert chat.replaces() == 1


def test_a_table_at_the_end_of_the_reply_is_swapped_when_it_ends():
    chat = run(words(f"The plans:\n\n{TABLE}"))
    intro, table = chat.shown()
    assert intro == "The plans:\n\n" and is_gt(table)
    assert chat.replaces() == 1


def test_the_tables_directive_is_read_and_not_shown():
    directive = (
        '<!-- gt: {"spec": "great_tables/1", "calls": [\n'
        '  ["tab_header", {"title": "Our Plans"}]]} -->\n'
    )
    chat = run(words(f"The plans:\n\n{directive}{TABLE}\nThat's all."))
    intro, table, after = chat.shown()
    assert intro == "The plans:\n\n" and after == "\nThat's all."
    assert is_gt(table) and "Our Plans" in str(table)


def test_each_table_is_swapped():
    second = "| Region | Sales |\n|---|---:|\n| North | 1,200 |\n"
    for stream in [
        words(f"A:\n\n{TABLE}\nB:\n\n{second}\nDone."),
        [f"A:\n\n{TABLE}\nB:\n\n{second}"],
    ]:
        chat = run(stream)
        found = chat.shown()
        assert [is_gt(x) for x in found] == [False, True, False, True] + [False] * (len(found) - 4)
        assert ">North<" in str(found[3])


def test_a_table_before_another_chunk_is_swapped_and_the_chunk_keeps_its_place():
    tool, thinking = object(), object()
    stream = [thinking, "The plans:\n\n", *TABLE.splitlines(keepends=True), tool, "\n", TABLE]
    found = run(stream).shown()
    assert found[0] is thinking and found[1] == "The plans:\n\n" and is_gt(found[2])
    assert found[3] is tool and found[4] == "\n" and is_gt(found[5])


def test_a_reply_without_tables_is_streamed_as_it_is():
    chat = run(words("No tables here.\n\n| not one\n"))
    assert chat.replaces() == 0
    assert chat.shown() == ["No tables here.\n\n| not one\n"]


@pytest.mark.parametrize(
    "text",
    [
        "- Plans:\n\n  " + TABLE.replace("\n|", "\n  |"),
        "> " + TABLE.replace("\n|", "\n> |"),
    ],
)
def test_a_table_in_a_list_or_a_quote_stays_as_it_is(text):
    chat = run(words(f"The plans:\n\n{text}\nThat's all."))
    assert chat.replaces() == 0


def test_a_table_that_cant_be_made_stays_as_it_is():
    chat = run(words(f"The plans:\n\n<!-- gt: not json -->\n{TABLE}\nThat's all."))
    assert chat.replaces() == 0
    assert chat.shown() == [f"The plans:\n\n<!-- gt: not json -->\n{TABLE}\nThat's all."]


def test_fn_is_given_each_table():
    found = run([TABLE], fn=lambda gt: gt.tab_header(title="Styled")).shown()
    assert is_gt(found[0]) and "Styled" in str(found[0])


def test_an_html_chunk_isnt_read_as_markdown():
    chat = run([HTML(TABLE), "\nAfter."])
    assert chat.replaces() == 0
    assert isinstance(chat.shown()[0], HTML)


def test_without_polars_or_pandas_the_error_is_raised(monkeypatch):
    def to_gt(self, **kwargs):
        raise ImportError("`Table.to_gt()` needs polars or pandas")

    monkeypatch.setattr(multimark.Table, "to_gt", to_gt)
    with pytest.raises(ImportError, match="polars or pandas"):
        run([TABLE])
