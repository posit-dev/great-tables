"""A GT object as GitHub Flavored Markdown (`GT.as_markdown()`).

The Markdown is written from the table's gridwell IR (`build_ir()`), the table as Great Tables
builds it for HTML, with its parts placed, its footnote marks drawn and its labels and cells
lowered to runs of styled text. Markdown can show only some of that, so each part is given in a
form that still reads well: the title and subtitle as lines above the table, spanners joined into
the column labels, row groups as bold rows, summary rows in bold, and the notes after the table.
"""

from __future__ import annotations

import html
import re
import unicodedata
from typing import TYPE_CHECKING, Any, Literal

from ._gridwell import _SCRIPTS, build_ir

if TYPE_CHECKING:
    from .gt import GT

# A run of text and how it's drawn: its text, its emphasis (bold "b", italic "i", strikethrough
# "s" and code "c"), its link, and whether its text is Markdown already (a footnote reference)
_Run = tuple[str, frozenset[str], "str | None", bool]

# Columns are padded to line up, but a column isn't widened past this for a long value
_MAX_PAD = 40


def as_markdown(
    self: GT,
    *,
    group_style: Literal["row", "heading"] = "row",
    spanners: Literal["join", "break"] = "join",
    notes: Literal["text", "footnotes"] = "text",
    max_rows: int | None = None,
) -> str:
    """
    Output a table as Markdown.

    The `as_markdown()` method writes the table as a GitHub Flavored Markdown (GFM) table, which
    reads well both as text and as rendered Markdown: in a terminal, in a chat with a model, and on
    GitHub. It's the table as it's shown, with the formatted values and the column labels, and it
    keeps as much of the table's structure as Markdown can show:

    - the title and subtitle are lines above the table, in bold and in italics
    - spanners are joined into the column labels beneath them (`Limits: Storage`)
    - the stub is the first column, labeled with the stubhead (if there is one)
    - row groups are bold rows that start each group (or headings, with `group_style="heading"`)
    - summary rows are bold rows, with the summary's name in the stub
    - column alignment is given in the table's delimiter row
    - footnote marks are in the cells, with the footnotes after the table, and then the source
      notes

    Bold, italic, strikethrough and code text are kept (from `md()` text, or from `tab_style()`
    text styles), and so are links. Other styles, colors and borders are dropped. Images are given
    as their alternative text, and nanoplots as their description. Text in the table is escaped,
    so that it's shown as written rather than read as Markdown or HTML.

    Parameters
    ----------
    group_style
        How row groups are shown: `"row"` (the default) gives each group a bold row with its label
        before its rows; `"heading"` writes a table for each group, under a heading with its label.
    spanners
        How spanners are shown with the column labels beneath them: `"join"` (the default) joins
        them with colons (`Limits: Storage`); `"break"` puts each one on a line of its own in the
        label (with `<br>`), for Markdown renderers that show HTML line breaks.
    notes
        How footnotes are written: `"text"` (the default) gives the marks as superscript
        characters, with each footnote as a paragraph after the table; `"footnotes"` writes GFM
        footnotes (`[^1]`), which renderers that support them show as links to the notes.
    max_rows
        The most body rows to write. When there are more, a line after the table says how many
        were left out. Defaults to `None` (all of the rows).

    Returns
    -------
    str
        The table as Markdown.

    Examples
    --------
    Let's make a table of a few countries' populations, with a title and the countries in the
    stub, and write it as Markdown.

    ```{python}
    import polars as pl
    from great_tables import GT, data

    countrypops_mini = data.pl.countrypops.filter(
        pl.col("country_code_3").is_in(["CAN", "MEX", "USA"]), pl.col("year") == 2022
    ).select("country_name", "population")

    gt_tbl = (
        GT(countrypops_mini, rowname_col="country_name")
        .tab_header(title="Populations of North America", subtitle="In 2022")
        .cols_label(population="Population")
        .fmt_integer(columns="population")
        .tab_source_note(source_note="Source: the World Bank")
    )

    print(gt_tbl.as_markdown())
    ```

    Row groups are bold rows by default. With `group_style="heading"`, each group gets a table of
    its own, under a heading.

    ```{python}
    towny_mini = (
        data.pl.towny.filter(pl.col("csd_type").is_in(["city", "town"]))
        .group_by("csd_type", maintain_order=True)
        .head(2)
        .select("name", "csd_type", "population_2021")
    )

    gt_grouped = GT(towny_mini, rowname_col="name", groupname_col="csd_type").fmt_integer()

    print(gt_grouped.as_markdown(group_style="heading"))
    ```
    """
    _check_choice(group_style, "group_style", ("row", "heading"))
    _check_choice(spanners, "spanners", ("join", "break"))
    _check_choice(notes, "notes", ("text", "footnotes"))
    if max_rows is not None and (
        isinstance(max_rows, bool) or not isinstance(max_rows, int) or max_rows < 0
    ):
        raise ValueError(f"`max_rows=` must be a whole number, or `None`, not {max_rows!r}.")

    ir = build_ir(self)
    writer = _Writer(ir, notes=notes)
    blocks: list[str] = []

    header = ir["header"]
    for part, emphasis in [("title", "b"), ("subtitle", "i")]:
        label = header[part]
        if label is not None and label["content"]:
            text = writer.paragraph(label["content"], label["style_id"], emphasis)
            if text:
                blocks.append(text)

    columns = ir["column_spec"]
    labels = _column_labels(writer, ir["table"]["thead"]["rows"], len(columns), spanners)
    if self._options.column_labels_hidden.value:
        # (A GFM table has a header row, so it's left empty)
        labels = [""] * len(columns)
    table: list[list[str]] = []
    # (With `group_style="heading"`, whether the table being written is a group's)
    in_group = False
    shown = left_out = 0
    for group in ir["table"]["tbody"]:
        group_label = group["label"]
        is_full = max_rows is not None and shown >= max_rows
        if group_style == "heading" and (group_label is not None or in_group) and not is_full:
            if table:
                blocks.append(_table(labels, table, columns))
                table = []
            in_group = group_label is not None
            if group_label is not None:
                heading = writer.paragraph(group_label["content"], group_label["style_id"])
                blocks.append(f"### {heading}".rstrip())
        elif group_label is not None and not is_full:
            label = writer.inline(group_label["content"], group_label["style_id"], "b")
            table.append([label] + [""] * (len(columns) - 1))
        for row in group["rows"] + group["summary_rows"]:
            is_body = row["role"] is None
            if max_rows is not None and shown >= max_rows:
                left_out += is_body
                continue
            shown += is_body
            # (Summary rows are bold, as their values summarize the rows above them)
            emphasis = None if is_body else "b"
            table.append(
                [
                    ""
                    if cell["is_placeholder"]
                    else writer.inline(cell["content"], cell["style_id"], emphasis, row["style_id"])
                    for cell in row["cells"]
                ]
            )
    # (A table without rows is still written, with its column labels, unless its groups' tables
    # are written already)
    if columns and (table or not blocks or not blocks[-1].startswith("|")):
        blocks.append(_table(labels, table, columns))
    if left_out:
        blocks.append(f"… and {left_out:,} more {'row' if left_out == 1 else 'rows'}.")

    footer = ir["footer"]
    for note in footer["footnotes"]:
        text = writer.paragraph(note["content"], note["style_id"])
        mark = note["mark"]
        if mark and notes == "footnotes":
            blocks.append(f"[^{_note_label(mark)}]: {text}")
        elif mark:
            blocks.append(f"{_escape(_superscript(mark))} {text}")
        elif text:
            blocks.append(text)
    for source_note in footer["source_notes"]:
        text = writer.paragraph(source_note["content"], source_note["style_id"])
        if text:
            blocks.append(text)

    return "\n\n".join(blocks)


def _check_choice(value: object, name: str, choices: tuple[str, ...]) -> None:
    if value not in choices:
        options = " or ".join(f'`"{choice}"`' for choice in choices)
        raise ValueError(f"`{name}=` must be {options}, not {value!r}.")


def _column_labels(writer: _Writer, rows: list[dict[str, Any]], n: int, spanners: str) -> list[str]:
    """Each column's label, with the labels of the spanners above it, top first."""
    parts: list[list[str]] = [[] for _ in range(n)]
    for row in rows:
        # (A row has a cell for each column: one that spans columns is followed by placeholders)
        for position, cell in enumerate(row["cells"]):
            if cell["is_placeholder"]:
                continue
            text = writer.inline(cell["content"], cell["style_id"])
            if text:
                # (A spanner labels each column under it; the stubhead, which spans the stub,
                # labels the stub's first column)
                covered = range(position, min(position + cell["colspan"], n))
                for j in covered if row["role"] == "spanner_label" else covered[:1]:
                    parts[j].append(text)
    joiner = ": " if spanners == "join" else "<br>"
    return [joiner.join(part) for part in parts]


def _table(labels: list[str], rows: list[list[str]], columns: list[dict[str, Any]]) -> str:
    """A GFM table, with its columns padded to line up."""
    aligns = [column["align"] for column in columns]
    widths = [
        max(3, min(_MAX_PAD, max(_width(row[j]) for row in [labels, *rows])))
        for j in range(len(columns))
    ]

    def line(cells: list[str]) -> str:
        padded = [_pad(cell, width, align) for cell, width, align in zip(cells, widths, aligns)]
        return "| " + " | ".join(padded) + " |"

    delimiters = [_delimiter(width, align) for width, align in zip(widths, aligns)]
    return "\n".join([line(labels), "| " + " | ".join(delimiters) + " |", *map(line, rows)])


def _delimiter(width: int, align: str | None) -> str:
    if align == "left":
        return ":" + "-" * (width - 1)
    if align == "right":
        return "-" * (width - 1) + ":"
    if align == "center":
        return ":" + "-" * (width - 2) + ":"
    return "-" * width


def _pad(text: str, width: int, align: str | None) -> str:
    space = max(0, width - _width(text))
    if align == "right":
        return " " * space + text
    if align == "center":
        return " " * (space // 2) + text + " " * (space - space // 2)
    return text + " " * space


def _width(text: str) -> int:
    """The columns `text` takes in a terminal: two for a wide character, none for a combining
    one."""
    return sum(
        0 if unicodedata.combining(c) else 2 if unicodedata.east_asian_width(c) in "WF" else 1
        for c in text
    )


def _superscript(mark: str) -> str:
    return "".join(_SCRIPTS["sup"].get(c, c) for c in mark)


def _note_label(mark: str) -> str:
    # (A footnote's label can't have spaces or brackets; GFM numbers the notes as they're cited)
    return re.sub(r"[\s\[\]^]", "", mark.rstrip(",")) or "note"


class _Writer:
    """Writes the IR's content nodes as Markdown."""

    def __init__(self, ir: dict[str, Any], notes: str):
        self.defs: dict[str, dict[str, Any]] = ir["styles"]["defs"]
        self.notes = notes

    def inline(
        self,
        nodes: list[dict[str, Any]],
        style_id: str | None = None,
        emphasis: str | None = None,
        row_style_id: str | None = None,
    ) -> str:
        """Content as Markdown for a table cell, with the emphasis of its styles (the row's,
        then the cell's, then each run's)."""
        base = self._emphasis(row_style_id) | self._emphasis(style_id)
        if emphasis is not None:
            base |= {emphasis}
        return _join(self._runs(nodes, base))

    def paragraph(
        self, nodes: list[dict[str, Any]], style_id: str | None = None, emphasis: str | None = None
    ) -> str:
        """Content as Markdown for a paragraph of its own, which mustn't start like a block."""
        text = self.inline(nodes, style_id, emphasis)
        start = _BLOCK_START.match(text)
        if start is None:
            return text
        # (A backslash before the marker's punctuation makes it text)
        at = start.end() - 1 if start.group(1) else start.start()
        return text[:at] + "\\" + text[at:]

    def _emphasis(self, style_id: str | None) -> frozenset[str]:
        style = self.defs.get(style_id, {}) if style_id is not None else {}
        found: set[str] = set()
        weight = str(style.get("font_weight", ""))
        if weight in ("bold", "bolder") or (weight.isdigit() and int(weight) >= 600):
            found.add("b")
        if style.get("font_style") in ("italic", "oblique"):
            found.add("i")
        if "line-through" in str(style.get("text_decoration", "")):
            found.add("s")
        if style.get("font_family") == "monospace":
            found.add("c")
        return frozenset(found)

    def _runs(self, nodes: list[dict[str, Any]], base: frozenset[str]) -> list[_Run]:
        runs: list[_Run] = []
        for node in nodes:
            kind = node.get("type")
            if kind == "text":
                runs.append((node["value"], base, node.get("href"), False))
            elif kind == "styled_text":
                emphasis = base | self._emphasis(node.get("style_id"))
                runs.append((node["value"], emphasis, node.get("href"), False))
            elif kind == "line_break":
                runs.append((" ", base, None, False))
            elif kind == "footnote_mark":
                mark = node["mark_text"]
                if self.notes == "footnotes":
                    runs.append((f"[^{_note_label(mark)}]", frozenset(), None, True))
                else:
                    runs.append((_superscript(mark), frozenset(), None, False))
            elif kind == "image" and node.get("alt"):
                runs.append((node["alt"], base, None, False))
            elif kind == "raw":
                # (An SVG, such as a nanoplot, is given as its description)
                label = _ARIA_LABEL.search(node["value"])
                if label is not None:
                    runs.append((html.unescape(label.group(1)), base, None, False))
        return runs


_ARIA_LABEL = re.compile(r'^<svg\b[^>]*?\saria-label="([^"]*)"')

# What starts a block in Markdown (a heading, a quote, a list item, a rule) at a paragraph's start
_BLOCK_START = re.compile(r"(\d+[.)])(?=\s|$)|#|>|[-+](?=\s|$)|-+\s*$")

# The characters that are Markdown (or HTML) in text: always `\`, `` ` ``, `*`, `[`, `]`, `~` and
# `|` (a cell's end, even in code); `_` except within a word, where it can't be emphasis; `<`
# before what could be a tag or an autolink; and `&` before what could be an entity
_SPECIAL = re.compile(r"[\\`*\[\]~|]|(?<!\w)_|_(?!\w)|<(?=[A-Za-z/!?])|&(?=#?\w+;)")


def _escape(text: str) -> str:
    return _SPECIAL.sub(lambda m: "\\" + m.group(0), text)


def _code(text: str) -> str:
    # (A code span is fenced with more backticks than it has in a row, and its pipes are escaped,
    # which GFM tables need even in code)
    text = text.replace("|", "\\|")
    longest = max((len(m) for m in re.findall("`+", text)), default=0)
    fence = "`" * (longest + 1)
    pad = " " if text.startswith("`") or text.endswith("`") else ""
    return f"{fence}{pad}{text}{pad}{fence}"


def _url(href: str) -> str:
    """`href` as a link destination: the characters a URL can't hold as they are
    percent-encoded (as gridwell's `link_url()` does), and parentheses too."""
    out: list[str] = []
    data = href.encode("utf-8")
    for i, byte in enumerate(data):
        c = chr(byte)
        escape_ok = c == "%" and re.fullmatch(rb"[0-9A-Fa-f]{2}", data[i + 1 : i + 3]) is not None
        if (c.isascii() and c.isalnum()) or c in "-._~:/?#[]@!$&'*+,;=" or escape_ok:
            out.append(c)
        else:
            out.append(f"%{byte:02X}")
    return "".join(out)


def _join(runs: list[_Run]) -> str:
    """The runs as Markdown: each stretch of runs drawn alike in one set of markers, and each
    stretch with the same link in one link."""
    merged: list[_Run] = []
    for run in runs:
        if merged and not run[3] and not merged[-1][3] and merged[-1][1:3] == run[1:3]:
            last = merged[-1]
            merged[-1] = (last[0] + run[0], last[1], last[2], False)
        else:
            merged.append(run)
    out: list[str] = []
    k = 0
    while k < len(merged):
        href = merged[k][2]
        end = k + 1
        while href is not None and end < len(merged) and merged[end][2] == href:
            end += 1
        drawn = "".join(_draw(run) for run in merged[k:end])
        if href is not None:
            inner = drawn.strip(" ")
            lead = drawn[: len(drawn) - len(drawn.lstrip(" "))]
            trail = drawn[len(drawn.rstrip(" ")) :]
            drawn = f"{lead}[{inner}]({_url(href)}){trail}"
        out.append(drawn)
        k = end
    return "".join(out).strip()


def _draw(run: _Run) -> str:
    """A run as Markdown, without its link."""
    text, emphasis, _, is_markdown = run
    if is_markdown:
        return text
    # (Emphasis can't start or end with a space, so the spaces go outside its markers)
    core = text.strip(" ")
    if not core:
        return text
    lead = text[: len(text) - len(text.lstrip(" "))]
    trail = text[len(text.rstrip(" ")) :]
    drawn = _code(core) if "c" in emphasis else _escape(core)
    for mark, marker in [("s", "~~"), ("i", "*"), ("b", "**")]:
        if mark in emphasis:
            drawn = f"{marker}{drawn}{marker}"
    return f"{lead}{drawn}{trail}"
