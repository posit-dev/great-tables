import json
import re
from datetime import date
from typing import Any, Callable

import narwhals.stable.v2 as nw
import numpy as np
import pandas as pd
import polars as pl
import pyarrow as pa
import pyarrow.compute as pc
import pytest

from great_tables import GT, html, loc, md, style, vals
from great_tables._gti._render import render_parts
from great_tables._utils_render_html import create_body_component_h
from tests.utils import (
    DataFrameConstructor,
    assert_parity,
    assert_rendered_body,
    body_cells,
    by_backend,
)


def render_only_body(gt) -> str:
    built = gt._build_data("html")
    body = create_body_component_h(built)

    return body


def mean_expr(df: pd.DataFrame):
    return df.mean(numeric_only=True)


def min_expr(df: pd.DataFrame):
    return df.min(numeric_only=True)


def max_expr(df: pd.DataFrame):
    return df.max(numeric_only=True)


def pyarrow_summary(
    fn: Callable[[pa.ChunkedArray], pa.Scalar], columns: list[str]
) -> Callable[[pa.Table], pa.Table]:
    # pyarrow has no expressions, so a summary function returns a one-row table
    return lambda tbl: pa.table({col: [fn(tbl[col]).as_py()] for col in columns})


def test_row_group_order(snapshot):
    gt = GT(pd.DataFrame({"g": ["a", "b"], "x": [1, 2], "y": [3, 4]}), groupname_col="g")

    assert_rendered_body(snapshot, gt.row_group_order(["b", "a"]))


@pytest.mark.parametrize(
    "groups, order",
    [
        (["b", "b"], ["b", "a", "c"]),
        # (Such as the values of the group column itself)
        (["c", "a", "a", "c", "b"], ["c", "a", "b"]),
    ],
)
def test_row_group_order_repeated_groups(groups: list[str], order: list[str]):
    df = pl.DataFrame({"g": ["a", "a", "b", "c"], "x": [1, 2, 3, 4]})
    gt = GT(df, groupname_col="g").row_group_order(groups)

    # Each group, and so each row, is only shown once
    assert gt._stub.group_ids == order
    rows = {"a": ["1", "2"], "b": ["3"], "c": ["4"]}
    assert body_cells(gt) == [cell for group in order for cell in rows[group]]


def test_row_group_order_repeated_group_as_text():
    df = pl.DataFrame({"year": [2021, 2022], "x": [1, 2]})
    gt = GT(df, groupname_col="year").row_group_order(["2022", 2022])  # type: ignore[list-item]

    assert gt._stub.group_ids == [2022, 2021]


def test_with_groupname_col(frame_constructor: DataFrameConstructor):
    gt = GT(frame_constructor({"g": ["b", "a"], "x": [1, 2], "y": [3, 4]}))

    new_gt = gt.tab_stub(groupname_col="g")
    group_rows = new_gt._stub.group_rows

    assert list(grp.group_id for grp in group_rows) == ["b", "a"]
    assert [grp.indices for grp in group_rows] == [[0], [1]]


def test_with_groupname_col_undo_spanner_style():
    SPAN_COLS = ["g", "x"]
    STYLE_COLS = ["g", "y"]

    gt = (
        GT(pd.DataFrame({"g": ["b"], "x": [1], "y": [3]}))
        .tab_spanner("A", SPAN_COLS)
        .tab_style(style.fill("red"), loc.body(columns=STYLE_COLS))
    )

    assert gt._spanners[0].vars == SPAN_COLS
    assert len(gt._styles) == 2
    assert {style.colname for style in gt._styles} == set(STYLE_COLS)

    new_gt = gt.tab_stub(groupname_col="g")

    # grouping col dropped from spanner vars
    assert len(new_gt._spanners) == 1
    assert new_gt._spanners[0].vars == ["x"]

    # grouping col dropped from body styles
    assert len(new_gt._styles) == 1
    assert new_gt._styles[0].colname == "y"


def test_with_groupname_col_unset():
    gt = GT(
        pd.DataFrame({"g": ["b"], "row": ["one"], "x": [1], "y": [3]}),
        rowname_col="row",
        groupname_col="g",
    )

    assert gt._boxhead._get_row_group_column().var == "g"
    assert len(gt._stub.group_rows) == 1

    new_gt = gt.tab_stub(rowname_col="row")

    # check row unchanged ----
    assert new_gt._boxhead._get_stub_column().var == "row"
    assert new_gt._stub.rows[0].rowname == "one"

    # check group col removed ----
    assert new_gt._boxhead._get_row_group_column() is None
    assert len(new_gt._stub.group_rows) == 0


def test_with_rowname_col(frame_constructor: DataFrameConstructor):
    gt = GT(frame_constructor({"g": ["b", "a"], "x": [1, 2], "y": [3, 4]}))

    new_gt = gt.tab_stub(rowname_col="g")
    rows = new_gt._stub.rows

    assert [row.rowname for row in rows] == ["b", "a"]


def test_with_rowname_col_undo_spanner_style():
    SPAN_COLS = ["g", "x"]
    STYLE_COLS = ["g", "y"]

    gt = (
        GT(pd.DataFrame({"g": ["b"], "x": [1], "y": [3]}))
        .tab_spanner("A", SPAN_COLS)
        .tab_style(style.fill("red"), loc.body(columns=STYLE_COLS))
    )

    assert gt._spanners[0].vars == SPAN_COLS
    assert len(gt._styles) == 2
    assert {style.colname for style in gt._styles} == set(STYLE_COLS)

    new_gt = gt.tab_stub(rowname_col="g")

    # rowname col dropped from spanner vars
    assert len(new_gt._spanners) == 1
    assert new_gt._spanners[0].vars == ["x"]

    # rowname col *kept* in body styles
    assert len(new_gt._styles) == 2


def test_with_rowname_col_unset():
    gt = GT(
        pd.DataFrame({"g": ["b"], "row": ["one"], "x": [1], "y": [3]}),
        rowname_col="row",
        groupname_col="g",
    )

    assert gt._boxhead._get_stub_column().var == "row"
    assert gt._stub.rows[0].rowname == "one"

    new_gt = gt.tab_stub(groupname_col="g")

    # check row removed ----
    assert new_gt._boxhead._get_stub_column() is None
    assert new_gt._stub.rows[0].rowname is None

    # check group col unchanged ----
    assert new_gt._boxhead._get_row_group_column().var == "g"
    assert len(new_gt._stub.group_rows) == 1


def test_tab_stub_keeps_group_order(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"g": ["a", "a", "b"], "row": ["r1", "r2", "r3"], "x": [1, 2, 3]})
    gt = GT(df, groupname_col="g").row_group_order(["b", "a"])

    new_gt = gt.tab_stub(rowname_col="row", groupname_col="g")

    assert new_gt._stub.group_ids == ["b", "a"]
    assert body_cells(new_gt) == body_cells(
        GT(df, rowname_col="row", groupname_col="g").row_group_order(["b", "a"])
    )

    # The groups of another column are in the order of the data
    assert gt.tab_stub(groupname_col="row")._stub.group_ids == ["r1", "r2", "r3"]


@pytest.mark.parametrize(
    "edited, groups",
    [
        (["a", "b", "b"], [("b", [1, 2]), ("a", [0])]),
        # "b" is gone, and the new "c" comes after the groups that had an order
        (["c", "a", "c"], [("a", [1]), ("c", [0, 2])]),
    ],
)
@pytest.mark.parametrize("df_cls", [pd.DataFrame, pl.DataFrame])
def test_tab_stub_group_order_data_edited_in_place(df_cls, edited, groups):
    df = df_cls({"g": ["a", "a", "b"], "row": ["r1", "r2", "r3"], "x": [1, 2, 3]})
    gt = GT(df, groupname_col="g").row_group_order(["b", "a"])

    # The table holds the same DataFrame, so it sees the edit
    for ii, group in enumerate(edited):
        if isinstance(df, pd.DataFrame):
            df.loc[ii, "g"] = group
        else:
            df[ii, "g"] = group

    new_gt = gt.tab_stub(rowname_col="row", groupname_col="g")

    assert [(grp.group_id, grp.indices) for grp in new_gt._stub.group_rows] == groups


def test_tab_stub_keeps_indent(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"g": ["a", "a", "b"], "row": ["r1", "r2", "r3"], "x": [1, 2, 3]})
    gt = GT(df, rowname_col="row").tab_stub_indent(rows=["r2"], indent=2)

    new_gt = gt.tab_stub(rowname_col="row", groupname_col="g")

    assert [row.indent for row in new_gt._stub.rows] == [0, 2, 0]
    assert "gt_indent_2" in render_only_body(new_gt)

    # Without row labels, there's nothing to indent
    assert [row.indent for row in gt.tab_stub()._stub.rows] == [0, 0, 0]


def test_tab_stub_indent_without_stub_has_no_effect(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"row": ["r1", "r2"], "x": [1, 2]})

    new_gt = GT(df).tab_stub_indent(rows=[1], indent=3).tab_stub(rowname_col="row")

    assert [row.indent for row in new_gt._stub.rows] == [0, 0]
    assert "gt_indent_3" not in render_only_body(new_gt)


def test_tab_stub_keeps_indent_hidden_stub():
    # `cols_unhide()` also brings a hidden stub back with its indentation
    df = pd.DataFrame({"row": ["r1", "r2"], "x": [1, 2]})
    gt = GT(df, rowname_col="row").tab_stub_indent(rows=[1], indent=3).cols_hide("row")

    assert "gt_indent_3" in render_only_body(gt.cols_unhide("row"))
    assert "gt_indent_3" in render_only_body(gt.tab_stub(rowname_col="row"))


def test_with_locale():
    gt = GT(pd.DataFrame({"x": [1]}), locale="es")

    assert gt._locale._locale == "es"

    assert gt.with_locale("de")._locale._locale == "de"


def test_with_locale_unset():
    gt = GT(pd.DataFrame({"x": [1]}), locale="es")

    assert gt._locale._locale == "es"

    assert gt.with_locale()._locale._locale is None


def test_with_id():
    gt = GT(pd.DataFrame({"x": [1]}), id="abc")

    assert gt._options.table_id.value == "abc"

    assert gt.with_id("zzz")._options.table_id.value == "zzz"


def test_with_id_unset():
    gt = GT(pd.DataFrame({"x": [1]}), id="abc")

    assert gt._options.table_id.value == "abc"

    assert gt.with_id()._options.table_id.value is None


def test_with_id_preserves_other_options():
    gt = GT(pd.DataFrame({"x": [1]})).tab_options(container_width="20px")

    assert gt._options.container_width.value == "20px"

    new_gt = gt.with_id("zzz")
    assert new_gt._options.table_id.value == "zzz"
    assert new_gt._options.container_width.value == "20px"


def test_grand_summary_rows_snap(snapshot, all_frame_constructors: list[DataFrameConstructor]):
    def render(constructor: DataFrameConstructor) -> str:
        df = constructor({"a": [1, 2, 3], "b": [4, 5, 6]})
        fns = by_backend(
            df,
            pandas={"Average": mean_expr, "Maximum": max_expr},
            polars={"Average": pl.all().mean(), "Maximum": pl.all().max()},
            pyarrow={
                "Average": pyarrow_summary(pc.mean, ["a", "b"]),
                "Maximum": pyarrow_summary(pc.max, ["a", "b"]),
            },
            narwhals={
                "Average": lambda df: df.select(nw.all().mean()),
                "Maximum": lambda df: df.select(nw.all().max()),
            },
        )
        return render_only_body(GT(df).grand_summary_rows(fns=fns))

    assert_parity(snapshot, all_frame_constructors, render)


def test_grand_summary_rows_with_rowname_snap(snapshot):
    df = pd.DataFrame({"a": [1, 2], "b": [4, 5], "row": ["x", "y"]})

    res = GT(df, rowname_col="row").grand_summary_rows(fns={"Average": mean_expr})

    assert_rendered_body(snapshot, res)


def test_grand_summary_rows_with_group_as_col_snap(snapshot):
    df = pd.DataFrame({"a": [1, 2], "b": [4, 5], "group": ["x", "y"]})

    res = (
        GT(df, groupname_col="group")
        .grand_summary_rows(fns={"Average": mean_expr})
        .tab_options(row_group_as_column=True)
    )

    assert_rendered_body(snapshot, res)


def test_grand_summary_rows_with_rowname_and_groupname():
    df = pd.DataFrame({"a": [1, 2], "group": ["x", "x"], "row": ["row1", "row2"]})

    res = (
        GT(df, rowname_col="row", groupname_col="group")
        .grand_summary_rows(fns={"Average": mean_expr})
        .tab_options(row_group_as_column=True)
    )
    html = res.as_raw_html()

    assert 'rowspan="2" scope="rowgroup" id="x">x</th>' in html
    assert (
        '<th class="gt_row gt_left gt_stub gt_grand_summary_row gt_first_grand_summary_row_bottom" colspan="2" scope="row" id="grand-summary-Average">Average</th>'
        in html
    )


def test_grand_summary_rows_with_missing():
    df = pd.DataFrame({"a": [1, 2], "non_numeric": ["x", "y"]})

    res = GT(df).grand_summary_rows(
        fns={"Average": mean_expr},
        missing_text="missing_text",
    )
    html = res.as_raw_html()

    assert "missing_text" in html


def test_grand_summary_rows_bottom_and_top():
    df = pd.DataFrame({"a": [1, 2]})

    res = (
        GT(df)
        .grand_summary_rows(fns={"Top": min_expr}, side="top")
        .grand_summary_rows(fns={"Bottom": max_expr}, side="bottom")
    )

    html = render_only_body(res)

    assert (
        'gt_first_grand_summary_row_bottom gt_row gt_left gt_stub gt_grand_summary_row">Bottom</th>'
        in html
    )
    assert (
        'gt_last_grand_summary_row_top gt_row gt_left gt_stub gt_grand_summary_row">Top</th>'
        in html
    )


def test_grand_summary_rows_overwritten_row_maintains_location():
    df = pd.DataFrame({"a": [1, 2], "row": ["x", "y"]})

    res = (
        GT(df)
        .grand_summary_rows(fns={"Overwritten": min_expr}, side="top")
        .grand_summary_rows(fns={"Overwritten": max_expr}, side="bottom")
    )
    html = render_only_body(res)

    assert '"gt_last_grand_summary_row_top' in html
    assert '"gt_first_grand_summary_row_bottom' not in html

    assert 'gt_grand_summary_row">1</td>' not in html
    assert 'gt_grand_summary_row">2</td>' in html


def test_grand_summary_rows_with_fmt(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"a": [1, 3], "row": ["x", "y"]})
    average = by_backend(
        df,
        pandas=mean_expr,
        polars=pl.col("a").mean(),
        pyarrow=pyarrow_summary(pc.mean, ["a"]),
        narwhals=lambda df: df.select(nw.col("a").mean()),
    )

    res = GT(df).grand_summary_rows(fns={"Average": average}, fmt=vals.fmt_integer)
    html = render_only_body(res)

    assert 'gt_grand_summary_row">2</td>' in html
    assert 'gt_grand_summary_row">2.0</td>' not in html


def test_grand_summary_rows_raises_columns_not_implemented():
    df = pd.DataFrame({"a": [1, 2], "row": ["x", "y"]})

    with pytest.raises(NotImplementedError) as exc_info:
        GT(df).grand_summary_rows(fns={"Minimum": min_expr}, columns="b")

    assert (
        "Currently, grand_summary_rows() does not support column selection."
        in exc_info.value.args[0]
    )


# summary_rows tests ----


def test_summary_rows_snap(snapshot, all_frame_constructors: list[DataFrameConstructor]):
    def render(constructor: DataFrameConstructor) -> str:
        df = constructor({"group": ["A", "A", "B", "B"], "x": [1, 2, 3, 4], "y": [10, 20, 30, 40]})
        fns = by_backend(
            df,
            pandas={"Sum": lambda df: df.sum(numeric_only=True), "Average": mean_expr},
            polars={"Sum": pl.col("x", "y").sum(), "Average": pl.col("x", "y").mean()},
            pyarrow={
                "Sum": pyarrow_summary(pc.sum, ["x", "y"]),
                "Average": pyarrow_summary(pc.mean, ["x", "y"]),
            },
            narwhals={
                "Sum": lambda df: df.select(nw.col("x", "y").sum()),
                "Average": lambda df: df.select(nw.col("x", "y").mean()),
            },
        )
        return render_only_body(GT(df, groupname_col="group").summary_rows(fns=fns))

    assert_parity(snapshot, all_frame_constructors, render)


@pytest.mark.parametrize(
    "groups",
    [
        pytest.param(["a", "", "a"], id="empty-string"),
        pytest.param(["a", None, "a"], id="missing"),
        pytest.param([1, 0, 1], id="integers"),
        pytest.param([True, False, True], id="booleans"),
        pytest.param([date(2024, 1, 1), date(2024, 1, 2), date(2024, 1, 1)], id="dates"),
    ],
)
def test_summary_rows_every_group_key_snap(
    snapshot, all_frame_constructors: list[DataFrameConstructor], groups: list
):
    # Every group gets its summary row, whatever its key (#1049)
    def render(constructor: DataFrameConstructor) -> str:
        df = constructor({"g": groups, "x": [1, 2, 3]})
        fns = by_backend(
            df,
            pandas={"Total": lambda df: pd.Series({"x": df["x"].sum()})},
            polars={"Total": pl.col("x").sum()},
            pyarrow={"Total": pyarrow_summary(pc.sum, ["x"])},
            narwhals={"Total": lambda df: df.select(nw.col("x").sum())},
        )
        html = render_only_body(GT(df, groupname_col="g").summary_rows(fns=fns))
        assert html.count(">Total<") == 2
        return html

    assert_parity(snapshot, all_frame_constructors, render)


def test_summary_rows_narwhals_expr_matches_polars(frame_constructor: DataFrameConstructor):
    data = {"group": ["A", "A", "B", "B"], "x": [1, 2, 3, 4], "y": [10, 20, 30, 40]}

    def render(df, fns: dict) -> str:
        return render_only_body(GT(df, groupname_col="group").summary_rows(fns=fns))

    expected = render(
        pl.DataFrame(data), {"Sum": pl.col("x", "y").sum(), "Average": pl.col("x", "y").mean()}
    )
    fns = {"Sum": nw.col("x", "y").sum(), "Average": nw.col("x", "y").mean()}

    assert render(frame_constructor(data), fns) == expected


def test_grand_summary_rows_narwhals_expr_matches_polars(frame_constructor: DataFrameConstructor):
    data = {"a": [1, 2, 3], "b": [4, 5, 6]}

    def render(df, fns: dict) -> str:
        return render_only_body(GT(df).grand_summary_rows(fns=fns))

    expected = render(pl.DataFrame(data), {"Average": pl.all().mean(), "Maximum": pl.all().max()})
    fns = {"Average": nw.all().mean(), "Maximum": nw.all().max()}

    assert render(frame_constructor(data), fns) == expected


def test_summary_rows_narwhals_expr_output_not_a_column(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"group": ["A", "B"], "x": [1, 2]})

    res = (
        GT(df, groupname_col="group")
        .summary_rows(fns={"Total": nw.col("x").sum().alias("t")}, missing_text="N/A")
        .grand_summary_rows(fns={"Total": nw.col("x").sum().alias("t")}, missing_text="N/A")
    )
    html = render_only_body(res)

    assert re.findall(r'summary_row">([^<]*)</td>', html) == ["N/A"] * 3


def test_summary_rows_with_rowname_snap(snapshot):
    df = pd.DataFrame(
        {"group": ["A", "A", "B", "B"], "row": ["a1", "a2", "b1", "b2"], "x": [1, 2, 3, 4]}
    )

    res = GT(df, rowname_col="row", groupname_col="group").summary_rows(
        fns={"Sum": lambda df: df.sum(numeric_only=True)}
    )

    assert_rendered_body(snapshot, res)


def test_summary_rows_with_groups_param():
    df = pd.DataFrame(
        {
            "group": ["A", "A", "B", "B", "C", "C"],
            "x": [1, 2, 3, 4, 5, 6],
        }
    )

    res = GT(df, groupname_col="group").summary_rows(
        fns={"Sum": lambda df: df.sum(numeric_only=True)},
        groups=["A", "C"],
    )
    html = render_only_body(res)

    # Group A and C should have summary rows
    assert html.count("gt_summary_row") > 0
    # Should not have summary row values for group B (sum would be 7)
    assert "gt_first_summary_row" in html


def test_summary_rows_side_top():
    df = pd.DataFrame({"group": ["A", "A"], "x": [1, 2]})

    res = GT(df, groupname_col="group").summary_rows(
        fns={"Sum": lambda df: df.sum(numeric_only=True)},
        side="top",
    )
    html = render_only_body(res)

    assert "gt_summary_row" in html
    assert "gt_last_summary_row_top" in html


def test_summary_rows_with_fmt(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"group": ["A", "A"], "x": [1, 3]})
    average = by_backend(
        df,
        pandas=mean_expr,
        polars=pl.col("x").mean(),
        pyarrow=pyarrow_summary(pc.mean, ["x"]),
        narwhals=lambda df: df.select(nw.col("x").mean()),
    )

    res = GT(df, groupname_col="group").summary_rows(
        fns={"Average": average},
        fmt=vals.fmt_integer,
    )
    html = render_only_body(res)

    assert 'gt_summary_row">2</td>' in html
    assert 'gt_summary_row">2.0</td>' not in html


def test_summary_rows_with_missing_text():
    df = pd.DataFrame({"group": ["A", "A"], "x": [1, 2], "non_numeric": ["a", "b"]})

    res = GT(df, groupname_col="group").summary_rows(
        fns={"Sum": lambda df: df.sum(numeric_only=True)},
        missing_text="N/A",
    )
    html = render_only_body(res)

    assert "N/A" in html


@pytest.mark.parametrize("fmt", [None, vals.fmt_number])
def test_summary_rows_missing_value_shows_missing_text(
    frame_constructor: DataFrameConstructor, fmt
):
    # Group B has no values in `x`, so its mean is missing (None, NaN or pd.NA by backend)
    df = frame_constructor({"group": ["A", "A", "B"], "x": [1.0, 3.0, None]})
    average = by_backend(
        df,
        pandas=mean_expr,
        polars=pl.col("x").mean(),
        pyarrow=pyarrow_summary(pc.mean, ["x"]),
        narwhals=lambda df: df.select(nw.col("x").mean()),
    )

    res = GT(df, groupname_col="group").summary_rows(
        fns={"Average": average}, fmt=fmt, missing_text="N/A"
    )
    html = render_only_body(res)

    assert re.findall(r'gt_summary_row">([^<]*)</td>', html) == [
        "2.0" if fmt is None else "2.00",
        "N/A",
    ]
    assert "Average & N/A" in res.as_latex()


def test_grand_summary_rows_missing_value_shows_missing_text(
    frame_constructor: DataFrameConstructor,
):
    df = frame_constructor({"x": [1.5, 3.5], "y": [None, None]})
    maximum = by_backend(
        df,
        pandas=max_expr,
        # Older Polars can't take the max of an all-null (`Null` dtype) column
        polars=pl.col("x", "y").cast(pl.Float64).max(),
        pyarrow=pyarrow_summary(pc.max, ["x", "y"]),
        narwhals=lambda df: df.select(nw.col("x", "y").cast(nw.Float64).max()),
    )

    res = GT(df).grand_summary_rows(fns={"Max": maximum})
    html = render_only_body(res)

    assert re.findall(r'gt_grand_summary_row">([^<]*)</td>', html) == ["3.5", "---"]


def test_summary_rows_raises_no_groups():
    df = pd.DataFrame({"x": [1, 2]})

    with pytest.raises(ValueError) as exc_info:
        GT(df).summary_rows(fns={"Sum": lambda df: df.sum(numeric_only=True)})

    assert "requires row groups" in exc_info.value.args[0]


@pytest.mark.parametrize("groups", [None, "A"])
def test_summary_rows_table_without_rows(
    frame_constructor: DataFrameConstructor, groups: str | None
):
    df = frame_constructor({"group": ["A"], "x": [1]})[:0]

    res = GT(df, groupname_col="group").summary_rows(fns={"Sum": lambda df: df}, groups=groups)

    assert "<td" not in render_only_body(res)


def test_summary_rows_raises_columns_not_implemented():
    df = pd.DataFrame({"group": ["A", "A"], "x": [1, 2]})

    with pytest.raises(NotImplementedError) as exc_info:
        GT(df, groupname_col="group").summary_rows(
            fns={"Sum": lambda df: df.sum(numeric_only=True)},
            columns="x",
        )

    assert "does not support column selection" in exc_info.value.args[0]


def test_summary_rows_with_style():
    df = pd.DataFrame({"group": ["A", "A"], "x": [1, 2], "y": [3, 4]})

    res = (
        GT(df, groupname_col="group")
        .summary_rows(
            fns={"Sum": lambda df: df.sum(numeric_only=True)},
            fmt=vals.fmt_integer,
        )
        .tab_style(
            style=[style.text(color="red")],
            locations=loc.summary(),
        )
    )
    html = render_only_body(res)

    assert "color: red;" in html
    assert "gt_summary_row" in html


def test_summary_rows_with_stub_style():
    df = pd.DataFrame({"group": ["A", "A"], "row": ["r1", "r2"], "x": [1, 2]})

    res = (
        GT(df, rowname_col="row", groupname_col="group")
        .summary_rows(
            fns={"Sum": lambda df: df.sum(numeric_only=True)},
        )
        .tab_style(
            style=[style.text(weight="bold")],
            locations=loc.summary_stub(),
        )
    )
    html = render_only_body(res)

    assert "font-weight: bold;" in html
    assert "gt_summary_row" in html


def test_summary_rows_loc_groups_as_list():
    """loc.summary(groups=[...]) with a list of group names hits the else branch."""
    df = pd.DataFrame(
        {"group": ["A", "A", "B", "B"], "row": ["r1", "r2", "r3", "r4"], "x": [1, 2, 3, 4]}
    )
    res = (
        GT(df, rowname_col="row", groupname_col="group")
        .summary_rows(
            fns={"Sum": lambda df: df.sum(numeric_only=True)},
        )
        .tab_style(
            style=[style.text(color="blue")],
            locations=loc.summary(groups=["A", "B"]),
        )
    )
    html = render_only_body(res)
    assert "color: blue;" in html


def test_summary_stub_loc_groups_as_list():
    """loc.summary_stub(groups=[...]) with a list of group names hits the else branch."""
    df = pd.DataFrame(
        {"group": ["A", "A", "B", "B"], "row": ["r1", "r2", "r3", "r4"], "x": [1, 2, 3, 4]}
    )
    res = (
        GT(df, rowname_col="row", groupname_col="group")
        .summary_rows(
            fns={"Sum": lambda df: df.sum(numeric_only=True)},
        )
        .tab_style(
            style=[style.text(weight="bold")],
            locations=loc.summary_stub(groups=["A", "B"]),
        )
    )
    html = render_only_body(res)
    assert "font-weight: bold;" in html


@pytest.mark.parametrize("method", ["summary_rows", "grand_summary_rows"])
def test_summary_rows_same_label_keeps_other_columns(method: str):
    df = pl.DataFrame({"g": ["a", "a"], "x": [1000, 2000], "y": [3, 4]})
    gt = GT(df, groupname_col="g")

    gt = getattr(gt, method)(fns={"Total": pl.col("x").sum()}, fmt=vals.fmt_integer)
    gt = getattr(gt, method)(fns={"Total": pl.col("y").sum()})
    html = render_only_body(gt)

    assert ">3,000</td>" in html
    assert ">7</td>" in html
    assert "3,000" in gt.as_latex()


def _text_summary(method: str, text: str, fmt: Any = None) -> GT:
    # The row "x" and the summary row "Max" show the same values
    df = pl.DataFrame({"g": ["a"], "r": ["x"], "who": [text], "n": [3]})
    gt = GT(df, rowname_col="r", groupname_col="g")
    return getattr(gt, method)(fns={"Max": pl.col("who", "n").max()}, fmt=fmt)


def _body_and_summary_cells(html: str) -> tuple[list[str], list[str]]:
    rows = re.findall(r"<tr[ >].*?</tr>", html, re.DOTALL)
    cells = [re.findall(r"<td[^>]*>(.*?)</td>", row, re.DOTALL) for row in rows]
    body, summary = [row for row in cells if len(row) == 2]
    return body, summary


@pytest.mark.parametrize("method", ["summary_rows", "grand_summary_rows"])
@pytest.mark.parametrize(
    "text, escaped",
    [("<Ann> & co &lt;", "&lt;Ann&gt; &amp; co &amp;lt;"), ("Ann", "Ann")],
    ids=["markup", "ordinary"],
)
def test_summary_rows_unformatted_text_is_escaped(method: str, text: str, escaped: str):
    gt = _text_summary(method, text)

    for rendered_html in [gt.as_raw_html(), render_parts(gt)[0]]:
        body, summary = _body_and_summary_cells(rendered_html)
        assert summary == body == [escaped, "3"]

    body, summary = [
        [cell.strip(" *") for cell in line.strip("|").split("|")[1:]]
        for line in gt.as_markdown().splitlines()
        if re.match(r"\| *\**(x|Max)\b", line)
    ]
    assert summary == body

    groups = json.loads(gt.as_gridwell())["table"]["tbody"]
    (summary_row,) = [row for group in groups for row in group["summary_rows"]]
    assert "".join(node["value"] for node in summary_row["cells"][1]["content"]) == text


@pytest.mark.parametrize("method", ["summary_rows", "grand_summary_rows"])
def test_summary_rows_unformatted_text_latex(method: str):
    latex = _text_summary(method, "<Ann> & co &lt;").as_latex()

    # Once in the body and once in the summary row
    assert latex.count(r"\textless{}Ann\textgreater{} \& co \&lt; & 3") == 2


@pytest.mark.parametrize("method", ["summary_rows", "grand_summary_rows"])
@pytest.mark.parametrize(
    "missing_text, in_html, in_latex",
    [
        ("<NA>", "&lt;NA&gt;", r"\textless{}NA\textgreater{}"),
        (md("**none**"), "<strong>none</strong>", r"\textbf{none}"),
        (html("&mdash;"), "&mdash;", "—"),
    ],
    ids=["text", "md", "html"],
)
def test_summary_rows_missing_text_markup(
    method: str, missing_text: Any, in_html: str, in_latex: str
):
    gt = GT(pl.DataFrame({"g": ["a"], "who": ["Ann"], "n": [3]}), groupname_col="g")
    gt = getattr(gt, method)(fns={"Max": pl.col("n").max()}, missing_text=missing_text)

    _, summary = _body_and_summary_cells(gt.as_raw_html())
    assert summary == [in_html, "3"]
    assert f"Max & {in_latex} & 3" in gt.as_latex()


@pytest.mark.parametrize("method", ["summary_rows", "grand_summary_rows"])
def test_summary_rows_formatted_html_is_kept(method: str):
    gt = _text_summary(method, "Ann", fmt=lambda x: [html(f"<b>{x[0]}</b>").to_html()])

    _, summary = _body_and_summary_cells(gt.as_raw_html())
    assert summary == ["<b>Ann</b>", "<b>3</b>"]


def test_summary_styles_reach_only_their_groups(frame_constructor: DataFrameConstructor):
    df = frame_constructor(
        {"group": ["A", "A", "B", "B"], "row": ["r1", "r2", "r3", "r4"], "x": [1, 2, 3, 4]}
    )
    total = by_backend(
        df,
        pandas=lambda df: df[["x"]].sum(),
        polars=pl.col("x").sum(),
        pyarrow=pyarrow_summary(pc.sum, ["x"]),
        narwhals=lambda df: df.select(nw.col("x").sum()),
    )
    res = (
        GT(df, rowname_col="row", groupname_col="group")
        .summary_rows(fns={"Sum": total})
        .tab_style(style.text(color="red"), loc.summary(groups="A"))
        .tab_style(style.text(weight="bold"), loc.summary_stub(groups="B"))
    )
    html = render_only_body(res)
    summary_a, summary_b = [
        row for row in re.findall(r"<tr>.*?</tr>", html, re.S) if "gt_summary_row" in row
    ]

    assert "color: red;" in summary_a and "font-weight: bold;" not in summary_a
    assert "color: red;" not in summary_b and "font-weight: bold;" in summary_b


def test_summary_rows_single_group_name():
    # A lone string names one group, rather than being read letter by letter
    df = pl.DataFrame({"g": ["Ford", "Audi"], "x": [1, 2]})
    gt = GT(df, groupname_col="g").summary_rows(fns={"Total": pl.col("x").sum()}, groups="Ford")

    assert list(gt._summary_rows._d) == ["Ford"]


def test_row_group_order_single_group_name():
    df = pl.DataFrame({"g": ["Ford", "Audi"], "x": [1, 2]})
    gt = GT(df, groupname_col="g").row_group_order("Audi")

    assert gt._stub.group_ids == ["Audi", "Ford"]


def _group_sums(df: Any) -> dict[str, Any]:
    total = by_backend(
        df,
        pandas=lambda df: df[["x"]].sum(),
        polars=pl.col("x").sum(),
        pyarrow=pyarrow_summary(pc.sum, ["x"]),
        narwhals=lambda df: df.select(nw.col("x").sum()),
    )
    return {"Sum": total}


def _target_groups(df: Any, method: str, groups: Any) -> list[Any]:
    """Return the ids of the groups that `groups=` targets in a method or location."""
    gt = GT(df, groupname_col="g")
    if method == "row_group_order":
        n_groups = 1 if isinstance(groups, str) else len(groups)
        return gt.row_group_order(groups)._stub.group_ids[:n_groups]
    if method == "summary_rows":
        return list(gt.summary_rows(fns=_group_sums(df), groups=groups)._summary_rows._d)

    location = getattr(loc, method)(groups=groups)
    gt = gt.summary_rows(fns=_group_sums(df)).tab_style(style.fill("red"), location)
    return list(dict.fromkeys(info.grpname for info in gt._styles))


GROUP_LOCATIONS = ["summary", "summary_stub"]
GROUP_METHODS = ["row_group_order", "summary_rows", *GROUP_LOCATIONS]


@pytest.mark.parametrize("method", GROUP_METHODS)
@pytest.mark.parametrize(
    "keys, text",
    [
        ([2021, 2022], "2022"),
        ([1.5, 2.5], "2.5"),
        ([False, True], "True"),
        ([date(2026, 1, 1), date(2026, 1, 2)], "2026-01-02"),
    ],
    ids=["int", "float", "bool", "date"],
)
def test_group_ids_as_text(
    frame_constructor: DataFrameConstructor, method: str, keys: list[Any], text: str
):
    df = frame_constructor({"g": keys, "x": [1, 2]})

    for groups in (text, [text], [keys[1]]):
        assert _target_groups(df, method, groups) == [keys[1]]


@pytest.mark.parametrize("method", GROUP_METHODS)
@pytest.mark.parametrize(
    "keys, text, expected",
    [
        # An id that is exactly the text comes before a number's text
        ([1, "1"], "1", "1"),
        ([np.False_, np.True_], "True", np.True_),
    ],
    ids=["mixed", "np.bool"],
)
def test_group_ids_as_text_in_object_column(method: str, keys: list[Any], text: str, expected: Any):
    df = pd.DataFrame({"g": pd.Series(keys, dtype=object), "x": [1, 2]})

    assert _target_groups(df, method, text) == [expected]


@pytest.mark.parametrize("method", GROUP_METHODS)
@pytest.mark.parametrize("text", ["missing", "None"])
def test_group_ids_as_text_unknown(method: str, text: str):
    df = pl.DataFrame({"g": [1, None], "x": [1, 2]})

    if method == "row_group_order":
        with pytest.raises(KeyError, match=text):
            _target_groups(df, method, text)
    else:
        assert _target_groups(df, method, text) == []


@pytest.mark.parametrize("location", GROUP_LOCATIONS)
def test_summary_loc_group_without_summary_rows(location: str):
    # Group "1" has no summary rows, so nothing is styled, not even those of group 1
    df = pd.DataFrame({"g": pd.Series([1, "1"], dtype=object), "x": [1, 2]})
    gt = (
        GT(df, groupname_col="g")
        .summary_rows(fns=_group_sums(df), groups=[1])
        .tab_style(style.fill("red"), getattr(loc, location)(groups="1"))
    )
    assert gt._styles == []


def test_summary_rows_group_near_equal_float():
    # Compared with `==`, NumPy rounds the second group to float32, where it equals the first
    df = pd.DataFrame({"g": pd.Series([np.float32(1.0), 1.00000001], dtype=object), "x": [10, 90]})
    gt = GT(df, groupname_col="g").summary_rows(
        fns={"Sum": lambda df: df[["x"]].sum()}, groups="1.0"
    )
    rows = re.findall(r"<tr>.*?</tr>", render_only_body(gt), re.S)
    summary = "".join(row for row in rows if "gt_summary_row" in row)

    assert ">10</td>" in summary
    assert ">90</td>" not in summary


@pytest.mark.parametrize("output", ["as_raw_html", "as_gridwell", "as_text"])
def test_group_ids_as_text_render(output: str):
    df = pl.DataFrame({"g": [2021, 2022, 2021], "x": [1, 2, 4]})

    def render(group: Any) -> str:
        gt = (
            GT(df, groupname_col="g", id="tbl")
            .row_group_order([group])
            .summary_rows(fns=_group_sums(df), groups=[group])
            .tab_style(style.fill("red"), loc.summary(groups=[group]))
            .tab_style(style.fill("blue"), loc.summary_stub(groups=[group]))
        )
        return getattr(gt, output)()

    assert render("2022") == render(2022)
