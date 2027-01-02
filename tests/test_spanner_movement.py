import pandas as pd
import polars as pl
import pyarrow as pa
import pytest

from great_tables import GT


@pytest.mark.parametrize("DF", [pd.DataFrame, pl.DataFrame])
@pytest.mark.parametrize(
    "method, ids, expected",
    [
        ("cols_move_to_start", "profit", ["c", "d", "a", "b", "e"]),
        ("cols_move_to_end", "sales", ["c", "d", "e", "a", "b"]),
        ("cols_move_to_start", ["profit", "sales"], ["c", "d", "a", "b", "e"]),
        ("cols_move_to_end", ["profit", "sales"], ["e", "c", "d", "a", "b"]),
    ],
)
def test_cols_move_by_spanner_id(DF, method, ids, expected):
    df = DF({"a": [1], "b": [2], "c": [3], "d": [4], "e": [5]})
    gt = (
        GT(df)
        .tab_spanner(label="Sales", columns=["a", "b"], id="sales")
        .tab_spanner(label="Profit", columns=["c", "d"], id="profit")
    )

    result = getattr(gt, method)(by_spanners_id=ids)

    assert [col.var for col in result._boxhead] == expected
    assert [col.var for col in gt._boxhead] == ["a", "b", "c", "d", "e"]


@pytest.mark.parametrize(
    "ids, message",
    [
        ("missing", "Unknown spanner ID"),
        ([], "At least one spanner ID"),
        (["sales", "sales"], "Each spanner ID"),
    ],
)
def test_cols_move_by_invalid_spanner_id(ids, message):
    gt = GT(pd.DataFrame({"a": [1], "b": [2]})).tab_spanner(
        label="Sales", columns=["a", "b"], id="sales"
    )

    with pytest.raises(ValueError, match=message):
        gt.cols_move_to_start(by_spanners_id=ids)


def test_cols_move_conflicting_arguments():
    gt = GT(pd.DataFrame({"a": [1], "b": [2]})).tab_spanner(
        label="Sales", columns=["a", "b"], id="sales"
    )

    with pytest.raises(ValueError, match="Specify either"):
        gt.cols_move_to_start(columns="a", by_spanners_id="sales")

    with pytest.raises(ValueError, match="Specify either"):
        gt.cols_move_to_end()


def test_cols_move_nested_spanner():
    gt = (
        GT(pd.DataFrame({"a": [1], "b": [2], "c": [3], "d": [4], "e": [5]}))
        .tab_spanner(label="Sales", columns=["a", "b"], id="sales")
        .tab_spanner(label="Profit", columns=["c", "d"], id="profit")
        .tab_spanner(label="Financial", spanners=["sales", "profit"], id="financial")
    )

    result = gt.cols_move_to_end(by_spanners_id="financial")
    assert [col.var for col in result._boxhead] == ["e", "a", "b", "c", "d"]

    with pytest.raises(ValueError, match="could split spanner 'financial'"):
        gt.cols_move_to_end(by_spanners_id="sales")


def test_cols_move_spanner_partly_over_another():
    gt = (
        GT(pd.DataFrame({"a": [1], "b": [2], "c": [3], "d": [4]}))
        .tab_spanner(label="Lower", columns=["b", "c"], id="lower")
        .tab_spanner(label="Upper", columns=["a", "b"], id="upper", level=1)
    )

    with pytest.raises(ValueError, match="could split spanner 'lower'"):
        gt.cols_move_to_end(by_spanners_id="upper")


def test_cols_move_overlapping_spanners():
    gt = (
        GT(pd.DataFrame({"a": [1], "b": [2], "c": [3]}))
        .tab_spanner(label="Child", columns=["a", "b"], id="child")
        .tab_spanner(label="Parent", spanners=["child"], id="parent")
    )

    with pytest.raises(ValueError, match="Selected spanners must not overlap"):
        gt.cols_move_to_start(by_spanners_id=["parent", "child"])


@pytest.mark.parametrize("make_frame", [pd.DataFrame, pa.table])
@pytest.mark.parametrize("columns", [["c", "b", "c"], ["c", "b", 2], ["c", "b", -2]])
def test_cols_move_repeated_column_moves_once(make_frame, columns):
    data = {"a": [1], "b": [2], "c": [3], "d": [4]}

    # (Polars takes a repeated column once by itself)
    for frame in (make_frame(data), pl.DataFrame(data)):
        gt = GT(frame)
        moved = {
            "after": gt.cols_move(columns, after="d"),
            "start": gt.cols_move_to_start(columns),
            "end": gt.cols_move_to_end(columns),
        }

        assert {key: [col.var for col in res._boxhead] for key, res in moved.items()} == {
            "after": ["a", "d", "c", "b"],
            "start": ["c", "b", "a", "d"],
            "end": ["a", "d", "c", "b"],
        }
        assert moved["start"].as_raw_html().count(">3</td>") == 1
