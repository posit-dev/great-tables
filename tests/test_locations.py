import re
import sys
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from enum import Enum, IntEnum
from typing import Any

import narwhals.selectors as ncs
import narwhals.stable.v2 as nw
import numpy as np
import pandas as pd
import polars as pl
import polars.selectors as cs
import pyarrow as pa
import pyarrow.compute as pc
import pytest
from great_tables import GT, _locations, _styles, from_column, loc, stub, style
from great_tables._gt_data import Spanners
from great_tables._locations import (
    CellPos,
    LocBody,
    LocColumnLabels,
    LocSpannerLabels,
    LocRowGroups,
    LocSpannerLabels,
    LocStub,
    LocTitle,
    LocGrandSummaryStub,
    LocGrandSummary,
    LocSummary,
    LocSummaryStub,
    RowSelectExpr,
    resolve,
    resolve_cols_i,
    resolve_rows_i,
    resolve_vector_i,
    set_style,
)
from great_tables._styles import CellStyleFill, CellStyleText, FromColumn
from tests.utils import DataFrameConstructor, by_backend


def test_resolve_vector_i():
    assert resolve_vector_i(["x", "a"], ["a", "b", "x"], "") == [0, 2]


def test_resolve_vector_i_raises():
    with pytest.raises(NotImplementedError) as exc_info:
        resolve_vector_i([1, 2], ["a", "b", "x"], "")

    assert "Selecting entries currently requires a list of strings." in exc_info.value.args[0]


def test_resolve_cols_i_gt_data(frame_constructor: DataFrameConstructor):
    gt = GT(frame_constructor({"a": [], "b": [], "x": []}))
    assert resolve_cols_i(gt, ["x", "a"]) == [("x", 2), ("a", 0)]


def test_resolve_cols_i_polars_in_list():
    gt = GT(pl.DataFrame({"a": [], "b": [], "x": []}))
    assert resolve_cols_i(gt, [pl.col("x"), "a"]) == [("x", 2), ("a", 0)]


def test_resolve_cols_i_strings(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"a": [], "b": [], "x": []})
    assert resolve_cols_i(df, ["x", "a"]) == [("x", 2), ("a", 0)]


def test_resolve_cols_i_ints(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"a": [], "b": [], "x": []})
    assert resolve_cols_i(df, [-1, 0]) == [("x", 2), ("a", 0)]


def test_resolve_cols_i_raises():
    df = pd.DataFrame(columns=["a", "b", "x"])
    assert resolve_cols_i(df, [-1, 0]) == [("x", 2), ("a", 0)]


def test_resolve_rows_i_gt_data(frame_constructor: DataFrameConstructor):
    gt = GT(frame_constructor({"x": ["a", "b", "c"]}), rowname_col="x")
    assert resolve_rows_i(gt, ["b", "a"]) == [("a", 0), ("b", 1)]


def test_resolve_rows_i_gt_data_nothing():
    gt = GT(pd.DataFrame({"x": ["a", "b", "c"]}), rowname_col="x")
    assert resolve_rows_i(gt, null_means="nothing") == []


@pytest.mark.parametrize("s, resolved", [("x", [("x", 1)]), ("a", [("a", 0), ("a", 2)])])
def test_resolve_rows_i_string(s, resolved):
    assert resolve_rows_i(["a", "x", "a", "b"], s) == resolved


def test_resolve_rows_i_strings():
    assert resolve_rows_i(["a", "x", "a", "b"], ["x", "a"]) == [("a", 0), ("x", 1), ("a", 2)]


@pytest.mark.parametrize("i, resolved", [(0, [("a", 0)]), (-1, [("b", 3)])])
def test_resolve_rows_i_int(i, resolved):
    assert resolve_rows_i(["a", "x", "a", "b"], i) == resolved


def test_resolve_rows_i_ints():
    assert resolve_rows_i(["a", "x", "a", "b"], [0, -1]) == [("a", 0), ("b", 3)]


def test_resolve_rows_i_positions_out_of_order_repeated_or_out_of_range():
    rows = [3, 9, -4, 3, -9]
    assert resolve_rows_i(["a", "x", "a", "b"], rows) == [("a", 0), ("b", 3)]


def test_resolve_rows_i_positions_do_not_look_at_names():
    # (A list can't be looked up among names)
    assert resolve_rows_i([["a"], ["b"]], [1]) == [(["b"], 1)]


def test_resolve_rows_i_int_enum_with_its_own_int():
    class Row(IntEnum):
        FIRST = 0

        def __int__(self):
            return self.value + 1

    assert resolve_rows_i(["a", "b"], Row.FIRST) == [("a", 0)]


@pytest.mark.parametrize("rows", [3, [3, -1], "r3", ["r3", 0]])
def test_resolve_rows_i_only_checks_types_of_names_for_unmatched_text(
    monkeypatch: pytest.MonkeyPatch, rows: RowSelectExpr
):
    """Choosing a row in each of many calls shouldn't check the type of every row's name."""
    checked = []

    class CountChecks(type):
        def __instancecheck__(cls, instance: object) -> bool:
            checked.append(instance)
            return False

    class Counted(metaclass=CountChecks):
        pass

    monkeypatch.setattr(_locations, "Number", Counted)
    names = [f"r{i}" for i in range(10)]
    assert ("r3", 3) in resolve_rows_i(names, rows)
    assert checked == []

    # (Text that no name is could still be that of a number or date)
    resolve_rows_i(names, "2024")
    assert checked


def test_resolve_rows_i_bools_are_a_mask():
    # (Not the positions 0 and 1)
    assert resolve_rows_i(["a", "x", "a", "b"], [False, True, True, False]) == [("x", 1), ("a", 2)]
    assert resolve_rows_i(["a", "x"], [False, False]) == []
    # (`None` leaves its row unselected, as in a function's mask)
    assert resolve_rows_i(["a", "x", "a", "b"], [True, None, False, True]) == [("a", 0), ("b", 3)]


@pytest.mark.parametrize(
    "rows",
    [
        pytest.param([np.False_, np.True_, np.True_, np.False_], id="numpy-bools"),
        pytest.param(np.array([False, True, True, False]), id="numpy-bool-array"),
        pytest.param([np.int64(1), np.int64(2)], id="numpy-ints"),
        pytest.param(np.array([1, 2]), id="numpy-int-array"),
    ],
)
def test_resolve_rows_i_numpy_rows(rows):
    assert resolve_rows_i(["a", "x", "a", "b"], rows) == [("x", 1), ("a", 2)]


@pytest.mark.parametrize(
    "rows, resolved",
    [
        pytest.param(np.int64(1), [("x", 1)], id="numpy-int"),
        pytest.param(np.str_("b"), [("b", 3)], id="numpy-str"),
        pytest.param(np.True_, [("a", 0), ("x", 1), ("a", 2), ("b", 3)], id="numpy-true"),
        pytest.param(np.False_, [], id="numpy-false"),
    ],
)
def test_resolve_rows_i_numpy_scalar(rows, resolved):
    # (e.g. `rows=df["x"].argmax()`, an `np.int64`)
    assert resolve_rows_i(["a", "x", "a", "b"], rows) == resolved


def test_resolve_rows_i_without_numpy(monkeypatch: pytest.MonkeyPatch):
    # NumPy is optional: with it blocked, `import numpy` raises and `get_numpy()` is None
    monkeypatch.setitem(sys.modules, "numpy", None)
    assert resolve_rows_i(["a", "x", "a", "b"], [False, True, True, False]) == [("x", 1), ("a", 2)]
    assert resolve_rows_i(["a", "x", "a", "b"], [1, "b"]) == [("x", 1), ("b", 3)]


@pytest.mark.parametrize(
    "rows, message",
    [
        ([True, False], "each of the table's 4 rows, not 2"),
        ([True, False, True, False, True], "each of the table's 4 rows, not 5"),
        ([True, 2, False, False], r"`True`, `False` or `None` .*, not 2 \(as in"),
        (["x", True, False, False], r"`True`, `False` or `None` .*, not 'x' \(as in"),
        ([True, pd.NA, False, False], r"`True`, `False` or `None` .*, not <NA> \(as in"),
        ([1.5], r"not \[1\.5\]"),
        ([None], r"not \[None\]"),
    ],
)
def test_resolve_rows_i_bools_raises(rows: list, message: str):
    with pytest.raises(ValueError, match=message):
        resolve_rows_i(["a", "x", "a", "b"], rows)


def test_tab_style_rows_mask(frame_constructor: DataFrameConstructor):
    from great_tables import loc, style

    gt = GT(frame_constructor({"x": [1, 2, 3]})).tab_style(
        style.fill("red"), loc.body(rows=[False, True, True])
    )
    assert [info.rownum for info in gt._styles] == [1, 2]


@pytest.mark.parametrize(
    "mask",
    [
        pytest.param(lambda D: [False, True, True], id="list"),
        pytest.param(lambda D: [np.False_, np.True_, np.True_], id="numpy-bools"),
        pytest.param(lambda D: np.array([False, True, True]), id="numpy-array"),
        pytest.param(lambda D: pl.Series([False, True, True]), id="polars-series-any-frame"),
    ],
)
def test_tab_style_rows_callable_mask(frame_constructor: DataFrameConstructor, mask):
    from great_tables import loc, style

    gt = GT(frame_constructor({"x": [1, 2, 3]})).tab_style(style.fill("red"), loc.body(rows=mask))
    assert [info.rownum for info in gt._styles] == [1, 2]


@pytest.mark.parametrize(
    "mask, error",
    [
        ([True, False], "each of the table's 3 rows, not 2"),
        ([], "each of the table's 3 rows, not 0"),
        ([True, 1, False], "If you select rows using a callable"),
        ([1, 2], "If you select rows using a callable"),
        (["a", "b"], "If you select rows using a callable"),
        ((True, False, True), "If you select rows using a callable"),
        ("x", "If you select rows using a callable"),
    ],
)
def test_resolve_rows_i_callable_mask_raises(
    frame_constructor: DataFrameConstructor, mask: object, error: str
):
    gt = GT(frame_constructor({"x": [1, 2, 3]}))
    with pytest.raises(ValueError, match=error):
        resolve_rows_i(gt, lambda D: mask)


@pytest.mark.parametrize("df", [pd.DataFrame({"x": [1, 2, 3]}), pa.table({"x": [1, 2, 3]})])
def test_resolve_rows_i_callable_polars_expr_needs_polars_frame(df):
    with pytest.raises(ValueError, match="If you select rows using a callable"):
        resolve_rows_i(GT(df), lambda D: pl.col("x") > 1)


@pytest.mark.parametrize(
    "df",
    [
        pd.DataFrame({"x": [1, 2, 3]}),
        pa.table({"x": [1, 2, 3]}),
        nw.from_native(pl.DataFrame({"x": [1, 2, 3]})),
    ],
)
def test_polars_expr_needs_polars_frame(df):
    gt = GT(df)
    error = "A Polars expression selects from a Polars DataFrame"

    with pytest.raises(ValueError, match=error):
        resolve_rows_i(gt, pl.col("x") > 1)
    with pytest.raises(ValueError, match=error):
        gt.tab_style(style.fill("red"), loc.body(mask=pl.col("x") > 1))


@pytest.mark.parametrize(
    "mask",
    [
        pytest.param(lambda D: [True, None, False], id="list"),
        pytest.param(lambda D: np.array([True, None, False], dtype=object), id="numpy-array"),
    ],
)
def test_resolve_rows_i_callable_mask_missing_is_unselected(
    frame_constructor: DataFrameConstructor, mask
):
    gt = GT(frame_constructor({"x": [1, 2, 3]}))
    assert [ii for _, ii in resolve_rows_i(gt, mask)] == [0]


def test_resolve_rows_i_callable_mask_of_empty_table(frame_constructor: DataFrameConstructor):
    gt = GT(frame_constructor({"x": []}))
    assert resolve_rows_i(gt, lambda D: []) == []


def test_resolve_rows_i_callable_mask_of_one_polars_row():
    # (Not handed to polars' `select()`, which reads a list as one column per item)
    gt = GT(pl.DataFrame({"x": [1]}))
    assert resolve_rows_i(gt, lambda D: [True]) == [(None, 0)]
    assert resolve_rows_i(gt, lambda D: [False]) == []
    with pytest.raises(ValueError, match="each of the table's 1 rows, not 2"):
        resolve_rows_i(gt, lambda D: [True, True])


def test_resolve_rows_i_polars_expr():
    gt = GT(pl.DataFrame({"x": ["a", "b", "c"]}), rowname_col="x")
    assert resolve_rows_i(gt, pl.col("x").is_in(["a", "b"])) == [("a", 0), ("b", 1)]


@pytest.mark.parametrize(
    ("x", "expr", "expected"),
    [
        pytest.param([1, 2, 3], nw.col("x") > 1, [1, 2], id="some"),
        # (A missing value leaves its row unselected, as `pd.NA` on nullable pandas)
        pytest.param([1, None, 3], nw.col("x") > 0, [0, 2], id="missing"),
        # (An aggregation broadcasts to every row)
        pytest.param([1, 2, 3], nw.col("x") == nw.col("x").max(), [2], id="broadcast"),
    ],
)
def test_resolve_rows_i_narwhals_expr(
    frame_constructor: DataFrameConstructor, x: list, expr: nw.Expr, expected: list[int]
):
    gt = GT(frame_constructor({"x": x}))
    assert [ii for _, ii in resolve_rows_i(gt, expr)] == expected


def test_resolve_rows_i_narwhals_expr_not_boolean_raises(frame_constructor: DataFrameConstructor):
    gt = GT(frame_constructor({"x": [1, 2, 3]}))
    with pytest.raises(ValueError, match="A Narwhals expression in `rows=` must give one boolean"):
        resolve_rows_i(gt, nw.col("x"))


def test_resolve_rows_i_func_expr(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"x": ["a", "b", "c"]})
    rows = by_backend(
        df,
        pandas=lambda D: D["x"].isin(["a", "b"]),
        polars=lambda D: D["x"].is_in(["a", "b"]),
        pyarrow=lambda D: pc.is_in(D["x"], value_set=pa.array(["a", "b"])),
        narwhals=lambda D: D["x"].is_in(["a", "b"]),
    )
    assert resolve_rows_i(GT(df, rowname_col="x"), rows) == [("a", 0), ("b", 1)]


def test_resolve_rows_i_func_expr_polars_returning_expr():
    gt = GT(pl.DataFrame({"x": ["a", "b", "c"]}), rowname_col="x")
    assert resolve_rows_i(gt, lambda D: pl.col("x").is_in(["a", "b"])) == [("a", 0), ("b", 1)]


@pytest.mark.parametrize("missing", [None, float("nan"), pd.NA], ids=["none", "nan", "pd-na"])
def test_resolve_rows_i_func_expr_pandas_object_mask_with_missing(missing: object):
    gt = GT(pd.DataFrame({"x": ["a", "b", "c"]}), rowname_col="x")
    mask = pd.Series([True, missing, False], dtype=object)
    assert resolve_rows_i(gt, lambda D: mask) == [("a", 0)]


def test_tab_style_rows_native_selector(frame_constructor: DataFrameConstructor):
    from great_tables import loc, style

    df = frame_constructor({"x": [1.5, 2.5, 3.5]})

    if isinstance(df, (pd.DataFrame, nw.DataFrame)):

        def rows(df):
            return df["x"] > 2

    if isinstance(df, pl.DataFrame):
        rows = pl.col("x") > 2

    if isinstance(df, pa.Table):

        def rows(tbl):
            # a ChunkedArray, since Table columns are chunked
            return pa.compute.greater(tbl["x"], 2)

    gt = GT(df).tab_style(style.fill("red"), loc.body(columns="x", rows=rows))
    assert [x.rownum for x in gt._styles] == [1, 2]
    assert gt.as_raw_html().count("background-color: red;") == 2


@pytest.mark.parametrize(
    "values",
    [
        pytest.param([4, 5, 6], id="ints"),
        pytest.param([4, None, 6], id="ints-with-null"),
        pytest.param([1.5, float("nan"), 3.5], id="floats-with-nan"),
    ],
)
def test_resolve_rows_i_func_expr_return_non_bool_series(
    frame_constructor: DataFrameConstructor, values: list[float | None]
):
    df = frame_constructor({"x": ["a", "b", "c"]})
    rows = by_backend(
        df,
        pandas=lambda D: pd.Series(values),
        polars=lambda D: pl.Series(values),
        pyarrow=lambda D: pa.array(values),
    )
    with pytest.raises(ValueError) as exc_info:
        resolve_rows_i(GT(df, rowname_col="x"), rows)

    assert exc_info.value.args[0] == (
        "If you select rows using a callable, it must take a DataFrame, and return a boolean "
        "Series (or a list or NumPy array of booleans)."
    )


@pytest.mark.parametrize("bad_expr", [(4, 5, 6), {7, 8, 9}, {"col1": 1, "col2": 2, "col3": 3}])
def test_resolve_rows_i_raises(bad_expr):
    gt = GT(pd.DataFrame({"x": ["a", "b", "c"]}), rowname_col="x")
    with pytest.raises(NotImplementedError) as exc_info:
        resolve_rows_i(gt, bad_expr)

    expected = exc_info.value.args[0]
    assert "Currently, rows can only be selected using these approaches:" in expected
    assert "a list of integers" in expected
    assert "a polars expression" in expected
    assert "a callable that takes a DataFrame and returns a boolean Series" in expected


# Resolve Loc tests --------------------------------------------------------------------------------


def test_resolve_loc_body(frame_constructor: DataFrameConstructor):
    gt = GT(frame_constructor({"x": [1, 2], "y": [3, 4]}))

    cells = resolve(LocBody(["x"], [-1]), gt)

    assert isinstance(cells, list)
    assert len(cells) == 1
    assert isinstance(cells[0], CellPos)

    pos = cells[0]

    assert pos.column == 0
    assert pos.row == 1
    assert pos.colname == "x"


def test_resolve_loc_spanners_label_single():
    spanners = Spanners.from_ids(["a", "b"])
    loc = LocSpannerLabels(ids="a")

    new_loc = resolve(loc, spanners)

    assert new_loc.ids == ["a"]


@pytest.mark.parametrize(
    "expr",
    [
        ["a", "c"],
        cs.by_name("a", "c"),
    ],
)
def test_resolve_loc_spanners_label(expr):
    # note that this essentially a no-op
    ids = ["a", "b", "c"]

    spanners = Spanners.from_ids(ids)
    loc = LocSpannerLabels(ids=expr)

    new_loc = resolve(loc, spanners)

    assert new_loc.ids == ["a", "c"]


def test_resolve_loc_spanner_label_error_missing():
    # note that this essentially a no-op
    ids = ["a", "b", "c"]

    spanners = Spanners.from_ids(ids)
    loc = LocSpannerLabels(ids=["a", "d"])

    with pytest.raises(ValueError):
        resolve(loc, spanners)


@pytest.mark.parametrize(
    "rows, res",
    [
        (2, {"b"}),
        ([2], {"b"}),
        ("b", {"b"}),
        (["a", "c"], {"a", "c"}),
        ([0, 1], {"a"}),
        (None, {"a", "b", "c"}),
    ],
)
def test_resolve_loc_row_groups(frame_constructor: DataFrameConstructor, rows, res):
    df = frame_constructor({"group": ["a", "a", "b", "c"]})
    loc = LocRowGroups(rows=rows)
    new_loc = resolve(loc, GT(df, groupname_col="group"))

    assert isinstance(new_loc, set)
    assert new_loc == res


def test_resolve_loc_row_groups_polars_expr():
    df = pl.DataFrame({"group": ["a", "a", "b", "c"]})
    loc = LocRowGroups(rows=pl.col("group") == "b")

    assert resolve(loc, GT(df, groupname_col="group")) == {"b"}


@pytest.mark.parametrize(
    "rows, res",
    [
        (2, {2}),
        ([2], {2}),
        ("b", {2}),
        (["a", "c"], {0, 1, 3}),
        ([0, 1], {0, 1}),
    ],
)
def test_resolve_loc_stub(frame_constructor: DataFrameConstructor, rows, res):
    df = frame_constructor({"row": ["a", "a", "b", "c"]})
    loc = LocStub(rows=rows)
    new_loc = resolve(loc, GT(df, rowname_col="row"))

    assert isinstance(new_loc, set)
    assert new_loc == res


def test_resolve_loc_stub_polars_expr():
    df = pl.DataFrame({"row": ["a", "a", "b", "c"]})
    loc = LocStub(rows=pl.col("row") == "a")

    assert resolve(loc, GT(df, rowname_col="row")) == {0, 1}


@pytest.mark.parametrize(
    "cols, res",
    [
        (None, [("a", 0), ("b", 1), ("c", 2)]),
        ("b", [("b", 1)]),
        (0, [("a", 0)]),
        (-1, [("c", 2)]),
        (["b"], [("b", 1)]),
        ([0, 2], [("a", 0), ("c", 2)]),
        ([0, -1], [("a", 0), ("c", 2)]),
        (["a", -1], [("a", 0), ("c", 2)]),
        ([], []),
        (lambda col: col in {"a", "c"}, [("a", 0), ("c", 2)]),
    ],
)
def test_resolve_loc_column_labels(frame_constructor: DataFrameConstructor, cols, res):
    df = frame_constructor({"a": [0], "b": [1], "c": [2]})
    loc = LocColumnLabels(columns=cols)

    selected = resolve(loc, GT(df))
    assert selected == res


def test_resolve_loc_column_labels_excludes_stub_and_group(frame_constructor: DataFrameConstructor):
    gt = _stub_gt(frame_constructor)
    assert resolve(LocColumnLabels(), gt) == [("n1", 3), ("n2", 4)]
    assert resolve(LocColumnLabels(columns="a"), gt) == []
    assert resolve(LocColumnLabels(columns="g"), gt) == []


@pytest.mark.parametrize(
    "expr",
    [
        cs.by_name("a"),
        cs.starts_with("a"),
        pl.col("a"),
        [cs.by_name("a"), -1],
    ],
)
def test_resolve_loc_column_labels_polars_selector(expr):
    df = pl.DataFrame({"a": [0], "b": [1], "c": [2]})
    selected = resolve(LocColumnLabels(columns=expr), GT(df))
    if isinstance(expr, list):
        assert selected == [("a", 0), ("c", 2)]
    else:
        assert selected == [("a", 0)]


def test_resolve_loc_column_labels_missing_raises(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"a": [0], "b": [1]})
    with pytest.raises(ValueError, match="no column named 'missing'"):
        resolve(LocColumnLabels(columns="missing"), GT(df))


def test_resolve_loc_column_labels_bad_index_raises():
    with pytest.raises(IndexError):
        resolve(LocColumnLabels(columns=99), GT(pd.DataFrame({"a": [0]})))

    with pytest.raises(pl.exceptions.ColumnNotFoundError):
        resolve(LocColumnLabels(columns=99), GT(pl.DataFrame({"a": [0]})))


def test_tab_style_loc_column_labels(frame_constructor: DataFrameConstructor):
    from great_tables import loc, style

    df = frame_constructor({"a": [1], "b": [2], "c": [3]})
    gt = GT(df).tab_style(style.fill("red"), loc.column_labels(columns=["a", -1]))
    assert [info.colname for info in gt._styles] == ["a", "c"]


@pytest.mark.parametrize(
    "ids, res",
    [
        (None, ["a", "b", "c"]),
        ("b", ["b"]),
        (0, ["a"]),
        (-1, ["c"]),
        (["b"], ["b"]),
        (["a", "b"], ["a", "b"]),
        ([0, -1], ["a", "c"]),
        (["a", -1], ["a", "c"]),
        ([], []),
        (lambda x: x in {"a", "c"}, ["a", "c"]),
        (cs.by_name("a"), ["a"]),
        (cs.starts_with("a"), ["a"]),
        ([cs.by_name("a"), -1], ["a", "c"]),
        (["c", "a"], ["a", "c"]),
        ([cs.by_name("c"), "a"], ["a", "c"]),
        (["a", "a", 0], ["a"]),
        ([cs.by_name("a"), lambda x: x == "b"], ["a", "b"]),
        (np.int64(1), ["b"]),
        (np.array([0, 2]), ["a", "c"]),
    ],
)
def test_resolve_loc_spanner_labels(frame_constructor: DataFrameConstructor, ids, res):
    df = frame_constructor({"w": [0], "x": [1], "y": [2], "z": [3]})
    gt = GT(df).tab_spanner("a", ["w", "x"]).tab_spanner("b", ["y"]).tab_spanner("c", ["z"])
    loc = LocSpannerLabels(ids=ids)

    new_loc = resolve(loc, gt._spanners)
    assert new_loc.ids == res


@pytest.mark.parametrize("bad_ids", ["missing", ["a", "missing"], [cs.by_name("a"), "missing"]])
def test_resolve_loc_spanner_labels_missing_raises(bad_ids):
    spanners = Spanners.from_ids(["a", "b"])
    with pytest.raises(ValueError, match="Cannot find these entries"):
        resolve(LocSpannerLabels(ids=bad_ids), spanners)


def test_resolve_loc_spanner_labels_missing_selector_raises():
    spanners = Spanners.from_ids(["a", "b"])
    with pytest.raises(ValueError, match="names a spanner that doesn't exist"):
        resolve(LocSpannerLabels(ids=cs.by_name("missing")), spanners)


@pytest.mark.parametrize("bad_idx", [99, -99, [0, 99], [cs.by_name("a"), 99]])
def test_resolve_loc_spanner_labels_index_error(bad_idx):
    spanners = Spanners.from_ids(["a", "b"])
    with pytest.raises(IndexError):
        resolve(LocSpannerLabels(ids=bad_idx), spanners)


@pytest.mark.parametrize(
    "bad_expr, exc_type",
    [
        (True, TypeError),
        ([True], TypeError),
        ([1.5], NotImplementedError),
        ({1, 2}, NotImplementedError),
    ],
)
def test_resolve_loc_spanner_labels_invalid_type_raises(bad_expr, exc_type):
    spanners = Spanners.from_ids(["a", "b"])
    with pytest.raises(exc_type):
        resolve(LocSpannerLabels(ids=bad_expr), spanners)


def test_tab_style_loc_spanner_labels(frame_constructor: DataFrameConstructor):
    from great_tables import loc, style

    df = frame_constructor({"x": [1], "y": [2], "z": [3]})
    gt = (
        GT(df)
        .tab_spanner("sp1", ["x", "y"])
        .tab_spanner("sp2", ["z"])
        .tab_style(style.fill("red"), loc.spanner_labels())
    )
    assert gt._styles[0].grpname == ["sp1", "sp2"]

    gt_single = (
        GT(df)
        .tab_spanner("sp1", ["x", "y"])
        .tab_spanner("sp2", ["z"])
        .tab_style(style.fill("red"), loc.spanner_labels(ids="sp2"))
    )
    assert gt_single._styles[0].grpname == ["sp2"]


@pytest.mark.parametrize(
    "cols, rows, expected",
    [
        (
            None,
            None,
            [
                (1, 0, "a"),
                (1, 1, "a"),
                (1, 2, "a"),
                (2, 0, "b"),
                (2, 1, "b"),
                (2, 2, "b"),
            ],
        ),
        ("a", 0, [(1, 0, "a")]),
        (-1, -1, [(2, 2, "b")]),
        (["a", -1], ["r1", -1], [(1, 0, "a"), (1, 2, "a"), (2, 0, "b"), (2, 2, "b")]),
        ([], 0, []),
        ("a", [], []),
        ("a", [False, True, False], [(1, 1, "a")]),
        ("a", True, [(1, 0, "a"), (1, 1, "a"), (1, 2, "a")]),
        ("a", False, []),
        (lambda col: col == "a", lambda df: [True, False, True], [(1, 0, "a"), (1, 2, "a")]),
    ],
)
def test_resolve_loc_body_selections(frame_constructor: DataFrameConstructor, cols, rows, expected):
    df = frame_constructor({"r": ["r1", "r2", "r3"], "a": [1, 2, 3], "b": [4, 5, 6]})
    gt = GT(df, rowname_col="r")

    cells = resolve(LocBody(columns=cols, rows=rows), gt)
    assert [(c.column, c.row, c.colname) for c in cells] == expected


def test_resolve_loc_body_polars_selectors_and_expr():
    df = pl.DataFrame({"r": ["r1", "r2", "r3"], "a": [1, 2, 3], "s": ["x", "y", "z"]})
    gt = GT(df, rowname_col="r")

    cells = resolve(LocBody(columns=cs.numeric(), rows=pl.col("a") > 1), gt)
    assert [(c.column, c.row, c.colname) for c in cells] == [(1, 1, "a"), (1, 2, "a")]


def test_resolve_loc_body_narwhals_selector_skips_stub(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"r": [1, 2], "a": [3, 4], "s": ["x", "y"]})
    gt = GT(df, rowname_col="r")

    cells = resolve(LocBody(columns=ncs.all()), gt)
    assert sorted({c.colname for c in cells}) == ["a", "s"]


def test_resolve_cols_i_stub_and_narwhals_selector(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"s": ["x", "y"], "r": [1, 2], "a": [3, 4]})
    built = GT(df, rowname_col="r")._build_data("html")

    assert resolve_cols_i(built, [stub, ncs.numeric()]) == [("a", 2)]
    assert resolve_cols_i(built, [stub, ncs.numeric()], excl_stub=False) == [("r", 1), ("a", 2)]


def test_resolve_loc_body_mask():
    df = pl.DataFrame({"r": ["r1", "r2", "r3"], "a": [1, 2, 3], "b": [6, 5, 4]})
    gt = GT(df, rowname_col="r")

    cells = resolve(LocBody(mask=cs.numeric().gt(2)), gt)
    assert [(c.column, c.row, c.colname) for c in cells] == [
        (2, 0, "b"),
        (2, 1, "b"),
        (1, 2, "a"),
        (2, 2, "b"),
    ]


@pytest.mark.parametrize(
    "kwargs",
    [
        {"columns": "a", "mask": pl.col("a") > 1},
        {"rows": 0, "mask": pl.col("a") > 1},
    ],
)
def test_resolve_loc_body_mask_with_columns_or_rows_raises(kwargs):
    gt = GT(pl.DataFrame({"a": [1, 2]}))
    with pytest.raises(ValueError, match="Cannot specify the `mask` argument"):
        resolve(LocBody(**kwargs), gt)


def test_resolve_loc_body_mask_of_only_the_stub_selects_nothing():
    # (A mask never selects stub cells)
    gt = GT(pl.DataFrame({"s": ["a", "b"], "x": [1, 2]}), rowname_col="s")
    assert resolve(LocBody(mask=pl.col("s") == "a"), gt) == []


def test_resolve_loc_body_mask_of_no_columns_selects_nothing():
    # (No output columns means no length to compare, so no length error)
    gt = GT(pl.DataFrame({"x": [1, 2]}))
    assert resolve(LocBody(mask=cs.string().is_null()), gt) == []


def test_resolve_loc_body_mask_of_only_the_stub_checks_its_length():
    gt = GT(pl.DataFrame({"s": ["a", "b"], "x": [1, 2]}), rowname_col="s")
    with pytest.raises(ValueError, match="length after applying `mask` differs"):
        resolve(LocBody(mask=pl.col("s").len() > 0), gt)


def test_resolve_loc_body_mask_non_polars_expr_raises():
    gt = GT(pl.DataFrame({"a": [1, 2]}))
    with pytest.raises(ValueError, match="Only Polars or Narwhals expressions can be passed"):
        resolve(LocBody(mask=[True, False]), gt)


def test_resolve_loc_body_narwhals_mask(frame_constructor: DataFrameConstructor):
    # (The same cells, in the same order, as the Polars selector of `test_resolve_loc_body_mask`)
    df = frame_constructor({"r": ["r1", "r2", "r3"], "a": [1, 2, 3], "b": [6, 5, 4]})
    gt = GT(df, rowname_col="r")

    cells = resolve(LocBody(mask=nw.col("a", "b") > 2), gt)
    assert [(c.column, c.row, c.colname) for c in cells] == [
        (2, 0, "b"),
        (2, 1, "b"),
        (1, 2, "a"),
        (2, 2, "b"),
    ]


def test_resolve_loc_body_narwhals_mask_missing_is_unselected(
    frame_constructor: DataFrameConstructor,
):
    gt = GT(frame_constructor({"a": [1, None, 3]}))
    cells = resolve(LocBody(mask=nw.col("a") > 0), gt)
    assert [c.row for c in cells] == [0, 2]


@pytest.mark.parametrize(
    ("mask", "error"),
    [
        (nw.col("a").alias("z") > 1, "extra columns"),
        (nw.col("a").sum() > 1, "length after applying `mask` differs"),
    ],
)
def test_resolve_loc_body_narwhals_mask_raises(
    frame_constructor: DataFrameConstructor, mask: nw.Expr, error: str
):
    gt = GT(frame_constructor({"a": [1, 2]}))
    with pytest.raises(ValueError, match=error):
        resolve(LocBody(mask=mask), gt)


def test_narwhals_exprs_render_as_polars_exprs(frame_constructor: DataFrameConstructor):
    def make(data, F):
        return (
            GT(data, rowname_col="r", id="t")
            .fmt_number(columns="x", rows=F.col("x") > 1, decimals=2)
            .tab_style(style.fill("red"), loc.stub(rows=F.col("x") > 2))
            .tab_style(
                style.text(
                    color=F.when(F.col("x") > 1).then(F.lit("red")).otherwise(F.lit("blue"))
                ),
                loc.body(columns="x"),
            )
            .tab_style(style.text(weight="bold"), loc.body(mask=F.col("x") == 2))
        )

    data = {"r": ["a", "b", "c"], "x": [1, 2, 3]}
    expected = make(pl.DataFrame(data), pl).as_raw_html()
    assert make(frame_constructor(data), nw).as_raw_html() == expected


def test_resolve_loc_body_missing_column_raises(frame_constructor: DataFrameConstructor):
    gt = GT(frame_constructor({"a": [1, 2]}))
    with pytest.raises(ValueError, match="no column named 'missing'"):
        resolve(LocBody(columns="missing"), gt)


def test_tab_style_loc_body(frame_constructor: DataFrameConstructor):
    from great_tables import loc, style

    df = frame_constructor({"r": ["r1", "r2"], "a": [1, 2], "b": [3, 4]})
    gt = GT(df, rowname_col="r").tab_style(style.fill("red"), loc.body(columns="b", rows=-1))
    assert len(gt._styles) == 1
    assert (gt._styles[0].colname, gt._styles[0].rownum) == ("b", 1)


def _assert_body_color_from_column(gt: GT, color: FromColumn | pl.Expr) -> None:
    loc = LocBody(["x"], [1])
    style = CellStyleText(color=color)

    new_gt = set_style(loc, gt, [style])

    # 1 style info added
    assert len(new_gt._styles) == 1
    cell_info = new_gt._styles[0]

    # style info has single cell style, with new color
    assert len(cell_info.styles) == 1
    assert isinstance(cell_info.styles[0], CellStyleText)
    assert cell_info.styles[0].color == "blue"


def test_set_style_loc_body_from_column(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"x": [1, 2], "color": ["red", "blue"]})
    _assert_body_color_from_column(GT(df), FromColumn("color"))


def test_set_style_loc_body_from_column_reads_rows_once(
    monkeypatch: pytest.MonkeyPatch, frame_constructor: DataFrameConstructor
):
    # Each styled cell used to read its row's value again
    n_reads = 0

    def counted(*args: Any) -> Any:
        nonlocal n_reads
        n_reads += 1
        return get_cell(*args)

    get_cell = _styles._get_cell
    monkeypatch.setattr(_styles, "_get_cell", counted)

    df = frame_constructor({"x": [1, 2], "y": [3, 4], "z": [5, 6], "color": ["red", "blue"]})
    gt = GT(df).tab_style(style.fill(from_column("color")), loc.body(["x", "y", "z"]))

    assert n_reads == 2
    assert [(info.colname, info.rownum, info.styles) for info in gt._styles] == [
        (col, row, [CellStyleFill(color)])
        for col in ("x", "y", "z")
        for row, color in enumerate(["red", "blue"])
    ]


def test_set_style_loc_body_from_column_fn_runs_for_each_cell():
    from dataclasses import dataclass

    @dataclass(slots=True)
    class SlottedFill(CellStyleFill):
        pass

    df = pl.DataFrame({"x": [1, 2], "y": [3, 4], "color": ["red", "blue"]})
    for fill_cls in (CellStyleFill, SlottedFill):
        calls: list[str] = []

        def color_fn(value: str, _calls: list[str] = calls) -> str:
            _calls.append(value)
            return f"{value}-{len(_calls)}"

        gt = GT(df).tab_style(fill_cls(from_column("color", fn=color_fn)), loc.body(["x", "y"]))

        assert [info.styles for info in gt._styles] == [
            [fill_cls(color)] for color in ["red-1", "blue-2", "red-3", "blue-4"]
        ]

    # Shared border styles must not mutate `sides` when rendered
    gt_b = GT(df).tab_style(
        style.borders(sides="top", color=from_column("color")), loc.body(["x", "y"])
    )
    _ = gt_b.as_raw_html()
    assert all(info.styles[0].sides == "top" for info in gt_b._styles)


@pytest.mark.parametrize(
    "expr", [pl.col("color"), pl.col("color").str.to_uppercase().str.to_lowercase()]
)
def test_set_style_loc_body_from_polars_expr(expr: pl.Expr):
    df = pl.DataFrame({"x": [1, 2], "color": ["red", "blue"]})
    _assert_body_color_from_column(GT(df), expr)


def test_set_style_loc_title_from_column_error(snapshot):
    df = pd.DataFrame({"x": [1, 2], "color": ["red", "blue"]})
    gt_df = GT(df)
    loc = LocTitle()
    style = CellStyleText(color=FromColumn("color"))

    with pytest.raises(TypeError) as exc_info:
        set_style(loc, gt_df, [style])

    assert snapshot == exc_info.value.args[0]


@pytest.mark.parametrize(
    "rows, res",
    [
        (0, {0}),
        ("min", {1}),
        (["min"], {1}),
        (["min", 0], {0, 1}),
        (["min", -1], {1}),
    ],
)
def test_resolve_loc_grand_summary_stub(rows, res):
    df = pd.DataFrame({"x": [1, 2], "y": [3, 4]})
    gt = (
        GT(df)
        .grand_summary_rows(fns={"min": lambda x: x.min()}, side="bottom")
        .grand_summary_rows(fns={"max": lambda x: x.max()}, side="top")
    )

    cells = resolve(LocGrandSummaryStub(rows), gt)

    assert cells == res


@pytest.mark.parametrize(
    "cols, rows, resolved_subset, length",
    [
        (["x"], ["max"], CellPos(column=0, row=0, colname="x", rowname=None), 1),
        ([1], ["min"], CellPos(column=1, row=1, colname="y", rowname=None), 1),
        ([-1], [0, 1], CellPos(column=1, row=0, colname="y", rowname=None), 2),
        ([-1, "x"], ["max", 1], CellPos(column=0, row=0, colname="x", rowname=None), 4),
    ],
)
def test_resolve_loc_grand_summary(cols, rows, resolved_subset, length):
    df = pd.DataFrame({"x": [1, 2], "y": [3, 4]})
    gt = (
        GT(df)
        .grand_summary_rows(fns={"min": lambda x: x.min()}, side="bottom")
        .grand_summary_rows(fns={"max": lambda x: x.max()}, side="top")
    )

    cells = resolve(LocGrandSummary(columns=cols, rows=rows), gt)

    assert isinstance(cells, list)
    assert len(cells) == length
    assert resolved_subset in cells


def test_resolve_loc_summary_and_summary_stub():
    df = pd.DataFrame({"g": ["a", "b"], "x": [1, 2], "y": [3, 4]})
    gt = GT(df, groupname_col="g").summary_rows(
        fns={"min": lambda x: x[["x", "y"]].min(), "max": lambda x: x[["x", "y"]].max()}
    )

    cells = resolve(LocSummary(groups=["b"], columns="y", rows="max"), gt)
    stub_cells = resolve(LocSummaryStub(rows="max"), gt)

    assert cells == [("b", CellPos(column=2, row=1, colname="y"))]
    assert stub_cells == [("a", 1), ("b", 1)]


@pytest.mark.parametrize("rows", [pl.col("x") > 1, lambda D: [True, False]])
@pytest.mark.parametrize("loc_cls", [LocGrandSummary, LocGrandSummaryStub])
def test_resolve_loc_grand_summary_rows_reject_expr_and_callable(loc_cls, rows):
    gt = GT(pd.DataFrame({"x": [1, 2]})).grand_summary_rows(
        fns={"min": lambda x: x.min(), "max": lambda x: x.max()}
    )

    with pytest.raises(ValueError, match="Summary rows can only be chosen by their names"):
        resolve(loc_cls(rows=rows), gt)


def test_set_style_singledispatch_fallback_raises():
    fallback = set_style.dispatch(object)
    with pytest.raises(NotImplementedError, match="Unsupported location type"):
        fallback("not_a_loc", None, [])


def test_resolve_unknown_loc_type_raises():
    # singledispatch fallback raises NotImplementedError for unknown Loc type
    class UnknownLoc:
        pass

    fallback = resolve.dispatch(object)
    with pytest.raises(NotImplementedError, match="Unsupported location type"):
        fallback(UnknownLoc())


def test_resolve_grand_summary_with_mask_raises():
    # NotImplementedError when mask is provided for LocGrandSummary
    import polars as pl

    df = pd.DataFrame({"x": [1, 2], "y": [3, 4]})
    gt = GT(df).grand_summary_rows(fns={"total": lambda df: df.sum()})
    built = gt._build_data("html")
    loc_gs = LocGrandSummary(mask=pl.col("x") > 0)
    with pytest.raises(NotImplementedError, match="Masked selection is not yet implemented"):
        resolve(loc_gs, built)


def test_resolve_grand_summary_columns_and_mask_raises():
    # ValueError when both columns/rows and mask specified for LocGrandSummary
    import polars as pl

    df = pd.DataFrame({"x": [1, 2], "y": [3, 4]})
    gt = GT(df).grand_summary_rows(fns={"total": lambda df: df.sum()})
    built = gt._build_data("html")
    loc_gs = LocGrandSummary(columns="x", mask=pl.col("x") > 0)
    with pytest.raises(ValueError, match="Cannot specify.*mask.*along with.*columns.*rows"):
        resolve(loc_gs, built)


def test_resolve_cols_i_stub_expr():
    # Resolve_cols_i with "stub()" in expr list returns stub column
    gt = GT(pd.DataFrame({"x": [1, 2], "y": [3, 4]}), rowname_col="x")
    built = gt._build_data("html")

    # The stub column is excluded by default, like a stub column given by name
    assert resolve_cols_i(built, ["stub()"]) == []
    assert resolve_cols_i(built, ["stub()"], excl_stub=False) == [("x", 0)]


def test_resolve_cols_i_null_means_nothing():
    # Resolve_cols_i with expr=None and null_means="nothing" returns []
    gt = GT(pd.DataFrame({"x": [1, 2], "y": [3, 4]}))
    built = gt._build_data("html")
    result = resolve_cols_i(built, None, null_means="nothing")

    assert result == []


# Stub and row group columns in column selections ----------------------------------------------


def _stub_gt(constructor: DataFrameConstructor = pl.DataFrame) -> GT:
    df = constructor(
        {
            "a": ["A", "A", "B"],
            "b": ["x", "y", "z"],
            "g": ["G", "G", "H"],
            "n1": [1.5, 2.5, 3.5],
            "n2": [4, 5, 6],
        }
    )
    return GT(df, rowname_col=["a", "b"], groupname_col="g")


@pytest.mark.parametrize("columns", [None, "a"])
def test_loc_stub_numpy_row_names_match_list(columns: str | None):
    from great_tables import loc, style

    def styled_cells(rows: RowSelectExpr) -> list[tuple[int | None, str | None]]:
        gt = _stub_gt().tab_style(style.fill("red"), loc.stub(rows=rows, columns=columns))
        return [(info.rownum, info.colname) for info in gt._styles]

    assert styled_cells(np.array(["A"])) == styled_cells(["A"]) != []


@pytest.mark.parametrize("columns", ["b", ["a", "n1"], stub, stub(2)])
def test_loc_body_stub_columns_raise(columns):
    from great_tables import loc, style

    with pytest.raises(ValueError, match="can't target stub columns.*loc.stub"):
        _stub_gt().tab_style(style.fill("red"), loc.body(columns=columns))


def test_loc_body_stub_column_footnote_raises():
    # A footnote on a stub cell via `loc.body()` used to be listed with no mark in the table
    from great_tables import loc

    with pytest.raises(ValueError, match="can't target stub columns"):
        _stub_gt().tab_footnote("note", loc.body(columns="b", rows=[0]))


def test_loc_body_group_column_raises():
    from great_tables import loc, style

    with pytest.raises(ValueError, match="can't target the row group column.*loc.row_groups"):
        _stub_gt().tab_style(style.fill("red"), loc.body(columns="g"))


def test_loc_body_selector_skips_stub_and_group_columns():
    from great_tables import loc, style

    gt = _stub_gt().tab_style(style.fill("red"), loc.body(columns=cs.all()))
    assert sorted({x.colname for x in gt._styles}) == ["n1", "n2"]


@pytest.mark.parametrize(
    "columns,x_out",
    [
        (stub, [("a", 0), ("b", 1)]),
        (stub(1), [("b", 1)]),
        (stub(2), [("a", 0)]),
        ([stub(1), "n2"], [("b", 1), ("n2", 4)]),
        (["stub()"], [("a", 0), ("b", 1)]),
    ],
)
def test_resolve_cols_i_stub_selectors(columns, x_out):
    built = _stub_gt()._build_data("html")
    assert resolve_cols_i(built, columns, excl_stub=False) == x_out

    # Like stub column names, stub selectors are excluded unless `excl_stub=False`
    assert [x for x in resolve_cols_i(built, columns) if x[0] in ("a", "b")] == []


def test_resolve_cols_i_stub_selector_level_too_large():
    built = _stub_gt()._build_data("html")
    with pytest.raises(ValueError, match="stub level 3"):
        resolve_cols_i(built, stub(3), excl_stub=False)


def test_resolve_cols_i_excludes_stub_and_group_by_default():
    built = _stub_gt()._build_data("html")

    assert resolve_cols_i(built, ["a", "g", "n1"]) == [("n1", 3)]
    assert resolve_cols_i(built, ["a", "g", "n1"], excl_stub=False) == [("a", 0), ("n1", 3)]
    assert resolve_cols_i(built, ["a", "g", "n1"], excl_group=False) == [("g", 2), ("n1", 3)]


def test_fmt_can_target_stub_columns(frame_constructor: DataFrameConstructor):
    from great_tables.gt import _get_column_of_values

    gt = (
        _stub_gt(frame_constructor)
        .fmt(lambda x: x.upper(), columns=stub(1))
        .fmt(lambda x: f"<{x}>", columns="a")
    )
    assert _get_column_of_values(gt, column_name="b", context="html") == ["X", "Y", "Z"]
    assert _get_column_of_values(gt, column_name="a", context="html") == ["<A>", "<A>", "<B>"]


def test_tab_spanner_excludes_stub_columns():
    gt = _stub_gt().tab_spanner("S", columns=["a", "n1"])
    assert [x.vars for x in gt._spanners] == [["n1"]]


@pytest.mark.parametrize(
    "method,kwargs,arg",
    [
        ("cols_move_to_start", dict(columns="a"), "columns"),
        ("cols_move_to_end", dict(columns=["n1", "b"]), "columns"),
        ("cols_move", dict(columns="n2", after="b"), "after"),
        ("cols_move", dict(columns="g", after="n1"), "columns"),
    ],
)
def test_cols_move_stub_or_group_columns_raise(method: str, kwargs: dict, arg: str):
    with pytest.raises(ValueError, match=f"`{arg}=` can't include stub or row group columns"):
        getattr(_stub_gt(), method)(**kwargs)


def test_cols_hide_and_unhide_stub_column():
    gt = _stub_gt().cols_hide("a")
    assert [x.var for x in gt._boxhead if not x.visible] == ["a"]

    gt = gt.cols_unhide("a")
    assert [x.var for x in gt._boxhead if not x.visible] == []


@pytest.mark.parametrize("rows,x_out", [("A", [0, 1]), ("y", [1]), (["B", "x"], [0, 2])])
def test_loc_stub_row_names_match_any_stub_column(
    frame_constructor: DataFrameConstructor, rows, x_out: list[int]
):
    # Without `columns=`, row names are matched against every stub column (as in R gt)
    from great_tables import loc, style

    gt = _stub_gt(frame_constructor).tab_style(style.fill("red"), loc.stub(rows=rows))
    assert sorted({x.rownum for x in gt._styles}) == x_out


def test_loc_stub_row_names_skip_hidden_stub_column(frame_constructor: DataFrameConstructor):
    # Only the names in the stub column that is still shown count
    df = frame_constructor({"a": ["East", "West"], "b": ["West", "y"], "n": [1, 2]})
    gt = GT(df, rowname_col=["a", "b"]).cols_hide("b")
    styled = gt.tab_style(style.fill("red"), loc.stub(rows="West"))
    assert [x.rownum for x in styled._styles] == [1]


@pytest.mark.parametrize("rows, x_out", [("1", [1]), ("3", [2])])
def test_loc_stub_row_names_match_text_before_numbers(rows: str, x_out: list[int]):
    # "1" is a name in `b`, so the number in `a` isn't matched. No name is "3", so the number is.
    df = pl.DataFrame({"a": [1, 2, 3], "b": ["x", "1", "y"], "n": [1, 2, 3]})
    gt = GT(df, rowname_col=["a", "b"]).tab_style(style.fill("red"), loc.stub(rows=rows))
    assert [x.rownum for x in gt._styles] == x_out


@pytest.mark.parametrize("rows, x_out", [("2024-01-01", [1]), ("2024-01-03", [2])])
def test_loc_stub_row_names_match_text_before_dates(rows: str, x_out: list[int]):
    days = [date(2024, 1, 1), date(2024, 1, 2), date(2024, 1, 3)]
    df = pl.DataFrame({"a": days, "b": ["x", "2024-01-01", "y"], "n": [1, 2, 3]})
    gt = GT(df, rowname_col=["a", "b"])

    styled = gt.tab_style(style.fill("red"), loc.stub(rows=rows))
    assert [x.rownum for x in styled._styles] == x_out


def test_loc_stub_columns_match_only_their_own_names():
    df = pl.DataFrame({"a": [date(2024, 1, 1), date(2024, 1, 2)], "b": ["x", "2024-01-01"]})
    gt = GT(df, rowname_col=["a", "b"])

    styled = gt.tab_style(style.fill("red"), loc.stub(rows="2024-01-01", columns="a"))
    assert [(x.rownum, x.colname) for x in styled._styles] == [(0, "a")]


@pytest.mark.parametrize(
    "labels, text",
    [
        ([date(2024, 1, 1), date(2024, 1, 2)], "2024-01-02"),
        ([datetime(2024, 1, 1), datetime(2024, 1, 2, 9, 30)], "2024-01-02 09:30:00"),
        ([Decimal("1.50"), Decimal("2.50")], "2.50"),
    ],
)
def test_row_and_group_names_match_dates_and_decimals(
    frame_constructor: DataFrameConstructor, labels: list[object], text: str
):
    df = frame_constructor({"label": labels, "x": [1000, 2000]})
    red = style.fill("red")

    by_row = GT(df, rowname_col="label")
    assert [x.rownum for x in by_row.tab_style(red, loc.stub(rows=text))._styles] == [1]
    body = by_row.tab_style(red, loc.body(columns="x", rows=[text]))
    assert [(x.rownum, x.colname) for x in body._styles] == [(1, "x")]
    html = by_row.fmt_integer("x", rows=text).as_raw_html()
    assert ">1000<" in html
    assert ">2,000<" in html

    by_group = GT(df, groupname_col="label").tab_style(red, loc.row_groups(rows=text))
    # The heading shows the same text, and is the only thing styled
    html = by_group.as_raw_html()
    assert html.count("background-color: red") == 1
    assert re.search(rf"background-color: red[^>]*>{re.escape(text)}<", html)


@pytest.mark.parametrize(
    "groups, rows, x_out",
    [
        # The text of two groups is neither of them, though a group's own rows can repeat it
        ([Decimal("0.1"), 0.1, Decimal("2.50")], "0.1", set()),
        ([Decimal("0.1"), 0.1, Decimal("2.50")], ["0.1", "2.50"], {Decimal("2.50")}),
        # A group that is exactly the text comes first
        ([Decimal("0.1"), 0.1, "0.1"], "0.1", {"0.1"}),
    ],
)
def test_loc_row_groups_ambiguous_text(
    groups: list[object], rows: str | list[str], x_out: set[object]
):
    df = pd.DataFrame({"g": pd.Series(groups * 2, dtype=object), "x": range(6)})
    gt = GT(df, groupname_col="g")

    assert resolve(loc.row_groups(rows=rows), gt) == x_out
    html = gt.tab_style(style.fill("red"), loc.row_groups(rows=rows)).as_raw_html()
    assert html.count("background-color: red") == len(x_out)


class _Grade(str, Enum):
    A = "a"


def test_row_names_match_numeric_stub(frame_constructor: DataFrameConstructor):
    # Row and group names are given as strings, also when their column holds numbers
    df = frame_constructor({"year": [2021, 2022, 2023], "g": [1, 2, 1], "x": [1, 2, 3]})
    gt = GT(df, rowname_col="year", groupname_col="g")

    assert resolve_rows_i(gt, ["2022"]) == [(2022, 1)]
    # (integers are still row positions)
    assert resolve_rows_i(gt, [2, "2022"]) == [(2022, 1), (2023, 2)]
    assert resolve(loc.row_groups(rows="2"), gt) == {2}


@pytest.mark.parametrize(
    "names, expr, x_out",
    [
        # A name that is in the column as text is only that text
        ([1, "1", "1", 2], ["1", "2"], [1, 2, 3]),
        ([Decimal(1), "1"], ["1"], [1]),
        ([date(2024, 1, 1), "2024-01-01"], ["2024-01-01"], [1]),
        # Labels that share a text are repeated row names, so all of them match
        ([1, Decimal(1), Decimal("1.0")], ["1"], [0, 1]),
        ([Decimal("0.1"), 0.1], ["0.1"], [0, 1]),
        ([np.False_, np.True_], ["True"], [1]),
        # A datetime's text has its offset
        (
            [datetime(2024, 1, 1, tzinfo=timezone(timedelta(hours=2))), datetime(2024, 1, 1)],
            ["2024-01-01 00:00:00+02:00"],
            [0],
        ),
        # A string enum is found by its value only
        ([_Grade.A], ["a"], [0]),
        ([_Grade.A], ["_Grade.A"], []),
        # A missing value has no name
        ([2021.0, float("nan"), None], ["2021.0", "nan", "None"], [0]),
        (
            [Decimal("NaN"), np.float32("nan"), pd.NaT, pd.NA, None],
            ["NaN", "nan", "NaT", "<NA>", "None"],
            [],
        ),
    ],
)
def test_row_names_match_values_in_list(names: list[object], expr: list[str], x_out: list[int]):
    assert [ii for _, ii in resolve_rows_i(names, expr)] == x_out


def test_tab_style_body_match_in_stub_column(frame_constructor: DataFrameConstructor):
    # A match in a stub column styles the stub (with `extents="stub"`), never a body cell for
    # the stub column
    from great_tables import style

    gt = _stub_gt(frame_constructor).tab_style_body(
        style=style.fill("red"),
        columns=["b", "n1"],
        values=["y"],
        targets="row",
        extents=["body", "stub"],
    )
    cells = sorted((type(x.locname).__name__, x.colname, x.rownum) for x in gt._styles)
    assert cells == [("LocBody", "n1", 1), ("LocStub", None, 1)]


def test_default_columns_exclude_stub_and_group(frame_constructor: DataFrameConstructor):
    # With no `columns=`, methods that can target the stub still only select the body columns
    # (e.g., `fmt_integer()` mustn't try to format a string stub or group column)
    from great_tables.gt import _get_column_of_values

    gt = _stub_gt(frame_constructor).fmt_integer()
    assert _get_column_of_values(gt, column_name="n1", context="html") == ["2", "2", "4"]
    assert _get_column_of_values(gt, column_name="a", context="html") == ["A", "A", "B"]

    built = _stub_gt(frame_constructor)._build_data("html")
    expected = [("n1", 3), ("n2", 4)]
    assert resolve_cols_i(built, None, excl_stub=False, excl_group=False) == expected


def test_data_color_default_columns_exclude_stub():
    # As in R gt, `data_color()` with no `columns=` colors the body cells only
    gt = _stub_gt().data_color()
    assert sorted({x.colname for x in gt._styles}) == ["n1", "n2"]


def test_column_position_out_of_range_message():
    # Such as a year, which pandas' pivot() makes into an integer column name
    gt = GT(pd.DataFrame({"g": ["A"], 2025: [1]}))

    with pytest.raises(IndexError, match="no column at position 2025.*use a string: '2025'"):
        gt.fmt_number(2025)


def test_column_position_out_of_range_message_without_name():
    # With no column named "5", there's no string to suggest
    gt = GT(pd.DataFrame({"a": [1]}))

    with pytest.raises(
        IndexError, match=r"^The table has no column at position 5 \(it has 1 column\)\.$"
    ):
        gt.fmt_number(5)


def test_group_rows_and_stub_index_avoid_repeated_full_scans(monkeypatch):
    import great_tables._locations as locations
    from great_tables._gt_data import GroupRows

    class _CountingList(list):
        def __init__(self, items):
            super().__init__(items)
            self.iter_count = 0

        def __iter__(self):
            self.iter_count += 1
            return super().__iter__()

    df = pl.DataFrame(
        {
            "grp": [f"g{i // 2}" for i in range(40)],
            "row": [f"r{i}" for i in range(40)],
            "a": list(range(40)),
        }
    )
    gt = GT(df, rowname_col="row", groupname_col="grp")

    group_list = _CountingList(gt._stub.group_rows._d)
    gt._stub.group_rows._d = group_list
    row_list = _CountingList(gt._stub.rows)
    gt._stub.rows = gt._stub._d = row_list

    group_getitems = 0
    orig_group_getitem = GroupRows.__getitem__

    def spy_group_getitem(self, ii):
        nonlocal group_getitems
        group_getitems += 1
        return orig_group_getitem(self, ii)

    resolve_rows_calls = 0
    orig_resolve_rows = locations.resolve_rows_i

    def spy_resolve_rows(*args, **kwargs):
        nonlocal resolve_rows_calls
        resolve_rows_calls += 1
        return orig_resolve_rows(*args, **kwargs)

    monkeypatch.setattr(GroupRows, "__getitem__", spy_group_getitem)
    monkeypatch.setattr(locations, "resolve_rows_i", spy_resolve_rows)

    # First group lookup warms GroupRows caches; subsequent lookups must not rescan
    assert gt._stub.group_rows.match_ids(["g0"]) == ["g0"]
    gt = gt.tab_style(style.fill("lightyellow"), loc.row_groups(rows="g0"))
    warmed_group_iters = group_list.iter_count
    assert warmed_group_iters > 0

    for i in range(1, 20):
        assert gt._stub.group_rows.match_ids([f"g{i}"]) == [f"g{i}"]
        gt = gt.tab_style(style.fill("lightyellow"), loc.row_groups(rows=f"g{i}"))
    assert group_list.iter_count == warmed_group_iters
    assert group_getitems == 0
    assert resolve_rows_calls == 0
    assert row_list.iter_count == 0

    # First stub rowname lookup warms Stub exact index; subsequent lookups must not rescan
    gt = gt.tab_footnote("note 0", loc.body(columns="a", rows=["r0"]))
    warmed_row_iters = row_list.iter_count
    assert warmed_row_iters == 1

    for i in range(1, 20):
        gt = gt.tab_footnote(f"note {i}", loc.body(columns="a", rows=[f"r{i}"]))
        gt = gt.tab_footnote(f"pos {i}", loc.body(columns="a", rows=[i]))
        gt = gt.tab_footnote(f"stub-pos {i}", loc.stub(rows=[i]))
    assert row_list.iter_count == warmed_row_iters

    # Text fallback index on numeric rownames is also built once and reused
    df_int = pl.DataFrame({"row": list(range(100, 140)), "a": list(range(40))})
    gt_int = GT(df_int, rowname_col="row")
    int_row_list = _CountingList(gt_int._stub.rows)
    gt_int._stub.rows = gt_int._stub._d = int_row_list

    gt_int = gt_int.tab_footnote("n0", loc.body(columns="a", rows=["100"]))
    warmed_int_iters = int_row_list.iter_count
    assert warmed_int_iters == 2

    for i in range(1, 20):
        gt_int = gt_int.tab_footnote(f"n{i}", loc.body(columns="a", rows=[str(100 + i)]))
    assert int_row_list.iter_count == warmed_int_iters


def test_indexed_row_and_group_lookup_edge_cases():
    import decimal

    from great_tables._locations import resolve_stub_cells

    # Non-safe-hashable types fall back to linear matching without losing matches
    df = pd.DataFrame(
        {
            "g": pd.Series([Decimal("0.1"), 0.1, "0.1", Decimal("2.50")], dtype=object),
            "r": pd.Series([np.float32(1.0), 1.00000001, "1.0", None], dtype=object),
            "x": [1, 2, 3, 4],
        }
    )
    gt = GT(df, rowname_col="r", groupname_col="g")

    assert resolve(loc.row_groups(rows="0.1"), gt) == {"0.1"}
    assert resolve(loc.row_groups(rows="2.50"), gt) == {Decimal("2.50")}
    assert resolve_rows_i(gt, ["1.0"]) == [("1.0", 2)]
    assert resolve_rows_i(gt, [0, "1.0"]) == [(np.float32(1.0), 0), ("1.0", 2)]

    # Hierarchical stub with primary stub column hidden must still match against visible outer stub
    df_hier = pd.DataFrame({"outer": ["A", "A", "B"], "inner": ["x", "y", "z"], "v": [1, 2, 3]})
    gt_hier = GT(df_hier, rowname_col=["outer", "inner"]).cols_hide("inner")
    assert resolve_stub_cells(loc.stub(rows="A"), gt_hier) == [(0, None), (1, None)]

    # In-place DataFrame mutation must still be seen by loc.stub(rows=...)
    df_mut = pd.DataFrame({"r": ["a", "b"], "x": [1, 2]})
    gt_mut = GT(df_mut, rowname_col="r")
    df_mut["r"] = ["b", "a"]
    assert resolve_stub_cells(loc.stub(rows="a"), gt_mut) == [(1, None)]

    # Decimal group text matching must respect active decimal context changes
    df_dec = pd.DataFrame(
        {
            "g": pd.Series([Decimal("1E+6"), Decimal("2E+6")], dtype=object),
            "x": [1, 2],
        }
    )
    gt_dec = GT(df_dec, groupname_col="g")
    assert resolve(loc.row_groups(rows="1E+6"), gt_dec) == {Decimal("1E+6")}
    with decimal.localcontext() as ctx:
        ctx.capitals = 0
        assert resolve(loc.row_groups(rows="2e+6"), gt_dec) == {Decimal("2E+6")}
        assert gt_dec._stub.group_rows.match_ids(["2e+6"]) == [Decimal("2E+6")]
    assert resolve(loc.row_groups(rows="2e+6"), gt_dec) == set()
    assert resolve(loc.row_groups(rows="2E+6"), gt_dec) == {Decimal("2E+6")}

    # Huge integer in stub must not trigger str() conversion when an exact string selector matches
    # or when the huge integer row is already selected by position in a mixed selector
    df_big = pd.DataFrame({"r": pd.Series([10**5000, "abc"], dtype=object), "x": [1, 2]})
    gt_big = GT(df_big, rowname_col="r")
    assert resolve_rows_i(gt_big, ["abc"]) == [("abc", 1)]
    assert resolve_rows_i(gt_big, [0, "abc"]) == [(10**5000, 0), ("abc", 1)]

    df_big_num = pd.DataFrame({"r": pd.Series([10**5000, 42], dtype=object), "a": [1, 2]})
    gt_big_num = GT(df_big_num, rowname_col="r").tab_footnote(
        "n", loc.body(columns="a", rows=[0, "42"])
    )
    assert [f.rownum for f in gt_big_num._footnotes] == [0, 1]
