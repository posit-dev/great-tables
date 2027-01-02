"""A GT object as GitHub Flavored Markdown (`GT.as_markdown()`).

The Markdown is written from the table's gridwell IR (`build_ir()`), the table as Great Tables
builds it for HTML, with its parts placed, its footnote marks drawn and its labels and cells
lowered to runs of styled text. Markdown can show only some of that, so each part is given in a
form that still reads well: the title and subtitle as lines above the table, spanners joined into
the column labels, row groups as bold rows, summary rows in bold, and the notes after the table.
"""

from __future__ import annotations

import html
import json
import re
import unicodedata
from typing import TYPE_CHECKING, Any, Literal

from multimark import markdown_to_html

from ._gridwell import _SCRIPTS, _lower_html, build_ir
from ._gt_data import Options
from ._spec import SPEC

if TYPE_CHECKING:
    from collections.abc import Iterable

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
    notes: Literal["text", "footnotes"] | None = None,
    max_rows: int | None = None,
    directives: bool = False,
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
        How footnotes are written: `"text"` gives the marks as superscript characters, with each
        footnote as a paragraph after the table; `"footnotes"` writes GFM footnotes (`[^1]`),
        which renderers that support them show as links to the notes. The default is `"text"`,
        or `"footnotes"` with `directives=True`.
    max_rows
        The most body rows to write. When there are more, a line after the table says how many
        were left out. Defaults to `None` (all of the rows).
    directives
        Whether to write a `<!-- gt: ... -->` comment (a directive) right before the table, which
        isn't shown when the Markdown is rendered. It holds what the Markdown can't show (the
        column ids, the stub and row groups, and the GT methods that give the table its header,
        spanners, column labels and notes), so that
        [`GT.from_markdown()`](`great_tables.GT.from_markdown`) can read the Markdown back as
        the same table. It needs `group_style="row"` and `notes="footnotes"`. By default, this is
        `False`.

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

    With `directives=True`, the table has a directive before it, so that
    [`GT.from_markdown()`](`great_tables.GT.from_markdown`) can make the same table from the
    Markdown (formatted values and all). Markdown like this can be given to a model, and a model
    can write it too.

    ```{python}
    gt_md = gt_grouped.tab_header(title="Cities and Towns").as_markdown(directives=True)

    print(gt_md)
    ```

    ```{python}
    GT.from_markdown(gt_md)
    ```
    """
    _check_choice(group_style, "group_style", ("row", "heading"))
    _check_choice(spanners, "spanners", ("join", "break"))
    if notes is None:
        notes = "footnotes" if directives else "text"
    _check_choice(notes, "notes", ("text", "footnotes"))
    if directives and group_style != "row":
        raise ValueError(
            '`directives=True` needs `group_style="row"`, as a directive is for a single table.'
        )
    if directives and notes != "footnotes":
        raise ValueError(
            '`directives=True` needs `notes="footnotes"`, so that the footnote marks in the cells '
            "can be read apart from their text."
        )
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
    # (The rows of the table, for its directive: the positions of the group rows, and the content
    # of the other rows, with their positions among those rows)
    group_rows: list[tuple[int, dict[str, Any]]] = []
    data_rows: list[tuple[int, dict[str, Any]]] = []
    # (With `group_style="heading"`, whether the table being written is a group's)
    in_group = False
    if max_rows is not None:
        total_body_rows = sum(
            row["role"] is None for group in ir["table"]["tbody"] for row in group["rows"]
        )
        if max_rows >= total_body_rows:
            max_rows = None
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
            group_rows.append((len(table), group_label))
            table.append([label] + [""] * (len(columns) - 1))
        # (A group's summary rows are above its rows with `side="top"`, as in the HTML table)
        rows = group["rows"] + group["summary_rows"]
        if group.get("summary_placement") == "top":
            rows = group["summary_rows"] + group["rows"]
        for row in rows:
            is_body = row["role"] is None
            if max_rows is not None and shown >= max_rows:
                left_out += is_body
                continue
            shown += is_body
            # (Summary rows are bold, as their values summarize the rows above them)
            emphasis = None if is_body else "b"
            data_rows.append((len(table) - len(group_rows), row))
            # (A group's label on its first summary row, in the row group column, isn't the row's)
            table.append(
                [
                    ""
                    if cell["is_placeholder"]
                    else writer.inline(cell["content"], cell["style_id"])
                    if not is_body and cell.get("scope") == "rowgroup"
                    else writer.inline(cell["content"], cell["style_id"], emphasis, row["style_id"])
                    for cell in row["cells"]
                ]
            )
    # (A table without rows is still written, with its column labels, unless its groups' tables
    # are written already)
    if columns and (table or not blocks or not blocks[-1].startswith("|")):
        blocks.append(_table(labels, table, columns))
        if directives:
            found = _Directive(self, ir, writer).write(group_rows, data_rows)
            blocks[-1] = found + "\n" + blocks[-1]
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


class _Directive:
    """Writes a table's directive (`<!-- gt: ... -->`), with what its Markdown can't show, for
    `GT.from_markdown()` to read."""

    def __init__(self, gt: GT, ir: dict[str, Any], writer: _Writer):
        self.gt = gt
        self.ir = ir
        self.writer = writer
        self.ids: list[str] = [column["id"] for column in ir["column_spec"]]
        self.stub = [column.var for column in gt._boxhead._get_stub_columns()]
        group = gt._boxhead._get_row_group_column()
        self.group = None if group is None else group.var
        self.group_as_column = self.group is not None and self.group in self.ids
        # (Each footnote's locations, by the footnote's id, and seen keys to avoid quadratic dedup)
        self.places: dict[str, list[dict[str, Any]]] = {}
        self._seen_places: dict[str, set[Any]] = {}

    def write(
        self,
        group_rows: list[tuple[int, dict[str, Any]]],
        data_rows: list[tuple[int, dict[str, Any]]],
    ) -> str:
        value = self.writer.value
        directive: dict[str, Any] = {"spec": SPEC, "columns": self.ids}
        gt_args: dict[str, Any] = {}
        if self.stub:
            gt_args["rowname_col"] = self.stub[0] if len(self.stub) == 1 else self.stub
        if self.group is not None and (group_rows or self.group_as_column):
            gt_args["groupname_col"] = self.group
        if gt_args:
            directive["gt"] = gt_args
        if group_rows and not self.group_as_column:
            directive["groups"] = [position for position, _ in group_rows]

        calls: list[list[Any]] = []
        header = self.ir["header"]
        title, subtitle = header["title"], header["subtitle"]
        if title is not None and title["content"]:
            args = {"title": value(title["content"], title["style_id"])}
            self._marks(title["content"], {"title": {}})
            if subtitle is not None and subtitle["content"]:
                args["subtitle"] = value(subtitle["content"], subtitle["style_id"])
                self._marks(subtitle["content"], {"subtitle": {}})
            calls.append(["tab_header", args])
        calls.extend(self._head())
        for _, group in group_rows:
            label = value(group["content"])
            text = label if isinstance(label, str) else _plain(group["content"])
            self._marks(group["content"], {"row_groups": {"rows": [text]}})
        for i, row in data_rows:
            for j, cell in enumerate(row["cells"]):
                if cell["is_placeholder"] or j >= len(self.ids):
                    continue
                column = self.ids[j]
                if column == self.group:
                    place = {"row_groups": {"rows": [_plain(cell["content"])]}}
                elif column in self.stub and len(self.stub) > 1:
                    place = {"stub": {"rows": [i], "columns": [column]}}
                elif column in self.stub:
                    place = {"stub": {"rows": [i]}}
                else:
                    place = {"body": {"columns": [column], "rows": [i]}}
                self._marks(cell["content"], place)

        footer = self.ir["footer"]
        for note in footer["footnotes"]:
            args: dict[str, Any] = {"footnote": value(note["content"], note["style_id"])}
            places = self.places.get(note["id"], [])
            if places:
                args["locations"] = places[0] if len(places) == 1 else places
            calls.append(["tab_footnote", args])
        for source_note in footer["source_notes"]:
            text = value(source_note["content"], source_note["style_id"])
            calls.append(["tab_source_note", {"source_note": text}])
        options: dict[str, Any] = {}
        if self.gt._options.column_labels_hidden.value:
            options["column_labels_hidden"] = True
        if self.group_as_column:
            options["row_group_as_column"] = True
        if footer["footnotes"]:
            defaults = Options()
            for name in ("footnotes_marks", "footnotes_order"):
                chosen = getattr(self.gt._options, name).value
                if chosen != getattr(defaults, name).value:
                    options[name] = chosen
        if options:
            calls.append(["tab_options", options])
        if calls:
            directive["calls"] = calls
        # (The comment can't have its end in it)
        body = json.dumps(directive, ensure_ascii=False).replace("-->", "--\\u003e")
        return f"<!-- gt: {body} -->"

    def _head(self) -> list[list[Any]]:
        """The calls for the stubhead, the column labels and the spanners."""
        value = self.writer.value
        rows = self.ir["table"]["thead"]["rows"]
        calls: list[list[Any]] = []
        # (Hidden column labels are given too, as their footnotes are still numbered)
        stub_width = sum(1 for column in self.ids if column in self.stub or column == self.group)
        # (The stubhead labels the whole stub, or each column of a hierarchical stub)
        stubhead: list[Any] = []
        labels: dict[str, Any] = {}
        for row in rows:
            if row["role"] != "column_label":
                continue
            for j, cell in enumerate(row["cells"]):
                if cell["is_placeholder"] or j >= len(self.ids):
                    continue
                label = value(cell["content"], cell["style_id"])
                if j < stub_width:
                    stubhead.append(label)
                    self._marks(cell["content"], {"stubhead": {}})
                    continue
                if label != self.ids[j]:
                    labels[self.ids[j]] = label
                self._marks(cell["content"], {"column_labels": {"columns": [self.ids[j]]}})
        if len(stubhead) > 1 and self.group_as_column:
            # (The row group column's cell is blank when each stub column has a label)
            del stubhead[0]
        if any(stubhead):
            whole = stubhead[0] if len(stubhead) == 1 else stubhead
            calls.append(["tab_stubhead", {"label": whole}])
        if labels:
            calls.append(["cols_label", {"cases": labels}])

        # The spanners, from the lowest level up, each placed where GT would place it unless
        # its level is given
        spanner_rows = [row for row in rows if row["role"] == "spanner_label"]
        placed: list[tuple[int, set[str]]] = []
        used: set[str] = set()
        for k, row in enumerate(reversed(spanner_rows)):
            for j, cell in enumerate(row["cells"]):
                if cell["is_placeholder"] or not cell["content"]:
                    continue
                covered = self.ids[j : j + (cell["colspan"] or 1)]
                label = value(cell["content"], cell["style_id"])
                args: dict[str, Any] = {"label": label, "columns": covered}
                level = max((at for at, over in placed if over & set(covered)), default=-1) + 1
                if level != k:
                    args["level"] = k
                # (A spanner's id is its label's text, unless that's taken)
                spanner_id = label if isinstance(label, str) else label["md"]
                if spanner_id in used:
                    n = 2
                    while f"{spanner_id}-{n}" in used:
                        n += 1
                    spanner_id = args["id"] = f"{spanner_id}-{n}"
                used.add(spanner_id)
                placed.append((k, set(covered)))
                calls.append(["tab_spanner", args])
                self._marks(cell["content"], {"spanner_labels": {"ids": [spanner_id]}})
        return calls

    def _marks(self, nodes: list[dict[str, Any]], place: dict[str, Any]) -> None:
        """Note the content's footnote marks as being at `place`."""
        key: Any = None
        for node in nodes:
            if node.get("type") == "footnote_mark":
                if key is None:
                    key = _place_key(place)
                seen = self._seen_places.setdefault(node["ref"], set())
                if key not in seen:
                    seen.add(key)
                    self.places.setdefault(node["ref"], []).append(place)


def _place_key(value: Any) -> Any:
    """Hashable key for a directive location dict (whose leaves are strings and ints)."""
    if isinstance(value, dict):
        return tuple((k, _place_key(v)) for k, v in sorted(value.items()))
    if isinstance(value, list):
        return tuple(_place_key(v) for v in value)
    return value


def _plain(nodes: list[dict[str, Any]]) -> str:
    """Content as text, as multimark reads it from the Markdown."""
    return "".join(
        node["value"] if node.get("type") in ("text", "styled_text") else " "
        for node in nodes
        if node.get("type") in ("text", "styled_text", "line_break")
    ).strip()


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

    def value(
        self, nodes: list[dict[str, Any]], style_id: str | None = None
    ) -> str | dict[str, str]:
        """Content as a directive's value: its text, or `{"md": ...}` for formatted text (without
        its footnote marks, which the directive's footnotes place)."""
        runs = self._runs(nodes, self._emphasis(style_id), marks=False)
        if all(not emphasis and href is None for _, emphasis, href, _ in runs):
            return "".join(run[0] for run in runs).strip()
        return {"md": _join(runs)}

    def _runs(
        self, nodes: list[dict[str, Any]], base: frozenset[str], marks: bool = True
    ) -> list[_Run]:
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
            elif kind == "footnote_mark" and marks:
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
        while end < len(merged) and merged[end][2] == href:
            end += 1
        drawn = _draw_runs(merged[k:end])
        if href is not None:
            inner = drawn.strip(" ")
            lead = drawn[: len(drawn) - len(drawn.lstrip(" "))]
            trail = drawn[len(drawn.rstrip(" ")) :]
            drawn = f"{lead}[{inner}]({_url(href)}){trail}"
        out.append(drawn)
        k = end
    return "".join(out).strip()


# The markers of bold and italic text
_MARKERS = {"b": "**", "i": "*"}

# The emphasis of each style that Markdown's HTML is lowered to
_STYLES = {"bold": "b", "italic": "i", "line-through": "s", "monospace": "c"}


def _draw_runs(runs: list[_Run]) -> str:
    """Runs with the same link as Markdown, without the link.

    Each run has markers of its own, unless they can't all be read as emphasis: next to punctuation,
    markers can't both close and open again within a word (`***p*****-value**`). Then, runs that
    touch share the markers they have in common (`***p*-value**`), if each run is read with its own
    emphasis that way.
    """
    drawn = "".join(_draw(run) for run in runs)
    shared = _share_markers(runs)
    if shared != drawn:
        intended = _by_character((text, emphasis) for text, emphasis, _, _ in runs)
        if _read(drawn) != intended and _read(shared) == intended:
            return shared
    return drawn


def _read(drawn: str) -> list[tuple[str, frozenset[str]]]:
    """Each character shown when Markdown is read, with its emphasis."""
    # (A table cell's `\|` is read as `|`, even in code)
    shown = markdown_to_html(drawn.replace("\\|", "|"), extensions=["strikethrough"])
    return _by_character(
        # (Anything else, such as a link, is kept as it is, which no run's emphasis is equal to)
        (text, frozenset(_STYLES.get(value) or value for value in style.values()))
        for line in _lower_html(shown)
        for text, style in line
    )


def _by_character(
    runs: Iterable[tuple[str, frozenset[str]]],
) -> list[tuple[str, frozenset[str]]]:
    # (Spaces are left out, as they can be on either side of a marker)
    return [(c, emphasis) for text, emphasis in runs for c in text if not c.isspace()]


def _share_markers(runs: list[_Run], within: frozenset[str] = frozenset()) -> str:
    """Runs as Markdown, where the ones that touch share their bold or italic markers, without the
    emphasis they're `within`."""
    out: list[str] = []
    k = 0
    while k < len(runs):
        text, emphasis, href, is_markdown = runs[k]
        emphasis -= within
        # The emphasis that goes on for the most runs is the outer one
        end, outer = k + 1, None
        for mark in _MARKERS:
            stop = k + 1
            while mark in emphasis and stop < len(runs) and _continues(runs, stop, mark):
                stop += 1
            if stop > end:
                end, outer = stop, mark
        if outer is None:
            out.append(_draw((text, emphasis, href, is_markdown)))
        else:
            out.append(_wrap(_share_markers(runs[k:end], within | {outer}), _MARKERS[outer]))
        k = end
    return "".join(out)


def _continues(runs: list[_Run], k: int, mark: str) -> bool:
    """Whether bold or italic text goes on into the run at `k`, with no space before it."""
    before, after = runs[k - 1][0][-1:], runs[k][0][:1]
    return mark in runs[k][1] and before not in ("", " ") and after not in ("", " ")


def _wrap(drawn: str, marker: str) -> str:
    # (Emphasis can't start or end with a space, so the spaces go outside its markers)
    core = drawn.strip(" ")
    lead = drawn[: len(drawn) - len(drawn.lstrip(" "))]
    trail = drawn[len(drawn.rstrip(" ")) :]
    return f"{lead}{marker}{core}{marker}{trail}"


def _draw(run: _Run) -> str:
    """A run as Markdown, without its link."""
    text, emphasis, _, is_markdown = run
    if is_markdown:
        return text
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
