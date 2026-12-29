import importlib
import math
import re
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from typing import Any, Callable, TypeVar

import narwhals as nw_main
import narwhals.selectors as ncs
import narwhals.stable.v2 as nw
import narwhals.stable.v2.selectors as ncs2
import numpy as np
import pandas as pd
import polars as pl
import pyarrow as pa
import pyarrow.compute as pc
import pytest
from syrupy.assertion import SnapshotAssertion

from great_tables import GT, GTI, _tbl_data, from_column, loc, style
from great_tables._tbl_data import (
    Agnostic,
    DataFrameLike,
    SeriesLike,
    _get_cell,
    _get_cells,
    _get_column_dtype,
    _get_column_dtype_name,
    _get_column_levels,
    _get_column_missing,
    _get_column_values,
    _is_numeric_dtype,
    _re_version,
    _set_cell,
    _set_cells,
    _set_cells_one_by_one,
    _validate_selector_list,
    copy_data,
    create_empty_frame,
    eval_aggregate,
    eval_filter,
    eval_mask,
    eval_select,
    eval_transform,
    get_column_names,
    get_rows,
    group_splits,
    is_na,
    is_series,
    n_rows,
    null_to_none,
    reorder,
    to_list,
    validate_frame,
)
from great_tables._tbl_data_align import classify_dtype_for_alignment
from great_tables._utils_render_html import create_body_component_h
from tests.conftest import (
    frame_constructors,
    narwhals_frame_constructors,
    narwhals_series_constructors,
    native_frame_constructors,
)
from tests.utils import (
    Backend,
    DataFrameConstructor,
    DataLike,
    SeriesConstructor,
    assert_frame_equal,
    body_cells,
    by_backend,
    cast_to_categorical,
    native_backend,
    older_than,
)

params_pl_container_dtypes = [
    pytest.param(pl.List, id="list"),
    pytest.param(pl.Array, id="array"),
]

pandas_ge_v3 = _re_version(pd.__version__) >= (3, 0, 0)

FrameT = TypeVar("FrameT", bound=DataFrameLike)

# One column per dtype, each ending with a missing value. The float column needs a non-integral
# value, or the pandas nullable and pyarrow-backed constructors make it an integer column.
DTYPE_MATRIX: DataLike = {
    "int": [1, 2, None],
    "float": [1.5, -0.0, None],
    "str": ["a", "b", None],
    "bool": [True, False, None],
    "date": [date(2024, 1, 1), date(2024, 2, 29), None],
    "datetime": [datetime(2024, 1, 1, 12, 30), datetime(2024, 2, 29), None],
    "datetime_tz": [
        datetime(2024, 1, 1, 12, 30, tzinfo=timezone.utc),
        datetime(2024, 2, 29, tzinfo=timezone.utc),
        None,
    ],
    "duration": [timedelta(hours=1), timedelta(days=2), None],
    "decimal": [Decimal("1.50"), Decimal("-2.25"), None],
    "list": [[1, 2], [3], None],
}

MATRIX_COLUMNS = [*DTYPE_MATRIX, "categorical", "categorical_ordered"]

IS_NA_SCALARS: dict[str, Any] = {
    "None": None,
    "nan": math.nan,
    "np.float64(nan)": np.float64("nan"),
    "pd.NA": pd.NA,
    "pd.NaT": pd.NaT,
    "0": 0,
    "1.5": 1.5,
    "empty str": "",
    "str": "a",
    "False": False,
    "date": date(2024, 1, 1),
    "Decimal": Decimal("1.5"),
    "list": [1, 2],
    "np.array": np.array([1, 2]),
    "np.array([nan])": np.array([math.nan]),
}

params_set_cells_values: list[dict[int, str | None]] = [
    {1: "x"},
    {2: "z", 0: "x", 1: "y"},
    {2: "z", 0: "x"},
    {0: None, 2: "z"},
    {},
]


def _native_values(ser: Any) -> list[Any]:
    return ser.to_pylist() if isinstance(ser, (pa.Array, pa.ChunkedArray)) else ser.to_list()


def _column_cells(df: DataFrameLike, column: str) -> list[Any]:
    return [_get_cell(df, row, column) for row in range(n_rows(df))]


def _is_na_or_error(df: Any, x: Any) -> bool | str:
    try:
        return is_na(df, x)
    except Exception as e:
        return type(e).__name__


def _describe(value: Any) -> str:
    # Type name and `str()` hold across library versions, unlike reprs. numpy 2 names its bool
    # scalar "bool" (numpy 1: "bool_"), so numpy types get a prefix to tell them from Python's.
    name = type(value).__name__
    if isinstance(value, np.generic):
        name = f"np.{name.removesuffix('_')}"
    return f"{name}: {value}"


def _describe_column(
    column: str, values: list[Any], constructor: DataFrameConstructor | SeriesConstructor
) -> list[str]:
    described = [_describe(value) for value in values]

    # A missing value in a plain pandas text column is None on pandas 2 (object dtype) and nan on
    # pandas 3 (str dtype), so it's checked here and the snapshot holds on both majors
    plain_pandas = constructor.__name__.removeprefix("narwhals_") in (
        "pandas_constructor",
        "pandas_series_constructor",
    )
    if column == "str" and plain_pandas:
        assert described[-1] == ("float: nan" if pandas_ge_v3 else "NoneType: None")
        described[-1] = "None (pandas 2) or nan (pandas 3)"

    return described


def _recorder(calls: list[Any], returns: Callable[[Any], Any]) -> Callable[[Any], Any]:
    def record(arg: Any) -> Any:
        calls.append(arg)
        return returns(arg)

    return record


def test_re_version_raises_for_a_version_it_cannot_read():
    with pytest.raises(ValueError, match="'not a version'"):
        _re_version("not a version")


@pytest.fixture
def df(frame_constructor: DataFrameConstructor) -> DataFrameLike:
    return frame_constructor({"col1": [1, 2, 3], "col2": ["a", "b", "c"], "col3": [4.0, 5.0, 6.0]})


@pytest.fixture
def matrix_df(frame_constructor: DataFrameConstructor) -> DataFrameLike:
    text = DTYPE_MATRIX["str"]
    df = frame_constructor({**DTYPE_MATRIX, "categorical": text, "categorical_ordered": text})
    df = cast_to_categorical(df, "categorical", ordered=False)
    return cast_to_categorical(df, "categorical_ordered", ordered=True)


@pytest.fixture
def offset_index_df(pandas_frame_constructor: DataFrameConstructor) -> pd.DataFrame:
    # Index labels that aren't row positions, as after filtering rows
    df = pandas_frame_constructor(
        {"col1": [1, 2, 3], "col2": ["a", "b", "c"], "col3": [4.0, 5.0, 6.0]}
    )
    assert isinstance(df, pd.DataFrame)
    df.index = [3, 7, 9]
    return df


@pytest.fixture(params=params_pl_container_dtypes, scope="function")
def df_container_dtypes(request):
    dtype_constructor = request.param

    if dtype_constructor == pl.List:
        return pl.DataFrame(
            {"col1": [1, 2, 3], "col2": [[1, 2, 3], [4, 5], None], "col3": ["a", "b", "c"]}
        )
    # return a pl df with pl.Array columns
    else:
        col2_as_array = pl.col("col2").cast(pl.Array(pl.Int32, shape=(3,)))
        return pl.DataFrame(
            {
                "col1": [1, 2, 3],
                "col2": [[1, 2, 3], [4, 5, 6], None],
                "col3": ["a", "b", "c"],
            }
        ).with_columns(col2_as_array)


@pytest.fixture
def ser(series_constructor: SeriesConstructor) -> SeriesLike:
    return series_constructor([1.0, 2.0, None])


def test_get_column_names(df: DataFrameLike):
    expected = ["col1", "col2", "col3"]
    assert get_column_names(df) == expected


def test_get_column_names_empty_frame(frame_constructor: DataFrameConstructor):
    assert get_column_names(frame_constructor({"x": []})) == ["x"]


@pytest.mark.parametrize("data, expected", [({"x": [1, 2, 3]}, 3), ({"x": []}, 0)])
def test_n_rows(frame_constructor: DataFrameConstructor, data: DataLike, expected: int):
    assert n_rows(frame_constructor(data)) == expected


def test_get_column_dtypes(df: DataFrameLike):
    col1 = df["col1"]
    assert _get_column_dtype(df, "col1") == getattr(col1, "dtype", getattr(col1, "type", None))


def test_get_column_dtype_name_dtype_matrix(matrix_df: DataFrameLike, snapshot: SnapshotAssertion):
    # `i_inspect()` shows each column's dtype by its short name, as Polars prints it
    assert snapshot == {col: _get_column_dtype_name(matrix_df, col) for col in MATRIX_COLUMNS}


@pytest.mark.parametrize(
    "dtype, name",
    [
        (pa.int8(), "i8"),
        (pa.uint16(), "u16"),
        pytest.param(
            pa.float16(),
            "f16",
            marks=pytest.mark.skipif(
                older_than("narwhals", "2.23.0"), reason="older Narwhals reads float16 as Unknown"
            ),
        ),
        (pa.float32(), "f32"),
        (pa.large_string(), "str"),
        (pa.dictionary(pa.int32(), pa.string()), "cat"),
        (pa.time64("us"), "time"),
        (pa.timestamp("ns", tz="UTC"), "datetime"),
        (pa.large_list(pa.int64()), "list"),
        (pa.list_(pa.int64(), 2), "array"),
        (pa.struct([("a", pa.int64())]), "struct"),
        (pa.binary(), "binary"),
        # (Types Narwhals doesn't know)
        (pa.null(), "unknown"),
        (
            pa.map_(pa.string(), pa.int64()),
            "unknown" if older_than("narwhals", "2.29.0") else "map",
        ),
    ],
)
def test_get_column_dtype_name_arrow(dtype: pa.DataType, name: str):
    data = pa.table({"x": pa.array([None], type=dtype)})
    assert _get_column_dtype_name(data, "x") == name
    # (The same for a pandas column backed by the Arrow type)
    assert _get_column_dtype_name(data.to_pandas(types_mapper=pd.ArrowDtype), "x") == name


@pytest.mark.parametrize(
    "dtype, name",
    [
        (pl.Int8, "i8"),
        (pl.UInt32, "u32"),
        (pl.Float32, "f32"),
        (pl.Time, "time"),
        (pl.Enum(["a"]), "enum"),
        (pl.Array(pl.Int64, 2), "array"),
        (pl.Struct({"a": pl.Int64}), "struct"),
        (pl.Binary, "binary"),
        (pl.Null, "unknown"),
        (pl.Object, "object"),
    ],
)
def test_get_column_dtype_name_polars(dtype: Any, name: str):
    assert _get_column_dtype_name(pl.DataFrame({"x": pl.Series([None], dtype=dtype)}), "x") == name


def test_get_column_dtype_name_pandas():
    df = pd.DataFrame(
        {
            "i": np.array([1], dtype="int16"),
            "u": np.array([1], dtype="uint8"),
            "f": np.array([1.5], dtype="float32"),
            "nullable": pd.array([1], dtype="UInt64"),
            "text": pd.array(["a"], dtype="string"),
            "objects": [object()],
            "dates": [date(2024, 1, 1)],
            "period": pd.period_range("2024-01", periods=1, freq="M"),
        }
    )
    # (Narwhals reads an object column by its first 100 values only)
    nulls_first = pd.DataFrame({"x": pd.Series([None] * 101 + [1], dtype=object)})
    assert {col: _get_column_dtype_name(df, col) for col in df.columns} == {
        "i": "i16",
        "u": "u8",
        "f": "f32",
        "nullable": "u64",
        "text": "str",
        # (Other objects than strings, even dates, are objects)
        "objects": "object",
        "dates": "object",
        "period": "unknown",
    }
    assert _get_column_dtype_name(nulls_first, "x") == "object"


def test_is_numeric_dtype_dtype_matrix(matrix_df: DataFrameLike, snapshot: SnapshotAssertion):
    # `opt_interactive()` passes the values of numeric columns to `float()`, and
    # `cols_align_decimal()` aligns only numeric columns
    assert snapshot == {col: _is_numeric_dtype(matrix_df, col) for col in MATRIX_COLUMNS}


def test_is_numeric_dtype_categorical(matrix_df: DataFrameLike):
    assert not _is_numeric_dtype(matrix_df, "categorical")


@pytest.mark.parametrize(
    "dtype",
    [pl.List(pl.Int64), pl.Array(pl.Float64, shape=2), pl.Struct({"int_field": pl.Int64})],
    ids=str,
)
def test_is_numeric_dtype_polars_containers(dtype):
    df = pl.DataFrame({"items": pl.Series([], dtype=dtype)})
    assert not _is_numeric_dtype(df, "items")


@pytest.mark.parametrize(
    "dtype",
    [
        pa.list_(pa.int64()),
        pa.large_list(pa.float64()),
        pa.list_(pa.int64(), list_size=2),
        pa.struct({"int_field": pa.int64()}),
        pa.map_(pa.string(), pa.float64()),
    ],
    ids=str,
)
@pytest.mark.parametrize("pandas_backed", [False, True])
def test_is_numeric_dtype_pyarrow_containers(dtype, pandas_backed: bool):
    if pandas_backed:
        df = pd.DataFrame({"items": pd.Series([], dtype=pd.ArrowDtype(dtype))})
    else:
        df = pa.table({"items": pa.array([], type=dtype)})
    assert not _is_numeric_dtype(df, "items")


@pytest.mark.parametrize(
    "make_frame",
    [
        pytest.param(
            lambda: pl.DataFrame(
                {"x": ["point", "line"]}, schema={"x": pl.Enum(["point", "line"])}
            ),
            id="polars-enum",
        ),
        pytest.param(lambda: pd.DataFrame({"x": pd.interval_range(0, 2)}), id="pandas-interval"),
        pytest.param(
            lambda: pa.table({"x": pc.run_end_encode(pa.array(["a", "b"]))}),
            id="pyarrow-run_end_encoded",
        ),
        pytest.param(
            lambda: pa.table({"x": pc.run_end_encode(pa.array([1.5, 22.25]))}),
            id="pyarrow-run_end_encoded-numbers",
        ),
        pytest.param(
            lambda: pa.table({"x": pc.run_end_encode(pa.array(["a", "b"]))}).to_pandas(
                types_mapper=pd.ArrowDtype
            ),
            id="pandas-arrow-run_end_encoded",
        ),
        pytest.param(
            lambda: pa.table({"x": pa.array([1, 2, 1]).dictionary_encode()}),
            id="pyarrow-dictionary-numbers",
        ),
        pytest.param(
            lambda: pd.DataFrame(
                {
                    "x": pd.Series(
                        ["a", "b"], dtype=pd.ArrowDtype(pa.dictionary(pa.int32(), pa.string()))
                    )
                }
            ),
            id="pandas-arrow-dictionary",
        ),
        pytest.param(
            lambda: pa.table(
                {
                    "x": pa.UnionArray.from_sparse(
                        pa.array([0, 1], pa.int8()), [pa.array([1, 0]), pa.array(["", "y"])]
                    )
                }
            ),
            id="pyarrow-sparse_union",
        ),
        pytest.param(
            lambda: pa.table({"x": pa.nulls(1, pa.month_day_nano_interval())}),
            id="pyarrow-month_day_nano_interval",
        ),
    ],
)
def test_is_numeric_dtype_parameterized_dtypes(make_frame: Callable[[], DataFrameLike]):
    # Each name has "int" past its start ("point", "interval", "indices=int32"). Like a pandas
    # Categorical, dictionary and run-end-encoded columns of numbers aren't numeric (#1045, #1028)
    assert not _is_numeric_dtype(make_frame(), "x")


@pytest.mark.parametrize(
    "make_frame",
    [
        pytest.param(lambda: pa.table({"x": pa.array([1], pa.uint8())}), id="pyarrow-uint8"),
        pytest.param(
            lambda: pa.table({"x": pa.array([1.5], pa.float16())}),
            id="pyarrow-halffloat",
            marks=pytest.mark.skipif(
                older_than("pyarrow", "21.0.0"),
                reason="pyarrow < 21 can't build a float16 array from Python floats",
            ),
        ),
        pytest.param(lambda: pl.DataFrame({"x": [1]}, schema={"x": pl.UInt64}), id="polars-uint64"),
        pytest.param(lambda: pd.DataFrame({"x": [1.5]}, dtype="float32"), id="pandas-float32"),
        pytest.param(
            lambda: pd.DataFrame({"x": pd.Series([1.5, 0.0], dtype=pd.SparseDtype("float64"))}),
            id="pandas-sparse",
        ),
    ],
)
def test_is_numeric_dtype_numeric_dtypes(make_frame: Callable[[], DataFrameLike]):
    assert _is_numeric_dtype(make_frame(), "x")


def test_is_numeric_dtype_missing_column(df: DataFrameLike):
    assert _is_numeric_dtype(df, "missing") is False


def test_get_column_levels(frame_constructor: DataFrameConstructor):
    # `data_color()` colors an ordered categorical column by its declared levels, not sorted ones
    text = ["b", "a", None]
    df = frame_constructor({"text": text, "unordered": text, "ordered": text})
    df = cast_to_categorical(df, "unordered", ordered=False)
    df = cast_to_categorical(df, "ordered", ordered=True)

    levels = {col: _get_column_levels(df, col) for col in get_column_names(df)}
    assert levels == {"text": None, "unordered": None, "ordered": ["b", "a"]}


def test_get_column_levels_int_categories():
    # `data_color()` compares levels with cell values, so they keep their type
    df = pd.DataFrame({"x": pd.Categorical([2, 1, 2], categories=[2, 1], ordered=True)})

    assert _get_column_levels(df, "x") == [2, 1]


def test_get_column_levels_pyarrow_chunked():
    # Levels are the non-null union of the chunk dictionaries, in first-seen order
    chunks = [
        pa.DictionaryArray.from_arrays(
            pa.array(indices, pa.int32()), pa.array(dictionary), ordered=True
        )
        for indices, dictionary in [([1, 0], ["b", "a"]), ([0], ["c", None])]
    ]
    df = pa.table({"x": pa.chunked_array(chunks)})
    empty = pa.table({"x": pa.chunked_array([], chunks[0].type)})

    assert _get_column_levels(df, "x") == ["b", "a", "c"]
    assert _get_column_levels(empty, "x") == []


def test_classify_dtype_for_alignment_dtype_matrix(
    matrix_df: DataFrameLike, snapshot: SnapshotAssertion
):
    # GT also right-aligns text columns whose strings all look like numbers, so the final
    # alignment is pinned too
    result = {
        "classification": {
            col: classify_dtype_for_alignment(matrix_df, col) for col in MATRIX_COLUMNS
        },
        "alignment": {col.var: col.column_align for col in GT(matrix_df)._boxhead._d},
    }

    assert snapshot == result


def test_get_cell_dtype_matrix(
    matrix_df: DataFrameLike, frame_constructor: DataFrameConstructor, snapshot: SnapshotAssertion
):
    # Unformatted cells render as `str()` of these values
    result = {
        col: _describe_column(col, _column_cells(matrix_df, col), frame_constructor)
        for col in get_column_names(matrix_df)
    }

    assert snapshot == result


def test_get_cell_offset_index(offset_index_df: pd.DataFrame):
    # Rows are positions, not index labels
    assert _column_cells(offset_index_df, "col2") == ["a", "b", "c"]
    assert list(_get_cells(offset_index_df, "col2", [2, 0])) == ["c", "a"]


@pytest.mark.parametrize("rows", [[0, 1, 2], [2, 0], [1], []], ids=str)
def test_get_cells_matches_get_cell(matrix_df: DataFrameLike, rows: list[int]):
    for col in MATRIX_COLUMNS:
        expected = [_describe(_get_cell(matrix_df, row, col)) for row in rows]
        assert [_describe(value) for value in _get_cells(matrix_df, col, rows)] == expected


def test_get_cells_pyarrow_chunks():
    chunks = [[], [0, 1], [], [2], [3, 4, 5], []]
    df = pa.table({"x": pa.chunked_array(chunks, type=pa.int64())})

    assert list(_get_cells(df, "x", range(6))) == [0, 1, 2, 3, 4, 5]
    assert list(_get_cells(df.slice(1), "x", [4, 0, 1, 1])) == [5, 1, 2, 2]


def test_get_cells_reads_a_cell_when_asked():
    # Reading them all first would hold a column of long lists in memory as Python objects. (Python
    # has no such date, so reading the second cell raises)
    df = pa.table({"x": pa.array([0, 2932897], type=pa.date32())})
    cells = _get_cells(df, "x", [0, 1])

    assert next(cells) == date(1970, 1, 1)
    with pytest.raises(OverflowError):
        next(cells)


def test_get_cells_pandas_keeps_numpy_numbers():
    # As a Python float, this would show as 0.10000000149011612
    cells = list(_get_cells(pd.DataFrame({"x": np.array([0.1], dtype="float32")}), "x", [0]))

    assert isinstance(cells[0], np.float32)
    assert str(cells[0]) == "0.1"


@pytest.mark.parametrize("wrap", [pytest.param(lambda df: df, id="native"), nw.from_native])
def test_get_cell_container_dtypes(df_container_dtypes: pl.DataFrame, wrap: Callable[[Any], Any]):
    "Checks that container dtype entries in polars dfs are returned as lists"
    df = wrap(df_container_dtypes)

    assert _get_cell(df, 0, "col2") == [1, 2, 3]
    assert _get_cell(df, 2, "col2") is None
    assert list(_get_cells(df, "col2", [0, 2])) == [[1, 2, 3], None]


@pytest.mark.parametrize("wrap", [pytest.param(lambda df: df, id="native"), nw.from_native])
def test_get_cell_pandas_object_cell_kept(wrap: Callable[[Any], Any]):
    # Only list and array cells become lists; a pandas object cell keeps its object
    cell = pd.Series([1, 2])
    df = wrap(pd.DataFrame({"x": pd.Series([cell, None], dtype=object)}))

    assert _get_cell(df, 0, "x") is cell
    assert list(_get_cells(df, "x", [0]))[0] is cell


def test_get_column_values(matrix_df: DataFrameLike):
    native_df = nw.to_native(matrix_df, pass_through=True)
    for col in MATRIX_COLUMNS:
        expected = [_describe(value) for value in _native_values(native_df[col])]
        assert [_describe(value) for value in _get_column_values(matrix_df, col)] == expected


def test_get_column_missing(matrix_df: DataFrameLike):
    # Each column's last value is missing
    assert {col: _get_column_missing(matrix_df, col) for col in MATRIX_COLUMNS} == {
        col: [2] for col in MATRIX_COLUMNS
    }


def test_get_column_missing_float_nan(frame_constructor: DataFrameConstructor):
    # A NaN is missing too, whether the backend has it as null (pandas) or as a value
    df = frame_constructor({"x": [math.nan, 1.5, None]})

    assert _get_column_missing(df, "x") == [0, 2]


@pytest.mark.parametrize("wrap", [pytest.param(lambda df: df, id="native"), nw.from_native])
@pytest.mark.parametrize("nullable", [False, True], ids=["pyarrow-backed", "nullable"])
def test_get_column_missing_pandas_nan(wrap: Callable[[Any], Any], nullable: bool):
    # pandas doesn't count a NaN in a pyarrow-backed float column as missing (nor, on pandas 2, in a
    # nullable one), and neither does a Narwhals frame of it (where Narwhals alone would)
    if nullable:
        # (0 / 0 makes a NaN; the constructor would make it pd.NA)
        x = pd.Series([0.0, 1.5, None], dtype="Float64")
        x = x / pd.Series([0.0, 1.0, 1.0], dtype="Float64")
    else:
        x = pd.Series(pa.array([math.nan, 1.5, None]), dtype=pd.ArrowDtype(pa.float64()))
    df = wrap(pd.DataFrame({"x": x}))

    pandas_counts_nan = nullable and pandas_ge_v3
    expected = [0, 2] if pandas_counts_nan else [2]
    assert _get_column_missing(df, "x") == expected


@pytest.mark.skipif(older_than("pyarrow", "26.0.0"), reason="pyarrow < 26 keeps the NaN")
def test_get_column_missing_pyarrow_dictionary_nan():
    # (Narwhals doesn't count a NaN in a dictionary-encoded float column as missing)
    df = pa.table({"x": pa.array([math.nan, 1.5, None]).dictionary_encode()})

    assert _get_column_missing(df, "x") == [0, 2]


@pytest.mark.skipif(not hasattr(pl, "Float16"), reason="needs pl.Float16")
def test_get_column_missing_polars_float16_nan():
    # (Narwhals before 2.24 doesn't count a NaN in a Float16 column as missing)
    df = pl.DataFrame({"x": pl.Series([math.nan, 1.5, None], dtype=pl.Float16)})

    assert _get_column_missing(df, "x") == [0, 2]


def test_set_cell(df: DataFrameLike, frame_constructor: DataFrameConstructor):
    expected_data = {"col1": [1, 2, 3], "col2": ["a", "x", "c"], "col3": [4.0, 5.0, 6.0]}
    expected = frame_constructor(expected_data)

    new_df = _set_cell(df, 1, "col2", "x")
    if new_df is None:
        # Some implementations do in-place modifications
        new_df = df
    assert_frame_equal(new_df, expected)


@pytest.mark.parametrize(
    ("value", "expected"), [(5, "5"), (1.5, "1.5"), (True, "true"), (math.nan, "NaN")]
)
def test_set_cell_polars_casts_to_string(value: Any, expected: str):
    # e.g. a NaN that a formatter passed through
    res = _set_cells_with_set_cell(pl.DataFrame({"x": ["a", "b"]}), "x", {1: value})

    assert res["x"].to_list() == ["a", expected]


def _set_cells_with_set_cell(df: FrameT, column: str, values: dict[int, Any]) -> FrameT:
    for row, value in values.items():
        new_df = _set_cell(df, row, column, value)
        if new_df is not None:
            df = new_df
    return df


def test_set_cell_offset_index(offset_index_df: pd.DataFrame):
    # Rows are positions, not index labels
    res = _set_cells_with_set_cell(offset_index_df, "col2", {1: "x"})

    assert _column_cells(res, "col2") == ["a", "x", "c"]
    assert list(res.index) == [3, 7, 9]


@pytest.mark.parametrize("values", params_set_cells_values)
def test_set_cells(df: DataFrameLike, values: dict[int, str | None]):
    expected = _set_cells_with_set_cell(create_empty_frame(df), "col2", values)
    res = _set_cells(create_empty_frame(df), "col2", values)

    assert_frame_equal(res, expected)
    # Unset rows and None stay missing
    cells = _column_cells(res, "col2")
    assert [None if is_na(res, cell) else cell for cell in cells] == [
        values.get(i) for i in range(3)
    ]


@pytest.mark.parametrize(
    "frame_constructor",
    [
        constructor
        for constructor in frame_constructors
        # (pandas sets strings in place)
        if "pandas_" not in constructor.__name__
    ],
)
def test_set_cells_returns_a_new_frame(df: DataFrameLike):
    res = _set_cells(df, "col2", {2: "z", 0: "x"})

    assert _column_cells(res, "col2") == ["x", "b", "z"]
    assert _column_cells(df, "col2") == ["a", "b", "c"]


def test_set_cells_rows_formatted_out_of_order(frame_constructor: DataFrameConstructor):
    # A later formatter covers an earlier row, so the formatted rows come unsorted (Polars before
    # 1.37 can't `scatter()` to unsorted rows)
    gt = (
        GT(frame_constructor({"x": ["a", "b", "c"]}))
        .fmt(str.upper, columns="x", rows=[2])
        .fmt(str.upper, columns="x", rows=[0])
    )
    body = gt._render_formats("html")._body.body

    assert _column_cells(body, "x") == ["A", "b", "C"]


@pytest.mark.parametrize("values", params_set_cells_values)
def test_set_cells_offset_index(offset_index_df: pd.DataFrame, values: dict[int, str | None]):
    expected = _set_cells_with_set_cell(create_empty_frame(offset_index_df), "col2", values)

    assert_frame_equal(_set_cells(create_empty_frame(offset_index_df), "col2", values), expected)


@pytest.mark.parametrize("value", [5, 1.5, True])
def test_set_cells_non_strings_as_set_cell(df: DataFrameLike, value):
    # Values that aren't strings are set as `_set_cell()` sets them, which differs by backend
    # (polars casts them to strings, pandas raises for most and PyArrow infers a new dtype)
    values = {0: "x", 2: value}

    try:
        expected = _set_cells_with_set_cell(create_empty_frame(df), "col2", values)
    except Exception as e:
        with pytest.raises(type(e)):
            _set_cells(create_empty_frame(df), "col2", values)
    else:
        assert_frame_equal(_set_cells(create_empty_frame(df), "col2", values), expected)


def test_set_cells_one_by_one(df: DataFrameLike, frame_constructor: DataFrameConstructor):
    # PyArrow's `_set_cell()` returns a new table; pandas and polars modify theirs in place
    expected_data = {"col1": [1, 2, 3], "col2": ["a", "x", "y"], "col3": [4.0, 5.0, 6.0]}

    res = _set_cells_one_by_one(df, "col2", {1: "x", 2: "y"})

    assert_frame_equal(res, frame_constructor(expected_data))


def test_reorder(df: DataFrameLike, frame_constructor: DataFrameConstructor):
    res = reorder(df, [2, 0], ["col3", "col1"])

    dst = frame_constructor({"col3": [6.0, 4.0], "col1": [3, 1]})

    native_dst = nw.to_native(dst, pass_through=True)
    if isinstance(native_dst, pd.DataFrame):
        native_dst.index = pd.Index([2, 0])

    assert_frame_equal(res, dst)


def test_reorder_no_rows(df: DataFrameLike):
    res = reorder(df, [], ["col2"])

    assert n_rows(res) == 0
    assert get_column_names(res) == ["col2"]
    assert _get_column_dtype(res, "col2") == _get_column_dtype(df, "col2")


def test_reorder_offset_index(offset_index_df: pd.DataFrame):
    # Rows are positions, and their index labels move with them
    res = reorder(offset_index_df, [2, 0], ["col2"])

    assert _column_cells(res, "col2") == ["c", "a"]
    assert list(res.index) == [9, 3]


@pytest.mark.parametrize("expr", [["col2", "col1"], [1, 0], ["col2", 0], [1, "col1"]])
def test_eval_select_with_list(df: DataFrameLike, expr):
    sel = eval_select(df, expr)
    assert sel == [("col2", 1), ("col1", 0)]


def test_eval_select_with_callable(df: DataFrameLike):
    def expr(col):
        return col == "col2"

    sel = eval_select(df, expr)
    assert sel == [("col2", 1)]


@pytest.mark.parametrize(
    ("expr", "expected"), [(-1, [("col3", 2)]), ([-1, 0], [("col3", 2), ("col1", 0)])]
)
def test_eval_select_negative_int(
    df: DataFrameLike, expr: int | list[int], expected: list[tuple[str, int]]
):
    assert eval_select(df, expr) == expected


@pytest.mark.parametrize(
    ("expr", "message"),
    [("x", "'x'"), (["col1", "x"], "'x'"), (["y", "col2", "x"], "'y', 'x'")],
)
def test_eval_select_unknown_name(df: DataFrameLike, expr: str | list[str], message: str):
    # (Every backend raises, naming the names that aren't columns)
    with pytest.raises(ValueError, match=f"^The table has no column named {message}\\.$"):
        eval_select(df, expr)


def test_unknown_column_raises_in_public_api(df: DataFrameLike):
    with pytest.raises(ValueError, match="no column named 'colx'"):
        GT(df).fmt_number(columns=["col1", "colx"])
    with pytest.raises(ValueError, match="no column named 'colx'"):
        GT(df).cols_hide("colx")


def test_polars_columns_callable_in_public_api():
    df = pl.DataFrame({"x1": [1.5], "x2": [2.5], "z": ["a"]})

    html = GT(df).fmt_number(columns=lambda col: col.startswith("x")).as_raw_html()

    assert ">1.50<" in html
    assert ">2.50<" in html
    assert ">a<" in html


def test_polars_columns_callable_keeps_selectors_working():
    df = pl.DataFrame({"x1": [1.5], "z": ["a"]})

    assert eval_select(df, pl.selectors.numeric()) == [("x1", 0)]
    assert eval_select(df, pl.col("z")) == [("z", 1)]


@pytest.mark.parametrize(
    "expr",
    [
        pl.selectors.exclude("col3"),
        pl.selectors.starts_with("col1") | pl.selectors.starts_with("col2"),
        [pl.col("col1"), pl.col("col2")],
        [pl.col("col1"), pl.selectors.by_name("col2")],
        pl.col("col1", "col2"),
        pl.all().exclude("col3"),
    ],
)
def test_eval_select_with_list_pl_selector(expr):
    df = pl.DataFrame({"col1": [1, 2, 3], "col2": ["a", "b", "c"], "col3": [4.0, 5.0, 6.0]})
    sel = eval_select(df, expr)
    assert sel == [("col1", 0), ("col2", 1)]


@pytest.mark.parametrize("expr", [["col2", 1.2]])
def test_eval_select_list_entry_type_raises(df: DataFrameLike, expr):
    if isinstance(df, pl.DataFrame):
        pytest.skip("polars has its own registration, with its own errors")
    with pytest.raises(TypeError) as exc_info:
        eval_select(df, expr)

    assert "Only int, str and Narwhals selectors are supported." in str(exc_info.value.args[0])


@pytest.mark.parametrize("expr", [3.45, {"col2"}, ("col2",)])
def test_eval_select_expr_type_raises(df: DataFrameLike, expr):
    if isinstance(df, pl.DataFrame):
        pytest.skip("polars has its own registration, with its own errors")
    with pytest.raises(NotImplementedError) as exc_info:
        eval_select(df, expr)

    assert "Unsupported selection expr: " in str(exc_info.value.args[0])


@pytest.mark.parametrize("expr", [3.45, {6}, (7.8,)])
def test_eval_select_polars_raises(expr):
    df = pl.DataFrame({"col1": [1, 2, 3], "col2": ["a", "b", "c"], "col3": [4.0, 5.0, 6.0]})
    with pytest.raises(TypeError) as exc_info:
        eval_select(df, expr)

    assert "Unsupported selection expr type:" in str(exc_info.value.args[0])


def test_eval_selector_polars_list_raises():
    expr = ["col1", 1.2]
    df = pl.DataFrame({"col1": [], "col2": [], "col3": []})
    with pytest.raises(TypeError) as exc_info:
        eval_select(df, expr)

    assert "entry 1 is type: <class 'float'>" in str(exc_info.value.args[0])


@pytest.mark.parametrize(
    ("expr", "expected"),
    [
        pytest.param(ncs.numeric(), [("col1", 0), ("col3", 2)], id="selector"),
        pytest.param(ncs2.numeric(), [("col1", 0), ("col3", 2)], id="stable-v2-selector"),
        # (In the expression's order, as Polars)
        pytest.param(nw_main.col("col3", "col1"), [("col3", 2), ("col1", 0)], id="col"),
        pytest.param(nw.col("col3", "col1"), [("col3", 2), ("col1", 0)], id="stable-v2-col"),
        # (A list is the union of its entries, in first-seen order)
        pytest.param(
            ["col3", "col2", ncs.numeric()], [("col3", 2), ("col2", 1), ("col1", 0)], id="list"
        ),
        pytest.param([-1, ncs.string()], [("col3", 2), ("col2", 1)], id="negative-position"),
        pytest.param(ncs.by_dtype(nw.Date), [], id="no-match"),
    ],
)
def test_eval_select_narwhals(df: DataFrameLike, expr: Any, expected: list[tuple[str, int]]):
    assert eval_select(df, expr) == expected


def test_eval_select_narwhals_renamed_output_raises(df: DataFrameLike):
    with pytest.raises(ValueError, match="^The table has no column named 'z'\\.$"):
        eval_select(df, nw.col("col1").alias("z"))


def test_eval_select_narwhals_unknown_name_raises(df: DataFrameLike):
    with pytest.raises(ValueError, match="^The table has no column named 'x', 'y'\\.$"):
        eval_select(df, ["x", ncs.numeric(), "y"])


def test_eval_select_polars_and_narwhals_selectors_raise():
    df = pl.DataFrame({"a": [1], "b": ["x"]})
    with pytest.raises(TypeError, match="Only int, str and Narwhals selectors are supported"):
        eval_select(df, [pl.col("a"), ncs.numeric()])


@pytest.mark.parametrize(
    "keys, expected",
    [
        (["b", "a", "b", "c"], {"a": [1], "b": [0, 2], "c": [3]}),
        ([2, 1, 2], {1: [1], 2: [0, 2]}),
        ([True, False, True], {False: [1], True: [0, 2]}),
    ],
)
def test_group_splits(
    frame_constructor: DataFrameConstructor, keys: list[Any], expected: dict[Any, list[int]]
):
    splits = group_splits(frame_constructor({"g": keys}), "g")

    # Compared as dicts: polars doesn't keep the group order, and GT orders groups itself
    assert splits == expected
    # A dict can't tell True from 1, and GT labels each group with `str()` of its key
    assert sorted(map(str, splits)) == sorted(map(str, expected))
    assert [type(row) for rows in splits.values() for row in rows] == [int] * len(keys)


def test_group_splits_nan_keys(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"g": [1.5, math.nan, None, math.nan]})

    # pandas counts NaN as missing; polars and pyarrow count it as a value, with one group
    expected = by_backend(
        df,
        pandas={1.5: [0], None: [1, 2, 3]},
        polars={1.5: [0], "NaN": [1, 3], None: [2]},
        pyarrow={1.5: [0], "NaN": [1, 3], None: [2]},
    )
    assert group_splits(df, "g") == expected


@pytest.mark.parametrize(
    "make_frame",
    [
        # Built from Arrow: pandas' own constructors turn a NaN into a null
        pytest.param(
            lambda data: pa.table(data).to_pandas(types_mapper=pd.ArrowDtype), id="pandas-arrow"
        ),
        # A masked array keeps NaN as a value when only the nulls are masked
        pytest.param(
            lambda data: pd.DataFrame(
                {
                    **data,
                    "g": pd.arrays.FloatingArray(
                        np.array(data["g"], dtype=float), np.array([v is None for v in data["g"]])
                    ),
                }
            ),
            id="pandas-Float64",
        ),
        pytest.param(pl.DataFrame, id="polars"),
        pytest.param(pa.table, id="pyarrow"),
    ],
)
def test_render_nan_group_key(make_frame: Callable[[dict[str, list[Any]]], Any]):
    # NaN is a value, not a null, in these columns: its rows get their own group
    df = make_frame({"g": [1.5, math.nan, None, math.nan], "x": [1, 2, 3, 4]})

    gt = GT(df, groupname_col="g")

    html_labels = re.findall(r'<th class="gt_group_heading"[^>]*>([^<]*)</th>', gt.as_raw_html())
    latex_labels = re.findall(r"\\multicolumn\{1\}\{l\}\{([^}]*)\}", gt.as_latex())
    assert html_labels == latex_labels == ["1.5", "NaN", ""]
    # Renderers and `summary_rows(groups=)` find a group by comparing ids with `==`
    fns = by_backend(
        df,
        pandas={"Sum": lambda group: group[["x"]].sum()},
        polars={"Sum": pl.col("x").sum()},
        pyarrow={"Sum": lambda tbl: pa.table({"x": [pc.sum(tbl["x"]).as_py()]})},
        narwhals={"Sum": lambda group: group.select(nw.col("x").sum())},
    )
    assert gt.summary_rows(fns=fns, groups=["NaN"]).as_raw_html().count(">Sum<") == 1


def test_render_decimal_nan_group_key():
    # A polars `Object` column can hold a `Decimal` NaN, whose rows are one group, as float NaNs are
    g = pl.Series("g", [Decimal("1.5"), Decimal("NaN"), Decimal("NaN")], dtype=pl.Object)
    df = pl.DataFrame([g, pl.Series("x", [1, 2, 3])])

    gt = GT(df, groupname_col="g")

    html_labels = re.findall(r'<th class="gt_group_heading"[^>]*>([^<]*)</th>', gt.as_raw_html())
    latex_labels = re.findall(r"\\multicolumn\{1\}\{l\}\{([^}]*)\}", gt.as_latex())
    assert html_labels == latex_labels == ["1.5", "NaN"]


@pytest.mark.parametrize(
    "keys, expected",
    [
        (["b", None, "a", None], {"a": [2], "b": [0], None: [1, 3]}),
        ([None, None], {None: [0, 1]}),
    ],
)
@pytest.mark.parametrize("categorical", [False, True])
def test_group_splits_null_keys(
    frame_constructor: DataFrameConstructor,
    keys: list[Any],
    expected: dict[Any, list[int]],
    categorical: bool,
):
    df = frame_constructor({"g": keys})
    if categorical:
        if (
            keys == [None, None]
            and native_backend(df) == "polars"
            and older_than("polars", "1.20.0")
        ):
            pytest.skip("polars < 1.20 can't cast a Null column to Categorical")
        df = cast_to_categorical(df, "g", ordered=False)

    assert group_splits(df, "g") == expected


def test_render_body_null_group_keys(frame_constructor: DataFrameConstructor):
    values = [11, 12, 13, 14, 15]
    df = frame_constructor({"g": ["b", None, "a", None, "b"], "x": values})

    body = create_body_component_h(GT(df, groupname_col="g")._build_data("html"))

    assert [value for value in values if f">{value}<" not in body] == []


@pytest.mark.parametrize("categorical", [False, True])
def test_render_null_group_keys_matches_polars(
    frame_constructor: DataFrameConstructor, categorical: bool
):
    data = {"g": ["b", None, "a", None, "b"], "x": [1, 2, 3, 4, 5]}
    df = frame_constructor(data)
    if categorical:
        df = cast_to_categorical(df, "g", ordered=False)

    # The table id is random unless pinned
    html = GT(df, groupname_col="g", id="t").as_raw_html()
    html_pl = GT(pl.DataFrame(data), groupname_col="g", id="t").as_raw_html()

    assert html == html_pl


def test_render_null_group_keys_pandas_arrow_dictionary():
    data = {"g": ["b", None, "a", None, "b"], "x": [1, 2, 3, 4, 5]}
    keys = pa.array(data["g"]).dictionary_encode()
    df = pd.DataFrame({**data, "g": pd.array(keys, dtype=pd.ArrowDtype(keys.type))})

    html = GT(df, groupname_col="g", id="t").as_raw_html()
    html_pl = GT(pl.DataFrame(data), groupname_col="g", id="t").as_raw_html()

    assert html == html_pl


@pytest.mark.skipif(not hasattr(pa, "string_view"), reason="requires pyarrow>=16")
@pytest.mark.parametrize("groupname_col", [None, "g"])
def test_render_pyarrow_string_view_dictionary(groupname_col: str | None):
    # Polars exports an unordered categorical this way at its newest compat level
    keys = ["b", None, "a", None, "b"]
    x = [1, 2, 3, 4, 5]
    df_view = pa.table({"g": pa.array(keys, pa.string_view()).dictionary_encode(), "x": x})
    df_string = pa.table({"g": pa.array(keys, pa.string()).dictionary_encode(), "x": x})

    html_view = GT(df_view, groupname_col=groupname_col, id="t").as_raw_html()
    html_string = GT(df_string, groupname_col=groupname_col, id="t").as_raw_html()

    assert html_view == html_string


@pytest.mark.skipif(not hasattr(pa, "string_view"), reason="requires pyarrow>=16")
@pytest.mark.parametrize("groupname_col", [None, "g"])
def test_render_pyarrow_string_view_null_and_empty_keys(groupname_col: str | None):
    # (PyArrow encodes a string_view's null as "", so their rows were taken as one group)
    keys = ["b", None, "a", ""]
    x = [1, 2, 3, 4]
    df_view = pa.table({"g": pa.array(keys, pa.string_view()), "x": x})
    df_string = pa.table({"g": pa.array(keys, pa.string()), "x": x})

    assert sorted(group_splits(df_view, "g").items(), key=str) == sorted(
        {"b": [0], None: [1], "a": [2], "": [3]}.items(), key=str
    )
    html_view = GT(df_view, groupname_col=groupname_col, id="t").as_raw_html()
    html_string = GT(df_string, groupname_col=groupname_col, id="t").as_raw_html()
    assert html_view == html_string


def test_group_splits_offset_index(offset_index_df: pd.DataFrame):
    # Rows are positions, not index labels
    assert group_splits(offset_index_df, "col2") == {"a": [0], "b": [1], "c": [2]}


def test_validate_selector_list_accepts_exprs_and_rejects_other_entries():
    _validate_selector_list([pl.selectors.by_name("a"), pl.col("a")])

    with pytest.raises(TypeError, match="entry 1 is type: <class 'str'>"):
        _validate_selector_list([pl.col("a"), "a"])


@pytest.mark.parametrize("row_count", [3, 0])
def test_create_empty_frame(df: DataFrameLike, row_count: int):
    res = create_empty_frame(df[:row_count])

    assert type(res) is type(df)
    res_nw = nw.from_native(res, eager_only=True)
    assert res_nw.schema == {col: nw.String() for col in ["col1", "col2", "col3"]}
    assert [res_nw[col].null_count() for col in res_nw.columns] == [row_count] * 3


def test_create_empty_frame_native_dtypes(df: DataFrameLike):
    # pandas gets the "string" dtype (pd.NA as missing value) on both pandas 2 and 3
    expected = by_backend(df, pandas=pd.StringDtype(), polars=pl.String, pyarrow=pa.string())

    res = nw.to_native(create_empty_frame(df), pass_through=True)

    assert [_get_column_dtype(res, col) for col in get_column_names(res)] == [expected] * 3


def test_create_empty_frame_offset_index(offset_index_df: pd.DataFrame):
    assert list(create_empty_frame(offset_index_df).index) == [3, 7, 9]


def test_null_to_none(
    matrix_df: DataFrameLike,
    frame_constructor: DataFrameConstructor,
):
    # A body cell left null reads back as None (pandas included, where it holds pd.NA)
    native_df = nw.to_native(matrix_df, pass_through=True)
    body = _set_cells(create_empty_frame(native_df), "str", {0: "x", 2: "z"})
    expected: dict[str, list[Any]] = {col: [None] * 3 for col in MATRIX_COLUMNS}
    expected["str"] = ["x", None, "z"]
    if matrix_df is not native_df:
        body = nw.from_native(body)

    res = null_to_none(body)

    assert type(res) is type(body)
    assert {col: _column_cells(res, col) for col in MATRIX_COLUMNS} == expected


def test_null_to_none_offset_index(offset_index_df: pd.DataFrame):
    body = _set_cells(create_empty_frame(offset_index_df), "col2", {0: "x"})

    res = null_to_none(body)

    assert _column_cells(res, "col2") == ["x", None, None]
    assert list(res.index) == [3, 7, 9]


def test_validate_frame_dupe_cols():
    df = pd.DataFrame([[1, 2, 3]], columns=["x", "x", "y"])

    with pytest.raises(ValueError) as exc_info:
        validate_frame(df)

    assert "Column names must be unique" in str(exc_info.value.args[0])


@pytest.mark.parametrize("wrap", [pytest.param(lambda df: df, id="native"), nw.from_native])
def test_validate_frame_multi_index(wrap: Callable[[Any], Any]):
    df = pd.DataFrame(
        [[1, 2, 3]], columns=pd.MultiIndex.from_tuples([("a", "x"), ("a", "y"), ("b", "x")])
    )

    with pytest.raises(ValueError) as exc_info:
        validate_frame(wrap(df))

    assert "MultiIndex columns are not supported" in str(exc_info.value.args[0])


def test_validate_frame_non_str_cols_warning(snapshot):
    df = pd.DataFrame({"x": [1], 55: [2], "y": [3], 99: [4]})

    with pytest.warns(UserWarning) as record:
        validate_frame(df)

    assert len(record) == 1
    assert snapshot == record[0].message.args[0]


@pytest.mark.parametrize("wrap", [pytest.param(lambda df: df, id="native"), nw.from_native])
def test_validate_frame_non_str_cols_result(wrap: Callable[[Any], Any]):
    df = pd.DataFrame({"x": [1], 55: [2], "y": [3], 99: [4]})

    with pytest.warns(UserWarning, match="contains non-string column names"):
        res = validate_frame(wrap(df))

    assert type(res) is type(wrap(df))
    assert list(res.columns) == ["x", "55", "y", "99"]


def test_validate_frame_passthrough(df: DataFrameLike):
    native = nw.to_native(df, pass_through=True)
    assert nw.to_native(validate_frame(df), pass_through=True) is native


def test_is_series(ser: SeriesLike):
    assert is_series(ser)


def test_is_series_false():
    assert not is_series(1)


def test_to_list_dtype_matrix(series_constructor: SeriesConstructor, snapshot: SnapshotAssertion):
    # `data_color(fn=...)` gets these values
    result = {
        col: _describe_column(col, to_list(series_constructor(values)), series_constructor)
        for col, values in DTYPE_MATRIX.items()
    }

    assert snapshot == result


@pytest.mark.parametrize("series_constructor", narwhals_series_constructors)
def test_to_list_narwhals_series(series_constructor: SeriesConstructor):
    # A Narwhals series gives the values of the series it wraps
    for values in DTYPE_MATRIX.values():
        ser = series_constructor(values)
        assert isinstance(ser, nw.Series)
        expected = [_describe(value) for value in _native_values(ser.to_native())]
        assert [_describe(value) for value in to_list(ser)] == expected


@pytest.mark.parametrize("indexes, expected", [([2, 0], [3.5, 1.5]), ([], [])])
def test_get_rows(series_constructor: SeriesConstructor, indexes: list[int], expected: list[float]):
    ser = series_constructor([1.5, 2.5, 3.5])
    rows = get_rows(ser, indexes)

    assert type(rows) is type(ser)
    assert to_list(rows) == expected


@pytest.mark.skipif(not hasattr(pa, "string_view"), reason="requires pyarrow>=16")
def test_get_rows_pyarrow_string_view():
    # (PyArrow has no `take` for a string_view)
    chunked = pa.chunked_array([["a", None], ["c"]], pa.string_view())
    for ser in [
        pa.array(["a", None, "c"], pa.string_view()),
        chunked,
        nw.from_native(chunked, series_only=True),
    ]:
        assert to_list(get_rows(ser, [2, 1])) == ["c", None]
    tbl = pa.table({"x": pa.array(["a", "b", "a"], pa.string_view())})
    html = GT(tbl).data_color(palette=["red", "blue"]).as_raw_html()
    assert html.count("background-color: #ff0000;") == 2


def test_get_rows_offset_index(offset_index_df: pd.DataFrame):
    # Rows are positions, not index labels
    assert to_list(get_rows(offset_index_df["col2"], [2, 0])) == ["c", "a"]


@pytest.mark.parametrize("column", MATRIX_COLUMNS)
def test_is_na_dtype_matrix(matrix_df: DataFrameLike, column: str):
    # `is_na()` must recognize each backend's own missing value (None, nan, NaT or NA) in every dtype
    cells = _column_cells(matrix_df, column)

    assert [is_na(matrix_df, cell) for cell in cells] == [False, False, True]


def test_is_na_scalars(df: DataFrameLike, snapshot: SnapshotAssertion):
    # A cell holding an array or a list isn't missing, even if its elements are. pandas scalars
    # can't come out of a polars or pyarrow frame, so both say they aren't missing
    assert snapshot == {name: _is_na_or_error(df, x) for name, x in IS_NA_SCALARS.items()}


def test_is_na_agnostic(snapshot: SnapshotAssertion):
    assert snapshot == {name: _is_na_or_error(Agnostic(), x) for name, x in IS_NA_SCALARS.items()}


@pytest.mark.parametrize("nan", [Decimal("NaN"), Decimal("-NaN")], ids=str)
def test_is_na_decimal_nan(df: DataFrameLike, nan: Decimal):
    # A `Decimal` NaN is missing, as a float NaN is; an infinite `Decimal` is a value
    assert is_na(df, nan)
    assert is_na(Agnostic(), nan)
    assert not is_na(df, Decimal("Infinity"))

    # (pandas' own `isna()` raises for a signaling NaN)
    assert is_na(Agnostic(), Decimal("sNaN"))


def test_values_handed_to_user_callables(
    frame_constructor: DataFrameConstructor, snapshot: SnapshotAssertion
):
    # Callbacks get the backend's own scalars (NumPy ones on pandas) and a missing value as None,
    # float NaN included on polars and pyarrow, where NaN is a value rather than a null
    data = {
        "int": [1, None],
        "float": [1.5, None],
        "float_nan": [1.5, float("nan")],
        "str": ["a", None],
        "datetime": [datetime(2024, 1, 1, 12, 30), None],
    }
    gt = GT(frame_constructor(data))

    result: dict[str, dict[str, list[str]]] = {
        "fmt": {},
        "sub_values": {},
        "from_column": {},
        "data_color": {},
        "text_transform": {},
    }
    for col in data:
        fmt_args: list[Any] = []
        sub_values_args: list[Any] = []
        from_column_args: list[Any] = []
        color_args: list[Any] = []
        text_args: list[Any] = []

        gt.fmt(_recorder(fmt_args, lambda x: ""), columns=col).as_raw_html()
        gt.sub_values(
            columns=col, fn=_recorder(sub_values_args, lambda x: False), replacement=""
        ).as_raw_html()
        gt.tab_style(
            style.fill(color=from_column(col, fn=_recorder(from_column_args, lambda x: "red"))),
            loc.body(columns=col),
        ).as_raw_html()
        gt.data_color(
            columns=col, fn=_recorder(color_args, lambda xs: [None] * len(xs))
        ).as_raw_html()
        gt.text_transform(loc.body(columns=col), _recorder(text_args, lambda x: x)).as_raw_html()

        # `data_color()` calls `fn` once, with the whole column as a list
        [column_values] = color_args
        assert type(column_values) is list

        result["fmt"][col] = [_describe(value) for value in fmt_args]
        result["sub_values"][col] = [_describe(value) for value in sub_values_args]
        result["from_column"][col] = [_describe(value) for value in from_column_args]
        result["data_color"][col] = [_describe(value) for value in column_values]
        # `text_transform()` gets the rendered text of non-missing cells
        result["text_transform"][col] = [_describe(arg) for arg in text_args]

    assert snapshot == result


def test_pandas_array_cells_render():
    df = pd.DataFrame({"x": [np.array([1, 2]), np.array([3])], "y": [[1, 2], [3]]})

    html = GT(df).as_raw_html()
    assert ">[1 2]</td>" in html
    assert ">[1, 2]</td>" in html

    assert "[1 2] & [1, 2]" in GT(df).as_latex()


def test_frame_rendering(df: DataFrameLike, snapshot):
    gt = GT(df).fmt_number(columns="col3", decimals=0).fmt_currency(columns="col1")
    assert create_body_component_h(gt._build_data("html")) == snapshot


def test_copy_keeps_dtypes(matrix_df: DataFrameLike):
    res = copy_data(matrix_df)

    assert_frame_equal(res, matrix_df)
    native_res = nw.to_native(res, pass_through=True)
    native_df = nw.to_native(matrix_df, pass_through=True)
    if isinstance(native_df, pa.Table):
        # (Including a categorical's order, and the schema's metadata. A table is immutable, so
        # the copy may be the table itself)
        assert native_res.schema.equals(native_df.schema, check_metadata=True)
    else:
        assert native_res is not native_df


def test_copy_data_keeps_pyarrow_schema():
    # A table in more than one chunk, whose schema has metadata and a column that can't be null
    schema = pa.schema(
        [
            pa.field("x", pa.dictionary(pa.int8(), pa.string(), ordered=True), nullable=False),
            pa.field("y", pa.list_(pa.int64())),
        ],
        metadata={"source": "test"},
    )
    batch = pa.record_batch(
        [
            pa.array(["b", "a"]).dictionary_encode().cast(schema.field("x").type),
            pa.array([[1], None]),
        ],
        schema=schema,
    )
    table = pa.Table.from_batches([batch, batch])

    res = copy_data(table)

    assert res.equals(table, check_metadata=True)
    assert res.schema.field("x").type.ordered
    assert not res.schema.field("x").nullable
    assert res.column("y").to_pylist() == [[1], None, [1], None]


def test_copy_is_independent(df: DataFrameLike):
    # GT sets some cells on a copy of the body, in place for pandas and polars
    body = create_empty_frame(df)

    _set_cell(copy_data(body), 0, "col2", "x")

    assert all(is_na(body, cell) for cell in _column_cells(body, "col2"))


def test_eval_aggregate_pandas(df: DataFrameLike):
    def expr(df):
        return pd.Series({"col1_sum": sum(df["col1"]), "col3_max": max(df["col3"])})

    # Only pandas supports callable aggregation expressions that return a pandas Series
    if isinstance(df, nw.DataFrame):
        with pytest.raises(ValueError, match="Result must be a Narwhals DataFrame"):
            eval_aggregate(df, expr)
        return

    if isinstance(df, pl.DataFrame):
        with pytest.raises(TypeError) as exc_info:
            eval_aggregate(df, expr)
        assert "cannot create expression literal for value of type function" in str(
            exc_info.value.args[0]
        )
        return

    if isinstance(df, pa.Table):
        with pytest.raises(TypeError) as exc_info:
            eval_aggregate(df, expr)
        assert "unsupported operand type(s)" in str(exc_info.value.args[0])
        return

    result = eval_aggregate(df, expr)
    assert result == {"col1_sum": 6, "col3_max": 6.0}


@pytest.mark.parametrize(
    "expr,expected",
    [
        (pl.col("col1").sum(), {"col1": 6}),
        (pl.col("col2").first(), {"col2": "a"}),
        (pl.col("col3").max(), {"col3": 6.0}),
    ],
)
def test_eval_aggregate_polars(df: DataFrameLike, expr, expected):
    # Only polars supports polars expression aggregations
    if not isinstance(df, pl.DataFrame):
        with pytest.raises(TypeError) as exc_info:
            eval_aggregate(df, expr)
        assert "'Expr' object is not callable" in str(exc_info.value.args[0])
        return

    result = eval_aggregate(df, expr)
    assert result == expected


@pytest.mark.parametrize("frame_constructor", narwhals_frame_constructors)
def test_eval_aggregate_narwhals(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"a": [1, 2, 3], "b": ["x", "y", "z"]})

    result = eval_aggregate(df, lambda df: df.select(nw.col("a").sum(), nw.col("b").max()))

    assert result == {"a": 6, "b": "z"}


@pytest.mark.parametrize(
    "expr, message",
    [
        (lambda df: df["a"].sum(), "Result must be a Narwhals DataFrame"),
        (lambda df: df.select("a"), "Expression must produce exactly 1 row"),
    ],
)
def test_eval_aggregate_narwhals_raises(expr: Callable[[Any], Any], message: str):
    df = nw.from_native(pl.DataFrame({"a": [1, 2, 3]}))

    with pytest.raises(ValueError, match=message):
        eval_aggregate(df, expr)


def test_eval_aggregate_with_nulls(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"a": [1, None, 3]})

    if isinstance(df, nw.DataFrame):

        def expr(df):
            return df.select(nw.col("a").sum())

    if isinstance(df, pd.DataFrame):

        def expr(df):
            return pd.Series({"a": df["a"].sum()})

    if isinstance(df, pl.DataFrame):
        expr = pl.col("a").sum()

    if isinstance(df, pa.Table):

        def expr(tbl):
            s = pa.compute.sum(tbl.column("a"))
            return pa.table({"a": [s.as_py()]})

    result = eval_aggregate(df, expr)
    assert result == {"a": 4}


@pytest.mark.parametrize(
    ("expr", "expected"),
    [
        pytest.param(nw.col("a").sum(), {"a": 4}, id="one-column"),
        pytest.param(nw.col("a", "b").max(), {"a": 3, "b": 2.5}, id="two-columns"),
    ],
)
def test_eval_aggregate_narwhals_expr(
    frame_constructor: DataFrameConstructor, expr: Any, expected: dict[str, Any]
):
    df = frame_constructor({"a": [1, None, 3], "b": [1.5, 2.5, None]})

    result = eval_aggregate(df, expr)

    assert result == expected
    # (Python scalars, not NumPy ones, on pandas too)
    assert all(type(value) in (int, float) for value in result.values())


def test_eval_aggregate_narwhals_namespaces_agree(df: DataFrameLike):
    assert eval_aggregate(df, nw_main.col("col1", "col3").sum()) == eval_aggregate(
        df, nw.col("col1", "col3").sum()
    )


def test_eval_aggregate_narwhals_expr_raises(df: DataFrameLike):
    with pytest.raises(ValueError, match=r"exactly 1 row \(aggregation\). Got 3 rows."):
        eval_aggregate(df, nw.col("col1"))


def test_eval_aggregate_narwhals_expr_all_missing(frame_constructor: DataFrameConstructor):
    df = reorder(frame_constructor({"a": [1.0, None]}), [1], ["a"])

    result = eval_aggregate(df, nw.col("a").mean())["a"]

    # NaN on a plain pandas (NumPy-backed) frame, None elsewhere: both are missing to `is_na()`
    if frame_constructor.__name__ in {"pandas_constructor", "narwhals_pandas_constructor"}:
        assert math.isnan(result)
    else:
        assert result is None
    assert is_na(df, result)


def test_eval_aggregate_singledispatch_fallback(df: DataFrameLike):
    # A frame type with no registration (e.g. modin) evaluates a Narwhals expression only
    fallback = eval_aggregate.dispatch(object)
    assert fallback(df, nw.col("col1").sum()) == {"col1": 6}
    with pytest.raises(NotImplementedError, match="eval_aggregate not implemented"):
        fallback(df, lambda d: d)


def test_eval_aggregate_pandas_raises():
    df = pd.DataFrame({"a": [1, 2, 3]})

    def expr(df):
        return {"a": df["a"].sum()}

    with pytest.raises(ValueError) as exc_info:
        eval_aggregate(df, expr)
    assert "Result must be a pandas Series" in str(exc_info.value)


def test_eval_aggregate_polars_raises():
    df = pl.DataFrame({"a": [1, 2, 3]})
    expr = pl.col("a")

    with pytest.raises(ValueError) as exc_info:
        eval_aggregate(df, expr)
    assert "Expression must produce exactly 1 row" in str(exc_info.value)


def test_eval_aggregate_pyarrow_raises1():
    df = pa.table({"a": [1, 2, 3]})

    def expr(tbl):
        s = pa.compute.sum(tbl.column("a"))
        return {"a": [s.as_py()]}

    with pytest.raises(ValueError) as exc_info:
        eval_aggregate(df, expr)
    assert "Result must be a PyArrow Table" in str(exc_info.value)


def test_eval_aggregate_pyarrow_raises2():
    df = pa.table({"a": [1, 2, 3]})

    def expr(tbl):
        return pa.table({"a": tbl.column("a")})

    with pytest.raises(ValueError) as exc_info:
        eval_aggregate(df, expr)
    assert "Expression must produce exactly 1 row (aggregation)" in str(exc_info.value)


def test_eval_transform(df: DataFrameLike):
    if isinstance(df, (pd.DataFrame, nw.DataFrame)):

        def expr(df):
            return df["col1"] > 1

    if isinstance(df, pl.DataFrame):
        expr = pl.col("col1") > 1

    if isinstance(df, pa.Table):

        def expr(tbl):
            # a ChunkedArray, since Table columns are chunked
            return pa.compute.greater(tbl["col1"], 1)

    assert eval_transform(df, expr) == [False, True, True]


def test_eval_transform_pyarrow_array():
    df = pa.table({"a": [1, 2, 3]})

    def expr(tbl):
        return pa.compute.greater(tbl["a"], 1).combine_chunks()

    assert eval_transform(df, expr) == [False, True, True]


def test_eval_transform_wrong_type_raises(df: DataFrameLike):
    # polars evaluates the list as one literal expression per item, all named "literal"
    expected_error: dict[Backend, tuple[type[Exception], str]] = {
        "pandas": (ValueError, "Result must be a pandas Series"),
        "polars": (pl.exceptions.DuplicateError, "literal"),
        "pyarrow": (ValueError, "Result must be an Arrow Array or ChunkedArray"),
    }
    error_type, pattern = expected_error[native_backend(df)]
    if isinstance(df, nw.DataFrame):
        error_type, pattern = ValueError, "Result must be a Narwhals Series"

    with pytest.raises(error_type, match=pattern):
        eval_transform(df, lambda _: [False, True, True])


def test_eval_transform_wrong_length_raises(df: DataFrameLike):
    with pytest.raises(ValueError, match=r"Input data: 3\.\nResult: 2\."):
        eval_transform(df, lambda data: data["col1"][:2])


def test_eval_transform_polars_multiple_columns_raises():
    df = pl.DataFrame({"a": [1, 2, 3], "b": [4, 5, 6]})

    with pytest.raises(ValueError, match="Result must be a single column. Received 2 columns."):
        eval_transform(df, pl.col("a", "b") > 1)


def test_eval_transform_narwhals_expr(df: DataFrameLike):
    assert eval_transform(df, nw.col("col1") * 2) == [2, 4, 6]


def test_eval_transform_narwhals_expr_of_either_namespace(df: DataFrameLike):
    import narwhals

    assert eval_transform(df, narwhals.col("col1") > 1) == eval_transform(df, nw.col("col1") > 1)


@pytest.mark.parametrize("frame_constructor", narwhals_frame_constructors)
def test_eval_narwhals_function_result_of_the_main_namespace(
    frame_constructor: DataFrameConstructor,
):
    df = frame_constructor({"a": [1, 2, 3]})

    def to_main(frame: nw.DataFrame) -> nw_main.DataFrame:
        return nw_main.from_native(frame.to_native(), eager_only=True)

    assert eval_transform(df, lambda frame: to_main(frame)["a"]) == [1, 2, 3]
    assert eval_aggregate(df, lambda frame: to_main(frame).select(nw_main.col("a").sum())) == {
        "a": 6
    }


@pytest.mark.parametrize(
    ("expr", "error"),
    [
        (nw.col("col1", "col3") > 1, "Result must be a single column. Received 2 columns."),
        (nw.exclude("col1", "col2", "col3"), "Result must be a single column. Received 0 columns."),
        (nw.col("col1").sum(), "Result must be same length as input data"),
    ],
)
def test_eval_transform_narwhals_expr_raises(df: DataFrameLike, expr: Any, error: str):
    with pytest.raises(ValueError, match=error):
        eval_transform(df, expr)


def test_eval_mask_narwhals_expr_keeps_output_order(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"a": [1, 2, 3], "b": [6, 5, 4]})
    assert list(eval_mask(df, nw.col("b", "a") >= 3).items()) == [
        ("b", [True, True, True]),
        ("a", [False, False, True]),
    ]


@pytest.mark.parametrize(
    ("expr", "expected"),
    [
        pytest.param(pl.col("x") > 1, [1, 2], id="some"),
        pytest.param(pl.col("x") > 5, [], id="none"),
        # (`filter` broadcasts a scalar to every row)
        pytest.param(pl.lit(True), [0, 1, 2], id="broadcast-scalar"),
        pytest.param(pl.lit(False), [], id="broadcast-false"),
        pytest.param(pl.col("x").mean() > 0, [0, 1, 2], id="broadcast-aggregate"),
    ],
)
def test_eval_filter_polars(expr: pl.Expr, expected: list[int]):
    assert eval_filter(pl.DataFrame({"x": [1, 2, 3]}), expr) == expected


@pytest.mark.parametrize(
    ("data", "expr", "expected"),
    [
        pytest.param({"a": [1, 6], "b": [7, 2]}, pl.nth(0) > 5, [1], id="nth"),
        pytest.param({"a": [1, 6], "b": [7, 2]}, pl.selectors.first() > 5, [1], id="cs-first"),
        pytest.param(
            {"a": [5, 0, 7], "b": [1, 2, 3]}, pl.all_horizontal(pl.all() > 0), [0, 2], id="all"
        ),
        pytest.param(
            {"a": [0] * 151, "b": [101] + [0] * 150},
            pl.any_horizontal(pl.selectors.numeric() > 100),
            [0],
            id="any-numeric",
        ),
        pytest.param({"a": [1, 6, 3]}, pl.all() > 1, [1, 2], id="wildcard-of-one-column"),
        pytest.param(
            {"__row_number__": [9, 1, 8], "b": [1, 2, 3]},
            pl.col("__row_number__") > 5,
            [0, 2],
            id="user-row-number",
        ),
    ],
)
def test_eval_filter_polars_sees_only_the_columns_of_the_data(
    data: dict[str, list[int]], expr: pl.Expr, expected: list[int]
):
    df = pl.DataFrame(data)
    assert eval_filter(df, expr) == expected
    assert df[expected].equals(df.filter(expr))


@pytest.mark.parametrize(
    ("df", "expr", "expected"),
    [
        pytest.param(pl.DataFrame(), pl.lit(True), [], id="no-columns"),
        pytest.param(pl.DataFrame(schema={"x": pl.Int64}), pl.col("x") > 1, [], id="no-rows"),
        pytest.param(pl.DataFrame(schema={"x": pl.Int64}), pl.lit(True), [], id="no-rows-scalar"),
        pytest.param(pl.DataFrame({"x": [3, None, 1]}), pl.col("x") > 1, [0], id="null"),
    ],
)
def test_eval_filter_polars_empty_and_null(df: pl.DataFrame, expr: pl.Expr, expected: list[int]):
    assert eval_filter(df, expr) == expected


@pytest.mark.parametrize(
    ("df", "expr"),
    [
        pytest.param(pl.DataFrame({"a": [1], "b": [2]}), pl.all() > 1, id="multiple-columns"),
        pytest.param(pl.DataFrame({"a": [1]}), pl.selectors.string(), id="zero-columns"),
        pytest.param(pl.DataFrame(), pl.all() > 1, id="wildcard-of-no-columns"),
        pytest.param(pl.DataFrame({"a": [1]}), pl.col("a") + 1, id="not-boolean"),
        pytest.param(pl.DataFrame({"a": [1]}), pl.col("z") > 1, id="unknown-column"),
        pytest.param(
            pl.DataFrame({"a": [1, 2, 3]}), pl.lit(pl.Series([True, False])), id="wrong-length"
        ),
    ],
)
def test_eval_filter_polars_raises_as_filter(df: pl.DataFrame, expr: pl.Expr):
    # (The error class and message of a predicate that isn't boolean depend on the Polars version)
    with pytest.raises(pl.exceptions.PolarsError) as expected:
        df.filter(expr)
    with pytest.raises(type(expected.value), match=f"^{re.escape(str(expected.value))}$") as actual:
        eval_filter(df, expr)
    # (The traceback shows no error of an internal expression)
    assert actual.value.__context__ is None or actual.value.__suppress_context__


def test_eval_filter_polars_evaluates_expr_once():
    df = pl.DataFrame({"x": range(12)})
    expr = pl.col("x").shuffle() < 5

    # (Each evaluation of `expr` takes the next draw from the seed)
    pl.set_random_seed(1729)
    expected = df.filter(expr)["x"].to_list()
    pl.set_random_seed(1729)
    assert eval_filter(df, expr) == expected


def test_polars_rows_expr_of_all_columns_in_public_api():
    df = pl.DataFrame({"a": [5, 6, 7], "b": [1, 0, 3]})

    gt = GT(df).fmt_currency("a", decimals=0, rows=pl.all_horizontal(pl.all() > 0))

    assert body_cells(gt)[0::2] == ["$5", "6", "$7"]


def test_eval_mask_polars_keeps_output_order():
    df = pl.DataFrame({"a": [1, 2, 3], "b": [6, 5, 4]})
    assert list(eval_mask(df, pl.col("b", "a") >= 3).items()) == [
        ("b", [True, True, True]),
        ("a", [False, False, True]),
    ]


@pytest.mark.parametrize("generic", [eval_filter, eval_mask])
@pytest.mark.parametrize("df", [pd.DataFrame({"x": [1]}), pa.table({"x": [1]})])
def test_eval_filter_and_mask_need_polars_frame(generic: Callable[..., Any], df: DataFrameLike):
    error = (
        f"selects from a Polars DataFrame, and this table's data is a {type(df).__name__}: "
        "pass a Narwhals expression"
    )
    with pytest.raises(ValueError, match=error):
        generic(df, pl.col("x") > 0)


def test_is_na_singledispatch_fallback():
    # A frame type with no registration (e.g. modin) still counts pandas' NA and NaT as missing
    fallback = is_na.dispatch(object)
    values = [None, math.nan, np.float64("nan"), pd.NA, pd.NaT, 1, "", np.array([math.nan])]

    assert [fallback(object(), x) for x in values] == [True] * 5 + [False] * 3


def test_eval_transform_singledispatch_fallback(df: DataFrameLike):
    # A frame type with no registration (e.g. modin) evaluates a Narwhals expression only
    fallback = eval_transform.dispatch(object)
    assert fallback(df, nw.col("col1") * 2) == [2, 4, 6]
    with pytest.raises(NotImplementedError, match="Unsupported type"):
        fallback(df, lambda d: d)


def test_validate_frame_singledispatch_fallback(df: DataFrameLike):
    # A frame type with no registration (e.g. modin) is accepted as is, if Narwhals accepts it
    assert validate_frame.dispatch(object)(df) is df


def test_validate_frame_singledispatch_fallback_dupe_cols():
    df = pd.DataFrame([[1, 2, 3]], columns=["x", "x", "y"])

    with pytest.raises(ValueError, match="Column names must be unique"):
        validate_frame.dispatch(object)(df)


def test_get_cell_singledispatch_fallback(df: DataFrameLike):
    assert _get_cell.dispatch(object)(df, 1, "col2") == "b"
    assert list(_get_cells.dispatch(object)(df, "col2", [1, 0])) == ["b", "a"]


@pytest.mark.parametrize("frame_constructor", native_frame_constructors)
def test_create_empty_frame_singledispatch_fallback(df: DataFrameLike):
    res = create_empty_frame.dispatch(object)(df)

    assert type(res) is type(df)
    assert get_column_names(res) == get_column_names(df)
    assert [is_na(res, cell) for cell in _column_cells(res, "col2")] == [True] * 3


@pytest.mark.parametrize("frame_constructor", native_frame_constructors)
def test_null_to_none_singledispatch_fallback(df: DataFrameLike):
    res = null_to_none.dispatch(object)(df)

    assert res is df


@pytest.fixture
def without_native_registrations(monkeypatch: pytest.MonkeyPatch) -> None:
    # As for a backend GT has no registrations for (e.g. modin): only Narwhals' implementations run
    monkeypatch.setattr(_tbl_data, "_native_registration", lambda generic, data: None)


@pytest.mark.parametrize("frame_constructor", native_frame_constructors)
@pytest.mark.usefixtures("without_native_registrations")
def test_set_cell_singledispatch_fallback(df: DataFrameLike):
    res = _set_cell.dispatch(object)(df, 1, "col2", "x")

    assert type(res) is type(df)
    assert _column_cells(res, "col2") == ["a", "x", "c"]
    assert _column_cells(df, "col2") == ["a", "b", "c"]


@pytest.mark.parametrize("frame_constructor", narwhals_frame_constructors)
def test_narwhals_implementations_render_as_native(
    frame_constructor: DataFrameConstructor, monkeypatch: pytest.MonkeyPatch
):
    # (A formatter passes NaN through, which Narwhals' scatter can't put in a column of text)
    df = frame_constructor({"x": [1.5, math.nan, None], "s": ["a", None, "c"]})

    def render(data: DataFrameLike) -> list[str]:
        return body_cells(GT(data).fmt_number(columns="x", decimals=1).fmt(lambda x: x, "s"))

    expected = render(nw.to_native(df))
    monkeypatch.setattr(_tbl_data, "_native_registration", lambda generic, data: None)

    assert render(df) == expected


@pytest.mark.parametrize(
    "generic",
    [
        copy_data,
        get_column_names,
        n_rows,
        pytest.param(lambda data: _get_cell(data, 0, "x"), id="_get_cell"),
        pytest.param(lambda data: _set_cell(data, 0, "x", "v"), id="_set_cell"),
        pytest.param(lambda data: _set_cells(data, "x", {0: "v"}), id="_set_cells"),
        pytest.param(lambda data: reorder(data, [0], ["x"]), id="reorder"),
        pytest.param(lambda data: group_splits(data, "x"), id="group_splits"),
        create_empty_frame,
        null_to_none,
        pytest.param(lambda data: _get_column_values(data, "x"), id="_get_column_values"),
        pytest.param(lambda data: _get_column_missing(data, "x"), id="_get_column_missing"),
        to_list,
        pytest.param(lambda data: get_rows(data, [0]), id="get_rows"),
    ],
)
def test_singledispatch_fallback_unsupported_type_raises(generic: Callable[[Any], Any]):
    # (The fallbacks re-dispatch on the Narwhals-wrapped input, so this also guards against
    # infinite recursion)
    with pytest.raises(NotImplementedError, match="Unsupported data type"):
        generic(object())


def test_gt_unsupported_type_raises():
    with pytest.raises(NotImplementedError, match="Unsupported type"):
        GT(object())  # type: ignore[arg-type]


@pytest.mark.parametrize("namespace", ["narwhals", "narwhals.stable.v1", "narwhals.stable.v2"])
def test_gt_narwhals_frame_is_stable_v2(namespace: str):
    nw_any = importlib.import_module(namespace)
    gt = GT(nw_any.from_native(pl.DataFrame({"x": [1]}), eager_only=True))

    assert type(gt._tbl_data) is nw.DataFrame
    assert ">1<" in gt.as_raw_html()


@pytest.mark.parametrize("namespace", ["narwhals", "narwhals.stable.v1", "narwhals.stable.v2"])
@pytest.mark.parametrize(
    "table",
    [GT, GTI, pytest.param(lambda data: GTI(data, order_by="x"), id="GTI-order_by")],
)
def test_gt_narwhals_lazy_frame_raises(namespace: str, table: Callable[[Any], GT]):
    nw_any = importlib.import_module(namespace)

    with pytest.raises(TypeError, match=r"\.collect\(\)"):
        table(nw_any.from_native(pl.LazyFrame({"x": [1]})))


@pytest.mark.parametrize("frame_constructor", narwhals_frame_constructors)
def test_gt_narwhals_rows_callable_gets_the_narwhals_frame(
    frame_constructor: DataFrameConstructor,
):
    received = []

    def rows(df):
        received.append(df)
        return df["x"] > 1

    df = frame_constructor({"x": [1, 2]})
    GT(df).tab_style(style.fill("red"), loc.body(rows=rows)).as_raw_html()

    assert received
    assert all(type(frame) is nw.DataFrame for frame in received)


def test_eval_select_singledispatch_fallback_raises():
    fallback = eval_select.dispatch(object)
    with pytest.raises(NotImplementedError, match="Unsupported data type"):
        fallback("not_a_dataframe", ["col"])


def test_pyarrow_validate_frame_duplicate_columns_raises():
    # ValueError when PyArrow table has duplicate column names
    import pyarrow as pa

    tbl = pa.table({"x": [1, 2], "y": [3, 4]})

    # Manually create a table with duplicate column names (PyArrow allows this)
    dup_tbl = pa.table([pa.array([1, 2]), pa.array([3, 4])], names=["x", "x"])
    with pytest.raises(ValueError, match="Column names must be unique"):
        validate_frame(dup_tbl)


def test_render_body_is_consistent_across_backends(frame_constructor: DataFrameConstructor):
    """The rendered cells for booleans and missing values do not depend on the backend."""
    gt = GT(frame_constructor({"flag": [True, False, None]}))

    body = create_body_component_h(gt._build_data("html"))

    assert ">True<" in body
    assert ">False<" in body
    assert ">None<" in body
    assert "<NA>" not in body


def test_render_body_list_column(frame_constructor: DataFrameConstructor):
    """List cells render as Python spells them, whichever backend built the table."""
    gt = GT(frame_constructor({"l": [[1, 2], [3], None]}))

    body = create_body_component_h(gt._build_data("html"))

    assert ">[1, 2]<" in body
    assert ">[3]<" in body
    assert ">None<" in body


@pytest.mark.parametrize(
    "dtype, expected",
    [("Int64", ["1", "None", "0"]), ("Float64", ["1.0", "None", "0.0"])],
)
def test_render_body_pandas_nullable_missing(dtype: str, expected: list[str]):
    """Missing values in nullable pandas columns must not be rendered as zero."""
    gt = GT(pd.DataFrame({"x": pd.array([1, None, 0], dtype=dtype)}))

    assert body_cells(gt) == expected


@pytest.mark.parametrize("dtype", ["Float64", "Float32"])
def test_render_body_pandas_nullable_nan(dtype: str):
    # A NaN a nullable float column holds as a value (from 0 / 0) renders as polars spells it.
    # pandas 3 makes it missing.
    x = pd.array([0.0, 1.0, None], dtype=dtype)

    cells = body_cells(GT(pd.DataFrame({"x": x / x})))

    assert cells == ["None" if pandas_ge_v3 else "NaN", "1.0", "None"]


def test_render_body_pandas_arrow_nan():
    # A NaN a pyarrow-backed pandas column holds as a value renders as polars spells it
    df = pa.table({"x": [1.5, math.nan, None]}).to_pandas(types_mapper=pd.ArrowDtype)

    assert body_cells(GT(df)) == ["1.5", "NaN", "None"]


def test_render_body_missing_cells(matrix_df: DataFrameLike):
    # Each dtype's missing cell renders as None, and a formatter returning None changes no cell
    gt = GT(matrix_df)

    assert body_cells(gt)[-len(MATRIX_COLUMNS) :] == ["None"] * len(MATRIX_COLUMNS)
    assert body_cells(gt.fmt(fns=lambda x: None)) == body_cells(gt)


def test_render_body_pyarrow_dictionary_col():
    # A dictionary-encoded column renders as a plain column of its value type
    df = pa.table(
        {
            "f": pa.array([1.5, math.nan, -0.0, None]).dictionary_encode(),
            "b": pa.array([True, False, None, True]).dictionary_encode(),
        }
    )

    cells = body_cells(GT(df))

    assert cells[0::2] == ["1.5", "NaN", "-0.0", "None"]
    assert cells[1::2] == ["True", "False", "None", "True"]


@pytest.mark.parametrize(
    "fmt", ["fmt_number", "fmt_integer", "fmt_percent", "fmt_scientific", "fmt_currency"]
)
def test_pyarrow_nan_in_formatted_float_column(fmt: str):
    """A NaN (not null) in a float column used to raise ArrowTypeError when the formatter output was set."""
    gt = GT(pa.table({"x": pa.array([1.0, float("nan"), 2.5])}))

    html = getattr(gt, fmt)("x").as_raw_html()

    # the NaN is shown as polars shows it, and the other cells are still formatted
    assert ">NaN<" in html
    assert html.count("NaN") == 1


def test_pyarrow_set_cells_nan_in_a_string_column():
    data = pa.table({"x": pa.array(["a", "b", "c"])})

    res = _set_cells(data, "x", {0: "1.00", 1: float("nan"), 2: None})

    assert res.column("x").to_pylist() == ["1.00", "NaN", None]
