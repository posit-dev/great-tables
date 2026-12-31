import base64
import numpy as np
import pandas as pd
import polars as pl
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from zoneinfo import ZoneInfo
from importlib.resources import files

import pytest
from great_tables import vals


@pytest.fixture
def img_paths():
    return files("great_tables") / "data/metro_images"


def test_locate_val_fmt_image(img_paths: Path):
    imgs = vals.fmt_image("1", path=img_paths, file_pattern="metro_{}.svg")
    with open(img_paths / "metro_1.svg", "rb") as f:
        encoded = base64.b64encode(f.read()).decode()

    assert encoded in imgs[0]


def test_val_fmt_image_single(img_paths: Path):
    imgs = vals.fmt_image("1", path=img_paths, file_pattern="metro_{}.svg")
    assert 'img src="data:image/svg+xml;base64' in imgs[0]


def test_val_fmt_image_multiple(img_paths: Path):
    img1, img2 = vals.fmt_image(["1", "2"], path=img_paths, file_pattern="metro_{}.svg")

    assert 'img src="data:image/svg+xml;base64' in img1
    assert 'img src="data:image/svg+xml;base64' in img2


@pytest.mark.parametrize("arg", ["height", "width"])
def test_val_fmt_image_size_number(arg: str):
    url = "https://example.com/a.png"
    res = vals.fmt_image(url, **{arg: 30})

    assert f'style="{arg}: 30px;vertical-align: middle;"' in res[0]
    assert res == vals.fmt_image(url, **{arg: "30px"})


def test_val_fmt_engineering_single():
    result = vals.fmt_engineering(1234.5, decimals=2)
    assert result == ["1.23&nbsp;×&nbsp;10<sup style='font-size: 65%;'>3</sup>"]


def test_val_fmt_engineering_multiple():
    result = vals.fmt_engineering([1234.5, 0.000123, 1e6], decimals=2)
    assert result == [
        "1.23&nbsp;×&nbsp;10<sup style='font-size: 65%;'>3</sup>",
        "123.00&nbsp;×&nbsp;10<sup style='font-size: 65%;'>−6</sup>",
        "1.00&nbsp;×&nbsp;10<sup style='font-size: 65%;'>6</sup>",
    ]


def test_val_fmt_to_expression():
    expr = vals.fmt_integer(pl.col("x"))
    assert isinstance(expr, pl.Expr)

    res = pl.DataFrame({"x": [1.23]}).select(expr)
    assert res[0, "x"] == "1"


def test_val_fmt_expression_makes_one_formatter(monkeypatch: pytest.MonkeyPatch):
    from great_tables import _formats_vals

    make_formatter = _formats_vals._fmt_number_formatter
    n_made = 0

    def count_made(*args, **kwargs):
        nonlocal n_made
        n_made += 1
        return make_formatter(*args, **kwargs)

    monkeypatch.setattr(_formats_vals, "_fmt_number_formatter", count_made)

    df = pl.DataFrame({"x": [1234.5, None, -2.0, 0.25]})
    res = df.select(vals.fmt_number(pl.col("x"), locale="de"))

    assert res["x"].to_list() == ["1.234,50", None, "−2,00", "0,25"]
    assert n_made == 1


def test_val_fmt_number():
    assert vals.fmt_number(1234.567, decimals=3) == ["1,234.567"]
    assert vals.fmt_number([0, 1000000], decimals=0) == ["0", "1,000,000"]


@pytest.mark.parametrize(
    "x",
    [
        np.array([1.5, 1000.0]),
        pd.Index([1.5, 1000.0]),
        pd.array([1.5, 1000.0], dtype="Float64"),
    ],
)
def test_val_fmt_number_array(x):
    assert vals.fmt_number(x) == ["1.50", "1,000.00"]


def test_val_fmt_array_of_dates_and_durations():
    # Nanoseconds, as Pandas has them, come out of a NumPy array's `tolist()` as integers
    dates = np.array(["2024-01-15", "NaT"], dtype="datetime64[ns]")
    durations = np.array([90_000_000_000], dtype="timedelta64[ns]")

    assert vals.fmt_date(dates) == ["2024-01-15", "None"]
    assert vals.fmt_duration(durations) == ["1m 30s"]


def test_val_fmt_integer():
    assert vals.fmt_integer(42) == ["42"]
    assert vals.fmt_integer([0, -5, 1000]) == ["0", "−5", "1,000"]


@pytest.mark.usefixtures("no_polars_import")
def test_val_fmt_integer_without_polars():
    assert vals.fmt_integer([2.4, None]) == ["2", "None"]


def test_val_fmt_scientific():
    result = vals.fmt_scientific(12345.678, decimals=3)
    assert len(result) == 1
    assert "×" in result[0]


def test_val_fmt_percent():
    assert vals.fmt_percent(0.25) == ["25.00%"]
    assert vals.fmt_percent([0.1, 0.5], decimals=0) == ["10%", "50%"]


def test_val_fmt_partsper():
    result = vals.fmt_partsper(0.001, to_units="per-mille")
    assert len(result) == 1


def test_val_fmt_currency():
    result = vals.fmt_currency(9.99, currency="USD")
    assert "$" in result[0]
    assert "9.99" in result[0]


def test_val_fmt_roman():
    assert vals.fmt_roman(4) == ["IV"]
    assert vals.fmt_roman([1, 10, 50]) == ["I", "X", "L"]


def test_val_fmt_bytes():
    result = vals.fmt_bytes(1024)
    assert len(result) == 1
    assert "B" in result[0]


def test_val_fmt_duration():
    result = vals.fmt_duration(3661, input_units="seconds")
    assert len(result) == 1


def test_val_fmt_date():
    result = vals.fmt_date("2023-06-15")
    assert result == ["2023-06-15"]


def test_val_fmt_time():
    result = vals.fmt_time("14:30:00")
    assert result == ["14:30:00"]


def test_val_fmt_number_big_int():
    # polars made integers too big for any integer type null (BUGS.md #96)
    assert vals.fmt_number(10**40, decimals=0) == [
        "10,000,000,000,000,000,000,000,000,000,000,000,000,000"
    ]
    assert vals.fmt_number([1, 10**40], decimals=0) == [
        "1",
        "10,000,000,000,000,000,000,000,000,000,000,000,000,000",
    ]


def test_val_fmt_markdown_bool_and_int():
    # polars made `True` the integer 1
    assert vals.fmt_markdown([True, 2]) == ["True", "2"]


def test_val_fmt_datetime_fixed_offset():
    # polars converted a fixed UTC offset to UTC, which moved the date to the next day
    x = datetime(2000, 2, 29, 23, 30, tzinfo=timezone(timedelta(hours=-5)))

    assert vals.fmt_date(x) == ["2000-02-29"]
    assert vals.fmt_time(x) == ["23:30:00"]
    assert vals.fmt_datetime(x) == ["2000-02-29 23:30:00"]
    assert vals.fmt_datetime(x, format_str="HH:mm xxx") == ["23:30 -05:00"]


def test_val_fmt_datetime_mixed_zones():
    # polars raised for datetimes in different time zones, or naive and aware ones
    x = [
        datetime(2000, 2, 29, 23, 30, tzinfo=ZoneInfo("America/New_York")),
        datetime(2000, 2, 29, 23, 30, tzinfo=ZoneInfo("Asia/Tokyo")),
    ]

    assert vals.fmt_datetime(x, format_str="HH:mm zzzz") == [
        "23:30 Eastern Standard Time",
        "23:30 Japan Standard Time",
    ]

    x = [datetime(2000, 2, 29, 23, 30), datetime(2000, 2, 29, 23, 30, tzinfo=timezone.utc)]

    assert vals.fmt_datetime(x, format_str="yyyy-MM-dd HH:mm") == [
        "2000-02-29 23:30",
        "2000-02-29 23:30",
    ]


def test_val_fmt_markdown():
    result = vals.fmt_markdown("**bold**")
    assert result == ["<strong>bold</strong>"]


def test_val_fmt_fraction():
    assert vals.fmt_fraction([0.5, 1.25, 3.75]) == ["1/2", "1 1/4", "3 3/4"]
    assert vals.fmt_fraction(0.5) == ["1/2"]
    assert vals.fmt_fraction([0.5], accuracy=4, simplify=False) == ["2/4"]
    assert vals.fmt_fraction([0.333], accuracy="high") == ["332/997"]


def test_val_fmt_chem():
    result = vals.fmt_chem(["H2O", "CO2"])

    assert "<sub" in result[0]
    assert "<sub" in result[1]

    result2 = vals.fmt_chem("CH4")

    assert "<sub" in result2[0] and "CH" in result2[0]

    result3 = vals.fmt_chem(["H+", "OH-"])

    assert "<sup" in result3[0]
    assert "<sup" in result3[1]


def test_val_fmt_index():
    result = vals.fmt_index([1, 2, 3])
    assert result == ["A", "B", "C"]

    result2 = vals.fmt_index(1)
    assert result2 == ["A"]

    result3 = vals.fmt_index([1, 2, 3], case="lower")
    assert result3 == ["a", "b", "c"]

    result4 = vals.fmt_index([27, 28], index_algo="excel")
    assert result4 == ["AA", "AB"]


def test_val_fmt_url():
    result = vals.fmt_url(["https://example.com", "https://google.com"])

    assert 'href="https://example.com"' in result[0]
    assert 'href="https://google.com"' in result[1]

    result2 = vals.fmt_url("https://example.com", label="Click")

    assert ">Click</a>" in result2[0]

    result3 = vals.fmt_url(["https://x.com"], as_button=True)

    assert "background-color" in result3[0]


def test_val_fmt_email():
    result = vals.fmt_email(["user@example.com"])

    assert 'href="mailto:user@example.com"' in result[0]

    result2 = vals.fmt_email("test@test.com", display_name="Test")

    assert ">Test</a>" in result2[0]

    result3 = vals.fmt_email(["a@b.com"], as_button=True)

    assert "background-color" in result3[0]


def test_val_fmt_number_si():
    result = vals.fmt_number_si(1500)

    assert "k" in result[0] or "1" in result[0]


@pytest.mark.parametrize(
    "min_sep_threshold,expected",
    [
        (1, ["999", "1,000", "9,999", "10,000", "99,999", "100,000"]),
        (2, ["999", "1000", "9999", "10,000", "99,999", "100,000"]),
        (3, ["999", "1000", "9999", "10000", "99999", "100,000"]),
    ],
)
def test_val_fmt_number_min_sep_threshold(min_sep_threshold, expected):
    x = [999, 1000, 9999, 10000, 99999, 100000]

    assert vals.fmt_number(x, decimals=0, min_sep_threshold=min_sep_threshold) == expected


def test_val_fmt_min_sep_threshold():
    assert vals.fmt_integer([999, 1000, 10000], min_sep_threshold=2) == ["999", "1000", "10,000"]
    assert vals.fmt_percent([9.99, 100.00], decimals=0, min_sep_threshold=2) == ["999%", "10,000%"]
    assert vals.fmt_currency([1000, 10000], currency="USD", min_sep_threshold=2) == [
        "$1000.00",
        "$10,000.00",
    ]
    assert vals.fmt_bytes([100, 950], decimals=0, min_sep_threshold=2) == ["100 B", "950 B"]


def test_val_fmt_min_sep_threshold_from_locale():
    assert vals.fmt_number([1836, 10000], decimals=0, locale="et") == ["1836", "10 000"]
    assert vals.fmt_integer([1836, 10000], locale="pl") == ["1836", "10 000"]


@pytest.mark.parametrize(
    "fmt_name,fmt_kwargs",
    [
        ("fmt_number", {}),
        ("fmt_integer", {}),
        ("fmt_percent", {}),
        ("fmt_partsper", {}),
        ("fmt_currency", {}),
        ("fmt_scientific", {}),
        ("fmt_engineering", {}),
        ("fmt_number_si", {}),
        ("fmt_bytes", {}),
        ("fmt_fraction", {}),
        ("fmt_roman", {}),
        ("fmt_index", {}),
        ("fmt_duration", {"input_units": "seconds"}),
    ],
)
def test_vals_fmt_decimal_nan(fmt_name: str, fmt_kwargs: dict[str, str]):
    # A `Decimal` NaN is missing, as a float NaN is, so it's shown as one rather than formatted,
    # also when it's negative or signaling
    fmt = getattr(vals, fmt_name)
    nans = [Decimal("NaN"), Decimal("-NaN"), Decimal("sNaN")]

    assert fmt([float("nan")], **fmt_kwargs) == ["NaN"]
    assert fmt(nans, **fmt_kwargs) == ["NaN", "NaN", "NaN"]
