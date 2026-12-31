import re

import pandas as pd
import polars as pl
import polars.selectors as cs
import pytest
from dataclasses import asdict
from great_tables import GT, exibble, html, loc, md, style
from great_tables._gridwell import build_ir
from great_tables._gt_data import Boxhead, ColInfo, ColInfoTypeEnum, SpannerInfo, Spanners
from great_tables._helpers import UnitStr
from great_tables._spanners import (
    _validate_sel_cols,
    cols_hide,
    cols_move,
    cols_move_to_end,
    cols_move_to_start,
    cols_reorder,
    cols_unhide,
    empty_spanner_matrix,
    spanners_print_matrix,
    tab_spanner,
    SpannerTransformer,
)
from great_tables._utils_render_html import _get_table_defs
from tests.utils import assert_rendered_columns, body_html
from typing import Any


@pytest.fixture
def spanners() -> Spanners:
    return Spanners(
        [
            SpannerInfo(spanner_id="a", spanner_level=0, vars=["col1"], built="A"),
            SpannerInfo(spanner_id="b", spanner_level=1, vars=["col2"], built="B"),
        ]
    )


@pytest.fixture
def boxhead() -> Boxhead:
    return Boxhead(
        [
            ColInfo(var="col1"),
            ColInfo(var="col2"),
            ColInfo(var="col3"),
            ColInfo(var="col4", type=ColInfoTypeEnum.hidden),
        ]
    )


def test_spanners_next_level_above_first(spanners: Spanners):
    assert spanners.next_level(["col1"]) == 1


def test_spanners_next_level_above_second(spanners: Spanners):
    assert spanners.next_level(["col2"]) == 2


def test_spanners_next_level_unique(spanners: Spanners):
    assert spanners.next_level(["col3"]) == 0


def test_spanners_print_matrix(spanners: Spanners, boxhead: Boxhead):
    mat, vars = spanners_print_matrix(spanners, boxhead)
    assert vars == ["col1", "col2", "col3"]
    assert mat == [
        {"col1": None, "col2": "B", "col3": None},
        {"col1": "A", "col2": None, "col3": None},
        {"col1": "col1", "col2": "col2", "col3": "col3"},
    ]


def test_spanners_print_matrix_arg_omit_columns_row(spanners: Spanners, boxhead: Boxhead):
    mat, vars = spanners_print_matrix(spanners, boxhead, omit_columns_row=True)
    assert vars == ["col1", "col2", "col3"]
    assert mat == [
        {"col1": None, "col2": "B", "col3": None},
        {"col1": "A", "col2": None, "col3": None},
    ]


def test_spanners_print_matrix_arg_include_hidden(spanners: Spanners, boxhead: Boxhead):
    mat, vars = spanners_print_matrix(spanners, boxhead, include_hidden=True)
    assert vars == ["col1", "col2", "col3", "col4"]
    assert mat == [
        {"col1": None, "col2": "B", "col3": None, "col4": None},
        {"col1": "A", "col2": None, "col3": None, "col4": None},
        {"col1": "col1", "col2": "col2", "col3": "col3", "col4": "col4"},
    ]


def test_spanners_print_matrix_exclude_stub():
    """spanners_print_matrix omits a selected column if it's in the stub."""
    info = SpannerInfo(spanner_id="a", spanner_level=0, vars=["x", "y"], built="A")
    spanners = Spanners([info])
    boxh = Boxhead([ColInfo(var="x"), ColInfo(var="y", type=ColInfoTypeEnum.stub)])

    mat, vars = spanners_print_matrix(spanners, boxh, omit_columns_row=True)
    assert vars == ["x"]
    assert mat == [{"x": "A"}]


def test_empty_spanner_matrix():
    mat, vars = empty_spanner_matrix(["a", "b"], omit_columns_row=False)

    assert vars == ["a", "b"]
    assert mat == [{"a": "a", "b": "b"}]


def test_empty_spanner_matrix_arg_omit_columns_row():
    mat, vars = empty_spanner_matrix(["a", "b"], omit_columns_row=True)

    assert vars == ["a", "b"]
    assert mat == []


def test_tab_spanners_with_columns():
    df = pd.DataFrame({"a": [1, 2], "b": [3, 4], "c": [5, 6]})
    src_gt = GT(df)

    dst_span = SpannerInfo("a_spanner", 0, "a_spanner", vars=["b", "a"])

    new_gt = tab_spanner(src_gt, "a_spanner", columns=["b", "a"], gather=False)
    assert len(new_gt._spanners)
    assert new_gt._spanners[0] == dst_span


def test_tab_spanners_with_spanner_ids():
    df = pd.DataFrame({"a": [1, 2], "b": [3, 4], "c": [5, 6]})
    src_gt = GT(df)

    # we'll be testing for this second spanner added
    dst_span = SpannerInfo("b_spanner", 1, "b_spanner", vars=["c", "b", "a"])

    gt_with_span = tab_spanner(src_gt, "a_spanner", columns=["b", "a"], gather=False)

    new_gt = tab_spanner(gt_with_span, "b_spanner", spanners="a_spanner", columns=["c"])

    assert len(new_gt._spanners) == 2
    assert new_gt._spanners[1] == dst_span


def test_tab_spanner_units_text():
    df = pd.DataFrame({"x": [1.234, 2.345], "y": [3.456, 4.567], "z": [5.678, 6.789]})

    gt = GT(df).tab_spanner(label="Area ({{m^2}})", columns=["x", "y"])

    spanner = gt._spanners[0]

    assert isinstance(spanner.spanner_label, UnitStr)


def test_tab_spanners_overlap():
    df = pd.DataFrame({"a": [1, 2], "b": [3, 4], "c": [5, 6]})
    src_gt = GT(df)

    # we'll be testing for this second spanner added
    dst_span = SpannerInfo("b_spanner", 0, "b_spanner", vars=["b"])

    new_gt = src_gt.tab_spanner("a_spanner", columns=["a"], gather=False).tab_spanner(
        "b_spanner", columns=["b"]
    )

    assert len(new_gt._spanners) == 2
    assert new_gt._spanners[1] == dst_span


def test_multiple_spanners_above_one():
    from great_tables import GT, exibble

    gt = (
        GT(exibble, rowname_col="row", groupname_col="group")
        .tab_spanner("A", ["num", "char", "fctr"])
        .tab_spanner("B", ["fctr"])
        .tab_spanner("C", ["num", "char"])
        .tab_spanner("D", ["fctr", "date", "time"])
        .tab_spanner("E", spanners=["B", "C"])
    )

    # Assert that the spanners have been added in the correct
    # format and in the correct levels

    assert len(gt._spanners) == 5
    assert gt._spanners[0] == SpannerInfo("A", 0, "A", vars=["num", "char", "fctr"])
    assert gt._spanners[1] == SpannerInfo("B", 1, "B", vars=["fctr"])
    assert gt._spanners[2] == SpannerInfo("C", 1, "C", vars=["num", "char"])
    assert gt._spanners[3] == SpannerInfo("D", 2, "D", vars=["fctr", "date", "time"])
    assert gt._spanners[4] == SpannerInfo("E", 3, "E", vars=["fctr", "num", "char"])


def test_tab_spanners_with_gather():
    df = pd.DataFrame({"a": [1, 2], "b": [3, 4], "c": [5, 6]})
    src_gt = GT(df)

    new_gt = tab_spanner(src_gt, "a_spanner", columns=["a", "c"], gather=True)

    assert len(new_gt._spanners) == 1
    assert [col.var for col in new_gt._boxhead] == ["a", "c", "b"]


def test_cols_width_partial_set():
    df = pd.DataFrame({"a": [1, 2], "b": [3, 4], "c": [5, 6]})
    gt_tbl = GT(df).cols_width({"a": "10px"})

    assert gt_tbl._boxhead[0].column_width == "10px"
    assert gt_tbl._boxhead[1].column_width == None
    assert gt_tbl._boxhead[2].column_width == None


def test_cols_width_fully_set():
    df = pd.DataFrame({"a": [1, 2], "b": [3, 4], "c": [5, 6]})
    gt_tbl = GT(df).cols_width({"a": "10px", "b": "20px", "c": "30px"})

    assert gt_tbl._boxhead[0].column_width == "10px"
    assert gt_tbl._boxhead[1].column_width == "20px"
    assert gt_tbl._boxhead[2].column_width == "30px"


def test_cols_width_cases_column():
    df = pd.DataFrame({"cases": [120], "deaths": [3]})
    gt_tbl = GT(df).cols_width(cases="100px", deaths="80px")

    assert gt_tbl._boxhead[0].column_width == "100px"
    assert gt_tbl._boxhead[1].column_width == "80px"

    assert GT(df).cols_width(cases=100)._boxhead[0].column_width == "100px"

    with pytest.raises(TypeError, match="The width of column `cases` must be"):
        GT(df).cols_width(cases=True)


def test_cols_width_mix_cases_kwargs():
    df = pd.DataFrame({"a": [1, 2], "b": [3, 4], "c": [5, 6]})
    gt_tbl = GT(df).cols_width({"a": "10px"}, **{"b": "20px"}, c="30px")

    assert gt_tbl._boxhead[0].column_width == "10px"
    assert gt_tbl._boxhead[1].column_width == "20px"
    assert gt_tbl._boxhead[2].column_width == "30px"


def test_cols_width_partial_set_pct():
    df = pd.DataFrame({"a": [1, 2], "b": [3, 4], "c": [5, 6]})
    gt_tbl = GT(df).cols_width({"a": "20%"})

    assert gt_tbl._boxhead[0].column_width == "20%"
    assert gt_tbl._boxhead[1].column_width == None
    assert gt_tbl._boxhead[2].column_width == None


def test_cols_width_fully_set_pct():
    df = pd.DataFrame({"a": [1, 2], "b": [3, 4], "c": [5, 6]})
    gt_tbl = GT(df).cols_width({"a": "20%", "b": "20%", "c": "60%"})

    assert gt_tbl._boxhead[0].column_width == "20%"
    assert gt_tbl._boxhead[1].column_width == "20%"
    assert gt_tbl._boxhead[2].column_width == "60%"


def test_cols_width_fully_set_pct_2():
    df = pd.DataFrame({"a": [1, 2], "b": [3, 4], "c": [5, 6]})
    gt_tbl = GT(df).cols_width({"a": "10%", "b": "10%", "c": "40%"})

    assert gt_tbl._boxhead[0].column_width == "10%"
    assert gt_tbl._boxhead[1].column_width == "10%"
    assert gt_tbl._boxhead[2].column_width == "40%"


@pytest.mark.parametrize("DF", [pd.DataFrame, pl.DataFrame])
def test_cols_width_number_is_px(DF):
    # As in R gt, a number (or a string holding only a number) is a number of pixels
    df = DF({"a": [1, 2], "b": [3, 4], "c": [5, 6]})
    gt_tbl = GT(df).cols_width({"a": 10, "b": "20", "c": 12.5})

    assert [col.column_width for col in gt_tbl._boxhead] == ["10px", "20px", "12.5px"]
    assert '<col style="width:10px;"/>' in gt_tbl.as_raw_html()


@pytest.mark.parametrize("width", ["10em", "2.5rem", "30%", " 40px ", "auto", "calc(100% - 2em)"])
def test_cols_width_css_lengths_kept(width: str):
    gt_tbl = GT(pd.DataFrame({"a": [1]})).cols_width({"a": width})

    assert gt_tbl._boxhead[0].column_width == width.strip()


@pytest.mark.parametrize("width", ["wide", "10 px", "10pixels", "-5px", "1e3px", ""])
def test_cols_width_invalid_string_raises(width: str):
    with pytest.raises(ValueError, match="must be a CSS length"):
        GT(pd.DataFrame({"a": [1]})).cols_width({"a": width})


@pytest.mark.parametrize("width", [None, True, ["10px"]])
def test_cols_width_invalid_type_raises(width: Any):
    with pytest.raises(TypeError, match="must be a string"):
        GT(pd.DataFrame({"a": [1]})).cols_width({"a": width})


def test_cols_width_negative_number_raises():
    with pytest.raises(ValueError, match="can't be negative"):
        GT(pd.DataFrame({"a": [1]})).cols_width(a=-10)


def test_cols_width_html_colgroup():
    df = pd.DataFrame({"a": [1, 2], "b": [3, 4], "c": [5, 6]})
    gt_tbl = GT(df).cols_width({"a": "10px", "b": "20px", "c": "30px"})

    tbl_built = gt_tbl._build_data(context="html")
    table_defs = _get_table_defs(tbl_built)

    assert (
        str(table_defs["table_colgroups"])
        == '<colgroup>\n  <col style="width:10px;"/>\n  <col style="width:20px;"/>\n  <col style="width:30px;"/>\n</colgroup>'
    )


def test_cols_width_html_colgroup_hidden():
    df = pd.DataFrame({"a": [1, 2], "b": [3, 4], "c": [5, 6]})
    gt_tbl = GT(df).cols_width({"a": "10px", "b": "20px", "c": "30px"}).cols_hide(columns="b")

    tbl_built = gt_tbl._build_data(context="html")
    table_defs = _get_table_defs(tbl_built)

    assert (
        str(table_defs["table_colgroups"])
        == '<colgroup>\n  <col style="width:10px;"/>\n  <col style="width:30px;"/>\n</colgroup>'
    )


def test_cols_width_html_colgroup_stub():
    df = pd.DataFrame({"a": [1, 2], "b": [3, 4], "c": [5, 6]})
    gt_tbl = GT(df, rowname_col="b").cols_width({"a": "10px", "b": "20px", "c": "30px"})

    tbl_built = gt_tbl._build_data(context="html")
    table_defs = _get_table_defs(tbl_built)

    assert (
        str(table_defs["table_colgroups"])
        == '<colgroup>\n  <col style="width:20px;"/>\n  <col style="width:10px;"/>\n  <col style="width:30px;"/>\n</colgroup>'
    )


@pytest.mark.parametrize("method", ["summary_rows", "grand_summary_rows"])
def test_cols_width_html_colgroup_summary_labels(method: str):
    # The column added for the summary labels comes first and has no width
    df = pd.DataFrame({"g": ["x", "x"], "a": [1, 2], "b": [3, 4]})
    gt_tbl = GT(df, groupname_col="g").cols_width({"a": "10px", "b": "20px"})
    gt_tbl = getattr(gt_tbl, method)(fns={"Total": lambda d: d[["a", "b"]].sum()})

    table_defs = _get_table_defs(gt_tbl._build_data(context="html"))

    assert (
        str(table_defs["table_colgroups"])
        == '<colgroup>\n  <col/>\n  <col style="width:10px;"/>\n  <col style="width:20px;"/>\n</colgroup>'
    )
    # The widths don't add up to the table's width, as one column has none
    assert "width: 0px" not in table_defs["table_style"]


def test_cols_width_stub_key():
    # `stub` sentinel resolves to the stub column's variable name
    from great_tables import stub

    df = pd.DataFrame({"a": [1, 2], "b": [3, 4], "c": [5, 6]})
    gt_tbl = GT(df, rowname_col="b").cols_width({stub: "20px", "a": "10px", "c": "30px"})

    tbl_built = gt_tbl._build_data(context="html")
    table_defs = _get_table_defs(tbl_built)

    assert (
        str(table_defs["table_colgroups"])
        == '<colgroup>\n  <col style="width:20px;"/>\n  <col style="width:10px;"/>\n  <col style="width:30px;"/>\n</colgroup>'
    )


def test_cols_width_stub_key_no_stub():
    # `stub` sentinel with no stub column is silently ignored
    from great_tables import stub

    df = pd.DataFrame({"a": [1, 2], "b": [3, 4]})
    gt_tbl = GT(df).cols_width({stub: "99px", "a": "10px", "b": "20px"})

    assert gt_tbl._boxhead._get_column_widths() == ["10px", "20px"]


def test_cols_width_stub_key_no_collision():
    # A data column actually named "stub" is NOT treated as the sentinel
    df = pd.DataFrame({"stub": [1, 2], "a": [3, 4]})
    gt_tbl = GT(df).cols_width({"stub": "10px", "a": "20px"})

    assert gt_tbl._boxhead._get_column_widths() == ["10px", "20px"]


def test_cols_width_html_colgroup_complex():
    df = pd.DataFrame({"a": [1, 2], "b": [3, 4], "c": [5, 6], "d": [7, 8], "e": [9, 10]})
    gt_tbl = (
        GT(df, rowname_col="c")
        .cols_move_to_start(columns="d")
        .cols_hide(columns="a")
        .cols_width({"a": "10px", "b": "20px", "c": "30px", "d": "40px", "e": "50px"})
    )

    tbl_built = gt_tbl._build_data(context="html")
    table_defs = _get_table_defs(tbl_built)

    assert (
        str(table_defs["table_colgroups"])
        == '<colgroup>\n  <col style="width:30px;"/>\n  <col style="width:40px;"/>\n  <col style="width:20px;"/>\n  <col style="width:50px;"/>\n</colgroup>'
    )


@pytest.mark.parametrize("DF, columns", [(pd.DataFrame, "a"), (pl.DataFrame, cs.starts_with("a"))])
def test_cols_move_single_col(DF, columns):
    df = DF({"a": [1, 2], "b": [3, 4], "c": [5, 6], "d": [7, 8]})
    src_gt = GT(df)
    new_gt = cols_move(src_gt, columns=columns, after="b")

    assert [col.var for col in new_gt._boxhead] == ["b", "a", "c", "d"]


@pytest.mark.parametrize(
    "DF, columns",
    [(pd.DataFrame, ["a", "d"]), (pl.DataFrame, cs.starts_with("a") | cs.ends_with("d"))],
)
def test_cols_move_multi_cols(DF, columns):
    df = DF({"a": [1, 2], "b": [3, 4], "c": [5, 6], "d": [7, 8]})
    src_gt = GT(df)
    new_gt = cols_move(src_gt, columns=columns, after="b")

    assert [col.var for col in new_gt._boxhead] == ["b", "a", "d", "c"]


@pytest.mark.parametrize("DF, columns", [(pd.DataFrame, "c"), (pl.DataFrame, cs.starts_with("c"))])
def test_cols_move_to_start_single_col(DF, columns):
    df = DF({"a": [1, 2], "b": [3, 4], "c": [5, 6], "d": [7, 8]})
    src_gt = GT(df)
    new_gt = cols_move_to_start(src_gt, columns=columns)

    assert [col.var for col in new_gt._boxhead] == ["c", "a", "b", "d"]


@pytest.mark.parametrize(
    "DF, columns",
    [(pd.DataFrame, ["c", "d"]), (pl.DataFrame, cs.starts_with("c") | cs.ends_with("d"))],
)
def test_cols_move_to_start_multi_cols(DF, columns):
    df = DF({"a": [1, 2], "b": [3, 4], "c": [5, 6], "d": [7, 8]})
    src_gt = GT(df)
    new_gt = cols_move_to_start(src_gt, columns=columns)

    assert [col.var for col in new_gt._boxhead] == ["c", "d", "a", "b"]


@pytest.mark.parametrize("DF, columns", [(pd.DataFrame, "c"), (pl.DataFrame, cs.starts_with("c"))])
def test_cols_move_to_end_single_col(DF, columns):
    df = DF({"a": [1, 2], "b": [3, 4], "c": [5, 6], "d": [7, 8]})
    src_gt = GT(df)
    new_gt = cols_move_to_end(src_gt, columns=columns)

    assert [col.var for col in new_gt._boxhead] == ["a", "b", "d", "c"]


@pytest.mark.parametrize(
    "DF, columns",
    [(pd.DataFrame, ["a", "c"]), (pl.DataFrame, cs.starts_with("a") | cs.ends_with("c"))],
)
def test_cols_move_to_end_multi_cols(DF, columns):
    df = DF({"a": [1, 2], "b": [3, 4], "c": [5, 6], "d": [7, 8]})
    src_gt = GT(df)
    new_gt = cols_move_to_end(src_gt, columns=columns)

    assert [col.var for col in new_gt._boxhead] == ["b", "d", "a", "c"]


@pytest.mark.parametrize(
    "DF, columns",
    [
        (pd.DataFrame, ["a", "d", "c", "b"]),
        (pl.DataFrame, pl.col("a", "d", "c", "b")),
        (pl.DataFrame, [pl.col("a", "d", "c"), "b"]),
    ],
)
def test_cols_reorder(DF, columns):
    df = DF({"a": [1, 2], "b": [3, 4], "c": [5, 6], "d": [7, 8]})
    src_gt = GT(df)
    new_gt = cols_reorder(src_gt, columns=columns)

    assert [col.var for col in new_gt._boxhead] == ["a", "d", "c", "b"]


@pytest.mark.parametrize(
    "DF, columns",
    [(pd.DataFrame, ["a", "d"]), (pl.DataFrame, ["a", "d", "c"])],
)
def test_cols_reorder_raises(DF, columns):
    df = DF({"a": [1, 2], "b": [3, 4], "c": [5, 6], "d": [7, 8]})
    src_gt = GT(df)

    with pytest.raises(Exception) as exc_info:
        new_gt = cols_reorder(src_gt, columns=columns)

    assert "Column reordering must include all columns in the table." in exc_info.value.args[0]


@pytest.mark.parametrize("DF", [pd.DataFrame, pl.DataFrame])
def test_cols_reorder_with_stub_and_group(DF):
    # The stub and row group columns keep their place, and the other columns are reordered
    df = DF({"v": [1, 2], "r": ["x", "y"], "w": [3, 4], "g": ["A", "A"], "z": [5, 6]})
    src_gt = GT(df, rowname_col="r", groupname_col="g")
    new_gt = cols_reorder(src_gt, columns=["z", "v", "w"])

    assert [col.var for col in new_gt._boxhead] == ["z", "r", "v", "g", "w"]
    html = new_gt.as_raw_html()
    assert html.index('id="z"') < html.index('id="v"') < html.index('id="w"')


@pytest.mark.parametrize("columns", [["r", "w", "v"], ["g", "w", "v"]])
def test_cols_reorder_stub_or_group_named_raises(columns: list[str]):
    df = pd.DataFrame({"r": ["x"], "g": ["A"], "v": [1], "w": [2]})

    with pytest.raises(ValueError, match="can't include stub or row group columns"):
        GT(df, rowname_col="r", groupname_col="g").cols_reorder(columns)


def test_cols_reorder_with_stub_missing_column_raises():
    df = pd.DataFrame({"r": ["x"], "v": [1], "w": [2]})

    with pytest.raises(ValueError) as exc_info:
        GT(df, rowname_col="r").cols_reorder(["w"])

    assert exc_info.value.args[0] == (
        "Column reordering must include all columns in the table (other than stub and row group "
        "columns). Missing: 'v'."
    )


def test_cols_reorder_hidden_stub_column_kept_in_place():
    df = pd.DataFrame({"r": ["x"], "v": [1], "w": [2]})
    new_gt = GT(df, rowname_col="r").cols_hide("r").cols_reorder(["w", "v"])

    assert [col.var for col in new_gt._boxhead] == ["r", "w", "v"]


@pytest.mark.parametrize("columns", [["b", "a", "a"], ["a", "b", "b", "a"]])
def test_cols_reorder_duplicates_raise(columns: list[str]):
    df = pd.DataFrame({"a": [1], "b": [2]})

    with pytest.raises(ValueError, match="can appear only once"):
        GT(df).cols_reorder(columns)


@pytest.mark.parametrize("DF", [pd.DataFrame, pl.DataFrame])
def test_cols_hide_every_stub_column_drops_stub(DF):
    df = DF({"r": ["x", "y"], "v": [1, 2], "w": [3, 4]})
    plain = GT(df.drop(columns="r") if DF is pd.DataFrame else df.drop("r"))
    hidden = GT(df, rowname_col="r").tab_stubhead("S").cols_hide("r")

    html = hidden.as_raw_html()
    assert "gt_stub" not in html.split("<thead", 1)[1]
    assert ">S<" not in html
    assert body_html(hidden) == body_html(plain)
    assert hidden.as_latex() == plain.as_latex()

    # Unhiding the stub column brings the stub back
    assert "gt_stub" in body_html(hidden.cols_unhide("r"))


def test_cols_hide_every_level_of_hierarchical_stub_drops_stub():
    df = pd.DataFrame({"a": ["p", "q"], "b": ["x", "y"], "v": [1, 2]})
    gt = GT(df, rowname_col=["a", "b"])

    assert "gt_stub" in body_html(gt.cols_hide("a"))
    assert "gt_stub" not in body_html(gt.cols_hide(["a", "b"]))


@pytest.mark.parametrize("columns", ["g", ["v", "g"]])
def test_cols_hide_group_column_raises(columns: Any):
    df = pd.DataFrame({"g": ["A", "B"], "v": [1, 2], "w": [3, 4]})

    with pytest.raises(ValueError, match="The row group column \\('g'\\) can't be hidden"):
        GT(df, groupname_col="g").cols_hide(columns)


@pytest.mark.parametrize("DF, columns", [(pd.DataFrame, "c"), (pl.DataFrame, cs.starts_with("c"))])
def test_cols_hide_single_col(DF, columns):
    df = DF({"a": [1, 2], "b": [3, 4], "c": [5, 6], "d": [7, 8]})
    src_gt = GT(df)
    new_gt = cols_hide(src_gt, columns=columns)

    assert [col.var for col in new_gt._boxhead if col.visible] == ["a", "b", "d"]


@pytest.mark.parametrize(
    "DF, columns",
    [(pd.DataFrame, ["a", "d"]), (pl.DataFrame, cs.starts_with("a") | cs.ends_with("d"))],
)
def test_cols_hide_multi_cols(DF, columns):
    df = DF({"a": [1, 2], "b": [3, 4], "c": [5, 6], "d": [7, 8]})
    src_gt = GT(df)
    new_gt = cols_hide(src_gt, columns=columns)

    assert [col.var for col in new_gt._boxhead if col.visible] == ["b", "c"]


@pytest.mark.parametrize("DF, columns", [(pd.DataFrame, "c"), (pl.DataFrame, cs.starts_with("c"))])
def test_cols_unhide_single_col(DF, columns):
    df = DF({"a": [1, 2], "b": [3, 4], "c": [5, 6], "d": [7, 8]})
    src_gt = GT(df)
    new_gt = cols_unhide(cols_hide(src_gt, columns=columns), columns=columns)

    assert [col.var for col in new_gt._boxhead if col.visible] == ["a", "b", "c", "d"]


@pytest.mark.parametrize(
    "DF, columns",
    [(pd.DataFrame, ["a", "d"]), (pl.DataFrame, cs.starts_with("a") | cs.ends_with("d"))],
)
def test_cols_unhide_multi_cols(DF, columns):
    df = DF({"a": [1, 2], "b": [3, 4], "c": [5, 6], "d": [7, 8]})
    src_gt = GT(df)
    new_gt = cols_unhide(cols_hide(src_gt, columns=columns), columns=columns)

    assert [col.var for col in new_gt._boxhead if col.visible] == ["a", "b", "c", "d"]


@pytest.mark.parametrize(
    "fn, kwargs",
    [
        (cols_hide, {}),
        (cols_unhide, {}),
        (cols_move_to_start, {}),
        (cols_move_to_end, {}),
        (cols_move, {"after": "a"}),
        (cols_reorder, {}),
    ],
)
def test_cols_methods_raise_on_invalid_col_in_list(fn, kwargs):
    # A single unmatched string column name already raises; a list containing one should too
    # (previously the unmatched name was silently dropped instead of raising).
    df = pd.DataFrame({"a": [1, 2], "b": [3, 4]})
    src_gt = GT(df)

    with pytest.raises(Exception):
        fn(src_gt, columns=["a", "nope"], **kwargs)


def test_validate_sel_cols():
    columns = ["a", "b", "c"]
    sel_cols = ["a", "b", "c"]
    col_vars = ["a", "b", "c", "d"]
    _validate_sel_cols(columns, sel_cols, col_vars)


def test_validate_sel_cols_raises():
    columns = []
    sel_cols = []
    col_vars = ["a", "b", "c", "d"]
    with pytest.raises(Exception) as exc_info:
        _validate_sel_cols(columns, sel_cols, col_vars)

    assert "No columns selected." in exc_info.value.args[0]

    columns = ["a", "b", "c", "x"]
    sel_cols = ["a", "b", "c", "x"]
    with pytest.raises(ValueError) as exc_info:
        _validate_sel_cols(columns, sel_cols, col_vars)

    assert (
        "All `columns` must exist and be visible in the input `data` table."
        in exc_info.value.args[0]
    )


def test_validate_sel_cols_raises_on_unresolved_column_in_list():
    # A column name in `columns` that doesn't exist in the table gets silently dropped by
    # column resolution, so `sel_cols` alone can look valid. `_validate_sel_cols` must also
    # check the originally-requested column list to catch this.
    columns = ["a", "nope"]
    sel_cols = ["a"]
    col_vars = ["a", "b", "c", "d"]
    with pytest.raises(ValueError) as exc_info:
        _validate_sel_cols(columns, sel_cols, col_vars)

    assert (
        "All `columns` must exist and be visible in the input `data` table."
        in exc_info.value.args[0]
    )


@pytest.mark.parametrize(
    "params, src, dst",
    [
        [dict(), "span_1.A", ["span_1", "A"]],
        [dict(), "span_1.B.x", ["span_1", "B", "x"]],
        [dict(reverse=True), "span_1.A", ["A", "span_1"]],
        [dict(limit=1), "span_1.A", ["span_1", "A"]],
        [dict(limit=1), "span_1.B.x", ["span_1.B", "x"]],
        [dict(limit=1, split="first"), "span_1.A", ["span_1", "A"]],
        [dict(limit=1, split="first"), "span_1.B.x", ["span_1", "B.x"]],
        [dict(limit=1, split="first", reverse=True), "span_1.A", ["A", "span_1"]],
        [dict(limit=1, split="first", reverse=True), "span_1.B.x", ["B.x", "span_1"]],
    ],
)
def test_spanner_transformer_split(params: dict[str, Any], src: str, dst: list[str]):
    res = SpannerTransformer.split_string(src, **params)
    assert res == dst


def test_spanner_transformer_split_columns():
    res = SpannerTransformer(delim=",", limit=1, split="first").split_columns(
        ["span_1,A", "span_1,B,x"]
    )

    assert res == {
        "span_1,A": ["span_1", "A"],
        "span_1,B,x": ["span_1", "B,x"],
    }


def test_spanner_transformer_get_rectangle():
    src = {"a.b": ["a", "b"], "c": ["c", None]}
    res = SpannerTransformer().get_rectangle(src)

    assert res == [{"a.b": "a", "c": "c"}, {"a.b": "b", "c": None}]


def test_spanner_transformer_spanner_groups():
    groups = SpannerTransformer().spanner_groups({"a.s1": "s1", "b.s2": "s2", "c.s1": "s1"})

    assert len(groups) == 2
    assert groups[0] == {"label": "s1", "columns": ["a.s1", "c.s1"]}
    assert groups[1] == {"label": "s2", "columns": ["b.s2"]}


def test_tab_spanner_delim_level_one():
    df = pl.DataFrame({"span_1.a": [], "span_2.b": [], "span_1.c": []})

    gt = GT(df).tab_spanner_delim()

    assert len(gt._spanners) == 2

    info1, info2 = gt._spanners

    assert info1.spanner_id == "span_1"
    assert info1.spanner_level == 0

    assert info2.spanner_id == "span_2"
    assert info2.spanner_level == 0

    # note that span_1 for col "a" and "c" does not gather
    # so two span_1 labels are shown. This emerges from these
    # columns not having been moved next to each other.
    assert len(gt._boxhead) == 3
    assert gt._boxhead[0].column_label == "a"
    assert gt._boxhead[1].column_label == "b"
    assert gt._boxhead[2].column_label == "c"


def test_tab_spanner_delim_level_multi():
    df = pl.DataFrame({"top.mid.a": [], "mid.b": []})

    gt = GT(df).tab_spanner_delim()

    assert len(gt._spanners) == 2

    info1, info2 = gt._spanners

    assert info1.spanner_id == "mid"
    assert info1.spanner_level == 0

    assert info2.spanner_id == "top"
    assert info2.spanner_level == 1

    assert len(gt._boxhead) == 2
    assert gt._boxhead[0].column_label == "a"
    assert gt._boxhead[1].column_label == "b"


def test_tab_spanner_delim_label_repeated_at_another_level():
    df = pl.DataFrame({"sales.2020.q1": [], "sales.2020.q2": [], "sales.total": []})

    gt = GT(df).tab_spanner_delim()

    assert [(span.spanner_label, span.spanner_level, span.vars) for span in gt._spanners] == [
        ("2020", 0, ["sales.2020.q1", "sales.2020.q2"]),
        ("sales", 0, ["sales.total"]),
        ("sales", 1, ["sales.2020.q1", "sales.2020.q2"]),
    ]
    assert [span.spanner_id for span in gt._spanners] == ["2020", "sales", "sales-1"]


def test_tab_spanner_delim_label_matches_existing_spanner_id():
    df = pl.DataFrame({"x": [], "y.a": [], "y.b": []})

    gt = GT(df).tab_spanner("y", columns="x").tab_spanner_delim(columns=["y.a", "y.b"])

    assert [(span.spanner_id, span.vars) for span in gt._spanners] == [
        ("y", ["x"]),
        ("y-1", ["y.a", "y.b"]),
    ]


def test_tab_spanner_delim_keeps_labels_already_set():
    df = pl.DataFrame({"city": ["x"], "area": [1], "pop_2001": [1], "pop_2006": [2]})
    labels = {"city": "City", "area": md("**Area**"), "pop_2001": "First"}

    gt = GT(df).cols_label(labels).tab_spanner_delim("_")

    assert [col.column_label for col in gt._boxhead] == ["City", md("**Area**"), "First", "2006"]
    assert [(span.spanner_id, span.vars) for span in gt._spanners] == [
        ("pop", ["pop_2001", "pop_2006"])
    ]


@pytest.mark.parametrize("level", [0, 1])
def test_tab_spanner_same_label_different_ids_are_separate_spanners(level):
    df = pl.DataFrame({"a": [1], "b": [2]})
    gt = (
        GT(df)
        .tab_spanner("Count", columns="a", level=level, id="first")
        .tab_spanner("Count", columns="b", level=level, id="second")
    )
    if level:
        gt = gt.tab_spanner("Base", columns=["a", "b"], level=0)

    rendered = gt.as_raw_html()
    assert rendered.count('class="gt_column_spanner">Count</span>') == 2
    assert 'id="Count"' in rendered and 'id="Count-2"' in rendered
    assert gt.as_latex().count(r"\multicolumn{1}{c}{Count}") == 2

    cells = build_ir(gt)["table"]["thead"]["rows"][0]["cells"]
    assert [cell["content"][0]["value"] for cell in cells] == ["Count", "Count"]


def test_spanner_rows_join_adjacent_columns_without_a_spanner_above_level_0():
    df = pl.DataFrame({"a": [1], "b": [2], "c": [3], "d": [4]})
    gt = (
        GT(df)
        .tab_spanner("A", columns="a")
        .tab_spanner("B", columns="b")
        .tab_spanner("Top", columns=["a", "b"])
    )

    # In the top row, `c` and `d` share one blank cell
    rendered = gt.as_raw_html()
    top_row = re.search(r'<tr class="gt_col_headings gt_spanner_row">(.*?)</tr>', rendered, re.S)
    assert re.findall(r'colspan="(\d+)"', top_row.group(1)) == ["2", "2"]
    assert "&nbsp;" in top_row.group(1)

    top_cells = build_ir(gt)["table"]["thead"]["rows"][0]["cells"]
    assert [(cell["colspan"], cell["is_placeholder"]) for cell in top_cells] == [
        (2, False),
        (1, True),
        (2, False),
        (1, True),
    ]
    assert top_cells[2]["content"] == []

    # In the lowest spanner row, each column without a spanner has a cell of its own
    low_cells = build_ir(gt)["table"]["thead"]["rows"][1]["cells"]
    assert [(cell["colspan"], cell["is_placeholder"]) for cell in low_cells] == [(1, False)] * 4


def test_tab_spanner_label_with_formats_delimited_labels():
    df = pl.DataFrame({"null_count.petal_width": [1], "null_count.petal_length": [2]})
    gt = GT(df).tab_spanner_delim()

    relabeled = gt.tab_spanner_label_with(fn=lambda label: label.replace("_", " ").title())
    rendered = relabeled.as_raw_html()

    assert 'class="gt_column_spanner">Null Count</span>' in rendered
    assert ">petal_width</th>" in rendered
    assert gt._spanners[0].spanner_label == "null_count"
    assert len(relabeled.rm_spanners("null_count")._spanners) == 0


def test_tab_spanner_label_with_keeps_styles_and_footnotes_by_id():
    df = pl.DataFrame({"null_count.petal_width": [1], "null_count.petal_length": [2]})
    gt = (
        GT(df)
        .tab_spanner_delim()
        .tab_spanner_label_with(fn=str.upper)
        .tab_style(style.fill("red"), loc.spanner_labels(ids=["null_count"]))
        .tab_footnote("Note", loc.spanner_labels(ids=["null_count"]))
    )

    rendered = gt.as_raw_html()
    spanner_th = re.search(r"<th[^>]*gt_column_spanner_outer[^>]*>(.*?)</th>", rendered, re.S)
    assert "background-color: red" in spanner_th.group(0)
    assert re.search(
        r'NULL_COUNT<span class="gt_footnote_marks"[^>]*>1</span>', spanner_th.group(1)
    )


def test_tab_spanner_label_with_accepts_formatted_results():
    df = pl.DataFrame({"a": [1], "b": [2], "c": [3]})
    gt = (
        GT(df)
        .tab_spanner("plain_label", columns="a", id="custom_id")
        .tab_spanner(md("*Formatted*"), columns="b")
        .tab_spanner(html("<b>Raw</b>"), columns="c")
    )

    res = gt.tab_spanner_label_with(fn=lambda label: md(f"**{label.upper()}**")).as_raw_html()

    assert "<strong>PLAIN_LABEL</strong>" in res
    assert "<em>Formatted</em>" in res
    assert "<b>Raw</b>" in res


def test_tab_spanner_label_with_empty_label_matches_tab_spanner():
    df = pl.DataFrame({"a": [1], "b": [2]})

    res = (
        GT(df, id="test")
        .tab_spanner("x", columns="a", id="x")
        .tab_spanner_label_with(fn=lambda label: "")
    )
    expected = GT(df, id="test").tab_spanner("", columns="a", id="x")

    assert res._spanners[0].spanner_label == ""
    assert res.as_raw_html() == expected.as_raw_html()


def test_tab_spanner_label_with_no_spanners():
    gt = GT(pl.DataFrame({"x": [1]}))

    assert gt.tab_spanner_label_with(fn=str.upper)._spanners == gt._spanners

    with pytest.raises(ValueError, match=r"spanner ID values do not exist in the table: \['x'\]"):
        gt.tab_spanner_label_with(fn=str.upper, spanners="x")


def test_tab_spanner_label_with_units_notation():
    df = pl.DataFrame({"a": [1], "b": [2]})
    gt = GT(df).tab_spanner("speed", columns="a").tab_spanner("rate ({{s^-1}})", columns="b")

    res = gt.tab_spanner_label_with(fn=lambda label: label.upper() + " ({{m s^-1}})")

    # The returned string is parsed for units; the existing units label isn't passed to `fn`
    assert isinstance(res._spanners[0].spanner_label, UnitStr)
    assert res._spanners[1].spanner_label is gt._spanners[1].spanner_label
    assert "SPEED (m s<span" in res.as_raw_html()


@pytest.mark.parametrize(
    "spanners, levels, expected",
    [
        (None, None, ["A", "B", "TOP"]),
        ("a", None, ["A", "b", "top"]),
        (["a", "top"], None, ["A", "b", "TOP"]),
        (None, 0, ["A", "B", "top"]),
        (None, [1], ["a", "b", "TOP"]),
        ("a", 1, ["a", "b", "top"]),
    ],
)
def test_tab_spanner_label_with_spanners_and_levels(spanners, levels, expected):
    df = pl.DataFrame({"x": [1], "y": [2]})
    gt = (
        GT(df)
        .tab_spanner("a", columns="x")
        .tab_spanner("b", columns="y")
        .tab_spanner("top", columns=["x", "y"])
    )

    res = gt.tab_spanner_label_with(fn=str.upper, spanners=spanners, levels=levels)

    assert [span.spanner_label for span in res._spanners] == expected
    assert [span.spanner_id for span in res._spanners] == ["a", "b", "top"]


def test_tab_spanner_label_with_raises():
    gt = GT(pl.DataFrame({"x": [1]})).tab_spanner("a", columns="x")

    with pytest.raises(ValueError, match="Spanner labels must be strings or Text objects"):
        gt.tab_spanner_label_with(fn=lambda label: 1)

    with pytest.raises(ValueError, match=r"spanner ID values do not exist in the table: \['b'\]"):
        gt.tab_spanner_label_with(fn=str.upper, spanners="b")

    with pytest.raises(ValueError, match=r"spanner levels do not exist in the table: \[1\]"):
        gt.tab_spanner_label_with(fn=str.upper, levels=1)


def test_spanners_styled(snapshot: str):
    df = pl.DataFrame({"a": 1, "b": 2, "c": 3, "d": 4, "group": "A", "row": "row_1"})

    gt = (
        GT(df, rowname_col="row", groupname_col="group")
        .tab_spanner("A", ["a", "b", "c"])
        .tab_spanner("B", ["b", "c", "d"])
        .tab_spanner("C", ["b", "c"])
        .tab_style(style=style.fill(color="#33BB88"), locations=loc.spanner_labels(ids=["A"]))
        .tab_style(style=style.fill(color="#1133FF"), locations=loc.spanner_labels(ids=["B", "C"]))
    )

    assert_rendered_columns(snapshot, gt)


def test_tab_spanner_negative_level_raises():
    df = pd.DataFrame({"x": [1], "y": [2]})
    with pytest.raises(ValueError, match="negative"):
        GT(df).tab_spanner(label="test", columns=["x"], level=-1)


def test_tab_spanner_duplicate_id_raises():
    df = pd.DataFrame({"x": [1], "y": [2]})
    with pytest.raises(ValueError, match="already exists"):
        GT(df).tab_spanner(label="test", columns=["x"], id="span1").tab_spanner(
            label="test2", columns=["y"], id="span1"
        )


def test_tab_spanner_invalid_label_type_raises():
    df = pd.DataFrame({"x": [1], "y": [2]})
    with pytest.raises(ValueError, match="Spanner labels must be strings"):
        GT(df).tab_spanner(label=23, columns=["x"])


def test_tab_spanner_no_columns_is_noop():
    df = pd.DataFrame({"x": [1], "y": [2]})
    src_gt = GT(df)

    new_gt = src_gt.tab_spanner(label="test", columns=[])

    assert len(new_gt._spanners) == 0
    assert new_gt._boxhead == src_gt._boxhead


def test_tab_spanner_selector_without_matches_is_noop():
    # https://github.com/posit-dev/great-tables/issues/714
    df = pl.DataFrame({"name": ["a", "b"], "size": [1, 2]})
    src_gt = GT(df, rowname_col="name")

    new_gt = src_gt.tab_spanner(label="area", columns=cs.contains("area"), gather=True)

    assert len(new_gt._spanners) == 0
    assert new_gt._boxhead == src_gt._boxhead


def test_cols_move_after_not_found_raises():
    df = pd.DataFrame({"x": [1], "y": [2], "z": [3]})
    with pytest.raises(ValueError, match="no column named 'nonexistent'"):
        GT(df).cols_move(columns=["x"], after="nonexistent")


def test_sequence_slice_indexing():
    # _Sequence slice indexing covers the `isinstance(ii, slice)` branch
    spans = Spanners(
        [
            SpannerInfo(spanner_id="a", spanner_level=0, vars=[], spanner_label="A"),
            SpannerInfo(spanner_id="b", spanner_level=1, vars=[], spanner_label="B"),
            SpannerInfo(spanner_id="c", spanner_level=2, vars=[], spanner_label="C"),
        ]
    )
    sliced = spans[0:2]

    assert len(sliced) == 2
    assert isinstance(sliced, Spanners)


def test_sequence_list_indexing():
    # _Sequence list indexing covers the `isinstance(ii, list)` branch
    spans = Spanners(
        [
            SpannerInfo(spanner_id="a", spanner_level=0, vars=[], spanner_label="A"),
            SpannerInfo(spanner_id="b", spanner_level=1, vars=[], spanner_label="B"),
        ]
    )
    indexed = spans[[0, 1]]

    assert len(indexed) == 2
    assert isinstance(indexed, Spanners)


def test_sequence_repr():
    # _Sequence.__repr__ coverage
    spans = Spanners([])
    r = repr(spans)

    assert "Spanners" in r


def test_sequence_eq():
    # _Sequence.__eq__ coverage
    spans1 = Spanners([])
    spans2 = Spanners([])
    spans3 = Spanners([SpannerInfo(spanner_id="a", spanner_level=0, vars=[], spanner_label="A")])

    assert spans1 == spans2
    assert spans1 != spans3
    assert spans1 != "not a spanners"


def test_tab_spanner_md_label_auto_id():
    from great_tables import md

    df = pl.DataFrame({"x": [1], "y": [2]})

    # When label is a Text (md/html) and id is None, id is derived from label.text
    gt = GT(df).tab_spanner(label=md("**Bold**"), columns=["x", "y"])

    assert len(gt._spanners) == 1
    assert gt._spanners[0].spanner_id == "**Bold**"


def test_tab_spanner_string_columns_arg():
    df = pl.DataFrame({"x": [1], "y": [2]})

    # When columns is a single string (not a list), it gets wrapped in a list
    gt = GT(df).tab_spanner(label="A", columns="x")

    assert len(gt._spanners) == 1
    assert "x" in gt._spanners[0].vars


def test_tab_spanner_unitstr_label():
    df = pl.DataFrame({"x": [1], "y": [2]})

    # UnitStr is a BaseText but not a Text — triggers the elif isinstance(label, BaseText) branch
    unit_label = UnitStr.from_str("{{kg m^-2}}")
    gt = GT(df).tab_spanner(label=unit_label, columns=["x", "y"])

    assert len(gt._spanners) == 1


def test_spanners_print_matrix_all_hidden_cols():
    # Line 847: spanners covering only hidden columns → non_empty_spans becomes empty
    from great_tables._spanners import spanners_print_matrix

    df = pl.DataFrame({"x": [1], "y": [2]})
    gt = GT(df).tab_spanner(label="A", columns="x").cols_hide("x")
    built = gt._build_data("html")
    matrix, vars = spanners_print_matrix(
        spanners=built._spanners, boxhead=built._boxhead, include_hidden=False
    )

    # Only 'y' is visible; spanner over 'x' is dropped (empty_spanner_matrix returned)
    assert matrix == [{"y": "y"}]


def test_spanners_print_matrix_drops_hidden_lower_level():
    df = pl.DataFrame({"a": [1], "b": [2], "c": [3]})
    gt = (
        GT(df)
        .tab_spanner(label="Inner", columns="a", level=0)
        .tab_spanner(label="Outer", columns=["a", "b"], level=1)
        .cols_hide("a")
    )
    built = gt._build_data("html")
    mat_vis, vars_vis = spanners_print_matrix(
        built._spanners, built._boxhead, include_hidden=False, omit_columns_row=True
    )
    assert (vars_vis, mat_vis) == (["b", "c"], [{"b": "Outer", "c": None}])

    mat_hid, vars_hid = spanners_print_matrix(
        built._spanners, built._boxhead, include_hidden=True, omit_columns_row=True
    )
    assert (vars_hid, mat_hid) == (
        ["a", "b", "c"],
        [{"a": "Outer", "b": "Outer", "c": None}, {"a": "Inner", "b": None, "c": None}],
    )

    ref_gt = GT(pl.DataFrame({"b": [2], "c": [3]})).tab_spanner(label="Outer", columns=["b"])
    rendered_html, ref_html = gt.as_raw_html(), ref_gt.as_raw_html()
    thead = rendered_html[rendered_html.index("<thead>") : rendered_html.index("</thead>") + 8]
    ref_thead = ref_html[ref_html.index("<thead>") : ref_html.index("</thead>") + 8]
    assert 'rowspan="1" colspan="1" scope="col" id="b">b</th>' in thead
    assert 'rowspan="2" colspan="1" scope="col" id="c">c</th>' in thead
    assert '<tr class="gt_col_headings">' in thead
    assert thead == ref_thead

    rendered_latex = gt.as_latex()
    assert "\\cmidrule(lr){1-1}\nb & c \\\\" in rendered_latex
    assert rendered_latex == ref_gt.as_latex()


@pytest.mark.parametrize(
    ("hidden_cols", "expected_vars", "expected_matrix"),
    [
        (["a", "b"], ["c", "d"], [{"c": "L2", "d": None}]),
        (
            ["b"],
            ["a", "c", "d"],
            [{"a": None, "c": "L2", "d": None}, {"a": "L0", "c": None, "d": None}],
        ),
    ],
)
def test_spanners_print_matrix_collapses_hidden_level_gaps(
    hidden_cols: list[str], expected_vars: list[str], expected_matrix: list[dict[str, Any]]
):
    df = pl.DataFrame({"a": [1], "b": [2], "c": [3], "d": [4]})
    gt = (
        GT(df)
        .tab_spanner(label="L0", columns="a", level=0)
        .tab_spanner(label="L1", columns="b", level=1)
        .tab_spanner(label="L2", columns="c", level=2)
        .cols_hide(hidden_cols)
    )
    built = gt._build_data("html")
    mat, vars_out = spanners_print_matrix(
        built._spanners, built._boxhead, include_hidden=False, omit_columns_row=True
    )
    assert (vars_out, mat) == (expected_vars, expected_matrix)


def test_cols_width_no_args_returns_unchanged():
    # cols_width() with no args -> not new_cases -> return self unchanged
    df = pl.DataFrame({"x": [1], "y": [2]})
    gt = GT(df)
    result = gt.cols_width()

    assert result is gt


def test_cols_reorder_string_arg():
    # cols_reorder with a single string column -> wrapped in list
    df = pl.DataFrame({"a": [1], "b": [2]})
    # Single string means "put column 'a' first" but must include all columns -> raises
    import pytest

    with pytest.raises(Exception, match="Column reordering must include all columns"):
        GT(df).cols_reorder(columns="a")


def test_cols_width_nonexistent_column_raises():
    # cols_width validates columns before calling
    # _set_column_width (column not found raises AssertionError)
    df = pl.DataFrame({"a": [1], "b": [2]})
    with pytest.raises((ValueError, AssertionError)):
        GT(df).cols_width({"nonexistent": "100px"}).as_raw_html()


def test_spanner_info_drop_var_returns_self_when_not_found():
    # Return self when var name not in SpannerInfo.vars
    span = SpannerInfo(spanner_id="a", spanner_level=0, vars=["col1", "col2"], built="A")
    result = span.drop_var("col3")  # col3 not in vars

    assert result is span
