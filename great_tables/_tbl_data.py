from __future__ import annotations

import math
import numbers
import re
import warnings
from collections.abc import Callable
from contextlib import suppress
from datetime import datetime, time
from decimal import Decimal
from functools import singledispatch
from pathlib import Path
from typing import TYPE_CHECKING, Any, ClassVar, Literal, NoReturn, TypeAlias, TypeGuard, cast

from ._databackend import AbstractBackend

# Define databackend types ----
# These are resolved lazily (e.g. on isinstance checks) when run dynamically,
# or imported directly during type checking.

if TYPE_CHECKING:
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

    PlSelectExpr = Selector
    PlExpr = pl.Expr

    PdSeries = pd.Series[Any]
    PlSeries = pl.Series
    PyArrowArray = pa.Array[Any]
    PyArrowChunkedArray = pa.ChunkedArray[Any]
    NwSeries = nw.Series[Any]

    PdNA = pd.NA
    PlNull = pl.Null

    NpInteger = np.integer
    NpBool = np.bool_

    DataFrameLike = PdDataFrame | PlDataFrame | PyArrowTable | NwDataFrame
    SeriesLike = PdSeries | PlSeries | PyArrowArray | PyArrowChunkedArray | NwSeries
    TblData = DataFrameLike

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

    class PlSelectExpr(AbstractBackend):
        _backends: ClassVar = [
            ("polars.selectors", "_selector_proxy_"),
            ("polars.selectors", "Selector"),
        ]
        _strict = False

    class PlExpr(AbstractBackend):
        _backends: ClassVar = [("polars", "Expr")]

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

    class PdNA(AbstractBackend):
        _backends: ClassVar = [("pandas", "NA")]

    class PlNull(AbstractBackend):
        _backends: ClassVar = [("polars", "Null")]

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
        return nw.from_native(data, eager_only=True)
    # Only TypeError means "unsupported": an error from a broken Narwhals plugin must surface
    except TypeError:
        _raise_not_implemented(data)


def _re_version(raw_version: str) -> tuple[int, int, int]:
    """Return a semver-like version string as a 3-tuple of integers.

    Note two important caveats: (1) separators like dev are dropped (e.g. "3.2.1dev3" -> (3, 2, 1)),
    and (2) it simply integer converts parts (e.g. "3.2.0001" -> (3,2,1)).
    """

    # Note two major caveats
    regex = r"(?P<major>\d+)\.(?P<minor>\d+).(?P<patch>\d+)"
    return tuple(map(int, re.match(regex, raw_version).groups()))


class Agnostic:
    """This class dispatches a generic in a DataFrame agnostic way.

    It is available for generics like is_na.
    """


# generic functions ----


# copy_data ----
@singledispatch
def copy_data(data: DataFrameLike) -> DataFrameLike:
    """Copy the stored table data"""
    return cast("NwDataFrame", copy_data(_to_nw(data))).to_native()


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


# _set_cell ----


@singledispatch
def _set_cell(data: DataFrameLike, row: int, column: str, value: Any) -> DataFrameLike | None:
    """Set one cell, returning a new table (or `None` if the table was modified in place)."""
    return cast("NwDataFrame", _set_cell(_to_nw(data), row, column, value)).to_native()


@_set_cell.register(NwDataFrame)
def _(data: NwDataFrame, row: int, column: str, value: Any) -> NwDataFrame:
    return data.with_columns(data.get_column(column).scatter(row, value))


# pandas: newer Narwhals' scatter raises for a NaN in a "string" column; this sets it missing
@_set_cell.register(PdDataFrame)
def _(data, row: int, column: str, value: Any) -> None:
    # TODO: This assumes column names are unique
    # if this is violated, get_loc will return a mask
    col_indx = data.columns.get_loc(column)
    data.iloc[row, col_indx] = value


# polars: native, as wrapping each cell in Narwhals made renders 2x slower
@_set_cell.register(PlDataFrame)
def _(data, row: int, column: str, value: Any) -> None:
    data[row, column] = value


# pyarrow: Narwhals' scatter raises for None, which this sets as a null
@_set_cell.register(PyArrowTable)
def _(data: PyArrowTable, row: int, column: str, value: Any) -> PyArrowTable:
    import pyarrow as pa

    colindex = data.column_names.index(column)
    col = data.column(column)
    pylist = col.to_pylist()
    pylist[row] = value
    data = data.set_column(colindex, column, pa.array(pylist))
    return data


# _set_cells ----


@singledispatch
def _set_cells(data: DataFrameLike, column: str, values: dict[int, Any]) -> DataFrameLike:
    """
    Set the cells of one column (a dict of row index to value) and return the table. pandas sets
    them in place, and so does polars for values that aren't strings.
    """
    if not values:
        return data

    if not _are_strings(values):
        return _set_cells_one_by_one(data, column, values)

    return cast("NwDataFrame", _set_cells(_to_nw(data), column, values)).to_native()


@_set_cells.register(NwDataFrame)
def _(data: NwDataFrame, column: str, values: dict[int, Any]) -> NwDataFrame:
    import narwhals.stable.v2 as nw

    # shortcut: assumes strings (the base sends other values to `_set_cell()`), so Narwhals input
    # with other values raises on polars and pyarrow; route them here once GT takes Narwhals frames

    # (Polars before 1.37 raises for indices that aren't sorted, as they aren't when a later
    # formatter covers earlier rows)
    rows = sorted(values)
    new_cells = nw.new_series(
        column, [values[row] for row in rows], nw.String, backend=data.implementation
    )
    return data.with_columns(data.get_column(column).scatter(rows, new_cells))


def _set_cells_one_by_one(data: DataFrameLike, column: str, values: dict[int, Any]):
    for row, value in values.items():
        result = _set_cell(data, row, column, value)
        if result is not None:
            data = result

    return data


def _are_strings(values: dict[int, Any]) -> TypeGuard[dict[int, str | None]]:
    # Formatters give strings (or None), which are set in one go; other values are set one at a
    # time, as each backend converts them differently (polars casts them to strings, pandas raises)
    return all(value is None or isinstance(value, str) for value in values.values())


# pandas: sets strings in place, as a frame copy per column made 300-column renders 6x slower
@_set_cells.register(PdDataFrame)
def _(data, column: str, values: dict[int, Any]):
    col_indx = data.columns.get_loc(column)

    if (
        not values
        or not isinstance(col_indx, int)
        or data.dtypes.iloc[col_indx] != "string"
        or not _are_strings(values)
    ):
        return _set_cells_one_by_one(data, column, values)

    data.iloc[list(values), col_indx] = list(values.values())
    return data


# pyarrow: sets non-strings in one rebuild (a NaN as "NaN"); `_set_cell()` rebuilds per value
@_set_cells.register(PyArrowTable)
def _(data: PyArrowTable, column: str, values: dict[int, Any]) -> PyArrowTable:
    import pyarrow as pa

    if not values:
        return data

    colindex = data.column_names.index(column)
    column_type = data.schema.field(colindex).type
    is_string = pa.types.is_string(column_type) or pa.types.is_large_string(column_type)
    pylist = data.column(column).to_pylist()
    for row, value in values.items():
        if is_string and isinstance(value, float) and math.isnan(value):
            # A formatter passes a NaN through unchanged, and pa.array() cannot mix it with strings.
            # Show it as polars does.
            value = "NaN"
        pylist[row] = value
    return data.set_column(colindex, column, pa.array(pylist))


# _get_column_dtype ----


@singledispatch
def _get_column_dtype(data: DataFrameLike, column: str) -> Any:
    """Get the data type for a single column in the input data table.

    Returns the native dtype; use the predicates for decisions.
    """
    return data[column].dtype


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


# _get_column_levels ----


@singledispatch
def _get_column_levels(data: DataFrameLike, column: str) -> list[Any] | None:
    """Get the declared levels of an ordered categorical column (or `None` if there are none)"""
    return _get_column_levels(_to_nw(data), column)


@_get_column_levels.register(NwDataFrame)
def _(data: NwDataFrame, column: str) -> list[Any] | None:
    import narwhals.stable.v2 as nw

    # pyarrow: narwhals reads an ordered dictionary as Categorical, so the levels are in the native type
    if data.implementation.is_pyarrow():
        return _get_column_levels(data.to_native(), column)
    # Narwhals reads an ordered pandas categorical as an Enum
    dtype = data.get_column(column).dtype
    return list(dtype.categories) if isinstance(dtype, nw.Enum) else None


@_get_column_levels.register(PyArrowTable)
def _(data: PyArrowTable, column: str) -> list[Any] | None:
    import pyarrow as pa

    col = data.column(column)

    if pa.types.is_dictionary(col.type) and col.type.ordered:
        # Chunks can carry different dictionaries, and a null entry is not a level
        dictionaries = [chunk.dictionary for chunk in col.chunks]
        return pa.chunked_array(dictionaries, col.type.value_type).unique().drop_null().to_pylist()

    return None


# _get_column_kind ----

# The kinds of columns that interactive tables can sort (and, later, filter), named independently
# of any backend. Anything else (lists, structs, objects, mixed types) is "other".
ColumnKind: TypeAlias = Literal[
    "number", "string", "boolean", "date", "datetime", "time", "duration", "category", "other"
]


def _is_arrow_string_view(dtype: pa.DataType) -> bool:
    import pyarrow as pa

    # PyArrow 16 added `is_string_view()` along with the type
    is_string_view = getattr(pa.types, "is_string_view", None)
    return is_string_view is not None and is_string_view(dtype)


def _decode_arrow_dictionary(col: pa.ChunkedArray[Any]) -> pa.ChunkedArray[Any]:
    import pyarrow as pa

    value_type = col.type.value_type
    if _is_arrow_string_view(value_type):
        # PyArrow can't decode a dictionary of string_view
        value_type = pa.large_string()
        col = col.cast(pa.dictionary(col.type.index_type, value_type))
    return col.cast(value_type)


def _arrow_type_kind(dtype: Any) -> ColumnKind:
    import pyarrow as pa

    if pa.types.is_boolean(dtype):
        return "boolean"
    if pa.types.is_integer(dtype) or pa.types.is_floating(dtype) or pa.types.is_decimal(dtype):
        return "number"
    if pa.types.is_date(dtype):
        return "date"
    if pa.types.is_timestamp(dtype):
        return "datetime"
    if pa.types.is_time(dtype):
        return "time"
    if pa.types.is_duration(dtype):
        return "duration"
    if pa.types.is_string(dtype) or pa.types.is_large_string(dtype):
        return "string"
    if _is_arrow_string_view(dtype):
        return "string"
    if pa.types.is_dictionary(dtype):
        return "category"
    return "other"


@singledispatch
def _get_column_kind(data: DataFrameLike, column: str) -> ColumnKind:
    """Get the backend-independent kind of a column (see `ColumnKind`)"""
    _raise_not_implemented(data)  # pragma: no cover


@_get_column_kind.register
def _(data: PdDataFrame, column: str) -> ColumnKind:
    import pandas as pd
    from pandas.api import types

    ser = data[column]
    dtype = ser.dtype

    if isinstance(dtype, pd.CategoricalDtype):
        return "category"
    if isinstance(dtype, pd.ArrowDtype):
        return _arrow_type_kind(dtype.pyarrow_dtype)
    if types.is_bool_dtype(dtype):
        return "boolean"
    if types.is_numeric_dtype(dtype):
        return "number"
    if types.is_datetime64_any_dtype(dtype):
        return "datetime"
    if types.is_timedelta64_dtype(dtype):
        return "duration"
    if isinstance(dtype, pd.StringDtype):
        return "string"
    if types.is_object_dtype(dtype):
        # An object column's kind is that of its values, if they're all of one kind
        inferred = types.infer_dtype(ser, skipna=True)
        return {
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
        }.get(inferred, "other")
    return "other"


@_get_column_kind.register
def _(data: PlDataFrame, column: str) -> ColumnKind:
    import polars as pl

    dtype = data[column].dtype
    base = dtype.base_type()

    if base == pl.Boolean:
        return "boolean"
    if dtype.is_numeric():
        return "number"
    if base == pl.Date:
        return "date"
    if base == pl.Datetime:
        return "datetime"
    if base == pl.Time:
        return "time"
    if base == pl.Duration:
        return "duration"
    if base == pl.String:
        return "string"
    if base in (pl.Categorical, pl.Enum):
        return "category"
    return "other"


@_get_column_kind.register
def _(data: PyArrowTable, column: str) -> ColumnKind:
    return _arrow_type_kind(data.column(column).type)


# _get_column_ranks ----


def _same_sort_value(a: Any, b: Any) -> bool:
    # NaN isn't equal to itself, but NaNs sort together
    if isinstance(a, float) and isinstance(b, float) and math.isnan(a) and math.isnan(b):
        return True
    return bool(a == b)


def _dense_ranks(order: list[int], values: list[Any], is_null: list[bool]) -> list[int | None]:
    """Number the distinct values in sort order `order` (0, 1, ...); missing values get `None`."""
    ranks: list[int | None] = [None] * len(values)
    rank = -1
    prev: Any = None
    for i in order:
        if is_null[i]:
            continue
        value = values[i]
        if rank < 0 or not _same_sort_value(value, prev):
            rank += 1
        ranks[i] = rank
        prev = value
    return ranks


@singledispatch
def _get_column_ranks(data: DataFrameLike, column: str) -> list[int | None] | None:
    """Get the dense sort rank of each row's value in a column, in the backend's own ordering.

    Sorting the rows by rank (ascending, with ties in either order) gives the same order as sorting
    the frame by the column with the backend; missing values get `None` (pandas counts `NaN` as
    missing, Polars and PyArrow sort it after all numbers). Returns `None` for a column that can't
    be sorted: one of the `"other"` kind (see `_get_column_kind()`), or one the backend can't sort
    (e.g. an object column of mixed types).
    """
    _raise_not_implemented(data)  # pragma: no cover


@_get_column_ranks.register
def _(data: PdDataFrame, column: str) -> list[int | None] | None:
    import pandas as pd

    if _get_column_kind(data, column) == "other":
        return None

    ser = data[column].reset_index(drop=True)
    if isinstance(ser.dtype, pd.ArrowDtype):
        import pyarrow as pa

        if pa.types.is_dictionary(ser.dtype.pyarrow_dtype):
            # pandas sorts with PyArrow, which can't sort dictionaries; rank as the PyArrow table does
            return _get_column_ranks(pa.table({column: ser.array}), column)
    try:
        order = ser.sort_values(kind="stable", na_position="last").index.to_list()
    except TypeError:
        return None
    return _dense_ranks(order, ser.to_list(), ser.isna().to_list())


@_get_column_ranks.register
def _(data: PlDataFrame, column: str) -> list[int | None] | None:
    # Checked first: Polars panics (rather than raises) when sorting some dtypes, e.g. objects
    if _get_column_kind(data, column) == "other":
        return None

    ser = data[column]
    order = ser.arg_sort(nulls_last=True).to_list()
    return _dense_ranks(order, ser.to_list(), ser.is_null().to_list())


@_get_column_ranks.register
def _(data: PyArrowTable, column: str) -> list[int | None] | None:
    import pyarrow as pa
    import pyarrow.compute as pc

    if _get_column_kind(data, column) == "other":
        return None

    col = data.column(column)
    is_null = pc.is_null(col).to_pylist()

    if pa.types.is_dictionary(col.type):
        # PyArrow can't sort dictionary columns, so rank the levels of an ordered one in order,
        # and the values of an unordered one as text (as Polars sorts a categorical column)
        levels = _get_column_levels(data, column)
        if levels is not None:
            values = col.to_pylist()
            position = {level: i for i, level in enumerate(levels)}
            order = sorted(
                (i for i, v in enumerate(values) if not is_null[i]),
                key=lambda i: position[values[i]],
            )
            return _dense_ranks(order, [position.get(v) for v in values], is_null)
        col = _decode_arrow_dictionary(col)
    if _is_arrow_string_view(col.type):
        # PyArrow can't sort string_view
        col = col.cast(pa.large_string())

    # (nulls sort last by default; `null_placement=` is deprecated as of PyArrow 25)
    order = pc.sort_indices(col).to_pylist()
    return _dense_ranks(order, col.to_pylist(), is_null)


# _get_column_values ----


@singledispatch
def _get_column_values(data: DataFrameLike, column: str) -> list[Any]:
    """Get a column's values, as a list (missing values as the backend has them)."""
    _raise_not_implemented(data)  # pragma: no cover


@_get_column_values.register
def _(data: PdDataFrame, column: str) -> list[Any]:
    return data[column].to_list()


@_get_column_values.register
def _(data: PlDataFrame, column: str) -> list[Any]:
    return data[column].to_list()


@_get_column_values.register
def _(data: PyArrowTable, column: str) -> list[Any]:
    return data.column(column).to_pylist()


# _get_column_missing ----


@singledispatch
def _get_column_missing(data: DataFrameLike, column: str) -> list[int]:
    """Get the rows whose value in a column is missing: null, or NaN in a column of floats (as
    pandas has NaN already)."""
    _raise_not_implemented(data)  # pragma: no cover


@_get_column_missing.register
def _(data: PdDataFrame, column: str) -> list[int]:
    missing = data[column].isna().to_list()
    return [i for i, is_missing in enumerate(missing) if is_missing]


@_get_column_missing.register
def _(data: PlDataFrame, column: str) -> list[int]:
    ser = data[column]
    missing = ser.is_null() | ser.is_nan() if ser.dtype.is_float() else ser.is_null()
    return [i for i, is_missing in enumerate(missing.to_list()) if is_missing]


@_get_column_missing.register
def _(data: PyArrowTable, column: str) -> list[int]:
    import pyarrow.compute as pc

    # (`nan_is_null=` is for a column of floats)
    missing = pc.is_null(data.column(column), nan_is_null=True).to_pylist()
    return [i for i, is_missing in enumerate(missing) if is_missing]


# _get_column_dtype_name ----

# The short names of dtypes, as Polars prints them (without their parameters): the same for every
# backend, so that a column of 64-bit floats is "f64" in each
_POLARS_DTYPES = {
    "Int8": "i8",
    "Int16": "i16",
    "Int32": "i32",
    "Int64": "i64",
    "Int128": "i128",
    "UInt8": "u8",
    "UInt16": "u16",
    "UInt32": "u32",
    "UInt64": "u64",
    "UInt128": "u128",
    "Float16": "f16",
    "Float32": "f32",
    "Float64": "f64",
    "Decimal": "decimal",
    "Boolean": "bool",
    "String": "str",
    "Utf8": "str",
    "Categorical": "cat",
    "Enum": "enum",
    "Date": "date",
    "Time": "time",
    "Datetime": "datetime",
    "Duration": "duration",
    "List": "list",
    "Array": "array",
    "Struct": "struct",
    "Binary": "binary",
    "Null": "null",
    "Object": "object",
}


def _arrow_dtype(dtype: Any) -> str:
    import pyarrow as pa

    if pa.types.is_integer(dtype):
        return f"{'i' if pa.types.is_signed_integer(dtype) else 'u'}{dtype.bit_width}"
    if pa.types.is_floating(dtype):
        return f"f{dtype.bit_width}"
    if pa.types.is_fixed_size_list(dtype):
        return "array"
    if pa.types.is_large_list(dtype) or pa.types.is_list(dtype):
        return "list"
    checks = [
        (pa.types.is_decimal, "decimal"),
        (pa.types.is_boolean, "bool"),
        (pa.types.is_string, "str"),
        (pa.types.is_large_string, "str"),
        (_is_arrow_string_view, "str"),
        (pa.types.is_dictionary, "cat"),
        (pa.types.is_date, "date"),
        (pa.types.is_time, "time"),
        (pa.types.is_timestamp, "datetime"),
        (pa.types.is_duration, "duration"),
        (pa.types.is_struct, "struct"),
        (pa.types.is_binary, "binary"),
        (pa.types.is_large_binary, "binary"),
        (pa.types.is_null, "null"),
    ]
    for check, name in checks:
        if check(dtype):
            return name
    # (Another, by its name without its parameters, as in "map")
    return str(dtype).split("<")[0].split("[")[0].split("(")[0]


@singledispatch
def _get_column_dtype_name(data: DataFrameLike, column: str) -> str:
    """Get the short name of a column's dtype, as Polars prints it (`"f64"`, `"str"`, `"date"`,
    `"datetime"`...), for any backend: an object column of strings is `"str"`, and a column of
    another dtype has its name, without its parameters."""
    _raise_not_implemented(data)  # pragma: no cover


@_get_column_dtype_name.register
def _(data: PdDataFrame, column: str) -> str:
    import pandas as pd

    dtype = data[column].dtype
    if isinstance(dtype, pd.ArrowDtype):
        return _arrow_dtype(dtype.pyarrow_dtype)
    if isinstance(dtype, pd.CategoricalDtype):
        return "cat"
    if isinstance(dtype, pd.StringDtype):
        return "str"
    # (NumPy's dtypes and pandas' nullable ones, by their kind and size)
    kind = getattr(dtype, "kind", None)
    if kind in ("i", "u", "f"):
        return f"{kind}{dtype.itemsize * 8}"
    if kind == "b":
        return "bool"
    if kind == "M":
        return "datetime"
    if kind == "m":
        return "duration"
    if kind == "O" and dtype.name == "object":
        return "str" if _get_column_kind(data, column) == "string" else "object"
    return str(dtype).split("[")[0]


@_get_column_dtype_name.register
def _(data: PlDataFrame, column: str) -> str:
    base = data[column].dtype.base_type()
    return _POLARS_DTYPES.get(base.__name__, base.__name__.lower())


@_get_column_dtype_name.register
def _(data: PyArrowTable, column: str) -> str:
    return _arrow_dtype(data.column(column).type)


# reorder ----


@singledispatch
def reorder(data: DataFrameLike, rows: list[int], columns: list[str]) -> DataFrameLike:
    """Select `rows` (by position) and `columns`, in the order given. pandas keeps its index."""
    return cast("NwDataFrame", reorder(_to_nw(data), rows, columns)).to_native()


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
        elif isinstance(key, float) and math.isnan(key):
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
    | list["str | int"]
    | PlSelectExpr
    | list[PlSelectExpr]
    | Callable[[str], bool]
    | None
)
"""A column selection, as the `columns=` arguments take.

It's a column name or position, a list of them, a Polars selector (or a list of them), a function
that takes a column name and returns whether to select it, or `None` (every column, for the
`fmt_*()` methods).
"""

_NamePos: TypeAlias = list[tuple[str, int]]


@singledispatch
def eval_select(data: DataFrameLike, expr: SelectExpr, strict: bool = True) -> _NamePos:
    """Return a list of column names selected by expr."""

    raise NotImplementedError(f"Unsupported type: {type(expr)}")


@eval_select.register
def _(
    data: PdDataFrame,
    expr: list[str | int] | Callable[[str], bool],
    strict: bool = True,
) -> _NamePos:
    if isinstance(expr, (str, int)):
        expr = [expr]

    if isinstance(expr, list):
        return _eval_select_from_list(list(data.columns), expr)
    elif callable(expr):
        # TODO: currently, we call on each string, but we could be calling on
        # pd.DataFrame.columns instead (which would let us use pandas .str methods)
        col_pos = {k: ii for ii, k in enumerate(list(data.columns))}
        return [(col, col_pos[col]) for col in data.columns if expr(col)]

    raise NotImplementedError(f"Unsupported selection expr: {expr}")


@eval_select.register
def _(
    data: PlDataFrame,
    expr: list[str] | PlSelectExpr | Callable[[str], bool],
    strict: bool = True,
) -> _NamePos:
    import polars.selectors as cs
    from polars import Expr

    from ._utils import OrderedSet

    if isinstance(expr, (str, int)):
        expr = [expr]

    if isinstance(expr, list):
        _check_names_are_columns(data.columns, expr)

        # convert str and int entries to selectors ----
        all_selectors = [
            cs.by_name(x) if isinstance(x, str) else cs.by_index(x) if isinstance(x, int) else x
            for x in expr
        ]

        # validate all entries ----
        _validate_selector_list(all_selectors)

        # this should be equivalent to reducing selectors using an "or" operator,
        # which isn't possible when there are selectors mixed with expressions
        # like pl.col("some_col")
        final_columns = OrderedSet(
            col_name
            for sel in all_selectors
            for col_name in cs.expand_selector(data, sel, strict=False)
        ).as_list()
    elif isinstance(expr, (PlSelectExpr, Expr)):
        final_columns = cs.expand_selector(data, expr, strict=False)
    elif callable(expr):
        final_columns = [col for col in data.columns if expr(col)]
    else:
        raise TypeError(f"Unsupported selection expr type: {type(expr)}")

    col_pos = {k: ii for ii, k in enumerate(data.columns)}

    # I don't think there's a way to get the columns w/o running the selection
    return [(col, col_pos[col]) for col in final_columns]


@eval_select.register
def _(data: PyArrowTable, expr: list[str] | PlSelectExpr, strict: bool = True) -> _NamePos:
    if isinstance(expr, (str, int)):
        expr = [expr]

    if isinstance(expr, list):
        return _eval_select_from_list(data.column_names, expr)
    elif callable(expr):
        col_pos = {k: ii for ii, k in enumerate(data.column_names)}
        return [(col, col_pos[col]) for col in data.column_names if expr(col)]

    raise NotImplementedError(f"Unsupported selection expr: {expr}")  # pragma: no cover


def _validate_selector_list(selectors: list) -> None:
    from polars import Expr
    from polars.selectors import is_selector

    for ii, sel in enumerate(selectors):
        if not isinstance(sel, Expr) and not is_selector(sel):
            raise TypeError(f"Expected a list of selectors, but entry {ii} is type: {type(sel)}.")


def _check_names_are_columns(columns: list[str], expr: list) -> None:
    # (So that every backend raises on a name that isn't a column, as polars would)
    names = set(columns)
    missing = [x for x in expr if isinstance(x, str) and x not in names]
    if missing:
        raise ValueError(f"The table has no column named {', '.join(map(repr, missing))}.")


def _eval_select_from_list(columns: list[str], expr: list[str | int]) -> list[tuple[str, int]]:
    col_pos = {k: ii for ii, k in enumerate(columns)}
    _check_names_are_columns(columns, expr)

    # TODO: should prohibit duplicate names in expr?
    res: list[tuple[str, int]] = []
    n_cols = len(columns)
    for col in expr:
        if isinstance(col, str):
            res.append((col, col_pos[col]))
        elif isinstance(col, int):
            _pos = col if col >= 0 else n_cols + col
            res.append((columns[col], _pos))
        else:
            raise TypeError(
                f"eval_select received a list with object of type {type(col)}."
                " Only int and str are supported."
            )
    return res


# create_empty ----


@singledispatch
def create_empty_frame(df: DataFrameLike) -> DataFrameLike:
    """Return a frame of the same shape whose columns are all-null strings."""
    return cast("NwDataFrame", create_empty_frame(_to_nw(df))).to_native()


@create_empty_frame.register(NwDataFrame)
def _(df: NwDataFrame) -> NwDataFrame:
    import narwhals.stable.v2 as nw

    # Replaces columns, as old polars can't cast Object or Struct to strings. Not
    # `nw.lit(None, nw.String)`: on Narwhals 2.11 it fills pandas with the string "None".
    # shortcut: pandas-backed frames get NaN (pandas 3) or object (pandas 2) instead of pd.NA;
    # send them to the pandas registration once GT takes Narwhals frames
    nulls = nw.new_series("", [None] * len(df), nw.String, backend=df.implementation)
    return df.with_columns(nulls.alias(col) for col in df.columns)


# pandas: the "string" dtype keeps unset body cells pd.NA; Narwhals gives NaN (pandas 3's "str"
# dtype) or object (pandas 2)
@create_empty_frame.register(PdDataFrame)
def _(df: PdDataFrame) -> PdDataFrame:
    import pandas as pd

    return pd.DataFrame(pd.NA, index=df.index, columns=df.columns, dtype="string")


# cast_frame_to_string ----


@singledispatch
def cast_frame_to_string(df: DataFrameLike) -> DataFrameLike:
    """Return a copy of the input DataFrame with all columns cast to string"""
    raise NotImplementedError(f"Unsupported type: {type(df)}")  # pragma: no cover


@cast_frame_to_string.register
def _(df: PdDataFrame):
    numeric = df.select_dtypes(include="number").columns

    if len(numeric):
        # -0.0 is a floating point detail, not something a table should show
        df = df.copy()
        # nullable dtypes give pd.NA for missing values here, which mask() would treat
        # as True and turn into 0
        df[numeric] = df[numeric].mask((df[numeric] == 0).fillna(False), 0)

    # pandas leaves pd.NA here, which renders as "<NA>"; None is what the other
    # backends produce and what Python spells a missing value. The object dtype is
    # needed because the "string" dtype coerces None back to pd.NA.
    return df.astype("string").astype(object).where(df.notna(), None)


@cast_frame_to_string.register
def _(df: PlDataFrame):
    import polars as pl
    import polars.selectors as cs

    list_cols = [
        name
        for name, dtype in df.schema.items()
        if issubclass(dtype.base_type(), (pl.List, pl.Array))
    ]

    # durations and structs are spelled as Python spells them (polars spells a struct `{1,"x"}`,
    # and can't cast one with a null field to a string)
    python_cols = [
        name
        for name, dtype in df.schema.items()
        if issubclass(dtype.base_type(), (pl.Duration, pl.Struct))
    ]

    return df.with_columns(
        # polars spells booleans "true"/"false" and keeps the sign on -0.0
        cs.boolean().cast(pl.Utf8).str.to_titlecase(),
        pl.when(cs.float() == 0).then(pl.lit(0.0)).otherwise(cs.float()).name.keep(),
    ).with_columns(
        cs.by_name(list_cols).map_elements(lambda x: str(x.to_list()), return_dtype=pl.String),
        cs.by_name(python_cols).map_elements(str, return_dtype=pl.String),
        cs.all().exclude(list_cols + python_cols).cast(pl.Utf8),
    )


@cast_frame_to_string.register
def _(df: PyArrowTable):
    import pyarrow as pa
    import pyarrow.compute as pc

    def _to_string(column: pa.ChunkedArray) -> pa.Array:
        # decode first, so a dictionary of floats or booleans is spelled like a plain column
        if pa.types.is_dictionary(column.type):
            column = _decode_arrow_dictionary(column)

        if pa.types.is_boolean(column.type):
            # pyarrow spells booleans "true"/"false"
            return pa.array(pc.if_else(column, pa.scalar("True"), pa.scalar("False")))

        if pa.types.is_floating(column.type):
            # adding zero turns -0.0 into 0.0 and leaves every other value alone
            column = pc.add(column, pa.scalar(0.0, type=column.type))
            # pyarrow spells NaN "nan"; polars and `_set_cells` spell it "NaN"
            return pa.array(
                pc.if_else(pc.is_nan(column), pa.scalar("NaN"), column.cast(pa.string()))
            )

        if pa.types.is_nested(column.type):
            # pyarrow can't cast nested values to strings; spell them as Python does
            return pa.array(
                [None if v is None else str(v) for v in column.to_pylist()], pa.string()
            )

        return pa.array(column.cast(pa.string()))

    return pa.table({col: _to_string(df.column(col)) for col in df.column_names})


# replace_null_frame ----


@singledispatch
def replace_null_frame(df: DataFrameLike, replacement: DataFrameLike) -> DataFrameLike:
    """Return a copy of `df` whose null cells take the value of the same cell in `replacement`."""
    return cast("NwDataFrame", replace_null_frame(_to_nw(df), _to_nw(replacement))).to_native()


@replace_null_frame.register(NwDataFrame)
def _(df: NwDataFrame, replacement: NwDataFrame) -> NwDataFrame:
    # Not `fill_null()`: pyarrow raises when the dtypes differ, as for a body column left all null.
    # shortcut: pandas-backed frames keep pd.NA where the replacement has None; send them to the
    # pandas registration once GT takes Narwhals frames
    return df.with_columns(
        df[col].zip_with(~df[col].is_null(), replacement[col]) for col in df.columns
    )


# pandas: under the "string" dtype a None from the replacement turns back into pd.NA, which
# renders as "<NA>" instead of the "None" the other backends give
@replace_null_frame.register(PdDataFrame)
def _(df: PdDataFrame, replacement: PdDataFrame) -> PdDataFrame:
    return df.astype(object).fillna(replacement)


@singledispatch
def to_list(ser: SeriesLike) -> list[Any]:
    raise NotImplementedError(f"Unsupported type: {type(ser)}")  # pragma: no cover


@to_list.register
def _(ser: PdSeries) -> list[Any]:
    return ser.tolist()


@to_list.register
def _(ser: PlSeries) -> list[Any]:
    return ser.to_list()


@to_list.register
def _(ser: PyArrowArray) -> list[Any]:
    return ser.to_pylist()


@to_list.register
def _(ser: PyArrowChunkedArray) -> list[Any]:
    return ser.to_pylist()


# is_series ----


@singledispatch
def is_series(ser: Any) -> bool:
    return False


@is_series.register
def _(ser: PdSeries) -> bool:
    return True


@is_series.register
def _(ser: PlSeries) -> bool:
    return True


@is_series.register
def _(ser: PyArrowArray) -> bool:
    return True


@is_series.register
def _(ser: PyArrowChunkedArray) -> bool:
    return True


# mutate ----


@singledispatch
def eval_transform(df: DataFrameLike, expr: Any) -> list[Any]:
    raise NotImplementedError(f"Unsupported type: {type(df)}")  # pragma: no cover


@eval_transform.register
def _(df: PdDataFrame, expr: Callable[[PdDataFrame], PdSeries]) -> list[Any]:
    res = expr(df)

    if not isinstance(res, PdSeries):
        raise ValueError(f"Result must be a pandas Series. Received {type(res)}")
    elif not len(res) == len(df):
        raise ValueError(
            f"Result must be same length as input data. Observed different lengths."
            f"\n\nInput data: {len(df)}.\nResult: {len(res)}."
        )

    return res.to_list()


@eval_transform.register
def _(df: PlDataFrame, expr: PlExpr | Callable[[PlDataFrame], PlSeries | PlExpr]) -> list[Any]:
    if not isinstance(expr, PlExpr):
        # a callable takes the DataFrame and returns a Series (or an expression to evaluate)
        expr = expr(df)

    if isinstance(expr, PlSeries):
        res = expr
    else:
        df_res = df.select(expr)

        if len(df_res.columns) > 1:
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
    df: PyArrowTable, expr: Callable[[PyArrowTable], PyArrowArray | PyArrowChunkedArray]
) -> list[Any]:
    res = expr(df)

    if not isinstance(res, (PyArrowArray, PyArrowChunkedArray)):
        raise ValueError(f"Result must be an Arrow Array or ChunkedArray. Received {type(res)}")
    elif not len(res) == len(df):
        raise ValueError(
            f"Result must be same length as input data. Observed different lengths."
            f"\n\nInput data: {df.num_rows}.\nResult: {len(res)}."
        )

    return res.to_pylist()


@singledispatch
def is_na(df: DataFrameLike, x: Any) -> bool:
    from math import isnan

    # Covers pandas-like frames with no registration (e.g. modin) without importing pandas
    return (
        x is None
        or (isinstance(x, float) and isnan(x))
        or type(x).__name__ in ("NAType", "NaTType")
    )


@is_na.register
def _(df: PdDataFrame, x: Any) -> bool:
    import pandas as pd

    # `pd.isna()` checks each element of an array-like cell (e.g., a NumPy array in an object
    # column) and returns an array; such a cell holds a value, so it isn't missing
    result = pd.isna(x)
    return result if isinstance(result, bool) else False


@is_na.register(Agnostic)
@is_na.register
def _(df: PlDataFrame, x: Any) -> bool:
    from math import isnan

    return x is None or isinstance(x, PlNull) or (isinstance(x, float) and isnan(x))


@is_na.register
def _(df: PyArrowTable, x: Any) -> bool:
    from math import isnan

    # Cells leave a pyarrow table as Python values (`as_py()`), where a null is None
    return x is None or (isinstance(x, float) and isnan(x))


@singledispatch
def validate_frame(df: DataFrameLike) -> DataFrameLike:
    """Raises an error if a DataFrame is not supported by Great Tables.

    Note that this is only relevant for pandas, which allows duplicate names
    on DataFrames, and multi-index columns (and probably other things).
    """
    from narwhals.exceptions import DuplicateError

    try:
        _to_nw(df)
    except DuplicateError as err:
        raise ValueError("Column names must be unique.") from err
    except NotImplementedError:
        raise NotImplementedError(f"Unsupported type: {type(df)}") from None
    return df


@validate_frame.register
def _(df: NwDataFrame) -> NoReturn:
    # shortcut: GT can't render Narwhals frames yet, remove once every generic has a Narwhals
    # registration
    raise NotImplementedError(f"Unsupported type: {type(df)}")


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
    dupes = df.columns[df.columns.duplicated()]
    if len(dupes):
        raise ValueError(
            f"Column names must be unique. Detected duplicate columns:\n\n {list(dupes)}"
        )

    non_str_cols = [(ii, el) for ii, el in enumerate(df.columns) if not isinstance(el, str)]

    if non_str_cols:
        _col_msg = "\n".join(f"  * Position {ii}: {col}" for ii, col in non_str_cols[:3])
        warnings.warn(
            "pandas DataFrame contains non-string column names. Coercing to strings. "
            "Here are the first few non-string columns:\n\n"
            f"{_col_msg}",
            category=UserWarning,
        )
        new_df = df.copy()
        new_df.columns = [str(el) for el in df.columns]
        return new_df

    return df


@validate_frame.register
def _(df: PlDataFrame) -> PlDataFrame:
    return df


@validate_frame.register
def _(df: PyArrowTable) -> PyArrowTable:
    if len(set(df.column_names)) != len(df.column_names):
        raise ValueError("Column names must be unique.")

    return df


# to_frame ----


def _is_same_value(given: Any, stored: Any) -> bool:
    """Whether `stored`, read back from a column, is the value `given` that was put into it."""

    if given is None and stored is not None:
        # pandas stores a missing value as NaN, NaT or NA
        return type(stored).__name__ == "NAType" or bool(stored != stored)

    if given is None or stored is None:
        return given is stored

    # A number may be stored as another number type (e.g., an int in a float column) if its value
    # is unchanged, but not as a bool or the other way around (`True` is shown as text by
    # formatters like `fmt_markdown()`)
    number_types = (numbers.Real, Decimal)

    if isinstance(given, number_types) and isinstance(stored, number_types):
        if isinstance(given, bool) != isinstance(stored, bool):
            return False

        # NaN isn't equal to itself
        if given != given:
            return stored != stored

        return given == stored

    # Any other value may only be stored as a subclass or a base class of its type (e.g., a pandas
    # `Timestamp` for a `datetime`)
    if not (isinstance(stored, type(given)) or isinstance(given, type(stored))):
        return False

    try:
        if not bool(given == stored):
            return False

        # Aware datetimes are equal when they're the same instant, so their UTC offsets are
        # compared too (e.g., a datetime at -05:00 that was converted to UTC)
        if isinstance(given, (datetime, time)):
            return given.utcoffset() == stored.utcoffset()

        return True
    except (TypeError, ValueError):
        # e.g., NumPy arrays, which compare element-wise
        return False


def _is_same_values(given: list[Any], stored: list[Any]) -> bool:
    """Whether a column kept every value of the list it was made from."""

    return len(given) == len(stored) and all(map(_is_same_value, given, stored))


def frame_from_dict(data: dict[str, list[Any]]) -> DataFrameLike:
    """Make a DataFrame from columns of values, with the first library installed: polars, pandas,
    then pyarrow."""

    with suppress(ImportError):
        import polars as pl

        return pl.DataFrame(data)

    with suppress(ImportError):
        import pandas as pd

        return pd.DataFrame(data)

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


@singledispatch
def to_frame(ser: list[Any] | SeriesLike, name: str | None = None) -> DataFrameLike:
    if not isinstance(ser, list):
        raise NotImplementedError(f"Unsupported type: {type(ser)}")  # pragma: no cover

    if not name:
        raise ValueError("name must be specified, when converting a list to a DataFrame.")

    # Try available DataFrame libraries: prefer polars, then pandas. The column type they infer can
    # change values (e.g., polars converts fixed UTC offsets to UTC, and makes integers too big for
    # any integer type null), so when it does, the values are kept as they are in an object column
    try:
        import polars as pl

        try:
            df = pl.DataFrame({name: ser}, strict=False)
        except (pl.exceptions.PolarsError, TypeError, ValueError, OverflowError):
            # e.g., datetimes in different time zones
            df = None

        if df is None or not _is_same_values(ser, df[name].to_list()):
            df = pl.DataFrame({name: pl.Series(ser, dtype=pl.Object)})

        return df
    except ImportError:  # pragma: no cover
        pass

    try:
        import pandas as pd

        df = pd.DataFrame({name: ser})

        if not _is_same_values(ser, df[name].tolist()):
            df = pd.DataFrame({name: pd.Series(ser, dtype=object)})

        return df
    except ImportError:  # pragma: no cover
        pass

    raise ImportError(  # pragma: no cover
        "Passing a plain list of values requires either polars or pandas to be installed. "
        "You can also pass a polars Series or pandas Series directly."
    )


@to_frame.register
def _(ser: PdSeries, name: str | None = None) -> PdDataFrame:
    return ser.to_frame(name)


@to_frame.register
def _(ser: PlSeries, name: str | None = None) -> PlDataFrame:
    return ser.to_frame(name)


@to_frame.register
def _(ser: PyArrowArray, name: str | None = None) -> PyArrowTable:
    import pyarrow as pa

    return pa.table({name: ser})


@to_frame.register
def _(ser: PyArrowChunkedArray, name: str | None = None) -> PyArrowTable:
    import pyarrow as pa

    return pa.table({name: ser})


# eval_aggregate ----


@singledispatch
def eval_aggregate(df, expr) -> dict[str, Any]:
    """Evaluate an expression against data and return a single row as a dictionary.

    This is designed for aggregation operations that produce summary statistics.
    The result should be a single row with values for each column.

    Parameters
    ----------
    df
        The input data (DataFrame)
    expr
        The expression to evaluate (Polars expression or callable)

    Returns
    -------
    dict[str, Any]
        A dictionary mapping column names to their aggregated values
    """
    raise NotImplementedError(
        f"eval_aggregate not implemented for type: {type(df)}"
    )  # pragma: no cover


@eval_aggregate.register
def _(df: PdDataFrame, expr: Callable[[PdDataFrame], PdSeries]) -> dict[str, Any]:
    res = expr(df)

    if not isinstance(res, PdSeries):
        raise ValueError(f"Result must be a pandas Series. Received {type(res)}")

    return res.to_dict()


@eval_aggregate.register
def _(df: PlDataFrame, expr: PlExpr) -> dict[str, Any]:
    res = df.select(expr)

    if len(res) != 1:
        raise ValueError(
            f"Expression must produce exactly 1 row (aggregation). Got {len(res)} rows."
        )

    return res.to_dicts()[0]


@eval_aggregate.register
def _(df: PyArrowTable, expr: Callable[[PyArrowTable], PyArrowTable]) -> dict[str, Any]:
    res = expr(df)

    if not isinstance(res, PyArrowTable):
        raise ValueError(f"Result must be a PyArrow Table. Received {type(res)}")

    if res.num_rows != 1:
        raise ValueError(
            f"Expression must produce exactly 1 row (aggregation). Got {res.num_rows} rows."
        )

    return {col: res.column(col)[0].as_py() for col in res.column_names}


@singledispatch
def get_rows(ser: SeriesLike, indexes: list[int]) -> SeriesLike:
    """Returns values of the series at `indexes` position.`"""
    raise NotImplementedError(f"Unsupported type: {type(ser)}")  # pragma: no cover


@get_rows.register
def _(ser: PdSeries, indexes: list[int]) -> PdSeries:
    return ser.iloc[indexes]


@get_rows.register
def _(ser: PlSeries, indexes: list[int]) -> PlSeries:
    return ser[indexes]


@get_rows.register(PyArrowArray)
@get_rows.register(PyArrowChunkedArray)
def _(ser: Any, indexes: list[int]) -> PyArrowArray | PyArrowChunkedArray:
    import pyarrow as pa

    if _is_arrow_string_view(ser.type):
        # (PyArrow has no `take` for a string_view)
        ser = ser.cast(pa.large_string())
    return ser.take(pa.array(indexes, type=pa.int64()))
