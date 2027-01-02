import html
import math
import re
from collections import UserString
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from typing import Any, Union
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import polars as pl
import pytest
import sys
from babel.dates import format_datetime
from great_tables import GT, _locale, loc, nanoplot_options, vals
from great_tables._data_color.utils import _html_color
from great_tables._formats import (
    FmtIcon,
    FmtImage,
    _apply_value_pattern,
    _check_colors,
    _expand_exponential_to_full_string,
    _format_number_n_sigfig,
    _format_number_fixed_decimals,
    _format_number_compactly,
    _get_currencies_data,
    _get_currency_exponent,
    _get_currency_str,
    _get_locale_currency_code,
    _get_locale_dec_mark,
    _get_locale_sep_mark,
    _get_next_si_prefix,
    _has_zero_value,
    _join_cldr_pattern,
    _normalize_locale,
    _decimal_exponent,
    _divide_by_power,
    _round_rhu,
    _rounds_up_to,
    _scale_value,
    _shift_decimal_point,
    _split_cldr_pattern,
    _SI_PREFIXES_DECIMAL,
    _SI_PREFIXES_ENGINEERING,
    _validate_currency,
    _validate_locale,
    _value_to_scientific_notation,
    fmt,
)
from great_tables._tbl_data import _get_cell
from great_tables.data import exibble
from great_tables.gt import _get_column_of_values
from tests.utils import (
    DataFrameConstructor,
    assert_rendered_body,
    body_cells,
    body_html,
    by_backend,
)


def assert_repr_html(snapshot, gt):
    body = gt._repr_html_()
    body = re.sub(r"^.*?<table (.*?)</table>.*$", r"\1", body, flags=re.DOTALL)

    assert snapshot == body


def strip_windows_drive(x):
    # this is a hacky approach to ensuring fmt_image path tests succeed
    # on our windows build. On linux root is just "/". On windows its a
    # drive name. Assumes our windows runner uses D:\
    return x.replace('src="D:\\', 'src="/')


def test_format_fns():
    df = pd.DataFrame({"x": [1, 2]})
    gt = GT(df)
    new_gt = fmt(gt, fns=lambda x: str(x + 1), columns=["x"])

    formats_fn = new_gt._formats[0]

    res = list(map(formats_fn.func.default, df["x"]))
    assert res == ["2", "3"]


def test_format_snap(snapshot):
    new_gt = (
        GT(exibble)
        .fmt_currency(columns="currency")
        .fmt_scientific(columns="num")
        .fmt_date(columns="date", date_style="day_month_year")
    )

    assert_rendered_body(snapshot, new_gt)


def test_format_accounting_snap(snapshot):
    df = pl.DataFrame(
        {
            "number": [-1.2, 23.6],
            "percent": [-0.0523, 0.363],
            "integer": [-23213, 2323],
            "currency": [-24334.23, 7323.253],
        }
    ).with_columns(
        number_acc=pl.col("number"),
        percent_acc=pl.col("percent"),
        integer_acc=pl.col("integer"),
        currency_acc=pl.col("currency"),
    )

    new_gt = (
        GT(df)
        .fmt_number(columns="number")
        .fmt_percent(columns="percent")
        .fmt_integer(columns="integer")
        .fmt_currency(columns="currency")
        .fmt_number(columns="number_acc", accounting=True)
        .fmt_percent(columns="percent_acc", accounting=True)
        .fmt_integer(columns="integer_acc", accounting=True)
        .fmt_currency(columns="currency_acc", accounting=True)
    )

    assert_repr_html(snapshot, new_gt)


def test_format_repr_snap(snapshot):
    new_gt = (
        GT(exibble)
        .fmt_currency(columns="currency")
        .fmt_scientific(columns="num")
        .fmt_date(columns="date", date_style="day_month_year")
    )

    assert_repr_html(snapshot, new_gt)


@pytest.mark.parametrize("expr", [[0, -1], pl.selectors.exclude("y")])
def test_format_col_selection_multi(expr: Any):
    df = pd.DataFrame({"x": [1], "y": [2], "z": [3]})

    if isinstance(expr, pl.Expr):
        gt = GT(pl.from_pandas(df))
    else:
        gt = GT(df)

    res = gt.fmt(lambda x: x, columns=expr, rows=None)
    assert len(res._formats) == 1
    assert res._formats[0].cells.cols == ["x", "z"]


@pytest.mark.parametrize("expr", [1, pl.selectors.by_name("y"), "y"])
def test_format_col_selection_single(expr: Any):
    df = pd.DataFrame({"x": [1], "y": [2], "z": [3]})

    if isinstance(expr, pl.Expr):
        gt = GT(pl.from_pandas(df))
    else:
        gt = GT(df)

    res = gt.fmt(lambda x: x, columns=expr, rows=None)
    assert len(res._formats) == 1
    assert res._formats[0].cells.cols == ["y"]


@pytest.mark.parametrize(
    "expr",
    [
        [1, 2],
        pl.col("x") > 0,
        lambda D: D["x"] > 0,
    ],
)
def test_format_row_selection(expr):
    df = pd.DataFrame({"x": [0, 1, 2]})

    if isinstance(expr, pl.Expr):
        gt = GT(pl.from_pandas(df))
    else:
        gt = GT(df)

    res = gt.fmt(lambda x: x, columns=[], rows=expr)
    assert len(res._formats) == 1
    assert res._formats[0].cells.rows == [1, 2]


@pytest.mark.parametrize(
    "scale_values,placement,incl_space,force_sign,x_out",
    [
        (
            True,
            "right",
            False,
            False,
            [
                "0.05%",
                "0.46%",
                "4.56%",
                "45.60%",
                "456.00%",
                "4,560.00%",
                "45,600.00%",
                "\u2212" + "4.68%",
                "0.00%",
            ],
        ),
        (
            False,
            "right",
            False,
            False,
            [
                "0.00%",
                "0.00%",
                "0.05%",
                "0.46%",
                "4.56%",
                "45.60%",
                "456.00%",
                "\u2212" + "0.05%",
                "0.00%",
            ],
        ),
        (
            False,
            "left",
            False,
            False,
            [
                "%0.00",
                "%0.00",
                "%0.05",
                "%0.46",
                "%4.56",
                "%45.60",
                "%456.00",
                "\u2212" + "%0.05",
                "%0.00",
            ],
        ),
        (
            False,
            "right",
            True,
            False,
            [
                "0.00 %",
                "0.00 %",
                "0.05 %",
                "0.46 %",
                "4.56 %",
                "45.60 %",
                "456.00 %",
                "\u2212" + "0.05 %",
                "0.00 %",
            ],
        ),
        (
            False,
            "left",
            True,
            False,
            [
                "% 0.00",
                "% 0.00",
                "% 0.05",
                "% 0.46",
                "% 4.56",
                "% 45.60",
                "% 456.00",
                "\u2212" + "% 0.05",
                "% 0.00",
            ],
        ),
        (
            False,
            "left",
            True,
            True,
            [
                "% 0.00",
                "% 0.00",
                "+% 0.05",
                "+% 0.46",
                "+% 4.56",
                "+% 45.60",
                "+% 456.00",
                "\u2212" + "% 0.05",
                "% 0.00",
            ],
        ),
        (
            False,
            "left",
            False,
            True,
            [
                "%0.00",
                "%0.00",
                "+%0.05",
                "+%0.46",
                "+%4.56",
                "+%45.60",
                "+%456.00",
                "\u2212" + "%0.05",
                "%0.00",
            ],
        ),
        (
            False,
            "right",
            True,
            True,
            [
                "0.00 %",
                "0.00 %",
                "+0.05 %",
                "+0.46 %",
                "+4.56 %",
                "+45.60 %",
                "+456.00 %",
                "\u2212" + "0.05 %",
                "0.00 %",
            ],
        ),
        (
            False,
            "right",
            False,
            True,
            [
                "0.00%",
                "0.00%",
                "+0.05%",
                "+0.46%",
                "+4.56%",
                "+45.60%",
                "+456.00%",
                "\u2212" + "0.05%",
                "0.00%",
            ],
        ),
    ],
)
def test_fmt_percent_basic_0(
    scale_values: bool, placement: str, incl_space: bool, force_sign: bool, x_out: str
):
    df = pd.DataFrame({"x": [0.000456, 0.00456, 0.0456, 0.456, 4.56, 45.6, 456, -0.0468, 0]})

    # Expect that values in `x` are formatted correctly when varying the
    # number of fixed decimal places (`decimals`)
    gt = GT(df).fmt_percent(
        columns="x",
        scale_values=scale_values,
        force_sign=force_sign,
        placement=placement,
        incl_space=incl_space,
    )
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == x_out


@pytest.mark.parametrize(
    "decimals,x_out",
    [
        (0, ["1", "1", "1", "1", "1", "1", "1", "1", "1"]),
        (1, ["1.0", "1.2", "1.2", "1.2", "1.2", "1.2", "1.2", "1.2", "1.2"]),
        (2, ["1.00", "1.20", "1.23", "1.23", "1.23", "1.23", "1.23", "1.23", "1.23"]),
        (3, ["1.000", "1.200", "1.230", "1.234", "1.234", "1.235", "1.235", "1.235", "1.235"]),
        (
            4,
            [
                "1.0000",
                "1.2000",
                "1.2300",
                "1.2340",
                "1.2345",
                "1.2346",
                "1.2346",
                "1.2346",
                "1.2346",
            ],
        ),
        (
            5,
            [
                "1.00000",
                "1.20000",
                "1.23000",
                "1.23400",
                "1.23450",
                "1.23456",
                "1.23457",
                "1.23457",
                "1.23457",
            ],
        ),
        (
            6,
            [
                "1.000000",
                "1.200000",
                "1.230000",
                "1.234000",
                "1.234500",
                "1.234560",
                "1.234567",
                "1.234568",
                "1.234568",
            ],
        ),
        (
            7,
            [
                "1.0000000",
                "1.2000000",
                "1.2300000",
                "1.2340000",
                "1.2345000",
                "1.2345600",
                "1.2345670",
                "1.2345678",
                "1.2345679",
            ],
        ),
        (
            8,
            [
                "1.00000000",
                "1.20000000",
                "1.23000000",
                "1.23400000",
                "1.23450000",
                "1.23456000",
                "1.23456700",
                "1.23456780",
                "1.23456789",
            ],
        ),
        (
            9,
            [
                "1.000000000",
                "1.200000000",
                "1.230000000",
                "1.234000000",
                "1.234500000",
                "1.234560000",
                "1.234567000",
                "1.234567800",
                "1.234567890",
            ],
        ),
    ],
)
def test_fmt_number_basic_0(decimals: int, x_out: str):
    df = pd.DataFrame(
        {
            "x": [
                1,
                1.2,
                1.23,
                1.234,
                1.2345,
                1.23456,
                1.234567,
                1.2345678,
                1.23456789,
            ]
        }
    )

    # Expect that values in `x` are formatted correctly when varying the
    # number of fixed decimal places (`decimals`)
    gt = GT(df).fmt_number(columns="x", decimals=decimals)
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == x_out


@pytest.mark.parametrize(
    "decimals,x_out",
    [
        (0, ["0", "0", "0", "0", "0", "0", "0", "0", "0"]),
        (1, ["0.0", "0.0", "0.0", "0.0", "0.0", "0.0", "0.0", "0.0", "0.0"]),
        (2, ["0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00", "0.00"]),
        (
            3,
            [
                "0.000",
                "0.000",
                "0.000",
                "0.000",
                "0.000",
                "0.000",
                "0.000",
                "0.000",
                "0.000",
            ],
        ),
        (
            4,
            [
                "0.0000",
                "0.0000",
                "0.0000",
                "0.0000",
                "0.0000",
                "0.0000",
                "0.0000",
                "0.0000",
                "0.0000",
            ],
        ),
        (
            5,
            [
                "0.00000",
                "0.00000",
                "0.00000",
                "0.00000",
                "0.00000",
                "0.00000",
                "0.00000",
                "0.00000",
                "0.00000",
            ],
        ),
        (
            6,
            [
                "0.000001",
                "0.000001",
                "0.000001",
                "0.000001",
                "0.000001",
                "0.000001",
                "0.000001",
                "0.000001",
                "0.000001",
            ],
        ),
        (
            7,
            [
                "0.0000010",
                "0.0000012",
                "0.0000012",
                "0.0000012",
                "0.0000012",
                "0.0000012",
                "0.0000012",
                "0.0000012",
                "0.0000012",
            ],
        ),
        (
            8,
            [
                "0.00000100",
                "0.00000120",
                "0.00000123",
                "0.00000123",
                "0.00000123",
                "0.00000123",
                "0.00000123",
                "0.00000123",
                "0.00000123",
            ],
        ),
        (
            9,
            [
                "0.000001000",
                "0.000001200",
                "0.000001230",
                "0.000001234",
                "0.000001234",
                "0.000001235",
                "0.000001235",
                "0.000001235",
                "0.000001235",
            ],
        ),
    ],
)
def test_fmt_number_basic_1(decimals: int, x_out: str):
    df = pd.DataFrame(
        {
            "x": [
                0.000001,
                0.0000012,
                0.00000123,
                0.000001234,
                0.0000012345,
                0.00000123456,
                0.000001234567,
                0.0000012345678,
                0.00000123456789,
            ]
        }
    )

    # Expect that the smaller values in `x` are formatted correctly when
    # varying the number of fixed decimal places (`decimals`)
    gt = GT(df).fmt_number(columns="x", decimals=decimals)
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == x_out


@pytest.mark.parametrize(
    "n_sigfig,x_out",
    [
        (
            1,
            [
                "0.000001",
                "0.000001",
                "0.000001",
                "0.000001",
                "0.000001",
                "100,000",
                "100,000",
                "100,000",
                "100,000",
                "100,000",
            ],
        ),
        (
            2,
            [
                "0.0000010",
                "0.0000012",
                "0.0000012",
                "0.0000012",
                "0.0000012",
                "120,000",
                "120,000",
                "120,000",
                "120,000",
                "120,000",
            ],
        ),
        (
            3,
            [
                "0.00000100",
                "0.00000120",
                "0.00000123",
                "0.00000123",
                "0.00000123",
                "123,000",
                "123,000",
                "123,000",
                "123,000",
                "123,000",
            ],
        ),
        (
            4,
            [
                "0.000001000",
                "0.000001200",
                "0.000001230",
                "0.000001234",
                "0.000001234",
                "123,400",
                "123,500",
                "123,500",
                "123,500",
                "123,500",
            ],
        ),
        (
            5,
            [
                "0.0000010000",
                "0.0000012000",
                "0.0000012300",
                "0.0000012340",
                "0.0000012345",
                "123,450",
                "123,460",
                "123,460",
                "123,460",
                "123,460",
            ],
        ),
        (
            6,
            [
                "0.00000100000",
                "0.00000120000",
                "0.00000123000",
                "0.00000123400",
                "0.00000123450",
                "123,450",
                "123,457",
                "123,457",
                "123,457",
                "123,457",
            ],
        ),
        (
            7,
            [
                "0.000001000000",
                "0.000001200000",
                "0.000001230000",
                "0.000001234000",
                "0.000001234500",
                "123,450.0",
                "123,456.7",
                "123,456.8",
                "123,456.8",
                "123,456.8",
            ],
        ),
        (
            8,
            [
                "0.0000010000000",
                "0.0000012000000",
                "0.0000012300000",
                "0.0000012340000",
                "0.0000012345000",
                "123,450.00",
                "123,456.70",
                "123,456.76",
                "123,456.76",
                "123,456.77",
            ],
        ),
        (
            9,
            [
                "0.00000100000000",
                "0.00000120000000",
                "0.00000123000000",
                "0.00000123400000",
                "0.00000123450000",
                "123,450.000",
                "123,456.700",
                "123,456.760",
                "123,456.765",
                "123,456.765",
            ],
        ),
        (
            10,
            [
                "0.000001000000000",
                "0.000001200000000",
                "0.000001230000000",
                "0.000001234000000",
                "0.000001234500000",
                "123,450.0000",
                "123,456.7000",
                "123,456.7600",
                "123,456.7650",
                "123,456.7654",
            ],
        ),
        (
            11,
            [
                "0.0000010000000000",
                "0.0000012000000000",
                "0.0000012300000000",
                "0.0000012340000000",
                "0.0000012345000000",
                "123,450.00000",
                "123,456.70000",
                "123,456.76000",
                "123,456.76500",
                "123,456.76540",
            ],
        ),
        (
            12,
            [
                "0.00000100000000000",
                "0.00000120000000000",
                "0.00000123000000000",
                "0.00000123400000000",
                "0.00000123450000000",
                "123,450.000000",
                "123,456.700000",
                "123,456.760000",
                "123,456.765000",
                "123,456.765400",
            ],
        ),
    ],
)
def test_fmt_number_n_sigfig(n_sigfig: int, x_out: str):
    df = pd.DataFrame(
        {
            "x": [
                0.000001,
                0.0000012,
                0.00000123,
                0.000001234,
                0.0000012345,
                123450,
                123456.7,
                123456.76,
                123456.765,
                123456.7654,
            ]
        }
    )

    # Expect that values in `x` are formatted correctly when varying the
    # number of significant digits (`n_sigfig`)
    gt = GT(df).fmt_number(columns="x", n_sigfig=n_sigfig)
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == x_out


# TODO: Expect that the `drop_trailing_zeros` argument is ignored when formatting
# to a fixed number of significant digits


@pytest.mark.parametrize(
    "decimals,drop_trailing_zeros,drop_trailing_dec_mark,x_out",
    [
        (0, False, False, ["1.", "2."]),
        (0, False, True, ["1", "2"]),
        (0, True, False, ["1.", "2."]),
        (0, True, True, ["1", "2"]),
        (1, False, False, ["1.2", "2.3"]),
        (1, False, True, ["1.2", "2.3"]),
        (1, True, False, ["1.2", "2.3"]),
        (1, True, True, ["1.2", "2.3"]),
        (2, False, False, ["1.23", "2.35"]),
        (2, False, True, ["1.23", "2.35"]),
        (2, True, False, ["1.23", "2.35"]),
        (2, True, True, ["1.23", "2.35"]),
        (3, False, False, ["1.230", "2.345"]),
        (3, False, True, ["1.230", "2.345"]),
        (3, True, False, ["1.23", "2.345"]),
        (3, True, True, ["1.23", "2.345"]),
        (4, False, False, ["1.2300", "2.3450"]),
        (4, False, True, ["1.2300", "2.3450"]),
        (4, True, False, ["1.23", "2.345"]),
        (4, True, True, ["1.23", "2.345"]),
        (5, False, False, ["1.23000", "2.34500"]),
        (5, False, True, ["1.23000", "2.34500"]),
        (5, True, False, ["1.23", "2.345"]),
        (5, True, True, ["1.23", "2.345"]),
        (10, False, False, ["1.2300000000", "2.3450000000"]),
        (10, False, True, ["1.2300000000", "2.3450000000"]),
        (10, True, False, ["1.23", "2.345"]),
        (10, True, True, ["1.23", "2.345"]),
        # (20, False, False, ["1.23000000000000000000", "2.34500000000000000000"]), # <- doesn't work
        # (20, False, True, ["1.23000000000000000000", "2.34500000000000000000"]), # <- doesn't work
        # (20, True, False, ["1.23", "2.345"]), # <- doesn't work
        # (20, True, True, ["1.23", "2.345"]), # <- doesn't work
    ],
)
def test_fmt_number_drop_trailing_00(
    decimals: int, drop_trailing_zeros: bool, drop_trailing_dec_mark: bool, x_out: str
):
    df = pd.DataFrame({"x": [1.23, 2.345]})

    gt = GT(df).fmt_number(
        columns="x",
        decimals=decimals,
        drop_trailing_zeros=drop_trailing_zeros,
        drop_trailing_dec_mark=drop_trailing_dec_mark,
    )
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == x_out


@pytest.mark.parametrize(
    "n_sigfig,drop_trailing_zeros,drop_trailing_dec_mark,x_out",
    [
        (1, False, False, ["1.", "2."]),
        (1, False, True, ["1", "2"]),
        (1, True, False, ["1.", "2."]),
        (1, True, True, ["1", "2"]),
        (2, False, False, ["1.2", "2.3"]),
        (2, False, True, ["1.2", "2.3"]),
        (2, True, False, ["1.2", "2.3"]),
        (2, True, True, ["1.2", "2.3"]),
        (3, False, False, ["1.23", "2.35"]),
        (3, False, True, ["1.23", "2.35"]),
        (3, True, False, ["1.23", "2.35"]),
        (3, True, True, ["1.23", "2.35"]),
    ],
)
def test_fmt_number_drop_trailing_01(
    n_sigfig: int, drop_trailing_zeros: bool, drop_trailing_dec_mark: bool, x_out: str
):
    df = pd.DataFrame({"x": [1.23, 2.345]})

    gt = GT(df).fmt_number(
        columns="x",
        n_sigfig=n_sigfig,
        drop_trailing_zeros=drop_trailing_zeros,
        drop_trailing_dec_mark=drop_trailing_dec_mark,
    )
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == x_out


@pytest.mark.parametrize(
    "n_sigfig,use_seps,sep_mark,dec_mark,x_out",
    [
        (1, True, ",", ".", ["1,000,000", "\u2212" + "5,000"]),
        (1, True, ".", ",", ["1.000.000", "\u2212" + "5.000"]),
        (1, True, "  ", "/", ["1  000  000", "\u2212" + "5  000"]),
        (1, True, "", "", ["1000000", "\u2212" + "5000"]),
        (1, False, ",", ".", ["1000000", "\u2212" + "5000"]),
        (1, False, ".", ",", ["1000000", "\u2212" + "5000"]),
        (1, False, "  ", "/", ["1000000", "\u2212" + "5000"]),
        (1, False, "", "", ["1000000", "\u2212" + "5000"]),
        (3, True, ",", ".", ["1,230,000", "\u2212" + "5,430"]),
        (3, True, ".", ",", ["1.230.000", "\u2212" + "5.430"]),
        (3, True, "  ", "/", ["1  230  000", "\u2212" + "5  430"]),
        (3, True, "", "", ["1230000", "\u2212" + "5430"]),
        (3, False, ",", ".", ["1230000", "\u2212" + "5430"]),
        (3, False, ".", ",", ["1230000", "\u2212" + "5430"]),
        (3, False, "  ", "/", ["1230000", "\u2212" + "5430"]),
        (3, False, "", "", ["1230000", "\u2212" + "5430"]),
        (5, True, ",", ".", ["1,234,600", "\u2212" + "5,432.4"]),
        (5, True, ".", ",", ["1.234.600", "\u2212" + "5.432,4"]),
        (5, True, "  ", "/", ["1  234  600", "\u2212" + "5  432/4"]),
        (5, True, "", "", ["1234600", "\u2212" + "54324"]),
        (5, False, ",", ".", ["1234600", "\u2212" + "5432.4"]),
        (5, False, ".", ",", ["1234600", "\u2212" + "5432,4"]),
        (5, False, "  ", "/", ["1234600", "\u2212" + "5432/4"]),
        (5, False, "", "", ["1234600", "\u2212" + "54324"]),
        (7, True, ",", ".", ["1,234,567", "\u2212" + "5,432.370"]),
        (7, True, ".", ",", ["1.234.567", "\u2212" + "5.432,370"]),
        (7, True, "  ", "/", ["1  234  567", "\u2212" + "5  432/370"]),
        (7, True, "", "", ["1234567", "\u2212" + "5432370"]),
        (7, False, ",", ".", ["1234567", "\u2212" + "5432.370"]),
        (7, False, ".", ",", ["1234567", "\u2212" + "5432,370"]),
        (7, False, "  ", "/", ["1234567", "\u2212" + "5432/370"]),
        (7, False, "", "", ["1234567", "\u2212" + "5432370"]),
        (9, True, ",", ".", ["1,234,567.00", "\u2212" + "5,432.37000"]),
        (9, True, ".", ",", ["1.234.567,00", "\u2212" + "5.432,37000"]),
        (9, True, "  ", "/", ["1  234  567/00", "\u2212" + "5  432/37000"]),
        (9, True, "", "", ["123456700", "\u2212" + "543237000"]),
        (9, False, ",", ".", ["1234567.00", "\u2212" + "5432.37000"]),
        (9, False, ".", ",", ["1234567,00", "\u2212" + "5432,37000"]),
        (9, False, "  ", "/", ["1234567/00", "\u2212" + "5432/37000"]),
        (9, False, "", "", ["123456700", "\u2212" + "543237000"]),
    ],
)
def test_fmt_number_n_sigfig_seps(
    n_sigfig: int, use_seps: bool, sep_mark: str, dec_mark: str, x_out: str
):
    df = pd.DataFrame({"x": [1234567, -5432.37]})

    gt = GT(df).fmt_number(
        columns="x",
        n_sigfig=n_sigfig,
        use_seps=use_seps,
        sep_mark=sep_mark,
        dec_mark=dec_mark,
    )
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == x_out


@pytest.mark.parametrize(
    "force_sign,x_out",
    [
        (
            False,
            [
                "\u2212" + "234.654",
                "\u2212" + "0.001",
                "\u2212" + "0.100",
                "0.000",
                "12,354.300",
                "9,939,293,923.230",
            ],
        ),
        (
            True,
            [
                "\u2212" + "234.654",
                "\u2212" + "0.001",
                "\u2212" + "0.100",
                "0.000",
                "+12,354.300",
                "+9,939,293,923.230",
            ],
        ),
    ],
)
def test_fmt_number_force_sign(force_sign: bool, x_out: str):
    df = pd.DataFrame({"x": [-234.654, -0.000634, -0.1, 0, 12354.3, 9939293923.23]})

    gt = GT(df).fmt_number(columns="x", decimals=3, force_sign=force_sign)
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == x_out


@pytest.mark.parametrize(
    "pattern,x_out",
    [
        ("{x}", ["\u2212" + "234.65", "0.00", "25,342.00"]),
        ("a{x}b", ["a" + "\u2212" + "234.65b", "a0.00b", "a25,342.00b"]),
        (
            "  a {x} b {x} c  ",
            [
                "  a " + "\u2212" + "234.65 b " + "\u2212" + "234.65 c  ",
                "  a 0.00 b 0.00 c  ",
                "  a 25,342.00 b 25,342.00 c  ",
            ],
        ),
        ("{x}{x}", ["\u2212" + "234.65" + "\u2212" + "234.65", "0.000.00", "25,342.0025,342.00"]),
        (
            "#4$!|-_+%^&$*#{x}",
            [
                "#4$!|-_+%^&$*#" + "\u2212" + "234.65",
                "#4$!|-_+%^&$*#0.00",
                "#4$!|-_+%^&$*#25,342.00",
            ],
        ),
        (
            "{xx}{{x}}{xx}",
            ["{xx}{" + "\u2212" + "234.65}{xx}", "{xx}{0.00}{xx}", "{xx}{25,342.00}{xx}"],
        ),
    ],
)
def test_fmt_number_pattern(pattern: str, x_out: str):
    df = pd.DataFrame({"x": [-234.654, 0, 25342]})

    gt = GT(df).fmt_number(columns="x", decimals=2, pattern=pattern)
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == x_out


# Test `_format_number_fixed_decimals()` util function
@pytest.mark.parametrize(
    "value,x_out",
    [
        (8234252645325, "8,234,252,645,325.00"),
        (234252645325, "234,252,645,325.00"),
        (34252645325, "34,252,645,325.00"),
        (4252645325, "4,252,645,325.00"),
        (252645325, "252,645,325.00"),
        (52645325, "52,645,325.00"),
        (2645325, "2,645,325.00"),
        (645325, "645,325.00"),
        (45325, "45,325.00"),
        (5325, "5,325.00"),
        (325, "325.00"),
        (25, "25.00"),
        (5, "5.00"),
        (0, "0.00"),
        (2645325.234523, "2,645,325.23"),
        (645325.234523, "645,325.23"),
        (45325.234523, "45,325.23"),
        (5325.234523, "5,325.23"),
        (325.234523, "325.23"),
        (25.234523, "25.23"),
        (5.234523, "5.23"),
        (0, "0.00"),
        (0.1, "0.10"),
        (0.01, "0.01"),
        (0.00023, "0.00"),
        (0.000033, "0.00"),
        (0.00000000446453, "0.00"),
        (-325, "-325.00"),
        # Integers above 2^53 (which a float can't hold exactly) keep all of their digits
        (2**53 + 1, "9,007,199,254,740,993.00"),
        (-(2**53 + 1), "-9,007,199,254,740,993.00"),
        (np.int64(1234567890123456789), "1,234,567,890,123,456,789.00"),
        (np.uint64(2**64 - 1), "18,446,744,073,709,551,615.00"),
    ],
)
def test_format_number_fixed_decimals(value: Union[int, float], x_out: str):
    x = _format_number_fixed_decimals(value=value, decimals=2, sep_mark=",")
    assert x == x_out


def test_large_integers_keep_all_digits(frame_constructor: DataFrameConstructor):
    # Integers above 2^53 can't be stored exactly as floats
    df = frame_constructor({"x": [1234567890123456789, -9007199254740993]})

    gt = GT(df).fmt_integer(columns="x")
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == ["1,234,567,890,123,456,789", "−9,007,199,254,740,993"]

    gt = GT(df).fmt_number(columns="x", decimals=2)
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == ["1,234,567,890,123,456,789.00", "−9,007,199,254,740,993.00"]

    gt = GT(df).fmt_currency(columns="x", decimals=0)
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == ["$1,234,567,890,123,456,789", "−$9,007,199,254,740,993"]


@pytest.mark.parametrize(
    "values",
    [
        pytest.param([True, False, None], id="bool"),
        pytest.param([-0.0, 1.5, None], id="negative_zero"),
        pytest.param([1.5, math.nan, None], id="nan"),
        pytest.param([datetime(2024, 1, 1, 12, 30), None], id="datetime"),
        pytest.param([timedelta(hours=1), None], id="duration"),
        pytest.param([[1, 2], None], id="list"),
        pytest.param(["<b>a_b & 50%</b>", None], id="special_characters"),
    ],
)
@pytest.mark.parametrize(
    "give_none",
    [
        pytest.param(lambda gt: gt.fmt(fns=lambda x: None), id="fmt"),
        pytest.param(
            lambda gt: gt.text_transform(locations=loc.body(), fn=lambda x: None),
            id="text_transform",
        ),
    ],
)
def test_cell_given_none_renders_as_unformatted(
    frame_constructor: DataFrameConstructor, values: list[Any], give_none: Any
):
    # A cell a formatter or a text transform returns None for renders as if unformatted
    gt = GT(frame_constructor({"x": values}))

    assert body_cells(give_none(gt)) == body_cells(gt)
    assert give_none(gt).as_latex() == gt.as_latex()


def test_stub_cell_given_none_renders_as_unformatted(frame_constructor: DataFrameConstructor):
    gt = GT(frame_constructor({"row": [1.0, -0.0], "x": [1, 2]}), rowname_col="row")

    assert body_html(gt.fmt(fns=lambda x: None, columns="row")) == body_html(gt)


def test_cell_given_none_condenses_its_float(frame_constructor: DataFrameConstructor):
    # An interactive table condenses floats, so a cell given None shows its float condensed too
    gt = GT(frame_constructor({"x": [0.1 + 0.2, 1.5]})).fmt(fns=lambda x: None)

    body = gt._build_data("html", condense_floats=True)._body.body

    assert [_get_cell(body, row, "x") for row in range(2)] == ["0.3", "1.5"]


def test_fmt_converts_returned_values_to_strings(frame_constructor: DataFrameConstructor):
    returned: dict[Any, Any] = {1: 14, 2: 2.5, 3: True, 4: Decimal("1.50"), 5: [1]}
    returned |= {6: "<b>6</b>", 7: None, "bcd": 3}
    df = frame_constructor({"row": ["a", "bcd"] * 4, "x": [1, 2, 3, 4, 5, 6, 7, 8]})

    gt = (
        GT(df, rowname_col="row")
        .fmt(lambda x: returned[x], columns="x", rows=[0, 1, 2, 3, 4, 5, 6])
        .fmt(lambda x: returned[x], columns="row", rows=[1])
    )

    # None leaves a cell unformatted, like a cell that isn't targeted
    assert body_cells(gt) == ["14", "2.5", "True", "1.50", "[1]", "<b>6</b>", "7", "8"]
    assert re.findall(r'<th scope="row"[^>]*>(.*?)</th>', gt.as_raw_html())[:3] == ["a", "3", "a"]
    assert "\n3 & 2.5 \\\\\n" in gt.as_latex()


@pytest.mark.parametrize(
    "missing",
    [
        None,
        math.nan,
        Decimal("NaN"),
        pd.NA,
        pd.NaT,
        np.float32("nan"),
        np.datetime64("NaT", "ns"),
        np.timedelta64("NaT", "ns"),
    ],
    ids=repr,
)
def test_fmt_returning_missing_value_leaves_cell_unformatted(
    frame_constructor: DataFrameConstructor, missing: Any
):
    gt = GT(frame_constructor({"x": [1234, 5678]})).fmt_integer(columns="x")

    # The cell shows its value in the data, not the text an earlier formatter gave it
    gt = gt.fmt(lambda x: missing, columns="x", rows=[0])

    assert body_cells(gt) == ["1234", "5,678"]
    assert "\n1234 \\\\\n5,678 \\\\\n" in gt.as_latex()


@pytest.mark.parametrize(
    "value, text",
    [
        (np.array([(42, math.nan)], dtype=[("a", "i4"), ("b", "f8")])[0], "(42, nan)"),
        (type("NAType", (str,), {})("OK"), "OK"),
        (type("NAType", (), {"__str__": lambda self: "OK"})(), "OK"),
    ],
    ids=["structured record", "str named NAType", "object named NAType"],
)
def test_fmt_returning_value_that_resembles_missing(
    frame_constructor: DataFrameConstructor, value: Any, text: str
):
    gt = GT(frame_constructor({"x": [1234, 5678]})).fmt(lambda x: value, columns="x", rows=[0])

    assert body_cells(gt) == [text, "5678"]


@pytest.mark.parametrize("scale_by", [1000, np.int64(1000)])
def test_large_integers_scale_by_doesnt_overflow(
    frame_constructor: DataFrameConstructor, scale_by: Union[int, np.int64]
):
    # A pandas `int64` cell is a NumPy integer, which would overflow and wrap around when scaled
    df = frame_constructor({"x": [1234567890123456789, -9007199254740993]})

    gt = GT(df).fmt_integer(columns="x", scale_by=scale_by)
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == ["1,234,567,890,123,456,789,000", "−9,007,199,254,740,993,000"]

    gt = GT(df).fmt_number(columns="x", decimals=1, scale_by=scale_by)
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == ["1,234,567,890,123,456,789,000.0", "−9,007,199,254,740,993,000.0"]

    gt = GT(df).fmt_currency(columns="x", decimals=0, scale_by=scale_by)
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == ["$1,234,567,890,123,456,789,000", "−$9,007,199,254,740,993,000"]


def test_large_integers_percent_and_partsper_keep_all_digits(
    frame_constructor: DataFrameConstructor,
):
    df = frame_constructor({"x": [12345678901234567]})

    gt = GT(df).fmt_percent(columns="x", decimals=0)
    assert _get_column_of_values(gt, column_name="x", context="html") == [
        "1,234,567,890,123,456,700%"
    ]

    gt = GT(df).fmt_percent(columns="x", decimals=0, scale_values=False)
    assert _get_column_of_values(gt, column_name="x", context="html") == ["12,345,678,901,234,567%"]

    gt = GT(df).fmt_partsper(columns="x", to_units="ppm", decimals=0)
    assert _get_column_of_values(gt, column_name="x", context="html") == [
        "12,345,678,901,234,567,000,000 ppm"
    ]

    gt = GT(df).fmt_partsper(columns="x", decimals=0, scale_values=False)
    assert _get_column_of_values(gt, column_name="x", context="html") == ["12,345,678,901,234,567‰"]


def test_fmt_percent_and_partsper_decimal_column(frame_constructor: DataFrameConstructor):
    # The scale factors are integers, so `Decimal` values can be scaled (`Decimal * float` raises)
    df = frame_constructor({"x": [Decimal("0.125"), Decimal("1.5")]})

    gt = GT(df).fmt_percent(columns="x", decimals=1)
    assert _get_column_of_values(gt, column_name="x", context="html") == ["12.5%", "150.0%"]

    gt = GT(df).fmt_partsper(columns="x", decimals=0)
    assert _get_column_of_values(gt, column_name="x", context="html") == ["125‰", "1,500‰"]


@pytest.mark.parametrize(
    "scale_by", [2.5, np.float64(2.5), Decimal("2.5")], ids=["float", "np.float64", "Decimal"]
)
def test_decimal_column_float_scale_by(
    frame_constructor: DataFrameConstructor, scale_by: Union[float, Decimal]
):
    # `Decimal * float` raises, so a float factor is turned into a `Decimal` (2.5 stays exact)
    df = frame_constructor({"x": [Decimal("0.125"), Decimal("1.5")]})

    gt = GT(df).fmt_number(columns="x", decimals=4, scale_by=scale_by)
    assert _get_column_of_values(gt, column_name="x", context="html") == ["0.3125", "3.7500"]

    gt = GT(df).fmt_currency(columns="x", scale_by=scale_by)
    assert _get_column_of_values(gt, column_name="x", context="html") == ["$0.31", "$3.75"]


# `convert_dtypes()` warns when it checks whether `inf` is a whole number
@pytest.mark.filterwarnings("ignore:invalid value encountered:RuntimeWarning")
def test_float_column_decimal_scale_by(frame_constructor: DataFrameConstructor):
    # A `Decimal` factor for floats is turned into a float, so non-finite values stay floats
    df = frame_constructor({"x": [0.125, 1.5, float("inf")]})

    gt = GT(df).fmt_number(columns="x", decimals=4, scale_by=Decimal("2.5"))
    assert _get_column_of_values(gt, column_name="x", context="html") == ["0.3125", "3.7500", "inf"]


def test_fmt_percent_float32_column_not_rounded_twice():
    # A pandas `float32` cell is a NumPy `float32`, so scaling it in `float32` would round the
    # product to about 7 digits before it is rounded again for display (issue #1481). The same
    # values in a Polars `Float32` column (whose cells are Python floats) give these digits.
    df = pd.DataFrame({"x": pd.Series([0.81585, 0.76405, 1234567.0], dtype="float32")})

    gt = GT(df).fmt_percent(columns="x")
    assert _get_column_of_values(gt, column_name="x", context="html") == [
        "81.59%",
        "76.41%",
        "123,456,700.00%",
    ]

    gt = GT(df).fmt_number(columns="x", scale_by=100)
    assert _get_column_of_values(gt, column_name="x", context="html") == [
        "81.59",
        "76.41",
        "123,456,700.00",
    ]


@pytest.mark.parametrize(
    "scale_by", [np.float32(0.1), np.float16(0.1)], ids=["np.float32", "np.float16"]
)
def test_narrow_float_scale_by_is_its_shortest_repr(
    frame_constructor: DataFrameConstructor, scale_by
):
    # `np.float32(0.1)` is meant as 0.1, not its binary value (0.10000000149011612)
    df = frame_constructor({"x": [123456789.0, 0.5]})

    gt = GT(df).fmt_number(columns="x", decimals=6, scale_by=scale_by)
    assert _get_column_of_values(gt, column_name="x", context="html") == [
        "12,345,678.900000",
        "0.050000",
    ]

    df = frame_constructor({"x": [Decimal("0.125")]})
    gt = GT(df).fmt_number(columns="x", decimals=10, scale_by=scale_by)
    assert _get_column_of_values(gt, column_name="x", context="html") == ["0.0125000000"]


@pytest.mark.parametrize("scale_by", [Fraction(1, 4), 1], ids=["Fraction", "int"])
def test_scale_by_exact_non_float(scale_by):
    assert _scale_value(np.float32(0.5), scale_by) == 0.5 * scale_by
    assert type(_scale_value(np.float32(0.5), scale_by)) is float


@pytest.mark.parametrize(
    "x,x_out",
    [
        # 6.7405e-05 is stored as 6.74049999...e-05 and 9.395e-12 as 9.39500000...3e-12
        (6.7405e-05, "67.40E−06"),
        (-6.7405e-05, "−67.40E−06"),
        (9.395e-12, "9.40E−12"),
        # An exact tie rounds half to even, as in `fmt_scientific()`
        (4565.0, "4.56E03"),
        (12345, "12.34E03"),
        # Subnormal values, where `10**-324` underflows to `0.0`
        (2.5e-320, "25.00E−321"),
        (5e-324, "4.94E−324"),
    ],
)
def test_fmt_engineering_rounds_once_from_stored_value(x: float, x_out: str):
    # The mantissa is rounded once, from the stored value, as in `fmt_scientific()` (#981)
    assert vals.fmt_engineering(x, exp_style="E") == [x_out]


def test_fmt_engineering_agrees_with_fmt_scientific():
    # Where the exponent is a multiple of 3, the two notations give the same digits
    for x in [9.395e-12, 4565.0, 1.2345e6, 8.585e-6, 6.2265e9]:
        assert vals.fmt_engineering(x, n_sigfig=3, exp_style="E") == vals.fmt_scientific(
            x, n_sigfig=3, exp_style="E"
        )


@pytest.mark.parametrize(
    "fn,x,x_out",
    [
        (vals.fmt_number_si, 6.7405e-05, "67.40 µ"),
        (vals.fmt_number_si, 8.585e-06, "8.58 µ"),
        (vals.fmt_number_si, 12345, "12.34 k"),
        (lambda x: vals.fmt_number(x, compact=True), 67405.0, "67.40K"),
        (lambda x: vals.fmt_number(x, compact=True), 12345, "12.34K"),
        (lambda x: vals.fmt_number(x, compact=True), -339255.0, "−339.26K"),
    ],
)
def test_si_and_compact_round_once_from_stored_value(fn, x: float, x_out: str):
    assert fn(x) == [x_out]


def test_large_integers_engineering_si_compact_keep_all_digits(
    frame_constructor: DataFrameConstructor,
):
    df = frame_constructor({"x": [1234567890123456789]})

    gt = GT(df).fmt_engineering(columns="x", n_sigfig=19, exp_style="E")
    assert _get_column_of_values(gt, column_name="x", context="html") == ["1.234567890123456789E18"]

    gt = GT(df).fmt_number(columns="x", compact=True, decimals=15)
    assert _get_column_of_values(gt, column_name="x", context="html") == ["1,234.567890123456789Q"]

    gt = GT(df).fmt_number_si(columns="x", n_sigfig=19)
    assert _get_column_of_values(gt, column_name="x", context="html") == ["1.234567890123456789 E"]


def test_decimal_column_engineering_and_si(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"x": [Decimal("0.125"), Decimal("1500")]})

    gt = GT(df).fmt_engineering(columns="x", exp_style="E")
    assert _get_column_of_values(gt, column_name="x", context="html") == ["125.00E−03", "1.50E03"]

    gt = GT(df).fmt_number_si(columns="x")
    assert _get_column_of_values(gt, column_name="x", context="html") == ["125.00 m", "1.50 k"]


def test_scaled_values_ignore_decimal_context():
    from decimal import ROUND_HALF_UP, Context, localcontext

    # A changed `decimal` context (low precision, rounding half up) doesn't change the output
    with localcontext(Context(prec=3, rounding=ROUND_HALF_UP)):
        assert vals.fmt_engineering([4565.0, 5e-324], exp_style="E") == ["4.56E03", "4.94E−324"]
        assert vals.fmt_number_si(1234567890123456789, n_sigfig=19) == ["1.234567890123456789 E"]
        assert vals.fmt_number(67405.0, compact=True) == ["67.40K"]


def test_shift_decimal_point_is_exact():
    from decimal import Context

    exact = Decimal(6.7405e-05).scaleb(6, Context(prec=100))
    assert _shift_decimal_point(6.7405e-05, 6) == exact
    assert str(exact).startswith("67.4049999")
    assert _shift_decimal_point(1234567890123456789, -18) == Decimal("1.234567890123456789")
    assert _shift_decimal_point(Decimal("0.125"), 3) == 125
    # The value is returned as is when it isn't shifted
    assert _shift_decimal_point(1.5, 0) == 1.5 and isinstance(_shift_decimal_point(1.5, 0), float)


@pytest.mark.parametrize(
    "x,exponent",
    [
        (1000.0, 3),
        (999.9999999999999, 2),
        # 1e-06 is stored as 9.99999...e-07 (`fmt_engineering()` still gives `1.00E−06`, as the
        # rounded mantissa carries)
        (1e-6, -7),
        (5e-324, -324),
        (-0.125, -1),
        (10**400, 400),
        (Decimal("0.125"), -1),
    ],
)
def test_decimal_exponent(x, exponent: int):
    assert _decimal_exponent(x) == exponent


def test_large_integers_n_sigfig_keep_all_digits(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"x": [1234567890123456789, -9007199254740993]})

    gt = GT(df).fmt_number(columns="x", n_sigfig=19)
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == ["1,234,567,890,123,456,789", "−9,007,199,254,740,993.000"]

    # Rounding to fewer digits rounds the integer itself, not its float approximation
    gt = GT(df).fmt_number(columns="x", n_sigfig=18)
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == ["1,234,567,890,123,456,790", "−9,007,199,254,740,993.00"]

    gt = GT(df).fmt_scientific(columns="x", n_sigfig=19, exp_style="E")
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == ["1.234567890123456789E18", "−9.007199254740993000E15"]


def test_integer_n_sigfig_ignores_decimal_context_rounding():
    import decimal

    # Integers are rounded half to even (as floats are), whatever the active `decimal` context
    with decimal.localcontext() as ctx:
        ctx.rounding = decimal.ROUND_DOWN
        assert vals.fmt_number([125, 135, 129], n_sigfig=2) == ["120", "140", "130"]
        assert vals.fmt_scientific([125, 129], n_sigfig=2, exp_style="E") == ["1.2E02", "1.3E02"]


@pytest.mark.parametrize(
    "value, out",
    [
        (325, "325"),
        (-325, "-325"),
        (-1320, "-1,320"),
        # Rounding carries over into the next power of ten
        (9.9999, "10.0"),
        (-9.9999, "-10.0"),
        (99.96, "100"),
        (999999, "1,000,000"),
        (0.99999, "1.00"),
    ],
)
def test_format_number_n_sigfig_3(value, out: str):
    assert _format_number_n_sigfig(value, 3) == out


@pytest.mark.parametrize(
    "value,n_sigfig,out",
    [
        # Each value is stored slightly above the halfway point (e.g., 32.85 is
        # 32.850000000000001...), so it rounds up, as it does with `decimals=`
        (32.85, 3, "32.9"),
        (-79.65, 3, "-79.7"),
        (3.45, 2, "3.5"),
        # Very small values must not overflow when scaled up to their significant digits
        (1e-310, 2, "0." + "0" * 309 + "10"),
        (5e-324, 1, "0." + "0" * 323 + "5"),
    ],
)
def test_format_number_n_sigfig_rounds_stored_value(value: float, n_sigfig: int, out: str):
    assert _format_number_n_sigfig(value, n_sigfig) == out


@pytest.mark.parametrize(
    "str_number,x_out",
    [
        ("1e-5", "0.00001"),
        ("1.5e-5", "0.000015"),
        ("-1e-5", "-0.00001"),
        ("-1.5e-5", "-0.000015"),
        ("1E-5", "0.00001"),
        ("1.5E-5", "0.000015"),
        ("-1E-5", "-0.00001"),
        ("-1.5E-5", "-0.000015"),
        ("4.46453E-9", "0.00000000446453"),
        ("1E+5", "100000"),
        ("1.5E+5", "150000"),
        ("150000", "150000"),
    ],
)
def test_expand_exponential_to_full_string(str_number: str, x_out: str):
    x = _expand_exponential_to_full_string(str_number=str_number)
    assert x == x_out


def test_format_number_with_sigfig():
    df = pd.DataFrame({"x": [1.23, 2.345]})
    gt = GT(df).fmt_number(
        columns="x",
        n_sigfig=2,
        drop_trailing_zeros=True,
        drop_trailing_dec_mark=False,
    )
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == ["1.2", "2.3"]


def test_format_number_with_sigfig_2():
    df = pd.DataFrame({"x": [0.000000000000000534, 9.123]})
    gt = GT(df).fmt_number(
        columns="x",
        n_sigfig=2,
        drop_trailing_zeros=True,
        drop_trailing_dec_mark=False,
    )
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == ["0.00000000000000053", "9.1"]


def test_format_number_with_sep_dec_marks():
    df = pd.DataFrame({"x": [12345678.12345678, 1.0, 0, -12345678.12345678]})
    gt = GT(df).fmt_number(columns="x", decimals=5, sep_mark=".", dec_mark=",")
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == ["12.345.678,12346", "1,00000", "0,00000", "\u2212" + "12.345.678,12346"]


# ------------------------------------------------------------------------------
# Tests of `fmt_scientific()`
# ------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "fmt_scientific_kwargs,x_in,x_out",
    [
        (
            dict(decimals=2),
            [123456789],
            ["1.23&nbsp;×&nbsp;10<sup style='font-size: 65%;'>8</sup>"],
        ),
        (dict(exp_style="low-ten"), [123456789], ["1.23<sub style='font-size: 65%;'>10</sub>08"]),
        (dict(exp_style="E"), [123456789, 123123123123], ["1.23E08", "1.23E11"]),
        (dict(exp_style="E1"), [123456789, 123123123123], ["1.23E8", "1.23E11"]),
        (
            dict(exp_style="E", force_sign_n=True),
            [123456789, 123123123123],
            ["1.23E+08", "1.23E+11"],
        ),
        (
            dict(exp_style="E1", force_sign_n=True),
            [123456789, 123123123123],
            ["1.23E+8", "1.23E+11"],
        ),
        (
            dict(exp_style="E", n_sigfig=5),
            [123456789, 123123123123],
            ["1.2346E08", "1.2312E11"],
        ),
    ],
)
def test_fmt_scientific_case(
    fmt_scientific_kwargs: dict[str, Any], x_in: list[float], x_out: list[str]
):
    df = pd.DataFrame({"x": x_in})
    gt = GT(df).fmt_scientific(columns="x", **fmt_scientific_kwargs)
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == x_out


@pytest.mark.parametrize(
    "fmt_scientific_kwargs,x_out",
    [
        (
            dict(decimals=2),
            [
                "1.00&nbsp;×&nbsp;10<sup style='font-size: 65%;'>1</sup>",
                "−1.00&nbsp;×&nbsp;10<sup style='font-size: 65%;'>1</sup>",
                "1.00&nbsp;×&nbsp;10<sup style='font-size: 65%;'>5</sup>",
                "1.00",
                "9.99",
            ],
        ),
        (dict(exp_style="E"), ["1.00E01", "−1.00E01", "1.00E05", "1.00E00", "9.99E00"]),
    ],
)
def test_fmt_scientific_rounding_carries_into_exponent(
    fmt_scientific_kwargs: dict[str, Any], x_out: list[str]
):
    # Values that round up to the next power of ten should get a mantissa of 1 and
    # a larger exponent, rather than a mantissa of 10
    df = pd.DataFrame({"x": [9.9999, -9.9999, 99999.9, 0.99999, 9.994]})
    gt = GT(df).fmt_scientific(columns="x", **fmt_scientific_kwargs)
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == x_out


# The same infinite values as `float` and as `Decimal` (a pandas `object` column)
infinity_types = pytest.mark.parametrize(
    "infinity", [float("inf"), Decimal("Infinity")], ids=["float", "Decimal"]
)


@infinity_types
@pytest.mark.parametrize(
    "fmt_method,fmt_kwargs,x_out",
    [
        ("fmt_scientific", dict(), ["inf", "−inf"]),
        ("fmt_scientific", dict(exp_style="E", force_sign_m=True), ["+inf", "−inf"]),
        ("fmt_engineering", dict(pattern="[{x}]"), ["[inf]", "[−inf]"]),
        ("fmt_engineering", dict(force_sign_m=True), ["+inf", "−inf"]),
        ("fmt_bytes", dict(), ["inf", "−inf"]),
        ("fmt_bytes", dict(force_sign=True, pattern="[{x}]"), ["[+inf]", "[−inf]"]),
        ("fmt_roman", dict(), ["ex terminis", "ex terminis"]),
        ("fmt_roman", dict(pattern="[{x}]"), ["[ex terminis]", "[ex terminis]"]),
        ("fmt_fraction", dict(pattern="[{x}]"), ["[inf]", "[−inf]"]),
        ("fmt_index", dict(pattern="[{x}]"), ["[inf]", "[−inf]"]),
        ("fmt_number", dict(compact=True), ["inf", "−inf"]),
        # Infinity has no decimal part, so it takes no trailing decimal mark either
        ("fmt_number", dict(decimals=0, drop_trailing_dec_mark=False), ["inf", "−inf"]),
        ("fmt_percent", dict(decimals=0, drop_trailing_dec_mark=False), ["inf%", "−inf%"]),
        ("fmt_currency", dict(decimals=0, drop_trailing_dec_mark=False), ["$inf", "−$inf"]),
        ("fmt_scientific", dict(decimals=0, drop_trailing_dec_mark=False), ["inf", "−inf"]),
        ("fmt_number", dict(compact=True, accounting=True), ["inf", "(inf)"]),
        ("fmt_integer", dict(compact=True, force_sign=True), ["+inf", "−inf"]),
        ("fmt_currency", dict(compact=True), ["$inf", "−$inf"]),
        ("fmt_number", dict(), ["inf", "−inf"]),
        ("fmt_number", dict(locale="de", force_sign=True), ["+inf", "−inf"]),
        ("fmt_integer", dict(accounting=True), ["inf", "(inf)"]),
        ("fmt_percent", dict(), ["inf%", "−inf%"]),
        ("fmt_partsper", dict(), ["inf‰", "−inf‰"]),
        ("fmt_currency", dict(accounting=True), ["$inf", "($inf)"]),
    ],
)
def test_fmt_infinite_values(
    fmt_method: str, fmt_kwargs: dict[str, Any], x_out: list[str], infinity: float | Decimal
):
    # Infinite values have no exponent, unit or roman numeral, and should not raise
    df = pd.DataFrame({"x": [infinity, -infinity]})
    gt = getattr(GT(df), fmt_method)(columns="x", **fmt_kwargs)
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == x_out


@infinity_types
@pytest.mark.parametrize(
    "fmt_method,fmt_kwargs,x_out",
    [
        ("fmt_scientific", dict(pattern="{x} %"), [r"inf \%", r"-inf \%"]),
        ("fmt_engineering", dict(pattern="{x} %"), [r"inf \%", r"-inf \%"]),
        ("fmt_engineering", dict(force_sign_m=True), ["+inf", "-inf"]),
        ("fmt_bytes", dict(pattern="{x} %"), [r"inf \%", r"-inf \%"]),
        ("fmt_bytes", dict(force_sign=True), ["+inf", "-inf"]),
        ("fmt_roman", dict(pattern="{x} %"), [r"ex terminis \%", r"ex terminis \%"]),
    ],
)
def test_fmt_infinite_values_latex(
    fmt_method: str, fmt_kwargs: dict[str, Any], x_out: list[str], infinity: float | Decimal
):
    df = pd.DataFrame({"x": [infinity, -infinity]})
    gt = getattr(GT(df), fmt_method)(columns="x", **fmt_kwargs)
    x = _get_column_of_values(gt, column_name="x", context="latex")
    assert x == x_out


@pytest.mark.filterwarnings("ignore:invalid value encountered:RuntimeWarning")
@pytest.mark.parametrize("fmt_method", ["fmt_number", "fmt_scientific", "fmt_engineering"])
def test_fmt_infinite_values_scale_by_zero(fmt_method: str):
    # `inf * 0` is NaN, which has no mantissa or exponent either, and should not raise
    df = pd.DataFrame({"x": [float("inf")]})
    gt = getattr(GT(df), fmt_method)(columns="x", scale_by=0)
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == ["nan"]


@infinity_types
@pytest.mark.parametrize(
    "fmt_method,fmt_kwargs,x_out",
    [
        ("fmt_number", dict(n_sigfig=3), ["inf", "−inf"]),
        ("fmt_number_si", dict(unit="g"), ["inf g", "−inf g"]),
        ("fmt_number_si", dict(unit="g", n_sigfig=3, prefix_mode="decimal"), ["inf g", "−inf g"]),
        ("fmt_duration", dict(input_units="seconds"), ["inf", "−inf"]),
        ("fmt_duration", dict(input_units="days", force_sign=True), ["+inf", "−inf"]),
    ],
)
def test_fmt_infinite_values_no_digits_or_parts(
    fmt_method: str, fmt_kwargs: dict[str, Any], x_out: list[str], infinity: float | Decimal
):
    # Infinite values have no significant digits, SI prefix or time parts, and should not raise
    df = pd.DataFrame({"x": [infinity, -infinity]})
    gt = getattr(GT(df), fmt_method)(columns="x", **fmt_kwargs)
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == x_out


def test_fmt_decimal_nan_polars_object_column():
    # Polars' `Decimal` dtype can't hold a NaN, but an `Object` column can
    df = pl.DataFrame({"x": pl.Series([Decimal("1.5"), Decimal("NaN")], dtype=pl.Object)})

    gt = GT(df).fmt_number(columns="x")
    assert _get_column_of_values(gt, column_name="x", context="html") == ["1.50", "NaN"]

    gt = gt.sub_missing(columns="x")
    assert _get_column_of_values(gt, column_name="x", context="html") == ["1.50", "&mdash;"]


@pytest.mark.parametrize(
    "value,n_sigfig,x_out",
    [
        (1e11, 1, "1E11"),
        (1e14, 4, "1.000E14"),
        (1e23, 1, "1E23"),
        (1e23, 3, "1.00E23"),
        (1e-11, 1, "1E-11"),
        (1e-20, 4, "1.000E-20"),
    ],
)
def test_value_to_scientific_notation_exact_powers_of_ten(value: float, n_sigfig: int, x_out: str):
    # Floating-point error when scaling exact powers of ten should not be treated as a
    # rounding carry (nor raise an error when `n_sigfig=1`)
    assert _value_to_scientific_notation(value, n_sigfig=n_sigfig) == x_out


@pytest.mark.parametrize(
    "value,n_sigfig,x_out",
    [
        # The mantissa is rounded from the stored value, as `format(value, ".2e")` does
        (32.85, 3, "3.29E1"),
        (9.315e-08, 3, "9.31E-8"),
        (5.125e-25, 3, "5.13E-25"),
        # Values near the bottom of the float range (subnormals included) don't overflow
        (1e-308, 3, "1.00E-308"),
        (1.5e-310, 2, "1.5E-310"),
        (-5e-324, 1, "-5E-324"),
    ],
)
def test_value_to_scientific_notation_rounds_stored_value(value: float, n_sigfig: int, x_out: str):
    assert _value_to_scientific_notation(value, n_sigfig=n_sigfig) == x_out


def test_fmt_number_n_sigfig_matches_decimals():
    # With three significant digits these values have one decimal place, so `n_sigfig=3` and
    # `decimals=1` should round them the same way
    df = pd.DataFrame({"x": [32.85, 75.35, -79.65, 39.15]})
    x_sigfig = _get_column_of_values(
        GT(df).fmt_number(columns="x", n_sigfig=3), column_name="x", context="html"
    )
    x_decimals = _get_column_of_values(
        GT(df).fmt_number(columns="x", decimals=1), column_name="x", context="html"
    )
    assert x_sigfig == x_decimals == ["32.9", "75.3", "−79.7", "39.1"]


# ------------------------------------------------------------------------------
# Tests of `fmt_engineering()`
# ------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "fmt_engineering_kwargs,x_in,x_out",
    [
        # Basic decimals=2: test key ranges (very large, large, medium, small, very small)
        (
            dict(decimals=2),
            [
                829300232923103939802.4,  # Very large (10^18)
                2323435.1,  # Medium large (10^6)
                1000.001,  # Boundary (10^3)
                10.00001,  # No exponent needed
                0.12345,  # Small (10^-3)
                0.0000123456,  # Very small (10^-6)
            ],
            [
                "829.30&nbsp;×&nbsp;10<sup style='font-size: 65%;'>18</sup>",
                "2.32&nbsp;×&nbsp;10<sup style='font-size: 65%;'>6</sup>",
                "1.00&nbsp;×&nbsp;10<sup style='font-size: 65%;'>3</sup>",
                "10.00",
                "123.45&nbsp;×&nbsp;10<sup style='font-size: 65%;'>−3</sup>",
                "12.35&nbsp;×&nbsp;10<sup style='font-size: 65%;'>−6</sup>",
            ],
        ),
        # Negative values
        (
            dict(decimals=2),
            [-50000.01, -10.00001, -0.12345],
            [
                "−50.00&nbsp;×&nbsp;10<sup style='font-size: 65%;'>3</sup>",
                "−10.00",
                "−123.45&nbsp;×&nbsp;10<sup style='font-size: 65%;'>−3</sup>",
            ],
        ),
        # exp_style="E" format
        (
            dict(decimals=2, exp_style="E"),
            [-3.49e13, 0, 82794],
            [
                "−34.90E12",
                "0.00E00",
                "82.79E03",
            ],
        ),
        # exp_style="E1" (single digit exponent)
        (
            dict(decimals=2, exp_style="E1"),
            [-3453, 0, 0.00007534],
            [
                "−3.45E3",
                "0.00E0",
                "75.34E−6",
            ],
        ),
        # force_sign_m: positive/negative/zero
        (
            dict(decimals=2, force_sign_m=True),
            [-3453, 0, 82794],
            [
                "−3.45&nbsp;×&nbsp;10<sup style='font-size: 65%;'>3</sup>",
                "0.00",
                "+82.79&nbsp;×&nbsp;10<sup style='font-size: 65%;'>3</sup>",
            ],
        ),
        # force_sign_n: positive/negative exponents
        (
            dict(decimals=2, force_sign_n=True),
            [-0.000234, 82794],
            [
                "−234.00&nbsp;×&nbsp;10<sup style='font-size: 65%;'>−6</sup>",
                "82.79&nbsp;×&nbsp;10<sup style='font-size: 65%;'>+3</sup>",
            ],
        ),
        # force_sign_m and force_sign_n combined
        (
            dict(decimals=2, force_sign_m=True, force_sign_n=True),
            [-3453, 0, 82794],
            [
                "−3.45&nbsp;×&nbsp;10<sup style='font-size: 65%;'>+3</sup>",
                "0.00",
                "+82.79&nbsp;×&nbsp;10<sup style='font-size: 65%;'>+3</sup>",
            ],
        ),
        # pattern
        (
            dict(decimals=2, pattern="a {x} b"),
            [1234.5, 0.000123],
            [
                "a 1.23&nbsp;×&nbsp;10<sup style='font-size: 65%;'>3</sup> b",
                "a 123.00&nbsp;×&nbsp;10<sup style='font-size: 65%;'>−6</sup> b",
            ],
        ),
        # scale_by
        (
            dict(decimals=2, scale_by=1 / 1000),
            [492032183020.5, 50000.01],
            [
                "492.03&nbsp;×&nbsp;10<sup style='font-size: 65%;'>6</sup>",
                "50.00",
            ],
        ),
        # Extreme values with higher precision
        (
            dict(decimals=5),
            [-1.5e200, 2.5, 3.5e200],
            [
                "−150.00000&nbsp;×&nbsp;10<sup style='font-size: 65%;'>198</sup>",
                "2.50000",
                "350.00000&nbsp;×&nbsp;10<sup style='font-size: 65%;'>198</sup>",
            ],
        ),
        # Rounding carries the mantissa up to 1000, so the next power of 1000 is used
        (
            dict(decimals=2),
            [999999.5, -999999.5, 999.9999, 0.0009999999, 999499.0],
            [
                "1.00&nbsp;×&nbsp;10<sup style='font-size: 65%;'>6</sup>",
                "−1.00&nbsp;×&nbsp;10<sup style='font-size: 65%;'>6</sup>",
                "1.00&nbsp;×&nbsp;10<sup style='font-size: 65%;'>3</sup>",
                "1.00&nbsp;×&nbsp;10<sup style='font-size: 65%;'>−3</sup>",
                "999.50&nbsp;×&nbsp;10<sup style='font-size: 65%;'>3</sup>",
            ],
        ),
        (
            dict(n_sigfig=3, exp_style="e"),
            [999999.5, 999.9999],
            ["1.00e06", "1.00e03"],
        ),
        # The carry doesn't depend on `dec_mark=` (an empty one used to raise an error)
        (dict(decimals=2, dec_mark=",", exp_style="E"), [999999.5], ["1,00E06"]),
        (
            dict(decimals=2, dec_mark=""),
            [999999.5],
            ["100&nbsp;×&nbsp;10<sup style='font-size: 65%;'>6</sup>"],
        ),
        # The carried mantissa is exactly 1, not a rounded-down `0.9`
        (dict(n_sigfig=1, exp_style="E"), [9.6e-19], ["1E−18"]),
        # 9.5e-19 is stored as 9.4999...e-19, so it rounds down, as in `fmt_scientific()` (#981)
        (dict(n_sigfig=1, exp_style="E"), [9.5e-19], ["900E−21"]),
        (dict(exp_style="E"), [0.0], ["0.00E00"]),
    ],
)
def test_fmt_engineering_case(
    fmt_engineering_kwargs: dict[str, Any], x_in: list[float], x_out: list[str]
):
    df = pd.DataFrame({"x": x_in})
    gt = GT(df).fmt_engineering(columns="x", **fmt_engineering_kwargs)
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert x == x_out


def test_fmt_engineering_with_missing_values(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"x": [1234.5, None, float("nan"), 0.000123]})
    gt = GT(df).fmt_engineering(columns="x", decimals=2)

    # Formatters and `sub_missing()` treat a float NaN as missing on every backend. Left as is, it
    # renders `NaN` on polars and pyarrow, which keep NaN apart from null, and `None` on pandas
    nan_cell = by_backend(df, pandas="None", polars="NaN", pyarrow="NaN")
    assert body_cells(gt) == [
        "1.23&nbsp;×&nbsp;10<sup style='font-size: 65%;'>3</sup>",
        "None",
        nan_cell,
        "123.00&nbsp;×&nbsp;10<sup style='font-size: 65%;'>−6</sup>",
    ]


def test_fmt_engineering_exp_style_force_sign():
    df = pd.DataFrame({"x": [1e6, 1e3, 1, 1e-3, 1e-6]})
    gt = GT(df).fmt_engineering(columns="x", decimals=2, exp_style="E1", force_sign_n=True)
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert x == [
        "1.00E+6",
        "1.00E+3",
        "1.00E+0",
        "1.00E−3",
        "1.00E−6",
    ]


def test_fmt_engineering_latex_output():
    df = pd.DataFrame({"x": [1234.5, 0.000123]})
    gt = GT(df).fmt_engineering(columns="x", decimals=2, pattern="Value: {x} units")
    x = _get_column_of_values(gt, column_name="x", context="latex")

    assert "Value:" in x[0]
    assert "units" in x[0]
    assert "1.23" in x[0]
    assert "Value:" in x[1]
    assert "units" in x[1]
    assert "123.00" in x[1]


@pytest.mark.parametrize(
    "fmt_fn,x_out",
    [
        ("fmt_scientific", ["1.23\\textsubscript{10}08", "-1.23\\textsubscript{10}-04"]),
        ("fmt_engineering", ["123.46\\textsubscript{10}06", "-123.00\\textsubscript{10}-06"]),
    ],
)
def test_fmt_exp_style_low_ten_latex(fmt_fn: str, x_out: list[str]):
    df = pd.DataFrame({"x": [123456789, -0.000123]})
    gt = getattr(GT(df), fmt_fn)(columns="x", exp_style="low-ten")
    x = _get_column_of_values(gt, column_name="x", context="latex")
    assert x == x_out


# ------------------------------------------------------------------------------
# Tests of `fmt_currency()`
# ------------------------------------------------------------------------------

FMT_CURRENCY_CASES: list[tuple[dict[str, Any], list[str]]] = [
    (dict(), ["$1,234,567.00", "−$5,432.37"]),
    (dict(currency="USD"), ["$1,234,567.00", "−$5,432.37"]),
    (dict(currency="EUR"), ["&#8364;1,234,567.00", "−&#8364;5,432.37"]),
    (dict(use_subunits=False), ["$1,234,567", "−$5,432"]),
    (dict(use_subunits=False, decimals=4), ["$1,234,567.0000", "−$5,432.3700"]),
    (dict(decimals=4), ["$1,234,567.0000", "−$5,432.3700"]),
    (
        dict(decimals=0, drop_trailing_dec_mark=False),
        ["$1,234,567.", "−$5,432."],
    ),
    (dict(use_seps=False), ["$1234567.00", "−$5432.37"]),
    (dict(placement="right"), ["1,234,567.00$", "−5,432.37$"]),
    (dict(placement="right", incl_space=True), ["1,234,567.00 $", "−5,432.37 $"]),
    (dict(incl_space=True), ["$ 1,234,567.00", "−$ 5,432.37"]),
    (dict(compact=True), ["$1.23M", "−$5.43K"]),
    (dict(currency="LSL"), ["M1,234,567.00", "−M5,432.37"]),
    (dict(currency="CRC"), ["&#8353;1,234,567.00", "−&#8353;5,432.37"]),
    (dict(currency="BGN"), ["&#1083;&#1074;1,234,567.00", "−&#1083;&#1074;5,432.37"]),
    (dict(currency="BOB"), ["Bs1,234,567.00", "−Bs5,432.37"]),
    (dict(currency="PKR"), ["Rs1,234,567.00", "−Rs5,432.37"]),
    (dict(currency="UZS"), ["so&#699;m1,234,567.00", "−so&#699;m5,432.37"]),
    (dict(currency="BYN"), ["Br1,234,567.00", "−Br5,432.37"]),
    (dict(currency="MRU"), ["UM1,234,567.00", "−UM5,432.37"]),
    (dict(currency="STN"), ["Db1,234,567.00", "−Db5,432.37"]),
    (dict(currency="VES"), ["Bs.S1,234,567.00", "−Bs.S5,432.37"]),
    (dict(currency="SLE"), ["Le1,234,567.00", "−Le5,432.37"]),
    (dict(currency="XCG"), ["Cg.1,234,567.00", "−Cg.5,432.37"]),
    (dict(currency="ZWG"), ["ZiG1,234,567.00", "−ZiG5,432.37"]),
    (dict(currency="CVE"), ["$1,234,567.00", "−$5,432.37"]),
    (dict(currency="MGA"), ["Ar1,234,567.00", "−Ar5,432.37"]),
    (dict(currency="MOP"), ["MOP$1,234,567.00", "−MOP$5,432.37"]),
]


@pytest.mark.parametrize("fmt_currency_kwargs,x_out", FMT_CURRENCY_CASES)
def test_fmt_currency_case(fmt_currency_kwargs: dict[str, Any], x_out: list[str]):
    df = pd.DataFrame({"x": [1234567, -5432.37]})
    gt = GT(df).fmt_currency(columns="x", **fmt_currency_kwargs)
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == x_out


def test_fmt_currency_force_sign():
    df = pd.DataFrame({"x": [-234.654, -0.0001, 0, 2352.23, 12354.3, 9939293923.23]})

    gt = GT(df).fmt_currency(columns="x", force_sign=True)
    x = _get_column_of_values(gt, column_name="x", context="html")
    # `-0.0001` rounds to zero, so it's shown as zero without a sign
    assert x == [
        "−$234.65",
        "$0.00",
        "$0.00",
        "+$2,352.23",
        "+$12,354.30",
        "+$9,939,293,923.23",
    ]


@pytest.mark.parametrize(
    "currency,x_out",
    [
        ("USD", ["\\$1,234.50", "-\\$2.00"]),
        ("EUR", ["€1,234.50", "-€2.00"]),
        ("JPY", ["¥1,234", "-¥2"]),
        ("BRL", ["R\\$1,234.50", "-R\\$2.00"]),
        ("CHF", ["SFr.1,234.50", "-SFr.2.00"]),
        ("UZS", ["soʻm1,234.50", "-soʻm2.00"]),
        ("BGN", ["лв1,234.50", "-лв2.00"]),
    ],
)
def test_fmt_currency_latex_symbols(currency: str, x_out: list[str]):
    # Currency symbols stored as HTML entities are written as characters in LaTeX, and LaTeX
    # special characters in them are escaped
    df = pd.DataFrame({"x": [1234.5, -2]})
    gt = GT(df).fmt_currency(columns="x", currency=currency)
    x = _get_column_of_values(gt, column_name="x", context="latex")
    assert x == x_out


@pytest.mark.parametrize("context", ["html", "latex"])
def test_fmt_currency_all_currencies(context: str):
    # Every supported currency code formats with the default arguments
    codes = [entry["curr_code"] for entry in _get_currencies_data()]
    gt = GT(pd.DataFrame({"x": [1234.5] * len(codes)}))
    for i, code in enumerate(codes):
        gt = gt.fmt_currency(columns="x", rows=[i], currency=code)
    x = _get_column_of_values(gt, column_name="x", context=context)
    if context == "html":
        # Check the text a browser shows, so that a symbol can't run into the digits after it
        x = [html.unescape(x_i) for x_i in x]
    assert all("1,23" in x_i for x_i in x)
    # No invisible characters (like a zero-width non-joiner) in the symbols
    assert all(x_i.isprintable() for x_i in x)


@pytest.mark.parametrize("currency", ["XAG", "XAU", "XDR", "XPD", "XPT", "XSU", "XUA"])
def test_fmt_currency_no_minor_unit(currency: str):
    # Codes without a minor unit (an `NA` exponent in the currency data) use no decimal places
    assert _get_currency_exponent(currency) == 0
    x = vals.fmt_currency([1234.5], currency=currency)
    assert x[0].endswith("1,234") or x[0].endswith("1,235")


def test_fmt_currency_locale_currency_codes():
    # Every locale's currency code is in the currency data, so `fmt_currency()` works with
    # just `locale=`
    codes = {entry["curr_code"] for entry in _locale._get_currencies_data()}
    missing = {
        entry["locale"]: entry["currency_code"]
        for entry in _locale._get_locales_data()
        if entry["currency_code"] and entry["currency_code"] not in codes
    }
    assert missing == {}


@pytest.mark.parametrize(
    "locale,x_out",
    [
        ("be", "Br1234,50"),
        ("ar-MR", "UM1.234,50"),
        ("pt-ST", "Db1234,50"),
        ("es-VE", "Bs.S1.234,50"),
        ("bg", "&#8364;1234,50"),
        ("hr", "&#8364;1.234,50"),
        ("en-SX", "Cg.1,234.50"),
        ("nl-CW", "Cg.1.234,50"),
        ("en-VG", "$1,234.50"),
    ],
)
def test_fmt_currency_locale_default_currency(locale: str, x_out: str):
    # The locale's own currency is used when `currency=` isn't given
    assert vals.fmt_currency([1234.5], locale=locale) == [x_out]


# ------------------------------------------------------------------------------
# Test `fmt_time()`
# ------------------------------------------------------------------------------

df_fmt_time = pd.DataFrame({"x": ["10:59:59", "13:23:59", "23:15"]})


def test_fmt_time_iso():
    gt = GT(df_fmt_time).fmt_time(columns="x", time_style="iso")
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == ["10:59:59", "13:23:59", "23:15:00"]


def test_fmt_time_iso_short():
    gt = GT(df_fmt_time).fmt_time(columns="x", time_style="iso-short")
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == ["10:59", "13:23", "23:15"]


def test_fmt_time_h_m_s_p():
    gt = GT(df_fmt_time).fmt_time(columns="x", time_style="h_m_s_p")
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == ["10:59:59 AM", "1:23:59 PM", "11:15:00 PM"]


def test_fmt_time_h_m_p():
    gt = GT(df_fmt_time).fmt_time(columns="x", time_style="h_m_p")
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == ["10:59 AM", "1:23 PM", "11:15 PM"]


def test_fmt_time_h_p():
    gt = GT(df_fmt_time).fmt_time(columns="x", time_style="h_p")
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == ["10 AM", "1 PM", "11 PM"]


def test_fmt_time_datetime_strings():
    # The documented `YYYY-MM-DD HH:MM:SS` form uses the time part of the datetime
    df = pd.DataFrame({"x": ["2024-01-05 10:59:59", "2024-01-05T13:23:59", "23:15"]})
    gt = GT(df).fmt_time(columns="x", time_style="iso")
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == ["10:59:59", "13:23:59", "23:15:00"]


def test_fmt_time_datetime_values(frame_constructor: DataFrameConstructor):
    # `datetime` values use their time part, as datetime strings do (and missing values pass)
    df = frame_constructor(
        {"x": [datetime(2024, 1, 5, 10, 59, 59), None, datetime(2024, 1, 5, 13, 23, 59)]}
    )

    gt = GT(df).fmt_time(columns="x", time_style="iso")
    assert body_cells(gt) == ["10:59:59", "None", "13:23:59"]

    gt = GT(df).fmt_time(columns="x", time_style="h_m_p")
    assert body_cells(gt) == ["10:59 AM", "None", "1:23 PM"]


def test_fmt_time_date_string_raises():
    # A date without a time is rejected rather than shown as midnight
    with pytest.raises(ValueError, match="is a date without a time"):
        vals.fmt_time(["2024-01-05"])


@pytest.mark.parametrize(
    "x_in,match",
    [
        # The error for an invalid time string is kept, not replaced by the datetime parser's
        ("25:00", "hour must be in 0..23"),
        ("garbage", "Invalid isoformat string: 'garbage'"),
        # `fromisoformat()` would read these as 12:00, 12:30 and 12:00:00.5
        ("12", "A time needs its hours and minutes"),
        ("1230", "A time needs its hours and minutes"),
        ("12.5", "A time needs its hours and minutes"),
        ("2026-03-15 14", "A time needs its hours and minutes"),
    ],
)
def test_fmt_time_invalid_string_error(x_in: str, match: str):
    with pytest.raises(ValueError, match=match):
        vals.fmt_time([x_in])


# ------------------------------------------------------------------------------
# Test `fmt_date()`
# ------------------------------------------------------------------------------


def test_fmt_date():
    df = pd.DataFrame(
        {
            "x": [
                "2020-05-20",
                "2020-05-20 22:30",
                "2020-05-20T22:30",
                "2020-05-20 22:30:05",
                "2020-05-20 22:30:05.824",
            ]
        }
    )

    gt = GT(df).fmt_date(columns="x", date_style="wd_m_day_year")
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == [
        "Wed, May 20, 2020",
        "Wed, May 20, 2020",
        "Wed, May 20, 2020",
        "Wed, May 20, 2020",
        "Wed, May 20, 2020",
    ]


def test_fmt_date_iso_pads_the_year():
    df = pd.DataFrame({"x": ["0001-01-05", "0999-01-05", "1999-01-05"]})

    gt = GT(df).fmt_date(columns="x", date_style="iso")
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == ["0001-01-05", "0999-01-05", "1999-01-05"]

    # The iso style has to produce something date.fromisoformat() accepts
    assert [date.fromisoformat(value) for value in x] == [
        date(1, 1, 5),
        date(999, 1, 5),
        date(1999, 1, 5),
    ]


@pytest.mark.parametrize("locale", [None, "en-GB", "de", "ar"])
def test_fmt_date_year_week_is_iso_week(locale: str | None):
    # `year_week` is the ISO 8601 week date in every locale: near the start or end of a year a week
    # can belong to the neighboring year, and the year shown is the one the week belongs to
    df = pd.DataFrame(
        {"x": ["2020-12-31", "2021-01-03", "2024-12-30", "2024-03-05", "2000-02-29", "0999-06-01"]}
    )
    gt = GT(df, locale=locale).fmt_date(columns="x", date_style="year_week")
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == ["2020-W53", "2020-W53", "2025-W01", "2024-W10", "2000-W09", "0999-W22"]


def test_fmt_date_year_week_matches_isocalendar():
    days = [date(1990, 1, 1) + timedelta(days=n) for n in range(0, 365 * 50, 2)]
    x = vals.fmt_date([day.isoformat() for day in days], date_style="year_week")
    assert x == [f"{d.isocalendar()[0]:04d}-W{d.isocalendar()[1]:02d}" for d in days]


def test_fmt_datetime_year_week_is_iso_week():
    df = pd.DataFrame({"x": ["2024-12-30 13:45:00", "2021-01-03 08:00:00"]})
    gt = GT(df).fmt_datetime(columns="x", date_style="year_week", time_style="iso", sep=" at ")
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == ["2025-W01 at 13:45:00", "2020-W53 at 08:00:00"]


# ------------------------------------------------------------------------------
# Test `fmt_datetime()`
# ------------------------------------------------------------------------------


def test_fmt_datetime():
    df = pd.DataFrame(
        {
            "x": [
                "2023-01-05 00:00:00",
                "2013-05-15 23:15",
                "2020-05-20",
                "2020-05-20 22:30",
                "2020-05-20T22:30",
                "2020-05-20 22:30:05",
                "2020-05-20T22:30:05.232",
            ]
        }
    )

    gt = GT(df).fmt_datetime(
        columns="x", date_style="wday_month_day_year", time_style="h_m_s_p", sep=" at "
    )
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == [
        "Thursday, January 5, 2023 at 12:00:00 AM",
        "Wednesday, May 15, 2013 at 11:15:00 PM",
        "Wednesday, May 20, 2020 at 12:00:00 AM",
        "Wednesday, May 20, 2020 at 10:30:00 PM",
        "Wednesday, May 20, 2020 at 10:30:00 PM",
        "Wednesday, May 20, 2020 at 10:30:05 PM",
        "Wednesday, May 20, 2020 at 10:30:05 PM",
    ]


def test_fmt_datetime_format_str():
    df = pd.DataFrame(
        {
            "x": [
                "2013-05-15 23:15",
                "2020-05-20",
            ],
        }
    )

    gt = GT(df).fmt_datetime(
        columns="x",
        format_str="%A, %B %d, %Y at %I:%M %p",
    )

    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == [
        "Wednesday, May 15, 2013 at 11:15 PM",
        "Wednesday, May 20, 2020 at 12:00 AM",
    ]


@pytest.mark.parametrize("locale", ["en", "de", "fr-CA"])
def test_fmt_datetime_format_str_with_table_locale(locale: str):
    # A `strftime()` format string isn't localized, so the table locale shouldn't stop it from
    # being used
    df = pd.DataFrame({"x": ["2013-05-15 23:15", "2020-05-20"]})

    gt = GT(df, locale=locale).fmt_datetime(columns="x", format_str="%d.%m.%Y %H:%M")

    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == ["15.05.2013 23:15", "20.05.2020 00:00"]


def test_fmt_datetime_bad_date_style_raises():
    df = pd.DataFrame(
        {
            "x": [
                "2023-01-05 00:00:00",
                "2013-05-15 23:15",
            ]
        }
    )

    with pytest.raises(ValueError) as exc_info:
        gt = GT(df).fmt_datetime(
            columns="x", date_style="quarter_month_day_year", time_style="h_m_s_p", sep=" at "
        )

    assert "date_style must be one of:" in exc_info.value.args[0]


@pytest.mark.parametrize("sep", ["", "'", " o'clock ", "''", " T "])
@pytest.mark.parametrize("date_style", ["iso", "year_week"])
def test_fmt_datetime_sep_is_literal(sep: str, date_style: str):
    # `sep=` was put into one CLDR pattern with the date and time, so a quote in it (or an empty
    # one, which made `''`) broke the output (e.g., `" o'clock "` gave `" o3lo314 "`)
    gt = GT(pl.DataFrame({"x": [datetime(2000, 2, 29, 14, 35)]})).fmt_datetime(
        columns="x", date_style=date_style, sep=sep
    )
    date_str = "2000-02-29" if date_style == "iso" else "2000-W09"
    assert _get_column_of_values(gt, column_name="x", context="html") == [
        f"{date_str}{sep}14:35:00"
    ]


@pytest.mark.parametrize(
    "kwargs, zone, expected",
    [
        ({"sep": " & "}, "UTC", r"2000-02-29 \& 14:35:00"),
        ({"format_str": "%d_%m #%Y"}, "UTC", r"29\_02 \#2000"),
        ({"format_str": "d MMM '&' HH:mm"}, "UTC", r"29 Feb \& 14:35"),
        ({"format_str": "HH:mm VV"}, "America/New_York", r"14:35 America/New\_York"),
        (
            {"time_style": "Hmv"},
            "America/Miquelon",
            r"2000-02-29 14:35 St. Pierre \& Miquelon Time",
        ),
    ],
)
def test_fmt_datetime_latex_escapes_text(kwargs: dict[str, Any], zone: str, expected: str):
    # (an object column keeps the `tzinfo` as given)
    x = datetime(2000, 2, 29, 14, 35, tzinfo=ZoneInfo(zone))
    df = pd.DataFrame({"x": pd.Series([x], dtype=object)})
    gt = GT(df).fmt_datetime(columns="x", **kwargs)

    assert _get_column_of_values(gt, column_name="x", context="latex") == [expected]


def test_fmt_time_latex_escapes_zone_name():
    x = datetime(2000, 2, 29, 14, 35, tzinfo=ZoneInfo("America/Miquelon"))
    df = pd.DataFrame({"x": pd.Series([x], dtype=object)})
    gt = GT(df).fmt_time(columns="x", time_style="Hmv")

    assert _get_column_of_values(gt, column_name="x", context="latex") == [
        r"14:35 St. Pierre \& Miquelon Time"
    ]


# ------------------------------------------------------------------------------
# Test the flexible date and time styles
# ------------------------------------------------------------------------------

# Outputs for 2000-02-29 14:35:00; these agree with R gt (via bigD) except where CLDR has changed
# since bigD's data (e.g., `de` "Di.," for "Di,") and where bigD has bugs (`en` `"GyMd"` gives
# `"2/29/2000 A"`, and the `ja` 12-hour styles give `午後1:35` since bigD's `K` hour is off by one)
FLEX_DATE_STYLE_CASES = {
    "en": {
        "yMd": "2/29/2000",
        "yMEd": "Tue, 2/29/2000",
        "yMMMd": "Feb 29, 2000",
        "GyMd": "2/29/2000 AD",
        "yQQQQ": "1st quarter 2000",
        "Ed": "29 Tue",
    },
    "de": {
        "yMd": "29.2.2000",
        "yMEd": "Di., 29.2.2000",
        "yMMMd": "29. Feb. 2000",
        "GyMd": "29.02.2000 n. Chr.",
        "yQQQQ": "1. Quartal 2000",
        "Ed": "Di., 29.",
    },
    "ja": {
        "yMd": "2000/2/29",
        "yMEd": "2000/2/29(火)",
        "yMMMd": "2000年2月29日",
        "GyMd": "西暦2000/2/29",
        "yQQQQ": "2000年第1四半期",
        "Ed": "29日(火)",
    },
}

FLEX_TIME_STYLE_CASES = {
    "en": {
        "Hm": "14:35",
        "H": "14",
        "EHm": "Tue 14:35",
        "hm": "2:35 PM",
        "Bhm": "2:35 in the afternoon",
    },
    "de": {
        "Hm": "14:35",
        "H": "14 Uhr",
        "EHm": "Di., 14:35",
        "hm": "2:35 PM",
        "Bhm": "2:35 nachm.",
    },
    "ja": {"Hm": "14:35", "H": "14時", "EHm": "14:35 (火)", "hm": "午後2:35", "Bhm": "昼2:35"},
}


@pytest.mark.parametrize("locale", ["en", "de", "ja"])
def test_fmt_date_flexible_styles_follow_locale(locale: str):
    for date_style, expected in FLEX_DATE_STYLE_CASES[locale].items():
        assert vals.fmt_date(["2000-02-29"], date_style=date_style, locale=locale) == [expected]


@pytest.mark.parametrize("locale", ["en", "de", "ja"])
def test_fmt_time_flexible_styles_follow_locale(locale: str):
    for time_style, expected in FLEX_TIME_STYLE_CASES[locale].items():
        x = vals.fmt_time(["2000-02-29 14:35:00"], time_style=time_style, locale=locale)
        assert x == [expected]


def test_fmt_datetime_flexible_styles_with_table_locale():
    df = pl.DataFrame({"x": [datetime(2000, 2, 29, 14, 35)]})
    gt = GT(df, locale="de").fmt_datetime(columns="x", date_style="yMMMEd", time_style="Hm")
    assert _get_column_of_values(gt, column_name="x", context="html") == [
        "Di., 29. Feb. 2000 14:35"
    ]


def _docstring_style_table(docstring: str, header: str) -> dict[str, str]:
    # The rows of a docstring table of styles, as `| 1 | `"style"` | `"output"` | notes |`
    table = docstring[docstring.index(header) :].split("\n\n")[0]
    rows = re.findall(r'^\s*\|\s*\d+\s*\|\s*`"(.+?)"`\s*\|\s*`"(.+?)"`', table, re.MULTILINE)
    return dict(rows)


@pytest.mark.parametrize("method", [GT.fmt_date, GT.fmt_datetime, vals.fmt_date])
def test_date_style_docstring_tables_match_output(method):
    table = _docstring_style_table(method.__doc__, "| Date Style ")
    assert len(table) == 41
    for date_style, expected in table.items():
        assert vals.fmt_date(["2000-02-29"], date_style=date_style) == [expected], date_style


@pytest.mark.parametrize("method", [GT.fmt_time, GT.fmt_datetime, vals.fmt_time])
def test_time_style_docstring_tables_match_output(method):
    table = _docstring_style_table(method.__doc__, "| Time Style ")
    assert len(table) == 25
    for time_style, expected in table.items():
        x = vals.fmt_time(["2000-02-29 14:35:00"], time_style=time_style)
        assert x == [expected], time_style


@pytest.mark.parametrize("time_style", ["EHm", "EHms", "Ehm", "Ehms", "EBhms", "EBhm"])
def test_fmt_time_weekday_style_needs_a_date(
    frame_constructor: DataFrameConstructor, time_style: str
):
    # Datetimes (and datetime strings) show their own weekday: 2024-01-05 is a Friday
    df = frame_constructor({"x": [datetime(2024, 1, 5, 14, 35)]})
    x = _get_column_of_values(
        GT(df).fmt_time(columns="x", time_style=time_style), column_name="x", context="html"
    )
    assert x[0].startswith("Fri ")
    assert vals.fmt_time(["2024-01-05 14:35"], time_style=time_style)[0].startswith("Fri ")

    # A time has no date (Babel would take today's), so it raises
    with pytest.raises(ValueError, match="has no date"):
        vals.fmt_time(["14:35"], time_style=time_style)

    df_time = frame_constructor({"x": [time(14, 35)]})
    with pytest.raises(ValueError, match="has no date"):
        _get_column_of_values(
            GT(df_time).fmt_time(columns="x", time_style=time_style),
            column_name="x",
            context="html",
        )


@pytest.mark.parametrize(
    "tzinfo,expected",
    [
        # A naive value is taken to be in UTC
        (None, "2:35 PM UTC"),
        (timezone.utc, "2:35 PM UTC"),
        (ZoneInfo("UTC"), "2:35 PM UTC"),
        (ZoneInfo("Etc/UTC"), "2:35 PM UTC"),
        (timezone(timedelta(hours=-5)), "2:35 PM -0500"),
        # Zones with a generic name use it (and the value is shown in its own zone)
        (ZoneInfo("America/New_York"), "2:35 PM ET"),
        (ZoneInfo("US/Eastern"), "2:35 PM ET"),
        (ZoneInfo("Asia/Kolkata"), "2:35 PM India Time"),
    ],
)
def test_fmt_time_zone_styles(tzinfo, expected: str):
    # Babel names a zone without a generic name as "Unknown Region (UTC) Time"; the specific name
    # (or the offset) is used for those instead (an object column keeps the `tzinfo` as given)
    df = pd.DataFrame(
        {"x": pd.Series([datetime(2000, 2, 29, 14, 35, tzinfo=tzinfo)], dtype=object)}
    )
    gt = GT(df).fmt_time(columns="x", time_style="hmv")
    assert _get_column_of_values(gt, column_name="x", context="html") == [expected]

    gt = GT(df).fmt_datetime(columns="x", time_style="hmv", sep=", ")
    assert _get_column_of_values(gt, column_name="x", context="html") == [f"2000-02-29, {expected}"]


def test_fmt_time_zone_style_on_time_values(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"x": [time(14, 35)]})
    gt = GT(df).fmt_time(columns="x", time_style="Hmsv")
    assert _get_column_of_values(gt, column_name="x", context="html") == ["14:35:00 UTC"]


@pytest.mark.parametrize(
    "method,kwargs,match",
    [
        (vals.fmt_date, dict(date_style="yMMMMd"), "date_style must be one of:.*, Ed$"),
        (vals.fmt_time, dict(time_style="hmz"), "time_style must be one of:.*, ms$"),
        (vals.fmt_datetime, dict(time_style="HHmm"), "time_style must be one of:"),
    ],
)
def test_flexible_style_invalid_raises(method, kwargs: dict[str, Any], match: str):
    with pytest.raises(ValueError, match=match):
        method(["2000-02-29 14:35"], **kwargs)


# ------------------------------------------------------------------------------
# Test CLDR patterns in `fmt_datetime(format_str=)`
# ------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "format_str,locale,expected",
    [
        ("EEEE, d MMMM y", None, "Tuesday, 29 February 2000"),
        ("EEEE, d MMMM y", "de", "Dienstag, 29 Februar 2000"),
        ("EEEE d MMMM y 'à' HH'h'mm", "fr", "mardi 29 février 2000 à 14h35"),
        ("h 'o''clock' a", None, "2 o'clock PM"),
        ("QQQQ y", "en", "1st quarter 2000"),
        ("y年M月d日 H:mm", "ja", "2000年2月29日 14:35"),
        ("yyyy-MM-dd'T'HH:mm:ssxxx", None, "2000-02-29T14:35:00+00:00"),
    ],
)
def test_fmt_datetime_format_str_cldr(format_str: str, locale: str | None, expected: str):
    df = pl.DataFrame({"x": [datetime(2000, 2, 29, 14, 35)]})

    gt = GT(df).fmt_datetime(columns="x", format_str=format_str, locale=locale)
    assert _get_column_of_values(gt, column_name="x", context="html") == [expected]

    # The table locale is used when `locale=` isn't given
    gt = GT(df, locale=locale).fmt_datetime(columns="x", format_str=format_str)
    assert _get_column_of_values(gt, column_name="x", context="html") == [expected]

    assert vals.fmt_datetime(
        [datetime(2000, 2, 29, 14, 35)], format_str=format_str, locale=locale
    ) == [expected]


def test_fmt_datetime_format_str_cldr_zone():
    x = [
        datetime(2000, 2, 29, 14, 35),
        datetime(2000, 2, 29, 14, 35, tzinfo=ZoneInfo("America/New_York")),
    ]
    df = pd.DataFrame({"x": pd.Series(x, dtype=object)})
    gt = GT(df).fmt_datetime(columns="x", format_str="HH:mm vvvv")
    assert _get_column_of_values(gt, column_name="x", context="html") == [
        "14:35 Coordinated Universal Time",
        "14:35 Eastern Time",
    ]
    # Quoted text isn't a field, so its `v` isn't changed
    assert vals.fmt_datetime(x[:1], format_str="HH:mm 'via' v") == ["14:35 via UTC"]


@pytest.mark.parametrize(
    "tzinfo,locale,expected",
    [
        (None, None, "GMT"),
        (timezone.utc, None, "GMT"),
        (timezone(timedelta(hours=-5)), None, "GMT-5"),
        (timezone(timedelta(hours=5, minutes=30)), None, "GMT+5:30"),
        (ZoneInfo("America/New_York"), None, "GMT-5"),
        (ZoneInfo("Asia/Kathmandu"), None, "GMT+5:45"),
        (ZoneInfo("America/New_York"), "fr", "UTC-5"),
        (None, "fr", "UTC"),
    ],
)
def test_fmt_datetime_format_str_short_gmt(tzinfo, locale: str | None, expected: str):
    # Babel 2.18 gives "None" for `O` (it only formats `OOOO`)
    x = datetime(2000, 2, 29, 14, 35, tzinfo=tzinfo)

    assert vals.fmt_datetime([x], format_str="HH:mm O", locale=locale) == [f"14:35 {expected}"]


def test_fmt_datetime_format_str_short_gmt_seconds():
    # New York's local mean time before 1883 was 4:56:02 behind GMT
    x = datetime(1850, 1, 1, tzinfo=ZoneInfo("America/New_York"))

    assert vals.fmt_datetime([x], format_str="O") == ["GMT-4:56:02"]


@pytest.mark.parametrize(
    "x,format_str,expected",
    [
        (datetime(2000, 2, 29, 14, 35), "g", "51603"),
        (datetime(2000, 2, 29, 14, 35), "ggggggg", "0051603"),
        (datetime(1858, 11, 17), "g", "0"),
        (datetime(1858, 11, 16), "ggg", "-001"),
        # The day is the value's own date, in its zone (2000-01-01 23:59 in Tokyo is 14:59 UTC)
        (datetime(2000, 1, 1, 23, 59, tzinfo=ZoneInfo("Asia/Tokyo")), "g", "51544"),
    ],
)
def test_fmt_datetime_format_str_modified_julian_day(x: datetime, format_str: str, expected: str):
    # Babel 2.18 passes `g` as a valid field but raises a `KeyError` when formatting it
    assert vals.fmt_datetime([x], format_str=format_str) == [expected]


@pytest.mark.parametrize(
    "tzinfo,expected",
    [
        # Babel gives "Unknown Region (UTC) Time" for `V` and `VVVV` here
        (None, "UTC | Etc/UTC | UTC | Coordinated Universal Time"),
        (timezone(timedelta(hours=-5)), "-0500 | UTC-05:00 | UTC-05:00 | GMT-05:00"),
        (
            ZoneInfo("America/New_York"),
            "ET | America/New_York | New York | United States (New York) Time",
        ),
    ],
)
def test_fmt_datetime_format_str_zone_location(tzinfo, expected: str):
    x = datetime(2000, 2, 29, 14, 35, tzinfo=tzinfo)

    assert vals.fmt_datetime([x], format_str="V | VV | VVV | VVVV") == [expected]


@pytest.mark.parametrize(
    "format_str,expected",
    [
        # Quoted text isn't a field
        ("'O' O 'g' g", "O GMT g 51603"),
        # The values are quoted without joining the quotes around them into a `''`
        ("'it''s' O''", "it's GMT'"),
        ("''O''", "'GMT'"),
        ("'at 'O' on 'g", "at GMT on 51603"),
        # Fields on either side of quoted text are separate fields
        ("O'x'O", "GMTxGMT"),
        ("V'-'V", "UTC-UTC"),
        # `OOOO` is still formatted by Babel
        ("OOOO", "GMT+00:00"),
    ],
)
def test_fmt_datetime_format_str_filled_in_fields_quoting(format_str: str, expected: str):
    assert vals.fmt_datetime([datetime(2000, 2, 29, 14, 35)], format_str=format_str) == [expected]


@pytest.mark.parametrize(
    "pattern,parts",
    [
        ("HH:mm", [("HH:mm", False)]),
        ("h 'o''clock' a", [("h ", False), ("o'clock", True), (" a", False)]),
        ("''h''", [("'", True), ("h", False), ("'", True)]),
        ("'a'''", [("a'", True)]),
        ("''''", [("'", True), ("'", True)]),
    ],
)
def test_split_and_join_cldr_pattern(pattern: str, parts: list[tuple[str, bool]]):
    assert _split_cldr_pattern(pattern) == parts

    # Joining gives a pattern with the same parts (adjacent literal parts are quoted together)
    joined = _join_cldr_pattern(parts)
    assert "".join(text for text, _ in _split_cldr_pattern(joined)) == "".join(
        text for text, _ in parts
    )
    assert format_datetime(datetime(2000, 2, 29, 14, 35), joined, locale="en") == format_datetime(
        datetime(2000, 2, 29, 14, 35), pattern, locale="en"
    )


@pytest.mark.parametrize(
    "format_str,match",
    [
        ("d MMMM 'at", "has an unterminated quote"),
        ("HH:mm '", "has an unterminated quote"),
        ("jj:mm", r"aren't CLDR date or time fields \(`j`\)"),
        ("d MMMM at HH:mm", r"aren't CLDR date or time fields \(`t`\)"),
        ("EEEEEEE", "isn't valid: Invalid length for field: 'EEEEEEE'"),
    ],
)
def test_fmt_datetime_format_str_cldr_invalid_raises(format_str: str, match: str):
    # These are caught when `fmt_datetime()` is called, since Babel would silently drop the text
    # after an unterminated quote or show the letters that aren't fields as is
    df = pl.DataFrame({"x": [datetime(2000, 2, 29, 14, 35)]})
    with pytest.raises(ValueError, match=match):
        GT(df).fmt_datetime(columns="x", format_str=format_str)


def test_fmt_datetime_format_str_strftime_ignores_table_locale():
    gt = GT(pl.DataFrame({"x": [datetime(2000, 2, 29, 14, 35)]}), locale="de").fmt_datetime(
        columns="x", format_str="%A %d.%m.%Y"
    )
    assert _get_column_of_values(gt, column_name="x", context="html") == ["Tuesday 29.02.2000"]


def test_vals_fmt_datetime():
    x = ["2025-01-01 09:30", "2025-07-14 17:45", datetime(2000, 2, 29, 14, 35)]
    assert vals.fmt_datetime(x) == [
        "2025-01-01 09:30:00",
        "2025-07-14 17:45:00",
        "2000-02-29 14:35:00",
    ]
    assert vals.fmt_datetime(x[:2], date_style="yMMMEd", time_style="hm", sep=", ") == [
        "Wed, Jan 1, 2025, 9:30 AM",
        "Mon, Jul 14, 2025, 5:45 PM",
    ]
    assert vals.fmt_datetime(x[:1], date_style="yMMMd", time_style="Hm", locale="de") == [
        "1. Jan. 2025 09:30"
    ]
    assert vals.fmt_datetime(x[:1], format_str="%d/%m/%Y", pattern="[{x}]") == ["[01/01/2025]"]


# ------------------------------------------------------------------------------
# Test `fmt_tf()`
# ------------------------------------------------------------------------------

FMT_TF_CASES: list[tuple[dict[str, Any], list[str]]] = [
    (dict(), ["true", "false", "None"]),
    (dict(tf_style="arrows"), ["↑", "↓", "None"]),
    (dict(tf_style="yes-no"), ["yes", "no", "None"]),
    (
        dict(colors=["green"]),
        [
            '<span style="color:green">true</span>',
            '<span style="color:green">false</span>',
            "None",
        ],
    ),
    (
        dict(colors="blue"),
        [
            '<span style="color:blue">true</span>',
            '<span style="color:blue">false</span>',
            "None",
        ],
    ),
    (
        dict(colors=["green", "red"]),
        [
            '<span style="color:green">true</span>',
            '<span style="color:red">false</span>',
            "None",
        ],
    ),
    (
        dict(na_val="NA", colors=["green", "red", "blue"]),
        [
            '<span style="color:green">true</span>',
            '<span style="color:red">false</span>',
            '<span style="color:blue">NA</span>',
        ],
    ),
    (dict(tf_style="yes-no", true_val="YES"), ["YES", "no", "None"]),
    (dict(tf_style="yes-no", false_val="NO"), ["yes", "NO", "None"]),
    (dict(tf_style="yes-no", na_val="NA"), ["yes", "no", "NA"]),
    (dict(pattern="{x}!"), ["true!", "false!", "None"]),
]


@pytest.mark.parametrize("fmt_tf_kwargs,x_out", FMT_TF_CASES)
def test_fmt_tf_case(
    frame_constructor: DataFrameConstructor, fmt_tf_kwargs: dict[str, Any], x_out: list[str]
):
    df = frame_constructor({"x": [True, False, None]})
    gt = GT(df).fmt_tf(columns="x", **fmt_tf_kwargs)
    assert body_cells(gt) == x_out


@pytest.mark.parametrize(
    "x_in,dtype,x_out",
    [
        ([True, False], "bool", ["yes", "no"]),
        ([True, False, None], "boolean", ["yes", "no", "NA"]),
    ],
)
@pytest.mark.parametrize("context", ["html", "latex"])
def test_fmt_tf_pandas_bool_dtypes(x_in: list[Any], dtype: str, x_out: list[str], context: str):
    # Cells of pandas boolean columns are NumPy booleans rather than `bool` values
    df = pd.DataFrame({"x": pd.array(x_in, dtype=dtype)})
    gt = GT(df).fmt_tf(columns="x", tf_style="yes-no", na_val="NA")
    x = _get_column_of_values(gt, column_name="x", context=context)
    assert x == x_out


def test_fmt_tf_leaves_non_boolean_values_unformatted(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"x": [0, 1, 2]})
    gt = GT(df).fmt_tf(columns="x")

    assert body_cells(gt) == ["0", "1", "2"]


def test_fmt_tf_invalid_na_val_type():
    df = pl.DataFrame({"x": [True, False, None]})
    gt = GT(df).fmt_tf(columns="x", na_val=123)  # Invalid: numeric na_val

    with pytest.raises(ValueError, match="The `na_val` argument must be a string or None"):
        _get_column_of_values(gt, column_name="x", context="html")


def test_fmt_tf_skip_formatting_na_without_na_val():
    df = pl.DataFrame({"x": [True, False, None]})
    gt = GT(df).fmt_tf(columns="x")  # No na_val provided

    # NA vals should be skipped (where the original value is preserved)
    result = _get_column_of_values(gt, column_name="x", context="html")

    # The NA value should remain as the string representation "None"
    assert result[2] == "None"


def test_fmt_tf_latex_context_with_colors():
    df = pl.DataFrame({"x": [True, False]})
    gt = GT(df).fmt_tf(columns="x", colors=["red", "blue"])

    with pytest.raises(
        ValueError, match="The `colors=` argument is not currently supported for LaTeX tables"
    ):
        _get_column_of_values(gt, column_name="x", context="latex")


@pytest.mark.parametrize(
    "invalid_na_val",
    [
        ["invalid"],  # list
        {"invalid": "value"},  # dict
        True,  # boolean
        123,  # integer
        12.34,  # float
        ("tuple", "value"),  # tuple
        set(["set_value"]),  # set
    ],
)
def test_fmt_tf_na_val_type_validation(invalid_na_val):
    df = pl.DataFrame({"x": [True, False, None]})
    gt = GT(df).fmt_tf(columns="x", na_val=invalid_na_val)

    with pytest.raises(ValueError, match="The `na_val` argument must be a string or None"):
        _get_column_of_values(gt, column_name="x", context="html")


@pytest.mark.parametrize(
    "colors,na_cell",
    [
        (["green"], '<span style="color:green">?</span>'),
        (["green", "red"], "?"),
        (["green", "red", "blue"], '<span style="color:blue">?</span>'),
    ],
)
def test_fmt_tf_na_val_colors(colors: list[str], na_cell: str):
    # One color applies to every value; with two, the `na_val=` text has no color of its own
    gt = GT(pl.DataFrame({"x": [True, None]})).fmt_tf("x", colors=colors, na_val="?")

    assert _get_column_of_values(gt, column_name="x", context="html")[1] == na_cell


# ------------------------------------------------------------------------------
# Test `fmt_bytes()`
# ------------------------------------------------------------------------------
@pytest.mark.parametrize(
    "src,dst",
    [
        (-3, "−3 B"),
        (0, "0 B"),
        (0.9, "0 B"),
        (1, "1 B"),
        (994, "994 B"),
        (1000, "1 kB"),
        (1024, "1 kB"),
        (2346345274.3, "2.3 GB"),
        (902487216348759693489128343269, "902,487.2 YB"),
    ],
)
def test_fmt_bytes_default(src: float, dst: str):
    df = pd.DataFrame({"x": [src]})
    gt = GT(df).fmt_bytes(columns="x")
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == [dst]


@pytest.mark.parametrize(
    "fmt_bytes_kwargs,x_in,x_out",
    [
        (dict(standard="binary"), [1000, 1024, 2346345274.3], ["1,000 B", "1 KiB", "2.2 GiB"]),
        (dict(standard="binary", decimals=2), [845653745232536], ["769.12 TiB"]),
        (
            dict(standard="binary", use_seps=False, force_sign=True, incl_space=False),
            [902487216348759693489128343269],
            ["+746519.9YiB"],
        ),
    ],
)
def test_fmt_bytes_case(fmt_bytes_kwargs: dict[str, Any], x_in: list[float], x_out: list[str]):
    df = pd.DataFrame({"x": x_in})
    gt = GT(df).fmt_bytes(columns="x", **fmt_bytes_kwargs)
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == x_out


@pytest.mark.parametrize("standard", ["si", "Decimal"])
@pytest.mark.parametrize(
    "fmt",
    [
        lambda standard: GT(pd.DataFrame({"x": [2048]})).fmt_bytes(columns="x", standard=standard),
        lambda standard: vals.fmt_bytes(2048, standard=standard),
    ],
    ids=["GT", "vals"],
)
def test_fmt_bytes_bad_standard_raises(fmt: Any, standard: Any):
    with pytest.raises(ValueError) as exc_info:
        fmt(standard)

    assert (
        f"The `standard` argument must be either 'decimal' or 'binary' (not '{standard}')."
        in exc_info.value.args[0]
    )


@pytest.mark.parametrize(
    "fmt_bytes_kwargs,x_in,x_out",
    [
        (dict(), [999949, 999999, -999999], ["999.9 kB", "1 MB", "−1 MB"]),
        (dict(decimals=2), [999994, 999995], ["999.99 kB", "1 MB"]),
        (dict(n_sigfig=3), [999499, 999500], ["999 kB", "1.00 MB"]),
        (dict(standard="binary"), [1048524, 1048575], ["1,023.9 KiB", "1 MiB"]),
    ],
)
def test_fmt_bytes_rounding_carries_into_next_unit(
    fmt_bytes_kwargs: dict[str, Any], x_in: list[float], x_out: list[str]
):
    # Values that round up to the base should use the next unit (`1 MB`), not
    # `1,000 kB`
    df = pd.DataFrame({"x": x_in})
    gt = GT(df).fmt_bytes(columns="x", **fmt_bytes_kwargs)
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == x_out


@pytest.mark.parametrize("context, x_out", [("html", ["−1.5 kB"]), ("latex", ["-1.5 kB"])])
def test_fmt_bytes_minus_mark_follows_context(context: str, x_out: list[str]):
    gt = GT(pd.DataFrame({"x": [-1500]})).fmt_bytes(columns="x")
    x = _get_column_of_values(gt, column_name="x", context=context)
    assert x == x_out


@pytest.mark.parametrize(
    "fmt_bytes_kwargs,x_in,x_out",
    [
        # 1,150 bytes is exactly 1.15 kB, but `1150 / 1000` is stored as 1.1499999..., which gave
        # `1.1 kB`; an exact tie rounds half to even, as in `fmt_number_si()`
        (dict(), [1150, 1850, 5550], ["1.2 kB", "1.8 kB", "5.6 kB"]),
        (dict(decimals=2), [1145, 2675], ["1.14 kB", "2.68 kB"]),
        # Just below a power of the base, the smaller unit is used (`math.log(10**15 - 1, 1000)`
        # gives `5.0`, which picked `PB`)
        (dict(decimals=15), [10**15 - 1], ["999.999999999999 TB"]),
    ],
)
def test_fmt_bytes_rounds_once_from_byte_count(
    fmt_bytes_kwargs: dict[str, Any], x_in: list[int], x_out: list[str]
):
    df = pd.DataFrame({"x": x_in})
    gt = GT(df).fmt_bytes(columns="x", **fmt_bytes_kwargs)
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == x_out


def test_fmt_bytes_agrees_with_fmt_number_si():
    # Both divide by powers of 1000, so the decimal standard gives the same digits
    for x in [1150, 1850, 5550, 1145, 2675, 67405]:
        for decimals in [1, 2]:
            assert vals.fmt_bytes(
                x, decimals=decimals, drop_trailing_zeros=False
            ) == vals.fmt_number_si(x, decimals=decimals, unit="B")


def test_fmt_bytes_large_integers_keep_all_digits(frame_constructor: DataFrameConstructor):
    # Integers above 2^53 can't be stored exactly as floats
    df = frame_constructor({"x": [1234567890123456789, -9007199254740993]})

    gt = GT(df).fmt_bytes(columns="x", decimals=18)
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == ["1.234567890123456789 EB", "−9.007199254740993 PB"]

    gt = GT(df).fmt_bytes(columns="x", standard="binary", decimals=18)
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == ["1.070816950842157907 EiB", "−8.000000000000000888 PiB"]

    gt = GT(df).fmt_bytes(columns="x", n_sigfig=19)
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == ["1.234567890123456789 EB", "−9.007199254740993000 PB"]


def test_divide_by_power_is_exact():
    from fractions import Fraction

    for x in [1150, -1150, 2**53 + 1, 1234567890123456789, 902487216348759693489128343269]:
        for base in [1000, 1024]:
            for power in [0, 1, 5, 8]:
                assert Fraction(_divide_by_power(x, base=base, power=power)) == Fraction(
                    x, base**power
                )

    # The value is returned as is when it isn't divided
    assert _divide_by_power(999, base=1024, power=0) == 999
    assert isinstance(_divide_by_power(999, base=1024, power=0), int)


# ------------------------------------------------------------------------------
# Test `fmt_roman()`
# ------------------------------------------------------------------------------


df_fmt_roman = pd.DataFrame({"x": [-1234, 0, 0.4, 0.8, 1, 99, 4500]})


def test_fmt_roman_upper():
    gt = GT(df_fmt_roman).fmt_roman(columns="x")
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == ["MCCXXXIV", "N", "N", "I", "I", "XCIX", "ex terminis"]


def test_fmt_roman_lower():
    gt = GT(df_fmt_roman).fmt_roman(columns="x", case="lower")
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == ["mccxxxiv", "n", "n", "i", "i", "xcix", "ex terminis"]


def test_fmt_roman_float32():
    df = pd.DataFrame({"x": pd.Series([1.5, 4.0, -9.0], dtype="float32")})
    gt = GT(df).fmt_roman(columns="x")
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == ["II", "IV", "IX"]


def test_fmt_roman_bad_case_raises():
    with pytest.raises(ValueError) as exc_info:
        gt = GT(df_fmt_roman).fmt_roman(columns="x", case="case")

    assert "The `case` argument must be either 'upper' or 'lower'" in exc_info.value.args[0]


# ------------------------------------------------------------------------------
# Test `fmt_markdown()`
# ------------------------------------------------------------------------------


def test_fmt_markdown():
    df = pd.DataFrame(
        {
            "x": [
                "**bold** and *italic*",
                "__bold__ and _italic_",
                "<strong>bold</strong> and <em>italic</em>",
                "`code` and [link](www.example.com)",
            ]
        }
    )

    # Expect that the smaller values in `x` are formatted correctly when
    # varying the number of fixed decimal places (`decimals`)
    gt = GT(df).fmt_markdown(columns="x")
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == [
        "<strong>bold</strong> and <em>italic</em>",
        "<strong>bold</strong> and <em>italic</em>",
        "<strong>bold</strong> and <em>italic</em>",
        '<code>code</code> and <a href="www.example.com">link</a>',
    ]


# ------------------------------------------------------------------------------
# Test `data_color()` and util functions
# ------------------------------------------------------------------------------


@pytest.fixture
def df_color():
    df = pd.DataFrame(
        {
            "A": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
            "B": [10, 9, 8, 7, 6, 5, 4, 3, 2, 1],
            "C": ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"],
        }
    )
    return df


@pytest.mark.parametrize(
    "color, x_out",
    [
        ("red", "#FF0000"),
        ("#FFF", "#FFFFFF"),
        ("crimson", "#DC143C"),
        ("SteelBlue", "#4682B4"),
        ("RED", "#FF0000"),
        ("#FFFFFF", "#FFFFFF"),
        ("transparent", "#FFFFFF00"),
    ],
)
def test_html_color(color: str, x_out: str):
    x = _html_color(colors=[color])
    assert x == [x_out]


@pytest.mark.parametrize(
    "color, x_out, alpha",
    [
        ("red", "#FF0000D8", 0.85),
        ("#DEF", "#DDEEFFD8", 0.85),
        ("crimson", "#DC143CD8", 0.85),
        ("SteelBlue", "#4682B4D8", 0.85),
        ("RED", "#FF0000D8", 0.85),
        ("#FFFFFF", "#FFFFFFD8", 0.85),
        ("transparent", "#FFFFFF00", 0.85),
        ("#FFFFFF00", "#FFFFFF00", 0.85),
    ],
)
def test_html_color_with_alpha(color: str, x_out: str, alpha: float):
    x = _html_color(colors=[color], alpha=alpha)
    assert x == [x_out]


def test_fmt_image_single():
    formatter = FmtImage(sep=" ", file_pattern="{}.svg", encode=False)
    res = formatter.to_html("/a")
    dst = formatter.SPAN_TEMPLATE.format(
        '<img src="/a.svg" alt="" style="vertical-align: middle;">'
    )

    assert strip_windows_drive(res) == dst


def test_fmt_image_missing():
    formatter = FmtImage()
    assert formatter.to_html(None) is None

    formatter_pd = FmtImage(pd.DataFrame())
    assert formatter_pd.to_html(pd.NA) is pd.NA


def test_fmt_image_multiple():
    formatter = FmtImage(sep="---", file_pattern="{}.svg", encode=False)
    res = formatter.to_html("/a,/b")
    dst = formatter.SPAN_TEMPLATE.format(
        '<img src="/a.svg" alt="" style="vertical-align: middle;">'
        "---"
        '<img src="/b.svg" alt="" style="vertical-align: middle;">'
    )

    assert strip_windows_drive(res) == dst


def test_fmt_image_encode(tmpdir):
    from base64 import b64encode
    from pathlib import Path

    content = "abc"
    p_svg = Path(tmpdir) / "some.svg"
    p_svg.write_text(content)

    formatter = FmtImage(sep=" ", file_pattern="{}.svg", encode=True)
    res = formatter.to_html(f"{tmpdir}/some")

    b64_content = b64encode(content.encode()).decode()
    img_src = f"data:image/svg+xml;base64,{b64_content}"
    dst = formatter.SPAN_TEMPLATE.format(
        f'<img src="{img_src}" alt="" style="vertical-align: middle;">'
    )

    assert strip_windows_drive(res) == dst


def test_fmt_image_width_height_str():
    formatter = FmtImage(encode=False, width="20px", height="30px")
    res = formatter.to_html("/a")
    dst_img = '<img src="/a" alt="" style="height: 30px;width: 20px;vertical-align: middle;">'
    dst = formatter.SPAN_TEMPLATE.format(dst_img)

    assert strip_windows_drive(res) == dst


def test_fmt_image_height_int():
    formatter = FmtImage(encode=False, height=30)
    res = formatter.to_html("/a")
    dst_img = '<img src="/a" alt="" style="height: 30px;vertical-align: middle;">'
    dst = formatter.SPAN_TEMPLATE.format(dst_img)

    assert strip_windows_drive(res) == dst


def test_fmt_image_width_int():
    formatter = FmtImage(encode=False, width=20)
    res = formatter.to_html("/a")
    dst_img = '<img src="/a" alt="" style="width: 20px;vertical-align: middle;">'
    dst = formatter.SPAN_TEMPLATE.format(dst_img)

    assert strip_windows_drive(res) == dst


@pytest.mark.skipif(sys.platform == "win32", reason="uses linux specific paths")
def test_fmt_image_path():
    formatter = FmtImage(encode=False, path="/a/b")
    res = formatter.to_html("c")
    assert 'src="/a/b/c"' in strip_windows_drive(res)


@pytest.mark.parametrize(
    "url", ["http://posit.co/", "http://posit.co", "https://posit.co/", "https://posit.co"]
)
def test_fmt_image_path_http(url: str):
    formatter = FmtImage(encode=False, height=30, path=url)
    res = formatter.to_html("c")
    dst_img = '<img src="{}/c" alt="" style="height: 30px;vertical-align: middle;">'.format(
        url.removesuffix("/")
    )
    dst = formatter.SPAN_TEMPLATE.format(dst_img)

    assert strip_windows_drive(res) == dst


def test_fmt_icon_one_per_cell():
    df = pd.DataFrame({"x": ["hippo", "burger", "pizza-slice"]})

    gt = GT(df).fmt_icon(columns="x")

    column_vals = _get_column_of_values(gt, column_name="x", context="html")

    for val in column_vals:
        assert bool(re.search("^<span style.*?<svg.*?>.*?</svg></span>$", val))


def test_fmt_icon_two_per_cell():
    df = pd.DataFrame({"x": ["hippo,burger", "pizza-slice,fish"]})

    gt = GT(df).fmt_icon(columns="x")

    column_vals = _get_column_of_values(gt, column_name="x", context="html")

    for val in column_vals:
        assert bool(
            re.search(
                "^<span style.*?<svg.*?>.*?</svg> <svg.*?>.*?</svg></span>$",
                val,
            )
        )


def test_fmt_icon_single_color():
    df = pd.DataFrame({"x": ["hippo"]})

    gt = GT(df).fmt_icon(columns="x", fill_color="red")

    assert 'style="fill:red;' in _get_column_of_values(gt, column_name="x", context="html")[0]


def test_fmt_icon_two_colors():
    df = pd.DataFrame({"x": ["dog,hippo"]})

    gt = GT(df).fmt_icon(columns="x", fill_color={"dog": "red", "hippo": "blue"})

    assert 'style="fill:red;' in _get_column_of_values(gt, column_name="x", context="html")[0]
    assert 'style="fill:blue;' in _get_column_of_values(gt, column_name="x", context="html")[0]


def test_fmt_icon_stroke_width():
    df = pd.DataFrame({"x": ["pizza-slice"]})

    gt_px = GT(df).fmt_icon(columns="x", stroke_width="2px")
    gt_num = GT(df).fmt_icon(columns="x", stroke_width=2)

    column_vals_px = _get_column_of_values(gt_px, column_name="x", context="html")
    column_vals_num = _get_column_of_values(gt_num, column_name="x", context="html")

    assert bool(re.search("stroke-width:2px", column_vals_px[0]))

    assert column_vals_px == column_vals_num


@pytest.mark.parametrize("DF", [pd.DataFrame, pl.DataFrame])
def test_fmt_icon_semantic_by_default(DF):
    # As in R gt, each icon is named after its Font Awesome label
    gt = GT(DF({"x": ["circle-check,circle-xmark"]})).fmt_icon(columns="x")

    val = _get_column_of_values(gt, column_name="x", context="html")[0]

    assert 'aria-label="Circle Check" role="img"' in val
    assert 'aria-label="Circle Xmark" role="img"' in val
    assert "<title>Circle Check</title>" in val
    assert "aria-hidden" not in val


@pytest.mark.parametrize("DF", [pd.DataFrame, pl.DataFrame])
def test_fmt_icon_a11y_decorative_and_none(DF):
    df = DF({"x": ["circle-check"]})

    deco = _get_column_of_values(
        GT(df).fmt_icon(columns="x", a11y="decorative"), column_name="x", context="html"
    )[0]
    none = _get_column_of_values(
        GT(df).fmt_icon(columns="x", a11y="none"), column_name="x", context="html"
    )[0]

    assert 'aria-hidden="true" role="img"' in deco
    assert "aria-label" not in deco and "<title>" not in deco
    assert "aria-" not in none and "role=" not in none and "<title>" not in none


def test_fmt_icon_a11y_invalid_raises():
    with pytest.raises(ValueError, match="`a11y=` must be one of"):
        GT(pd.DataFrame({"x": ["hippo"]})).fmt_icon(columns="x", a11y="sem")


def test_fmt_icon_fill_color():
    df = pd.DataFrame({"x": ["hippo", "fish"]})

    gt = GT(df).fmt_icon(columns="x", fill_color="aqua")

    column_vals = _get_column_of_values(gt, column_name="x", context="html")

    for val in column_vals:
        assert bool(re.search('style="fill:aqua;', val))


def test_fmt_icon_fill_color_dict():
    df = pd.DataFrame({"x": ["hippo", "fish"]})

    gt = GT(df).fmt_icon(columns="x", fill_color={"hippo": "aqua", "fish": "blue"})

    column_vals = _get_column_of_values(gt, column_name="x", context="html")

    assert bool(re.search('style="fill:aqua;', column_vals[0]))
    assert bool(re.search('style="fill:blue;', column_vals[1]))


def test_fmt_icon_fill_color_dict_none():
    df = pd.DataFrame({"x": ["hippo", "fish", "dog"]})

    gt = GT(df).fmt_icon(columns="x", fill_color={"hippo": "aqua", "fish": "blue"})

    column_vals = _get_column_of_values(gt, column_name="x", context="html")

    assert bool(re.search('style="fill:aqua;', column_vals[0]))
    assert bool(re.search('style="fill:blue;', column_vals[1]))
    assert bool(
        re.search(
            'style="fill:currentColor;stroke-width:1px;height:1em;width:1.12em;margin-left:auto;margin-right:auto;position:relative;vertical-align:-0.125em;overflow:visible;">',
            column_vals[2],
        )
    )


def test_fmt_icon_draws_each_icon_once(monkeypatch: pytest.MonkeyPatch):
    from great_tables import _formats

    drawn: list[tuple[str, str | None]] = []
    fa_svg = _formats.fa_svg

    def counting_fa_svg(name: str, **kwargs: Any) -> str:
        drawn.append((name, kwargs["fill"]))
        return fa_svg(name, **kwargs)

    monkeypatch.setattr(_formats, "fa_svg", counting_fa_svg)

    fill_color = {"star": "gold"}
    df = pl.DataFrame({"x": ["star,star", "fish", "star,fish", None] * 5})
    gt = GT(df).fmt_icon("x", fill_color=fill_color)

    column_vals = _get_column_of_values(gt, column_name="x", context="html")

    assert drawn == [("star", "gold"), ("fish", None)]
    assert column_vals[0].count('style="fill:gold;') == 2
    assert column_vals[2].count('style="fill:gold;') == 1
    assert column_vals[2].count('style="fill:currentColor;') == 1

    # A color changed between two renders is used, not the icon drawn before
    fill_color["star"] = "red"

    assert 'style="fill:red;' in _get_column_of_values(gt, column_name="x", context="html")[0]
    assert drawn[2:] == [("star", "red")]

    # A color of a `str` subclass may not be hashable
    class Text(str):
        __hash__ = None

    gt = GT(df).fmt_icon("x", fill_color=Text("red"))

    assert 'style="fill:red;' in _get_column_of_values(gt, column_name="x", context="html")[0]


def test_fmt_icon_changed_options_are_used():
    fmt_icon = FmtIcon()

    assert 'aria-label="Star" role="img"' in fmt_icon.to_html("star")

    fmt_icon.a11y = "decorative"

    assert 'aria-hidden="true" role="img"' in fmt_icon.to_html("star")

    # Equal numbers can be written differently
    fmt_icon.stroke_alpha = 1

    assert "stroke-opacity:1;" in fmt_icon.to_html("star")

    fmt_icon.stroke_alpha = 1.0

    assert "stroke-opacity:1.0;" in fmt_icon.to_html("star")


def test_fmt_icon_str_subclass_options_are_not_reused():
    # A color that is written differently each time
    class Color(str):
        colors = iter(["red", "blue"])

        def __format__(self, format_spec: str) -> str:
            return next(self.colors)

    gt = GT(pl.DataFrame({"x": ["star", "star"]})).fmt_icon("x", stroke_color=Color("red"))

    column_vals = _get_column_of_values(gt, column_name="x", context="html")

    assert "stroke:red;" in column_vals[0]
    assert "stroke:blue;" in column_vals[1]


def test_fmt_icon_str_subclass_names_are_looked_up_again():
    # A name that stops being equal to that of a known icon
    class Icon(str):
        known = True
        __hash__ = str.__hash__

        def __eq__(self, other: object) -> bool:
            return self.known and str.__eq__(self, other)

    icon = Icon("star")
    gt = GT(pd.DataFrame({"x": pd.Series([icon], dtype=object)})).fmt_icon("x")

    assert "<title>Star</title>" in _get_column_of_values(gt, column_name="x", context="html")[0]

    icon.known = False

    with pytest.raises(ValueError, match="does not correspond to a known icon"):
        _get_column_of_values(gt, column_name="x", context="html")


def test_fmt_icon_multiple_attrs():
    df = pd.DataFrame({"x": ["hippo"]})

    gt = GT(df).fmt_icon(
        columns="x",
        height="20px",
        stroke_color="gray",
        stroke_width=2,
        stroke_alpha=0.5,
        fill_color="red",
        fill_alpha=0.25,
        margin_left="3px",
        margin_right="4px",
    )

    assert (
        'style="fill:red;fill-opacity:0.25;stroke:gray;stroke-width:2px;stroke-opacity:0.5;height:20px;width:25px;margin-left:3px;margin-right:4px;position:relative;vertical-align:-0.125em;overflow:visible;"'
        in _get_column_of_values(gt, column_name="x", context="html")[0]
    )


def test_fmt_flag_one_per_cell():
    df = pd.DataFrame({"x": ["FR", "DE", "GB"]})

    gt = GT(df).fmt_flag(columns="x")

    column_vals = _get_column_of_values(gt, column_name="x", context="html")

    for val in column_vals:
        assert bool(re.search("^<span style.*?<svg.*?>.*?</svg></span>$", val))


def test_fmt_flag_na_values(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"x": ["FR", None]})

    gt = GT(df).fmt_flag(columns="x")

    cells = body_cells(gt)

    assert re.search("^<span style.*?<svg.*?>.*?</svg></span>$", cells[0])
    assert cells[1] == "None"


def test_fmt_flag_two_per_cell():
    df = pd.DataFrame({"x": ["FR,DE", "TT,GB"]})

    gt = GT(df).fmt_flag(columns="x")

    column_vals = _get_column_of_values(gt, column_name="x", context="html")

    for val in column_vals:
        assert bool(
            re.search(
                "^<span style.*?<svg.*?>.*?</svg> <svg.*?>.*?</svg></span>$",
                val,
            )
        )


def test_fmt_flag_separator():
    df = pd.DataFrame({"x": ["FR,DE", "TT,GB"]})

    gt = GT(df).fmt_flag(columns="x", sep=" / ")

    column_vals = _get_column_of_values(gt, column_name="x", context="html")

    for val in column_vals:
        assert bool(
            re.search(
                "^<span style.*?<svg.*?>.*?</svg> / <svg.*?>.*?</svg></span>$",
                val,
            )
        )


def test_fmt_flag_title():
    df = pd.DataFrame({"x": ["FIN"]})

    gt_title = GT(df).fmt_flag(columns="x", use_title=True)
    gt_no_title = GT(df).fmt_flag(columns="x", use_title=False)

    column_vals_title = _get_column_of_values(gt_title, column_name="x", context="html")
    column_vals_no_title = _get_column_of_values(gt_no_title, column_name="x", context="html")

    assert bool(re.search("<title>.*?</title>", column_vals_title[0]))
    assert not bool(re.search("<title>.*?</title>", column_vals_no_title[0]))


def test_fmt_flag_mixed_case_type():
    df_1 = pd.DataFrame({"x": ["FR", "DE", "GB", "IT,ES"]})
    df_2 = pd.DataFrame({"x": ["fr", "DEU", "gbr", "IT,esp"]})

    gt_1 = GT(df_1).fmt_flag(columns="x")
    gt_2 = GT(df_2).fmt_flag(columns="x")

    column_vals_1 = _get_column_of_values(gt_1, column_name="x", context="html")
    column_vals_2 = _get_column_of_values(gt_2, column_name="x", context="html")

    assert column_vals_1 == column_vals_2


def test_fmt_flag_height():
    df = pd.DataFrame({"x": ["FR"]})

    gt_px = GT(df).fmt_flag(columns="x", height="20px")
    gt_num = GT(df).fmt_flag(columns="x", height=20)

    column_vals_px = _get_column_of_values(gt_px, column_name="x", context="html")
    column_vals_num = _get_column_of_values(gt_num, column_name="x", context="html")

    assert bool(re.search("height:20px", column_vals_px[0]))

    assert column_vals_px == column_vals_num


@pytest.mark.parametrize(
    "url", ["http://posit.co/", "http://posit.co", "https://posit.co/", "https://posit.co"]
)
def test_fmt_image_http(url: str):
    formatter = FmtImage(encode=False, height=30)
    res = formatter.to_html(url)
    dst_img = '<img src="{}" alt="" style="height: 30px;vertical-align: middle;">'.format(
        url.removesuffix("/")
    )
    dst = formatter.SPAN_TEMPLATE.format(dst_img)

    assert strip_windows_drive(res) == dst


def test_check_colors():
    # Error on more than 3 colors provided
    with pytest.raises(ValueError):
        _check_colors(colors=["red", "blue", "green", "gray"])
    # Error on not passing a list of strings
    with pytest.raises(ValueError):
        _check_colors(colors=[1, 2, 3])  # type: ignore


@pytest.mark.parametrize(
    "src,dst",
    [
        # 1. unit with superscript
        ("m^2", 'm<span style="white-space:nowrap;"><sup style="line-height:0;">2</sup></span>'),
        # 2. unit with subscript
        ("h_0", 'h<span style="white-space:nowrap;"><sub style="line-height:0;">0</sub></span>'),
        # 3. unit with superscript and subscript
        (
            "h_0^3",
            'h<span style="white-space:nowrap;"><sub style="line-height:0;">0</sub></span><span style="white-space:nowrap;"><sup style="line-height:0;">3</sup></span>',
        ),
        # 4. unit with superscript and subscript (using overstriking)
        (
            "h[_0^3]",
            'h<span style="display:inline-block;line-height:1em;text-align:left;font-size:60%;vertical-align:-0.25em;margin-left:0.1em;">3<br>0</span>',
        ),
        # 5. slashed-unit shorthand for a '-1' exponent
        (
            "/s",
            's<span style="white-space:nowrap;"><sup style="line-height:0;">&minus;1</sup></span>',
        ),
        # 6. slashes between units normalized
        (
            "t_0 / t_n",
            't<span style="white-space:nowrap;"><sub style="line-height:0;">0</sub></span>/t<span style="white-space:nowrap;"><sub style="line-height:0;">n</sub></span>',
        ),
        # 7. multiple inline units, separating by a space
        (
            "kg^2 m^-1",
            'kg<span style="white-space:nowrap;"><sup style="line-height:0;">2</sup></span> m<span style="white-space:nowrap;"><sup style="line-height:0;">&minus;1</sup></span>',
        ),
        # 8. use of a number allowed with previous rules
        (
            "10^3 kg^2 m^-1",
            '10<span style="white-space:nowrap;"><sup style="line-height:0;">3</sup></span> kg<span style="white-space:nowrap;"><sup style="line-height:0;">2</sup></span> m<span style="white-space:nowrap;"><sup style="line-height:0;">&minus;1</sup></span>',
        ),
        # 9. use of 'x' preceding number to form scalar multiplier
        (
            "x10^3 kg^2 m^-1",
            '&times;10<span style="white-space:nowrap;"><sup style="line-height:0;">3</sup></span> kg<span style="white-space:nowrap;"><sup style="line-height:0;">2</sup></span> m<span style="white-space:nowrap;"><sup style="line-height:0;">&minus;1</sup></span>',
        ),
        # 10. hyphen is transformed to minus sign when preceding a unit
        (
            "-h^2",
            '−h<span style="white-space:nowrap;"><sup style="line-height:0;">2</sup></span>',
        ),
        # 11. italicization of base unit
        (
            "*m*^2",
            '<em>m</em><span style="white-space:nowrap;"><sup style="line-height:0;">2</sup></span>',
        ),
        # 12. emboldening of base unit
        (
            "**m**^2",
            '<strong>m</strong><span style="white-space:nowrap;"><sup style="line-height:0;">2</sup></span>',
        ),
        # 13. italicizing and emboldening of base unit
        (
            "_**m**_^2",
            '<em><strong>m</strong></em><span style="white-space:nowrap;"><sup style="line-height:0;">2</sup></span>',
        ),
        # 14. styling of subscripts and superscripts
        (
            "h_*0*^**3**",
            'h<span style="white-space:nowrap;"><sub style="line-height:0;"><em>0</em></sub></span><span style="white-space:nowrap;"><sup style="line-height:0;"><strong>3</strong></sup></span>',
        ),
        # 15. transformation of common units from ASCII to preferred form
        ("ug", "µg"),
        # 16. insertion of common symbols and Greek letters via `:[symbol name]:`
        (":angstrom:", "Å"),
        # 17. use of chemical formulas via `%[chemical formula]%`
        (
            "%C6H12O6%",
            'C<span style="white-space:nowrap;"><sub style="line-height:0;">6</sub></span>H<span style="white-space:nowrap;"><sub style="line-height:0;">12</sub></span>O<span style="white-space:nowrap;"><sub style="line-height:0;">6</sub></span>',
        ),
        # 18. Any '<' and '>' characters from input are escaped to prevent HTML rendering as tags
        (
            "m^2 <tag> s_0",
            'm<span style="white-space:nowrap;"><sup style="line-height:0;">2</sup></span> &lt;tag&gt; s<span style="white-space:nowrap;"><sub style="line-height:0;">0</sub></span>',
        ),
    ],
)
def test_fmt_units(src: str, dst: str):
    units_tbl = pl.DataFrame({"units": [src]})
    gt_tbl = GT(units_tbl).fmt_units(columns="units")

    assert dst == _get_column_of_values(gt_tbl, column_name="units", context="html")[0]


# ------------------------------------------------------------------------------
# Test `fmt_nanoplot()`
# ------------------------------------------------------------------------------


def _nanoplot_has_tag_attrs(nanoplot_str: str, tag: str, attrs: list[tuple[str, str]]) -> bool:
    import re

    found: list[bool] = []

    for i, _ in enumerate(attrs):
        attrs_i = attrs[i]
        attr_str = f'{attrs_i[0]}="{attrs_i[1]}"'

        found_i = bool(re.search(f"<{tag}.*?{attr_str}.*?</{tag}>", nanoplot_str))

        found.append(found_i)

    return all(found)


df_fmt_nanoplot_single = pl.DataFrame({"vals": [-5.3, 6.3]})

df_fmt_nanoplot_single_different_scales = pl.DataFrame({"vals": [-5.3, 100.0]})

df_fmt_nanoplot_multi = pl.DataFrame(
    {
        "vals": [
            {"x": [-12.0, -5.0, 6.0, 3.0, 0.0, 8.0, -7.0]},
            {"x": [2, 0, 15, 7, 8, 10, 1, 24, 17, 13, 6]},
        ],
    }
)

df_fmt_nanoplot_multi_different_scales = pl.DataFrame(
    {
        "vals": [
            {"x": [-12.0, -5.0, 6.0, 3.0, 0.0, 8.0, -7.0]},
            {"x": [2, 0, 150, 7, 80, 10, 10, 240, 17, 13, 6]},
        ],
    }
)

FMT_NANOPLOT_CASES: list[dict[str, Any]] = [
    # 1. default case
    dict(),
    # 2. reference line with 0 value
    dict(reference_line=0),
    # 3. reference line using a string
    dict(reference_line="mean"),
    # 4. use of a reference area
    dict(reference_area=[0.1, 5.3]),
    # 5. use of a reference line and a reference area
    dict(reference_line=0, reference_area=[2.3, "max"]),
    # 6. expansion in the y direction using a single value
    dict(expand_y=20),
    # 7. expansion in the y direction using a single value (same as #6)
    dict(expand_y=[20]),
    # 8. expansion in the y direction using two values
    dict(expand_y=[-30, 20]),
    # 9. expansions in the x and y directions
    dict(expand_x=[-30, 20], expand_y=[-30, 20]),
]


# Test category 1: Horizontal line-based nanoplot single values
def test_fmt_nanoplot_single_vals_only_line():
    gt = GT(df_fmt_nanoplot_single).fmt_nanoplot(
        columns="vals",
        plot_type="line",
        **FMT_NANOPLOT_CASES[0],
    )
    res = _get_column_of_values(gt, column_name="vals", context="html")[0]

    assert _nanoplot_has_tag_attrs(
        res,
        tag="line",
        attrs=[
            ("x1", "0.0"),
            ("y1", "65.0"),
            ("stroke", "#4682B4"),
            ("stroke-width", "8"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        res,
        tag="g",
        attrs=[
            ("class", "horizontal-line"),
        ],
    )

    # All other test cases for the horizontal line nanoplot will produce the same output
    # as this previous one (none will error as the non-relevant options are no ops), except
    # that a reference line is drawn when one is given

    for _, params in enumerate(FMT_NANOPLOT_CASES[1:], start=1):
        gt = GT(df_fmt_nanoplot_single).fmt_nanoplot(
            columns="vals",
            plot_type="line",
            **params,
        )
        res_other = _get_column_of_values(gt, column_name="vals", context="html")[0]

        if "reference_line" in params:
            assert '<g class="ref-line">' in res_other
            res_other = re.sub(r'<g class="ref-line">.*?</g>', "", res_other)

        assert res == res_other


# Test category 2: Horizontal bar-based nanoplot single values
def test_fmt_nanoplot_single_vals_only_bar():
    gt = GT(df_fmt_nanoplot_single).fmt_nanoplot(
        columns="vals",
        plot_type="bar",
        **FMT_NANOPLOT_CASES[0],
    )
    res = _get_column_of_values(gt, column_name="vals", context="html")[0]

    assert _nanoplot_has_tag_attrs(
        res,
        tag="rect",
        attrs=[
            ("stroke", "#CC3243"),
            ("stroke-width", "4"),
            ("fill", "#D75A68"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        res,
        tag="rect",
        attrs=[
            ("stroke", "transparent"),
            ("fill", "transparent"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        res,
        tag="text",
        attrs=[
            ("fill", "transparent"),
            ("stroke", "transparent"),
            ("font-size", "30px"),
        ],
    )

    # All other test cases for the horizontal bar nanoplot will produce the same output
    # as this previous one (none will error as the non-relevant options are no ops), except
    # that a reference line is drawn when one is given
    for _, params in enumerate(FMT_NANOPLOT_CASES[1:], start=1):
        gt = GT(df_fmt_nanoplot_single).fmt_nanoplot(
            columns="vals",
            plot_type="bar",
            **params,
        )
        res_other = _get_column_of_values(gt, column_name="vals", context="html")[0]

        if "reference_line" in params:
            assert '<g class="ref-line">' in res_other
            res_other = re.sub(r'<g class="ref-line">.*?</g>', "", res_other)

        assert res == res_other


# Test category 3: Line-based nanoplot, multiple values per row
def test_fmt_nanoplot_multi_vals_line():
    # Subcase with default options
    gt = GT(df_fmt_nanoplot_multi).fmt_nanoplot(
        columns="vals",
        plot_type="line",
        **FMT_NANOPLOT_CASES[0],
    )
    res = _get_column_of_values(gt, column_name="vals", context="html")[0]

    assert _nanoplot_has_tag_attrs(
        res,
        tag="pattern",
        attrs=[
            ("width", "8"),
            ("height", "8"),
            ("patternUnits", "userSpaceOnUse"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        res,
        tag="path",
        attrs=[
            ("class", "area-closed"),
            ("stroke", "transparent"),
            ("stroke-width", "2"),
            ("fill-opacity", "0.7"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        res,
        tag="circle",
        attrs=[
            ("cx", "50.0"),
            ("cy", "115.0"),
            ("r", "10"),
            ("stroke", "#FFFFFF"),
            ("stroke-width", "4"),
            ("fill", "#FF0000"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        res,
        tag="rect",
        attrs=[
            ("x", "0"),
            ("y", "0"),
            ("width", "65"),
            ("height", "130"),
            ("stroke", "transparent"),
            ("stroke-width", "0"),
            ("fill", "transparent"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        res,
        tag="text",
        attrs=[
            ("x", "0"),
            ("y", "19.0"),
            ("fill", "transparent"),
            ("stroke", "transparent"),
            ("font-size", "25"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        res,
        tag="g",
        attrs=[
            ("class", "vert-line"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        res,
        tag="g",
        attrs=[
            ("class", "y-axis-line"),
        ],
    )


# Test category 3: Line-based nanoplot, multiple values per row, use of reference line
def test_fmt_nanoplot_multi_vals_line_ref_line():
    # Subcase with reference line
    gt = GT(df_fmt_nanoplot_multi).fmt_nanoplot(
        columns="vals",
        plot_type="line",
        **FMT_NANOPLOT_CASES[1],
    )
    res = _get_column_of_values(gt, column_name="vals", context="html")[0]

    assert _nanoplot_has_tag_attrs(
        res,
        tag="line",
        attrs=[
            ("class", "ref-line"),
            ("stroke", "#75A8B0"),
            ("stroke-width", "1"),
            ("stroke-dasharray", "4 3"),
            ("stroke-linecap", "round"),
            ("vector-effect", "non-scaling-stroke"),
        ],
    )


# Test category 4: Line-based nanoplot, multiple values per row, use of reference
# line and reference area
def test_fmt_nanoplot_multi_vals_line_ref_line_ref_area():
    gt = GT(df_fmt_nanoplot_multi).fmt_nanoplot(
        columns="vals",
        plot_type="line",
        **FMT_NANOPLOT_CASES[4],
    )
    res = _get_column_of_values(gt, column_name="vals", context="html")[0]

    assert _nanoplot_has_tag_attrs(
        res,
        tag="line",
        attrs=[
            ("class", "ref-line"),
            ("stroke", "#75A8B0"),
            ("stroke-width", "1"),
            ("stroke-dasharray", "4 3"),
            ("stroke-linecap", "round"),
            ("vector-effect", "non-scaling-stroke"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        res,
        tag="path",
        attrs=[
            ("stroke", "transparent"),
            ("stroke-width", "2"),
            ("fill", "#A6E6F2"),
            ("fill-opacity", "0.8"),
        ],
    )


# Test category 5: Bar-based nanoplot, multiple values per row
def test_fmt_nanoplot_multi_vals_bar():
    # Subcase with default options
    gt = GT(df_fmt_nanoplot_multi).fmt_nanoplot(
        columns="vals",
        plot_type="bar",
        **FMT_NANOPLOT_CASES[0],
    )
    res = _get_column_of_values(gt, column_name="vals", context="html")[0]

    assert _nanoplot_has_tag_attrs(
        res,
        tag="rect",
        attrs=[
            ("stroke", "#CC3243"),
            ("stroke-width", "4"),
            ("fill", "#D75A68"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        res,
        tag="rect",
        attrs=[
            ("x", "0"),
            ("y", "0"),
            ("width", "65"),
            ("height", "130"),
            ("stroke", "transparent"),
            ("stroke-width", "0"),
            ("fill", "transparent"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        res,
        tag="text",
        attrs=[
            ("x", "0"),
            ("y", "19.0"),
            ("fill", "transparent"),
            ("stroke", "transparent"),
            ("font-size", "25"),
        ],
    )


# Test category 6: Bar-based nanoplot, multiple values per row, use of reference line
def test_fmt_nanoplot_multi_vals_bar_ref_line():
    gt = GT(df_fmt_nanoplot_multi).fmt_nanoplot(
        columns="vals",
        plot_type="bar",
        **FMT_NANOPLOT_CASES[1],
    )
    res = _get_column_of_values(gt, column_name="vals", context="html")[0]

    assert _nanoplot_has_tag_attrs(
        res,
        tag="line",
        attrs=[
            ("class", "ref-line"),
            ("stroke", "#75A8B0"),
            ("stroke-width", "1"),
            ("stroke-dasharray", "4 3"),
            ("stroke-linecap", "round"),
            ("vector-effect", "non-scaling-stroke"),
        ],
    )


# Test category 7: Bar-based nanoplot, multiple values per row, reference line and reference area
def test_fmt_nanoplot_multi_vals_bar_ref_line_ref_area():
    gt = GT(df_fmt_nanoplot_multi).fmt_nanoplot(
        columns="vals",
        plot_type="bar",
        **FMT_NANOPLOT_CASES[4],
    )
    res = _get_column_of_values(gt, column_name="vals", context="html")[0]

    assert _nanoplot_has_tag_attrs(
        res,
        tag="line",
        attrs=[
            ("class", "ref-line"),
            ("stroke", "#75A8B0"),
            ("stroke-width", "1"),
            ("stroke-dasharray", "4 3"),
            ("stroke-linecap", "round"),
            ("vector-effect", "non-scaling-stroke"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        res,
        tag="path",
        attrs=[
            ("stroke", "transparent"),
            ("stroke-width", "2"),
            ("fill", "#A6E6F2"),
            ("fill-opacity", "0.8"),
        ],
    )


# Test category 8: Scale unaffected by unselected rows for single line plot
def test_fmt_nanoplot_single_vals_same_values_in_selected_rows():
    # All test cases should have the same scale for each plot when their values are the same in
    # in selected rows, ignoring values in unselected rows

    for _, params in enumerate(FMT_NANOPLOT_CASES):
        gt = GT(df_fmt_nanoplot_single).fmt_nanoplot(
            columns="vals",
            plot_type="line",
            rows=[0],
            **params,
        )

        gt_different_scales = GT(df_fmt_nanoplot_single_different_scales).fmt_nanoplot(
            columns="vals",
            plot_type="line",
            rows=[0],
            **params,
        )

        # Compare the fully-rendered SVG output for row 0 from both DataFrames;
        # if scaling incorrectly included the non-selected row, the different
        # values in row 1 would alter the SVG coordinates and break equality
        res = _get_column_of_values(gt, column_name="vals", context="html")[0]
        res_different_scales = _get_column_of_values(
            gt_different_scales, column_name="vals", context="html"
        )[0]
        assert res == res_different_scales


# Test category 9: Scale unaffected by unselected rows for line plot with multiple values
def test_fmt_nanoplot_multiple_vals_same_values_in_selected_rows_with_autoscale():
    # All test cases should have the same scale for each plot when their values are the same in
    # in selected rows and autoscale is used, ignoring values in unselected rows

    for _, params in enumerate(FMT_NANOPLOT_CASES):
        gt = GT(df_fmt_nanoplot_multi).fmt_nanoplot(
            columns="vals",
            plot_type="line",
            rows=[0],
            autoscale=True,
            **params,
        )

        gt_different_scales = GT(df_fmt_nanoplot_multi_different_scales).fmt_nanoplot(
            columns="vals",
            plot_type="line",
            rows=[0],
            autoscale=True,
            **params,
        )

        # Compare the fully-rendered SVG output for row 0 from both DataFrames;
        # if autoscale incorrectly included the non-selected row, the different
        # values in row 1 would change expand_y bounds and alter SVG coordinates
        res = _get_column_of_values(gt, column_name="vals", context="html")[0]
        res_different_scales = _get_column_of_values(
            gt_different_scales, column_name="vals", context="html"
        )[0]
        assert res == res_different_scales


# Test category 10: Line-based nanoplot, multiple values per row, reference line and reference area
def test_fmt_nanoplot_x_y_vals():
    df_fmt_nanoplot_multi_xy = pl.DataFrame(
        {
            "vals": [
                {
                    "x": [6.1, 8.0],
                    "y": [24.2, 28.2],
                },
            ]
        }
    )

    gt = GT(df_fmt_nanoplot_multi_xy).fmt_nanoplot(
        columns="vals",
        plot_type="line",
        **FMT_NANOPLOT_CASES[8],
    )

    res = _get_column_of_values(gt, column_name="vals", context="html")[0]

    assert _nanoplot_has_tag_attrs(
        res,
        tag="path",
        attrs=[
            ("stroke", "transparent"),
            ("stroke-width", "2"),
            ("fill-opacity", "0.7"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        res,
        tag="polyline",
        attrs=[
            ("stroke", "#4682B4"),
            ("stroke-width", "8"),
            ("fill", "none"),
        ],
    )


def test_fmt_nanoplot_accept_pl_uint():
    """
    https://github.com/posit-dev/great-tables/issues/571
    """
    single_vals_df = pl.DataFrame({"bars": [1, 2, 3, 5]})

    # Call `as_raw_html()` to trigger `_generate_nanoplot()` and expose the rendering issue.
    GT(single_vals_df.select("bars").cast(pl.UInt32)).fmt_nanoplot(
        columns="bars", plot_type="bar"
    ).as_raw_html()


@pytest.mark.parametrize(
    "plot_type",
    [
        ("bars"),
        ("abc"),
    ],
)
def test_fmt_nanoplot_raise_implemented_error(plot_type: str):
    with pytest.raises(NotImplementedError) as exc_info:
        GT(df_fmt_nanoplot_single).fmt_nanoplot(columns="vals", plot_type=plot_type)
        assert f"Value received: {plot_type}" in exc_info.value.args[0]


def test_fmt_nanoplot_polars_listcol(snapshot):
    gt = GT(pl.DataFrame({"x": [[1, 2], [3, 4]]})).fmt_nanoplot("x")

    assert_rendered_body(snapshot, gt)


def test_normalize_locale():
    assert _normalize_locale("af-ZA") == "af"


def test_normalize_locale_noops_none():
    assert _normalize_locale(None) is None


def test_normalize_locale_raises():
    with pytest.raises(ValueError) as exc_info:
        _normalize_locale("abcde")

    assert "abcde" in exc_info.value.args[0]


def test_normalize_locale_babel_validation():
    defaults = _locale._get_default_locales_data()
    default_names = [entry["default_locale"] for entry in defaults]

    assert "de-CH" not in default_names
    assert _normalize_locale("de-CH") == "de-CH"


def test_known_locale_is_not_looked_up_again(monkeypatch: pytest.MonkeyPatch):
    from great_tables import _formats

    assert vals.fmt_currency(1234.5, locale="de-DE") == ["&#8364;1.234,50"]

    # From here on, count the reads of the locale tables
    reads: list[str] = []

    def count_reads(name: str) -> None:
        load = getattr(_formats, name)

        def counted() -> Any:
            reads.append(name)
            return load()

        monkeypatch.setattr(_formats, name, counted)

    count_reads("_get_locales_data")
    count_reads("_get_default_locales_data")

    assert vals.fmt_currency(1234.5, locale="de-DE") == ["&#8364;1.234,50"]
    assert reads == []

    # An invalid locale isn't remembered as a known one
    for _ in range(2):
        with pytest.raises(ValueError, match="`NOT-A-LOCALE` is not in the list of locales"):
            vals.fmt_number(1234.5, locale="NOT_A_LOCALE")

    # Non-exact strings (subclasses and UserString) bypass the cache
    class Switching(str):
        current = "de-DE"
        __hash__ = None  # pyright: ignore[reportAssignmentType]

        def replace(self, *args: Any) -> str:
            return self.current

    locale = Switching("de-DE")
    assert vals.fmt_currency(1234.5, locale=locale) == ["&#8364;1.234,50"]

    locale.current = "en-US"
    assert vals.fmt_currency(1234.5, locale=locale) == ["$1,234.50"]

    # The lookup of a locale's marks doesn't need a hash either
    assert _get_locale_sep_mark("zzz", use_seps=True, locale=Switching("de")) == "."
    # (A `UserString` isn't a `str`, though it's read as one)
    user_string: Any = UserString("de-DE")
    assert vals.fmt_currency(1234.5, locale=user_string) == ["&#8364;1.234,50"]


def test_get_locale_sep_mark_lookup():
    # , is the group associated with "ak" locale
    assert _get_locale_sep_mark("zzz", use_seps=True, locale="ak") == ","


def test_get_locale_sep_mark_default_for_none():
    assert _get_locale_sep_mark("zzz", use_seps=True, locale=None) == "zzz"


def test_get_locale_sep_mark_not_use_seps():
    # for some reason, when use seps is false, an empty string is returned
    assert _get_locale_sep_mark("zzz", use_seps=False) == ""


def test_get_locale_sep_mark_no_match_raises():
    with pytest.raises(Exception):
        _get_locale_sep_mark("zzz", use_seps=True, locale="NOT_A_LOCALE")


def test_get_local_dec_mark():
    # france uses a , as a decimal mark (e.g. 1.000,99)
    assert _get_locale_dec_mark("zzz", "fr") == ","


def test_get_locale_dec_mark_default():
    assert _get_locale_dec_mark(default="abc") == "abc"


def test_validate_locales():
    _validate_locale("fr")


def test_validate_locales_raises():
    with pytest.raises(ValueError) as exc_info:
        _validate_locale("NOT_A_LOCALE")

    assert "The normalized locale name `NOT-A-LOCALE`" in exc_info.value.args[0]


def test_get_locale_currency_code():
    assert _get_locale_currency_code("fr") == "EUR"


def test_get_locale_currency_code_default():
    assert _get_locale_currency_code() == "USD"


def test_get_locale_currency_code_no_match_raises():
    with pytest.raises(Exception):
        assert _get_locale_currency_code("NOT_A_LOCALE")


def test_get_currency_str():
    assert _get_currency_str("AED") == "DH"


def test_get_currency_str_no_match_raises():
    with pytest.raises(Exception):
        _get_currency_str("NOT_A_CURRENCY")


@pytest.mark.parametrize(
    "src, fn",
    [
        (1, "fmt_number"),
        (2, "fmt_integer"),
        (3, "fmt_scientific"),
        (4, "fmt_percent"),
        (5, "fmt_currency"),
        (6, "fmt_bytes"),
        ("2023-12-31", "fmt_date"),
        ("12:34:56", "fmt_time"),
        ("2023-12-31 12:34:56", "fmt_datetime"),
    ],
)
def test_fmt_with_locale1(src, fn):
    df = pd.DataFrame({"x": [src]})
    global_locale = local_locale = "en"

    # w/o global locale, w/o local locale => use default locale => "en"
    gt1 = getattr(GT(df), fn)()
    x1 = _get_column_of_values(gt1, column_name="x", context="html")

    # w global locale, w/o local locale => use global locale => "en"
    gt2 = getattr(GT(df, locale=global_locale), fn)()
    x2 = _get_column_of_values(gt2, column_name="x", context="html")

    # w/o global locale, w local locale => use local locale => "en"
    gt3 = getattr(GT(df), fn)(locale=local_locale)
    x3 = _get_column_of_values(gt3, column_name="x", context="html")

    assert x1 == x2 == x3


@pytest.mark.parametrize(
    "src, fn",
    [
        (1, "fmt_number"),
        (2, "fmt_integer"),
        (3, "fmt_scientific"),
        (4, "fmt_percent"),
        (5, "fmt_currency"),
        (6, "fmt_bytes"),
        ("2023-12-31", "fmt_date"),
        ("12:34:56", "fmt_time"),
        ("2023-12-31 12:34:56", "fmt_datetime"),
    ],
)
def test_fmt_with_locale2(src, fn):
    df = pd.DataFrame({"x": [src]})
    global_locale = local_locale = "ja"

    # w global locale, w/o local locale => use global locale => "ja"
    gt1 = getattr(GT(df, locale=global_locale), fn)()
    x1 = _get_column_of_values(gt1, column_name="x", context="html")

    # w/o global locale, w local locale => use local locale => "ja"
    gt2 = getattr(GT(df), fn)(locale=local_locale)
    x2 = _get_column_of_values(gt2, column_name="x", context="html")

    assert x1 == x2


@pytest.mark.parametrize(
    "src, fn",
    [
        (1, "fmt_number"),
        (2, "fmt_integer"),
        (3, "fmt_scientific"),
        (4, "fmt_percent"),
        (5, "fmt_currency"),
        (6, "fmt_bytes"),
        ("2023-12-31", "fmt_date"),
        ("12:34:56", "fmt_time"),
        ("2023-12-31 12:34:56", "fmt_datetime"),
    ],
)
def test_fmt_with_locale3(src, fn):
    df = pd.DataFrame({"x": [src]})
    global_locale, local_locale = "ja", "de"

    # w global locale, w local locale => use local locale => "de"
    gt = getattr(GT(df, locale=global_locale), fn)(locale=local_locale)
    x = _get_column_of_values(gt, column_name="x", context="html")

    gt_de = getattr(GT(df, locale="de"), fn)()
    x_de = _get_column_of_values(gt_de, column_name="x", context="html")

    assert x == x_de


def test_fmt_image_to_latex_warns():
    from great_tables._gt_data import FormatterSkipElement

    formatter = FmtImage(encode=False)
    with pytest.warns(UserWarning, match="fmt_image"):
        result = formatter.to_latex("test.png")
    assert isinstance(result, FormatterSkipElement)


def test_fmt_icon_to_latex_warns():
    from great_tables._formats import FmtIcon
    from great_tables._gt_data import FormatterSkipElement

    formatter = FmtIcon()
    with pytest.warns(UserWarning, match="fmt_icon"):
        result = formatter.to_latex("star")
    assert isinstance(result, FormatterSkipElement)


def test_fmt_flag_to_latex_warns():
    from great_tables._formats import FmtFlag
    from great_tables._gt_data import FormatterSkipElement

    formatter = FmtFlag()
    with pytest.warns(UserWarning, match="fmt_flag"):
        result = formatter.to_latex("US")
    assert isinstance(result, FormatterSkipElement)


def test_validate_n_sigfig_list_raises():
    from great_tables._formats import _validate_n_sigfig

    with pytest.raises(TypeError, match="scalar value"):
        _validate_n_sigfig([3])  # type: ignore[arg-type]


def test_validate_n_sigfig_non_int_raises():
    from great_tables._formats import _validate_n_sigfig

    with pytest.raises(TypeError, match="integer"):
        _validate_n_sigfig(3.5)  # type: ignore[arg-type]


def test_validate_n_sigfig_less_than_one_raises():
    from great_tables._formats import _validate_n_sigfig

    with pytest.raises(ValueError, match="greater than or equal"):
        _validate_n_sigfig(0)


@pytest.mark.parametrize("fmt", [vals.fmt_number, vals.fmt_scientific, vals.fmt_engineering])
@pytest.mark.parametrize("n_sigfig", [0, -1])
def test_fmt_n_sigfig_less_than_one_raises(fmt, n_sigfig):
    # `fmt_number_si()` and `fmt_bytes()` already reject these values; the
    # other `n_sigfig=` formatters must not silently fall back to `decimals=`
    # (for 0) or fail with a format-specifier error (for negative values).
    with pytest.raises(ValueError, match="greater than or equal"):
        fmt([1234.5], n_sigfig=n_sigfig)


@pytest.mark.parametrize(
    "fmt",
    [
        vals.fmt_number,
        vals.fmt_scientific,
        vals.fmt_engineering,
        vals.fmt_number_si,
        vals.fmt_bytes,
    ],
)
def test_fmt_n_sigfig_numpy_integer(fmt):
    # A NumPy integer is a valid `n_sigfig=`, as a Python one is
    assert fmt([1234.5], n_sigfig=np.int64(3)) == fmt([1234.5], n_sigfig=3)


@pytest.mark.parametrize(
    "pattern,context,x_out",
    [
        ("{x}", "html", "1 & 2%"),
        ("{x}", "latex", "1 & 2%"),
        ("({x})", "html", "(1 & 2%)"),
        ("{x} & 5%", "html", "1 & 2% & 5%"),
        # In LaTeX only the pattern's literals are escaped, not the formatted value
        ("{x} & 5%", "latex", r"1 & 2% \& 5\%"),
        ("{x}/{x}", "latex", "1 & 2%/1 & 2%"),
    ],
)
def test_apply_value_pattern(pattern: str, context: str, x_out: str):
    assert _apply_value_pattern("1 & 2%", pattern=pattern, context=context) == x_out


@pytest.mark.parametrize(
    "fmt_method,x_in,fmt_kwargs",
    [
        ("fmt_number", 1.5, {}),
        ("fmt_integer", 2, {}),
        ("fmt_scientific", 12345.0, {}),
        ("fmt_engineering", 12345.0, {}),
        ("fmt_number_si", 1234.0, {}),
        ("fmt_percent", 0.5, {}),
        ("fmt_partsper", 0.001, {}),
        ("fmt_currency", 1.5, {}),
        ("fmt_roman", 4, {}),
        ("fmt_fraction", 1.5, {}),
        ("fmt_index", 3, {}),
        ("fmt_bytes", 2000, {}),
        ("fmt_tf", True, {}),
        ("fmt_date", date(2024, 1, 5), {}),
        ("fmt_duration", 3700, dict(input_units="seconds")),
        ("fmt_passthrough", "a", {}),
        ("fmt_number", float("inf"), {}),
        ("fmt_scientific", float("-inf"), {}),
    ],
)
@pytest.mark.parametrize("context,suffix", [("html", " & 5%"), ("latex", r" \& 5\%")])
def test_fmt_pattern_all_formatters(
    fmt_method: str, x_in: Any, fmt_kwargs: dict[str, Any], context: str, suffix: str
):
    # Every formatter decorates its output with `pattern=`, escaping the literals in LaTeX
    df = pd.DataFrame({"x": [x_in]})
    gt = getattr(GT(df), fmt_method)(columns="x", pattern="{x} & 5%", **fmt_kwargs)
    x = _get_column_of_values(gt, column_name="x", context=context)
    assert x[0].endswith(suffix)
    assert not x[0].startswith(suffix.strip())


def test_fmt_scientific_drop_trailing_zeros():
    df = pd.DataFrame({"x": [1000.0]})
    gt = GT(df).fmt_scientific(columns="x", decimals=3, drop_trailing_zeros=True)
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert "1" in x[0]


def test_fmt_scientific_n_sigfig_keeps_trailing_zeros():
    # With `n_sigfig=`, trailing zeros are significant digits and `drop_trailing_zeros=` is
    # ignored (as documented, and as in gt)
    df = pd.DataFrame({"x": [937.29, 643.0, 2.232, 0.0, -23.24]})
    x_out = ["9.37290E02", "6.43000E02", "2.23200E00", "0.00000E00", "\u22122.32400E01"]

    for drop_trailing_zeros in [True, False]:
        gt = GT(df).fmt_scientific(
            columns="x", n_sigfig=6, drop_trailing_zeros=drop_trailing_zeros, exp_style="E"
        )

        assert _get_column_of_values(gt, column_name="x", context="html") == x_out


# `drop_trailing_dec_mark=False` adds the decimal mark when there are no decimals, as in
# `fmt_number()` and `fmt_engineering()`
@pytest.mark.parametrize(
    "kwargs,x_out",
    [
        ({"decimals": 0}, ["0.E00", "5.E00", "2.E03", "−3.E−07"]),
        ({"n_sigfig": 1}, ["0.E00", "5.E00", "2.E03", "−3.E−07"]),
        ({"decimals": 0, "dec_mark": ","}, ["0,E00", "5,E00", "2,E03", "−3,E−07"]),
        ({"decimals": 0, "force_sign_m": True}, ["0.E00", "+5.E00", "+2.E03", "−3.E−07"]),
        ({"decimals": 1}, ["0.0E00", "5.0E00", "2.0E03", "−3.0E−07"]),
    ],
)
def test_fmt_scientific_keeps_trailing_dec_mark(kwargs: dict[str, Any], x_out: list[str]):
    x = [0, 5, 2000, -3e-7]

    assert vals.fmt_scientific(x, exp_style="E", drop_trailing_dec_mark=False, **kwargs) == x_out


# `drop_trailing_zeros=` must only strip zeros from the decimal part, never from the integer part
# (with `decimals=0` there is no decimal part at all)
@pytest.mark.parametrize(
    "fn,x_in,kwargs,x_out",
    [
        (
            vals.fmt_number,
            [0, 10, 100, 2000, -100],
            dict(decimals=0, drop_trailing_zeros=True),
            ["0", "10", "100", "2,000", "−100"],
        ),
        (
            vals.fmt_number,
            [0, 100, 100.5, 100.25],
            dict(decimals=2, drop_trailing_zeros=True),
            ["0", "100", "100.5", "100.25"],
        ),
        (
            vals.fmt_number,
            [100, 100.5],
            dict(decimals=2, drop_trailing_zeros=True, drop_trailing_dec_mark=False),
            ["100.", "100.5"],
        ),
        (
            vals.fmt_number,
            [100, 100.5],
            dict(decimals=2, drop_trailing_zeros=True, dec_mark=",", sep_mark="."),
            ["100", "100,5"],
        ),
        (
            vals.fmt_percent,
            [1, 0.105],
            dict(decimals=0, drop_trailing_zeros=True),
            ["100%", "10%"],
        ),
        (
            vals.fmt_engineering,
            [0, 10, 100],
            dict(decimals=0, drop_trailing_zeros=True),
            ["0", "10", "100"],
        ),
        (
            vals.fmt_scientific,
            [0, 1.5],
            dict(decimals=0, drop_trailing_zeros=True),
            ["0", "2"],
        ),
        (
            vals.fmt_scientific,
            [0, 1.0, 1.5],
            dict(decimals=2, drop_trailing_zeros=True, dec_mark=","),
            ["0", "1", "1,5"],
        ),
        (
            vals.fmt_number_si,
            [0, 10, 100],
            dict(decimals=0, drop_trailing_zeros=True),
            ["0", "10", "100"],
        ),
        (
            vals.fmt_bytes,
            [0, 100, 10000, 300000],
            dict(decimals=0),
            ["0 B", "100 B", "10 kB", "300 kB"],
        ),
    ],
)
def test_drop_trailing_zeros_keeps_integer_zeros(fn, x_in, kwargs: dict, x_out: list[str]):
    assert fn(x_in, **kwargs) == x_out


# A value that rounds to zero is shown as zero: no minus sign, accounting parentheses or forced
# plus sign (the sign is decided from the rounded value, not the input)
@pytest.mark.parametrize(
    "fn,x_in,kwargs,x_out",
    [
        (vals.fmt_integer, [-0.4, 0.4, -0.6, -0.0], dict(), ["0", "0", "−1", "0"]),
        (vals.fmt_number, [-0.001, -0.006, -0.0], dict(decimals=2), ["0.00", "−0.01", "0.00"]),
        (vals.fmt_number, [-0.001, -0.006], dict(decimals=2, accounting=True), ["0.00", "(0.01)"]),
        (vals.fmt_number, [0.001, -0.001], dict(decimals=2, force_sign=True), ["0.00", "0.00"]),
        (vals.fmt_number, [-0.001], dict(decimals=2, compact=True), ["0.00"]),
        # With significant figures, a nonzero value never rounds to zero
        (vals.fmt_number, [-0.001], dict(n_sigfig=2), ["−0.0010"]),
        (vals.fmt_currency, [-0.001], dict(currency="USD"), ["$0.00"]),
        (vals.fmt_currency, [-0.001], dict(currency="USD", accounting=True), ["$0.00"]),
        (vals.fmt_currency, [0.001], dict(currency="USD", force_sign=True), ["$0.00"]),
        (vals.fmt_percent, [-0.00001], dict(decimals=1), ["0.0%"]),
        (vals.fmt_percent, [-0.00001], dict(decimals=1, accounting=True), ["0.0%"]),
        (vals.fmt_partsper, [-1e-7], dict(), ["0.00‰"]),
        (vals.fmt_number_si, [-1e-40], dict(unit="g"), ["0.00 g"]),
        # Non-finite values keep their sign
        (vals.fmt_number, [float("-inf")], dict(), ["−inf"]),
        (vals.fmt_number, [float("inf")], dict(force_sign=True), ["+inf"]),
    ],
)
def test_value_rounding_to_zero_has_no_sign(fn, x_in, kwargs: dict, x_out: list[str]):
    assert fn(x_in, **kwargs) == x_out


def test_fmt_scientific_force_sign_m_positive():
    df = pd.DataFrame({"x": [12345.0]})
    gt = GT(df).fmt_scientific(columns="x", decimals=2, force_sign_m=True)
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert "+" in x[0]


def test_fmt_scientific_force_sign_n_x10n():
    df = pd.DataFrame({"x": [12345.0]})
    gt = GT(df).fmt_scientific(columns="x", decimals=2, force_sign_n=True)
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert "+" in x[0]


def test_fmt_integer_compact():
    df = pd.DataFrame({"x": [1234567, 1000, -5000000]})
    gt = GT(df).fmt_integer(columns="x", compact=True)
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert len(x) == 3
    assert any(c in x[0] for c in ["M", "K", "B"])


def test_fmt_fns_non_callable_raises():
    df = pd.DataFrame({"x": [1, 2, 3]})
    with pytest.raises(TypeError, match="callable"):
        GT(df).fmt(columns="x", fns=42)


def test_fmt_bytes_n_sigfig():
    df = pd.DataFrame({"x": [1536000]})
    gt = GT(df).fmt_bytes(columns="x", n_sigfig=3)
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert len(x) == 1
    assert "B" in x[0] or "b" in x[0].lower()


def test_fmt_bytes_na_value(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"x": [1536, None]})
    gt = GT(df).fmt_bytes(columns="x")
    assert body_cells(gt) == ["1.5 kB", "None"]


def test_fmt_partsper_na_value(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"x": [0.0015, None]})
    gt = GT(df).fmt_partsper(columns="x")
    assert body_cells(gt) == ["1.50‰", "None"]


def test_fmt_roman_na_value(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"x": [4, None]})
    gt = GT(df).fmt_roman(columns="x")
    assert body_cells(gt) == ["IV", "None"]


@pytest.mark.parametrize(
    "fmt_method", ["fmt_bytes", "fmt_partsper", "fmt_roman", "fmt_date", "fmt_datetime"]
)
def test_fmt_all_missing_column(frame_constructor: DataFrameConstructor, fmt_method: str):
    # A column of only missing values has its own dtype: pandas `object`, polars `Null`, pyarrow
    # `null`
    df = frame_constructor({"x": [None]})
    gt = getattr(GT(df), fmt_method)(columns="x")
    assert body_cells(gt) == ["None"]


def test_get_duration_patterns_hyphen_locale():
    from great_tables._formats import _get_duration_patterns

    result = _get_duration_patterns("fr-FR", "wide")
    # Either finds patterns or returns None (just ensure no error is raised)
    assert result is None or isinstance(result, dict)


def test_get_duration_patterns_unknown_locale_returns_none():
    from great_tables._formats import _get_duration_patterns

    result = _get_duration_patterns("xx-FAKE", "narrow")
    assert result is None


@pytest.mark.parametrize(
    "locale, minutes",
    [
        ("pl", ["0 minut", "1 minuta", "3 minuty", "5 minut", "22 minuty"]),
        ("ru", ["0 минут", "1 минута", "3 минуты", "5 минут", "22 минуты"]),
        ("cs", ["0 minut", "1 minuta", "3 minuty", "5 minut", "22 minut"]),
        # Zero is singular
        ("fr", ["0 minute", "1 minute", "3 minutes", "5 minutes", "22 minutes"]),
        ("de-AT", ["0 Minuten", "1 Minute", "3 Minuten", "5 Minuten", "22 Minuten"]),
    ],
)
def test_fmt_duration_wide_uses_the_plural_forms_of_the_locale(locale: str, minutes: list[str]):
    res = vals.fmt_duration(
        [0, 1, 3, 5, 22],
        input_units="minutes",
        output_units="minutes",
        duration_style="wide",
        locale=locale,
    )

    assert [x.replace("\xa0", " ") for x in res] == minutes


def test_fmt_duration_wide_every_locale():
    from great_tables._formats import _get_locales_list

    for locale in _get_locales_list():
        res = vals.fmt_duration([5], input_units="minutes", duration_style="wide", locale=locale)
        assert res[0]


def test_fmt_duration_invalid_trim_zero_units_raises():
    df = pd.DataFrame({"x": [3600.0]})
    with pytest.raises(ValueError, match="trim_zero_units"):
        GT(df).fmt_duration(columns="x", trim_zero_units="wrong_str")


def test_fmt_duration_narrow_style():
    df = pd.DataFrame({"x": [3661.0]})
    gt = GT(df).fmt_duration(columns="x", input_units="seconds", duration_style="narrow")
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert len(x) == 1
    assert x[0] is not None


def test_fmt_duration_zero_value_trim():
    df = pd.DataFrame({"x": [0.0]})
    gt = GT(df).fmt_duration(columns="x", input_units="seconds", trim_zero_units=True)
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert len(x) == 1


def test_trim_duration_parts_empty_list():
    from great_tables._formats import _trim_duration_parts

    result = _trim_duration_parts([], ["leading"])
    assert result == []


def test_fmt_nanoplot_non_string_columns_raises():
    df = pd.DataFrame({"x": [[1, 2, 3], [4, 5, 6]]})
    with pytest.raises(NotImplementedError, match="single column name"):
        GT(df).fmt_nanoplot(columns=["x", "x"])


def test_fmt_nanoplot_invalid_plot_type_raises():
    df = pd.DataFrame({"x": [[1, 2, 3], [4, 5, 6]]})
    with pytest.raises(NotImplementedError, match="plot_type"):
        GT(df).fmt_nanoplot(columns="x", plot_type="invalid_plot_type")


def test_process_time_stream():
    from great_tables._formats import _process_time_stream

    day_us = 86_400 * 1_000_000
    result = _process_time_stream("2024-01-01; 2024-01-02T06:00; 2024-01-03 12:00")
    assert [(val - result[0]) / day_us for val in result] == [0.0, 1.25, 2.5]


def test_process_time_stream_comma_sep():
    from great_tables._formats import _process_time_stream

    day_us = 86_400 * 1_000_000
    # (an `NA` is a missing value, and an empty value isn't one)
    result = _process_time_stream("2024-01-01, NA,2024-01-03,")
    assert len(result) == 3
    assert math.isnan(result[1])
    assert result[2] - result[0] == 2 * day_us


def test_fmt_number_si_latex_pattern():
    df = pd.DataFrame({"x": [1234567.0]})
    gt = GT(df).fmt_number_si(columns="x", pattern="Value: {x}")
    x = _get_column_of_values(gt, column_name="x", context="latex")
    assert len(x) == 1
    assert "Value" in x[0]


@pytest.mark.parametrize(
    "fmt_kwargs,x_in,x_out",
    [
        (
            dict(decimals=1),
            [999.94, 999.96, 999960, -999960],
            ["999.9", "1.0 k", "1.0 M", "−1.0 M"],
        ),
        (dict(decimals=1), [0.99996], ["1.0"]),
        (dict(n_sigfig=3), [999.4, 999.6], ["999", "1.00 k"]),
        (dict(decimals=2, prefix_mode="decimal"), [9.9996, 99.996], ["1.00 da", "1.00 h"]),
        (dict(decimals=1), [1e-40], ["0.0"]),
        # Carries from the zepto prefix (where rebuilding the value used to fall short of 1e-18)
        (dict(decimals=2), [9.99995e-19, 9.9996e-19], ["1.00 a", "999.96 z"]),
        # Values that round up with `n_sigfig=` carry to exactly 1 of the next prefix
        (dict(n_sigfig=1), [9.6e-19], ["1 a"]),
        (dict(n_sigfig=4), [0.99996], ["1.000"]),
        (dict(n_sigfig=2, prefix_mode="decimal"), [9.96, 0.996], ["1.0 da", "1.0"]),
    ],
)
def test_fmt_number_si_rounding_carries_into_next_prefix(
    fmt_kwargs: dict[str, Any], x_in: list[float], x_out: list[str]
):
    # Values that round up to the next prefix should use that prefix (`1.0 k`), not
    # `1,000.0`
    df = pd.DataFrame({"x": x_in})
    gt = GT(df).fmt_number_si(columns="x", **fmt_kwargs)
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == x_out


@pytest.mark.parametrize(
    "exp,si_table,next_prefix",
    [
        (0, _SI_PREFIXES_ENGINEERING, (3, "k")),
        (3, _SI_PREFIXES_ENGINEERING, (6, "M")),
        (-3, _SI_PREFIXES_ENGINEERING, (0, "")),
        (-21, _SI_PREFIXES_ENGINEERING, (-18, "a")),
        (30, _SI_PREFIXES_ENGINEERING, None),
        (0, _SI_PREFIXES_DECIMAL, (1, "da")),
        (-1, _SI_PREFIXES_DECIMAL, (0, "")),
        (-3, _SI_PREFIXES_DECIMAL, (-2, "c")),
        (2, _SI_PREFIXES_DECIMAL, (3, "k")),
        (30, _SI_PREFIXES_DECIMAL, None),
    ],
)
def test_get_next_si_prefix(exp: int, si_table: list, next_prefix: tuple[int, str] | None):
    assert _get_next_si_prefix(exp, si_table=si_table) == next_prefix


@pytest.mark.parametrize(
    "scaled_value,threshold,decimals,n_sigfig,x_out",
    [
        (999.995, 1000, 2, None, True),
        (999.994, 1000, 2, None, False),
        (-999.995, 1000, 2, None, True),
        (999.5, 1000, 0, 3, True),
        (999.4, 1000, 2, 3, False),
        (1023.5, 1024, 0, None, True),
        (9.96, 10, 1, None, True),
        (0.0, 1000, 2, None, False),
    ],
)
def test_rounds_up_to(
    scaled_value: float, threshold: float, decimals: int, n_sigfig: int | None, x_out: bool
):
    result = _rounds_up_to(scaled_value, threshold=threshold, decimals=decimals, n_sigfig=n_sigfig)
    assert result is x_out


def test_fmt_partsper_latex_pattern():
    df = pd.DataFrame({"x": [0.001]})
    gt = GT(df).fmt_partsper(columns="x", pattern="({x})")
    x = _get_column_of_values(gt, column_name="x", context="latex")
    assert len(x) == 1
    assert "(" in x[0]


def test_fmt_tf_invalid_tf_style_raises():
    df = pl.DataFrame({"x": [True, False]})
    with pytest.raises(ValueError, match="Invalid `tf_style`"):
        GT(df).fmt_tf(columns="x", tf_style="invalid-style").as_raw_html()


def test_fmt_image_get_mime_type_svg():
    from great_tables._formats import FmtImage

    assert FmtImage._get_mime_type("image.svg") == "image/svg+xml"


def test_fmt_image_uppercase_extension(tmp_path: Path):
    files = ["logo.SVG", "photo.JPG", "plot.PNG"]
    for file in files:
        (tmp_path / file).write_bytes(b"image")

    gt = GT(pl.DataFrame({"x": files})).fmt_image("x", path=tmp_path)

    mime_types = [re.findall(r'src="data:(.*?);base64,', cell) for cell in body_cells(gt)]
    assert mime_types == [["image/svg+xml"], ["image/jpeg"], ["image/png"]]


def test_fmt_image_get_mime_type_jpg():
    from great_tables._formats import FmtImage

    assert FmtImage._get_mime_type("image.jpg") == "image/jpeg"


def test_fmt_image_get_mime_type_png():
    from great_tables._formats import FmtImage

    assert FmtImage._get_mime_type("image.png") == "image/png"


def test_format_number_for_duration_thousands():
    from great_tables._formats import _format_number_for_duration

    result = _format_number_for_duration(1234, ",")
    assert "1" in result and "234" in result


def test_format_number_for_duration_no_sep():
    from great_tables._formats import _format_number_for_duration

    result = _format_number_for_duration(42, ",")
    assert result == "42"


def test_fmt_duration_wide_style():
    df = pd.DataFrame({"x": [3661.0]})
    gt = GT(df).fmt_duration(columns="x", input_units="seconds", duration_style="wide")
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert len(x) == 1
    assert x[0] is not None


def test_fmt_duration_iso_style():
    df = pd.DataFrame({"x": [3661.0]})
    gt = GT(df).fmt_duration(columns="x", input_units="seconds", duration_style="iso")
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert len(x) == 1
    assert x[0] is not None


def test_fmt_duration_colon_sep_style():
    df = pd.DataFrame({"x": [3661.0]})
    gt = GT(df).fmt_duration(columns="x", input_units="seconds", duration_style="colon-sep")
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert len(x) == 1
    assert x[0] is not None


def test_fmt_duration_max_output_units():
    df = pd.DataFrame({"x": [7384.0]})
    gt = GT(df).fmt_duration(columns="x", input_units="seconds", max_output_units=2)
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert len(x) == 1


def test_fmt_duration_force_sign():
    df = pd.DataFrame({"x": [3661.0]})
    gt = GT(df).fmt_duration(columns="x", input_units="seconds", force_sign=True)
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert "+" in x[0]


def test_fmt_duration_invalid_max_output_units_raises():
    df = pd.DataFrame({"x": [3661.0]})
    with pytest.raises(ValueError, match="max_output_units"):
        GT(df).fmt_duration(columns="x", input_units="seconds", max_output_units=0)


def test_tfmap_from_list_one_color():
    from great_tables._formats import TfMap

    m = TfMap.from_list(["red"])
    assert m.true_color == "red"
    assert m.false_color == "red"
    assert m.na_color is None


def test_tfmap_from_list_three_colors():
    from great_tables._formats import TfMap

    m = TfMap.from_list(["red", "blue", "gray"])
    assert m.true_color == "red"
    assert m.false_color == "blue"
    assert m.na_color == "gray"


def test_tfmap_from_list_too_many_raises():
    from great_tables._formats import TfMap

    with pytest.raises(ValueError, match="1-3 elements"):
        TfMap.from_list(["red", "blue", "gray", "green"])


def test_tfmap_get_color_na_value():
    from great_tables._formats import TfMap
    import math

    df = pl.DataFrame({"x": [True, False]})
    data = GT(df)._build_data("html")
    m = TfMap(true_color="green", false_color="red", na_color="yellow")
    result = m.get_color(None, data)
    assert result == "yellow"


def test_tfmap_get_color_invalid_type_raises():
    from great_tables._formats import TfMap

    df = pl.DataFrame({"x": [True]})
    data = GT(df)._build_data("html")
    m = TfMap(true_color="green", false_color="red")
    with pytest.raises(TypeError, match="Unexpected value type"):
        m.get_color("not-a-bool", data)


def test_tfmap_get_color_strict_none_raises():
    from great_tables._formats import TfMap

    df = pl.DataFrame({"x": [True]})
    data = GT(df)._build_data("html")
    m = TfMap(true_color=None, false_color="red")
    with pytest.raises(ValueError, match="No style defined"):
        m.get_color(True, data, strict=True)


def test_fmt_duration_with_locale():
    df = pd.DataFrame({"x": [3661.0]})
    gt = GT(df).fmt_duration(columns="x", input_units="seconds", duration_style="wide", locale="fr")
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert len(x) == 1
    assert x[0] is not None


def test_fmt_duration_negative_value():
    df = pd.DataFrame({"x": [-3661.0]})
    gt = GT(df).fmt_duration(columns="x", input_units="seconds")
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert len(x) == 1


def test_fmt_duration_timedelta_input():
    from datetime import timedelta

    df = pd.DataFrame({"x": [timedelta(seconds=3661)]})
    gt = GT(df).fmt_duration(columns="x")
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert len(x) == 1
    assert x[0] is not None


@pytest.mark.parametrize(
    "duration_style,x_out",
    [
        ("narrow", ["\\textless{}1s", "1m 30s"]),
        ("wide", ["\\textless{}1 second", "1 minute 30 seconds"]),
    ],
)
def test_fmt_duration_latex_less_than(duration_style: str, x_out: list[str]):
    df = pd.DataFrame({"x": [0.5, 90.0]})
    gt = GT(df).fmt_duration(columns="x", input_units="seconds", duration_style=duration_style)
    x = _get_column_of_values(gt, column_name="x", context="latex")
    assert x == x_out


def test_context_exp_str_else_branch():
    from great_tables._formats import _context_exp_str

    # A completely unrecognized exp_style hits the else branch → returns "E"
    result = _context_exp_str("ZZZZ", context="html")
    assert result == "E"


def test_resolve_locale_und_maps_to_en():
    from great_tables._formats import _resolve_locale

    # "und" (undetermined) locale should map to "en"
    result = _resolve_locale(None, "und")
    assert result == "en"


def test_listify_none_calls_default():
    from great_tables._formats import _listify

    result = _listify(None, lambda: [1, 2, 3])
    assert result == [1, 2, 3]


def test_listify_scalar_wraps_in_list():
    from great_tables._formats import _listify

    result = _listify(42, lambda: [])
    assert result == [42]


def test_listify_list_returns_as_is():
    from great_tables._formats import _listify

    result = _listify([1, 2, 3], lambda: [])
    assert result == [1, 2, 3]


def test_context_exp_marks_latex_branch():
    from great_tables._formats import _context_exp_marks

    marks = _context_exp_marks("latex")
    assert "textsuperscript" in marks[0]


def test_context_exp_marks_other_branch():
    from great_tables._formats import _context_exp_marks

    marks = _context_exp_marks("rtf")
    assert marks == [" × 10^", ""]


def test_fmt_nanoplot_latex_raises():
    df = pl.DataFrame({"vals": [[1.0, 2.0, 3.0]]})
    gt = GT(df).fmt_nanoplot(columns="vals")
    with pytest.raises(NotImplementedError, match="not supported in LaTeX"):
        _get_column_of_values(gt, column_name="vals", context="latex")


def test_fmt_nanoplot_na_value_returns_na():
    df = pl.DataFrame({"vals": [[1.0, 2.0], None]})
    gt = GT(df).fmt_nanoplot(columns="vals")
    result = _get_column_of_values(gt, column_name="vals", context="html")
    # First row is a nanoplot SVG; second row is NA and passes through (no SVG)
    assert "<svg" in result[0]
    assert "<svg" not in str(result[1])


def test_fmt_nanoplot_autoscale_no_rows():
    # autoscale=True with rows=None (default)
    df = pl.DataFrame({"vals": [[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]]})
    gt = GT(df).fmt_nanoplot(columns="vals", autoscale=True)
    result = _get_column_of_values(gt, column_name="vals", context="html")
    assert "<svg" in result[0]
    assert "<svg" in result[1]


@pytest.mark.parametrize(
    "cells, options",
    [
        ([[5, 5, 5], [5, None, 5]], {"autoscale": True}),
        ([[0, 0]], {"autoscale": True}),
        ([[5, 5]], {"expand_y": [5, 5]}),
        ([{"x": [2], "y": [1]}], {}),
        ([{"x": [2, 2], "y": [1, 1]}], {}),
    ],
)
def test_fmt_nanoplot_same_values(cells, options):
    """Values that are all the same are drawn in the middle, not at random positions."""
    gt = GT(pl.DataFrame({"vals": cells})).fmt_nanoplot("vals", **options)
    html = gt.with_id("t").as_raw_html()

    assert {float(y) for y in re.findall(r'<circle cx="[^"]+" cy="([^"]+)"', html)} == {65}
    assert gt.with_id("t").as_raw_html() == html


def test_fmt_nanoplot_autoscale_dict_with_xy():
    # autoscale=True with dict {"x": [...], "y": [...]} extracts "y" values
    df = pl.DataFrame({"vals": [{"x": [1.0, 2.0, 3.0], "y": [4.0, 5.0, 6.0]}]})
    gt = GT(df).fmt_nanoplot(columns="vals", autoscale=True)
    result = _get_column_of_values(gt, column_name="vals", context="html")
    assert "<svg" in result[0]


def test_fmt_time_invalid_time_style_raises():
    # ValueError when time_style is not a valid value
    import pytest

    df = pd.DataFrame({"x": ["10:59:59"]})
    with pytest.raises(ValueError, match="time_style must be one of"):
        GT(df).fmt_time(columns="x", time_style="invalid_style").as_raw_html()


def test_fmt_units_na_value_returns_na(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"units": ["m^2", None]})
    gt = GT(df).fmt_units(columns="units")
    assert body_cells(gt) == [
        'm<span style="white-space:nowrap;"><sup style="line-height:0;">2</sup></span>',
        "None",
    ]


def test_fmt_units_custom_pattern():
    # fmt_units applies pattern when pattern != "{x}"
    df = pl.DataFrame({"units": ["m^2"]})
    gt = GT(df).fmt_units(columns="units", pattern="({x})")
    result = _get_column_of_values(gt, column_name="units", context="html")
    assert result[0].startswith("(") or "(" in result[0]


def test_fmt_units_latex():
    df = pl.DataFrame({"units": ["kg m^-3"]})
    gt = GT(df).fmt_units(columns="units", pattern="{x} & more")
    result = _get_column_of_values(gt, column_name="units", context="latex")

    assert result == ["kg m\\textsuperscript{\\ensuremath{-}3} \\& more"]


def test_fmt_units_converts_each_unit_once(monkeypatch: pytest.MonkeyPatch):
    from great_tables import _helpers

    converted = []
    define_units = _helpers.define_units

    def counting_define_units(units_notation: str):
        converted.append(units_notation)
        return define_units(units_notation)

    monkeypatch.setattr(_helpers, "define_units", counting_define_units)

    class Unhashable(str):
        __hash__ = None  # pyright: ignore

    units = ["m^2", "s^-1", Unhashable("m^2")] * 20
    df = pd.DataFrame({"units": pd.Series(units, dtype=object)})
    gt = GT(df).fmt_units(columns="units")

    # HTML and LaTeX output each have their own text
    html = _get_column_of_values(gt, column_name="units", context="html")
    assert sorted(converted) == ["m^2", "s^-1"]
    latex = _get_column_of_values(gt, column_name="units", context="latex")
    assert sorted(converted) == ["m^2", "m^2", "s^-1", "s^-1"]

    assert html[:3] == [
        'm<span style="white-space:nowrap;"><sup style="line-height:0;">2</sup></span>',
        's<span style="white-space:nowrap;"><sup style="line-height:0;">&minus;1</sup></span>',
        html[0],
    ]
    assert latex[:3] == [
        "m\\textsuperscript{2}",
        "s\\textsuperscript{\\ensuremath{-}1}",
        latex[0],
    ]


def test_fmt_units_as_latex_has_no_html():
    df = pl.DataFrame({"units": ["kg m^-3"]})
    latex = (
        GT(df)
        .fmt_units(columns="units")
        .cols_label(units="Density ({{kg m^-3}})")
        .tab_spanner(label="Rate ({{s^-1}})", columns="units")
        .as_latex()
    )

    assert "<span" not in latex
    assert "Density (kg m\\textsuperscript{\\ensuremath{-}3})" in latex
    assert "Rate (s\\textsuperscript{\\ensuremath{-}1})" in latex
    assert "\nkg m\\textsuperscript{\\ensuremath{-}3} \\\\" in latex


_NOT_NUMBERS = [
    "abc",
    True,
    date(2024, 3, 5),
    datetime(2024, 3, 5, 14, 30),
    time(14, 30),
    timedelta(hours=2),
]
_NOT_STRINGS = [
    12,
    1234.5,
    True,
    date(2024, 3, 5),
    datetime(2024, 3, 5, 14, 30),
    time(14, 30),
    timedelta(hours=2),
]


@pytest.mark.parametrize(
    "fmt_method, kwargs, values",
    [
        *[
            (fmt_method, {}, _NOT_NUMBERS)
            for fmt_method in [
                "fmt_number",
                "fmt_integer",
                "fmt_scientific",
                "fmt_engineering",
                "fmt_number_si",
                "fmt_percent",
                "fmt_partsper",
                "fmt_currency",
                "fmt_roman",
                "fmt_fraction",
                "fmt_index",
                "fmt_bytes",
            ]
        ],
        *[
            (fmt_method, {}, _NOT_STRINGS)
            for fmt_method in [
                "fmt_chem",
                "fmt_url",
                "fmt_email",
                "fmt_units",
                "fmt_image",
                "fmt_flag",
                "fmt_icon",
            ]
        ],
        (
            "fmt_duration",
            {"input_units": "hours"},
            ["abc", True, date(2024, 3, 5), datetime(2024, 3, 5, 14, 30), time(14, 30)],
        ),
        ("fmt_date", {}, [12, 1234.5, True, time(14, 30), timedelta(hours=2)]),
        ("fmt_time", {}, [12, 1234.5, True, date(2024, 3, 5), timedelta(hours=2)]),
        (
            "fmt_datetime",
            {},
            [12, 1234.5, True, date(2024, 3, 5), time(14, 30), timedelta(hours=2)],
        ),
        (
            "fmt_tf",
            {},
            [12, 1234.5, "abc", date(2024, 3, 5), time(14, 30), timedelta(hours=2)],
        ),
        (
            "fmt_nanoplot",
            {},
            [True, date(2024, 3, 5), datetime(2024, 3, 5, 14, 30), timedelta(hours=2)],
        ),
    ],
)
def test_fmt_leaves_incompatible_values_unformatted(
    frame_constructor: DataFrameConstructor, fmt_method: str, kwargs: dict[str, Any], values: list
):
    for value in values:
        df = frame_constructor({"x": [value]})
        gt = getattr(GT(df), fmt_method)(columns="x", **kwargs)

        assert body_cells(gt) == body_cells(GT(df)), f"{fmt_method}() formatted {value!r}"


def test_fmt_number_formats_only_the_numbers_of_a_mixed_column():
    df = pd.DataFrame({"x": [1234.5, "abc", True, None, Decimal("12.5"), np.int64(3)]})
    gt = GT(df).fmt_number(columns="x", decimals=1)

    assert body_cells(gt) == ["1,234.5", "abc", "True", "None", "12.5", "3.0"]


def test_fmt_date_formats_only_the_dates_of_a_mixed_column():
    df = pd.DataFrame({"x": [date(2024, 3, 5), "2024-03-06", 42, datetime(2024, 3, 7, 9)]})
    gt = GT(df).fmt_date(columns="x", date_style="iso")

    assert body_cells(gt) == ["2024-03-05", "2024-03-06", "42", "2024-03-07"]


def test_fmt_nanoplot_leaves_incompatible_values_out_of_the_shared_scale():
    # Box plots share a scale computed from all of the targeted cells
    df = pd.DataFrame({"x": [[1, 2, 3], date(2024, 3, 5), "4 5 6"]})
    gt = GT(df).fmt_nanoplot(columns="x", plot_type="boxplot")

    cells = body_cells(gt)
    assert cells[0].startswith("<div><svg") and cells[2].startswith("<div><svg")
    assert cells[1] == "2024-03-05"


def test_fmt_skips_incompatible_values_but_still_raises_on_invalid_ones():
    # A string is a compatible value for `fmt_date()`, so one that isn't a date is an error
    with pytest.raises(ValueError, match="Invalid isoformat string"):
        GT(pl.DataFrame({"x": ["abc"]})).fmt_date(columns="x").as_raw_html()


def test_fmt_skipping_incompatible_values_keeps_an_earlier_format():
    df = pl.DataFrame({"x": [1.5, 2.25]})
    gt = GT(df).fmt_number(columns="x", decimals=3).fmt_date(columns="x")

    assert body_cells(gt) == ["1.500", "2.250"]


def test_format_number_fixed_decimals_string_value():
    # cast string to float when value is a string
    result = _format_number_fixed_decimals(value="42.5", decimals=2)
    assert result == "42.50"


def test_format_number_fixed_decimals_exponential():
    # expand exponential notation for very large numbers
    result = _format_number_fixed_decimals(value=1e20, decimals=2)
    # Should contain the fully expanded number (no 'e')
    assert "e" not in result
    assert "E" not in result


def test_fmt_tf_latex_with_custom_pattern():
    # escape LaTeX pattern when context == "latex" and pattern != "{x}"
    df = pl.DataFrame({"flag": [True, False]})
    gt = GT(df).fmt_tf(columns="flag", pattern="[{x}]")
    result = _get_column_of_values(gt, column_name="flag", context="latex")
    assert "[true]" in result[0] or "[" in result[0]
    assert "[false]" in result[1] or "[" in result[1]


def test_fmt_tf_latex_escapes_custom_text():
    df = pl.DataFrame({"flag": [True, False, None]})
    gt = GT(df).fmt_tf(columns="flag", true_val="Q&A", false_val="50%", na_val="#N/A")
    result = _get_column_of_values(gt, column_name="flag", context="latex")
    assert result == [r"Q\&A", r"50\%", r"\#N/A"]


def test_fmt_image_polars_expr_raises():
    # NotImplementedError when polars expr passed to non-column params
    import polars as pl

    df = pl.DataFrame({"path": ["/some/file.png"]})
    with pytest.raises(NotImplementedError, match="fmt_image currently does not support"):
        GT(df).fmt_image(columns="path", height=pl.lit("2em")).as_raw_html()


def test_fmt_image_narwhals_expr_raises(frame_constructor: DataFrameConstructor):
    import narwhals as nw

    df = frame_constructor({"path": ["/some/file.png"], "h": ["2em"]})
    with pytest.raises(NotImplementedError, match="does not support expressions for arguments"):
        GT(df).fmt_image(columns="path", height=nw.col("h")).as_raw_html()


def test_fmt_time_na_value_returns_na(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"t": ["10:30:00", None]})
    gt = GT(df).fmt_time(columns="t")
    assert body_cells(gt) == ["10:30:00", "None"]


def test_fmt_datetime_format_str_and_locale_raises():
    # ValueError when both a strftime() format_str and locale are given in fmt_datetime
    import datetime

    df = pd.DataFrame({"dt": [datetime.datetime(2024, 1, 15, 10, 30)]})
    with pytest.raises(ValueError, match="format_str.*cannot be used together with `locale=`"):
        GT(df).fmt_datetime(columns="dt", format_str="%Y-%m-%d", locale="en_US").as_raw_html()


def test_fmt_markdown_na_value_returns_na():
    # return x when is_na in fmt_markdown_context
    df = pl.DataFrame({"text": ["**bold**", None]})
    gt = GT(df).fmt_markdown(columns="text")
    result = _get_column_of_values(gt, column_name="text", context="html")
    assert "bold" in result[0]
    assert result[1] is None or str(result[1]) in ("None", "null", "")


def test_fmt_markdown_table():
    # a Markdown table in a cell is rendered as an HTML table
    df = pl.DataFrame({"text": ["| A | B |\n|---|---|\n| 1 | 2 |"]})
    gt = GT(df).fmt_markdown(columns="text")
    result = _get_column_of_values(gt, column_name="text", context="html")
    assert result[0].startswith("<table>")
    assert "<th>A</th>" in result[0]
    assert "<td>1</td>" in result[0]


def test_fmt_markdown_latex_context():
    # return _md_latex(str(x)) when context == "latex"
    df = pl.DataFrame({"text": ["**bold**"]})
    gt = GT(df).fmt_markdown(columns="text")
    result = _get_column_of_values(gt, column_name="text", context="latex")
    assert isinstance(result[0], str)
    assert len(result[0]) > 0


def test_fmt_markdown_converts_each_text_once(
    monkeypatch: pytest.MonkeyPatch, request: pytest.FixtureRequest
):
    from great_tables import _formats

    # (The converted texts are kept between tables, and so between tests)
    _formats._convert_markdown.cache_clear()
    request.addfinalizer(_formats._convert_markdown.cache_clear)

    class Unhashable(str):
        __hash__ = None  # pyright: ignore

    class Versioned(str):
        version = 0

        def __str__(self) -> str:
            return self

        def encode(self, *args: Any, **kwargs: Any) -> bytes:
            self.version += 1
            return f"**v{self.version}**".encode(*args, **kwargs)

    converted: list[tuple[str, str]] = []
    md_html, md_latex = _formats._md_html, _formats._md_latex

    def counting_md_html(x: str, safe: bool = False) -> str:
        converted.append((x, "safe html" if safe else "html"))
        return md_html(x, safe=safe)

    def counting_md_latex(x: str) -> str:
        converted.append((x, "latex"))
        return md_latex(x)

    monkeypatch.setattr(_formats, "_md_html", counting_md_html)
    monkeypatch.setattr(_formats, "_md_latex", counting_md_latex)

    text = "**once** <u>only</u>"
    df = pd.DataFrame({"x": pd.Series([text, Unhashable(text), None] * 5, dtype=object)})
    gt = GT(df).fmt_markdown(columns="x")

    html = _get_column_of_values(gt, column_name="x", context="html")
    assert html[:2] == ["<strong>once</strong> <u>only</u>"] * 2
    assert html[3:] == html[:3] * 4
    assert converted == [(text, "html")]

    # LaTeX output, and a spec that can't have HTML in it, each have their own text
    latex = _get_column_of_values(gt, column_name="x", context="latex")
    assert latex[:2] == ["\\textbf{once} only"] * 2
    data = {"columns": {"x": [text] * 5}}
    spec = {"spec": "great_tables/1", "data": data, "calls": [["fmt_markdown", {"columns": "x"}]]}
    assert body_cells(GT.from_spec(spec)) == ["<strong>once</strong> only"] * 5
    assert converted[1:] == [(text, "latex"), (text, "safe html")]

    # A `str` subclass that gives another text each time is converted each time
    df = pd.DataFrame({"x": pd.Series([Versioned("**v**")] * 2, dtype=object)})
    html = _get_column_of_values(GT(df).fmt_markdown(columns="x"), column_name="x", context="html")
    assert html == ["<strong>v1</strong>", "<strong>v2</strong>"]


def test_fmt_markdown_link_with_space_in_url(frame_constructor: DataFrameConstructor):
    # A link whose URL has a space is still a link (#788)
    df = frame_constructor({"text": ["[map](http://x.com/?q=1&spaced attr=True)"]})
    gt = GT(df).fmt_markdown(columns="text")

    assert _get_column_of_values(gt, column_name="text", context="html") == [
        '<a href="http://x.com/?q=1&amp;spaced%20attr=True">map</a>'
    ]
    assert _get_column_of_values(gt, column_name="text", context="latex") == [
        "\\href{http://x.com/?q=1\\&spaced\\%20attr=True}{map}"
    ]


def test_format_number_compactly_zero_returns_zero_string():
    # return "0" when value == 0
    result = _format_number_compactly(
        value=0,
        decimals=2,
        n_sigfig=None,
        drop_trailing_zeros=False,
        drop_trailing_dec_mark=False,
        use_seps=True,
        sep_mark=",",
        dec_mark=".",
        force_sign=False,
    )
    assert result == "0"


@pytest.mark.parametrize(
    "value,x_out", [(float("inf"), "inf"), (float("-inf"), "-inf"), (float("nan"), "nan")]
)
def test_format_number_compactly_nonfinite(value: float, x_out: str):
    # Non-finite values have no suffix and should not raise (e.g., in `math.log()`)
    result = _format_number_compactly(
        value=value,
        decimals=2,
        n_sigfig=None,
        drop_trailing_zeros=False,
        drop_trailing_dec_mark=False,
        use_seps=True,
        sep_mark=",",
        dec_mark=".",
        force_sign=False,
    )
    assert result == x_out


@pytest.mark.parametrize(
    "fn,x_in,kwargs,x_out",
    [
        (
            vals.fmt_number,
            [999999, -999999, 999.996],
            dict(decimals=2),
            ["1.00M", "−1.00M", "1.00K"],
        ),
        (vals.fmt_number, [999499], dict(decimals=2), ["999.50K"]),
        (vals.fmt_number, [999999], dict(n_sigfig=3), ["1.00M"]),
        (vals.fmt_integer, [999999, 999499, 999500], dict(), ["1M", "999K", "1M"]),
        (
            vals.fmt_currency,
            [999999, 999.996, -999999],
            dict(currency="USD"),
            ["$1.00M", "$1.00K", "−$1.00M"],
        ),
    ],
)
def test_fmt_compact_rounding_carries_into_next_suffix(fn, x_in, kwargs: dict, x_out: list[str]):
    # The same carry as `_format_number_compactly()`, through the public formatters
    assert fn(x_in, compact=True, **kwargs) == x_out


@pytest.mark.parametrize(
    "value,kwargs,x_out",
    [
        # Rounding carries the scaled value up to 1000, so the next suffix is used
        (999999, dict(decimals=2), "1.00M"),
        (-999999, dict(decimals=2), "-1.00M"),
        (999.996, dict(decimals=2), "1.00K"),
        (999999999, dict(decimals=2), "1.00B"),
        (999999, dict(decimals=0), "1M"),
        (999999, dict(decimals=2, n_sigfig=3), "1.00M"),
        # No carry: the suffix stays the same
        (999499, dict(decimals=0), "999K"),
        (999500, dict(decimals=2), "999.50K"),
        (999400, dict(decimals=2, n_sigfig=3), "999K"),
    ],
)
def test_format_number_compactly_rounding_carries_into_next_suffix(value, kwargs, x_out):
    result = _format_number_compactly(
        value=value,
        n_sigfig=kwargs.get("n_sigfig"),
        decimals=kwargs["decimals"],
        drop_trailing_zeros=False,
        drop_trailing_dec_mark=True,
        use_seps=True,
        sep_mark=",",
        dec_mark=".",
        force_sign=False,
    )
    assert result == x_out


@pytest.mark.parametrize(
    "currency,x_out",
    [
        ("dollar", "$5.00"),
        # (as `EUR` has it; `&#128;` is a control character outside of HTML)
        ("euro", "&#8364;5.00"),
        ("pound", "&#163;5.00"),
        ("rupee", "&#8377;5.00"),
        ("yen", "&#165;5.00"),
    ],
)
def test_fmt_currency_common_name(currency: str, x_out: str):
    assert vals.fmt_currency(5, currency=currency) == [x_out]

    df = pl.DataFrame({"x": [[5.0, 1.0]]})
    res = GT(df).fmt_nanoplot("x", options=nanoplot_options(currency=currency)).as_raw_html()
    assert x_out in res


def test_has_zero_value():
    # _has_zero_value returns True for 0, False otherwise
    assert _has_zero_value(0) is True
    assert _has_zero_value(1) is False
    assert _has_zero_value(-1) is False


def test_validate_currency_invalid_raises():
    # ValueError for unsupported currency code
    with pytest.raises(ValueError, match="not in the list of supported currencies"):
        _validate_currency("INVALID_CURRENCY_CODE")


def test_fmt_icon_na_value_returns_na(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"icon": ["star", None]})
    gt = GT(df).fmt_icon(columns="icon")
    cells = body_cells(gt)
    assert re.search("^<span style.*?<svg.*?>.*?</svg></span>$", cells[0])
    assert cells[1] == "None"


def test_fmt_flag_unrecognized_codes_kept_as_text():
    df = pl.DataFrame({"flag": ["U", "ZZ", "ZZZ", "Europe", "US", "<b>"]})

    vals = _get_column_of_values(
        GT(df).fmt_flag(columns="flag"), column_name="flag", context="html"
    )

    assert vals[:4] == [
        '<span style="white-space:nowrap;">U</span>',
        '<span style="white-space:nowrap;">ZZ</span>',
        '<span style="white-space:nowrap;">ZZZ</span>',
        '<span style="white-space:nowrap;">Europe</span>',
    ]
    assert re.search("^<span style.*?<svg.*?>.*?</svg></span>$", vals[4])
    assert vals[5] == '<span style="white-space:nowrap;">&lt;b&gt;</span>'


def test_fmt_flag_mixed_recognized_and_unrecognized_in_cell():
    df = pl.DataFrame({"flag": ["fr,xx,DE"]})

    val = _get_column_of_values(
        GT(df).fmt_flag(columns="flag"), column_name="flag", context="html"
    )[0]

    assert re.search("^<span style.*?<svg.*?>.*?</svg> xx <svg.*?>.*?</svg></span>$", val)


def test_fmt_flag_height_none_defaults_to_1em():
    df = pl.DataFrame({"country": ["US"]})
    gt = GT(df).fmt_flag(columns="country", height=None)
    html = gt.as_raw_html()
    assert 'height="1em"' in html or "1em" in html


def test_normalize_locale_is_case_insensitive():
    assert _normalize_locale("af-za") == "af"
    assert _normalize_locale("AF-ZA") == "af"
    assert _normalize_locale("de-ch") == "de-CH"


def test_validate_locale_is_case_insensitive():
    _validate_locale("pt-br")
    _validate_locale("EN-US")


# ------------------------------------------------------------------------------
# Test `fmt_fraction()`
# ------------------------------------------------------------------------------

df_fmt_fraction = pd.DataFrame({"x": [0.5, 1.25, 3.75, 0.333, 0.0, 5.0, -1.5, -0.25, 0.999, 0.001]})


def test_fmt_fraction_low():
    gt = GT(df_fmt_fraction).fmt_fraction(columns="x", accuracy="low")
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x[0] == "1/2"
    assert x[1] == "1 1/4"
    assert x[2] == "3 3/4"
    assert x[3] == "1/3"
    assert x[4] == "0"
    assert x[5] == "5"
    assert x[6] == "−1 1/2"
    assert x[7] == "−1/4"
    assert x[8] == "1"  # 0.999 rounds up
    assert x[9] == "0"  # 0.001 rounds to 0 at low accuracy


def test_fmt_fraction_med():
    gt = GT(df_fmt_fraction).fmt_fraction(columns="x", accuracy="med")
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x[0] == "1/2"
    assert x[3] == "1/3"


def test_fmt_fraction_high():
    gt = GT(df_fmt_fraction).fmt_fraction(columns="x", accuracy="high")
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x[0] == "1/2"
    assert x[3] == "332/997"
    assert x[9] == "1/999"


@pytest.mark.parametrize("accuracy,max_denominator", [("low", 9), ("med", 99), ("high", 999)])
def test_fmt_fraction_returns_exact_fractions(accuracy: str, max_denominator: int):
    denominators = [2, 3, 6, 7, 9, max_denominator]
    fractions = [Fraction(n, d) for d in denominators for n in (1, d - 1)]
    df = pd.DataFrame({"x": [float(4 + fraction) for fraction in fractions]})
    gt = GT(df).fmt_fraction(columns="x", accuracy=accuracy)
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == [f"4 {fraction}" for fraction in fractions]


def test_fmt_fraction_fixed_denominator():
    df = pd.DataFrame({"x": [0.5, 0.125, 0.375, 0.875]})
    gt = GT(df).fmt_fraction(columns="x", accuracy=8)
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == ["1/2", "1/8", "3/8", "7/8"]


def test_fmt_fraction_fixed_no_simplify():
    df = pd.DataFrame({"x": [0.5, 0.25]})
    gt = GT(df).fmt_fraction(columns="x", accuracy=4, simplify=False)
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == ["2/4", "1/4"]


@pytest.mark.parametrize(
    "value,accuracy,expected",
    [
        (0.0147, 100, "1/100"),
        (2.5646, 100, "2 56/100"),
        (0.03149, 16, "1/16"),
        (0.03124, 16, "0"),
        (0.1234, 10000, "1234/10000"),
        (0.0004, 10000, "4/10000"),
        (0.9996, 10000, "9996/10000"),
        # Halves are still rounded up, also if they are stored as a slightly smaller number
        (0.145, 100, "15/100"),
        (2.675, 100, "2 68/100"),
    ],
)
def test_fmt_fraction_fixed_denominator_closest(value: float, accuracy: int, expected: str):
    gt = GT(pd.DataFrame({"x": [value]})).fmt_fraction(
        columns="x", accuracy=accuracy, simplify=False
    )
    assert _get_column_of_values(gt, "x", "html") == [expected]


def test_fmt_fraction_diagonal_html():
    df = pd.DataFrame({"x": [1.5]})
    gt = GT(df).fmt_fraction(columns="x", layout="diagonal")
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert " " in x[0]  # narrow no-break space between whole and fraction
    assert "&#x2044;" in x[0]  # fraction slash
    assert "vertical-align:0.45em" in x[0]  # raised numerator


def test_fmt_fraction_sep_marks():
    df = pd.DataFrame({"x": [1000000.5]})
    gt = GT(df).fmt_fraction(columns="x")
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == ["1,000,000 1/2"]


def test_fmt_fraction_no_seps():
    df = pd.DataFrame({"x": [1000000.5]})
    gt = GT(df).fmt_fraction(columns="x", use_seps=False)
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == ["1000000 1/2"]


def test_fmt_fraction_pattern():
    df = pd.DataFrame({"x": [0.5]})
    gt = GT(df).fmt_fraction(columns="x", pattern="~{x}~")
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == ["~1/2~"]


def test_fmt_fraction_na(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"x": [0.5, 1.25, 3.75, None]})
    gt = GT(df).fmt_fraction(columns="x")
    assert body_cells(gt) == ["1/2", "1 1/4", "3 3/4", "None"]


def test_fmt_fraction_inf():
    df = pd.DataFrame({"x": [float("inf"), float("-inf")]})
    gt = GT(df).fmt_fraction(columns="x")
    x = _get_column_of_values(gt, column_name="x", context="html")
    # The minus sign is the same as for finite negative fractions (and for other formatters)
    assert x == ["inf", "−inf"]


@pytest.mark.parametrize(
    "values,dtype,x_out",
    [
        ([-3, 0, 2], "int64", ["−3", "0", "2"]),
        ([1, 250], "uint8", ["1", "250"]),
        ([1.5, -0.25], "float32", ["1 1/2", "−1/4"]),
        ([1, -2], "Int64", ["1", "−2"]),
    ],
)
def test_fmt_fraction_pandas_numpy_dtypes(values: list, dtype: str, x_out: list):
    # Values from these columns are NumPy scalars rather than Python numbers
    df = pd.DataFrame({"x": pd.Series(values, dtype=dtype)})
    gt = GT(df).fmt_fraction(columns="x")
    x = _get_column_of_values(gt, column_name="x", context="html")
    assert x == x_out


def test_fmt_fraction_invalid_accuracy_str():
    with pytest.raises(ValueError, match="accuracy must be"):
        GT(df_fmt_fraction).fmt_fraction(columns="x", accuracy="ultra")


def test_fmt_fraction_invalid_accuracy_int():
    with pytest.raises(ValueError, match="accuracy must be a positive integer"):
        GT(df_fmt_fraction).fmt_fraction(columns="x", accuracy=0)


def test_fmt_fraction_invalid_layout():
    with pytest.raises(ValueError, match="layout must be"):
        GT(df_fmt_fraction).fmt_fraction(columns="x", layout="stacked")


def test_fmt_fraction_negative_pure_fraction():
    df = pd.DataFrame({"x": [-0.75]})
    gt = GT(df).fmt_fraction(columns="x")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert x == ["−3/4"]


def test_fmt_fraction_round_up_negative():
    df = pd.DataFrame({"x": [-0.999]})
    gt = GT(df).fmt_fraction(columns="x")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert x == ["−1"]


def test_fmt_fraction_rows_subset():
    df = pd.DataFrame({"x": [0.5, 1.25, 3.75]})
    gt = GT(df).fmt_fraction(columns="x", rows=[0, 2])
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert x[0] == "1/2"
    assert x[1] == "1.25"  # unformatted
    assert x[2] == "3 3/4"


# --- fmt_chem tests ---

df_fmt_chem = pd.DataFrame({"x": ["CH4", "C6H12O6", "H2O", "(NH4)2S"]})


def test_fmt_chem_simple_formula():
    gt = GT(df_fmt_chem).fmt_chem(columns="x")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert "<sub" in x[0] and "4" in x[0]  # CH4 -> CH<sub>4</sub>
    assert x[0].startswith("CH")
    assert "12" in x[1] and "<sub" in x[1]  # C6H12O6
    assert x[2].startswith("H")  # H2O


def test_fmt_chem_parenthesized_group():
    df = pd.DataFrame({"x": ["(NH4)2S", "Ca3(PO4)2"]})
    gt = GT(df).fmt_chem(columns="x")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert "(NH" in x[0]
    assert ")2" not in x[0]  # the 2 after ) should be subscripted
    assert "<sub" in x[0]


@pytest.mark.parametrize("bond", ["-", "="])
def test_fmt_chem_italic_prefix_keeps_bond(bond: str):
    # An italic prefix such as *n* is followed by a bond, which stays outside the italics
    [x] = vals.fmt_chem(f"*n*{bond}C4H10")

    assert x.startswith(f"<em>n</em>{bond}C")


def test_fmt_chem_charges():
    df = pd.DataFrame({"x": ["H+", "OH-", "CrO4^2-", "Fe^n+", "[AgCl2]-"]})
    gt = GT(df).fmt_chem(columns="x")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert "<sup" in x[0] and "+" in x[0]  # H+
    assert "<sup" in x[1] and "&minus;" in x[1]  # OH-
    assert "2&minus;" in x[2]  # CrO4^2-
    assert "<em>n</em>" in x[3]  # Fe^n+
    assert "<sup" in x[4] and "&minus;" in x[4]  # [AgCl2]-


@pytest.mark.parametrize(
    "src,dst",
    [
        ("NH4+", "NH\\textsubscript{4}\\textsuperscript{+}"),
        ("NO3-", "NO\\textsubscript{3}\\textsuperscript{\\ensuremath{-}}"),
        ("C60-", "C\\textsubscript{60}\\textsuperscript{\\ensuremath{-}}"),
        ("Al(OH)4-", "Al(OH)\\textsubscript{4}\\textsuperscript{\\ensuremath{-}}"),
        ("2NH4+", "2\\,NH\\textsubscript{4}\\textsuperscript{+}"),
        # Without an element or a bracket before the number, there's nothing to charge
        ("3+", "3+"),
    ],
)
def test_fmt_chem_charge_after_number(src: str, dst: str):
    gt = GT(pl.DataFrame({"x": [src]})).fmt_chem(columns="x")

    assert _get_column_of_values(gt, column_name="x", context="latex") == [dst]


def test_fmt_chem_stoichiometric():
    df = pd.DataFrame({"x": ["2 H2O", "0.5 H2O", "1/2 H2O"]})
    gt = GT(df).fmt_chem(columns="x")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert x[0].startswith("2")
    assert "&#8201;" in x[0]  # thin space
    assert "0.5" in x[1]
    assert "1/2" in x[2]


def test_fmt_chem_reaction_arrows():
    df = pd.DataFrame({"x": ["A -> B", "A <- B", "A <-> B", "A <=> B", "A <=>> B", "A <<=> B"]})
    gt = GT(df).fmt_chem(columns="x")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert "&#8594;" in x[0]  # ->
    assert "&#8592;" in x[1]  # <-
    assert "&#8596;" in x[2]  # <->
    assert "&#8652;" in x[3]  # <=>
    assert "&#8640;" in x[4]  # <=>>
    assert "&#8637;" in x[5]  # <<=>


def test_fmt_chem_longest_arrow_first():
    # `<-->` contains `<-` and `->`, so it must be matched as a whole
    assert vals.fmt_chem("A <--> B") == ["A &#8596; B"]


@pytest.mark.parametrize(
    "src,dst",
    [
        ("C6H12O6", "C\\textsubscript{6}H\\textsubscript{12}O\\textsubscript{6}"),
        ("(NH4)2SO4", "(NH\\textsubscript{4})\\textsubscript{2}SO\\textsubscript{4}"),
        (
            "2H2 + O2 -> 2H2O",
            "2\\,H\\textsubscript{2} + O\\textsubscript{2} \\ensuremath{\\rightarrow} 2\\,H\\textsubscript{2}O",
        ),
        ("A <--> B", "A \\ensuremath{\\leftrightarrow} B"),
        ("N2 <=> 2N", "N\\textsubscript{2} \\ensuremath{\\rightleftharpoons} 2\\,N"),
        ("CuSO4 . 5H2O", "CuSO\\textsubscript{4} \\ensuremath{\\cdot} 5\\,H\\textsubscript{2}O"),
        ("SO4^2-", "SO\\textsubscript{4}\\textsuperscript{2\\ensuremath{-}}"),
        ("M^{n+}", "M\\textsuperscript{\\emph{n}+}"),
        ("Cl-", "Cl\\textsuperscript{\\ensuremath{-}}"),
        ("^{14}_6C", "\\ensuremath{{}^{14}_{6}}C"),
        ("^14C", "\\ensuremath{{}^{14}}C"),
        (":alpha:Fe", "\\ensuremath{\\alpha}Fe"),
        ("x H2O", "\\emph{x}\\,H\\textsubscript{2}O"),
        ("C_n", "C\\textsubscript{\\emph{n}}"),
        ("H2O & 10%", "H\\textsubscript{2}O\\&10\\%"),
        ("PM2.5", "PM\\textsubscript{2.5}"),
        ("CuSO4.5H2O", "CuSO\\textsubscript{4}.5H\\textsubscript{2}O"),
    ],
)
def test_fmt_chem_latex(src: str, dst: str):
    gt = GT(pl.DataFrame({"x": [src]})).fmt_chem(columns="x")

    assert _get_column_of_values(gt, column_name="x", context="latex") == [dst]


def test_fmt_chem_as_latex_has_no_html():
    latex = GT(pl.DataFrame({"x": ["H2O", "SO4^2-"]})).fmt_chem(columns="x").as_latex()

    assert "<span" not in latex and "&#" not in latex
    assert "H\\textsubscript{2}O \\\\" in latex


def test_fmt_chem_bonds():
    df = pd.DataFrame({"x": ["C6H5-CHO", "CH3CH=CH2"]})
    gt = GT(df).fmt_chem(columns="x")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert "-" in x[0] and "<sub" in x[0]
    assert "=" in x[1] and "<sub" in x[1]


def test_fmt_chem_addition_compound():
    df = pd.DataFrame({"x": ["KCr(SO4)2 . 12 H2O", "CuSO4 * 5 H2O"]})
    gt = GT(df).fmt_chem(columns="x")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert "&middot;" in x[0]
    assert "&middot;" in x[1]


def test_fmt_chem_isotope():
    df = pd.DataFrame({"x": ["^{227}_{90}Th", "^227_90Th", "^{13}C"]})
    gt = GT(df).fmt_chem(columns="x")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert "227" in x[0] and "90" in x[0] and "Th" in x[0]
    assert "227" in x[1] and "90" in x[1] and "Th" in x[1]
    assert "13" in x[2] and "C" in x[2]


def test_fmt_chem_italic_subscript():
    df = pd.DataFrame({"x": ["NO_x", "x Na(NH4)HPO4"]})
    gt = GT(df).fmt_chem(columns="x")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert "<em>x</em>" in x[0] and "<sub" in x[0]
    assert "<em>x</em>" in x[1]


def test_fmt_chem_greek_letters():
    df = pd.DataFrame({"x": [":delta: ^13C"]})
    gt = GT(df).fmt_chem(columns="x")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert "&delta;" in x[0]


def test_fmt_chem_full_reaction():
    df = pd.DataFrame({"x": ["CH4 + 2 O2 -> CO2 + 2 H2O"]})
    gt = GT(df).fmt_chem(columns="x")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert "&#8594;" in x[0]
    assert " + " in x[0]
    assert "<sub" in x[0]


def test_fmt_chem_na(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"x": ["H2O", "CO2", None]})
    gt = GT(df).fmt_chem(columns="x")
    subscript_2 = '<span style="white-space:nowrap;"><sub style="line-height:0;">2</sub></span>'

    assert body_cells(gt) == [f"H{subscript_2}O", f"CO{subscript_2}", "None"]


def test_fmt_chem_rows_subset():
    df = pd.DataFrame({"x": ["CH4", "H2O", "CO2"]})
    gt = GT(df).fmt_chem(columns="x", rows=[0, 2])
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert "<sub" in x[0]
    assert x[1] == "H2O"  # unformatted
    assert "<sub" in x[2]


def test_fmt_chem_brace_charge():
    df = pd.DataFrame({"x": ["Y^{99+}"]})
    gt = GT(df).fmt_chem(columns="x")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert "99+" in x[0]
    assert "<sup" in x[0]


def test_fmt_chem_nuclide():
    df = pd.DataFrame({"x": ["^{0}_{-1}n^{-}"]})
    gt = GT(df).fmt_chem(columns="x")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert "0" in x[0]
    assert "n" in x[0]


# ==============================================================================
# fmt_index tests
# ==============================================================================


def test_fmt_index_repeat_basic():
    df = pd.DataFrame({"x": [1, 2, 3, 26, 27, 28]})
    gt = GT(df).fmt_index(columns="x", index_algo="repeat")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert x[0] == "A"
    assert x[1] == "B"
    assert x[2] == "C"
    assert x[3] == "Z"
    assert x[4] == "AA"
    assert x[5] == "BB"


def test_fmt_index_excel_basic():
    df = pd.DataFrame({"x": [1, 2, 26, 27, 28, 52]})
    gt = GT(df).fmt_index(columns="x", index_algo="excel")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert x[0] == "A"
    assert x[1] == "B"
    assert x[2] == "Z"
    assert x[3] == "AA"
    assert x[4] == "AB"
    assert x[5] == "AZ"


def test_fmt_index_lowercase():
    df = pd.DataFrame({"x": [1, 2, 3]})
    gt = GT(df).fmt_index(columns="x", case="lower")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert x[0] == "a"
    assert x[1] == "b"
    assert x[2] == "c"


def test_fmt_index_pattern():
    df = pd.DataFrame({"x": [1, 2, 3]})
    gt = GT(df).fmt_index(columns="x", pattern="{x}.")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert x[0] == "A."
    assert x[1] == "B."
    assert x[2] == "C."


def test_fmt_index_pattern_latex_escaped():
    df = pd.DataFrame({"x": [1, 2]})
    gt = GT(df).fmt_index(columns="x", pattern="#{x}%")
    x = _get_column_of_values(gt, column_name="x", context="latex")

    assert x == ["\\#A\\%", "\\#B\\%"]


def test_fmt_index_zero():
    df = pd.DataFrame({"x": [0, 1, 2]})
    gt = GT(df).fmt_index(columns="x")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert x[0] == ""
    assert x[1] == "A"
    assert x[2] == "B"


def test_fmt_index_zero_with_pattern():
    df = pd.DataFrame({"x": [0, 1]})
    gt = GT(df).fmt_index(columns="x", pattern="{x}.")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert x[0] == ""
    assert x[1] == "A."


def test_fmt_index_negative():
    # Negative values are indexed by their absolute value, as in R gt
    df = pd.DataFrame({"x": [-1, -2, -3, -50, -1.5, -0.999, -0.4]})
    gt = GT(df).fmt_index(columns="x")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert x == ["A", "B", "C", "XX", "B", "A", ""]


@pytest.mark.parametrize(
    "x,digits,expected",
    [
        (2.5, 0, 3.0),
        (-2.5, 0, -3.0),
        (-50, 0, -50.0),
        (-1.5, 0, -2.0),
        (-0.999, 0, -1.0),
        (-0.4, 0, 0.0),
        (1.005, 2, 1.01),
        (-1.005, 2, -1.01),
    ],
)
def test_round_rhu(x: float, digits: int, expected: float):
    # Halves are rounded away from zero, like `round_gt()` in R gt
    result = _round_rhu(x, digits)

    assert result == expected
    assert math.copysign(1, result) == math.copysign(1, expected)


def test_fmt_index_na(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"x": [None, 1, 2, 3]})
    gt = GT(df).fmt_index(columns="x")

    assert body_cells(gt) == ["None", "A", "B", "C"]


def test_fmt_index_float_rounds():
    df = pd.DataFrame({"x": [1.4, 2.6, 3.5]})
    gt = GT(df).fmt_index(columns="x")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert x[0] == "A"
    assert x[1] == "C"
    assert x[2] == "D"


def test_fmt_index_repeat_large():
    df = pd.DataFrame({"x": [53, 78]})
    gt = GT(df).fmt_index(columns="x", index_algo="repeat")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert x[0] == "AAA"
    assert x[1] == "ZZZ"


def test_fmt_index_excel_large():
    df = pd.DataFrame({"x": [53, 702, 703]})
    gt = GT(df).fmt_index(columns="x", index_algo="excel")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert x[0] == "BA"
    assert x[1] == "ZZ"
    assert x[2] == "AAA"


def test_fmt_index_float32():
    df = pd.DataFrame({"x": pd.Series([1.0, 2.6, 27.0], dtype="float32")})
    gt = GT(df).fmt_index(columns="x")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert x == ["A", "C", "AA"]


def test_fmt_index_rows_subset():
    df = pd.DataFrame({"x": [1, 2, 3]})
    gt = GT(df).fmt_index(columns="x", rows=[0, 2])
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert x[0] == "A"
    assert x[1] == "2"  # unformatted
    assert x[2] == "C"


def test_fmt_index_inf():
    df = pd.DataFrame({"x": [float("inf"), float("-inf")]})
    gt = GT(df).fmt_index(columns="x")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert x[0] == "inf"
    assert x[1] == "−inf"


# ==============================================================================
# fmt_url tests
# ==============================================================================


def test_fmt_url_basic():
    df = pd.DataFrame({"x": ["https://example.com", "https://google.com"]})
    gt = GT(df).fmt_url(columns="x")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert 'href="https://example.com"' in x[0]
    assert 'href="https://google.com"' in x[1]
    assert "color:inherit" in x[0]
    assert "underline" in x[0]
    assert "example.com" in x[0]


def test_fmt_url_label_string():
    df = pd.DataFrame({"x": ["https://example.com"]})
    gt = GT(df).fmt_url(columns="x", label="Click")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert ">Click</a>" in x[0]
    assert 'href="https://example.com"' in x[0]


def test_fmt_url_label_callable():
    df = pd.DataFrame({"x": ["https://www.example.com"]})
    gt = GT(df).fmt_url(columns="x", label=lambda u: u.replace("https://www.", ""))
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert ">example.com</a>" in x[0]


def test_fmt_url_no_underline():
    df = pd.DataFrame({"x": ["https://example.com"]})
    gt = GT(df).fmt_url(columns="x", show_underline=False)
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert "text-decoration:none" in x[0]


def test_fmt_url_custom_color():
    df = pd.DataFrame({"x": ["https://example.com"]})
    gt = GT(df).fmt_url(columns="x", color="#FF0000")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert "#FF0000" in x[0]


def test_fmt_url_as_button():
    df = pd.DataFrame({"x": ["https://example.com"]})
    gt = GT(df).fmt_url(columns="x", as_button=True)
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert "background-color:#4682B4" in x[0]
    assert "#FFFFFF" in x[0]
    assert "text-decoration:none" in x[0]
    assert "padding" in x[0]


def test_fmt_url_button_light_fill_outline():
    df = pd.DataFrame({"x": ["https://example.com"]})
    gt = GT(df).fmt_url(columns="x", as_button=True, button_fill="#FFFFFF")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert "2px solid #DFDFDF" in x[0]


def test_fmt_url_button_dark_fill_no_outline():
    df = pd.DataFrame({"x": ["https://example.com"]})
    gt = GT(df).fmt_url(columns="x", as_button=True, button_fill="steelblue")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert "outline-style:none" in x[0]


def test_fmt_url_button_width():
    df = pd.DataFrame({"x": ["https://example.com"]})
    gt = GT(df).fmt_url(columns="x", as_button=True, button_width="200px")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert "width:200px" in x[0]
    assert "text-align:center" in x[0]


def test_fmt_url_markdown_link():
    df = pd.DataFrame({"x": ["[My Site](https://example.com)"]})
    gt = GT(df).fmt_url(columns="x")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert 'href="https://example.com"' in x[0]
    assert ">My Site</a>" in x[0]


def test_fmt_url_target_none():
    df = pd.DataFrame({"x": ["https://example.com"]})
    gt = GT(df).fmt_url(columns="x", target=None)
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert "target=" not in x[0]


def test_fmt_url_noopener():
    df = pd.DataFrame({"x": ["https://example.com"]})
    blank = _get_column_of_values(GT(df).fmt_url(columns="x"), column_name="x", context="html")
    same_tab = _get_column_of_values(
        GT(df).fmt_url(columns="x", target=None), column_name="x", context="html"
    )

    assert 'target="_blank" rel="noopener noreferrer"' in blank[0]
    assert "noopener" not in same_tab[0]


def test_fmt_url_escapes_href_and_label(frame_constructor: DataFrameConstructor):
    from great_tables import html as gt_html

    df = frame_constructor({"x": ['https://e.x/?q="a"&b=<1>', "[<b>Site</b>](https://e.x)"]})

    cells = body_cells(GT(df).fmt_url(columns="x"))
    assert 'href="https://e.x/?q=&quot;a&quot;&amp;b=&lt;1&gt;"' in cells[0]
    assert '>https://e.x/?q="a"&amp;b=&lt;1&gt;</a>' in cells[0]
    assert ">&lt;b&gt;Site&lt;/b&gt;</a>" in cells[1]

    assert ">&lt;b&gt;New&lt;/b&gt;</a>" in body_cells(GT(df).fmt_url("x", label="<b>New</b>"))[0]

    # Text given with `html()` is used as is, whether it's the label or a callable's result
    assert "><b>New</b></a>" in body_cells(GT(df).fmt_url("x", label=gt_html("<b>New</b>")))[0]
    cells = body_cells(GT(df).fmt_url("x", label=lambda u: gt_html(f"<i>{u[:5]}</i>")))
    assert "><i>https</i></a>" in cells[0]


def test_fmt_url_html_label_latex():
    from great_tables import html as gt_html

    df = pd.DataFrame({"x": ["https://example.com"]})
    gt = GT(df).fmt_url(columns="x", label=gt_html("<b>My_Site</b>"))

    assert _get_column_of_values(gt, column_name="x", context="latex") == [
        "\\href{https://example.com}{My\\_Site}"
    ]


def test_fmt_url_na(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"x": ["https://example.com", None]})
    gt = GT(df).fmt_url(columns="x")
    cells = body_cells(gt)

    assert 'href="https://example.com"' in cells[0]
    assert cells[1] == "None"


def test_fmt_url_empty_strings(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"x": ["https://example.com", "", "   "]})
    gt = GT(df).fmt_url(columns="x", as_button=True)
    html_vals = _get_column_of_values(gt, column_name="x", context="html")
    latex_vals = _get_column_of_values(gt, column_name="x", context="latex")

    assert 'href="https://example.com"' in html_vals[0]
    assert html_vals[1:] == ["", ""]
    assert "\\href{https://example.com}" in latex_vals[0]
    assert latex_vals[1:] == ["", ""]


def test_fmt_url_rows_subset():
    df = pd.DataFrame({"x": ["https://a.com", "https://b.com", "https://c.com"]})
    gt = GT(df).fmt_url(columns="x", rows=[0, 2])
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert "href=" in x[0]
    assert x[1] == "https://b.com"  # unformatted
    assert "href=" in x[2]


def test_fmt_url_button_auto_text_color():
    df = pd.DataFrame({"x": ["https://example.com"]})
    gt = GT(df).fmt_url(columns="x", as_button=True, button_fill="#000000")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert "color:#FFFFFF" in x[0]


@pytest.mark.parametrize(
    "method, value", [("fmt_url", "https://example.com"), ("fmt_email", "user@example.com")]
)
def test_links_take_the_text_color(
    frame_constructor: DataFrameConstructor, method: str, value: str
):
    # (So that a page's link color doesn't reach into the table)
    gt = GT(frame_constructor({"x": [value]}))
    fmt = getattr(gt, method)

    assert 'style="color:inherit;text-decoration:underline;' in body_cells(fmt(columns="x"))[0]
    assert 'style="color:#FF0000;' in body_cells(fmt(columns="x", color="red"))[0]
    assert 'style="color:#FFFFFF;' in body_cells(fmt(columns="x", as_button=True))[0]


def test_val_fmt_url_takes_the_text_color():
    assert 'style="color:inherit;' in vals.fmt_url("https://example.com")[0]
    assert 'style="color:inherit;' in vals.fmt_email("user@example.com")[0]


def test_markdown_links_take_the_tables_link_style(frame_constructor: DataFrameConstructor):
    gt = GT(frame_constructor({"x": ["[a](https://example.com)"]}), id="abc").fmt_markdown("x")

    assert '<a href="https://example.com">a</a>' in body_cells(gt)[0]
    assert "#abc .gt_table a {" in gt.as_raw_html()


def test_fmt_url_latex():
    df = pd.DataFrame(
        {"x": ["https://example.com/a_b%20c?q=1&r=2#top", "[My Site](https://example.com)"]}
    )
    gt = GT(df).fmt_url(columns="x", as_button=True)
    x = _get_column_of_values(gt, column_name="x", context="latex")

    assert x == [
        "\\href{https://example.com/a_b\\%20c?q=1\\&r=2\\#top}"
        "{https://example.com/a\\_b\\%20c?q=1\\&r=2\\#top}",
        "\\href{https://example.com}{My Site}",
    ]


# ==============================================================================
# fmt_email tests
# ==============================================================================


def test_fmt_email_basic():
    df = pd.DataFrame({"x": ["user@example.com"]})
    gt = GT(df).fmt_email(columns="x")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert 'href="mailto:user@example.com"' in x[0]
    assert "color:inherit" in x[0]
    assert "underline" in x[0]
    assert ">user@example.com</a>" in x[0]


def test_fmt_email_display_name_string():
    df = pd.DataFrame({"x": ["user@example.com"]})
    gt = GT(df).fmt_email(columns="x", display_name="Contact Us")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert ">Contact Us</a>" in x[0]
    assert 'href="mailto:user@example.com"' in x[0]


def test_fmt_email_display_name_callable():
    df = pd.DataFrame({"x": ["john.doe@example.com"]})
    gt = GT(df).fmt_email(columns="x", display_name=lambda e: e.split("@")[0])
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert ">john.doe</a>" in x[0]


def test_fmt_email_noopener():
    df = pd.DataFrame({"x": ["user@example.com"]})
    gt = GT(df).fmt_email(columns="x")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert 'rel="noopener noreferrer"' in x[0]


def test_fmt_email_no_noopener_without_blank():
    df = pd.DataFrame({"x": ["user@example.com"]})
    gt = GT(df).fmt_email(columns="x", target=None)
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert "noopener" not in x[0]


def test_fmt_email_as_button():
    df = pd.DataFrame({"x": ["user@example.com"]})
    gt = GT(df).fmt_email(columns="x", as_button=True, button_fill="#228B22")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert "background-color:#228B22" in x[0]
    assert "padding" in x[0]


def test_fmt_email_custom_color():
    df = pd.DataFrame({"x": ["user@example.com"]})
    gt = GT(df).fmt_email(columns="x", color="gray25")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert 'href="mailto:user@example.com"' in x[0]


def test_fmt_email_na(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"x": ["test@test.com", None]})
    gt = GT(df).fmt_email(columns="x")
    cells = body_cells(gt)

    assert 'href="mailto:test@test.com"' in cells[0]
    assert cells[1] == "None"


def test_fmt_email_empty_strings(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"x": ["test@test.com", "", "   "]})
    gt = GT(df).fmt_email(columns="x", as_button=True)
    html_vals = _get_column_of_values(gt, column_name="x", context="html")
    latex_vals = _get_column_of_values(gt, column_name="x", context="latex")

    assert 'href="mailto:test@test.com"' in html_vals[0]
    assert html_vals[1:] == ["", ""]
    assert "\\href{mailto:test@test.com}" in latex_vals[0]
    assert latex_vals[1:] == ["", ""]


def test_fmt_email_rows_subset():
    df = pd.DataFrame({"x": ["a@a.com", "b@b.com", "c@c.com"]})
    gt = GT(df).fmt_email(columns="x", rows=[0, 2])
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert "mailto:" in x[0]
    assert x[1] == "b@b.com"  # unformatted
    assert "mailto:" in x[2]


def test_fmt_email_latex():
    df = pd.DataFrame({"x": ["first_last@example.com"]})
    gt = GT(df).fmt_email(columns="x", display_name=lambda e: e.split("@")[0])
    x = _get_column_of_values(gt, column_name="x", context="latex")

    assert x == ["\\href{mailto:first_last@example.com}{first\\_last}"]


def test_fmt_email_escapes_address_and_text(frame_constructor: DataFrameConstructor):
    from great_tables import html as gt_html

    df = frame_constructor({"x": ['<i>me</i>"@c.com']})

    cell = body_cells(GT(df).fmt_email(columns="x"))[0]
    assert 'href="mailto:&lt;i&gt;me&lt;/i&gt;&quot;@c.com"' in cell
    assert '>&lt;i&gt;me&lt;/i&gt;"@c.com</a>' in cell

    assert (
        ">&lt;b&gt;Me&lt;/b&gt;</a>"
        in body_cells(GT(df).fmt_email("x", display_name="<b>Me</b>"))[0]
    )
    assert (
        "><b>Me</b></a>" in body_cells(GT(df).fmt_email("x", display_name=gt_html("<b>Me</b>")))[0]
    )


# ==============================================================================
# min_sep_threshold tests (the expected values are those of the gt tests)
# ==============================================================================

MIN_SEP_VALUES = [100, 500, 999, 999.49, 999.50, 999.99, 1000, 5000, 10000, 50000, 100000]


@pytest.mark.parametrize(
    "min_sep_threshold,expected",
    [
        (
            1,
            [
                "100",
                "500",
                "999",
                "999",
                "1,000",
                "1,000",
                "1,000",
                "5,000",
                "10,000",
                "50,000",
                "100,000",
            ],
        ),
        (
            2,
            [
                "100",
                "500",
                "999",
                "999",
                "1000",
                "1000",
                "1000",
                "5000",
                "10,000",
                "50,000",
                "100,000",
            ],
        ),
        (
            3,
            [
                "100",
                "500",
                "999",
                "999",
                "1000",
                "1000",
                "1000",
                "5000",
                "10000",
                "50000",
                "100,000",
            ],
        ),
    ],
)
def test_fmt_number_min_sep_threshold(min_sep_threshold: int, expected: list[str]):
    df = pd.DataFrame({"x": MIN_SEP_VALUES})
    gt = GT(df).fmt_number(columns="x", decimals=0, min_sep_threshold=min_sep_threshold)

    assert _get_column_of_values(gt, column_name="x", context="html") == expected


def test_fmt_number_min_sep_threshold_negative_values():
    df = pd.DataFrame({"x": [-x for x in MIN_SEP_VALUES]})
    gt = GT(df).fmt_number(columns="x", decimals=0, min_sep_threshold=2)

    expected = [
        "100",
        "500",
        "999",
        "999",
        "1000",
        "1000",
        "1000",
        "5000",
        "10,000",
        "50,000",
        "100,000",
    ]
    assert _get_column_of_values(gt, column_name="x", context="html") == ["−" + x for x in expected]


def test_fmt_number_min_sep_threshold_n_sigfig():
    df = pd.DataFrame({"x": [1234.5678, 12345.678]})
    gt = GT(df).fmt_number(columns="x", n_sigfig=6, min_sep_threshold=2)

    assert _get_column_of_values(gt, column_name="x", context="html") == ["1234.57", "12,345.7"]


@pytest.mark.parametrize(
    "locale,expected",
    [
        ("en", ["1,836", "2,763", "10,000"]),
        ("et", ["1836", "2763", "10 000"]),
        ("es", ["1836", "2763", "10.000"]),
    ],
)
def test_fmt_number_min_sep_threshold_from_locale(locale: str, expected: list[str]):
    # The locale's minimum grouping digits value takes precedence over `min_sep_threshold=`
    df = pd.DataFrame({"x": [1836, 2763, 10000]})
    gt = GT(df).fmt_number(columns="x", decimals=0, min_sep_threshold=1, locale=locale)

    assert _get_column_of_values(gt, column_name="x", context="html") == expected


def test_fmt_number_min_sep_threshold_from_gt_locale():
    df = pd.DataFrame({"x": [1836, 10000]})
    gt = GT(df, locale="et").fmt_number(columns="x", decimals=0)

    assert _get_column_of_values(gt, column_name="x", context="html") == ["1836", "10 000"]


def test_fmt_percent_min_sep_threshold_from_locale():
    df = pd.DataFrame({"x": [-23.24]})
    gt = GT(df).fmt_percent(columns="x", decimals=2, locale="et")

    assert _get_column_of_values(gt, column_name="x", context="html") == ["−2324,00%"]


@pytest.mark.parametrize(
    "fmt,kwargs,values,expected",
    [
        ("fmt_partsper", {}, [1.8364, 18.364], ["1836,40‰", "18.364,00‰"]),
        ("fmt_fraction", {}, [1836.25, 18364.25], ["1836 1/4", "18.364 1/4"]),
        ("fmt_number_si", {"decimals": 1}, [1.8364e33, 1.8364e34], ["1836,4 Q", "18.364,0 Q"]),
        (
            "fmt_duration",
            {"input_units": "days", "output_units": "days"},
            [1836, 18364],
            ["1836d", "18.364d"],
        ),
        (
            "fmt_duration",
            {"input_units": "days", "duration_style": "colon-sep"},
            [1836.5, 18364.5],
            ["1836/12:00:00", "18.364/12:00:00"],
        ),
    ],
)
def test_fmt_other_formatters_min_sep_threshold_from_locale(
    fmt: str, kwargs: dict[str, Any], values: list[float], expected: list[str]
):
    # As with `fmt_number()`, a minimum grouping digits value of 2 ("es") leaves four-digit
    # numbers ungrouped
    df = pd.DataFrame({"x": values})
    gt = getattr(GT(df), fmt)(columns="x", locale="es", **kwargs)

    assert _get_column_of_values(gt, column_name="x", context="html") == expected


def test_format_whole_number_and_duration_number_min_sep_threshold():
    from great_tables._formats import _format_number_for_duration, _format_whole_number

    assert _format_whole_number(1836, True, ",") == "1,836"
    assert _format_whole_number(1836, True, ",", min_sep_threshold=2) == "1836"
    assert _format_whole_number(18364, True, ",", min_sep_threshold=2) == "18,364"
    assert _format_number_for_duration(1836, ",") == "1,836"
    assert _format_number_for_duration(1836, ",", min_sep_threshold=2) == "1836"
    assert _format_number_for_duration(18364, ",", min_sep_threshold=2) == "18,364"


@pytest.mark.parametrize(
    "fmt,kwargs,values,expected",
    [
        ("fmt_integer", {}, [999, 1000, 9999, 10000], ["999", "1000", "9999", "10,000"]),
        (
            "fmt_percent",
            {"decimals": 0},
            [9.99, 10.00, 99.99, 100.00],
            ["999%", "1000%", "9999%", "10,000%"],
        ),
        (
            "fmt_currency",
            {"currency": "USD"},
            [999, 1000, 9999, 10000],
            ["$999.00", "$1000.00", "$9999.00", "$10,000.00"],
        ),
        (
            "fmt_bytes",
            {"standard": "binary", "decimals": 1},
            [1500, 1500 * 1024, 15000 * 1024],
            ["1.5 KiB", "1.5 MiB", "14.6 MiB"],
        ),
    ],
)
def test_fmt_min_sep_threshold(fmt: str, kwargs: dict[str, Any], values: list, expected: list[str]):
    df = pd.DataFrame({"x": values})
    gt = getattr(GT(df), fmt)(columns="x", min_sep_threshold=2, **kwargs)

    assert _get_column_of_values(gt, column_name="x", context="html") == expected


def test_fmt_bytes_min_sep_threshold_large_values():
    df = pd.DataFrame({"x": [1234 * 1024**8, 12345 * 1024**8]})
    gt = GT(df).fmt_bytes(columns="x", standard="binary", decimals=0, min_sep_threshold=2)

    assert _get_column_of_values(gt, column_name="x", context="html") == [
        "1234 YiB",
        "12,345 YiB",
    ]


@pytest.mark.parametrize("min_sep_threshold", [0, -1, 1.5, True, "2"])
def test_fmt_number_min_sep_threshold_invalid(min_sep_threshold: Any):
    df = pd.DataFrame({"x": [1000]})

    with pytest.raises(ValueError, match="must be an integer of 1 or more"):
        GT(df).fmt_number(columns="x", min_sep_threshold=min_sep_threshold)


@pytest.mark.parametrize(
    "x_in,duration_style,kwargs,x_out",
    [
        # The ISO style uses an ASCII hyphen (ISO 8601 parsers reject the typographic minus) and
        # leaves out zero-valued units
        ([-3661], "iso", dict(), ["-PT1H1M1S"]),
        ([604861, 86400, 90061], "iso", dict(), ["P7DT1M1S", "P1D", "P1DT1H1M1S"]),
        ([0], "iso", dict(), ["PT0S"]),
        # A duration shown as zero gets no sign in the colon and ISO styles
        ([-0.5, 0.4], "iso", dict(force_sign=True), ["PT0S", "PT0S"]),
        ([-0.5, 0.4], "colon-sep", dict(force_sign=True), ["00:00:00", "00:00:00"]),
        ([-3661, 5], "colon-sep", dict(force_sign=True), ["−01:01:01", "+00:00:05"]),
        # The narrow and wide styles show such a duration as less than a second, keeping the sign
        ([-0.5], "narrow", dict(), ["−&lt;1s"]),
    ],
)
def test_fmt_duration_iso_and_zero_signs(x_in, duration_style: str, kwargs: dict, x_out: list[str]):
    assert (
        vals.fmt_duration(x_in, input_units="seconds", duration_style=duration_style, **kwargs)
        == x_out
    )


def test_fmt_duration_iso_minus_in_latex():
    df = pl.DataFrame({"x": [-3661.0]})
    gt = GT(df).fmt_duration(columns="x", input_units="seconds", duration_style="iso")
    assert _get_column_of_values(gt, column_name="x", context="latex") == ["-PT1H1M1S"]


# Accessible markup of cell graphics ----------------------------------------------------------


def test_fmt_image_alt_text(frame_constructor: DataFrameConstructor):
    from great_tables import from_column

    df = frame_constructor(
        {"img": ["https://e.x/a.png", "https://e.x/b.png, https://e.x/c.png"], "d": ["A & B", None]}
    )

    def alts(gt: GT) -> list[str]:
        return re.findall(r'alt="([^"]*)"', gt.as_raw_html())

    # Decorative (empty) by default, a pattern with `{x}` for each image, or text from a column
    assert alts(GT(df).fmt_image("img")) == ["", "", ""]
    assert alts(GT(df).fmt_image("img", alt="Image {x}")) == [
        "Image https://e.x/a.png",
        "Image https://e.x/b.png",
        "Image https://e.x/c.png",
    ]
    assert alts(GT(df).fmt_image("img", alt=from_column("d", fn=str.upper))) == [
        "A &amp; B",
        "",
        "",
    ]


def test_fmt_flag_title_is_accessible_name():
    df = pl.DataFrame({"c": ["BA"]})

    titled = GT(df).fmt_flag("c").as_raw_html()
    assert 'role="img" aria-label="Bosnia and Herzegovina"' in titled
    assert "aria-hidden" not in titled.split("<tbody", 1)[1]

    untitled = GT(df).fmt_flag("c", use_title=False).as_raw_html()
    assert 'aria-hidden="true"' in untitled and "aria-label" not in untitled


def test_fmt_icon_has_no_invalid_opacity():
    html_str = GT(pl.DataFrame({"i": ["star"]})).fmt_icon("i").as_raw_html()
    assert "opacity:None" not in html_str


def test_svg_ids_in_cells_are_unique():
    # Flags and nanoplots define SVG elements with ids; each cell gets its own, and every
    # reference resolves to the definition in the same cell
    df = pl.DataFrame({"c": ["GB", "US", "GB"], "n": ["1,2,3", "3,2,1", "1,2,3"]})
    html_str = GT(df, id="t").fmt_flag("c").fmt_nanoplot("n").as_raw_html()
    table = html_str.split("<table", 1)[1]

    ids = re.findall(r'\bid="([^"]*)"', table)
    refs = [a or b for a, b in re.findall(r'url\(#([^)]+)\)|href="#([^"]+)"', table)]

    assert len(ids) == len(set(ids))
    assert refs and all(ref in ids for ref in refs)
    assert "t-c-0-a" in ids and "t-c-2-a" in ids


def test_svg_ids_and_references_in_a_cell():
    # `x-0-a` is also what `a` becomes, and each id gets the prefix once, as it's written;
    # stray `href="#` inside comments must not swallow later references, and an id containing
    # `url(#a)` must stay matched with its `href`
    svg = (
        r'<svg><path id="a"/><path id="x-0-a"/><path id="b\q"/><path id="url(#a)"/>'
        r'<!-- href="# --><use href="#a"/><use xlink:href="#x-0-a"/><use href="#url(#a)"/>'
        r'<g clip-path="url(#a)" mask="url(#b\q)" filter="url(#other)"/></svg><a href="#a" id="a">a</a>'
    )
    html_str = GT(pl.DataFrame({"x": [svg]})).fmt_passthrough("x", escape=False).as_raw_html()

    assert (
        r'<svg><path id="x-0-a"/><path id="x-0-x-0-a"/><path id="x-0-b\q"/><path id="x-0-url(#x-0-a)"/>'
        r'<!-- href="# --><use href="#x-0-a"/><use xlink:href="#x-0-x-0-a"/><use href="#x-0-url(#x-0-a)"/>'
        r'<g clip-path="url(#x-0-a)" mask="url(#x-0-b\q)" '
        r'filter="url(#other)"/></svg><a href="#a" id="a">a</a>'
    ) in html_str


def test_svg_ids_are_made_unique_together(monkeypatch: pytest.MonkeyPatch):
    # Each id used to take three searches of the whole SVG, which was slow for a chart with many
    calls: list[Any] = []
    re_sub = re.sub

    def counted(*args: Any, **kwargs: Any) -> str:
        calls.append(args)
        return re_sub(*args, **kwargs)

    monkeypatch.setattr(re, "sub", counted)

    def n_calls(n_ids: int) -> int:
        paths = "".join(f'<path id="p{i}"/><use href="#p{i}"/>' for i in range(n_ids))
        gt = GT(pl.DataFrame({"x": [f"<svg>{paths}</svg>"]})).fmt_passthrough("x", escape=False)
        calls.clear()
        assert f'<path id="x-0-p{n_ids - 1}"/>' in gt.as_raw_html()
        return len(calls)

    assert n_calls(2) == n_calls(20)


def test_fmt_nanoplot_accessible_name(frame_constructor: DataFrameConstructor):
    from great_tables import from_column

    df = frame_constructor({"n": ["12,30,47,20,30", "1,2,3"], "d": ["Sales", None]})

    def labels(gt: GT) -> list[str]:
        return re.findall(r'aria-label="([^"]*)"', gt.as_raw_html())

    assert labels(GT(df).fmt_nanoplot("n"))[0] == (
        "Line plot of 5 values from 12.0 to 47.0, ending at 30.0"
    )
    assert labels(GT(df).fmt_nanoplot("n", alt="Weekly: {x}"))[1] == (
        "Weekly: Line plot of 3 values from 1.00 to 3.00, ending at 3.00"
    )
    # A row without text in the column keeps the summary
    assert labels(GT(df).fmt_nanoplot("n", alt=from_column("d"))) == [
        "Sales",
        "Line plot of 3 values from 1.00 to 3.00, ending at 3.00",
    ]


@pytest.mark.parametrize("method", ["fmt_image", "fmt_nanoplot"])
def test_fmt_graphics_alt_from_column_resolves_rows_once(
    monkeypatch: pytest.MonkeyPatch, method: str
):
    # Each distinct text used to resolve every row again, which took quadratic time
    from great_tables import _formats, from_column

    calls: list[Any] = []

    def counted(*args: Any, **kwargs: Any) -> Any:
        calls.append(args)
        return resolve_rows_i(*args, **kwargs)

    resolve_rows_i = _formats.resolve_rows_i
    monkeypatch.setattr(_formats, "resolve_rows_i", counted)

    def n_calls(n: int) -> int:
        calls.clear()
        df = pl.DataFrame({"x": ["1,2,3"] * n, "d": [f"Row {i}" for i in range(n)]})
        getattr(GT(df), method)("x", alt=from_column("d"))
        return len(calls)

    assert n_calls(20) == n_calls(2)


@pytest.mark.parametrize("method", ["fmt_image", "fmt_nanoplot"])
def test_fmt_graphics_alt_from_column_targets(method: str):
    # The rows sharing a text are formatted together, and a call that targets no rows leaves the
    # table as it was (so that it isn't recorded)
    from great_tables import from_column

    df = pl.DataFrame({"x": ["1,2", "2,1", "1,3", "3,1"], "d": ["A", None, "B", "A"]})
    gt = GT(df).fmt_integer("x")

    res = getattr(gt, method)("x", rows=[0, 1, 3], alt=from_column("d"))
    assert [info.cells.resolve() for info in res._formats[1:]] == [[("x", 0), ("x", 3)], [("x", 1)]]

    assert getattr(gt, method)("x", rows=[], alt=from_column("d")) is gt


@pytest.mark.parametrize("alt", [pl.col("d"), 5])
@pytest.mark.parametrize("method", ["fmt_image", "fmt_nanoplot"])
def test_fmt_graphics_alt_rejects_other_types(
    frame_constructor: DataFrameConstructor, method: str, alt: Any
):
    # A Polars expression used to be read as a string, giving every image `alt="col("`
    df = frame_constructor({"x": ["1,2,3"], "d": ["Sales"]})

    with pytest.raises(TypeError, match=rf"`alt=` argument of `{method}\(\)`.*from_column"):
        getattr(GT(df), method)("x", alt=alt)


@pytest.mark.parametrize(
    "val,srcs",
    [
        ("", []),
        ("http://a/b.png,", ["http://a/b.png"]),
        ("http://a/b.png,,http://a/c.png", ["http://a/b.png", "http://a/c.png"]),
    ],
)
def test_fmt_image_empty_reference(val: str, srcs: list[str]):
    # An empty string, such as the one after a trailing comma, isn't an image
    html = GT(pl.DataFrame({"x": [val]})).fmt_image("x").as_raw_html()

    assert re.findall(r'<img src="([^"]*)"', html) == srcs


@pytest.mark.parametrize(
    "val,srcs",
    [
        ("https://a/w_10,h_10/b.png", ["https://a/w_10,h_10/b.png"]),
        ("https://a/w_1,h_1/b.png,", ["https://a/w_1,h_1/b.png"]),
        ("https://a/w_1,h_1/b.png,HTTP://a/c.png", ["https://a/w_1,h_1/b.png", "HTTP://a/c.png"]),
        ("https://a/w_1,h_1/b.png, https://a/c", ["https://a/w_1,h_1/b.png", "https://a/c"]),
    ],
)
def test_fmt_image_url_with_commas(val: str, srcs: list[str]):
    html = GT(pl.DataFrame({"x": [val]})).fmt_image("x").as_raw_html()

    assert re.findall(r'<img src="([^"]*)"', html) == srcs


@pytest.mark.parametrize(
    "val, n_icons",
    [("", 0), (" ", 0), ("star,", 1), ("star,,heart", 2), (",star", 1)],
)
def test_fmt_icon_empty_name(val: str, n_icons: int):
    # An empty string, such as the one after a trailing comma, isn't an icon
    html = GT(pl.DataFrame({"x": [val]})).fmt_icon("x").as_raw_html()

    assert html.count("<svg") == n_icons
