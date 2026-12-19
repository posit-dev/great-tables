from __future__ import annotations

import builtins
from importlib.util import find_spec
from typing import Any

import pytest

from great_tables._tbl_data import DataFrameLike, SeriesLike
from tests.utils import DataFrameConstructor, DataLike, SeriesConstructor


@pytest.fixture
def no_polars_import(monkeypatch: pytest.MonkeyPatch):
    """Make imports of polars fail while keeping already-imported backend types available."""
    real_import = builtins.__import__

    def fake_import(name, *args, **kwargs):
        if name == "polars":
            raise ImportError(name)
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", fake_import)


def pandas_constructor(obj: DataLike) -> DataFrameLike:
    import pandas as pd

    return pd.DataFrame(obj)  # type: ignore[no-any-return]


def pandas_nullable_constructor(obj: DataLike) -> DataFrameLike:
    import pandas as pd

    return pd.DataFrame(obj).convert_dtypes(dtype_backend="numpy_nullable")  # type: ignore[no-any-return]


def pandas_pyarrow_constructor(obj: DataLike) -> DataFrameLike:
    import pandas as pd

    return pd.DataFrame(obj).convert_dtypes(dtype_backend="pyarrow")  # type: ignore[no-any-return]


def polars_constructor(obj: DataLike) -> DataFrameLike:
    import polars as pl

    return pl.DataFrame(obj)


def pyarrow_table_constructor(obj: DataLike) -> DataFrameLike:
    import pyarrow as pa

    return pa.table(obj)  # type: ignore[no-any-return]


def narwhals_pandas_constructor(obj: DataLike) -> DataFrameLike:
    import narwhals.stable.v2 as nw

    return nw.from_native(pandas_constructor(obj), eager_only=True)


def narwhals_polars_constructor(obj: DataLike) -> DataFrameLike:
    import narwhals.stable.v2 as nw

    return nw.from_native(polars_constructor(obj), eager_only=True)


def narwhals_pyarrow_constructor(obj: DataLike) -> DataFrameLike:
    import narwhals.stable.v2 as nw

    return nw.from_native(pyarrow_table_constructor(obj), eager_only=True)


def pandas_series_constructor(obj: list[Any]) -> SeriesLike:
    import pandas as pd

    return pd.Series(obj)


def pandas_nullable_series_constructor(obj: list[Any]) -> SeriesLike:
    import pandas as pd

    return pd.Series(obj).convert_dtypes(dtype_backend="numpy_nullable")


def pandas_pyarrow_series_constructor(obj: list[Any]) -> SeriesLike:
    import pandas as pd

    return pd.Series(obj).convert_dtypes(dtype_backend="pyarrow")


def polars_series_constructor(obj: list[Any]) -> SeriesLike:
    import polars as pl

    return pl.Series(obj)


def pyarrow_array_constructor(obj: list[Any]) -> SeriesLike:
    import pyarrow as pa

    return pa.array(obj)


def pyarrow_chunked_array_constructor(obj: list[Any]) -> SeriesLike:
    import pyarrow as pa

    return pa.chunked_array([obj])


def narwhals_pandas_series_constructor(obj: list[Any]) -> SeriesLike:
    import narwhals.stable.v2 as nw

    return nw.from_native(pandas_series_constructor(obj), series_only=True)


def narwhals_polars_series_constructor(obj: list[Any]) -> SeriesLike:
    import narwhals.stable.v2 as nw

    return nw.from_native(polars_series_constructor(obj), series_only=True)


def narwhals_pyarrow_series_constructor(obj: list[Any]) -> SeriesLike:
    import narwhals.stable.v2 as nw

    return nw.from_native(pyarrow_chunked_array_constructor(obj), series_only=True)


frame_constructors: list[DataFrameConstructor] = []
series_constructors: list[SeriesConstructor] = []
# Only the contract tests of generics with a Narwhals registration use these, through
# `with_narwhals_constructors` and `with_narwhals_series_constructors`
narwhals_frame_constructors: list[DataFrameConstructor] = []
narwhals_series_constructors: list[SeriesConstructor] = []

is_pandas_installed = find_spec("pandas") is not None
is_polars_installed = find_spec("polars") is not None
is_pyarrow_installed = find_spec("pyarrow") is not None

if is_pandas_installed:
    import pandas as pd

    frame_constructors.append(pandas_constructor)
    series_constructors.append(pandas_series_constructor)
    frame_constructors.append(pandas_nullable_constructor)
    series_constructors.append(pandas_nullable_series_constructor)
    narwhals_frame_constructors.append(narwhals_pandas_constructor)
    narwhals_series_constructors.append(narwhals_pandas_series_constructor)

    if is_pyarrow_installed:
        frame_constructors.append(pandas_pyarrow_constructor)
        series_constructors.append(pandas_pyarrow_series_constructor)

if is_polars_installed:
    frame_constructors.append(polars_constructor)
    series_constructors.append(polars_series_constructor)
    narwhals_frame_constructors.append(narwhals_polars_constructor)
    narwhals_series_constructors.append(narwhals_polars_series_constructor)

if is_pyarrow_installed:
    frame_constructors.append(pyarrow_table_constructor)
    series_constructors.append(pyarrow_array_constructor)
    series_constructors.append(pyarrow_chunked_array_constructor)
    narwhals_frame_constructors.append(narwhals_pyarrow_constructor)
    narwhals_series_constructors.append(narwhals_pyarrow_series_constructor)

with_narwhals_constructors = pytest.mark.parametrize(
    "frame_constructor", [*frame_constructors, *narwhals_frame_constructors]
)
with_narwhals_series_constructors = pytest.mark.parametrize(
    "series_constructor", [*series_constructors, *narwhals_series_constructors]
)


@pytest.fixture(params=frame_constructors)
def frame_constructor(request: pytest.FixtureRequest) -> DataFrameConstructor:
    return request.param  # type: ignore[no-any-return]


@pytest.fixture
def all_frame_constructors() -> list[DataFrameConstructor]:
    return frame_constructors


@pytest.fixture(params=[c for c in frame_constructors if c.__name__.startswith("pandas_")])
def pandas_frame_constructor(request: pytest.FixtureRequest) -> DataFrameConstructor:
    return request.param  # type: ignore[no-any-return]


@pytest.fixture(params=series_constructors)
def series_constructor(request: pytest.FixtureRequest) -> SeriesConstructor:
    return request.param  # type: ignore[no-any-return]
