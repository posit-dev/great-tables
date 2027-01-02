import functools
import math
import re
from datetime import date, datetime
from decimal import Decimal
from typing import Any

import pandas as pd
import polars as pl
import pyarrow as pa
import pytest
import great_tables.gt as gt_module
from great_tables import GT, style, loc, google_font, from_column, html, md
from great_tables._locations import LocBody
from great_tables._styles import CellStyleFill
from great_tables._tab_create_modify import tab_style
from polars import selectors as cs
from tests.utils import DataFrameConstructor, body_cells


@pytest.fixture
def gt():
    return GT(pd.DataFrame({"x": [1, 2], "y": [4, 5]}))


@pytest.fixture
def gt2():
    return GT(pl.DataFrame({"x": [1, 2], "y": [4, 5]}))


def test_tab_style(gt: GT):
    style = CellStyleFill(color="blue")
    new_gt = tab_style(gt, style, LocBody(["x"], [0]))

    assert len(gt._styles) == 0
    assert len(new_gt._styles) == 1

    assert len(new_gt._styles[0].styles) == 1
    assert new_gt._styles[0].styles[0] is style


def test_tab_style_multiple_columns(gt: GT):
    style = CellStyleFill(color="blue")
    new_gt = tab_style(gt, style, LocBody(["x", "y"], [0]))

    assert len(new_gt._styles) == 2

    assert len(new_gt._styles[0].styles) == 1
    assert new_gt._styles[0].styles[0] is style


def test_tab_style_google_font(gt: GT):
    new_gt = tab_style(
        gt,
        style=style.text(font=google_font(name="IBM Plex Mono")),
        locations=loc.body(columns="x"),
    )

    rendered_html = new_gt.as_raw_html()

    assert (
        "@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono&display=swap');"
        in rendered_html
    )
    assert "font-family: IBM Plex Mono;" in rendered_html


def test_tab_style_font_local(gt: GT):
    new_gt = tab_style(
        gt,
        style=style.text(font="Courier"),
        locations=loc.body(columns="x"),
    )

    rendered_html = new_gt.as_raw_html()

    assert (
        '<td style="font-family: Courier;" headers="x" class="gt_row gt_right">1</td>'
        in rendered_html
    )


def test_tab_style_font_list_with_google_font(gt: GT):
    # A Google Font in a list of fonts brings its import, as one given alone does
    new_gt = tab_style(
        gt,
        style=style.text(font=[google_font(name="IBM Plex Mono"), "monospace"]),
        locations=loc.body(columns="x"),
    )

    rendered_html = new_gt.as_raw_html()

    assert "family=IBM+Plex+Mono&display=swap" in rendered_html
    assert "font-family: 'IBM Plex Mono', monospace;" in rendered_html


def test_tab_style_google_font_style_reused(gt: GT):
    # A style with a Google Font, used again in another table, still brings the font's import
    text_style = style.text(font=google_font(name="Lato"))
    gt_1 = tab_style(gt, style=text_style, locations=loc.body(columns="x"))
    gt_2 = tab_style(gt, style=text_style, locations=loc.body(columns="y"))

    assert "family=Lato&display=swap" in gt_1.as_raw_html()
    assert "family=Lato&display=swap" in gt_2.as_raw_html()
    assert text_style.font == google_font(name="Lato")


def test_tab_style_font_from_column(frame_constructor: DataFrameConstructor):
    tbl = frame_constructor({"x": [1, 2], "font": ["Helvetica", "Courier"]})

    gt_tbl = GT(tbl).tab_style(
        style=style.text(font=from_column(column="font")), locations=loc.body(columns="x")
    )

    rendered_html = gt_tbl.as_raw_html()

    assert re.findall(r'<td style="([^"]*)" headers="x"', rendered_html) == [
        "font-family: Helvetica;",
        "font-family: Courier;",
    ]


def test_tab_style_loc_body_mask(gt2: GT):
    style = CellStyleFill(color="blue")
    new_gt = tab_style(gt2, style, LocBody(mask=cs.numeric().gt(1.5)))

    assert len(gt2._styles) == 0
    assert len(new_gt._styles) == 3

    xy_0y, xy_1x, xy_1y = new_gt._styles

    assert xy_0y.styles[0] is style
    assert xy_1x.styles[0] is style
    assert xy_1y.styles[0] is style

    assert xy_0y.rownum == 0
    assert xy_0y.colname == "y"

    assert xy_1x.rownum == 1
    assert xy_1x.colname == "x"

    assert xy_1y.rownum == 1
    assert xy_1y.colname == "y"


def test_tab_style_loc_body_raises(gt2: GT):
    style = CellStyleFill(color="blue")
    mask = cs.numeric().gt(1.5)
    err_msg = "Cannot specify the `mask` argument along with `columns` or `rows` in `loc.body()`."

    with pytest.raises(ValueError) as exc_info:
        tab_style(gt2, style, LocBody(columns=["x"], mask=mask))
    assert err_msg in exc_info.value.args[0]

    with pytest.raises(ValueError) as exc_info:
        tab_style(gt2, style, LocBody(rows=[0], mask=mask))

    assert err_msg in exc_info.value.args[0]


def test_tab_style_loc_body_mask_not_an_expression_raises(gt2: GT):
    style = CellStyleFill(color="blue")
    mask = "fake expression"
    err_msg = "Only Polars or Narwhals expressions can be passed to the `mask` argument."

    with pytest.raises(ValueError) as exc_info:
        tab_style(gt2, style, LocBody(mask=mask))
    assert err_msg in exc_info.value.args[0]


def test_tab_style_loc_body_mask_columns_not_inside_raises(gt2: GT):
    style = CellStyleFill(color="blue")
    mask = pl.len()
    err_msg = (
        "The `mask` expression produces extra columns, with names not in the original DataFrame."
    )

    with pytest.raises(ValueError) as exc_info:
        tab_style(gt2, style, LocBody(mask=mask))
    assert err_msg in exc_info.value.args[0]


def test_tab_style_loc_body_mask_rows_not_equal_raises(gt2: GT):
    style = CellStyleFill(color="blue")
    mask = pl.len().alias("x")
    err_msg = "The DataFrame length after applying `mask` differs from the original."

    with pytest.raises(ValueError) as exc_info:
        tab_style(gt2, style, LocBody(mask=mask))
    assert err_msg in exc_info.value.args[0]


# =============================================================================
# text_transform tests
# =============================================================================


# =============================================================================
# tab_style_body tests
# =============================================================================


def test_tab_style_body_values(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"x": [1, 2, 3], "y": [4, 5, 6]})
    new_gt = GT(df).tab_style_body(style=style.fill(color="orange"), values=[2, 5])
    assert len(new_gt._styles) == 2
    styled_cells = {(s.colname, s.rownum) for s in new_gt._styles}
    assert styled_cells == {("x", 1), ("y", 1)}


@pytest.mark.parametrize(
    "to_frame",
    [
        pytest.param(lambda d: pd.DataFrame(d, dtype="float32"), id="pandas"),
        pytest.param(lambda d: pd.DataFrame(d, dtype="Float32"), id="pandas-nullable"),
        pytest.param(lambda d: pd.DataFrame(d, dtype="float32[pyarrow]"), id="pandas-pyarrow"),
        pytest.param(lambda d: pl.DataFrame(d, schema={"x": pl.Float32}), id="polars"),
        pytest.param(lambda d: pa.table({"x": pa.array(d["x"], pa.float32())}), id="pyarrow"),
    ],
)
@pytest.mark.parametrize(
    "values",
    [
        [0.1, -99.9],
        # (the numbers that the column holds, as read from it)
        [0.10000000149011612, -99.9000015258789],
    ],
)
def test_tab_style_body_values_float32(to_frame: Any, values: list[float]):
    df = to_frame({"x": [0.1, -99.9, 2.5, None]})
    new_gt = GT(df).tab_style_body(style=style.fill(color="orange"), values=values)

    assert {(s.colname, s.rownum) for s in new_gt._styles} == {("x", 0), ("x", 1)}


def test_tab_style_body_values_float32_keeps_float64_columns():
    # 0.10000000149011612 is what a `float32` holds for 0.1, but a `float64` shows it as it is
    df = pl.DataFrame(
        {"f32": [0.1], "f64": [0.10000000149011612]}, schema_overrides={"f32": pl.Float32}
    )
    new_gt = GT(df).tab_style_body(style=style.fill(color="orange"), values=0.1)

    assert {(s.colname, s.rownum) for s in new_gt._styles} == {("f32", 0)}


@pytest.mark.parametrize("value", [1.1, Decimal("1.1")])
def test_tab_style_body_values_decimals_and_floats(
    frame_constructor: DataFrameConstructor, value: float | Decimal
):
    df = frame_constructor({"x": [Decimal("1.10"), Decimal("1.11")], "y": [2.2, 1.1]})
    new_gt = GT(df).tab_style_body(style=style.fill(color="orange"), values=[value])
    styled_cells = {(s.colname, s.rownum) for s in new_gt._styles}
    assert styled_cells == {("x", 0), ("y", 1)}


@pytest.mark.parametrize("value", [date(1900, 1, 1), datetime(1900, 1, 1)])
def test_tab_style_body_values_dates_and_datetimes(
    frame_constructor: DataFrameConstructor, value: date
):
    df = frame_constructor(
        {
            "x": [datetime(1900, 1, 1), datetime(1900, 1, 1, 12), None],
            "y": [date(2027, 1, 1), date(1900, 1, 1), None],
        }
    )
    new_gt = GT(df).tab_style_body(style=style.fill(color="orange"), values=[value])
    styled_cells = {(s.colname, s.rownum) for s in new_gt._styles}
    assert styled_cells == {("x", 0), ("y", 1)}


def test_tab_style_body_values_booleans(frame_constructor: DataFrameConstructor):
    # `True == 1` in Python, but only the listed kind of value is styled
    gt = GT(frame_constructor({"b": [True, False], "n": [1, 0]}))
    for values, expected in [([1], {("n", 0)}), ([True], {("b", 0)})]:
        new_gt = gt.tab_style_body(style=style.fill(color="orange"), values=values)
        assert {(s.colname, s.rownum) for s in new_gt._styles} == expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [("apple", ("name", 0)), ("", ("name", 3)), (20, ("n", 1))],
)
def test_tab_style_body_values_single_value(
    frame_constructor: DataFrameConstructor, value: Any, expected: tuple[str, int]
):
    # As in `sub_values()`, a value can be given by itself: a string isn't read letter by letter
    gt = GT(frame_constructor({"name": ["apple", "a", "p", ""], "n": [10, 20, 30, 40]}))
    new_gt = gt.tab_style_body(style=style.fill(color="orange"), values=value)
    assert [(s.colname, s.rownum) for s in new_gt._styles] == [expected]


def test_tab_style_body_pattern(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"name": ["alice", "bob", "anna"], "score": [1, 2, 3]})
    new_gt = GT(df).tab_style_body(style=style.fill(color="green"), pattern="^a")
    styled_cells = {(s.colname, s.rownum) for s in new_gt._styles}
    assert styled_cells == {("name", 0), ("name", 2)}


def test_tab_style_body_fn(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"x": [10, 20, 30], "y": [40, 50, 60]})
    new_gt = GT(df).tab_style_body(
        style=style.fill(color="pink"),
        fn=lambda val: val >= 30,
    )
    styled_cells = {(s.colname, s.rownum) for s in new_gt._styles}
    assert styled_cells == {("x", 2), ("y", 0), ("y", 1), ("y", 2)}


def test_tab_style_body_fn_precedence_over_values():
    df = pd.DataFrame({"x": [1, 2, 3]})
    new_gt = GT(df).tab_style_body(
        style=style.fill(color="red"),
        values=[1],
        fn=lambda val: val == 3,
    )
    styled_cells = {(s.colname, s.rownum) for s in new_gt._styles}
    assert ("x", 2) in styled_cells  # fn matched 3
    assert ("x", 0) not in styled_cells  # values=[1] ignored


def test_tab_style_body_pattern_precedence_over_values():
    df = pd.DataFrame({"x": ["apple", "banana", "avocado"]})
    new_gt = GT(df).tab_style_body(
        style=style.fill(color="red"),
        values=["banana"],
        pattern="^a",
    )
    styled_cells = {(s.colname, s.rownum) for s in new_gt._styles}
    assert ("x", 0) in styled_cells  # apple matches ^a
    assert ("x", 2) in styled_cells  # avocado matches ^a
    assert ("x", 1) not in styled_cells  # banana doesn't match ^a


def test_tab_style_body_columns_filter():
    df = pd.DataFrame({"x": [1, 2], "y": [1, 2]})
    new_gt = GT(df).tab_style_body(style=style.fill(color="blue"), values=[1], columns="x")
    styled_cells = {(s.colname, s.rownum) for s in new_gt._styles}
    assert ("x", 0) in styled_cells
    assert ("y", 0) not in styled_cells  # y column excluded


def test_tab_style_body_rows_filter():
    df = pd.DataFrame({"x": [1, 1, 1]})
    new_gt = GT(df).tab_style_body(style=style.fill(color="blue"), values=[1], rows=[0, 2])
    styled_cells = {(s.colname, s.rownum) for s in new_gt._styles}
    assert ("x", 0) in styled_cells
    assert ("x", 2) in styled_cells
    assert ("x", 1) not in styled_cells  # row 1 excluded


def test_tab_style_body_targets_row():
    df = pd.DataFrame({"x": [1, 2], "y": [3, 4]})
    new_gt = GT(df).tab_style_body(style=style.fill(color="blue"), values=[1], targets="row")
    styled_cells = {(s.colname, s.rownum) for s in new_gt._styles}
    assert ("x", 0) in styled_cells
    assert ("y", 0) in styled_cells  # entire row 0 styled
    assert ("x", 1) not in styled_cells
    assert ("y", 1) not in styled_cells


def test_tab_style_body_targets_column():
    df = pd.DataFrame({"x": [1, 2], "y": [3, 4]})
    new_gt = GT(df).tab_style_body(style=style.fill(color="blue"), values=[1], targets="column")
    styled_cells = {(s.colname, s.rownum) for s in new_gt._styles}
    assert ("x", 0) in styled_cells
    assert ("x", 1) in styled_cells  # entire column x styled
    assert ("y", 0) not in styled_cells
    assert ("y", 1) not in styled_cells


def test_tab_style_body_targets_combined():
    df = pd.DataFrame({"x": [1, 2], "y": [3, 4]})
    new_gt = GT(df).tab_style_body(
        style=style.fill(color="blue"), values=[1], targets=["row", "column"]
    )
    styled_cells = {(s.colname, s.rownum) for s in new_gt._styles}
    # row 0 and column x should all be styled
    assert ("x", 0) in styled_cells
    assert ("y", 0) in styled_cells  # row expansion
    assert ("x", 1) in styled_cells  # column expansion


def test_tab_style_body_extents_stub():
    from great_tables import exibble

    new_gt = GT(exibble, rowname_col="row", groupname_col="group").tab_style_body(
        style=style.fill(color="coral"),
        values=[49.95],
        targets="row",
        extents=["body", "stub"],
    )
    html = new_gt.as_raw_html()
    assert "coral" in html


def test_tab_style_body_no_match():
    df = pd.DataFrame({"x": [1, 2, 3]})
    gt_obj = GT(df)
    new_gt = gt_obj.tab_style_body(style=style.fill(color="red"), values=[999])
    assert len(new_gt._styles) == 0


def test_tab_style_body_no_matching_arg_raises():
    df = pd.DataFrame({"x": [1]})
    with pytest.raises(ValueError, match="At least one of"):
        GT(df).tab_style_body(style=style.fill(color="red"))


def test_tab_style_body_fn_exception_skips():
    df = pd.DataFrame({"x": [1, "text", 3]})
    new_gt = GT(df).tab_style_body(
        style=style.fill(color="blue"),
        fn=lambda val: val > 2,
    )
    styled_cells = {(s.colname, s.rownum) for s in new_gt._styles}
    assert ("x", 2) in styled_cells  # 3 > 2
    assert ("x", 1) not in styled_cells  # "text" > 2 raises, skipped


def test_tab_style_body_pattern_skips_missing(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"x": [None, "hello", None]})
    # "." matches any text, so a missing value stays unstyled only if it is skipped
    new_gt = GT(df).tab_style_body(style=style.fill(color="blue"), pattern=".")
    styled_cells = {(s.colname, s.rownum) for s in new_gt._styles}
    assert styled_cells == {("x", 1)}


def test_tab_style_body_multiple_styles():
    df = pd.DataFrame({"x": [1, 2]})
    new_gt = GT(df).tab_style_body(
        style=[style.fill(color="red"), style.text(color="white")],
        values=[1],
    )
    assert len(new_gt._styles) == 1
    assert len(new_gt._styles[0].styles) == 2


def test_tab_style_body_renders_html():
    df = pd.DataFrame({"x": [1, 2, 3], "y": [4, 5, 6]})
    html = GT(df).tab_style_body(style=style.fill(color="orange"), values=[2]).as_raw_html()
    assert "orange" in html


def test_tab_style_body_fn_gets_missing_as_none(frame_constructor: DataFrameConstructor):
    # whole floats would become ints on the nullable and pyarrow-backed pandas constructors
    dates = [datetime(2024, 1, 1), None, datetime(2024, 1, 3)]
    df = frame_constructor({"x": [1.5, None, 3.5], "y": ["a", None, "c"], "d": dates})
    new_gt = GT(df).tab_style_body(style=style.fill(color="red"), fn=lambda x: x is None)
    styled_cells = {(s.colname, s.rownum) for s in new_gt._styles}
    # each backend's missing value (NaN, NaT, `pd.NA` or None) reaches `fn` as None
    assert styled_cells == {("x", 1), ("y", 1), ("d", 1)}


def test_tab_style_body_values_none_matches_missing(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"x": [1.5, None, 3.5]})
    new_gt = GT(df).tab_style_body(style=style.fill(color="red"), values=[None])
    styled_cells = {(s.colname, s.rownum) for s in new_gt._styles}
    assert styled_cells == {("x", 1)}


@pytest.mark.parametrize("missing", [pd.NA, pd.NaT, math.nan])
def test_tab_style_body_values_pandas_na_matches_missing(
    pandas_frame_constructor: DataFrameConstructor, missing: Any
):
    df = pandas_frame_constructor({"x": [1.5, None], "d": [datetime(2024, 1, 1), None]})
    new_gt = GT(df).tab_style_body(style=style.fill(color="red"), values=[missing])
    styled_cells = {(s.colname, s.rownum) for s in new_gt._styles}
    assert styled_cells == {("x", 1), ("d", 1)}


def test_tab_style_body_pyarrow_map_and_uint64_cells():
    # `is_na()` mustn't round-trip these cells through `pa.array()`, which rejects them
    tbl = pa.table(
        {
            "x": pa.array([1, 2**64 - 1], type=pa.uint64()),
            "tags": pa.array([[("a", 1)], [("b", 2)]], type=pa.map_(pa.string(), pa.int64())),
        }
    )
    new_gt = GT(tbl).tab_style_body(style=style.fill(color="red"), values=[1])
    styled_cells = {(s.colname, s.rownum) for s in new_gt._styles}
    assert styled_cells == {("x", 0)}


def test_tab_style_body_reads_each_column_once(
    monkeypatch: pytest.MonkeyPatch, frame_constructor: DataFrameConstructor
):
    # Looking up each cell in the table by itself made this up to 5x slower
    from great_tables import _tbl_data

    reads: list[tuple[str, list[int]]] = []

    # (`wraps()` keeps the attributes of `singledispatch`, which a Narwhals frame's lookup uses)
    @functools.wraps(_tbl_data._get_cells)
    def counted(data: Any, column: str, rows: list[int]) -> Any:
        if data is gt._tbl_data:
            reads.append((column, list(rows)))
        return get_cells(data, column, rows)

    get_cells = _tbl_data._get_cells
    monkeypatch.setattr(_tbl_data, "_get_cells", counted)

    gt = GT(frame_constructor({"x": [1, 2, 3], "y": [3, 1, 3]}))
    new_gt = gt.tab_style_body(style=style.fill("red"), values=[3], rows=[0, 2])

    assert reads == [("x", [0, 2]), ("y", [0, 2])]
    assert {(s.colname, s.rownum) for s in new_gt._styles} == {("x", 2), ("y", 0), ("y", 2)}


def test_tab_style_body_fn_skips_missing(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"x": [10.5, None, 30.5]})
    new_gt = GT(df).tab_style_body(style=style.fill(color="pink"), fn=lambda val: val >= 20)
    styled_cells = {(s.colname, s.rownum) for s in new_gt._styles}
    # `None >= 20` raises inside the matcher, so the missing cell is skipped
    assert styled_cells == {("x", 2)}


# =============================================================================
# text_transform tests
# =============================================================================


def test_text_transform_basic(gt: GT):
    new_gt = gt.text_transform(locations=loc.body(columns="x"), fn=lambda x: f"[{x}]")
    html = new_gt.as_raw_html()
    assert "[1]" in html
    assert "[2]" in html


def test_text_transform_formatted_cells():
    df = pd.DataFrame({"val": [1.234, 5.678]})
    html = (
        GT(df)
        .fmt_number(columns="val", decimals=1)
        .text_transform(locations=loc.body(columns="val"), fn=lambda x: f"({x})")
        .as_raw_html()
    )
    assert "(1.2)" in html
    assert "(5.7)" in html


def test_text_transform_row_selection():
    df = pd.DataFrame({"name": ["alice", "bob", "charlie"]})
    html = (
        GT(df)
        .text_transform(locations=loc.body(columns="name", rows=[0, 2]), fn=str.upper)
        .as_raw_html()
    )
    assert "ALICE" in html
    assert "bob" in html
    assert "CHARLIE" in html


def test_text_transform_multiple_locations():
    df = pd.DataFrame({"a": [1, 2], "b": [3, 4]})
    html = (
        GT(df)
        .text_transform(
            locations=[loc.body(columns="a"), loc.body(columns="b")],
            fn=lambda x: f"*{x}*",
        )
        .as_raw_html()
    )
    assert "*1*" in html
    assert "*2*" in html
    assert "*3*" in html
    assert "*4*" in html


def test_text_transform_column_labels():
    labels = {"b": md("**B** x"), "c": html("C<br>x"), "d": "D ({{m^2}}) x"}
    gt = GT(pl.DataFrame({"a x": [1], "b": [2], "c": [3], "d": [4]})).cols_label(labels)
    new_gt = gt.text_transform(locations=loc.column_labels(), fn=lambda x: x.replace("x", "y"))

    # Labels made with `md()`, `html()`, or units notation are left as they are
    expected = gt.cols_label({"a x": "a y"}).with_id("t")
    assert new_gt.with_id("t").as_raw_html() == expected.as_raw_html()
    assert new_gt.as_latex() == expected.as_latex()
    assert new_gt.as_markdown() == expected.as_markdown()


def test_text_transform_polars():
    df = pl.DataFrame({"x": ["hello", "world"]})
    html = GT(df).text_transform(locations=loc.body(columns="x"), fn=str.upper).as_raw_html()
    assert "HELLO" in html
    assert "WORLD" in html


def test_text_transform_skips_na(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"x": [1.5, None, 3.5]})
    gt = GT(df).text_transform(locations=loc.body(columns="x"), fn=lambda x: f"[{x}]")
    assert body_cells(gt) == ["[1.5]", "None", "[3.5]"]


def test_text_transform_chaining():
    df = pd.DataFrame({"x": ["hello"]})
    html = (
        GT(df)
        .text_transform(locations=loc.body(columns="x"), fn=str.upper)
        .text_transform(locations=loc.body(columns="x"), fn=lambda x: f"({x})")
        .as_raw_html()
    )
    assert "(HELLO)" in html


def test_text_transform_latex():
    df = pd.DataFrame({"x": [1, 2]})
    latex = (
        GT(df)
        .fmt_number(columns="x", decimals=0)
        .text_transform(locations=loc.body(columns="x"), fn=lambda x: f"[{x}]")
        .as_latex()
    )
    assert "[1]" in latex
    assert "[2]" in latex


def test_text_transform_loc_stub():
    from great_tables import exibble

    html = (
        GT(exibble[["num", "char", "row"]].head(3), rowname_col="row")
        .text_transform(locations=loc.stub(), fn=str.upper)
        .as_raw_html()
    )
    assert "ROW_1" in html
    assert "ROW_2" in html
    assert "ROW_3" in html


def test_text_transform_loc_stub_with_rows():
    from great_tables import exibble

    html = (
        GT(exibble[["num", "char", "row"]].head(3), rowname_col="row")
        .text_transform(locations=loc.stub(rows=[0]), fn=str.upper)
        .as_raw_html()
    )
    assert "ROW_1" in html
    assert "row_2" in html


def test_text_transform_loc_stub_sets_whole_columns(
    monkeypatch, frame_constructor: DataFrameConstructor
):
    """Rendering time shouldn't grow with the square of the number of stub cells."""
    set_cells = gt_module._set_cells
    calls = []

    def spy(data, column, values):
        calls.append((column, values))
        return set_cells(data, column, values)

    monkeypatch.setattr(gt_module, "_set_cells", spy)
    df = frame_constructor({"g": ["a", "b", "c"], "row": ["r1", "r2", "r3"], "x": [1, 2, 3]})
    # Cells are transformed row by row, and the second transform reads what the first one set
    seen = []
    html = (
        GT(df, rowname_col=["g", "row"])
        .text_transform(loc.stub(), lambda x: seen.append(x) or f"{x}-{len(seen)}")
        .text_transform(loc.stub(rows=[0, 2, 2], columns="row"), str.upper)
        .as_raw_html()
    )

    assert seen == ["a", "r1", "b", "r2", "c", "r3"]
    assert calls == [
        ("g", {0: "a-1", 1: "b-3", 2: "c-5"}),
        ("row", {0: "r1-2", 1: "r2-4", 2: "r3-6"}),
        ("row", {0: "R1-2", 2: "R3-6"}),
    ]
    assert re.findall(r">(\w+-\d)</th>", html) == ["a-1", "R1-2", "b-3", "r2-4", "c-5", "R3-6"]


def test_text_transform_loc_column_labels():
    df = pd.DataFrame({"first_name": ["Alice"], "score": [95]})
    html = GT(df).text_transform(locations=loc.column_labels(), fn=str.upper).as_raw_html()
    assert "FIRST_NAME" in html
    assert "SCORE" in html


def test_text_transform_loc_column_labels_specific():
    df = pd.DataFrame({"name": ["Alice"], "score": [95]})
    html = (
        GT(df)
        .text_transform(locations=loc.column_labels(columns="name"), fn=str.upper)
        .as_raw_html()
    )
    assert "NAME" in html
    assert "score" in html


def test_text_transform_loc_row_groups():
    from great_tables import exibble

    html = (
        GT(
            exibble[["num", "char", "row", "group"]].head(6),
            rowname_col="row",
            groupname_col="group",
        )
        .text_transform(locations=loc.row_groups(), fn=str.upper)
        .as_raw_html()
    )
    assert "GRP_A" in html
    assert "GRP_B" in html


def _group_headings(gt: GT) -> list[str]:
    pattern = r'<th class="(?:gt_group_heading|[^"]*gt_stub_row_group)"[^>]*>(.*?)</th>'
    return re.findall(pattern, gt.as_raw_html())


@pytest.mark.parametrize("as_column", [False, True])
@pytest.mark.parametrize(
    "df",
    [
        pytest.param(
            pd.DataFrame({"g": pd.Series(["apple", missing], dtype=dtype), "x": [1, 2]}), id=id
        )
        for id, missing, dtype in [
            ("pandas-None", None, "object"),
            ("pandas-nan", math.nan, "object"),
            ("pandas-NA", pd.NA, "object"),
            ("pandas-NaT", pd.NaT, "object"),
            ("pandas-categorical", None, "category"),
        ]
    ]
    + [
        pytest.param(pl.DataFrame({"g": ["apple", None], "x": [1, 2]}), id="polars"),
        pytest.param(pa.table({"g": ["apple", None], "x": [1, 2]}), id="pyarrow"),
    ],
)
def test_text_transforms_skip_missing_row_group(df: Any, as_column: bool):
    gt = GT(df, groupname_col="g").tab_options(row_group_as_column=as_column)
    where = loc.row_groups()

    if as_column:
        latex_rows = ["\nAPPLE & 1 \\\\", "\n & 2 \\\\"]
        markdown_rows = ["| APPLE |   1 |", "|       |   2 |"]
    else:
        latex_rows = ["\\multicolumn{1}{l}{APPLE} \\\\", "\\multicolumn{1}{l}{} \\\\"]
        markdown_rows = ["| **APPLE** |", "|         1 |", "|           |", "|         2 |"]

    for transformed in (
        gt.text_replace("apple", "APPLE", locations=where),
        gt.text_case_match(("apple", "APPLE"), locations=where),
        gt.text_transform(locations=where, fn=str.upper),
    ):
        assert _group_headings(transformed) == ["APPLE", ""]
        latex = transformed.as_latex()
        assert [latex.count(row) for row in latex_rows] == [1, 1]
        # (The first two lines are the column labels and the alignment row)
        assert transformed.as_markdown().splitlines()[2:] == markdown_rows


@pytest.mark.parametrize("make_df", [pd.DataFrame, pl.DataFrame, pa.table])
def test_text_transform_row_group_with_sub_missing(make_df: DataFrameConstructor):
    gt = (
        GT(make_df({"g": ["apple", None], "x": [1, 2]}), groupname_col="g")
        .sub_missing(columns="g", missing_text="absent")
        .text_transform(locations=loc.row_groups(), fn=str.upper)
    )
    assert _group_headings(gt) == ["APPLE", "ABSENT"]


@pytest.mark.parametrize("make_df", [pl.DataFrame, pa.table])
def test_text_transform_row_group_visible_nan(make_df: DataFrameConstructor):
    # Polars and PyArrow show a NaN group as a "NaN" heading, so it isn't a missing one
    gt = GT(make_df({"g": [1.5, math.nan], "x": [1, 2]}), groupname_col="g")
    assert _group_headings(gt) == ["1.5", "NaN"]

    transformed = gt.text_transform(locations=loc.row_groups(), fn=lambda x: f"[{x}]")
    assert _group_headings(transformed) == ["[1.5]", "[NaN]"]


# =============================================================================
# text_replace tests
# =============================================================================


def test_text_replace_basic():
    df = pd.DataFrame({"x": ["hello_world", "foo_bar"]})
    html = (
        GT(df)
        .text_replace(pattern="_", replacement=" ", locations=loc.body(columns="x"))
        .as_raw_html()
    )
    assert "hello world" in html
    assert "foo bar" in html


def test_text_replace_regex():
    df = pd.DataFrame({"x": ["item (detail)", "thing (info)"]})
    html = (
        GT(df)
        .text_replace(
            pattern=r"\((.+?)\)",
            replacement=r"[\1]",
            locations=loc.body(columns="x"),
        )
        .as_raw_html()
    )
    assert "[detail]" in html
    assert "[info]" in html


def test_text_replace_default_location():
    df = pd.DataFrame({"x": ["aaa", "bbb"]})
    html = GT(df).text_replace(pattern="a", replacement="z").as_raw_html()
    assert "zzz" in html


def test_text_replace_stub():
    from great_tables import exibble

    html = (
        GT(exibble[["num", "char", "row"]].head(3), rowname_col="row")
        .text_replace(pattern="_", replacement=" ", locations=loc.stub())
        .as_raw_html()
    )
    assert "row 1" in html
    assert "row 2" in html


# =============================================================================
# text_case_match tests
# =============================================================================


def test_text_case_match_all():
    from great_tables import exibble

    html = (
        GT(exibble[["char"]].head(4))
        .text_case_match(
            ("apricot", "APRICOT"),
            (["banana", "coconut"], "tropical"),
            default="other",
            locations=loc.body(columns="char"),
        )
        .as_raw_html()
    )
    assert "APRICOT" in html
    assert "tropical" in html
    assert "other" in html


def test_text_case_match_no_default():
    df = pd.DataFrame({"x": ["cat", "dog", "bird"]})
    html = (
        GT(df)
        .text_case_match(
            ("cat", "CAT"),
            locations=loc.body(columns="x"),
        )
        .as_raw_html()
    )
    assert "CAT" in html
    assert "dog" in html  # unchanged
    assert "bird" in html  # unchanged


def test_text_case_match_partial():
    from great_tables import exibble

    html = (
        GT(exibble[["char"]].head(4))
        .text_case_match(
            ("an", "@"),
            replace="partial",
            locations=loc.body(columns="char"),
        )
        .as_raw_html()
    )
    # banana -> b@@a (two "an" replacements)
    assert "b@@a" in html


def test_text_case_match_default_location():
    df = pd.DataFrame({"x": ["yes", "no"]})
    html = GT(df).text_case_match(("yes", "YES")).as_raw_html()
    assert "YES" in html
    assert "no" in html


# =============================================================================
# text_case_when tests
# =============================================================================


def test_text_case_when_basic():
    df = pd.DataFrame({"score": [95, 72, 88, 61]})
    html = (
        GT(df)
        .fmt_number(columns="score", decimals=0)
        .text_case_when(
            (lambda x: int(x) >= 90, "A"),
            (lambda x: int(x) >= 80, "B"),
            (lambda x: int(x) >= 70, "C"),
            default="F",
            locations=loc.body(columns="score"),
        )
        .as_raw_html()
    )
    assert ">A<" in html
    assert ">B<" in html
    assert ">C<" in html
    assert ">F<" in html


def test_text_case_when_no_default():
    df = pd.DataFrame({"x": ["apple", "banana", "cherry"]})
    html = (
        GT(df)
        .text_case_when(
            (lambda x: x.startswith("a"), "MATCHED"),
            locations=loc.body(columns="x"),
        )
        .as_raw_html()
    )
    assert "MATCHED" in html
    assert "banana" in html  # unchanged
    assert "cherry" in html  # unchanged


def test_text_case_when_default_location():
    df = pd.DataFrame({"x": ["yes", "no"]})
    html = GT(df).text_case_when((lambda x: x == "yes", "YES"), default="NO").as_raw_html()
    assert "YES" in html
    assert "NO" in html


def test_text_case_when_first_match_wins():
    df = pd.DataFrame({"x": ["hello"]})
    html = (
        GT(df)
        .text_case_when(
            (lambda x: len(x) > 3, "FIRST"),
            (lambda x: len(x) > 2, "SECOND"),
            locations=loc.body(columns="x"),
        )
        .as_raw_html()
    )
    assert "FIRST" in html
    assert "SECOND" not in html


def test_text_case_match_with_default_no_match():
    # `return default` when no match is found but default is set
    df = pd.DataFrame({"x": ["cat", "dog"]})
    # A fixed id, since a random one can contain "cat" or "dog"
    html = (
        GT(df, id="test")
        .text_case_match(
            ("bird", "BIRD"),
            default="OTHER",
            locations=loc.body(columns="x"),
        )
        .as_raw_html()
    )

    assert "OTHER" in html
    assert "cat" not in html
    assert "dog" not in html


def test_tab_style_body_sparse_chunked_pyarrow(monkeypatch: pytest.MonkeyPatch):
    import pyarrow as pa
    from great_tables import _tbl_data

    orig_accumulate = _tbl_data.accumulate
    acc_calls = 0

    def counted_accumulate(*args: Any, **kwargs: Any):
        nonlocal acc_calls
        acc_calls += 1
        return orig_accumulate(*args, **kwargs)

    monkeypatch.setattr(_tbl_data, "accumulate", counted_accumulate)

    tbl = pa.table({"x": pa.chunked_array([[i] for i in range(100)])})
    gt_sparse = GT(tbl).tab_style_body(style.fill("red"), rows=[0, 1, 2, 3, 4], values=[0, 4])
    assert len(gt_sparse._styles) == 2
    assert acc_calls == 0

    gt_full = GT(tbl).tab_style_body(style.fill("red"), values=[0, 99])
    assert len(gt_full._styles) == 2
    assert acc_calls == 1
