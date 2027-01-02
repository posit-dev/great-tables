"""The styles and tags of the data rows left out of a table's HTML (see `_direct_off_page_rows()` in
`_render.py`), made without rendering the rows."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from .._helpers import GoogleFont
from .._locations import LocBody, LocStub
from .._styles import (
    CellStyleBorders,
    CellStyleCss,
    CellStyleFill,
    CellStyleText,
    _FillWithoutContrastText,
)
from .._utils_render_html import _flatten_styles

if TYPE_CHECKING:
    from .._gt_data import GTData, StyleInfo
    from .._styles import CellStyle
    from ._spec import Spec

_STYLES = (CellStyleFill, _FillWithoutContrastText, CellStyleText, CellStyleBorders, CellStyleCss)
_SIDES = ("all", "top", "bottom", "left", "right")

# (What `off_page_rows()` would read in a tag otherwise than as a style: its end, or its row's key)
_UNSAFE_STYLE = re.compile(r"[<>\x00]|stub-")


def split_styles(built: GTData, size: int) -> tuple[list[StyleInfo], list[StyleInfo]] | None:
    """A built table's styles without those on the cells of data rows past the first page, and
    those. `None`, if there are any of those and one of the table's styles isn't plain (see
    `_is_plain()`): only a render of every row makes its styles in the same order, each once."""
    kept: list[StyleInfo] = []
    off_page: list[StyleInfo] = []
    for entry in built._styles:
        on_row = isinstance(entry.locname, (LocBody, LocStub))
        past = on_row and entry.rownum is not None and entry.rownum >= size
        (off_page if past else kept).append(entry)
    if off_page:
        # (The cells of a row, or of a stub, share a list of styles)
        shared = {id(entry.styles): entry.styles for entry in built._styles}
        if not all(_is_plain(style) for styles in shared.values() for style in styles):
            return None
    return kept, off_page


def _is_plain(style: CellStyle) -> bool:
    """Whether a style is one of the package's own, with only plain values that it can write in a
    tag, so that it's written the same whenever, and however often, that's done. (This doesn't
    write it, nor call anything of a value's own type.)"""
    if not any(type(style) is cls for cls in _STYLES):
        return False
    for name, value in vars(style).items():
        if name == "font" and value is not None:
            fonts = value if type(value) is list else [value]
            for font in fonts:
                names = vars(font).values() if type(font) is GoogleFont else (font,)
                if not all(_is_safe_text(text) for text in names):
                    return False
        elif name == "sides":
            sides = value if type(value) is list else [value]
            if not all(type(side) is str and side in _SIDES for side in sides):
                return False
        elif not (
            _is_safe_text(value)
            or (name != "rule" and (value is None or type(value) is int or type(value) is float))
        ):
            return False
    return True


def _is_safe_text(value: object) -> bool:
    return type(value) is str and _UNSAFE_STYLE.search(value) is None


def off_page_style_attrs(
    off_page: list[StyleInfo], spec: Spec, size: int
) -> dict[str, dict[int, str]]:
    """The `style` attributes of the cells past the first page, from their styles (as
    `split_styles()` has them), by their column, then by their place past the page."""
    stubs = spec["stub"]["columns"]
    shown = {column["id"] for column in spec["columns"]}
    found: dict[str, dict[int, list[StyleInfo]]] = {}
    # (A stub cell's styles from the body are first, as `_create_row_component_h()` has them)
    for entry in sorted(off_page, key=lambda entry: isinstance(entry.locname, LocStub)):
        column, row = entry.colname, entry.rownum
        if isinstance(entry.locname, LocStub):
            # (Without a column, it's on the stub's only one)
            column = next((stub for stub in stubs if column in (None, stub)), None)
        if column is not None and column in shown and row is not None and row < spec["nrows"]:
            found.setdefault(column, {}).setdefault(int(row) - size, []).append(entry)
    return {
        column: {i: _flatten_styles(styles, wrap=True) or "" for i, styles in by_row.items()}
        for column, by_row in found.items()
    }


def tag_column(tag0: str, tag1: str, nrows: int, styles: dict[int, str]) -> dict:
    """The tags of a column's cells in `nrows` rows, as `_column()` has them: `tag0` and `tag1` in
    turn, with the cells' `style` attributes (by their row's place)."""
    if not styles:
        if tag0 == tag1:
            return {"v": [tag0]}
        raw_len = ((nrows + 1) // 2) * len(tag0) + (nrows // 2) * len(tag1) + nrows * 3
        if len(tag0) + len(tag1) + 6 + nrows * 2 < raw_len:
            return {"v": [tag0, tag1], "i": [i & 1 for i in range(nrows)]}
    tags = [tag1 if i % 2 else tag0 for i in range(nrows)]
    for i, style in styles.items():
        # (After `<td` or `<th`: a cell's style is its first attribute)
        tags[i] = f"{tags[i][:3]}{style}{tags[i][3:]}"
    return _column(tags)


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
