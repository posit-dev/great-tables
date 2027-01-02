"""Kernel mode (`GTI.i_scale()`): a widget's rows kept in Python, which finds them as the runtime
would, and sends the browser a page at a time.

The browser's side (packages/gti/src/widget.ts's `KernelSource`, and a remote `<gt-table>`) is
tested with Vitest.
"""

from __future__ import annotations

import json
import re
import sys
import warnings

import pandas as pd
import polars as pl
import pyarrow as pa
import pytest

from great_tables import GT, GTI, _utils_render_html, loc, style
from great_tables._gt_data import Stub
from great_tables._gti import _kernel, _query, _render
from great_tables._gti._kernel import KernelEngine, kernel_reasons
from great_tables._gti._query import format_query, query_code, view_rows
from great_tables._gti._render import GTIEngineWarning, GTISizeWarning, _build

DATA = {
    "char": ["apricot", "banana", "coconut", "durian", "fig", "grape", "kiwi"],
    "num": [3.0, 1.0, None, 5.0, 1.0, None, 2.0],
    "fctr": ["one", "two", "one", None, "two", "three", "one"],
}

FRAMES = [pd.DataFrame, pl.DataFrame, pa.table]

QUERY = {"search": "", "hidden": [], "filter": None, "links": [], "sort": []}


def make_gti(frame=pl.DataFrame, data=None) -> GTI:
    return (
        GTI(frame(DATA if data is None else data))
        .i_cols_filter("fctr", type="facet")
        .i_cols_filter("num")
        .i_cols_filter("char", type="text")
    )


def make_engine(gti: GTI) -> KernelEngine:
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        warnings.filterwarnings(
            "ignore",
            message="Specifying null_placement in SortOptions is deprecated",
            category=FutureWarning,
        )
        return KernelEngine(gti)


def page_query(**parts) -> dict:
    return {**QUERY, "start": 0, "size": 3, **parts}


def body_trs(html: str) -> list[str]:
    body = re.search(r'<tbody class="gt_table_body">\n(.*?)</tbody>', html, re.S)
    assert body is not None
    return [tr.rstrip("\n") for tr in re.split(r"(?m)^(?=  <tr[ >])", body.group(1)) if tr]


@pytest.mark.parametrize("frame", FRAMES)
@pytest.mark.parametrize(
    "filter, sort",
    [
        (None, []),
        (None, ["num"]),
        (None, ["-num"]),
        (None, ["fctr", "-num"]),
        ('fctr in ("one", "two")', ["-char"]),
        ("num > 1", ["num"]),
        ("num is null or fctr is null", []),
        ('char contains "an"', ["-fctr"]),
        ("char matches /^[a-d]/", ["num"]),
    ],
)
def test_rows_are_view_rows(frame, filter, sort):
    gti = make_gti(frame).i_view(filter=filter, sort=sort or None)
    engine = make_engine(gti)
    view = engine.spec["view"]
    query = {**QUERY, "filter": view["filter"], "sort": view["sort"]}
    assert engine.find(query) == view_rows(gti)
    assert engine.rows(query) == sorted(view_rows(gti))


@pytest.mark.parametrize("frame", FRAMES)
def test_search_needs_every_term_in_a_searched_column(frame):
    engine = make_engine(make_gti(frame))
    assert engine.rows({**QUERY, "search": "THREE"}) == [5]
    # (A missing value's cell shows "None")
    assert engine.rows({**QUERY, "search": "one"}) == [0, 2, 3, 5, 6]
    assert engine.rows({**QUERY, "search": "an three"}) == []
    assert engine.rows({**QUERY, "search": "  an two "}) == [1]
    # (Hidden columns aren't searched)
    assert engine.rows({**QUERY, "search": "three", "hidden": ["fctr"]}) == []
    assert engine.rows({**QUERY, "search": "zzz"}) == []


def test_search_reads_footnoted_cells_as_shown():
    gti = make_gti().tab_footnote("A note", locations=loc.body("char", rows=[1]))
    engine = make_engine(gti)
    assert engine.rows({**QUERY, "search": "banana"}) == [1]


def test_search_reads_footnoted_rows_once(monkeypatch: pytest.MonkeyPatch):
    gti = (
        make_gti()
        .tab_footnote("Left", locations=loc.body("char", rows=[0, 3]), placement="left")
        .tab_footnote("Right", locations=loc.body("num", rows=[1]), placement="right")
    )
    engine = make_engine(gti)
    rendered = []
    body_html = KernelEngine._body_html
    monkeypatch.setattr(
        KernelEngine,
        "_body_html",
        lambda self, rows: rendered.append(rows) or body_html(self, rows),
    )
    # (Each of the three columns is searched, and then one is matched by its text)
    assert engine.rows({**QUERY, "search": "two"}) == [1, 4]
    assert engine.rows({**QUERY, "search": "banana"}) == [1]
    # (A mark on the left comes with a space)
    clause = {"col": "char", "op": "matches", "value": r"^\s"}
    assert engine.rows({**QUERY, "filter": {"and": [clause]}}) == [0, 3]
    assert rendered == [[0, 1, 3]]


def test_search_reads_only_searched_columns_of_footnoted_rows():
    # (Reading the text of "b" would raise a `RecursionError`)
    depth = sys.getrecursionlimit()
    gti = (
        GTI(pl.DataFrame({"a": ["apple"], "b": ["z"]}))
        .fmt(lambda x: "<i>" * depth + x + "</i>" * depth, columns="b")
        .tab_footnote("Note", locations=loc.body("a"))
        .i_cols_controls("b", searchable=False)
    )
    assert make_engine(gti).rows({**QUERY, "search": "apple"}) == [0]


def test_search_matches_formatted_text():
    gti = make_gti().fmt_number("num", decimals=2)
    engine = make_engine(gti)
    assert engine.rows({**QUERY, "search": "5.00"}) == [3]


def test_search_parses_repeated_html_once(monkeypatch: pytest.MonkeyPatch):
    class Unhashable(str):
        def __hash__(self) -> int:
            raise TypeError("unhashable")

    values = ["<b>A</b> &amp; x", "<i>B</i>", "3"] * 20 + [Unhashable("<u>A</u>")]
    engine = make_engine(GTI(pd.DataFrame({"a": range(len(values))})))
    # (As a formatter could make the cells: an object column keeps a `str` subclass)
    engine._cells = pd.DataFrame({"a": pd.Series(values, dtype=object)})
    parsed: list[str] = []
    parse = _query._parsed

    def counted(html: str) -> _query._Element:
        parsed.append(html)
        return parse(html)

    monkeypatch.setattr(_query, "_parsed", counted)
    assert engine.rows({**QUERY, "search": "a & x"}) == list(range(0, 60, 3))
    assert engine._text("a") == ["A & x", "B", "3"] * 20 + ["A"]
    assert parsed == ["<b>A</b> &amp; x", "<i>B</i>", "<u>A</u>"]


def test_search_keeps_only_html_while_parsing(monkeypatch: pytest.MonkeyPatch):
    kept: list[str] = []

    def counted(html: str) -> str:
        kept.append(html)
        return _query.match_text(html)

    monkeypatch.setattr(_kernel, "match_text", counted)
    values = ["Row 1", "", "a > b", "x\ty\nz", "<b>A</b>", "B &amp; C", "D\r\nE", "Row 1"]
    engine = make_engine(GTI(pd.DataFrame({"a": range(len(values))})))
    engine._cells = pd.DataFrame({"a": values})
    assert engine.rows({**QUERY, "search": "row 1"}) == [0, 7]
    assert engine._text("a") == ["Row 1", "", "a > b", "x\ty\nz", "A", "B & C", "D\nE", "Row 1"]
    # (Plain text is its own match text, so a column of it isn't copied into the parsed HTML)
    assert kept == ["<b>A</b>", "B &amp; C", "D\r\nE"]


def test_facet_counts_ranks():
    engine = make_engine(make_gti())
    ranks = engine.spec["ranks"]["fctr"]
    counts = dict(map(tuple, engine.facet(QUERY, "fctr")))
    assert counts == {ranks[0]: 3, ranks[1]: 2, ranks[5]: 1, -1: 1}
    with pytest.raises(ValueError, match="no filter"):
        engine.facet(QUERY, "char2")


def test_page_and_clamping():
    engine = make_engine(make_gti())
    page = engine.page(page_query(sort=[{"column": "num", "descending": False}]))
    assert page["count"] == 7 and page["start"] == 0 and page["rows"] == [1, 4, 6]
    assert engine.page(page_query(start=3))["rows"] == [3, 4, 5]
    # (Past the end, the last page)
    last = engine.page(page_query(start=30))
    assert last["start"] == 6 and last["rows"] == [6]
    empty = engine.page(page_query(search="zzz", start=6))
    assert empty == {"count": 0, "start": 0, "rows": [], "html": ""}
    assert engine.page(page_query(size=None))["rows"] == list(range(7))


@pytest.mark.parametrize(
    "parts, message",
    [
        ({"start": -1}, "`start`"),
        ({"start": 1.5}, "`start`"),
        ({"size": 0}, "`size`"),
        ({"size": True}, "`size`"),
        ({"search": 1}, "`search`"),
        ({"hidden": "num"}, "`hidden`"),
        ({"sort": [{"column": "zzz"}]}, "`sort`"),
        ({"filter": "nope ("}, "`filter`"),
    ],
)
def test_page_checks_query(parts, message):
    engine = make_engine(make_gti())
    with pytest.raises((ValueError, TypeError), match=message):
        engine.page(page_query(**parts))


def test_page_needs_object():
    with pytest.raises(TypeError, match="object"):
        make_engine(make_gti()).find("all")


@pytest.mark.parametrize("rowname_col", [None, "char"])
def test_page_html_is_the_tables_rows(rowname_col):
    gti = GTI(pl.DataFrame(DATA), rowname_col=rowname_col).fmt_number("num", decimals=1)
    engine = make_engine(gti)
    full = body_trs(_build(gti)._render_as_html())
    page = engine.page(page_query(sort=[{"column": "num", "descending": True}]))
    assert page["rows"] == [3, 0, 6]
    assert body_trs(f'<tbody class="gt_table_body">\n{page["html"]}</tbody>') == [
        full[row] for row in page["rows"]
    ]


@pytest.mark.parametrize("frame", FRAMES)
def test_page_html_has_the_rows_styles_and_footnotes(frame):
    # (The notes are numbered as they were added, one on a row that isn't on the page first)
    gti = (
        GTI(frame(DATA), rowname_col="char")
        .tab_options(footnotes_order="preserve_order")
        .tab_footnote("last row", locations=loc.body("num", rows=[6]))
        .tab_footnote("a stub", locations=loc.stub(rows=[1]))
        .tab_footnote("a column", locations=loc.column_labels("num"))
        .tab_footnote("two cells", locations=loc.body(["num", "fctr"], rows=[1]))
        .tab_footnote("last row", locations=loc.body("num", rows=[1]))
        .tab_style(style.fill("red"), locations=[loc.body(rows=[0, 1]), loc.stub(rows=[1])])
        .tab_style(style.text(weight="bold"), locations=loc.body("num"))
    )
    full = body_trs(_build(gti)._render_as_html())
    engine = make_engine(gti)
    for rows in ([0, 1], [1, 0], [6, 1], [3]):
        page = f'<tbody class="gt_table_body">\n{engine.page_html(rows)}</tbody>'
        assert body_trs(page) == [full[row] for row in rows]


@pytest.mark.parametrize("frame", FRAMES)
@pytest.mark.parametrize("sort", [None, "-num"])
def test_every_page_has_the_footers_footnote_marks(frame, sort: str | None):
    # (The footer is made once, with the first page, so a mark on any page has to be its note's)
    data = {"id": list(range(9)), "num": [float(i % 4) for i in range(9)]}
    notes = {8: "last", 5: "middle", 1: "early", 3: "early"}
    gti = (
        GTI(frame(data), rowname_col="id")
        .tab_footnote("a label", locations=loc.column_labels("num"))
        .i_pagination(page_size=3)
        .i_view(sort=sort)
    )
    for row, note in notes.items():
        gti = gti.tab_footnote(note, locations=loc.body("num", rows=[row]))
    engine = make_engine(gti)
    html, spec = engine.render()

    def mark(html: str) -> str:
        found = re.search(r'<span class="gt_footnote_marks"[^>]*>([^<]*)</span>', html)
        return "" if found is None else found.group(1)

    footer = {
        re.sub(r"<[^>]*>", "", tr).removeprefix(mark(tr)).strip(): mark(tr)
        for tr in re.findall(r'<tr class="gt_footnotes">.*?</tr>', html, re.DOTALL)
    }
    assert sorted(footer.values()) == ["1", "2", "3", "4"]

    def marks(html: str) -> list[str]:
        return [mark(tr) for tr in body_trs(html)]

    def expected(rows: list[int]) -> list[str]:
        return [footer[notes[row]] if row in notes else "" for row in rows]

    assert spec["remote"] is not None
    assert marks(html) == expected(spec["remote"]["rows"])
    sorts = [{"column": "num", "descending": False}]
    for query in (*({"start": start} for start in (0, 3, 6)), {"sort": sorts}):
        page = engine.page(page_query(**query))
        assert marks(f'<tbody class="gt_table_body">\n{page["html"]}</tbody>') == expected(
            page["rows"]
        )


def test_page_html_work_does_not_grow_with_the_table(monkeypatch):
    # (Only the page's styles and footnotes are looked through, and none of the stub's rows, even
    # for the first page with rows, of a table whose own view has none)
    given = []
    scans = []
    numbered = []
    make_rows = _kernel.create_body_rows_h
    components = Stub._get_stub_components
    mark_numbers = _kernel._get_footnote_mark_numbers

    def counted_rows(data, *args, **kwargs):
        given.append((len(data._styles), len(data._footnotes)))
        return make_rows(data, *args, **kwargs)

    def counted_components(self):
        scans.append(len(self.rows))
        return components(self)

    def counted_numbers(data):
        numbered.append(len(data._footnotes))
        return mark_numbers(data)

    engines = [
        make_engine(
            GTI(pl.DataFrame({"x": range(n), "y": range(n)}))
            .tab_style(style.fill("red"), locations=loc.body(["x", "y"]))
            .tab_footnote("A note", locations=loc.body("x"))
            .i_cols_filter("x")
            .i_view(filter=filter)
        )
        for n, filter in ((10, None), (200, None), (200, "x < 0"))
    ]
    monkeypatch.setattr(_kernel, "create_body_rows_h", counted_rows)
    monkeypatch.setattr(Stub, "_get_stub_components", counted_components)
    # (Wherever they're numbered from)
    monkeypatch.setattr(_kernel, "_get_footnote_mark_numbers", counted_numbers)
    monkeypatch.setattr(_utils_render_html, "_get_footnote_mark_numbers", counted_numbers)
    for engine in engines:
        engine.page_html([4, 2, 3])
    assert given[0] == given[1] == given[2]
    assert given[0][1] == 3
    assert scans == []
    assert numbered == []


def test_page_html_tints_missing_values():
    gti = make_gti().i_inspect()
    engine = make_engine(gti)
    trs = body_trs(
        f'<tbody class="gt_table_body">\n{engine.page(page_query(start=3))["html"]}</tbody>'
    )
    tinted = [[cell for cell in tr.split("\n") if "gt-i-missing" in cell] for tr in trs]
    assert [len(cells) for cells in tinted] == [1, 0, 1]
    assert 'headers="fctr"' in tinted[0][0] and 'headers="num"' in tinted[2][0]


@pytest.mark.parametrize("rowname_col", [None, "fctr"])
def test_page_html_tints_missing_values_beside_a_cell_of_html(rowname_col):
    # (A cell whose HTML has lines like the body's own rows and cells, which aren't taken for them)
    cell = '<table>\n  <tr>\n    <td class="inner">nested</td>\n  </tr>\n</table>'
    gti = (
        GTI(pl.DataFrame(DATA), rowname_col=rowname_col)
        .fmt(lambda _: cell, columns="char")
        .i_inspect()
    )
    html = make_engine(gti).page(page_query(start=2))["html"]
    tinted = [line for line in html.split("\n") if "gt-i-missing" in line]
    assert len(tinted) == 2 and 'class="inner"' in html
    assert re.search(r'headers="(stub-3 )?num"', tinted[0])
    assert ('id="stub-4"' if rowname_col else 'headers="fctr"') in tinted[1]


def test_render_gives_the_first_page_and_a_remote_spec():
    gti = make_gti().i_pagination(page_size=2).i_view(sort="-num").i_inspect()
    engine = make_engine(gti)
    html, spec = engine.render()
    assert spec["remote"] == {"count": 7, "rows": [3, 0]}
    assert spec["body"] == [3, 0]
    assert spec["nrows"] == 7
    assert spec["ranks"] == {column: [] for column in engine.spec["ranks"]}
    assert spec["pagination"]["enabled"]
    assert len(body_trs(html)) == 2
    # (Only the page's missing values, and a filter's first)
    missing = {c["id"]: c["missing"] for c in spec["columns"]}
    assert missing == {"char": [], "num": [], "fctr": [3]}
    fctr = next(f for f in spec["filters"] if f["column"] == "fctr")
    assert fctr["missing"] == [3]
    assert fctr["labels"] == ["one", "three", "two"]
    assert "labels" not in next(f for f in spec["filters"] if f["column"] == "num")
    # (The engine's own spec has every row's)
    assert len(engine.spec["ranks"]["num"]) == 7


def test_render_filters_the_first_page():
    gti = make_gti().i_pagination(page_size=2).i_view(filter='fctr in ("two")')
    _, spec = make_engine(gti).render()
    assert spec["remote"] == {"count": 2, "rows": [1, 4]}


def test_labels_are_the_cells_text():
    gti = make_gti().fmt(lambda x: f"<b>{str(x).upper()}</b>", columns="fctr")
    _, spec = make_engine(gti).render()
    fctr = next(f for f in spec["filters"] if f["column"] == "fctr")
    assert fctr["labels"] == ["ONE", "THREE", "TWO"]


@pytest.mark.parametrize("frame", FRAMES)
def test_facet_integers_survive_javascript(frame):
    # (The first is the double that JavaScript rounds the second to)
    ids = [1750000000000000000, 1750000000000000001, -(2**53) - 1, 1234]
    texts = [str(value) for value in ids]
    gti = GTI(frame({"id": ids, "text": texts})).i_cols_filter(["id", "text"], type="facet")
    engine = make_engine(gti)
    _, spec = engine.render()
    # (As JavaScript reads the spec: an integer as a double)
    filters = json.loads(json.dumps(spec["filters"]), parse_int=lambda text: int(float(text)))
    values = {f["column"]: f["values"] for f in filters}
    assert values["id"] == [texts[2], 1234, texts[0], texts[1]]

    for column, rows in [("id", [2, 3, 0, 1]), ("text", None)]:
        for rank, value in enumerate(values[column]):
            row = texts.index(value) if rows is None else rows[rank]
            query = {"and": [{"col": column, "op": "in", "value": [value]}]}
            assert engine.find({**QUERY, "filter": query}) == [row]
            assert view_rows(gti.i_view(filter=query)) == [row]

    # (An exact integer is found too, from a query or its text, and is an integer in code)
    for query in [
        {"and": [{"col": "id", "op": "in", "value": [ids[1]]}]},
        format_query({"and": [{"col": "id", "op": "in", "value": [ids[1]]}]}),
        f'id in ("{ids[1]}")',
    ]:
        assert engine.find({**QUERY, "filter": query}) == [1]
        code = query_code(gti.i_view(filter=query))
        assert texts[1] in code and f'"{texts[1]}"' not in code
    with pytest.raises(ValueError, match="isn't a value"):
        engine.find({**QUERY, "filter": f"text in ({ids[1]})"})


def test_dropped_features_are_warned_about():
    gti = (
        make_gti()
        .i_pagination(enabled=False)
        .i_export(["csv", "code"])
        .i_row_details("char")
        .i_cols_profile("num")
    )
    with pytest.warns(GTIEngineWarning, match="can't have every row on one page") as record:
        engine = KernelEngine(gti)
    message = str(record[0].message)
    assert "rows' details" in message and "profiles" in message and "'csv'" in message
    _, spec = engine.render()
    assert spec["export"]["formats"] == ["code"]
    assert spec["details"] == [] and spec["profiles"] == [] and spec["pagination"]["enabled"]


@pytest.mark.parametrize(
    "gti, reason",
    [
        (GTI(pl.DataFrame(DATA), groupname_col="fctr"), "row groups"),
        (
            GTI(pd.DataFrame(DATA), rowname_col="char").grand_summary_rows(
                fns={"Total": lambda df: df[["num"]].sum()}
            ),
            "summary rows",
        ),
    ],
)
def test_kernel_reasons(gti, reason):
    assert reason in kernel_reasons(_build(gti))


def test_kernel_reasons_none():
    assert kernel_reasons(_build(make_gti())) == []


@pytest.mark.parametrize("engine", ["gpu", None, 1])
def test_i_scale_checks_engine(engine):
    with pytest.raises(ValueError, match="`engine=`"):
        GTI(pl.DataFrame(DATA)).i_scale(engine)


def test_kernel_outside_a_widget_warns():
    with pytest.warns(GTIEngineWarning, match="only when it's shown as a widget"):
        make_gti().i_scale("kernel").as_raw_html()


def test_size_warning_suggests_kernel(monkeypatch: pytest.MonkeyPatch):
    # (Warned about at fewer rows than a table with its rows past its first page as data is)
    monkeypatch.setattr(_render, "MAX_DATA_ROWS", 3_000)
    big = {"n": list(range(4000))}
    with pytest.warns(GTISizeWarning, match="i_scale"):
        GTI(pl.DataFrame(big)).as_raw_html()
    # (Not for a table that can't keep its rows in Python, nor for GT's)
    grouped = {**big, "g": ["a", "b"] * 2000}
    for gt in (
        GTI(pl.DataFrame(grouped), groupname_col="g"),
        GT(pl.DataFrame(big)).opt_interactive(),
    ):
        with pytest.warns(GTISizeWarning) as record:
            gt.as_raw_html()
        assert all("i_scale" not in str(r.message) for r in record)


# -----
# The widget

anywidget = pytest.importorskip("anywidget")


def make_widget(gti: GTI):
    widget = gti.i_as_widget()
    sent: list = []
    widget.send = sent.append
    return widget, sent


def ask(widget, sent, **content):
    widget._on_msg(None, {"type": "ask", "id": "v:1", **content}, [])
    assert sent[-1]["id"] == "v:1" and sent[-1]["type"] == "answer"
    return sent[-1]


def test_widget_in_kernel_mode():
    widget, sent = make_widget(make_gti().i_scale("kernel").i_pagination(page_size=2))
    assert widget._kernel and widget._nrows == 7
    assert widget._engine is not None
    # (Its spec, for checking views, is every row's)
    assert len(widget._spec["ranks"]["num"]) == 7
    assert '"remote":{"count":7,"rows":[0,1]}' in widget._html

    answer = ask(widget, sent, kind="page", query=page_query(start=2, size=2))["answer"]
    assert answer["rows"] == [2, 3] and answer["count"] == 7 and answer["html"].count("<tr") == 2
    assert ask(widget, sent, kind="rows", query={**QUERY, "search": "two"})["answer"] == [1, 4]
    facet = ask(widget, sent, kind="facet", query=QUERY, column="fctr")["answer"]
    assert sum(count for _, count in facet) == 7


def test_widget_answers_errors():
    widget, sent = make_widget(make_gti().i_scale("kernel"))
    assert "no filter" in ask(widget, sent, kind="facet", query=QUERY, column="char2")["error"]
    assert "`start`" in ask(widget, sent, kind="page", query=page_query(start=-2))["error"]
    assert "no answer" in ask(widget, sent, kind="nope", query=QUERY)["error"]


def test_widget_in_browser_mode_ignores_asks():
    widget, sent = make_widget(make_gti())
    assert not widget._kernel and widget._engine is None
    widget._on_msg(None, {"type": "ask", "id": "v:1", "kind": "page", "query": QUERY}, [])
    assert sent == []


def test_widget_rows_are_pythons_at_once():
    widget, _ = make_widget(make_gti().i_scale("kernel"))
    widget.query = 'fctr in ("one")'
    widget.sort = "-char"
    assert widget.rows == [6, 2, 0]
    # (Even once shown, and with a search)
    widget.set_state({"_view": {**widget._current_view(), "search": "coco"}})
    assert widget.rows == [2]
    assert list(widget.view()["char"]) == ["coconut"]


def test_auto_is_kernel_for_many_rows():
    many = {"n": list(range(4000)), "t": ["x"] * 4000}
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        widget = GTI(pl.DataFrame(many)).i_as_widget()
        few = GTI(pl.DataFrame(DATA)).i_as_widget()
    assert widget._kernel and widget._nrows == 4000
    assert not few._kernel


def test_auto_with_row_groups_stays_in_the_browser(monkeypatch: pytest.MonkeyPatch):
    # (Warned about at fewer rows than a table with its rows past its first page as data is)
    monkeypatch.setattr(_render, "MAX_DATA_ROWS", 3_000)
    many = {"n": list(range(4000)), "g": ["a", "b"] * 2000}
    with pytest.warns(GTISizeWarning):
        widget = GTI(pl.DataFrame(many), groupname_col="g").i_as_widget()
    assert not widget._kernel


def test_kernel_with_row_groups_warns_and_stays_in_the_browser():
    gti = GTI(pl.DataFrame(DATA), groupname_col="fctr").i_scale("kernel")
    with pytest.warns(GTIEngineWarning, match="row groups") as record:
        widget = gti.i_as_widget()
    assert not widget._kernel
    assert record[0].filename == __file__


@pytest.mark.parametrize("groupname_col, kernel", [(None, True), ("fctr", False)])
def test_widget_formats_each_cell_once(groupname_col, kernel):
    # (Whether its rows can be kept in Python is known before it's built)
    calls = []
    gti = GTI(pl.DataFrame(DATA), groupname_col=groupname_col).fmt(
        lambda x: calls.append(x) or x.upper(), columns="char"
    )
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", GTIEngineWarning)
        widget = gti.i_scale("kernel").i_as_widget()
    assert widget._kernel is kernel and "APRICOT" in widget._html
    assert calls == DATA["char"]


def test_browser_widget_doesnt_warn_about_kernel():
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        widget = make_gti().i_scale("browser").i_as_widget()
    assert not widget._kernel
