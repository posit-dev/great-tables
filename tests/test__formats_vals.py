import builtins
import datetime as dt
import math

import narwhals.stable.v2 as nw
import pandas as pd
import polars as pl
import pytest
from great_tables import GT, vals
from great_tables._formats_vals import _VALS_CONTEXT, _frameless
from great_tables.gt import _get_column_of_values


@pytest.mark.parametrize("src", [1, [1], (1,), pd.Series([1]), pl.Series([1])])
def test_frameless_values(src):
    _, values = _frameless(src)

    assert values == [1]


NUMBERS = [1234.5, -0.5, 0.0, None, math.nan]
MIXED = [1234.5, "a & <b>", True, None]

CASES = [
    ("fmt_number", {}, NUMBERS),
    ("fmt_number", {"decimals": 1, "compact": True, "locale": "de"}, NUMBERS),
    ("fmt_number", {}, MIXED),
    ("fmt_integer", {"locale": "fr"}, NUMBERS),
    ("fmt_integer", {}, MIXED),
    ("fmt_scientific", {}, NUMBERS),
    ("fmt_engineering", {}, NUMBERS),
    ("fmt_number_si", {"unit": "g"}, NUMBERS),
    ("fmt_percent", {"placement": "left"}, NUMBERS),
    ("fmt_partsper", {"to_units": "ppm"}, NUMBERS),
    ("fmt_currency", {"currency": "EUR", "locale": "de"}, NUMBERS),
    ("fmt_currency", {"accounting": True}, MIXED),
    ("fmt_roman", {}, [1, 14, 2024, None]),
    ("fmt_fraction", {"layout": "diagonal"}, NUMBERS),
    ("fmt_index", {}, [1, 27, None]),
    ("fmt_bytes", {"standard": "binary"}, [2048, 0, None]),
    ("fmt_duration", {"input_units": "seconds"}, [3661.0, -90.5, None, math.nan]),
    ("fmt_chem", {}, ["H2O", "CO2 + H2O", None]),
    ("fmt_chem", {}, MIXED),
    ("fmt_url", {"as_button": True}, ["https://x.com", "[label](https://y.org)", None]),
    ("fmt_email", {}, ["a@b.com", None]),
    ("fmt_markdown", {}, ["*em* & <b>", None]),
    ("fmt_image", {}, ["https://x.com/a.svg", None]),
    ("fmt_date", {"date_style": "day_m_year", "locale": "fr"}, [dt.date(2024, 3, 5), None]),
    ("fmt_date", {}, [dt.date(2024, 3, 5), 5, True, None]),
    ("fmt_time", {}, [dt.time(14, 30, 5), None]),
    ("fmt_datetime", {}, [dt.datetime(2024, 3, 5, 14, 30), None]),
]


def _is_typed(values):
    return len({type(v) for v in values if v is not None and v is not math.nan}) == 1


def _as_list(values):
    return list(values), _as_polars(values)[1]


def _as_polars(values):
    dtype = None if _is_typed(values) else pl.Object
    ser = pl.Series("x", values, dtype=dtype)
    return ser, ser.to_frame()


def _as_pandas(values):
    dtype = None if _is_typed(values) else object
    ser = pd.Series(values, dtype=dtype)
    return ser, ser.to_frame("x")


def _as_narwhals(container):
    def as_narwhals(values):
        ser, frame = container(values)
        return nw.from_native(ser, series_only=True), frame

    return as_narwhals


@pytest.mark.filterwarnings("ignore:fmt_image\\(\\) is not currently implemented")
@pytest.mark.parametrize("context", ["html", "latex"])
@pytest.mark.parametrize(
    "container",
    [_as_list, _as_polars, _as_pandas, _as_narwhals(_as_polars), _as_narwhals(_as_pandas)],
)
@pytest.mark.parametrize("name, kwargs, values", CASES)
def test_vals_match_table_cells(name, kwargs, values, container, context):
    # A `vals.fmt_*()` function gives the values as the `GT.fmt_*()` method of its name formats
    # them in a table's cells, missing and unformattable values included
    x, frame = container(values)
    gt = getattr(GT(frame), name)(columns="x", **kwargs)

    token = _VALS_CONTEXT.set(context)
    try:
        res = getattr(vals, name)(x, **kwargs)
    finally:
        _VALS_CONTEXT.reset(token)

    assert res == _get_column_of_values(gt, column_name="x", context=context)


def test_vals_pandas_missing_values_in_list():
    # A list has no frame to tell its missing values, but pandas' `NaT` and `NA` are missing
    # wherever they come from (`NaT` was formatted, and its NaN year raised in babel)
    x = [pd.Timestamp("2024-03-05 14:30"), pd.NaT]

    assert vals.fmt_date(x) == ["2024-03-05", "NaT"]
    assert vals.fmt_time(x) == ["14:30:00", "NaT"]
    assert vals.fmt_datetime(x) == ["2024-03-05 14:30:00", "NaT"]
    assert vals.fmt_number([1.5, pd.NA]) == ["1.50", "<NA>"]


@pytest.fixture
def no_frame_imports(monkeypatch: pytest.MonkeyPatch):
    """Make imports of polars and pandas fail (already-imported backend types stay available)."""
    real_import = builtins.__import__

    def fake_import(name, *args, **kwargs):
        if name in ("polars", "pandas"):
            raise ImportError(name)
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", fake_import)


@pytest.mark.usefixtures("no_frame_imports")
def test_vals_without_dataframe_library():
    assert vals.fmt_number([1234.5, None]) == ["1,234.50", "None"]
    assert vals.fmt_currency(3.5) == ["$3.50"]
    assert vals.fmt_date("2024-03-05", date_style="month_day_year") == ["March 5, 2024"]
