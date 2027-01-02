from __future__ import annotations

import math
import re
import warnings
from bisect import bisect_right
from collections.abc import Callable, Hashable, Iterable, Iterator, Mapping, Sequence
from contextlib import suppress
from decimal import Decimal
from functools import singledispatch
from itertools import accumulate
from pathlib import Path
from typing import (
    TYPE_CHECKING,
    Any,
    ClassVar,
    Literal,
    NoReturn,
    Protocol,
    TypeAlias,
    TypeGuard,
    TypeVar,
    cast,
)

from ._databackend import AbstractBackend

# Define databackend types ----
# These are resolved lazily (e.g. on isinstance checks) when run dynamically,
# or imported directly during type checking.

if TYPE_CHECKING:
    import narwhals
    import narwhals.stable.v2 as nw
    import numpy as np
    import pandas as pd
    import polars as pl
    import pyarrow as pa

    # (An older Polars has no `Selector`, so a type checker takes it as unknown, which a fallback to
    # its `_selector_proxy_` made it for every Polars)
    from polars.selectors import Selector

    PdDataFrame = pd.DataFrame
    PlDataFrame = pl.DataFrame
    PyArrowTable = pa.Table
    NwDataFrame = nw.DataFrame[Any]
    NwLazyFrame = nw.LazyFrame[Any]

    PlSelectExpr = Selector
    PlExpr = pl.Expr
    # (The main namespace's class: `stable.v2` expressions subclass it)
    NwExpr = narwhals.Expr

    PdSeries = pd.Series[Any]
    PlSeries = pl.Series
    PyArrowArray = pa.Array[Any]
    PyArrowChunkedArray = pa.ChunkedArray[Any]
    NwSeries = nw.Series[Any]

    PlNull = pl.Null

    NpArray = np.ndarray[Any, Any]
    NpNumberOrDatetime = np.number | np.datetime64
    NpInteger = np.integer
    NpBool = np.bool_

    DataFrameLike = PdDataFrame | PlDataFrame | PyArrowTable | NwDataFrame
    SeriesLike = PdSeries | PlSeries | PyArrowArray | PyArrowChunkedArray | NwSeries
    TblData = DataFrameLike

    R_co = TypeVar("R_co", covariant=True)

    # (pyrefly can't infer the type argument of `functools._SingleDispatchCallable`)
    class _SingleDispatchGeneric(Protocol[R_co]):
        """A `singledispatch` generic whose registrations return `R_co`."""

        @property
        def registry(self) -> Mapping[Any, Callable[..., R_co]]: ...

        def dispatch(self, cls: Any) -> Callable[..., R_co]: ...

else:
    from abc import ABC

    # we just need this as a static type hint, but singledispatch tries to resolve
    # any hints at runtime. So we need some value for it.
    from typing import Any as Selector

    class PdDataFrame(AbstractBackend):
        _backends: ClassVar = [("pandas", "DataFrame")]

    class PlDataFrame(AbstractBackend):
        _backends: ClassVar = [("polars", "DataFrame")]

    class PyArrowTable(AbstractBackend):
        _backends: ClassVar = [("pyarrow", "Table")]

    class NwDataFrame(AbstractBackend):
        _backends: ClassVar = [("narwhals", "DataFrame")]

    class NwLazyFrame(AbstractBackend):
        _backends: ClassVar = [("narwhals", "LazyFrame")]

    class PlSelectExpr(AbstractBackend):
        _backends: ClassVar = [
            ("polars.selectors", "_selector_proxy_"),
            ("polars.selectors", "Selector"),
        ]
        _strict = False

    class PlExpr(AbstractBackend):
        _backends: ClassVar = [("polars", "Expr")]

    class NwExpr(AbstractBackend):
        _backends: ClassVar = [("narwhals", "Expr")]

    class PdSeries(AbstractBackend):
        _backends: ClassVar = [("pandas", "Series")]

    class PlSeries(AbstractBackend):
        _backends: ClassVar = [("polars", "Series")]

    class PyArrowArray(AbstractBackend):
        _backends: ClassVar = [("pyarrow", "Array")]

    class PyArrowChunkedArray(AbstractBackend):
        _backends: ClassVar = [("pyarrow", "ChunkedArray")]

    class NwSeries(AbstractBackend):
        _backends: ClassVar = [("narwhals", "Series")]

    class PlNull(AbstractBackend):
        _backends: ClassVar = [("polars", "Null")]

    class NpArray(AbstractBackend):
        _backends: ClassVar = [("numpy", "ndarray")]

    class NpNumberOrDatetime(AbstractBackend):
        # (`timedelta64` is a `number`)
        _backends: ClassVar = [("numpy", "number"), ("numpy", "datetime64")]

    class NpInteger(AbstractBackend):
        _backends: ClassVar = [("numpy", "integer")]

    class NpBool(AbstractBackend):
        _backends: ClassVar = [("numpy", "bool_")]

    # TODO: these types are imported throughout gt, so we need to either put
    # those imports under TYPE_CHECKING, or continue to make available dynamically here.
    class DataFrameLike(ABC):
        """Represent some DataFrame"""

    class SeriesLike(ABC):
        """Represent some Series"""

    DataFrameLike.register(PdDataFrame)
    DataFrameLike.register(PlDataFrame)
    DataFrameLike.register(PyArrowTable)
    DataFrameLike.register(NwDataFrame)
    SeriesLike.register(PdSeries)
    SeriesLike.register(PlSeries)
    SeriesLike.register(PyArrowArray)
    SeriesLike.register(PyArrowChunkedArray)
    SeriesLike.register(NwSeries)

    TblData = DataFrameLike


# utils ----


def _raise_not_implemented(data: Any) -> NoReturn:
    raise NotImplementedError(f"Unsupported data type: {type(data)}")


def _to_nw(data: Any) -> NwDataFrame:
    import narwhals.stable.v2 as nw

    try:
        frame: NwDataFrame = nw.from_native(data, eager_only=True)
        return frame
    # Only TypeError means "unsupported": an error from a broken Narwhals plugin must surface
    except TypeError:
        _raise_not_implemented(data)


def _to_nw_series(ser: Any) -> NwSeries:
    import narwhals.stable.v2 as nw

    try:
        series: NwSeries = nw.from_native(ser, series_only=True)
        return series
    # Only TypeError means "unsupported": an error from a broken Narwhals plugin must surface
    except TypeError:
        _raise_not_implemented(ser)


def _to_native_frame(data: DataFrameLike) -> DataFrameLike:
    """The native frame that `data` wraps. `data` is a Narwhals frame, though generics type what they
    return as any frame."""
    native: DataFrameLike = cast("NwDataFrame", data).to_native()
    return native


R = TypeVar("R")


def _native_registration(
    generic: _SingleDispatchGeneric[R], data: NwDataFrame | NwSeries
) -> Callable[..., R] | None:
    """The generic's registration for the type of the native frame (or series) that `data` wraps,
    if it has one: Narwhals input then gives the same output as the native data."""
    impl = generic.dispatch(type(data.to_native()))
    return None if impl is generic.registry[object] else impl


def _wrap_native_result(data: NwDataFrame, result: DataFrameLike | None) -> NwDataFrame:
    """`data` if a native registration changed its frame in place (returning `None` or that frame),
    else the frame it returned, wrapped: wrapping is a pass over the columns."""
    return data if result is None or result is data.to_native() else _to_nw(result)


def _re_version(raw_version: str) -> tuple[int, int, int]:
    """Return a semver-like version string as a 3-tuple of integers.

    Suffixes are dropped ("3.2.1dev3" -> (3, 2, 1)), and so are leading zeros ("3.2.0001" ->
    (3, 2, 1)).
    """

    regex = r"(?P<major>\d+)\.(?P<minor>\d+).(?P<patch>\d+)"
    if (match := re.match(regex, raw_version)) is None:
        raise ValueError(f"Expected a version like '1.2.3', but got {raw_version!r}.")
    major, minor, patch = match.groups()
    return int(major), int(minor), int(patch)


class Agnostic:
    """This class dispatches a generic in a DataFrame agnostic way.

    It is available for generics like is_na.
    """


# generic functions ----


# copy_data ----
@singledispatch
def copy_data(data: DataFrameLike) -> DataFrameLike:
    """Copy the stored table data"""
    return _to_native_frame(copy_data(_to_nw(data)))


@copy_data.register(NwDataFrame)
def _(data: NwDataFrame) -> NwDataFrame:
    return data.clone()


# get_column_names ----
@singledispatch
def get_column_names(data: DataFrameLike) -> list[str]:
    """Get a list of column names from the input data table"""
    return get_column_names(_to_nw(data))


@get_column_names.register(NwDataFrame)
def _(data: NwDataFrame) -> list[str]:
    return data.columns


# n_rows ----


@singledispatch
def n_rows(data: DataFrameLike) -> int:
    """Get the number of rows from the input data table"""
    return n_rows(_to_nw(data))


@n_rows.register(NwDataFrame)
def _(data: NwDataFrame) -> int:
    return len(data)


# _get_cell ----


@singledispatch
def _get_cell(data: DataFrameLike, row: int, column: str) -> Any:
    """Get the content from a single cell in the input data table"""
    return _get_cell(_to_nw(data), row, column)


@_get_cell.register(NwDataFrame)
def _(data: NwDataFrame, row: int, column: str) -> Any:
    impl = _native_registration(_get_cell, data)
    if impl is not None:
        return impl(data.to_native(), row, column)

    import narwhals.stable.v2 as nw

    value = data.item(row, column)

    # `item()` returns a polars list or array cell as a series (Narwhals' own on older versions)
    if hasattr(value, "to_list") and isinstance(data.get_column(column).dtype, (nw.List, nw.Array)):
        return value.to_list()

    return value


# pandas, polars, pyarrow: native, as wrapping each cell in Narwhals made renders 2-5x slower
@_get_cell.register(PlDataFrame)
def _(data: Any, row: int, column: str) -> Any:
    import polars as pl

    res = data[column][row]

    # container dtypes (pl.List, pl.Array) return a pl.Series
    if isinstance(res, pl.Series):
        return res.to_list()

    return res


@_get_cell.register(PdDataFrame)
def _(data: Any, row: int, col: str) -> Any:
    col_ii = data.columns.get_loc(col)

    if not isinstance(col_ii, int):  # pragma: no cover
        raise ValueError("Column named " + col + " matches multiple columns.")

    return data.iloc[row, col_ii]


@_get_cell.register(PyArrowTable)
def _(data: PyArrowTable, row: int, column: str) -> Any:
    return data.column(column)[row].as_py()


# _get_cells ----


@singledispatch
def _get_cells(data: DataFrameLike, column: str, rows: Iterable[int]) -> Iterator[Any]:
    """Give the cells of one column at `rows`, each read as it's asked for, as `_get_cell()` does."""
    return _get_cells(_to_nw(data), column, rows)


@_get_cells.register(NwDataFrame)
def _(data: NwDataFrame, column: str, rows: Iterable[int]) -> Iterator[Any]:
    impl = _native_registration(_get_cells, data)
    if impl is not None:
        return impl(data.to_native(), column, rows)
    return (_get_cell(data, row, column) for row in rows)


@_get_cells.register(PlDataFrame)
def _(data: Any, column: str, rows: Iterable[int]) -> Iterator[Any]:
    import polars as pl

    ser = data[column]
    cells = (ser[row] for row in rows)
    return (cell.to_list() if isinstance(cell, pl.Series) else cell for cell in cells)


# pandas: indexes the array, as `to_list()` makes NumPy numbers Python ones (a float32 has other text)
@_get_cells.register(PdDataFrame)
def _(data: Any, column: str, rows: Iterable[int]) -> Iterator[Any]:
    array = data[column].array
    return (array[row] for row in rows)


# pyarrow: finds a row's chunk by bisection, as a column's own lookup is slow if it has many
@_get_cells.register(PyArrowTable)
def _(data: PyArrowTable, column: str, rows: Iterable[int]) -> Iterator[Any]:
    col = data.column(column)
    if col.num_chunks <= 1 or (isinstance(rows, Sequence) and len(rows) * 16 < col.num_chunks):
        return (col[row].as_py() for row in rows)
    chunks = col.chunks
    ends = list(accumulate(map(len, chunks)))
    return (
        chunks[bisect_right(ends, row)][row - ends[bisect_right(ends, row)]].as_py() for row in rows
    )


# _set_cell ----


@singledispatch
def _set_cell(data: DataFrameLike, row: int, column: str, value: Any) -> DataFrameLike | None:
    """Set one cell, returning a new table (or `None` if the table was modified in place)."""
    return _to_native_frame(cast("NwDataFrame", _set_cell(_to_nw(data), row, column, value)))


@_set_cell.register(NwDataFrame)
def _(data: NwDataFrame, row: int, column: str, value: Any) -> NwDataFrame:
    impl = _native_registration(_set_cell, data)
    if impl is not None:
        return _wrap_native_result(data, impl(data.to_native(), row, column, value))
    # (Body columns are text, and Narwhals' scatter there takes only text: a NaN raises)
    text = None if is_na(data, value) else str(value)
    return cast("NwDataFrame", _set_cells(data, column, {row: text}))


# pandas: newer Narwhals' scatter raises for a NaN in a "string" column; this sets it missing
@_set_cell.register(PdDataFrame)
def _(data: Any, row: int, column: str, value: Any) -> None:
    # TODO: This assumes column names are unique
    # if this is violated, get_loc will return a mask
    column_index = data.columns.get_loc(column)
    data.iloc[row, column_index] = value


# polars: native, as wrapping each cell in Narwhals made renders 2x slower
@_set_cell.register(PlDataFrame)
def _(data: PlDataFrame, row: int, column: str, value: Any) -> None:
    # (A formatter passes a NaN through unchanged, and polars panics on a `Decimal` one)
    if isinstance(value, Decimal) and value.is_nan():
        value = "NaN"
    data[row, column] = value


# pyarrow: Narwhals' scatter raises for None, which this sets as a null. (`Any`, as a precise type
# needs a cast for each cell)
@_set_cell.register(PyArrowTable)
def _(data: Any, row: int, column: str, value: Any) -> Any:
    import pyarrow as pa

    column_index = data.column_names.index(column)
    cells = data.column(column).to_pylist()
    cells[row] = value
    return data.set_column(column_index, column, pa.array(cells))


# _set_cells ----


@singledispatch
def _set_cells(data: DataFrameLike, column: str, values: dict[int, Any]) -> DataFrameLike:
    """
    Set the cells of one column (a dict of row index to value) and return the table. pandas sets
    them in place, and so does polars for values that aren't strings.
    """
    return _to_native_frame(_set_cells(_to_nw(data), column, values))


@_set_cells.register(NwDataFrame)
def _(data: NwDataFrame, column: str, values: dict[int, Any]) -> NwDataFrame:
    import narwhals.stable.v2 as nw

    impl = _native_registration(_set_cells, data)
    if impl is not None:
        return _wrap_native_result(data, impl(data.to_native(), column, values))

    if not values:
        return data

    if not _are_strings(values):
        return _set_cells_one_by_one(data, column, values)

    # (Polars before 1.37 raises for indices that aren't sorted, as they aren't when a later
    # formatter covers earlier rows)
    rows = sorted(values)
    new_cells = nw.new_series(
        column, [values[row] for row in rows], nw.String, backend=data.implementation
    )
    return data.with_columns(data.get_column(column).scatter(rows, new_cells))


# (Not for the `singledispatch` generics: pyright would type their calls as `Any`)
DataFrameT = TypeVar("DataFrameT", bound=DataFrameLike)


def _set_cells_one_by_one(data: DataFrameT, column: str, values: dict[int, Any]) -> DataFrameT:
    # (Each registration returns the type of frame it's given. Cast once, not for each cell)
    set_cell = cast("Callable[[DataFrameT, int, str, Any], DataFrameT | None]", _set_cell)
    for row, value in values.items():
        result = set_cell(data, row, column, value)
        if result is not None:
            data = result

    return data


def _are_strings(values: dict[int, Any]) -> TypeGuard[dict[int, str | None]]:
    # Formatters give strings (or None), which are set in one go; other values are set one at a
    # time, as each backend converts them differently (polars casts them to strings, pandas raises)
    return all(value is None or isinstance(value, str) for value in values.values())


# pandas: sets strings in place, as a frame copy per column made 300-column renders 6x slower
@_set_cells.register(PdDataFrame)
def _(data: PdDataFrame, column: str, values: dict[int, Any]) -> PdDataFrame:
    column_index = data.columns.get_loc(column)

    if (
        not values
        or not isinstance(column_index, int)
        or data.dtypes.iloc[column_index] != "string"
        or not _are_strings(values)
    ):
        return _set_cells_one_by_one(data, column, values)

    cast("Any", data).iloc[list(values), column_index] = list(values.values())
    return data


# pyarrow: sets non-strings in one rebuild (a NaN as "NaN"); `_set_cell()` rebuilds per value
@_set_cells.register(PyArrowTable)
def _(data: PyArrowTable, column: str, values: dict[int, Any]) -> PyArrowTable:
    import pyarrow as pa

    if not values:
        return data

    column_index = data.column_names.index(column)
    column_type = data.schema.field(column_index).type
    is_string = pa.types.is_string(column_type) or pa.types.is_large_string(column_type)
    cells = data.column(column).to_pylist()
    for row, value in values.items():
        if is_string and isinstance(value, float) and math.isnan(value):
            # A formatter passes a NaN through unchanged, and pa.array() cannot mix it with strings.
            # Show it as polars does.
            value = "NaN"
        cells[row] = value
    return cast("PyArrowTable", cast("Any", data).set_column(column_index, column, pa.array(cells)))


# _get_column_dtype ----


@singledispatch
def _get_column_dtype(data: DataFrameLike, column: str) -> Any:
    """Get the data type for a single column in the input data table.

    Returns the native dtype; use the predicates for decisions.
    """
    # (Not pyarrow, whose columns have a `type` instead: it has its own registration)
    return cast("PdDataFrame | PlDataFrame | NwDataFrame", data)[column].dtype


@_get_column_dtype.register(PyArrowTable)
def _(data: PyArrowTable, column: str) -> Any:
    return data.column(column).type


# Anchored: nested dtypes name numeric types in their parameters ("dictionary<indices=int32, ...>")
_NUMERIC_DTYPE_PREFIX = re.compile(r"(?:sparse\[)?(?:u?int\d|(?:half)?float|double|decimal)")


def _is_numeric_dtype(data: DataFrameLike, column: str) -> bool:
    """Check whether a column in the original data has a numeric dtype."""
    try:
        dtype = _get_column_dtype(data, column)
    except Exception:  # noqa: BLE001
        return False
    return _NUMERIC_DTYPE_PREFIX.match(str(dtype).lower()) is not None


def _is_arrow_string_view(dtype: pa.DataType) -> bool:
    import pyarrow as pa

    # PyArrow 16 added `is_string_view()` along with the type
    is_string_view = cast(
        "Callable[[pa.DataType], bool] | None", getattr(pa.types, "is_string_view", None)
    )
    return is_string_view is not None and is_string_view(dtype)


# _get_column_levels ----


@singledispatch
def _get_column_levels(data: DataFrameLike, column: str) -> list[Any] | None:
    """Get the declared levels of an ordered categorical column (or `None` if there are none)"""
    return _get_column_levels(_to_nw(data), column)


@_get_column_levels.register(NwDataFrame)
def _(data: NwDataFrame, column: str) -> list[Any] | None:
    import narwhals.stable.v2 as nw

    impl = _native_registration(_get_column_levels, data)
    if impl is not None:
        return impl(data.to_native(), column)
    # Narwhals reads an ordered pandas categorical as an Enum
    dtype = data.get_column(column).dtype
    return list(dtype.categories) if isinstance(dtype, nw.Enum) else None


# pyarrow: Narwhals reads an ordered dictionary as Categorical, without its levels
@_get_column_levels.register(PyArrowTable)
def _(data: PyArrowTable, column: str) -> list[Any] | None:
    import pyarrow as pa

    col = data.column(column)

    if pa.types.is_dictionary(col.type) and col.type.ordered:
        # Chunks can carry different dictionaries, and a null entry is not a level
        chunks: list[Any] = col.chunks
        dictionaries = [chunk.dictionary for chunk in chunks]
        levels: Any = pa.chunked_array(dictionaries, col.type.value_type).unique()
        return cast("list[Any]", levels.drop_null().to_pylist())

    return None


# _get_column_kind ----

# The kinds of columns that interactive tables can sort (and, later, filter), named independently
# of any backend. Anything else (lists, structs, objects, mixed types) is "other".
ColumnKind: TypeAlias = Literal[
    "number", "string", "boolean", "date", "datetime", "time", "duration", "category", "other"
]

# Narwhals' dtypes (by name, as its classes are imported lazily), with their short names as Polars
# prints them and their kinds: the same for every backend, so that a column of 64-bit floats is
# "f64" of the "number" kind in each. Another dtype has its own name, and is of the "other" kind
_DTYPES: dict[str, tuple[str, ColumnKind]] = {
    "int8": ("i8", "number"),
    "int16": ("i16", "number"),
    "int32": ("i32", "number"),
    "int64": ("i64", "number"),
    "int128": ("i128", "number"),
    "uint8": ("u8", "number"),
    "uint16": ("u16", "number"),
    "uint32": ("u32", "number"),
    "uint64": ("u64", "number"),
    "uint128": ("u128", "number"),
    "float16": ("f16", "number"),
    "float32": ("f32", "number"),
    "float64": ("f64", "number"),
    "decimal": ("decimal", "number"),
    "boolean": ("bool", "boolean"),
    "string": ("str", "string"),
    "categorical": ("cat", "category"),
    "enum": ("enum", "category"),
    "date": ("date", "date"),
    "datetime": ("datetime", "datetime"),
    "time": ("time", "time"),
    "duration": ("duration", "duration"),
}

# (pandas' inferred type of an object column's values, if they're all of one kind)
_INFERRED_KINDS: dict[str, ColumnKind] = {
    "string": "string",
    "boolean": "boolean",
    "integer": "number",
    "floating": "number",
    "mixed-integer-float": "number",
    "decimal": "number",
    "date": "date",
    "datetime": "datetime",
    "time": "time",
    "timedelta": "duration",
}


def _dtype_name(dtype: nw.dtypes.DType) -> str:
    # (A Narwhals dtype's name, without its parameters: "datetime", "list"...)
    return str(dtype.base_type()).lower()


def _is_object_column(ser: NwSeries) -> bool:
    # (Narwhals reads a pandas object column by its first 100 values, and as text if all missing)
    return cast("bool", ser.implementation.is_pandas() and ser.to_native().dtype == object)


def _series_kind(ser: NwSeries) -> ColumnKind:
    if _is_object_column(ser):
        from pandas.api.types import infer_dtype

        return _INFERRED_KINDS.get(infer_dtype(ser.to_native(), skipna=True), "other")
    # (Polars' object columns are "other": Polars panics sorting them)
    return _DTYPES.get(_dtype_name(ser.dtype), ("", "other"))[1]


def _get_column_kind(data: DataFrameLike, column: str) -> ColumnKind:
    """Get the backend-independent kind of a column (see `ColumnKind`)"""
    return _series_kind(_to_nw_series(data[column]))


# _get_column_ranks ----


def _get_column_ranks(data: DataFrameLike, column: str) -> list[int | None] | None:
    """Get the dense sort rank of each row's value in a column: 0, 1, ... and `None` if missing.

    The ranks follow the backend's own sort (pandas sorts a categorical by its categories, even an
    unordered one, and counts `NaN` as missing; Polars and PyArrow sort `NaN` after all numbers),
    except where it can't sort: a PyArrow table's dictionary ranks by its levels if ordered, else by
    value (a pandas column of a PyArrow dictionary always ranks by value, as Narwhals loses its
    levels). Pandas 2 can hold `NaN` in a nullable float column, which ranks after all numbers.
    Returns `None` for a column that can't be sorted: one of the `"other"` kind (see
    `_get_column_kind()`), or one of values that can't be compared (e.g. numbers and text).
    """
    ser = _to_nw_series(data[column])
    kind = _series_kind(ser)
    if kind == "other":
        return None
    is_null = ser.is_null().to_list()

    if kind in ("string", "category", "boolean") or _is_object_column(ser):
        # Ranked in Python, by their distinct values in order: PyArrow can't sort dictionaries
        # nor string_view, pandas warns ranking PyArrow-backed text (and pandas 2 ranks a
        # nullable boolean NA like False), and objects mightn't compare
        values = ser.to_list()
        present = {value for value, null in zip(values, is_null) if not null}
        levels = _get_column_levels(data, column) if kind == "category" else None
        if kind == "category" and levels is None:
            # The backend's own order (pandas': the categories'), but PyArrow can't sort
            # dictionaries (`ArrowNotImplementedError`), which rank by value
            with suppress(NotImplementedError):
                levels = ser.drop_nulls().unique().sort().to_list()
        try:
            order = sorted(present) if levels is None else [v for v in levels if v in present]
        except TypeError:
            return None
        position = {value: rank for rank, value in enumerate(order)}
        return [None if null else position[value] for value, null in zip(values, is_null)]

    with warnings.catch_warnings():
        # pandas ranks a PyArrow-backed column with an option that PyArrow 25 deprecates
        warnings.filterwarnings("ignore", "Specifying null_placement", FutureWarning)
        ranks = [
            None if null else rank
            for rank, null in zip(ser.rank(method="dense").to_list(), is_null)
        ]
    # (`NaN` isn't missing in a pandas 2 nullable float column, but it's ranked `NaN`: it sorts last)
    nan_rank = max((rank for rank in ranks if rank is not None and not math.isnan(rank)), default=0)
    return [
        None if rank is None else int(nan_rank if math.isnan(rank) else rank - 1) for rank in ranks
    ]


# _get_column_values ----


@singledispatch
def _get_column_values(data: DataFrameLike, column: str) -> list[Any]:
    """Get a column's values, as a list (missing values as the backend has them)."""
    return _get_column_values(_to_nw(data), column)


# pandas, polars, pyarrow: through `to_list()`, as wrapping the whole frame for each column made
# `fmt_auto()` on 1000 columns up to 40% slower
@_get_column_values.register(PdDataFrame)
@_get_column_values.register(PlDataFrame)
@_get_column_values.register(PyArrowTable)
@_get_column_values.register(NwDataFrame)
def _(data: DataFrameLike, column: str) -> list[Any]:
    return to_list(data[column])


# _get_column_missing ----


@singledispatch
def _get_column_missing(data: DataFrameLike, column: str) -> list[int]:
    """Get the rows whose value in a column is missing: null, or NaN in a column of floats (as
    pandas has NaN already)."""
    return _get_column_missing(_to_nw(data), column)


@_get_column_missing.register(NwDataFrame)
def _(data: NwDataFrame, column: str) -> list[int]:
    impl = _native_registration(_get_column_missing, data)
    if impl is not None:
        return impl(data.to_native(), column)
    ser = data.get_column(column)
    missing = ser.is_null() | ser.is_nan() if ser.dtype.is_float() else ser.is_null()
    return cast("list[int]", missing.arg_true().to_list())


# pandas: `isna()` leaves out a NaN in a pyarrow-backed float column (and, on pandas 2, in a
# nullable one), which Narwhals counts as missing
@_get_column_missing.register(PdDataFrame)
def _(data: PdDataFrame, column: str) -> list[int]:
    missing = data[column].isna().to_list()
    return [i for i, is_missing in enumerate(missing) if is_missing]


# polars: Narwhals before 2.24 reads Float16 as Unknown and leaves out its NaN
@_get_column_missing.register(PlDataFrame)
def _(data: PlDataFrame, column: str) -> list[int]:
    ser = data[column]
    missing = ser.is_null() | ser.is_nan() if ser.dtype.is_float() else ser.is_null()
    return [i for i, is_missing in enumerate(missing.to_list()) if is_missing]


# pyarrow: Narwhals leaves out a NaN in a dictionary-encoded float column
@_get_column_missing.register(PyArrowTable)
def _(data: PyArrowTable, column: str) -> list[int]:
    # (`nan_is_null=` is for a column of floats)
    missing = cast("list[bool]", data.column(column).is_null(nan_is_null=True).to_pylist())
    return [i for i, is_missing in enumerate(missing) if is_missing]


# _get_column_dtype_name ----


def _get_column_dtype_name(data: DataFrameLike, column: str) -> str:
    """Get the short name of a column's dtype, as Polars prints it (`"f64"`, `"str"`, `"date"`,
    `"datetime"`...), for any backend, by the dtype Narwhals reads (so a dtype Narwhals doesn't
    know is `"unknown"`), and a pandas object column is `"object"` unless of strings."""
    ser = _to_nw_series(data[column])
    if _is_object_column(ser):
        return "str" if _series_kind(ser) == "string" else "object"
    name = _dtype_name(ser.dtype)
    return _DTYPES.get(name, (name, "other"))[0]


# reorder ----


@singledispatch
def reorder(data: DataFrameLike, rows: list[int], columns: list[str]) -> DataFrameLike:
    """Select `rows` (by position) and `columns`, in the order given. pandas keeps its index."""
    return _to_native_frame(reorder(_to_nw(data), rows, columns))


@reorder.register(NwDataFrame)
def _(data: NwDataFrame, rows: list[int], columns: list[str]) -> NwDataFrame:
    # Rows first: `data[rows, columns]` selects columns first, which copies the whole frame on
    # pandas 2
    return data[rows, :][:, columns]


# group_splits ----
@singledispatch
def group_splits(data: DataFrameLike, group_key: str) -> dict[Any, list[int]]:
    """Map each value of column `group_key` to its row positions.

    A null key maps to None, and a NaN key that the backend keeps apart from null to "NaN".
    """
    return group_splits(_to_nw(data), group_key)


@group_splits.register(NwDataFrame)
def _(data: NwDataFrame, group_key: str) -> dict[Any, list[int]]:
    column = data[group_key]
    splits: dict[Any, list[int]] = {}
    for row, (key, is_null) in enumerate(zip(column.to_list(), column.is_null().to_list())):
        if is_null:
            key = None
        elif _is_nan(key):
            # Renderers find a group with `==`, which NaN never satisfies; "NaN" also labels it
            key = "NaN"
        splits.setdefault(key, []).append(row)
    return splits


# eval_select ----

SelectExpr: TypeAlias = (
    str
    | list[str]
    | int
    | list[int]
    | list["str | int | NwExpr"]
    | NwExpr
    | PlSelectExpr
    | list[PlSelectExpr]
    | Callable[[str], bool]
    | None
)
"""A column selection, as the `columns=` arguments take.

It's a column name or position, a Narwhals selector or expression (like `ncs.numeric()` or
`nw.col("a", "b")`, with any DataFrame), a list of these, a Polars selector (or a list of them, with
a Polars DataFrame), a function that takes a column name and returns whether to select it, or `None`
(every column, for the `fmt_*()` methods).
"""

_SelectEntry: TypeAlias = str | int | PlExpr | NwExpr
_NamePos: TypeAlias = list[tuple[str, int]]


@singledispatch
def eval_select(data: DataFrameLike, expr: SelectExpr, strict: bool = True) -> _NamePos:
    """Return the (name, position) pair of each column that expr selects."""
    return eval_select(_to_nw(data), expr, strict=strict)


@eval_select.register(NwDataFrame)
def _(
    data: NwDataFrame,
    expr: str | int | NwExpr | list[str | int | NwExpr] | Callable[[str], bool],
    strict: bool = True,
) -> _NamePos:
    if callable(expr):
        return [(col, ii) for ii, col in enumerate(data.columns) if expr(col)]

    if isinstance(expr, (str, int, NwExpr)):
        expr = [expr]

    if isinstance(expr, list):
        if any(isinstance(x, NwExpr) for x in expr):
            # An expression stands for the names it outputs, read off the whole frame: `head(0)`
            # would type a pandas object column differently. A renamed output fails the name check.
            expanded = [
                item
                for entry in expr
                for item in (data.select(entry).columns if isinstance(entry, NwExpr) else [entry])
            ]
            return list(dict.fromkeys(_eval_select_from_list(data.columns, expanded)))
        return _eval_select_from_list(data.columns, expr)

    raise NotImplementedError(f"Unsupported selection expr: {expr}")


# polars keeps its own registration: it expands polars selectors and expressions
@eval_select.register
def _(data: PlDataFrame, expr: SelectExpr, strict: bool = True) -> _NamePos:
    import polars.selectors as cs

    if callable(expr):
        return [(col, ii) for ii, col in enumerate(data.columns) if expr(col)]

    # (A list mixing Polars and Narwhals selectors raises there on its Polars entries)
    if isinstance(expr, NwExpr) or (
        isinstance(expr, list) and any(isinstance(x, NwExpr) for x in expr)
    ):
        return eval_select(_to_nw(data), expr, strict=strict)

    if isinstance(expr, PlExpr):
        names = cs.expand_selector(data, expr, strict=False)
    elif isinstance(expr, (str, int, list)):
        entries = expr if isinstance(expr, list) else [expr]
        _check_names_are_columns(data.columns, entries)

        selectors = _validate_selector_list(
            [
                cs.by_name(x) if isinstance(x, str) else cs.by_index(x) if isinstance(x, int) else x
                for x in entries
            ]
        )

        # Expand one by one: "or" can't combine selectors with expressions like pl.col("a")
        names = tuple(
            dict.fromkeys(
                name
                for selector in selectors
                for name in cs.expand_selector(data, selector, strict=False)
            )
        )
    else:
        raise TypeError(f"Unsupported selection expr type: {type(expr)}")

    col_pos = {name: ii for ii, name in enumerate(data.columns)}
    return [(name, col_pos[name]) for name in names]


def _validate_selector_list(entries: Sequence[_SelectEntry]) -> list[PlExpr]:
    """Return `entries`, or raise if any isn't a Polars expression (a selector is one)."""
    from polars import Expr

    selectors: list[PlExpr] = []
    for ii, entry in enumerate(entries):
        if not isinstance(entry, Expr):
            raise TypeError(f"Expected a list of selectors, but entry {ii} is type: {type(entry)}.")
        selectors.append(entry)
    return selectors


def _check_names_are_columns(columns: list[str], expr: Sequence[_SelectEntry]) -> None:
    # (So that every backend raises on a name that isn't a column, as polars would)
    names = set(columns)
    missing = [x for x in expr if isinstance(x, str) and x not in names]
    if missing:
        raise ValueError(f"The table has no column named {', '.join(map(repr, missing))}.")


def _eval_select_from_list(columns: list[str], expr: Sequence[_SelectEntry]) -> _NamePos:
    col_pos = {k: ii for ii, k in enumerate(columns)}
    _check_names_are_columns(columns, expr)

    # TODO: should prohibit duplicate names in expr?
    res: list[tuple[str, int]] = []
    n_cols = len(columns)
    for col in expr:
        if isinstance(col, str):
            res.append((col, col_pos[col]))
        elif isinstance(col, int):
            if not -n_cols <= col < n_cols:
                msg = (
                    f"The table has no column at position {col} (it has {n_cols} "
                    f"{'column' if n_cols == 1 else 'columns'})."
                )
                # Such as a year, which pandas' pivot() makes into a column name
                if str(col) in col_pos:
                    msg += (
                        " Integers select by position; to select a column by name, use a string:"
                        f" '{col}'."
                    )
                raise IndexError(msg)
            _pos = col if col >= 0 else n_cols + col
            res.append((columns[col], _pos))
        else:
            raise TypeError(
                f"eval_select received a list with object of type {type(col)}."
                " Only int, str and Narwhals selectors are supported."
            )
    return res


# create_empty ----


@singledispatch
def create_empty_frame(df: DataFrameLike) -> DataFrameLike:
    """Return a frame of the same shape whose columns are all-null strings."""
    return _to_native_frame(create_empty_frame(_to_nw(df)))


@create_empty_frame.register(NwDataFrame)
def _(df: NwDataFrame) -> NwDataFrame:
    import narwhals.stable.v2 as nw

    impl = _native_registration(create_empty_frame, df)
    if impl is not None:
        return _to_nw(impl(df.to_native()))

    # Replaces columns, as old polars can't cast Object or Struct to strings. Not
    # `nw.lit(None, nw.String)`: on Narwhals 2.11 it fills pandas with the string "None".
    nulls = nw.new_series("", [None] * len(df), nw.String, backend=df.implementation)
    return df.with_columns(nulls.alias(col) for col in df.columns)


# pandas: the "string" dtype keeps unset body cells pd.NA; Narwhals gives NaN (pandas 3's "str"
# dtype) or object (pandas 2)
@create_empty_frame.register(PdDataFrame)
def _(df: PdDataFrame) -> PdDataFrame:
    import pandas as pd

    # (pandas takes `pd.NA` here, but its stubs don't)
    missing = cast("str", pd.NA)
    empty: PdDataFrame = pd.DataFrame(missing, index=df.index, columns=df.columns, dtype="string")
    return empty


# null_to_none ----


@singledispatch
def null_to_none(df: DataFrameLike) -> DataFrameLike:
    """Return `df` with its null cells as None, which the renderers print as `None`."""
    # A polars or pyarrow null cell already reads back as None. `_to_nw()` only rejects an
    # unsupported type.
    _to_nw(df)
    return df


@null_to_none.register(NwDataFrame)
def _(df: NwDataFrame) -> NwDataFrame:
    return _wrap_native_result(df, null_to_none(df.to_native()))


# pandas: a pd.NA cell would render as "<NA>". The object dtype keeps None, which the "string"
# dtype would turn back into pd.NA
@null_to_none.register(PdDataFrame)
def _(df: Any) -> PdDataFrame:
    return cast("PdDataFrame", df.astype(object).where(df.notna(), None))


@singledispatch
def to_list(ser: SeriesLike) -> list[Any]:
    return to_list(_to_nw_series(ser))


@to_list.register(NwSeries)
def _(ser: NwSeries) -> list[Any]:
    return ser.to_list()


# pandas: native, as `fmt_nanoplot()` calls this per cell on a column of Series
@to_list.register(PdSeries)
def _(ser: PdSeries) -> list[Any]:
    return ser.tolist()


# pyarrow: Narwhals rejects a pa.Array (a pa.ChunkedArray shares the one-liner)
@to_list.register(PyArrowArray)
@to_list.register(PyArrowChunkedArray)
def _(ser: PyArrowArray | PyArrowChunkedArray) -> list[Any]:
    return ser.to_pylist()


# is_series ----


@singledispatch
def is_series(ser: Any) -> TypeGuard[SeriesLike]:
    return False


# pandas, polars, pyarrow: native, as Narwhals' `is_into_series()` loads its plugins to check any
# other object
@is_series.register(PdSeries)
@is_series.register(PlSeries)
@is_series.register(PyArrowArray)
@is_series.register(PyArrowChunkedArray)
@is_series.register(NwSeries)
def _(ser: SeriesLike) -> TypeGuard[SeriesLike]:
    return True


# mutate ----


@singledispatch
def eval_transform(
    df: DataFrameLike, expr: PlExpr | NwExpr | Callable[[DataFrameLike], SeriesLike | PlExpr]
) -> list[Any]:
    # (A frame with no registration, like modin's)
    if isinstance(expr, NwExpr):
        return eval_transform(_to_nw(df), expr)
    raise NotImplementedError(f"Unsupported type: {type(df)}")


@eval_transform.register
def _(df: PdDataFrame, expr: NwExpr | Callable[[PdDataFrame], PdSeries]) -> list[Any]:
    if isinstance(expr, NwExpr):
        return eval_transform(_to_nw(df), expr)

    import pandas as pd

    res = expr(df)

    if not isinstance(res, pd.Series):
        raise ValueError(f"Result must be a pandas Series. Received {type(res)}")
    elif not len(res) == len(df):
        raise ValueError(
            f"Result must be same length as input data. Observed different lengths."
            f"\n\nInput data: {len(df)}.\nResult: {len(res)}."
        )

    return res.to_list()


@eval_transform.register
def _(
    df: PlDataFrame, expr: PlExpr | NwExpr | Callable[[PlDataFrame], PlSeries | PlExpr]
) -> list[Any]:
    if isinstance(expr, NwExpr):
        return eval_transform(_to_nw(df), expr)
    # (A callable takes the DataFrame and returns a Series, or an expression to evaluate)
    result = expr if isinstance(expr, PlExpr) else expr(df)

    if isinstance(result, PlSeries):
        res = result
    else:
        df_res = df.select(result)

        if len(df_res.columns) != 1:
            raise ValueError(
                f"Result must be a single column. Received {len(df_res.columns)} columns."
            )
        else:
            res = df_res[df_res.columns[0]]

    # NOTE: unreachable, a column of `df.select()` is always a Series
    if not isinstance(res, PlSeries):  # pragma: no cover
        raise ValueError(f"Result must be a polars Series. Received {type(res)}")
    elif not len(res) == len(df):
        raise ValueError(
            f"Result must be same length as input data. Observed different lengths."
            f"\n\nInput data: {len(df)}.\nResult: {len(res)}."
        )

    return res.to_list()


@eval_transform.register
def _(
    df: PyArrowTable, expr: NwExpr | Callable[[PyArrowTable], PyArrowArray | PyArrowChunkedArray]
) -> list[Any]:
    if isinstance(expr, NwExpr):
        return eval_transform(_to_nw(df), expr)

    import pyarrow as pa

    res = expr(df)

    if not isinstance(res, (pa.Array, pa.ChunkedArray)):
        raise ValueError(f"Result must be an Arrow Array or ChunkedArray. Received {type(res)}")
    elif not len(res) == len(df):
        raise ValueError(
            f"Result must be same length as input data. Observed different lengths."
            f"\n\nInput data: {df.num_rows}.\nResult: {len(res)}."
        )

    return res.to_pylist()


@eval_transform.register
def _(df: NwDataFrame, expr: NwExpr | Callable[[NwDataFrame], NwSeries]) -> list[Any]:
    from narwhals import Series as _NwSeries

    if isinstance(expr, NwExpr):
        df_res = df.select(expr)
        if len(df_res.columns) != 1:
            raise ValueError(
                f"Result must be a single column. Received {len(df_res.columns)} columns."
            )
        res = df_res[df_res.columns[0]]
    else:
        res = expr(df)

    # (Not `stable.v2`'s class: a main namespace series isn't an instance of it)
    if not isinstance(res, _NwSeries):
        raise ValueError(f"Result must be a Narwhals Series. Received {type(res)}")
    elif not len(res) == len(df):
        raise ValueError(
            f"Result must be same length as input data. Observed different lengths."
            f"\n\nInput data: {len(df)}.\nResult: {len(res)}."
        )

    return res.to_list()


# eval_filter, eval_mask ----


def _raise_polars_expr_needs_polars(df: DataFrameLike) -> NoReturn:
    raise ValueError(
        "A Polars expression selects from a Polars DataFrame, and this table's data is a "
        f"{type(df).__name__}: pass a Narwhals expression (like `nw.col(...)`) or a function of "
        "the DataFrame instead."
    )


@singledispatch
def eval_filter(df: DataFrameLike, expr: PlExpr) -> list[int]:
    """The positions of the rows that `expr` keeps."""
    _raise_polars_expr_needs_polars(df)


@eval_filter.register
def _(df: PlDataFrame, expr: PlExpr) -> list[int]:
    import polars as pl

    # (No row index column is added: `expr` can select columns by position or type, or all of them)
    try:
        res = df.select(pl.int_range(pl.len()).filter(expr))
    except pl.exceptions.PolarsError:
        # (Raise only the error Polars gives for a filter. A valid `expr` is evaluated once)
        try:
            df.filter(expr)
        except pl.exceptions.PolarsError as filter_error:
            raise filter_error from None
        raise
    # (An `expr` that selects no columns gives no output here, but raises in a filter)
    if res.width != 1:
        df.filter(expr)
    return cast("list[int]", res.to_series().to_list())


@singledispatch
def eval_mask(df: DataFrameLike, expr: PlExpr | NwExpr) -> dict[str, list[Any]]:
    """The values of each column that `expr` outputs, by name, in output order."""
    return eval_mask(_to_nw(df), expr)


@eval_mask.register
def _(df: PlDataFrame, expr: PlExpr | NwExpr) -> dict[str, list[Any]]:
    if isinstance(expr, NwExpr):
        return eval_mask(_to_nw(df), expr)
    return df.select(expr).to_dict(as_series=False)


@eval_mask.register
def _(df: NwDataFrame, expr: PlExpr | NwExpr) -> dict[str, list[Any]]:
    # (A Narwhals-wrapped Polars frame raises too: a Polars expression needs the native frame)
    if isinstance(expr, PlExpr):
        _raise_polars_expr_needs_polars(df.to_native())
    res = df.select(expr)
    return {name: res[name].to_list() for name in res.columns}


def _is_nan(x: Any) -> bool:
    """Whether a value is a NaN, of a float or of a `Decimal` (which isn't a float)."""
    if isinstance(x, Decimal):
        # (`math.isnan()` raises for a signaling NaN)
        return x.is_nan()
    return isinstance(x, float) and math.isnan(x)


@singledispatch
def is_na(df: DataFrameLike | Agnostic, x: Any) -> bool:
    # Covers pandas-like frames with no registration (e.g. modin) without importing pandas, and
    # values with no frame at all (`Agnostic`), such as a list given to `vals.*`
    if x is None or _is_nan(x):
        return True
    # (Another library's class can have the same name)
    cls = type(x)
    return cls.__name__ in ("NAType", "NaTType") and cls.__module__.startswith("pandas.")


@is_na.register
def _(df: PdDataFrame, x: object) -> bool:
    import pandas as pd

    # `pd.isna()` checks each element of an array-like cell (e.g., a NumPy array in an object
    # column) and returns an array; such a cell holds a value, so it isn't missing
    result = pd.isna(x)
    return result if isinstance(result, bool) else False


@is_na.register
def _(df: PlDataFrame, x: Any) -> bool:
    return x is None or isinstance(x, PlNull) or _is_nan(x)


@is_na.register
def _(df: PyArrowTable, x: Any) -> bool:
    # Cells leave a pyarrow table as Python values (`as_py()`), where a null is None
    return x is None or _is_nan(x)


@is_na.register
def _(df: NwDataFrame, x: Any) -> bool:
    # (Its cells hold the native frame's missing values, e.g. pd.NA)
    return is_na(df.to_native(), x)


@singledispatch
def validate_frame(df: DataFrameLike | NwLazyFrame) -> DataFrameLike:
    """Raises an error if a DataFrame is not supported by Great Tables.

    Note that this is only relevant for pandas, which allows duplicate names
    on DataFrames, and multi-index columns (and probably other things).
    """
    from narwhals import LazyFrame as _NwLazyFrame
    from narwhals.exceptions import DuplicateError

    if isinstance(df, _NwLazyFrame):
        raise TypeError(
            "A Narwhals LazyFrame isn't supported: call `.collect()` on it, and pass the DataFrame."
        )

    try:
        _to_nw(df)
    except DuplicateError as err:
        raise ValueError("Column names must be unique.") from err
    except NotImplementedError:
        raise NotImplementedError(f"Unsupported type: {type(df)}") from None
    return df


@validate_frame.register
def _(df: NwDataFrame) -> NwDataFrame:
    # GT's checks of the native frame (pandas' non-string column names become strings), then a
    # stable.v2 frame, whichever Narwhals namespace wrapped it
    return _to_nw(validate_frame(df.to_native()))


@validate_frame.register
def _(df: PdDataFrame) -> PdDataFrame:
    import pandas as pd

    # case 1: multi-index columns ----
    if isinstance(df.columns, pd.MultiIndex):
        raise ValueError(
            "pandas DataFrames with MultiIndex columns are not supported."
            " Please use .columns.droplevel() to remove extra column levels,"
            " or combine the levels into a single name per column."
        )

    # case 2: duplicate column names ----
    # (The stubs type column names as strings, but they can be any hashable)
    columns: list[Hashable] = list(df.columns)
    duplicates = [name for name, is_dupe in zip(columns, df.columns.duplicated()) if is_dupe]
    if duplicates:
        raise ValueError(
            f"Column names must be unique. Detected duplicate columns:\n\n {duplicates}"
        )

    non_str_cols = [(ii, el) for ii, el in enumerate(columns) if not isinstance(el, str)]

    if non_str_cols:
        _col_msg = "\n".join(f"  * Position {ii}: {col}" for ii, col in non_str_cols[:3])
        warnings.warn(
            "pandas DataFrame contains non-string column names. Coercing to strings. "
            "Here are the first few non-string columns:\n\n"
            f"{_col_msg}",
            category=UserWarning,
        )
        renamed = cast("PdDataFrame", cast("Any", df).copy())
        renamed.columns = [str(el) for el in columns]
        return renamed

    return df


@validate_frame.register
def _(df: PlDataFrame) -> PlDataFrame:
    return df


@validate_frame.register
def _(df: PyArrowTable) -> PyArrowTable:
    if len(set(df.column_names)) != len(df.column_names):
        raise ValueError("Column names must be unique.")

    return df


# frame_from_dict, frame_from_file ----


def frame_from_dict(data: dict[str, list[Any]]) -> DataFrameLike:
    """Make a DataFrame from columns of values, with the first library installed: polars, pandas,
    then pyarrow."""

    with suppress(ImportError):
        import polars as pl

        return pl.DataFrame(data)

    with suppress(ImportError):
        import pandas as pd

        frame: PdDataFrame = pd.DataFrame(data)
        return frame

    with suppress(ImportError):
        import pyarrow as pa

        return pa.table(data)

    raise ImportError("Making a DataFrame requires polars, pandas, or pyarrow to be installed.")


def frame_from_file(path: str) -> DataFrameLike:
    """Read a CSV, TSV, Parquet, JSON or NDJSON file as a DataFrame, with polars or else pandas."""

    suffix = Path(path).suffix.lower()

    with suppress(ImportError):
        import polars as pl

        if suffix in (".csv", ".tsv"):
            return pl.read_csv(path, separator="\t" if suffix == ".tsv" else ",")
        if suffix == ".parquet":
            return pl.read_parquet(path)
        return pl.read_json(path) if suffix == ".json" else pl.read_ndjson(path)

    with suppress(ImportError):
        import pandas as pd

        if suffix in (".csv", ".tsv"):
            return pd.read_csv(path, sep="\t" if suffix == ".tsv" else ",")
        if suffix == ".parquet":
            return pd.read_parquet(path)
        return pd.read_json(path, lines=suffix != ".json")

    raise ImportError("Reading a file requires polars or pandas to be installed.")


# eval_aggregate ----


@singledispatch
def eval_aggregate(
    df: DataFrameLike, expr: PlExpr | NwExpr | Callable[[DataFrameLike], DataFrameLike | PdSeries]
) -> dict[str, Any]:
    """The one row that the aggregation `expr` (an expression or a function) gives, by column."""
    # (A frame with no registration, like modin's)
    if isinstance(expr, NwExpr):
        return eval_aggregate(_to_nw(df), expr)
    raise NotImplementedError(f"eval_aggregate not implemented for type: {type(df)}")


@eval_aggregate.register
def _(df: PdDataFrame, expr: NwExpr | Callable[[PdDataFrame], PdSeries]) -> dict[str, Any]:
    if isinstance(expr, NwExpr):
        return eval_aggregate(_to_nw(df), expr)

    import pandas as pd

    res = expr(df)

    if not isinstance(res, pd.Series):
        raise ValueError(f"Result must be a pandas Series. Received {type(res)}")

    # (The labels are column names, which pandas types as any hashable)
    return cast("dict[str, Any]", res.to_dict())


@eval_aggregate.register
def _(df: PlDataFrame, expr: PlExpr | NwExpr) -> dict[str, Any]:
    if isinstance(expr, NwExpr):
        return eval_aggregate(_to_nw(df), expr)

    res = df.select(expr)

    if len(res) != 1:
        raise ValueError(
            f"Expression must produce exactly 1 row (aggregation). Got {len(res)} rows."
        )

    return res.to_dicts()[0]


@eval_aggregate.register
def _(df: PyArrowTable, expr: NwExpr | Callable[[PyArrowTable], PyArrowTable]) -> dict[str, Any]:
    if isinstance(expr, NwExpr):
        return eval_aggregate(_to_nw(df), expr)

    res = expr(df)

    if not isinstance(res, PyArrowTable):
        raise ValueError(f"Result must be a PyArrow Table. Received {type(res)}")

    if res.num_rows != 1:
        raise ValueError(
            f"Expression must produce exactly 1 row (aggregation). Got {res.num_rows} rows."
        )

    return {col: res.column(col)[0].as_py() for col in res.column_names}


@eval_aggregate.register
def _(df: NwDataFrame, expr: NwExpr | Callable[[NwDataFrame], NwDataFrame]) -> dict[str, Any]:
    from narwhals import DataFrame as _NwDataFrame

    res = df.select(expr) if isinstance(expr, NwExpr) else expr(df)

    # (Not `stable.v2`'s class: a main namespace frame isn't an instance of it)
    if not isinstance(res, _NwDataFrame):
        raise ValueError(f"Result must be a Narwhals DataFrame. Received {type(res)}")

    if len(res) != 1:
        raise ValueError(
            f"Expression must produce exactly 1 row (aggregation). Got {len(res)} rows."
        )

    return res.rows(named=True)[0]


@singledispatch
def get_rows(ser: SeriesLike, indexes: list[int]) -> SeriesLike:
    """Return the values of the series at the `indexes` positions."""
    native: SeriesLike = cast("NwSeries", get_rows(_to_nw_series(ser), indexes)).to_native()
    return native


@get_rows.register(NwSeries)
def _(ser: NwSeries, indexes: list[int]) -> NwSeries:
    impl = _native_registration(get_rows, ser)
    if impl is not None:
        return _to_nw_series(impl(ser.to_native(), indexes))
    return ser[indexes]


# pyarrow: Narwhals rejects a pa.Array, and has no `take` for a string_view
@get_rows.register(PyArrowArray)
@get_rows.register(PyArrowChunkedArray)
def _(
    ser: PyArrowArray | PyArrowChunkedArray, indexes: list[int]
) -> PyArrowArray | PyArrowChunkedArray:
    import pyarrow as pa
    import pyarrow.compute as pc

    if _is_arrow_string_view(ser.type):
        # (PyArrow has no `take` for a string_view)
        ser = cast("Any", ser).cast(pa.large_string())
    return pc.take(ser, pa.array(indexes, type=pa.int64()))
