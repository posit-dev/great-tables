"""Kernel mode (`i_scale(engine="kernel")`): a table whose rows stay in Python (a widget's, in
the notebook's kernel, or a Shiny app's, on its server).

The browser has a page of the rows at a time, and the table is remote (its spec has `remote`, see
packages/gti/src/source.ts): it asks Python for each page of its view (and for a facet's counts),
which `KernelEngine` finds with Narwhals, on the data's own library, as the runtime would find
them (sorted by the spec's ranks, and searched and filtered by the cells' text, as the runtime
reads it), and gives as the page's rows' HTML, made as the table's body is (by rendering the body
with a stub of the page's rows, `_PageStub`). The spec it starts with has the first page of the
view, and leaves out what the browser would need every row for.

A table with row groups, summary rows, or a stub of more than one column (whose cells are merged
across rows) isn't kept in Python (see `kernel_reasons()`): its body's rows aren't one per data
row, in the data's order.

`render_table()` renders a table for a host that can keep its rows in Python, which keeps them if
`i_scale()` says to (and they can be).
"""

from __future__ import annotations

import json
import re
import warnings
from collections import Counter
from typing import TYPE_CHECKING, Any

from .._gt_data import Stub
from .._locations import LocBody, LocStub
from .._tbl_data import (
    _get_cell,
    _get_column_values,
    get_column_names,
    n_rows,
    null_to_none,
    reorder,
)
from .._utils_render_html import (
    _get_footnote_mark_numbers,
    create_body_component_h,
    create_body_rows_h,
)
from ._pattern import pattern_search
from ._query import (
    JS_WHITESPACE,
    _body_trs,
    _data_cells,
    _free_name,
    _js_number,
    _leaves,
    _text_of,
    filter_exprs,
    fold,
    label_text,
    match_text,
)
from ._render import (
    MAX_BYTES,
    MAX_ROWS,
    GTIEngineWarning,
    _build,
    _warn_size,
    gti_element,
    render_gti_element,
)
from ._settings import settings_of
from ._spec import Spec, build_spec
from ._state import check_query_value

if TYPE_CHECKING:
    from .._gt_data import GroupRowInfo, GTData
    from ..gti import GTI

__all__ = ["KernelEngine", "kernel_reasons", "render_table"]

# What the search's terms are split at (JavaScript's `\s`)
_TERM_SPLIT = re.compile(f"[{re.escape(JS_WHITESPACE)}]+")

# The queries whose rows are kept, for the pages that follow
_CACHED = 4


class _PageStub(Stub):
    """A table's stub, but for its body's rows: those of a page (in its order), each without a
    group (`kernel_reasons()` keeps tables with row groups in the browser). Its `components` are
    the table's, as finding them goes through every row."""

    def __init__(self, stub: Stub, rows: list[int], components: list[str]):
        self.rows = self._d = stub.rows
        self.group_rows = stub.group_rows
        self._page = rows
        self._components = components

    def _get_stub_components(self) -> list[str]:
        return self._components

    def group_indices_map(self) -> list[tuple[int, GroupRowInfo | None]]:
        return [(row, None) for row in self._page]


class _MatchTexts(dict[str, str]):
    """The text that cells' HTML is matched by (see `match_text()`), each HTML's found once."""

    def __missing__(self, html: str) -> str:
        self[html] = text = match_text(html)
        return text


def _by_row(entries: list[Any]) -> dict[int | None, list[Any]]:
    """A table's styles or footnotes, by the data row they're on (`None`, for those that aren't on
    a cell of the body or the stub), each row's in their order."""
    by_row: dict[int | None, list[Any]] = {}
    for entry in entries:
        on_row = isinstance(entry.locname, (LocBody, LocStub))
        by_row.setdefault(entry.rownum if on_row else None, []).append(entry)
    return by_row


def kernel_reasons(data: GTData) -> list[str]:
    """Why a table's rows can't be kept in Python (none, if they can). (Building the table doesn't
    change them, so it needn't be built.)"""
    from .._gt_data import ColInfoTypeEnum

    reasons = []
    # (A table of a LazyFrame is built without rows, so has no groups, but its column of them)
    if data._stub.group_ids or any(
        info.type == ColInfoTypeEnum.row_group for info in data._boxhead
    ):
        reasons.append("row groups")
    if data._summary_rows or data._summary_rows_grand:
        reasons.append("summary rows")
    if len(data._boxhead._get_stub_columns()) > 1:
        reasons.append("a stub of more than one column")
    return reasons


def _dropped(gti: GTI, spec: Spec) -> list[str]:
    """What a table does that it can't with its rows in Python."""
    settings = settings_of(gti)
    dropped = []
    if not settings.pagination:
        dropped.append("every row on one page (it has pages)")
    if spec["profiles"]:
        dropped.append("columns' profiles")
    if settings.row_details is not None:
        dropped.append("rows' details")
    if any(column["groupable"] for column in spec["columns"]):
        dropped.append("rows grouped by a column")
    if spec["colors"]:
        dropped.append("colors made again from the rows kept")
    exported = [f for f in spec["export"]["formats"] if f != "code"]
    if exported:
        dropped.append(f"its rows exported (as {_listed(list(map(repr, exported)))})")
    if spec["link"] is not None:
        dropped.append("a link to other tables")
    return dropped


def _warn_dropped(gti: GTI, spec: Spec) -> None:
    # (Called by an engine's `__init__()`)
    dropped = _dropped(gti, spec)
    if dropped:
        warnings.warn(
            "With its rows kept in Python (`i_scale()`), this table can't have "
            f"{_listed(dropped)}, so it's shown without.",
            GTIEngineWarning,
            # (For the caller of `i_as_widget()`)
            stacklevel=6,
        )


class KernelEngine:
    """A table's rows, in Python: the pages of its views, as the runtime would show them."""

    def __init__(self, gti: GTI) -> None:
        import narwhals.stable.v2 as nw

        self._gti = gti
        self._built = built = _build(gti)
        # (Every row's, as the browser would have it, for Python's own use: checking views, and
        # finding rows)
        self.spec = spec = build_spec(built, details=[])
        _warn_dropped(gti, spec)
        self._nrows = spec["nrows"]
        # (Each column's missing values, for tinting them, as the runtime does)
        self._missing = [set(column["missing"] or []) for column in spec["columns"]]
        frame = nw.maybe_reset_index(nw.from_native(gti._tbl_data, eager_only=True))
        self._namespace = nw.get_native_namespace(frame)
        self._taken = set(frame.columns)
        self._frame = frame
        self._row = self._add("__gti_row", list(range(self._nrows)), nw.Int64)
        self._ranks: dict[str, tuple[str, str]] = {}
        self._texts: dict[str, list[str]] = {}
        self._marked: list[tuple[int, list[Any]]] | None = None
        self._folded: dict[str, str] = {}
        self._matched: dict[tuple[str, str], str] = {}
        self._cells: Any = None
        # (What each page would otherwise look through every row for)
        self._stub_components = built._stub._get_stub_components()
        self._styles = _by_row(built._styles)
        self._footnotes = _by_row(built._footnotes)
        self._found: dict[str, list[int]] = {}
        # (The numbers of the footnotes' marks, on every page: those the footer lists the footnotes
        # by, which is made once, with the first page of the table's own view, see `render()`)
        query = self._first_query()
        first = self.find(query)[: query["size"]] if built._footnotes else []
        self._mark_numbers = _get_footnote_mark_numbers(self.page_data(first))

    # -----
    # Columns of the frame, added as they're needed

    def _add(self, base: str, values: list[Any], dtype: Any) -> str:
        import narwhals.stable.v2 as nw

        name = _free_name(base, self._taken)
        self._taken.add(name)
        series = nw.new_series(name, values, dtype, backend=self._namespace)
        self._frame = self._frame.with_columns(series)
        return name

    def _rank_columns(self, column: str) -> tuple[str, str]:
        # A column's ranks, for sorting: whether each row's is missing (as missing values go last,
        # in either direction), and the rank
        import narwhals.stable.v2 as nw

        if column not in self._ranks:
            ranks = self.spec["ranks"][column]
            self._ranks[column] = (
                self._add(f"__gti_missing_{column}", [int(r is None) for r in ranks], nw.Int64),
                self._add(
                    f"__gti_rank_{column}", [-1 if r is None else r for r in ranks], nw.Int64
                ),
            )
        return self._ranks[column]

    def _text(self, column: str) -> list[str]:
        """Each data row's text in a column, as the runtime matches it (not folded)."""
        if column not in self._texts:
            query_texts = {c["id"]: c["texts"] for c in self.spec["query_columns"]}
            if column in query_texts:
                self._texts[column] = list(query_texts[column] or [""] * self._nrows)
            else:
                self._texts[column] = self._cell_texts(column)
        return self._texts[column]

    def _cell_texts(self, column: str) -> list[str]:
        # (A cell's footnote marks aren't matched, but those placed on the left come with a space,
        # so the cells of rows with marks are read as they're rendered)
        cells = self._body_cells()
        values = _get_column_values(cells, column)
        # (HTML that repeats down the column, as a flag's or an icon's, is parsed once, and text
        # that `match_text()` would give back as it is isn't kept)
        parsed = _MatchTexts()
        htmls = (
            value if isinstance(value, str) else str(_get_cell(cells, i, column))
            for i, value in enumerate(values)
        )
        texts = [
            match_text(html)
            if type(html) is not str
            else parsed[html]
            if "<" in html or "&" in html or "\r" in html
            else html
            for html in htmls
        ]
        marked = self._marked_cells()
        if marked:
            index = next(i for i, c in enumerate(self.spec["columns"]) if c["id"] == column)
            for row, row_cells in marked:
                if index < len(row_cells):
                    texts[row] = _text_of(row_cells[index])[0]
        return texts

    def _marked_cells(self) -> list[tuple[int, list[Any]]]:
        # The rows with footnote marks, each with its cells (rendered once, for every column)
        if self._marked is None:
            marked = sorted(
                {
                    int(footnote.rownum)
                    for footnote in self._built._footnotes
                    if isinstance(footnote.locname, (LocBody, LocStub))
                    and footnote.rownum is not None
                }
            )
            trs = _body_trs(f"<table>{self._body_html(marked)}</table>") if marked else []
            self._marked = [(row, _data_cells(tr)) for row, tr in zip(marked, trs)]
        return self._marked

    def _body_cells(self) -> Any:
        # The cells' HTML, as `create_body_component_h()` has them (without footnote marks)
        if self._cells is None:
            self._cells = null_to_none(self._built._body.body)
        return self._cells

    def _folded_column(self, column: str) -> str:
        import narwhals.stable.v2 as nw

        if column not in self._folded:
            folded = [fold(text) for text in self._text(column)]
            self._folded[column] = self._add(f"__gti_text_{column}", folded, nw.String)
        return self._folded[column]

    def _matched_column(self, column: str, pattern: str) -> str:
        # (With Python's `re`, as the runtime matches them, rather than the data's library)
        import narwhals.stable.v2 as nw

        if (column, pattern) not in self._matched:
            search = pattern_search(pattern)
            found = [search(text) for text in self._text(column)]
            self._matched[column, pattern] = self._add(f"__gti_matches_{column}", found, nw.Boolean)
        return self._matched[column, pattern]

    # -----
    # Finding rows

    def _query(self, query: Any) -> tuple[Any, str, list[str], list[dict[str, Any]]]:
        """A query from the browser, checked: its filter, search, hidden columns, and sort."""
        if not isinstance(query, dict):
            raise TypeError(f"A query must be an object, not {query!r}.")
        spec = self.spec
        filter = check_query_value(spec, query.get("filter"), "The query's `filter`")
        search = query.get("search", "")
        hidden = query.get("hidden", [])
        sort = query.get("sort", [])
        if not isinstance(search, str):
            raise TypeError(f"The query's `search` must be text, not {search!r}.")
        if not (isinstance(hidden, list) and all(isinstance(c, str) for c in hidden)):
            raise TypeError(f"The query's `hidden` must be column names, not {hidden!r}.")
        if not (
            isinstance(sort, list)
            and all(
                isinstance(key, dict)
                and key.get("column") in spec["ranks"]
                and isinstance(key.get("descending", False), bool)
                for key in sort
            )
        ):
            raise ValueError(f"The query's `sort` must be keys of sortable columns, not {sort!r}.")
        return filter, search, hidden, sort

    def find(self, query: Any, sort: bool = True) -> list[int]:
        """The data rows a query (as the browser asks, a `RowQuery` or a `PageQuery`) keeps, in
        order (if `sort`, else in data order)."""
        import narwhals.stable.v2 as nw

        filter, search, hidden, keys = self._query(query)
        key = json.dumps([filter, search, hidden, keys if sort else None], sort_keys=True)
        if key in self._found:
            return self._found[key]

        spec = self.spec
        texts: dict[str, str] = {}
        matched: dict[tuple[str, str], str] = {}
        for clause in _leaves(filter["and"] if filter is not None else []):
            col, op = clause["col"], clause["op"]
            if op == "contains":
                texts[col] = self._folded_column(col)
            elif op == "matches":
                matched[col, clause["value"]] = self._matched_column(col, clause["value"])
        predicates = filter_exprs(filter, spec, self._frame.schema, texts, matched)

        # (Every term is in a cell of a column searched, as `rowMatches()` has it)
        terms = [term for term in _TERM_SPLIT.split(fold(search)) if term != ""]
        if terms:
            searched = [
                self._folded_column(column["id"])
                for column in spec["columns"]
                if column["id"] is not None and column["searchable"] and column["id"] not in hidden
            ]
            for term in terms:
                found = [nw.col(name).str.contains(term, literal=True) for name in searched]
                predicates.append(
                    nw.any_horizontal(*found, ignore_nulls=True) if found else nw.lit(False)
                )

        # (The ranks' columns are added first, as the frame filtered is the one sorted)
        by: list[str] = []
        descending: list[bool] = []
        for k in keys if sort else []:
            missing, rank = self._rank_columns(k["column"])
            by += [missing, rank]
            descending += [False, k.get("descending", False)]
        frame = self._frame.filter(*predicates) if predicates else self._frame
        if by:
            frame = frame.sort([*by, self._row], descending=[*descending, False])
        rows = [int(row) for row in frame[self._row].to_list()]

        if len(self._found) >= _CACHED:
            del self._found[next(iter(self._found))]
        self._found[key] = rows
        return rows

    def rows(self, query: Any) -> list[int]:
        """The data rows a `RowQuery` keeps, in data order."""
        return self.find(query, sort=False)

    def facet(self, query: Any, column: Any) -> list[list[int]]:
        """The rows a `RowQuery` keeps with each value of a filter's column (its rank, or -1 for a
        missing value), as pairs."""
        if not any(f["column"] == column for f in self.spec["filters"]):
            raise ValueError(f"The table has no filter on column {column!r}.")
        ranks = self.spec["ranks"].get(column, [])
        counts = Counter(
            -1 if row >= len(ranks) or ranks[row] is None else ranks[row]
            for row in self.find(query, sort=False)
        )
        return [[key, count] for key, count in counts.items()]

    def page(self, query: Any) -> dict[str, Any]:
        """A page of the rows a `PageQuery` keeps (a `PageAnswer`): the last, if it starts past
        them."""
        start, size = query.get("start", 0), query.get("size")
        if isinstance(start, bool) or not isinstance(start, int) or start < 0:
            raise ValueError(f"The query's `start` must be a whole number, not {start!r}.")
        if size is not None and (isinstance(size, bool) or not isinstance(size, int) or size < 1):
            raise ValueError(f"The query's `size` must be a positive whole number, not {size!r}.")
        rows = self.find(query)
        count = len(rows)
        if size is None:
            start, shown = 0, rows
        else:
            if start >= count:
                start = max(0, (count - 1) // size * size)
            shown = rows[start : start + size]
        return {"count": count, "start": start, "rows": shown, "html": self.page_html(shown)}

    def answer(self, ask: Any) -> Any:
        """The answer to what the browser asks (an "ask": its `kind`, `query`, and a facet's
        `column`), as `page()`, `facet()` or `rows()` gives it."""
        if not isinstance(ask, dict):
            raise TypeError(f"An ask must be an object, not {ask!r}.")
        kind, query = ask.get("kind"), ask.get("query")
        if kind == "page":
            return self.page(query)
        if kind == "facet":
            return self.facet(query, ask.get("column"))
        if kind == "rows":
            return self.rows(query)
        raise ValueError(f"There's no answer to a {kind!r} ask.")

    def data(self, rows: list[int]) -> Any:
        """The data of the rows, in their order (a frame of the data's library)."""
        data = self._gti._tbl_data
        return reorder(data, rows, get_column_names(data))

    # -----
    # The rows' HTML

    def page_data(self, rows: list[int]) -> GTData:
        """The built table, with a body of `rows`."""
        stub = _PageStub(self._built._stub, rows, self._stub_components)
        return self._built._replace(_stub=stub)

    def _page_trs(self, rows: list[int]) -> list[str]:
        # The rows' `<tr>`s, made with only the styles and footnotes on them
        def on_page(by_row: dict[int | None, list[Any]]) -> list[Any]:
            return [entry for row in (None, *dict.fromkeys(rows)) for entry in by_row.get(row, [])]

        data = self.page_data(rows)._replace(
            _styles=on_page(self._styles), _footnotes=on_page(self._footnotes)
        )
        return create_body_rows_h(
            data,
            cell_classes=self._tinted(rows),
            tbl_data=self._body_cells(),
            mark_numbers=self._mark_numbers,
        )

    def _body_html(self, rows: list[int]) -> str:
        return create_body_component_h(self.page_data(rows))

    def page_html(self, rows: list[int]) -> str:
        """The `<tr>`s of the rows, as the table's body has them, with their missing values tinted
        (as the runtime tints them, with `i_inspect()`)."""
        if not rows:
            return ""
        trs = self._page_trs(rows)
        if len(trs) != len(rows):
            raise ValueError(f"The page's body has {len(trs)} rows, not {len(rows)}.")
        return "\n".join(trs)

    def _missing_on(self, rows: list[int]) -> list[set[int]]:
        # Each column's rows with a missing value (of those of a page, at least)
        return self._missing

    def _tinted(self, rows: list[int]) -> dict[int, dict[str, str]]:
        # The class of each of the rows' cells with a missing value (as they're made, so that a
        # cell's own HTML can't be taken for another cell), by the row's place on the page
        missing = [
            (column["id"], found)
            for column, found in zip(self.spec["columns"], self._missing_on(rows))
            if column["id"] is not None and found
        ]
        tinted: dict[int, dict[str, str]] = {}
        for place, row in enumerate(rows):
            cells = {column: "gt-i-missing" for column, found in missing if row in found}
            if cells:
                tinted[place] = cells
        return tinted

    # -----
    # The table, as the browser starts with it

    def _first_query(self) -> dict[str, Any]:
        # The `PageQuery` for the first page of the table's own view
        view = self.spec["view"]
        return {
            "filter": view["filter"],
            "search": "",
            "hidden": view["hidden"],
            "links": [],
            "sort": view["sort"],
            "start": 0,
            "size": self.spec["pagination"]["page_size"],
        }

    def render(self, all_important: bool = False, attrs: str = "") -> tuple[str, Spec]:
        """The table's `<gt-table>` element, with the first page of its view (and `attrs`), and
        its spec."""
        first = self.page(self._first_query())
        data = self.page_data(first["rows"])
        remote = self._remote_spec(first)
        table_html = data._render_as_html(all_important=all_important)
        return gti_element(data, table_html, remote, {}, attrs=attrs), remote

    def _remote_spec(self, first: dict[str, Any]) -> Spec:
        # The spec, without what the browser would need every row for: each column's ranks (the
        # sort is Python's), a column only for querying's texts, the rows with missing values
        # (but those on the page, which the runtime tints, and a filter's first, so that a facet
        # has a missing value to choose), and what's dropped (see `_dropped()`). A facet's (or a
        # bool filter's) values have their labels, which the browser can't read from its rows.
        spec = self.spec
        page = first["rows"]
        on_page = set(page)
        filters = []
        for f in spec["filters"]:
            remote_filter: Any = {**f, "missing": f["missing"][:1]}
            if f["type"] in ("facet", "bool") and f["values"] is not None:
                remote_filter["labels"] = self._labels(f["column"], len(f["values"]))
            filters.append(remote_filter)
        export = spec["export"]
        return Spec(
            **{
                **spec,
                "columns": [
                    {
                        **column,
                        "groupable": False,
                        "missing": None
                        if column["missing"] is None
                        else [row for row in column["missing"] if row in on_page],
                    }
                    for column in spec["columns"]
                ],
                "query_columns": [{**c, "texts": None} for c in spec["query_columns"]],
                "body": list(page),
                "ranks": {column: [] for column in spec["ranks"]},
                "pagination": {**spec["pagination"], "enabled": True},
                "filters": filters,
                "profiles": [],
                "view": {**spec["view"], "group_by": None},
                "export": {**export, "formats": [f for f in export["formats"] if f == "code"]},
                "details": [],
                "link": None,
                "colors": [],
                "remote": {"count": first["count"], "rows": list(page)},
            }
        )

    def _labels(self, column: str, count: int) -> list[str]:
        # Each value's label: the text of the first cell with it, as the runtime labels a facet's
        # values (or a column only for querying's text)
        ranks = self.spec["ranks"].get(column, [])
        first: dict[int, int] = {}
        for row, rank in enumerate(ranks):
            if rank is not None and rank not in first:
                first[rank] = row
        values = next(f["values"] for f in self.spec["filters"] if f["column"] == column) or []
        query_texts = {c["id"]: c["texts"] for c in self.spec["query_columns"]}
        texts = query_texts.get(column) or []
        labels = []
        for k in range(count):
            row = first.get(k)
            label = ""
            if row is not None and column not in query_texts:
                label = label_text(str(_get_cell(self._body_cells(), row, column)))
            elif row is not None and row < len(texts):
                label = texts[row]
            labels.append(label or _js_string(values[k] if k < len(values) else None))
        return labels


def render_table(
    gti: GTI, all_important: bool = False, attrs: str = ""
) -> tuple[str, Spec, KernelEngine | None]:
    """The table's element, its spec, and if its rows are kept in Python (as `i_scale()` says,
    and as they can be), what keeps them (and then the element has `attrs`)."""
    from ._lazy import LazyEngine, few_rows, lazy_of, lazy_reasons

    engine = settings_of(gti).engine
    lazy = lazy_of(gti) is not None
    # (Rendered without the warning that its rows aren't in Python)
    browser = gti._set_interactive(engine="browser")
    if engine == "browser":
        html, spec = render_gti_element(browser, all_important=all_important)
        return html, spec, None
    # (A table of a LazyFrame with few rows has them collected, then)
    if engine == "auto" and (few_rows(gti) if lazy else n_rows(gti._tbl_data) <= MAX_ROWS):
        html, spec = render_gti_element(browser, all_important=all_important, warn=False)
        if len(html.encode("utf-8")) <= MAX_BYTES:
            _warn_size(gti, spec, html)
            return html, spec, None
    reasons = kernel_reasons(gti)
    if lazy:
        reasons += [reason for reason in lazy_reasons(gti) if reason not in reasons]
    if reasons:
        if engine == "kernel":
            warnings.warn(
                f"The rows of a table with {_listed(reasons)} can't be kept in Python "
                '(`i_scale(engine="kernel")`) yet, so they\'re in the browser.',
                GTIEngineWarning,
                # (For the caller of `i_as_widget()`)
                stacklevel=4,
            )
        html, spec = render_gti_element(browser, all_important=all_important)
        return html, spec, None
    kernel = LazyEngine(gti) if lazy else KernelEngine(gti)
    html, _ = kernel.render(all_important=all_important, attrs=attrs)
    return html, kernel.spec, kernel


def _listed(items: list[str]) -> str:
    if len(items) <= 2:
        return " or ".join(items)
    return f"{', '.join(items[:-1])}, or {items[-1]}"


def _js_string(value: Any) -> str:
    # (A JSON value as JavaScript's `String()` has it)
    if value is None or isinstance(value, bool):
        return json.dumps(value)
    if isinstance(value, (int, float)):
        return _js_number(float(value))
    return str(value)
