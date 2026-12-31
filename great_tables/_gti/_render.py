from __future__ import annotations

import json
import re
import warnings
from functools import cache
from html import escape, unescape
from pathlib import Path
from typing import TYPE_CHECKING, Literal

from .._gt_data import ColInfoTypeEnum, Options
from .._locale import page_lang
from .._locations import LocBody, LocStub
from .._render_checks import RenderWarning
from .._tbl_data import _get_cells, null_to_none
from .._text import _process_text
from .._theme import color_scheme_style_attr, uses_variables
from .._utils_render_html import _get_header_ids
from ._details import details_template, leave_out_details_column, render_details
from ._query import js_trim, label_text
from ._settings import settings_of
from ._spec import Spec, build_spec

if TYPE_CHECKING:
    from .._gt_data import GTData
    from ..gt import GT

JS_DIR = Path(__file__).parent.parent / "js"

# A compact table's rows' vertical padding, half of GT's default
COMPACT_PADDING = {
    "data_row_padding": "4px",
    "summary_row_padding": "4px",
    "grand_summary_row_padding": "4px",
    "row_group_padding": "4px",
}

# What a stacked table's CSS template (gti-stack.css) has for the table's ID and stacking width
STACK_ROOT = "#gt-i-table"
STACK_WIDTH = "(width < 420px)"

# The most data rows, bytes of HTML (the `<gt-table>` element's, and its rows' file's), and rows
# shown at once (on a page, or all of them, on one) a table has before it's warned about, as it may
# be slow in the browser (see the benchmarks, in packages/gti/bench). A table of pages with more data
# rows than `MAX_ROWS`, or more of their cells (its data rows times its columns) than `MAX_CELLS`,
# has those past its first page left out of its HTML, as data (`off_page_rows()`), which costs far
# less, so it's warned about with more than `MAX_DATA_ROWS`
MAX_ROWS = 3_000
MAX_CELLS = 10_000
MAX_DATA_ROWS = 100_000
MAX_BYTES = 10 * 2**20
MAX_SHOWN = 1_000


class GTISizeWarning(RenderWarning):
    """A warning that an interactive table may be slow in the browser, for its size."""


class GTIEngineWarning(RenderWarning):
    """A warning that an interactive table's rows aren't kept in Python (see `i_scale()`), or
    that some of what it does is left out, as they are."""


@cache
def _load_runtime() -> tuple[str, str]:
    """The built `<gt-table>` runtime (see packages/gti): its JS and CSS."""
    js = (JS_DIR / "gti.js").read_text(encoding="utf-8")
    css = (JS_DIR / "gti.css").read_text(encoding="utf-8")
    return js, css


@cache
def _load_stack_css() -> str:
    """The template of a stacked table's own CSS (see packages/gti/src/stack.css)."""
    return (JS_DIR / "gti-stack.css").read_text(encoding="utf-8")


def spec_to_script_json(spec: Spec) -> str:
    """Serialize a spec for a `<script type="application/json">` element.

    `<`, `>` and `&` are escaped (as JSON `\\u` escapes, which only occur inside strings), so a
    value can't close the element (`</script>`) or open a comment.
    """
    text = json.dumps(spec, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    return text.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")


def render_gti_html(
    gt: GT, runtime: Literal["inline", "none"] = "inline", all_important: bool = False
) -> str:
    """Render a table as a `<gt-table>` element: GT's static HTML, plus its spec.

    With `runtime="inline"`, the runtime's CSS and JS follow the element (they register
    `<gt-table>` only once per page, however often they're included); with `runtime="none"`, the
    page must provide them. With `all_important=True`, the table's CSS (not the runtime's) is
    marked `!important`, as with `as_raw_html()`.
    """
    html, _ = render_gti_html_spec(gt, runtime=runtime, all_important=all_important)
    return html


def render_gti_html_spec(
    gt: GT, runtime: Literal["inline", "none"] = "inline", all_important: bool = False
) -> tuple[str, Spec]:
    """A table's HTML, as `render_gti_html()` renders it, and its spec."""
    if runtime not in ("inline", "none"):
        raise ValueError(f'`runtime=` must be "inline" or "none", not {runtime!r}.')
    html, spec = render_gti_element(gt, all_important=all_important)
    return (inline_runtime(html) if runtime == "inline" else html), spec


def inline_runtime(html: str) -> str:
    """A table's `<gt-table>` element, with the runtime after it."""
    js, css = _load_runtime()
    return f"{html}<style>\n{css}</style>\n<script>\n{js}</script>\n"


def render_gti_element(gt: GT, all_important: bool = False, warn: bool = True) -> tuple[str, Spec]:
    """A table's `<gt-table>` element (without the runtime), and its spec.

    (With `warn=False`, there's no warning about its size: see `_warn_size()`.)
    """
    html, spec, _ = _render_element(gt, all_important=all_important, warn=warn)
    return html, spec


def render_gti_asset(
    gt: GT,
    rows_src: str,
    runtime: Literal["inline", "none"] = "inline",
    all_important: bool = False,
) -> tuple[str, str | None]:
    """A table's HTML, as `render_gti_html()` renders it, but with the data rows left out of its
    HTML (see `off_page_rows()`) in a file at `rows_src` (a URL, relative to the page's), and that
    file's JSON (or `None`, and the HTML as `render_gti_html()` has it, without any)."""
    html, _, rows = _render_element(gt, all_important=all_important, rows_src=rows_src)
    return (inline_runtime(html) if runtime == "inline" else html), rows


def _render_element(
    gt: GT, all_important: bool = False, warn: bool = True, rows_src: str | None = None
) -> tuple[str, Spec, str | None]:
    """A table's `<gt-table>` element and its spec, as `render_gti_element()` has them; and, with
    `rows_src`, the JSON of the data rows left out of its HTML, which it fetches from there."""
    from ..gti import GTI

    if isinstance(gt, GTI) and settings_of(gt).engine == "kernel":
        # (A widget or a Shiny app, which can keep the rows in Python, renders the table itself:
        # see `_kernel.py`)
        warnings.warn(
            "This table's rows can be kept in Python (`i_scale(engine=\"kernel\")`) only when it's "
            "shown as a widget (with `i_as_widget()`) or in a Shiny app (with `render_gt()`), so "
            "here they're in the browser.",
            GTIEngineWarning,
            stacklevel=4,
        )
    from ._lazy import collected, lazy_of

    lazy = lazy_of(gt) is not None
    if lazy:
        gt = collected(gt)  # type: ignore[arg-type]
    built = _build(gt)
    details = render_details(built)
    spec = build_spec(built, details=sorted(details))
    direct = _direct_off_page_rows(built, spec, all_important=all_important)
    if direct is not None:
        table_html, payload = direct
    else:
        table_html = built._render_as_html(all_important=all_important)
        table_html, payload = off_page_rows(table_html, spec)
    rows = asset = None
    if payload is not None:
        # (With `rows_src`, the element has only which rows they are)
        rows = rows_to_script_json(payload if rows_src is None else {"rows": payload["rows"]})
        if rows_src is not None:
            asset = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    html = gti_element(built, table_html, spec, details, rows=rows, rows_src=rows_src)
    if warn:
        from ._kernel import kernel_reasons

        _warn_size(
            gt,
            spec,
            html,
            kernel=not kernel_reasons(built),
            lazy=lazy,
            data_rows=0 if payload is None else sum(payload["rows"][1::2]),
            asset=asset,
            stacklevel=4,
        )
    return html, spec, asset


def gti_element(
    data: GTData,
    table_html: str,
    spec: Spec,
    details: dict[int, str],
    attrs: str = "",
    rows: str | None = None,
    rows_src: str | None = None,
) -> str:
    """The `<gt-table>` element of a built table, from its static HTML, its spec, and its rows'
    details (as `render_details()` makes them), with `attrs` (a host's), and the data rows left
    out of its HTML (`rows`, the JSON of `off_page_rows()`'s payload; or, with `rows_src`, the URL
    of a file with it, and only the payload's `rows`)."""
    spec_json = spec_to_script_json(spec)

    # (The runtime sets these too, but the table shouldn't change when it's hydrated; nor should
    # what's below it, so the control bar's room is kept until it's there)
    attrs += " data-gti-bar" if _has_bar(spec) else ""
    if _has_bar(spec) and _has_tokens(spec):
        attrs += " data-gti-tokens"
    wrap = spec["display"]["wrap"]
    if wrap is False:
        attrs += " data-gti-nowrap"
    if spec["display"]["monospace"]:
        attrs += " data-gti-monospace"
    if spec["display"]["parts"]:
        attrs += " data-gti-parts"
    height = spec["layout"]["height"]
    responsive = _responsive(spec)
    if responsive == "stack":
        attrs += " data-gti-stack"
        table_html += f"<style>\n{stack_css(data, spec, table_html)}</style>\n"
    # (Each row's details, inert until the reader opens them, and not shown without the runtime)
    table_html += "".join(details_template(row, html) for row, html in details.items())
    # (The controls are outside the table's own element, so the theme's accent is set here)
    style = []
    if type(wrap) is int:
        attrs += " data-gti-lines"
        style.append(f"--gt-i-lines: {wrap}")
    if height is not None:
        attrs += " data-gti-scroll"
        style.append(f"--gt-i-height: {escape(height)}")
    accent = data._theme.tokens.get("accent") if data._theme is not None else None
    if accent is not None:
        style.append(f"--gt-i-accent: {escape(accent)}")
    if style:
        attrs += f' style="{"; ".join(style)}"'
    if rows is not None:
        src = "" if rows_src is None else f' data-gti-rows-src="{escape(rows_src)}"'
        table_html += f'<script type="application/json" data-gti-rows{src}>{rows}</script>\n'
    return (
        f"<gt-table{attrs}>\n{table_html}"
        f'<script type="application/json" data-gti-spec>{spec_json}</script>\n'
        "</gt-table>\n"
    )


_UNSAFE_CELL = re.compile(r"\x00|<table|<tr|</tr|</tbody|</t[dh]|rowspan=", re.IGNORECASE)
_UNSAFE_SLICE = re.compile(r"<table|<tr|</tr|</tbody", re.IGNORECASE)


def _direct_off_page_rows(
    built: GTData, spec: Spec, *, all_important: bool
) -> tuple[str, dict] | None:
    """Render page 1 plus two template rows and build the off-page payload directly when off-page
    rows have uniform tags and no per-row styles, footnotes, or indents."""
    from ._kernel import _PageStub

    size, nrows, ncols = spec["pagination"]["page_size"], spec["nrows"], len(spec["columns"])
    if (
        not spec["pagination"]["enabled"]
        or (nrows <= MAX_ROWS and nrows * ncols <= MAX_CELLS)
        or not (size > 0 and nrows - size >= 2 and uses_variables())
        or _responsive(spec) == "collapse"
        or any((spec["colors"], spec["details"], built._stub.group_ids))
        or any((built._summary_rows, built._summary_rows_grand))
        or len(spec["stub"]["columns"]) > 1
        or spec["body"] != list(range(nrows))
        or any(c["id"] is None for c in spec["columns"])
        or any(
            isinstance(e.locname, (LocBody, LocStub)) and (e.rownum is None or e.rownum >= size)
            for e in (*built._styles, *built._footnotes)
        )
        or any(1 <= r.indent <= 5 for r in built._stub.rows[size:])
    ):
        return None
    if spec["stub"]["columns"]:
        reg = _get_header_ids(built).registry
        if any(f"{reg.prefix}stub-" in u for u in reg.used):
            return None

    body_tbl = null_to_none(built._body.body)
    col_htmls: list[list[str]] = []
    for col in spec["columns"]:
        cid = col["id"]
        if any(_UNSAFE_SLICE.search(str(v)) for v in _get_cells(body_tbl, cid, range(size))):
            return None
        vals = [str(v) for v in _get_cells(body_tbl, cid, range(size, nrows))]
        if any(_UNSAFE_CELL.search(h) or ("<svg" in h and " id=" in h) for h in vals):
            return None
        col_htmls.append(vals)

    stub = _PageStub(built._stub, list(range(size + 2)), built._stub._get_stub_components())
    slice_html = built._replace(_stub=stub)._render_as_html(all_important=all_important)
    start = slice_html.find('<tbody class="gt_table_body">')
    end = slice_html.find("</tbody>", start)
    if (
        start == -1
        or end == -1
        or "</tbody>" in slice_html[end + 8 :]
        or "<table" in slice_html[start:end].lower()
    ):
        return None
    trs = [m.start() for m in _TR.finditer(slice_html, start, end)]
    if len(trs) != size + 2 or _MERGED.search(slice_html, start, end) is not None:
        return None
    row0 = _payload_row(slice_html, trs[size], trs[size + 1])
    row1 = _payload_row(slice_html, trs[size + 1], end)
    if not row0 or not row1 or row0[0] != row1[0] or len(row0[2]) != ncols or len(row1[2]) != ncols:
        return None
    key = _key_column([size, size + 1], [row0[1], row1[1]]) if (row0[1] or row1[1]) else None
    if key is not None and "prefix" not in key:
        return None

    n_off = nrows - size
    cells = []
    for j, htmls in enumerate(col_htmls):
        tag0, tag1 = row0[2][j][0], row1[2][j][0]
        if tag0 == tag1:
            tag_col: dict = {"v": [tag0]}
        else:
            raw_len = ((n_off + 1) // 2) * len(tag0) + (n_off // 2) * len(tag1) + n_off * 3
            tag_col = (
                {"v": [tag0, tag1], "i": [i & 1 for i in range(n_off)]}
                if len(tag0) + len(tag1) + 6 + n_off * 2 < raw_len
                else {"v": [tag0 if i % 2 == 0 else tag1 for i in range(n_off)]}
            )
        cells.append({"tag": tag_col, "html": _column(htmls)})

    payload = {"rows": [size, n_off], "tr": {"v": [row0[0]]}, "key": key, "cells": cells}
    return slice_html[: trs[size]] + slice_html[end:], payload


def off_page_rows(table_html: str, spec: Spec) -> tuple[str, dict | None]:
    """A table's static HTML without the data rows that aren't on its first page, if it's paged
    and has more than `MAX_ROWS` data rows or more than `MAX_CELLS` of their cells, and those rows
    as data (as `rows_payload()` has them, or `None` without any), for the runtime to build when
    they're shown.

    The body's other rows past the first page are kept, `hidden`: its groups' headings and summary
    rows, and the data rows the payload can't have (those with details, or with cells other than
    one for each column, as those with a group's label cell, as a column, have). A hidden row
    costs the browser nothing to lay out, and a row left out nothing to parse, so the page is
    quicker to load and to paint (see `docs-*` in packages/gti/bench), and without the runtime the
    reader sees the first page. The rows past it are those the runtime hides as it sets the table up
    (`prepage()`): a group's heading and top summary rows are on the page if its first data row
    is, its bottom ones if its last is, and the grand summary rows always are.

    Not in a table that drops columns, which the runtime fits with every row shown, nor in one
    whose stub merges cells across rows, which isn't paged. (Nor in one whose body's `<tr>`s
    aren't the spec's, e.g. with tables in its cells.) A table with colors (from `data_color()`,
    which the runtime changes with the rows kept) keeps every data row, `hidden`.
    """
    pagination = spec["pagination"]
    size = pagination["page_size"]
    body = spec["body"]
    if (
        not pagination["enabled"]
        or (spec["nrows"] <= MAX_ROWS and spec["nrows"] * len(spec["columns"]) <= MAX_CELLS)
        or sum(1 for entry in body if isinstance(entry, int)) <= size
        or _responsive(spec) == "collapse"
    ):
        return table_html, None
    start = table_html.find('<tbody class="gt_table_body">')
    end = table_html.find("</tbody>", start)
    if start == -1 or end == -1:
        return table_html, None
    trs = [found.start() for found in _TR.finditer(table_html, start, end)]
    if len(trs) != len(body) or _MERGED.search(table_html, start, end) is not None:
        return table_html, None

    detailed = set(spec["details"] or [])
    parts: list[str] = []
    rows: list[tuple[int, PayloadRow]] = []
    last = seen = 0
    for i, (at, entry) in enumerate(zip(trs, body)):
        if isinstance(entry, int):
            hidden = seen >= size
            seen += 1
        elif "grand_summary" in entry:
            hidden = False
        elif "summary" in entry and entry["side"] == "bottom":
            hidden = seen > size
        else:
            hidden = seen >= size
        if not hidden:
            continue
        row = None
        if isinstance(entry, int) and not spec["colors"] and entry not in detailed:
            # (The row's own HTML, to the next one's, or to the body's end)
            row = _payload_row(table_html, at, trs[i + 1] if i + 1 < len(trs) else end)
            # (A cell for each of the spec's columns, as the runtime takes them)
            if row is not None and len(row[2]) != len(spec["columns"]):
                row = None
        if row is not None:
            parts.append(table_html[last:at])
            rows.append((entry, row))  # type: ignore[arg-type]
            last = trs[i + 1] if i + 1 < len(trs) else end
        else:
            parts.append(table_html[last : at + 3])
            parts.append(" hidden")
            last = at + 3
    parts.append(table_html[last:])
    if not rows:
        return "".join(parts), None
    return "".join(parts), rows_payload(rows)


# A data row as the payload has it: its `<tr>` tag, its key (the ID its cells have, which their
# tags have as `KEY`, or ""), and its cells' tags and HTML
PayloadRow = tuple[str, str, list[tuple[str, str]]]

# What a payload's cell tags have for their row's key
KEY = "\x00"

# A body row, as GT writes it: its tag, then its cells, each on a line of its own, and their tags
_ROW = re.compile(r"(<tr[^>]*>)\n((?:    <t[dh]\b[^>]*>.*?</t[dh]>\n)*)  </tr>\s*", re.DOTALL)
_CELL = re.compile(r"    (<(t[dh])\b[^>]*>)(.*?)</\2>\n", re.DOTALL)
_ID = re.compile(r'\sid="([^"]*)"')


def _payload_row(table_html: str, start: int, end: int) -> PayloadRow | None:
    """A body row of a table's HTML (from `start` to `end`, the next row's), as the payload has
    it, or `None` if it isn't as GT writes it, or its cells have more than one ID."""
    found = _ROW.fullmatch(table_html, start, end)
    if found is None or KEY in found.group(0):
        return None
    cells = [(m.group(1), m.group(3)) for m in _CELL.finditer(found.group(2))]
    # (Each cell's, as one line, so that the cells are the whole row)
    if "".join(f"    {tag}{html}</{tag[1:3]}>\n" for tag, html in cells) != found.group(2):
        return None
    ids = {id for tag, _ in cells for id in _ID.findall(tag)}
    if len(ids) > 1:
        return None
    key = ids.pop() if ids else ""
    if key:
        cells = [(tag.replace(key, KEY), html) for tag, html in cells]
    return found.group(1), key, cells


def rows_payload(rows: list[tuple[int, PayloadRow]]) -> dict:
    """Data rows of a table, which aren't in its HTML, for the runtime to build as it shows them.

    - `rows`: the rows, by their index in the data, in the order of the body, as runs: the first
      row of each and how many there are (`[3000, 47000]` is rows 3,000 to 49,999).
    - `tr`: their `<tr>` tags, as a column (below).
    - `key`: each row's key, as a column, or as a prefix and an offset, if each row's key is the
      prefix and the row's index plus the offset (`{"prefix": "t-stub-", "offset": 1}`), or `null`
      without any. A row's cells' tags have it as `\\u0000`.
    - `cells`: each cell's `tag` (its start tag, with the row's key) and `html`, as columns.

    A column has its distinct values (`v`), and each row's (`i`, an index into them), or no `i`
    with a value for each row, or only one, for every row.
    """
    data = [row for row, _ in rows]
    runs: list[int] = []
    for row in data:
        if runs and runs[-2] + runs[-1] == row:
            runs[-1] += 1
        else:
            runs += [row, 1]
    keys = [key for _, (_, key, _) in rows]
    key: dict | None = None
    if any(keys):
        key = _key_column(data, keys)
    ncells = len(rows[0][1][2])
    return {
        "rows": runs,
        "tr": _column([tr for _, (tr, _, _) in rows]),
        "key": key,
        "cells": [
            {
                "tag": _column([cells[i][0] for _, (_, _, cells) in rows]),
                "html": _column([cells[i][1] for _, (_, _, cells) in rows]),
            }
            for i in range(ncells)
        ],
    }


def _key_column(data: list[int], keys: list[str]) -> dict:
    """The rows' keys, as a prefix and an offset if each is the prefix and the row's index plus
    the offset, or as a column."""
    found = re.fullmatch(r"(.*?)(\d+)", keys[0])
    if found is not None:
        prefix, offset = found.group(1), int(found.group(2)) - data[0]
        if all(key == f"{prefix}{row + offset}" for row, key in zip(data, keys)):
            return {"prefix": prefix, "offset": offset}
    return _column(keys)


def _column(values: list[str]) -> dict:
    """Values, one per row, as a column: only one, if every row has it, or the distinct values
    with an index for each row, if that's shorter than each row's value."""
    distinct: dict[str, int] = {}
    index = [distinct.setdefault(value, len(distinct)) for value in values]
    if len(distinct) == 1:
        return {"v": values[:1]}
    # (In JSON, each value quoted and followed by a comma, and each index by a comma)
    width = len(str(len(distinct))) + 1
    if (
        sum(map(len, distinct)) + len(distinct) * 3 + len(values) * width
        < sum(map(len, values)) + len(values) * 3
    ):
        return {"v": list(distinct), "i": index}
    return {"v": values}


def rows_to_script_json(payload: dict) -> str:
    """Serialize a payload of rows for a `<script type="application/json">` element, as
    `spec_to_script_json()` does a spec."""
    text = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    return text.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")


_TR = re.compile(r"<tr(?=[\s>])")

# (A cell other than a group's, as a column of the stub, spanning rows)
_MERGED = re.compile(r'<t[dh]\b(?![^>]*\bgt_stub_row_group\b)[^>]*\browspan="(?!1")\d+"')


def page_html(fragment: str, data: GTData) -> str:
    """A whole page, with a table's HTML (as `render_gti_html()` makes it) as its body, and the
    table's language and color scheme declared."""
    return (
        "<!DOCTYPE html>\n"
        f'<html lang="{page_lang(data)}"{color_scheme_style_attr(data)}>\n<head>\n'
        '<meta charset="utf-8"/>\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1"/>\n'
        f"</head>\n<body>\n{fragment}</body>\n</html>\n"
    )


def _warn_size(
    gt: GT,
    spec: Spec,
    html: str,
    kernel: bool = False,
    lazy: bool = False,
    data_rows: int = 0,
    asset: str | None = None,
    stacklevel: int = 3,
) -> None:
    """Warn if the table may be slow in the browser: with more data rows in its HTML (as `<tr>`s)
    than `MAX_ROWS`, or more rows in all (with `data_rows` of them as data, as `off_page_rows()`
    has them) than `MAX_DATA_ROWS`, or more bytes (its `<gt-table>` element's, and its rows' file's,
    `asset`) than `MAX_BYTES`, as it's slow to load; or with more rows shown at once than
    `MAX_SHOWN`, as each is laid out again when the rows are sorted, searched or filtered. (With
    `kernel`, a `GTI` table that could keep its rows in Python, as a widget or in a Shiny app, is
    told so; with `lazy`, that its rows were collected, from its lazy frame.)
    """
    from ..gti import GTI

    nrows, pagination = spec["nrows"], spec["pagination"]
    shown = min(nrows, pagination["page_size"]) if pagination["enabled"] else nrows
    size = len(html.encode("utf-8")) + (0 if asset is None else len(asset.encode("utf-8")))

    reasons: list[str] = []
    most = MAX_ROWS if nrows - data_rows > MAX_ROWS else MAX_DATA_ROWS
    many = nrows > most
    if many:
        reasons.append(f"has {nrows:,} rows (more than {most:,})")
    if size > MAX_BYTES:
        reasons.append(f"has {size / 2**20:.1f} MB of HTML (more than {MAX_BYTES / 2**20:g} MB)")
    if shown > MAX_SHOWN:
        if pagination["enabled"]:
            shows = f"shows {shown:,} rows on a page"
        else:
            shows = "shows them all" if many else f"shows all {nrows:,} rows"
            shows += " on one page"
        reasons.append(f"{shows} (more than {MAX_SHOWN:,})")
    if not reasons:
        return

    reason = reasons[-1] if len(reasons) == 1 else f"{', '.join(reasons[:-1])}, and {reasons[-1]}"
    message = (
        f"This interactive table may be slow in the browser, especially on phones: it {reason}."
    )
    if many or size > MAX_BYTES:
        if lazy:
            message += " Its rows were all collected from its lazy frame, to be shown here."
        message += (
            " It's quicker to load with fewer rows, or fewer columns (or less in them), e.g., by "
            "filtering the data first."
        )
        if kernel and isinstance(gt, GTI):
            message += (
                " Shown as a widget (with `i_as_widget()`) or in a Shiny app (with `render_gt()`), "
                "it can keep its rows in Python, which sends the browser a page at a time (see "
                '`i_scale(engine="kernel")`).'
            )
    if shown > MAX_SHOWN:
        if isinstance(gt, GTI):
            how = "`i_pagination()`"
            if pagination["enabled"]:
                how = f"a smaller `page_size=` in {how}"
        elif pagination["enabled"]:
            how = "a smaller `page_size_default=` in `opt_interactive()`"
        else:
            how = "`opt_interactive(use_pagination=True)`"
        message += (
            f" Sorting, searching and filtering are quicker with fewer rows on a page ({how})."
        )
    # (For the caller of `render_gti_html()`)
    warnings.warn(message, GTISizeWarning, stacklevel=stacklevel)


def render_parts(gt: GT, all_important: bool = False) -> tuple[str, Spec]:
    """A table's static HTML (its `<div>`) and its spec."""
    from ._lazy import eager

    built = _build(eager(gt))
    return built._render_as_html(all_important=all_important), build_spec(built)


def _build(gt: GT) -> GTData:
    settings = settings_of(gt)
    if settings.compact:
        gt = _compact(gt)
    gt = _leave_out(gt, settings.query_only)
    gt = leave_out_details_column(gt)
    # (Long floats, as data often has them, would widen their columns)
    return gt._build_data(context="html", condense_floats=True)


def stack_css(data: GTData, spec: Spec, table_html: str) -> str:
    """A stacked table's own CSS: the template, for the table's ID (that of GT's `<div>`, in its
    static HTML) and stacking width, and each column's label for its cells, under its spanners.

    The labels go by the cells' `headers` (a table without column labels has none), and by the
    column labels' IDs for the spanners, which the column labels have as chips.
    """
    found = re.match(r'<div id="([^"]*)"', table_html)
    if found is None:
        raise ValueError("The table's HTML doesn't start with its `<div>`, with an ID.")
    root = "#" + _css_id(unescape(found.group(1)))
    template = _load_stack_css()
    css = template.replace(STACK_WIDTH, f"(width < {spec['layout']['stack_below']}px)")
    css = css.replace(STACK_ROOT, root)

    header_ids = _get_header_ids(data)
    labels = {span.spanner_id: _label(span.spanner_label) for span in data._spanners}
    spanner_labels = {
        cell_id: labels[spanner_id] for (spanner_id, _), cell_id in header_ids.spanner_cells.items()
    }
    rules = []
    for info in data._boxhead._get_default_columns():
        header = header_ids.columns.get(info.var)
        if header is None:
            continue
        spanners = [spanner_labels.get(id, "") for id in header_ids.column_spanners[info.var]]
        # (After its spanners' labels, as the runtime has them: "Revenue – gross")
        prefix = "".join(f"{label} – " for label in spanners if label)
        label = prefix + (_label(info.column_label) or info.var)
        rules.append(
            f"{root} [headers~={_css_string(header)}]{{--gt-i-label:{_css_string(label)}}}"
        )
        if prefix:
            rules.append(
                f"{root} th[id={_css_string(header)}]{{--gt-i-spanner:{_css_string(prefix)}}}"
            )
    return css + "".join(f"{rule}\n" for rule in rules)


def _label(label: object) -> str:
    """A label's text for a card, with its superscripts and subscripts (as `km<sup>2</sup>`) in
    Unicode's (`km²`), as a CSS string can't have markup."""
    html = str(_process_text(label))  # type: ignore[arg-type]
    return label_text(_SCRIPT.sub(_scripted, html))


# The characters with a superscript or subscript form, and the elements whose text may be in them
_SCRIPTS = {
    "sup": dict(zip("0123456789+-−=()in", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁻⁼⁽⁾ⁱⁿ", strict=True)),
    "sub": dict(
        zip("0123456789+-−=()aehijklmnoprstuvx", "₀₁₂₃₄₅₆₇₈₉₊₋₋₌₍₎ₐₑₕᵢⱼₖₗₘₙₒₚᵣₛₜᵤᵥₓ", strict=True)
    ),
}
_SCRIPT = re.compile(
    r"<(sup|sub)\b[^>]*>((?:(?!</?su[pb]\b).)*)</\1\s*>", re.IGNORECASE | re.DOTALL
)


def _scripted(found: re.Match[str]) -> str:
    """A `<sup>` or `<sub>` as its text in superscript or subscript characters, if each of them has
    one (otherwise as it is, its text run into the text before it)."""
    forms = _SCRIPTS[found.group(1).lower()]
    text = label_text(found.group(2))
    if text and all(char in forms for char in text):
        return "".join(forms[char] for char in text)
    return found.group(0)


def _responsive(spec: Spec) -> str | None:
    """What the table does when it doesn't fit (`spec.layout.responsive`), with an "auto" table
    as "collapse" if its columns have priorities, and as "scroll" if not (it's never stacked,
    which is asked for with "stack")."""
    responsive = spec["layout"]["responsive"]
    if responsive == "auto":
        return "collapse" if any(column["priority"] for column in spec["columns"]) else "scroll"
    return responsive


def _css_id(ident: str) -> str:
    """An identifier escaped for CSS, as `CSS.escape()` does (and `<` too, which can't be in a
    `<style>` element's text as it is)."""
    from .._helpers import css_escape_id

    return css_escape_id(ident)


def _css_string(text: str) -> str:
    """A CSS string, quoted: backslashes, quotes, control characters (and line breaks) and `<`
    (which can't be in a `<style>` element's text as it is) are escaped."""
    out = []
    for char in text:
        code = ord(char)
        if char in '\\"':
            out.append(f"\\{char}")
        elif code < 0x20 or code == 0x7F or char == "<":
            out.append(f"\\{code:x} ")
        else:
            out.append(char)
    return '"' + "".join(out) + '"'


def _has_bar(spec: Spec) -> bool:
    """Whether the runtime draws a control bar below the table: for a search, filters, pages, an
    export, rows' details (whose buttons opening and closing them all are in its info panel), or a
    link to other tables (whose selections filter it, as its tokens and info panel say).

    (Or pages there could be: the page sizes readers can choose from, in the bar's info panel,
    include the table's own. With filters, the bar's info panel says how many rows they leave.)
    """
    controls, pagination = spec["controls"], spec["pagination"]
    sizes = [pagination["page_size"]]
    if pagination["size_select"]:
        sizes += pagination["page_sizes"]
    paged = pagination["enabled"] and spec["nrows"] > min(sizes)
    return controls["bar"] and (
        controls["search"]
        or bool(spec["filters"])
        or bool(spec["export"]["formats"])
        or paged
        or bool(spec["details"])
        or spec.get("link") is not None
    )


def _has_tokens(spec: Spec) -> bool:
    """Whether the bar starts with a line of tokens: for a view with a filter that's on, or a
    group of its query's.

    (A filter is off with blank text, which the runtime trims as JavaScript does.)
    """
    view = spec.get("view")
    items = (view["filter"] or {"and": []})["and"] if view is not None else []
    return any("col" not in c or c["op"] != "contains" or js_trim(c["value"]) != "" for c in items)


def _leave_out(gt: GT, columns: tuple[str, ...]) -> GT:
    """Hide the columns only for querying, as `cols_hide()` does (their spec has them still).

    This is checked here, as the stub and the row group column may have been set after
    `i_cols_controls()`.
    """
    if not columns:
        return gt
    boxhead = gt._boxhead
    kept = [
        column
        for kind in (ColInfoTypeEnum.stub, ColInfoTypeEnum.row_group)
        for column in boxhead.vars_from_type(kind)
        if column in columns
    ]
    if kept:
        raise ValueError(
            "The stub and the row group column can't be left out of the table, so "
            f"`display=False` can't be set for {', '.join(map(repr, kept))}."
        )
    boxhead = boxhead.set_cols_hidden(list(columns))
    if not boxhead._get_default_columns() and not boxhead._get_stub_columns():
        raise ValueError(
            "A table without a stub can't have every column left out of it with `display=False`."
        )
    return gt._replace(_boxhead=boxhead)


def _compact(gt: GT) -> GT:
    """Halve the rows' vertical padding, where the author left it at GT's default."""
    defaults = Options()
    padding = {
        name: value
        for name, value in COMPACT_PADDING.items()
        if getattr(gt._options, name).value == getattr(defaults, name).value
    }
    return gt.tab_options(**padding) if padding else gt
