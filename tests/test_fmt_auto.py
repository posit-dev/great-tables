"""`fmt_auto()`, whose output is R gt's `fmt_auto()` output for the same data (gt 1.4.0)."""

from __future__ import annotations

import html
import re
from decimal import Decimal

import pandas as pd
import polars as pl
import pyarrow as pa
import pytest

from great_tables import GT, exibble
from tests.utils import body_cells

F = " "  # (a figure space, as `cols_align_decimal()` pads with)

DATA = {
    "whole": [1.0, 2000.0, 3e6, None],
    "dbl": [0.0001234, 1.5, 12345.678, 2.5e7],
    "big": [1e15, 2e12, 3.4e9, 5.6e6],
    "price_usd": [1.5, 1234.5, None, 0.0],
    "cost.EUR": [10.0, 20.25, 30.0, 40.0],
    "label": ["a", "b", "c", "d"],
}


def cells(gt: GT) -> dict[str, list[str]]:
    """Each shown column's cells, with scientific notation written as `1.5×10^6`."""
    found = body_cells(gt)
    columns = [col.var for col in gt._boxhead._get_default_columns()]
    plain = [
        html.unescape(re.sub(r"&nbsp;×&nbsp;10<sup[^>]*>(.*?)</sup>", r"×10^\1", cell))
        for cell in found
    ]
    return {column: plain[j :: len(columns)] for j, column in enumerate(columns)}


def test_fmt_auto():
    assert cells(GT(pl.DataFrame(DATA)).fmt_auto()) == {
        # (whole numbers get no decimals, and very large or small ones are in scientific notation)
        "whole": ["1", "2,000", "3×10^6", "None"],
        "dbl": ["1.234×10^−4", "1.5", "12,345.678", "2.500×10^7"],
        "big": ["1×10^15", "2×10^12", "3×10^9", "6×10^6"],
        # (a currency code at the end of a column's name makes it a currency column)
        "price_usd": ["$1.50", "$1,234.50", "None", "$0.00"],
        "cost.EUR": ["€10.00", "€20.25", "€30.00", "€40.00"],
        "label": ["a", "b", "c", "d"],
    }


def test_fmt_auto_exibble():
    found = cells(GT(exibble).fmt_auto())
    assert found["num"] == [
        "0.111", "2.222", "33.33", "444.4", "5,550", "None", "777,000", "8.880×10^6"
    ]  # fmt: skip
    # (a column without scientific notation is aligned on its decimal marks)
    assert found["currency"] == [
        f"{F * 4}49.95{F}",
        f"{F * 4}17.95{F}",
        f"{F * 5}1.39{F}",
        f"65,100 {F * 3}",
        f"{F}1,325.81{F}",
        f"{F * 4}13.255",
        "None",
        f"{F * 5}0.44{F}",
    ]
    assert found["char"] == cells(GT(exibble))["char"]


def test_fmt_auto_with_suffixes():
    found = cells(GT(pl.DataFrame(DATA)).fmt_auto(lg_num_pref="suf"))
    assert found["whole"] == ["1", "2,000", "3M", "None"]
    assert found["dbl"] == ["1.234×10^−4", "1.5", "12,345.678", "25M"]
    # (a quadrillion and up is still in scientific notation)
    assert found["big"] == ["1×10^15", "2T", "3.4B", "5.6M"]


@pytest.mark.parametrize("make_df", [pl.DataFrame, pd.DataFrame], ids=["polars", "pandas"])
@pytest.mark.parametrize(
    ("values", "expected"),
    [
        (
            [-1e18, -1e15, -9.99e14, -2e12, -5.6e6, 5.6e6, 2e12, 9.99e14, 1e15, 1e18],
            [
                "−1×10^18",
                "−1×10^15",
                "−999T",
                "−2T",
                "−5.6M",
                "5.6M",
                "2T",
                "999T",
                "1×10^15",
                "1×10^18",
            ],
        ),
        (
            [
                Decimal("-2e15"),
                Decimal("-1e15"),
                Decimal("-2e12"),
                Decimal("2e12"),
                Decimal("1e15"),
                Decimal("2e15"),
            ],
            ["−2×10^15", "−1×10^15", "−2T", "2T", "1×10^15", "2×10^15"],
        ),
        (
            [float("-inf"), -1e15, 1e15, float("inf")],
            ["−inf", "−1×10^15", "1×10^15", "inf"],
        ),
    ],
    ids=["float", "decimal", "inf"],
)
def test_fmt_auto_with_suffixes_negative_quadrillion(make_df, values, expected):
    assert cells(GT(make_df({"x": values})).fmt_auto(lg_num_pref="suf"))["x"] == expected


def test_fmt_auto_scope():
    found = cells(GT(pl.DataFrame(DATA)).fmt_auto(scope="numbers"))
    assert found["price_usd"] == [f"{F * 4}1.5", "1,234.5", "None", f"{F * 4}0 {F}"]
    assert found["cost.EUR"] == [f"10 {F * 2}", "20.25", f"30 {F * 2}", f"40 {F * 2}"]

    found = cells(GT(pl.DataFrame(DATA)).fmt_auto(scope=["currency"]))
    assert found["price_usd"] == ["$1.50", "$1,234.50", "None", "$0.00"]
    assert found["dbl"] == cells(GT(pl.DataFrame(DATA)))["dbl"]


def test_fmt_auto_rows_and_columns():
    found = cells(GT(pl.DataFrame(DATA)).fmt_auto(rows=[0, 1]))
    # (only the values in the rows decide how the column is formatted)
    assert found["whole"] == [f"{F * 6}1 {F}", f"{F * 2}2,000 {F}", "3000000.0", "None"]
    assert found["price_usd"] == ["$1.50", "$1,234.50", "None", "0.0"]

    found = cells(GT(pl.DataFrame(DATA)).fmt_auto(columns="dbl"))
    assert found["dbl"] == ["1.234×10^−4", "1.5", "12,345.678", "2.500×10^7"]
    assert found["whole"] == cells(GT(pl.DataFrame(DATA)))["whole"]


def test_fmt_auto_locale():
    found = cells(GT(pl.DataFrame(DATA)).fmt_auto(locale="de"))
    assert found["dbl"] == ["1,234×10^−4", "1,5", "12.345,678", "2,500×10^7"]
    assert found["price_usd"] == ["$1,50", "$1.234,50", "None", "$0,00"]
    assert cells(GT(pl.DataFrame(DATA), locale="de").fmt_auto()) == found


def test_fmt_auto_leaves_the_stub_and_groups():
    data = pl.DataFrame({"n": [1.5, 2.0], "id": [1.5, 2.0], "g": [10.0, 20.0]})
    gt = GT(data, rowname_col="id", groupname_col="g").fmt_auto()
    assert cells(gt)["n"] == ["1.5", f"2 {F}"]
    assert list(cells(gt)) == ["n"]
    assert re.search(r'gt_stub">2.0</th>', gt.as_raw_html())
    assert 'headers="20.0 stub-2 n"' in gt.as_raw_html()


def test_fmt_auto_skips_booleans_and_hidden_columns():
    data = pl.DataFrame({"b": [True, False], "x": [1.25, 3.0], "y": [1.25, 3.0]})
    gt = GT(data).cols_hide("y").fmt_auto()
    assert cells(gt) == {"b": ["True", "False"], "x": ["1.25", f"3 {F * 2}"]}
    assert cells(gt.cols_unhide("y"))["y"] == ["1.25", "3.0"]


@pytest.mark.parametrize(
    "data",
    [
        pd.DataFrame({"x": [1.0, None, 3e6], "y": [0.5, float("nan"), 2.0]}),
        pa.table({"x": [1.0, None, 3e6], "y": [0.5, None, 2.0]}),
        pl.DataFrame({"x": [1.0, None, 3e6], "y": [0.5, float("nan"), 2.0]}),
    ],
)
def test_fmt_auto_on_every_backend(data):
    found = cells(GT(data).fmt_auto())
    # (a missing value, NaN included, doesn't make a column of whole numbers have decimals)
    assert found["x"][0] == "1"
    assert found["x"][2] == "3×10^6"
    assert found["y"][0] == "0.5"
    assert found["y"][2].startswith("2 ")


def test_fmt_auto_is_replaced_by_a_later_formatter():
    gt = GT(pl.DataFrame({"x": [1.5, 2.25]})).fmt_auto().fmt_number("x", decimals=1)
    assert cells(gt)["x"][0].strip(F) == "1.5"
    assert cells(gt)["x"][1].strip(F) == "2.2"


@pytest.mark.parametrize(
    ("kwargs", "match"),
    [
        ({"scope": "money"}, '`scope=` can have "numbers" and "currency", not \'money\''),
        ({"scope": ["numbers", "x"]}, "not 'x'"),
        ({"lg_num_pref": "big"}, '`lg_num_pref=` must be "sci" or "suf", not \'big\''),
    ],
)
def test_fmt_auto_errors(kwargs, match):
    with pytest.raises(ValueError, match=match):
        GT(pl.DataFrame({"x": [1]})).fmt_auto(**kwargs)
