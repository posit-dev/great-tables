"""Column classification for auto-alignment."""

from __future__ import annotations

import re
from datetime import date, timedelta
from functools import singledispatch
from numbers import Real
from typing import TYPE_CHECKING, Any, Literal

from ._tbl_data import NwDataFrame, _is_arrow_string_view, _to_nw, is_na

if TYPE_CHECKING:
    import narwhals.stable.v2 as nw

    from ._tbl_data import DataFrameLike

AlignmentClass = Literal["numeric", "string", "other"]

ALIGNMENT_MAP: dict[AlignmentClass, Literal["right", "left", "center"]] = {
    "numeric": "right",
    "string": "left",
    "other": "center",
}

# Dates, times and formatted numbers. The ` -/` range admits every character from space to `/`
NUMBER_LIKE_PATTERN = re.compile(r"^[0-9 -/:\\.]*$")


def number_like_expr(name: str) -> nw.Expr:
    """True when the column holds a value and every string in it looks like a number."""
    import narwhals.stable.v2 as nw

    # pyarrow has no regex kernels for `string_view`
    texts = nw.col(name).cast(nw.String())
    matches = texts.str.contains(NUMBER_LIKE_PATTERN.pattern).fill_null(True).all()
    return (nw.col(name).null_count() < nw.len()) & matches


def number_like_columns(data: DataFrameLike, columns: list[str]) -> list[str]:
    """The columns, of `columns`, that hold at least one string and whose strings all look like
    numbers."""
    import narwhals.stable.v2 as nw

    frame = _to_nw(data)
    if frame.implementation.is_pandas_like():
        # pandas object columns mix strings with other values, and pandas has no string_view kernels
        return [
            col for col in columns if _strings_look_like_numbers(frame.get_column(col).to_list())
        ]
    schema = frame.schema
    texts = [col for col in columns if schema[col] == nw.String]
    if not texts:
        return []
    # `row()` gives pyarrow scalars, and older pyarrow reads every scalar as truthy
    found = frame.select(number_like_expr(col).alias(col) for col in texts).rows()[0]
    return [col for col, is_number_like in zip(texts, found) if is_number_like]


def _strings_look_like_numbers(values: list[Any]) -> bool:
    strings = [val for val in values if isinstance(val, str)]
    # `fullmatch`, as Python's `$` also matches before a trailing newline
    return bool(strings) and all(NUMBER_LIKE_PATTERN.fullmatch(val) for val in strings)


def _classify_object_values(data: DataFrameLike, values: list[Any]) -> AlignmentClass:
    present = [v for v in values if not is_na(data, v)]
    # An object column without strings is classified by what it holds, as the typed columns of
    # the other backends are: dates, durations and numbers are numeric, anything else (booleans
    # with a missing value, times, decimals, lists, only missing values) is "other"
    if any(isinstance(v, str) for v in present):
        return "string"
    if present and all(isinstance(v, (date, timedelta)) for v in present):
        return "numeric"
    if present and all(isinstance(v, Real) and not isinstance(v, bool) for v in present):
        return "numeric"
    return "other"


@singledispatch
def classify_dtype_for_alignment(data: DataFrameLike, column: str) -> AlignmentClass:
    """Classify a column by its dtype: "numeric" (right), "string" (left) or "other" (center)."""
    return classify_dtype_for_alignment(_to_nw(data), column)


@classify_dtype_for_alignment.register(NwDataFrame)
def _(data: NwDataFrame, column: str) -> AlignmentClass:
    import narwhals.stable.v2 as nw

    values = data.get_column(column)
    dtype = values.dtype
    # narwhals reads a pandas object column of only missing values as String; the native frame lets
    # `is_na()` know pandas' missing values
    if data.implementation.is_pandas_like() and values.to_native().dtype == object:
        return _classify_object_values(data.to_native(), values.to_list())
    # polars Object columns aren't classified by value
    if isinstance(dtype, (nw.String, nw.Object)):
        return "string"
    if isinstance(dtype, (nw.Date, nw.Datetime, nw.Duration)) or (
        dtype.is_numeric() and not isinstance(dtype, nw.Decimal)
    ):
        return "numeric"
    if isinstance(dtype, nw.Unknown):
        return _classify_unknown(values.to_native())
    return "other"


def _classify_unknown(native: Any) -> AlignmentClass:
    # narwhals reads date64 as Unknown, and before 2.23 also float16 and pandas' string_view
    arrow_type = getattr(native, "type", None) or getattr(native.dtype, "pyarrow_dtype", None)
    if arrow_type is None:
        return "numeric" if str(native.dtype) == "float16" else "other"
    import pyarrow as pa

    if pa.types.is_date64(arrow_type) or pa.types.is_floating(arrow_type):
        return "numeric"
    return "string" if _is_arrow_string_view(arrow_type) else "other"
