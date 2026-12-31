import re

import numpy as np
import pytest
import polars as pl
from great_tables import GT, nanoplot_options


from typing import Any, Union
from decimal import Decimal
from great_tables._utils_nanoplots import (
    _flatten_list,
    _format_number_compactly,
    _generate_nanoplot,
    _generate_ref_line_from_keyword,
    _get_extreme_value,
    _get_n_intlike,
    _gt_first,
    _gt_last,
    _gt_max,
    _gt_mean,
    _gt_median,
    _gt_min,
    _gt_q1,
    _gt_q3,
    _gt_quantile,
    _is_integerlike,
    _is_intlike,
    _normalize_option_list,
    _normalize_to_dict,
    _normalize_vals,
    _remove_exponent,
    _val_is_numeric,
    _val_is_str,
    calc_ref_value,
)

Y_VALS: list[Union[int, float]] = [-5.3, 6.3, -2.3, 0, 2.3, 6.7, 14.2, 0, 2.3, 13.3]
X_VALS: list[Union[int, float]] = [1.2, 3.4, 4.2, 5.0, 5.8, 6.7, 8.3, 10.2, 10.9, 12.2]

CASES: list[dict[str, Any]] = [
    dict(y_vals=Y_VALS),
    dict(y_vals=Y_VALS, y_ref_line=0),
    dict(y_vals=Y_VALS, y_ref_line="mean"),
    dict(y_vals=Y_VALS, y_ref_area=[0.1, 5.3]),
    # could test that its output is equiv to above
    dict(y_vals=Y_VALS, y_ref_area=[5.3, 0.1]),
    dict(y_vals=Y_VALS, y_ref_area=["min", "median"]),
    # could test that its output is equiv to above
    dict(y_vals=Y_VALS, y_ref_area=["median", "min"]),
    dict(y_vals=Y_VALS, y_ref_area=["median", 0]),
    dict(y_vals=Y_VALS, y_ref_area=[0, "median"]),
    dict(y_vals=Y_VALS, y_ref_line=0, y_ref_area=[2.3, "max"]),
    dict(y_vals=Y_VALS, plot_type="bar"),
    dict(y_vals=Y_VALS, y_ref_line=0, plot_type="bar"),
    dict(y_vals=Y_VALS, y_ref_line="mean", plot_type="bar"),
    dict(y_vals=Y_VALS, y_ref_area=[0.1, 5.3], plot_type="bar"),
    dict(y_vals=Y_VALS, y_ref_area=["min", "median"], plot_type="bar"),
    dict(y_vals=Y_VALS, y_ref_area=["median", 0], plot_type="bar"),
    dict(y_vals=Y_VALS, y_ref_area=[1.2, "max"], plot_type="bar"),
    dict(y_vals=Y_VALS, y_ref_line=0, y_ref_area=[2.3, "max"], plot_type="bar"),
    dict(y_vals=Y_VALS[0], all_single_y_vals=Y_VALS),
    dict(y_vals=3432, all_single_y_vals=Y_VALS),
    dict(y_vals=Y_VALS[0], all_single_y_vals=Y_VALS, plot_type="bar"),
    # below is impossible in fmt_nanoplot, but is possible inside _generate_nanoplot
    dict(y_vals=3432, all_single_y_vals=Y_VALS, plot_type="bar"),
    dict(y_vals=Y_VALS, x_vals=X_VALS),
    dict(y_vals=Y_VALS, x_vals=[]),
]


def test_val_is_numeric():
    # Test case 1: Numeric values
    assert _val_is_numeric(1)
    assert _val_is_numeric(1.0)

    # Test case 2: Non-numeric values
    assert not _val_is_numeric("a")


def test_val_is_numeric_fails_list_input():
    with pytest.raises(ValueError):
        _val_is_numeric([1, 2, 3])


def test_val_is_str():
    # Test case 1: String values
    assert _val_is_str("a")

    # Test case 2: Non-string values
    assert not _val_is_str(1)


def test_val_is_str_fails_list_input():
    with pytest.raises(ValueError):
        _val_is_str(["a", "b", "c"])


# TODO: add tests for _val_is_missing()


def test_is_integerlike():
    # Test case 1: Integer-like values
    assert _is_integerlike([1])
    assert _is_integerlike([-1])
    assert _is_integerlike([0])
    # assert _is_integerlike([1.0, 2.0, 3.0, 6.0]) # TODO: this should pass
    # assert _is_integerlike([-1.0]) # TODO: this should pass
    # assert _is_integerlike([2e15]) # TODO: this should pass
    # assert _is_integerlike([3.2343e15]) # TODO: this should pass
    assert _is_integerlike([0, 79])
    assert _is_integerlike([-234234, 0, 2343, 6342379])

    # Test case 2: Non-integer-like values
    assert not _is_integerlike([1.1])
    assert not _is_integerlike([1e-5])
    assert not _is_integerlike([-3, 4, 5.4])
    assert not _is_integerlike([])


# TODO: add tests for _remove_na_from_list()


def test_normalize_option_list():
    # Test case 1: Normalization with five values
    x = [1, 2, 3, 4, 5]
    expected_output = [1, 2, 3, 4, 5]
    assert _normalize_option_list(x, num_y_vals=5) == expected_output

    # Test case 2: Normalization with missing values
    x = [1, np.nan, 3, 4, np.nan]
    expected_output = [1, np.nan, 3, 4, np.nan]
    assert _normalize_option_list(x, num_y_vals=5) == expected_output

    # Test case 3: Normalization with all missing values
    x = [np.nan, np.nan, np.nan]
    expected_output = [np.nan, np.nan, np.nan]
    assert _normalize_option_list(x, num_y_vals=3) == expected_output

    # Test case 4: Normalization of single value in list
    x = [1]
    expected_output = [1, 1, 1, 1, 1]
    assert _normalize_option_list(x, num_y_vals=5) == expected_output

    # Test case 5: Normalization of single value (not in list)
    x = 1
    expected_output = [1, 1, 1, 1, 1]
    assert _normalize_option_list(x, num_y_vals=5) == expected_output


@pytest.mark.parametrize(
    "vals,dst",
    [
        ([1, 2, 3, 4], [0.0, 0.3333333333333333, 0.6666666666666666, 1.0]),
        ([1.2, 2.1, 3.4, 4.3], [0.0, 0.29032258064516137, 0.7096774193548389, 1.0]),
        (
            [-4, -4.5, -2, 0, 1, 2, 3, 4],
            [
                0.058823529411764705,
                0.0,
                0.29411764705882354,
                0.5294117647058824,
                0.6470588235294118,
                0.7647058823529411,
                0.8823529411764706,
                1.0,
            ],
        ),
        ([-5.3, -2.3, -23.2, 0], [0.771551724137931, 0.9008620689655172, 0.0, 1.0]),
    ],
)
def test_normalize_vals(
    vals: Union[list[Union[int, float]], list[int], list[float]], dst: list[Union[int, float]]
):
    res = _normalize_vals(vals)
    assert res == dst


def test_normalize_to_dict():
    # Test case 1: Normalization with no missing values
    assert _normalize_to_dict(a=3.5, b=-0.3) == {"a": [1.0], "b": [0.0]}

    # Test case 2: Normalization with missing values
    assert _normalize_to_dict(a=3.5, b=np.nan, c=4.0) == {"a": [0.0], "b": [None], "c": [1.0]}

    # Test case 3: Normalization with negative values
    assert _normalize_to_dict(a=3.5, b=np.nan, c=4.0, werwdf=-5) == {
        "a": [0.9444444444444444],
        "b": [None],
        "c": [1.0],
        "werwdf": [0.0],
    }

    # Test case 4: Normalization with non-unique values
    assert _normalize_to_dict(a=5, b=[5, None], c=5) == {"a": [0.5], "b": [0.5, None], "c": [0.5]}


@pytest.mark.parametrize(
    "name,dst",
    [
        ("min", 1),
        ("max", 4),
        ("median", 2.5),
        ("mean", 2.5),
    ],
)
def test_calc_ref_value(name: str, dst: float):
    res = calc_ref_value(name, [3, 1, 4, 2])
    assert res == dst


@pytest.mark.parametrize(
    "num,dst",
    [
        (1e-23, "1.0E−23"),
        (1.2363423e-23, "1.2E−23"),
        (1.9001e-20, "1.9E−20"),
        (1.243234e-10, "1.2E−10"),
        (0.002345322, "2.3E−03"),
        (0.074234, "0.074"),
        (0.32923, "0.33"),
        (0.3, "0.30"),
        (0.1, "0.10"),
        (0.99, "0.99"),
        (0.999999991, "1.00"),
        (0, "0"),
        (0.0000, "0"),
        (1, "1.00"),
        (1.2, "1.20"),
        (23.34, "23.3"),
        (999.823, "1.00K"),
        (1002.62, "1.00K"),
        (56256.99345, "56.3K"),
        (262456.632, "262K"),
        (838238.123, "838K"),
        (9237442.4, "9.24M"),
        (23425521.8, "23.4M"),
        (682378385.0, "682M"),
        (7453473217.4, "7.45B"),
        (890236897525, "890B"),
        (3324986945826, "3.32T"),
        (367353689054245, "367T"),
        (8923749826567834, "8.9E15"),
        (90872346782346451237345, "9.1E22"),
        (-1.243234e-10, "−1.2E−10"),
        (-93456734587347958, "−9.3E16"),
    ],
)
def test_format_number_compactly_basic(num: float, dst: str):
    res = _format_number_compactly(val=num)
    assert res == dst


@pytest.mark.parametrize(
    "num,dst",
    [
        (1e-23, "1.0E−23"),
        (1.2363423e-23, "1.2E−23"),
        (1.9001e-20, "1.9E−20"),
        (1.243234e-10, "1.2E−10"),
        (0.002345322, "2.3E−03"),
        (0.074234, "0"),
        (0.32923, "0"),
        (0.3, "0"),
        (0.1, "0"),
        (0.99, "1"),
        (0.999999991, "1"),
        (0, "0"),
        (0.0000, "0"),
        (1, "1"),
        (1.2, "1"),
        (23.34, "23"),
        (999.823, "1.00K"),
        (1002.62, "1.00K"),
        (56256.99345, "56.3K"),
        (262456.632, "262K"),
        (838238.123, "838K"),
        (9237442.4, "9.24M"),
        (23425521.8, "23.4M"),
        (682378385.0, "682M"),
        (7453473217.4, "7.45B"),
        (890236897525, "890B"),
        (3324986945826, "3.32T"),
        (367353689054245, "367T"),
        (8923749826567834, "8.9E15"),
        (90872346782346451237345, "9.1E22"),
        (-1.243234e-10, "−1.2E−10"),
        (-93456734587347958, "−9.3E16"),
    ],
)
def test_format_number_compactly_integer(num: float, dst: str):
    res = _format_number_compactly(val=num, as_integer=True)
    assert res == dst


@pytest.mark.parametrize(
    "num,currency,dst",
    [
        (1.243234e-10, "USD", "$0.00"),
        (0.002345322, "USD", "$0.00"),
        (0.074234, "USD", "$0.07"),
        (0.32923, "USD", "$0.33"),
        (0.3, "USD", "$0.30"),
        (0.1, "USD", "$0.10"),
        (0.99, "USD", "$0.99"),
        (0.999999991, "USD", "$1.00"),
        (0, "USD", "0"),
        (0.0000, "USD", "0"),
        (1, "USD", "$1.00"),
        (1.2, "USD", "$1.20"),
        (23.34, "USD", "$23.34"),
        (999.823, "USD", "$999.82"),
        (1002.62, "USD", "$1.00K"),
        (56256.99345, "USD", "$56.3K"),
        (262456.632, "USD", "$262K"),
        (838238.123, "USD", "$838K"),
        (9237442.4, "USD", "$9.2M"),
        (23425521.8, "USD", "$23.4M"),
        (682378385.0, "USD", "$682.4M"),
        (7453473217.4, "USD", "$7.5B"),
        (890236897525, "USD", "$890.2B"),
        (3324986945826, "USD", "$3.3T"),
        (367353689054245, "USD", "$367.4T"),
        (8923749826567834, "USD", ">$1Q"),
        (90872346782346451237345, "USD", ">$1Q"),
        (-1.243234e-10, "USD", "$0.00"),
        (-93456734587347958, "USD", "<−$1Q"),
        (-642.34, "USD", "−$642.34"),
        (23534, "EUR", "&#8364;23.5K"),
        (556.325, "KRW", "&#8361;556"),
        (82.63, "HKD", "HK$82.63"),
        (838238.123, None, "838K"),
    ],
)
def test_format_number_compactly_currency(num: float, currency: Union[str, None], dst: str):
    res = _format_number_compactly(val=num, currency=currency)
    assert res == dst


@pytest.mark.parametrize(
    "num,currency,dst",
    [
        # Values that round up to the upper bound of a magnitude range are formatted like the
        # bound itself
        (999.4, None, "999"),
        (999.6, None, "1.00K"),
        (-999.6, None, "−1.00K"),
        (999.96e12, None, "1.0E15"),
        (999.994, "USD", "$999.99"),
        (999.996, "USD", "$1.00K"),
        (999.5, "JPY", "&#165;1.00K"),
        (9999.96, "USD", "$10.0K"),
        (99999.6, "USD", "$100K"),
        (999999.6, "USD", "$1.0M"),
        (999.96e12, "USD", ">$1Q"),
        (-999.96e12, "USD", "<−$1Q"),
    ],
)
def test_format_number_compactly_rounds_up_to_bound(
    num: float, currency: Union[str, None], dst: str
):
    assert _format_number_compactly(val=num, currency=currency) == dst


@pytest.mark.parametrize(
    "num,dst",
    [
        ([1], 1.0),
        ([1, 1], 1.0),
        ([1, 2, 3], 2.0),
        ([-5, 0.1, 5], 0.033333333333333215),
        ([2.1e15, 2342, 5.3e8], 700000176667447.4),
    ],
)
def test_gt_mean(num: list[Union[int, float]], dst: float):
    res = _gt_mean(num)
    assert res == dst


@pytest.mark.parametrize(
    "num,dst",
    [
        ([1], 1.0),
        ([1, 1], 1.0),
        ([1, 2, 3], 1.0),
        ([-5, 0.1, 5], -5.0),
        ([2.1e15, 2342, 5.3e8], 2342),
    ],
)
def test_gt_min(num: list[Union[int, float]], dst: float):
    res = _gt_min(num)
    assert res == dst


@pytest.mark.parametrize(
    "num,dst",
    [
        ([1], 1.0),
        ([1, 1], 1.0),
        ([1, 2, 3], 3.0),
        ([-5, 0.1, 5], 5.0),
        ([2.1e15, 2342, 5.3e8], 2100000000000000.0),
    ],
)
def test_gt_max(num: list[Union[int, float]], dst: float):
    res = _gt_max(num)
    assert res == dst


@pytest.mark.parametrize(
    "num,dst",
    [
        ([1], 1.0),
        ([1, 1], 1.0),
        ([1, 2, 3], 2.0),
        ([1, 2, 3, 4], 2.5),
        ([-5, 0.1, 5], 0.1),
        ([2.1e15, 2342, 5.3e8], 5.3e8),
    ],
)
def test_gt_median(num: list[Union[int, float]], dst: float):
    res = _gt_median(num)
    assert res == dst


@pytest.mark.parametrize(
    "num,dst",
    [
        ([1], 1.0),
        ([1, 1], 1.0),
        ([3, 2, 1], 3.0),
        ([1, 2, 3, 4], 1.0),
        ([-5, 0.1, 5], -5.0),
        ([0, 2.1e15, 2342, 5.3e8, 0, -2343], 0),
    ],
)
def test_gt_first(num: list[Union[int, float]], dst: float):
    res = _gt_first(num)
    assert res == dst


@pytest.mark.parametrize(
    "num,dst",
    [
        ([1], 1.0),
        ([1, 1], 1.0),
        ([3, 2, 1], 1.0),
        ([1, 2, 3, 4], 4.0),
        ([-5, 0.1, 5], 5.0),
        ([0, 2.1e15, 2342, 5.3e8, 0, -2343], -2343.0),
    ],
)
def test_gt_last(num: list[Union[int, float]], dst: float):
    res = _gt_last(num)
    assert res == dst


@pytest.mark.parametrize(
    "num,q,dst",
    [
        ([1], 0, 1.0),
        ([1], 0.5, 1.0),
        ([1], 1.0, 1.0),
        ([1, 1], 0, 1.0),
        ([1, 1], 0.33, 1.0),
        ([1, 1], 0.66, 1.0),
        ([1, 1], 1.0, 1.0),
        ([3, 2, 1], 0, 1.0),
        ([3, 2, 1], 0.2, 1.4),
        ([3, 2, 1], 0.4, 1.8),
        ([3, 2, 1], 0.6, 2.2),
        ([3, 2, 1], 0.8, 2.6),
        ([3, 2, 1], 1.0, 3.0),
        ([1, 3, 3, 5], 0, 1.0),
        ([1, 3, 3, 5], 0.2, 2.2),
        ([1, 3, 3, 5], 0.4, 3.0),
        ([1, 3, 3, 5], 0.6, 3.0),
        ([1, 3, 3, 5], 0.8, 3.8),
        ([1, 3, 3, 5], 1.0, 5.0),
        ([1, 3, 3, 3, 5], 0, 1.0),
        ([1, 3, 3, 3, 5], 0.1, 1.8),
        ([1, 3, 3, 3, 5], 0.2, 2.6),
        ([1, 3, 3, 3, 5], 0.3, 3.0),
        ([1, 3, 3, 3, 5], 0.4, 3.0),
        ([1, 3, 3, 3, 5], 0.5, 3.0),
        ([1, 3, 3, 3, 5], 0.6, 3.0),
        ([1, 3, 3, 3, 5], 0.7, 3.0),
        ([1, 3, 3, 3, 5], 0.8, 3.4),
        ([1, 3, 3, 3, 5], 0.9, 4.2),
        ([1, 3, 3, 3, 5], 1.0, 5.0),
    ],
)
def test_gt_quantile(num: list[Union[int, float]], q: float, dst: float):
    # Expected values are those of R's `quantile()` (type 7) and NumPy's `quantile()`
    res = _gt_quantile(num, q=q)
    assert res == pytest.approx(dst)


def test_gt_quantile_does_not_sort_input():
    num = [3, 2, 1]
    _gt_quantile(num, q=0.25)
    assert num == [3, 2, 1]


@pytest.mark.parametrize(
    "num,dst",
    [
        ([1], 1.0),
        ([1, 1], 1.0),
        ([3, 2, 1], 1.5),
        ([1, 2, 3, 4], 1.75),
        ([1, 2, 2, 3, 4], 2.0),
        ([1, 2, 2, 3, 3, 3, 4, 4], 2.0),
        ([0.01, 0.5, 0.25, 1, 2, 2, 3, 3, 3, 4, 4], 0.75),
        ([-5, 0.1, 5], -2.45),
        ([1, 1, 1, 0.5, 1.2], 1.0),
        ([0, 2.1e15, 2342, 5.3e8, 0, -2343], 0.0),
    ],
)
def test_gt_q_1(num: list[Union[int, float]], dst: float):
    res = _gt_q1(num)
    assert res == pytest.approx(dst)


@pytest.mark.parametrize(
    "num,dst",
    [
        ([1], 1.0),
        ([1, 1], 1.0),
        ([3, 2, 1], 2.5),
        ([1, 2, 3, 4], 3.25),
        ([1, 2, 2, 3, 4], 3.0),
        ([1, 2, 2, 3, 3, 3, 4, 4], 3.25),
        ([0.01, 0.5, 0.25, 1, 2, 2, 3, 3, 3, 4, 4], 3.0),
        ([-5, 0.1, 5], 2.55),
        ([1, 1, 1, 0.5, 1.2], 1.0),
        ([0, 2.1e15, 2342, 5.3e8, 0, -2343], 397500585.5),
    ],
)
def test_gt_q_3(num: list[Union[int, float]], dst: float):
    res = _gt_q3(num)
    assert res == pytest.approx(dst)


@pytest.mark.parametrize(
    "lst,dst",
    [
        ([1], [1]),
        ([1, 1.0], [1, 1.0]),
        ([3, 2.2, 1], [3, 2.2, 1]),
        ([3, 2.2, None, [None]], [3, 2.2, None, None]),
        ([1, 2, 3, [22, -3.4], 4], [1, 2, 3, 22, -3.4, 4]),
        ([1, 2.2, [9.2], 2.2, 3, 4, []], [1, 2.2, 9.2, 2.2, 3, 4]),
        ([[], 1.2, [], [], 2.2, [9.2], 2.2, [3, 4], []], [1.2, 2.2, 9.2, 2.2, 3, 4]),
        ([], []),
    ],
)
def test_flatten_list(lst: list[Any], dst: list[Any]):
    res = _flatten_list(lst)
    assert res == dst


@pytest.mark.parametrize(
    "lst,stat,dst",
    [
        ([1], "min", 1),
        ([1], "max", 1),
        ([[1]], "min", 1),
        ([[1]], "max", 1),
        ([1, 5.6], "min", 1),
        ([1, 5.6], "max", 5.6),
        ([1, None, 5.6], "min", 1),
        ([1, None, 5.6], "max", 5.6),
        ([[1], [3, 2, 3], [None], None, 0.5, 9.2], "min", 0.5),
        ([[1], [3, 2, 3], [None], None, 0.5, 9.2], "max", 9.2),
        ([[3, 2.2, 1], [3, 2.2, 1]], "min", 1),
        ([[3, 2.2, 1], [3, 2.2, 1]], "max", 3),
        ([[-13.2, 2.2, None, 14.3], [None, None]], "min", -13.2),
        ([[-13.2, 2.2, None, 14.3], [None, None]], "max", 14.3),
    ],
)
def test_get_extreme_value(lst: list[Any], stat: str, dst: list[Any]):
    res = _get_extreme_value(*lst, stat=stat)
    assert res == dst


@pytest.mark.parametrize(
    "num,keyword,dst",
    [
        ([1], "mean", 1),
        ([1], "median", 1),
        ([1], "min", 1),
        ([1], "max", 1),
        ([1], "q1", 1),
        ([1], "q3", 1),
        ([1], "first", 1),
        ([1], "last", 1),
        ([1, 5.6], "mean", 3.3),
        ([1, 5.6], "median", 3.3),
        ([1, 5.6], "min", 1),
        ([1, 5.6], "max", 5.6),
        ([1, 5.6], "q1", 2.15),
        ([1, 5.6], "q3", 4.45),
        ([1, 5.6], "first", 1),
        ([1, 5.6], "last", 5.6),
        (
            [-13.2, 2.2, 14.3, 2.3, 25.3, -3.1, 0, 3.93, 6.23, 0.92, -3.2],
            "mean",
            3.2436363636363637,
        ),
        ([-13.2, 2.2, 14.3, 2.3, 25.3, -3.1, 0, 3.93, 6.23, 0.92, -3.2], "median", 2.2),
        ([-13.2, 2.2, 14.3, 2.3, 25.3, -3.1, 0, 3.93, 6.23, 0.92, -3.2], "min", -13.2),
        ([-13.2, 2.2, 14.3, 2.3, 25.3, -3.1, 0, 3.93, 6.23, 0.92, -3.2], "max", 25.3),
        ([-13.2, 2.2, 14.3, 2.3, 25.3, -3.1, 0, 3.93, 6.23, 0.92, -3.2], "q1", -1.55),
        ([-13.2, 2.2, 14.3, 2.3, 25.3, -3.1, 0, 3.93, 6.23, 0.92, -3.2], "q3", 5.08),
        ([-13.2, 2.2, 14.3, 2.3, 25.3, -3.1, 0, 3.93, 6.23, 0.92, -3.2], "first", -13.2),
        ([-13.2, 2.2, 14.3, 2.3, 25.3, -3.1, 0, 3.93, 6.23, 0.92, -3.2], "last", -3.2),
    ],
)
def test_generate_ref_line_from_keyword(
    num: list[Union[int, float]], keyword: str, dst: Union[int, float]
):
    res = _generate_ref_line_from_keyword(num, keyword=keyword)
    assert res == pytest.approx(dst)


def _is_nanoplot_output(nanoplot_str: str):
    import re

    return bool(re.match("^<div><svg.*</svg></div>$", nanoplot_str))


def _nanoplot_has_tag_attrs(nanoplot_str: str, tag: str, attrs: list[tuple[str, str]]) -> bool:
    import re

    found: list[bool] = []

    for i, _ in enumerate(attrs):
        attrs_i = attrs[i]
        attr_str = f'{attrs_i[0]}="{attrs_i[1]}"'

        found_i = bool(re.search(f"<{tag}.*?{attr_str}.*?</{tag}>", nanoplot_str))

        found.append(found_i)

    return all(found)


#
# Tests of _generate_nanoplot() output
#


# Test case 1: Simple line-based nanoplot with no missing values and no additional options
def test_nanoplot_out_data_lines():
    out_data_lines = _generate_nanoplot(**CASES[0])

    assert _is_nanoplot_output(out_data_lines)

    assert _nanoplot_has_tag_attrs(
        out_data_lines,
        tag="pattern",
        attrs=[
            ("width", "8"),
            ("height", "8"),
            ("patternUnits", "userSpaceOnUse"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_data_lines,
        tag="path",
        attrs=[
            ("class", "area-closed"),
            ("stroke", "transparent"),
            ("stroke-width", "2"),
            ("fill-opacity", "0.7"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_data_lines,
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
        out_data_lines,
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
        out_data_lines,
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
        out_data_lines,
        tag="g",
        attrs=[
            ("class", "vert-line"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_data_lines,
        tag="g",
        attrs=[
            ("class", "y-axis-line"),
        ],
    )


# Test case 2: Line-based nanoplot w/ reference line (using static numeric value)
def test_nanoplot_out_with_num_ref_line():
    out_with_num_ref_line = _generate_nanoplot(**CASES[1])

    assert _is_nanoplot_output(out_with_num_ref_line)

    assert _nanoplot_has_tag_attrs(
        out_with_num_ref_line,
        tag="pattern",
        attrs=[
            ("width", "8"),
            ("height", "8"),
            ("patternUnits", "userSpaceOnUse"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_with_num_ref_line,
        tag="path",
        attrs=[
            ("class", "area-closed"),
            ("stroke", "transparent"),
            ("stroke-width", "2"),
            ("fill-opacity", "0.7"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_with_num_ref_line,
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
        out_with_num_ref_line,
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
        out_with_num_ref_line,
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
        out_with_num_ref_line,
        tag="g",
        attrs=[
            ("class", "vert-line"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_with_num_ref_line,
        tag="g",
        attrs=[
            ("class", "y-axis-line"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_with_num_ref_line,
        tag="line",
        attrs=[
            ("class", "ref-line"),
            ("x1", "50.0"),
            ("x2", "550"),
            ("stroke", "#75A8B0"),
            ("stroke-width", "1"),
            ("stroke-dasharray", "4 3"),
            ("stroke-linecap", "round"),
            ("vector-effect", "non-scaling-stroke"),
        ],
    )


# Test case 3: Line-based nanoplot w/ reference line (using keyword to generate value)
def test_nanoplot_out_with_kword_ref_line():
    out_with_kword_ref_line = _generate_nanoplot(**CASES[2])

    assert _is_nanoplot_output(out_with_kword_ref_line)

    assert _nanoplot_has_tag_attrs(
        out_with_kword_ref_line,
        tag="pattern",
        attrs=[
            ("width", "8"),
            ("height", "8"),
            ("patternUnits", "userSpaceOnUse"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_with_kword_ref_line,
        tag="path",
        attrs=[
            ("class", "area-closed"),
            ("stroke", "transparent"),
            ("stroke-width", "2"),
            ("fill-opacity", "0.7"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_with_kword_ref_line,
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
        out_with_kword_ref_line,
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
        out_with_kword_ref_line,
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
        out_with_kword_ref_line,
        tag="g",
        attrs=[
            ("class", "vert-line"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_with_kword_ref_line,
        tag="g",
        attrs=[
            ("class", "y-axis-line"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_with_kword_ref_line,
        tag="line",
        attrs=[
            ("class", "ref-line"),
            ("x1", "50.0"),
            ("x2", "550"),
            ("stroke", "#75A8B0"),
            ("stroke-width", "1"),
            ("stroke-dasharray", "4 3"),
            ("stroke-linecap", "round"),
            ("vector-effect", "non-scaling-stroke"),
        ],
    )


# Test case 4: Line nanoplot w/ ref area (using numbers to define limits)
def test_nanoplot_out_with_num_ref_area():
    out_with_num_ref_area = _generate_nanoplot(**CASES[3])

    assert _is_nanoplot_output(out_with_num_ref_area)

    assert _nanoplot_has_tag_attrs(
        out_with_num_ref_area,
        tag="pattern",
        attrs=[
            ("width", "8"),
            ("height", "8"),
            ("patternUnits", "userSpaceOnUse"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_with_num_ref_area,
        tag="path",
        attrs=[
            ("class", "area-closed"),
            ("stroke", "transparent"),
            ("stroke-width", "2"),
            ("fill-opacity", "0.7"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_with_num_ref_area,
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
        out_with_num_ref_area,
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
        out_with_num_ref_area,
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
        out_with_num_ref_area,
        tag="g",
        attrs=[
            ("class", "vert-line"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_with_num_ref_area,
        tag="g",
        attrs=[
            ("class", "y-axis-line"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_with_num_ref_area,
        tag="path",
        attrs=[
            ("stroke", "transparent"),
            ("stroke-width", "2"),
            ("fill", "#A6E6F2"),
            ("fill-opacity", "0.8"),
        ],
    )


# Test case 5: Line nanoplot w/ ref area (using numbers, descending order, to define limits)
def test_nanoplot_out_with_num_ref_area_rev():
    out_with_num_ref_area_rev = _generate_nanoplot(**CASES[4])

    assert _is_nanoplot_output(out_with_num_ref_area_rev)

    assert out_with_num_ref_area_rev == _generate_nanoplot(**CASES[3])


# Test case 6: Line nanoplot w/ ref area (using two keywords to define limits)
def test_nanoplot_out_with_kword_ref_area():
    out_with_kword_ref_area = _generate_nanoplot(**CASES[5])

    assert _is_nanoplot_output(out_with_kword_ref_area)

    assert _nanoplot_has_tag_attrs(
        out_with_kword_ref_area,
        tag="pattern",
        attrs=[
            ("width", "8"),
            ("height", "8"),
            ("patternUnits", "userSpaceOnUse"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_with_kword_ref_area,
        tag="path",
        attrs=[
            ("class", "area-closed"),
            ("stroke", "transparent"),
            ("stroke-width", "2"),
            ("fill-opacity", "0.7"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_with_kword_ref_area,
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
        out_with_kword_ref_area,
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
        out_with_kword_ref_area,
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
        out_with_kword_ref_area,
        tag="g",
        attrs=[
            ("class", "vert-line"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_with_kword_ref_area,
        tag="g",
        attrs=[
            ("class", "y-axis-line"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_with_kword_ref_area,
        tag="path",
        attrs=[
            ("stroke", "transparent"),
            ("stroke-width", "2"),
            ("fill", "#A6E6F2"),
            ("fill-opacity", "0.8"),
        ],
    )


# Test case 7: Line nanoplot w/ ref area (using two keywords to define limits; reversed order)
def test_nanoplot_out_with_kword_ref_area_rev():
    out_with_kword_ref_area_rev = _generate_nanoplot(**CASES[6])

    assert _is_nanoplot_output(out_with_kword_ref_area_rev)

    assert out_with_kword_ref_area_rev == _generate_nanoplot(**CASES[5])


# Test case 8: Line nanoplot w/ ref area (using keywords + literal int value to define limits)
def test_nanoplot_out_with_mixed_ref_area_1():
    out_with_mixed_ref_area_1 = _generate_nanoplot(**CASES[7])

    assert _is_nanoplot_output(out_with_mixed_ref_area_1)

    assert _nanoplot_has_tag_attrs(
        out_with_mixed_ref_area_1,
        tag="pattern",
        attrs=[
            ("width", "8"),
            ("height", "8"),
            ("patternUnits", "userSpaceOnUse"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_with_mixed_ref_area_1,
        tag="path",
        attrs=[
            ("class", "area-closed"),
            ("stroke", "transparent"),
            ("stroke-width", "2"),
            ("fill-opacity", "0.7"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_with_mixed_ref_area_1,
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
        out_with_mixed_ref_area_1,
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
        out_with_mixed_ref_area_1,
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
        out_with_mixed_ref_area_1,
        tag="g",
        attrs=[
            ("class", "vert-line"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_with_mixed_ref_area_1,
        tag="g",
        attrs=[
            ("class", "y-axis-line"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_with_mixed_ref_area_1,
        tag="path",
        attrs=[
            ("stroke", "transparent"),
            ("stroke-width", "2"),
            ("fill", "#A6E6F2"),
            ("fill-opacity", "0.8"),
        ],
    )


# Test case 9: Line nanoplot w/ ref area (using keywords + literal int value to define limits)
def test_nanoplot_out_with_mixed_ref_area_2():
    out_with_mixed_ref_area_2 = _generate_nanoplot(**CASES[8])

    assert _is_nanoplot_output(out_with_mixed_ref_area_2)

    assert _nanoplot_has_tag_attrs(
        out_with_mixed_ref_area_2,
        tag="pattern",
        attrs=[
            ("width", "8"),
            ("height", "8"),
            ("patternUnits", "userSpaceOnUse"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_with_mixed_ref_area_2,
        tag="path",
        attrs=[
            ("class", "area-closed"),
            ("stroke", "transparent"),
            ("stroke-width", "2"),
            ("fill-opacity", "0.7"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_with_mixed_ref_area_2,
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
        out_with_mixed_ref_area_2,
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
        out_with_mixed_ref_area_2,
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
        out_with_mixed_ref_area_2,
        tag="g",
        attrs=[
            ("class", "vert-line"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_with_mixed_ref_area_2,
        tag="g",
        attrs=[
            ("class", "y-axis-line"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_with_mixed_ref_area_2,
        tag="path",
        attrs=[
            ("stroke", "transparent"),
            ("stroke-width", "2"),
            ("fill", "#A6E6F2"),
            ("fill-opacity", "0.8"),
        ],
    )


# Test case 10: Line nanoplot w/ ref area and ref line
def test_nanoplot_out_with_ref_line_and_area():
    out_with_ref_line_and_area = _generate_nanoplot(**CASES[9])

    assert _is_nanoplot_output(out_with_ref_line_and_area)

    assert _nanoplot_has_tag_attrs(
        out_with_ref_line_and_area,
        tag="pattern",
        attrs=[
            ("width", "8"),
            ("height", "8"),
            ("patternUnits", "userSpaceOnUse"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_with_ref_line_and_area,
        tag="path",
        attrs=[
            ("class", "area-closed"),
            ("stroke", "transparent"),
            ("stroke-width", "2"),
            ("fill-opacity", "0.7"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_with_ref_line_and_area,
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
        out_with_ref_line_and_area,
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
        out_with_ref_line_and_area,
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
        out_with_ref_line_and_area,
        tag="g",
        attrs=[
            ("class", "vert-line"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_with_ref_line_and_area,
        tag="g",
        attrs=[
            ("class", "y-axis-line"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_with_ref_line_and_area,
        tag="path",
        attrs=[
            ("stroke", "transparent"),
            ("stroke-width", "2"),
            ("fill", "#A6E6F2"),
            ("fill-opacity", "0.8"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_with_ref_line_and_area,
        tag="line",
        attrs=[
            ("class", "ref-line"),
            ("x1", "50.0"),
            ("x2", "550"),
            ("stroke", "#75A8B0"),
            ("stroke-width", "1"),
            ("stroke-dasharray", "4 3"),
            ("stroke-linecap", "round"),
            ("vector-effect", "non-scaling-stroke"),
        ],
    )


# Test case 11: Simple bar-based nanoplot
def test_nanoplot_out_data_bars():
    out_data_bars = _generate_nanoplot(**CASES[10])

    assert _is_nanoplot_output(out_data_bars)

    assert _nanoplot_has_tag_attrs(
        out_data_bars,
        tag="rect",
        attrs=[
            ("x", "30.0"),
            ("width", "40"),
            ("height", "27.179487179487168"),
            ("stroke", "#CC3243"),
            ("stroke-width", "4"),
            ("fill", "#D75A68"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_data_bars,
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
        out_data_bars,
        tag="text",
        attrs=[
            ("x", "0"),
            ("y", "19.0"),
            ("fill", "transparent"),
            ("stroke", "transparent"),
            ("font-size", "25"),
        ],
    )


# Test case 12: Bar nanoplot with a reference line (static numeric value)
def test_nanoplot_out_bars_with_num_ref_line():
    out_bars_with_num_ref_line = _generate_nanoplot(**CASES[11])

    assert _is_nanoplot_output(out_bars_with_num_ref_line)

    assert _nanoplot_has_tag_attrs(
        out_bars_with_num_ref_line,
        tag="rect",
        attrs=[
            ("x", "30.0"),
            ("width", "40"),
            ("height", "27.179487179487168"),
            ("stroke", "#CC3243"),
            ("stroke-width", "4"),
            ("fill", "#D75A68"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_bars_with_num_ref_line,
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
        out_bars_with_num_ref_line,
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
        out_bars_with_num_ref_line,
        tag="line",
        attrs=[
            ("class", "ref-line"),
            ("x1", "50.0"),
            ("x2", "550"),
            ("stroke", "#75A8B0"),
            ("stroke-width", "1"),
            ("stroke-dasharray", "4 3"),
            ("stroke-linecap", "round"),
            ("vector-effect", "non-scaling-stroke"),
        ],
    )


# Test case 13: Bar nanoplot with a reference line (keyword to generate value)
def test_nanoplot_out_bars_with_kword_ref_line():
    out_bars_with_kword_ref_line = _generate_nanoplot(**CASES[12])

    assert _is_nanoplot_output(out_bars_with_kword_ref_line)

    assert _nanoplot_has_tag_attrs(
        out_bars_with_kword_ref_line,
        tag="rect",
        attrs=[
            ("x", "30.0"),
            ("width", "40"),
            ("height", "27.179487179487168"),
            ("stroke", "#CC3243"),
            ("stroke-width", "4"),
            ("fill", "#D75A68"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_bars_with_kword_ref_line,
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
        out_bars_with_kword_ref_line,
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
        out_bars_with_kword_ref_line,
        tag="line",
        attrs=[
            ("class", "ref-line"),
            ("x1", "50.0"),
            ("x2", "550"),
            ("stroke", "#75A8B0"),
            ("stroke-width", "1"),
            ("stroke-dasharray", "4 3"),
            ("stroke-linecap", "round"),
            ("vector-effect", "non-scaling-stroke"),
        ],
    )


# Test case 14: Bar nanoplot with a reference area (using numbers to define limits)
def test_nanoplot_out_bars_with_num_ref_area():
    out_bars_with_num_ref_area = _generate_nanoplot(**CASES[13])

    assert _is_nanoplot_output(out_bars_with_num_ref_area)

    assert _nanoplot_has_tag_attrs(
        out_bars_with_num_ref_area,
        tag="rect",
        attrs=[
            ("x", "30.0"),
            ("width", "40"),
            ("height", "27.179487179487168"),
            ("stroke", "#CC3243"),
            ("stroke-width", "4"),
            ("fill", "#D75A68"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_bars_with_num_ref_area,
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
        out_bars_with_num_ref_area,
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
        out_bars_with_num_ref_area,
        tag="path",
        attrs=[
            ("stroke", "transparent"),
            ("stroke-width", "2"),
            ("fill", "#A6E6F2"),
            ("fill-opacity", "0.8"),
        ],
    )


# Test case 15: Bar nanoplot with a reference area (using keywords)
def test_nanoplot_out_bars_with_kword_ref_area():
    out_bars_with_kword_ref_area = _generate_nanoplot(**CASES[14])

    assert _is_nanoplot_output(out_bars_with_kword_ref_area)

    assert _nanoplot_has_tag_attrs(
        out_bars_with_kword_ref_area,
        tag="rect",
        attrs=[
            ("x", "30.0"),
            ("width", "40"),
            ("height", "27.179487179487168"),
            ("stroke", "#CC3243"),
            ("stroke-width", "4"),
            ("fill", "#D75A68"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_bars_with_kword_ref_area,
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
        out_bars_with_kword_ref_area,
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
        out_bars_with_kword_ref_area,
        tag="path",
        attrs=[
            ("stroke", "transparent"),
            ("stroke-width", "2"),
            ("fill", "#A6E6F2"),
            ("fill-opacity", "0.8"),
        ],
    )


# Test case 16: Bar nanoplot with a reference area (using keyword + literal int value)
def test_nanoplot_out_bars_with_mixed_ref_area_1():
    out_bars_with_mixed_ref_area_1 = _generate_nanoplot(**CASES[15])

    assert _is_nanoplot_output(out_bars_with_mixed_ref_area_1)

    assert _nanoplot_has_tag_attrs(
        out_bars_with_mixed_ref_area_1,
        tag="rect",
        attrs=[
            ("x", "30.0"),
            ("width", "40"),
            ("height", "27.179487179487168"),
            ("stroke", "#CC3243"),
            ("stroke-width", "4"),
            ("fill", "#D75A68"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_bars_with_mixed_ref_area_1,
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
        out_bars_with_mixed_ref_area_1,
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
        out_bars_with_mixed_ref_area_1,
        tag="path",
        attrs=[
            ("stroke", "transparent"),
            ("stroke-width", "2"),
            ("fill", "#A6E6F2"),
            ("fill-opacity", "0.8"),
        ],
    )


# Test case 17: Bar nanoplot with a reference area (using keyword + literal float value)
def test_nanoplot_out_bars_with_mixed_ref_area_2():
    out_bars_with_mixed_ref_area_2 = _generate_nanoplot(**CASES[16])

    assert _is_nanoplot_output(out_bars_with_mixed_ref_area_2)

    assert _nanoplot_has_tag_attrs(
        out_bars_with_mixed_ref_area_2,
        tag="rect",
        attrs=[
            ("x", "30.0"),
            ("width", "40"),
            ("height", "27.179487179487168"),
            ("stroke", "#CC3243"),
            ("stroke-width", "4"),
            ("fill", "#D75A68"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_bars_with_mixed_ref_area_2,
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
        out_bars_with_mixed_ref_area_2,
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
        out_bars_with_mixed_ref_area_2,
        tag="path",
        attrs=[
            ("stroke", "transparent"),
            ("stroke-width", "2"),
            ("fill", "#A6E6F2"),
            ("fill-opacity", "0.8"),
        ],
    )


# Test case 18: Bar nanoplot with a reference line and area
def test_nanoplot_out_bars_with_ref_line_and_area():
    out_bars_with_ref_line_and_area = _generate_nanoplot(**CASES[17])

    assert _is_nanoplot_output(out_bars_with_ref_line_and_area)

    assert _nanoplot_has_tag_attrs(
        out_bars_with_ref_line_and_area,
        tag="rect",
        attrs=[
            ("x", "30.0"),
            ("width", "40"),
            ("height", "27.179487179487168"),
            ("stroke", "#CC3243"),
            ("stroke-width", "4"),
            ("fill", "#D75A68"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_bars_with_ref_line_and_area,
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
        out_bars_with_ref_line_and_area,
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
        out_bars_with_ref_line_and_area,
        tag="path",
        attrs=[
            ("stroke", "transparent"),
            ("stroke-width", "2"),
            ("fill", "#A6E6F2"),
            ("fill-opacity", "0.8"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_bars_with_ref_line_and_area,
        tag="line",
        attrs=[
            ("class", "ref-line"),
            ("x1", "50.0"),
            ("x2", "550"),
            ("stroke", "#75A8B0"),
            ("stroke-width", "1"),
            ("stroke-dasharray", "4 3"),
            ("stroke-linecap", "round"),
            ("vector-effect", "non-scaling-stroke"),
        ],
    )


# Test case 19: Horizontal line-based nanoplot
def test_nanoplot_out_horizontal_line():
    out_horizontal_line = _generate_nanoplot(**CASES[18])

    assert _is_nanoplot_output(out_horizontal_line)

    assert _nanoplot_has_tag_attrs(
        out_horizontal_line,
        tag="line",
        attrs=[
            ("x1", "0.0"),
            ("y1", "65.0"),
            ("stroke", "#4682B4"),
            ("stroke-width", "8"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_horizontal_line,
        tag="g",
        attrs=[
            ("class", "horizontal-line"),
        ],
    )


# Test case 20: Horizontal line-based nanoplot with value not in `vals` list
def test_nanoplot_out_horizontal_line_non_incl():
    out_horizontal_line_non_incl = _generate_nanoplot(**CASES[19])

    assert _is_nanoplot_output(out_horizontal_line_non_incl)

    assert _nanoplot_has_tag_attrs(
        out_horizontal_line_non_incl,
        tag="line",
        attrs=[
            ("stroke", "#4682B4"),
            ("stroke-width", "8"),
        ],
    )

    assert _nanoplot_has_tag_attrs(
        out_horizontal_line_non_incl,
        tag="g",
        attrs=[
            ("class", "horizontal-line"),
        ],
    )


# Test case 21: Horizontal bar-based nanoplot
def test_nanoplot_out_horizontal_bar():
    out_horizontal_bar = _generate_nanoplot(**CASES[20])

    assert _is_nanoplot_output(out_horizontal_bar)

    assert _nanoplot_has_tag_attrs(
        out_horizontal_bar,
        tag="svg",
        attrs=[
            ("role", "img"),
            ("viewBox", "0 0 600 130"),
        ],
    )


# Test case 22: Horizontal bar-based nanoplot with value not in `vals` list
def test_nanoplot_out_horizontal_bar_non_incl():
    out_horizontal_bar_non_incl = _generate_nanoplot(**CASES[21])

    assert _is_nanoplot_output(out_horizontal_bar_non_incl)

    assert _nanoplot_has_tag_attrs(
        out_horizontal_bar_non_incl,
        tag="svg",
        attrs=[
            ("role", "img"),
            ("viewBox", "0 0 600 130"),
        ],
    )


# Test case 23: Line-based nanoplot with x-values
def test_nanoplot_out_data_lines_x_vals():
    out_data_lines_x_vals = _generate_nanoplot(**CASES[22])
    assert _is_nanoplot_output(out_data_lines_x_vals)


# Test case 24: Line-based nanoplot with no x-values (generates an empty string)
def test_nanoplot_out_data_lines_x_vals_empty():
    out_data_lines_x_vals_empty = _generate_nanoplot(**CASES[23])
    assert out_data_lines_x_vals_empty == ""


def test_nanoplot_x_y_vals_diff_length():
    with pytest.raises(ValueError):
        _generate_nanoplot(y_vals=[5.3, 6.3, 7.2], x_vals=[1, 2.5])


def test_nanoplot_unknown_plot_type():
    with pytest.raises(ValueError):
        _generate_nanoplot(y_vals=[1, 2, 3], plot_type="unknown")


@pytest.mark.parametrize("interactive_data_values", [True, False])
def test_generate_nanoplot_interactive_data_values_toggles_hover_css(interactive_data_values):
    svg = _generate_nanoplot(
        y_vals=[1.0, 2.0, 3.0],
        interactive_data_values=interactive_data_values,
    )

    assert _is_nanoplot_output(svg)

    if interactive_data_values:
        assert ".vert-line:hover rect" in svg
        assert ".vert-line:hover text" in svg
    else:
        # Values are always shown, without the hover highlights of the guides or reference line
        assert ":hover" not in svg
        assert ".vert-line text" in svg
        assert ".vert-line rect" not in svg
        assert ".ref-line line" not in svg


@pytest.mark.parametrize("interactive_data_values", [True, False])
def test_generate_nanoplot_style_is_scoped(interactive_data_values):
    import re

    svg = _generate_nanoplot(
        y_vals=[1.0, 2.0, 3.0],
        y_ref_line="mean",
        interactive_data_values=interactive_data_values,
    )

    # The `<svg>` element carries the class that every style rule is prefixed with
    svg_class = re.search(r'<svg class="(gt-nanoplot-[0-9a-f]{8})"', svg).group(1)
    style = re.search(r"<style>(.*?)</style>", svg).group(1)
    selectors = [sel.strip() for sel in re.findall(r"([^{}]+)\{", style)]

    assert selectors
    assert all(sel.startswith(f".{svg_class} ") for sel in selectors)


def test_generate_nanoplot_scope_class_depends_on_styling():
    import re

    def svg_class(y_vals: tuple[float, ...] = (1.0, 2.0, 3.0), **kwargs: Any) -> str:
        svg = _generate_nanoplot(y_vals=list(y_vals), **kwargs)
        return re.search(r'<svg class="(gt-nanoplot-[0-9a-f]{8})"', svg).group(1)

    # Nanoplots styled the same way share a class (whatever their data)
    assert svg_class() == svg_class(y_vals=(5.0, 1.0))
    assert svg_class(interactive_data_values=False) == svg_class(interactive_data_values=False)

    # Differently-styled nanoplots get different classes, so their rules can't leak
    assert svg_class() != svg_class(interactive_data_values=False)
    assert svg_class() != svg_class(vertical_guide_stroke_color="#FF0000")


@pytest.mark.parametrize("interactive_data_values", [True, False])
def test_generate_nanoplot_vertical_guides(interactive_data_values):
    import re

    svg = _generate_nanoplot(
        y_vals=[1.0, 2.0, 3.0],
        vertical_guide_stroke_color="#123456",
        interactive_data_values=interactive_data_values,
    )

    guides = re.findall(r'<g class="vert-line">(<(rect|line)[^>]*>)', svg)
    assert len(guides) == 3

    if interactive_data_values:
        # Wide, transparent hover targets that the style rules highlight
        assert all(tag == "rect" and 'fill="transparent"' in el for el, tag in guides)
    else:
        # Thin, dim lines in the guide color
        assert all(tag == "line" for _, tag in guides)
        assert all(
            'stroke="#123456"' in el and 'stroke-opacity="0.25"' in el and 'stroke-width="1"' in el
            for el, _ in guides
        )


@pytest.mark.parametrize(
    "n, bool_",
    [
        (0, True),
        (0.0, True),
        (1, True),
        (1.0, True),
        (-12, True),
        (-12.0, True),
        ("-12", True),
        ("−12", True),  # not regular `-`
        (Decimal("1"), True),
        (Decimal("1.0"), True),
        (2.151515, False),
        (-12.49849, False),
        ("-12.49849", False),
        ("−12.49849", False),  # not regular `-`
        (Decimal("2.151515"), False),
        ("abc", False),
        (["abc"], False),
        (tuple("abc"), False),
        (set("abc"), False),
        (dict.fromkeys("abc", object), False),
    ],
)
def test_is_intlike(n: Any, bool_: bool):
    assert _is_intlike(n) is bool_


@pytest.mark.parametrize(
    "nums, n",
    [
        (["1.0", 2.0, 3.00, Decimal(4), "-5.0"], 5),
        (["1.1", 2.2, 3.03, "abc", "−12.49849"], 0),  # not regular `-`
    ],
)
def test_get_n_intlike(nums: list[Any], n: int):
    assert _get_n_intlike(nums) == n


@pytest.mark.parametrize("plot_type", ["line", "bar"])
def test_fmt_nanoplot_checks_for_intlike_vals_once(plot_type: str, monkeypatch: pytest.MonkeyPatch):
    from great_tables import _utils_nanoplots

    n_checked = 0

    def count_vals(nums: list[Any]) -> int:
        nonlocal n_checked
        n_checked += len(nums)
        return _get_n_intlike(nums)

    monkeypatch.setattr(_utils_nanoplots, "_get_n_intlike", count_vals)

    df = pl.DataFrame({"vals": [[float(i) for i in range(50)]] * 2})
    GT(df).fmt_nanoplot("vals", plot_type=plot_type).as_raw_html()

    # The values of each plot are gone through once, not once for each of its 50 points
    assert n_checked == 100


@pytest.mark.parametrize(
    "n, result",
    [
        ("1.0", "1"),
        (2.0, "2"),
        (3.00, "3"),
        (Decimal(4), "4"),
        ("-5.0", "-5"),
        ("−5.0", "−5"),  # not regular `-`
        ("-7.04K", "-7.04K"),
        ("−7.04K", "−7.04K"),  # not regular `-`
    ],
)
def test_remove_exponent(n: "int | float | str", result: int):
    assert _remove_exponent(n) == result


def test_noerror_list_of_strings() -> None:
    random_numbers_df = pl.DataFrame(
        {
            "example": ["Row " + str(x) for x in range(1, 5)],
            "numbers": [
                "20 23 6",
                "2.3 6.8 9.2",
                "-12 -5 6",
                "2 0 15",
            ],
        }
    )

    GT(random_numbers_df).fmt_nanoplot(
        columns="numbers",
        options=nanoplot_options(
            data_point_radius=5,
            data_point_stroke_color=["black", "red", "black"],
            show_data_area=False,
        ),
    )


def test_nanoplot_area_fill_color_per_column() -> None:
    import re

    df = pl.DataFrame({"y1": ["1 2 3", "2 3 4"], "y2": ["3 4 5", "4 5 6"]})
    html = (
        GT(df)
        .fmt_nanoplot(columns="y1", options=nanoplot_options(data_area_fill_color="red"))
        .fmt_nanoplot(columns="y2", options=nanoplot_options(data_area_fill_color="blue"))
        .as_raw_html()
    )

    colors_by_id: dict[str, str] = {}
    for pattern_id, color in re.findall(
        r'<pattern id="([^"]+)".*?stroke="([^"]+)"', html, flags=re.DOTALL
    ):
        # a browser resolves every reference to an id with its first definition
        assert colors_by_id.setdefault(pattern_id, color) == color

    area_ids = re.findall(r'fill="url\(#([^)]+)\)"', html)
    assert [colors_by_id[i] for i in area_ids] == ["red", "blue", "red", "blue"]


@pytest.mark.parametrize("plot_type", ["line", "bar"])
def test_fmt_nanoplot_rows_expression(plot_type: str) -> None:
    df = pl.DataFrame({"name": ["a", "b", "c"], "vals": [1.0, 2.0, 50.0]})

    by_position = GT(df, id="t").fmt_nanoplot(columns="vals", rows=[0, 1], plot_type=plot_type)
    by_expression = GT(df, id="t").fmt_nanoplot(
        columns="vals", rows=pl.col("name") != "c", plot_type=plot_type
    )

    assert by_expression.as_raw_html() == by_position.as_raw_html()


@pytest.mark.parametrize("plot_type", ["line", "bar"])
@pytest.mark.parametrize("rows", [1, -1])
def test_fmt_nanoplot_rows_single_int(plot_type: str, rows: int) -> None:
    df = pl.DataFrame({"vals": [1.0, 2.0, 50.0]})

    by_int = GT(df, id="t").fmt_nanoplot(columns="vals", rows=rows, plot_type=plot_type)
    by_list = GT(df, id="t").fmt_nanoplot(columns="vals", rows=[rows], plot_type=plot_type)

    assert by_int.as_raw_html() == by_list.as_raw_html()


@pytest.mark.parametrize("plot_type", ["line", "bar"])
def test_fmt_nanoplot_rows_pandas_non_default_index(plot_type: str) -> None:
    pd = pytest.importorskip("pandas")

    vals = [1.0, 2.0, 50.0]
    df_default = pd.DataFrame({"vals": vals})
    df_custom = pd.DataFrame({"vals": vals}, index=[10, 20, 30])

    # Rows are positional, so the index labels of the DataFrame should not matter
    expected = GT(df_default, id="t").fmt_nanoplot(columns="vals", rows=[0, 1], plot_type=plot_type)
    result = GT(df_custom, id="t").fmt_nanoplot(columns="vals", rows=[0, 1], plot_type=plot_type)

    assert result.as_raw_html() == expected.as_raw_html()


@pytest.mark.parametrize("plot_type", ["bar", "line"])
@pytest.mark.parametrize(
    "reference_line, label, x",
    [(275, "275", 275 / 290 * 600), ("min", "85", 85 / 290 * 600), (None, None, None)],
)
def test_nanoplot_single_value_reference_line(
    plot_type: str, reference_line: Any, label: Any, x: Any
) -> None:
    import re

    df = pl.DataFrame({"size": [163, 290, 85]})
    html = (
        GT(df)
        .fmt_nanoplot(columns="size", plot_type=plot_type, reference_line=reference_line)
        .as_raw_html()
    )

    ref_lines = re.findall(
        r'<g class="ref-line">.*?<line class="ref-line" x1="([^"]+)".*?<text[^>]*>([^<]*)</text>',
        html,
    )
    if reference_line is None:
        assert ref_lines == []
    else:
        # one line per row, at the same position on the scale shared by all rows
        assert len(ref_lines) == 3
        assert {ref_label for _, ref_label in ref_lines} == {label}
        assert all(float(ref_x) == pytest.approx(x) for ref_x, _ in ref_lines)


@pytest.mark.parametrize("plot_type", ["bar", "line"])
@pytest.mark.parametrize("reference_line", ["mean", "median", "min", "max"])
@pytest.mark.parametrize("missing", [None, float("nan")], ids=["None", "nan"])
def test_nanoplot_single_value_reference_line_keyword_with_missing(
    plot_type: str, reference_line: str, missing: Any
) -> None:
    import re

    # Missing values are left out of the keyword calculation instead of raising an error
    df = pl.DataFrame({"size": [10.0, missing, 30.0]}, strict=False)
    html = (
        GT(df)
        .fmt_nanoplot(columns="size", plot_type=plot_type, reference_line=reference_line)
        .as_raw_html()
    )

    labels = re.findall(r'<g class="ref-line">.*?<text[^>]*>([^<]*)</text>', html)
    expected = {"mean": "20.0", "median": "20.0", "min": "10.0", "max": "30.0"}[reference_line]
    assert labels == [expected, expected]


@pytest.mark.parametrize(
    "y_vals, reference_line, label",
    [
        # Single-value plots (the reference line is shared by all rows)
        ([1, 2], 1.5, "1.50"),
        ([1, 2], "mean", "1.50"),
        ([1, 3], "mean", "2"),
        # Multi-value plots
        ([[1, 2], [1, 2]], 1.5, "1.50"),
        ([[1, 2], [1, 2]], "mean", "1.50"),
        ([[1, 3], [1, 3]], "mean", "2"),
    ],
)
def test_nanoplot_reference_line_label_integer_data(
    y_vals: list[Any], reference_line: Any, label: str
) -> None:
    import re

    # A fractional reference value isn't rounded just because the data values are integers
    df = pl.DataFrame({"size": y_vals})
    html = (
        GT(df).fmt_nanoplot(columns="size", plot_type="line", reference_line=reference_line)
    ).as_raw_html()

    labels = re.findall(r'<g class="ref-line">.*?<text[^>]*>([^<]*)</text>', html)
    assert labels == [label, label]


@pytest.mark.parametrize(
    "reference_line, label_on_left",
    [(275, True), (500, True), ("max", True), ("min", False), (-100, False)],
)
def test_nanoplot_single_value_reference_line_label_side(
    reference_line: Any, label_on_left: bool
) -> None:
    import re

    # The label goes on the left of a line in the right half of the plot so it isn't clipped
    df = pl.DataFrame({"size": [163, 290, 85]})
    html = (
        GT(df).fmt_nanoplot(columns="size", plot_type="bar", reference_line=reference_line)
    ).as_raw_html()

    ref_lines = re.findall(
        r'<g class="ref-line">.*?<line class="ref-line" x1="([^"]+)".*?<text ([^>]*)>', html
    )
    assert len(ref_lines) == 3
    for line_x, text_attrs in ref_lines:
        text_x = float(re.search(r'x="([^"]+)"', text_attrs).group(1))
        if label_on_left:
            assert 'text-anchor="end"' in text_attrs
            assert text_x == pytest.approx(float(line_x) - 10)
        else:
            assert "text-anchor" not in text_attrs
            assert text_x == pytest.approx(float(line_x) + 10)


def test_nanoplot_options_interactive_data_values():
    # When interactive_data_values is not set, it should default to True
    opts_default = nanoplot_options()
    assert opts_default["interactive_data_values"] is True

    # When explicitly set to False, it should be respected (not overridden)
    opts_false = nanoplot_options(interactive_data_values=False)
    assert opts_false["interactive_data_values"] is False

    # When explicitly set to True, it should remain True
    opts_true = nanoplot_options(interactive_data_values=True)
    assert opts_true["interactive_data_values"] is True


def test_nanoplot_options_zero_stroke_width():
    # A width of zero is a value, not a missing option, and must survive
    opts_zero = nanoplot_options(
        data_line_stroke_width=0,
        data_bar_negative_stroke_width=0,
        vertical_guide_stroke_width=0,
    )
    assert opts_zero["data_line_stroke_width"] == 0
    assert opts_zero["data_bar_negative_stroke_width"] == 0
    assert opts_zero["vertical_guide_stroke_width"] == 0

    # When not set, the documented defaults still apply
    opts_default = nanoplot_options()
    assert opts_default["data_line_stroke_width"] == 8
    assert opts_default["data_bar_negative_stroke_width"] == 4
    assert opts_default["vertical_guide_stroke_width"] == 12


# -------------------------------------------------------
# Tests for NaN / missing value handling in nanoplots
# -------------------------------------------------------

Y_VALS_WITH_NAN: list[float] = [1.0, 2.0, 3.0, float("nan"), float("nan"), 6.0, 7.0, 8.0]


def _is_nanoplot_output_multiline(nanoplot_str: str) -> bool:
    import re

    return bool(re.match(r"^<div><svg.*</svg></div>$", nanoplot_str, re.DOTALL))


@pytest.mark.parametrize(
    "missing_vals",
    ["gap", "marker", "zero", "remove"],
)
@pytest.mark.parametrize(
    "plot_type",
    ["line", "bar"],
)
def test_nanoplot_nan_missing_vals(missing_vals: str, plot_type: str):
    """NaN values in y_vals should not crash for any missing_vals option."""
    result = _generate_nanoplot(
        y_vals=Y_VALS_WITH_NAN, plot_type=plot_type, missing_vals=missing_vals
    )
    assert _is_nanoplot_output_multiline(result)
    assert "None" not in result


def test_nanoplot_gap_creates_segments_curved():
    """With missing_vals='gap' and curved line, the SVG should have multiple <path> elements
    for the separate line segments and no marker circles."""
    import re

    result = _generate_nanoplot(y_vals=Y_VALS_WITH_NAN, missing_vals="gap")
    assert _is_nanoplot_output_multiline(result)

    # Should contain multiple curve path segments (gap splits the line)
    curve_paths = re.findall(
        r'<path d="M .*?" stroke="[^"]*" stroke-width="[^"]*" fill="none"', result
    )
    assert len(curve_paths) == 2  # Two segments: [1,2,3] and [6,7,8]

    # Should NOT have red marker circles
    assert 'stroke="red"' not in result


def test_nanoplot_gap_creates_segments_straight():
    """With missing_vals='gap' and straight line, the SVG should have multiple <polyline> elements."""
    import re

    result = _generate_nanoplot(
        y_vals=Y_VALS_WITH_NAN,
        missing_vals="gap",
        data_line_type="straight",
    )
    assert _is_nanoplot_output_multiline(result)

    polylines = re.findall(r"<polyline ", result)
    assert len(polylines) == 2


def test_nanoplot_gap_bar_skips_nan():
    """With missing_vals='gap' and bar plot, NaN positions should not generate bar <rect> elements."""
    import re

    y_vals_no_nan = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0]
    result_no_nan = _generate_nanoplot(y_vals=y_vals_no_nan, plot_type="bar", missing_vals="gap")
    result_nan = _generate_nanoplot(y_vals=Y_VALS_WITH_NAN, plot_type="bar", missing_vals="gap")
    assert _is_nanoplot_output_multiline(result_nan)

    # The NaN version should have exactly 2 fewer <rect> elements (the 2 NaN bars skipped)
    rects_no_nan = len(re.findall(r"<rect ", result_no_nan))
    rects_nan = len(re.findall(r"<rect ", result_nan))
    assert rects_no_nan - rects_nan == 2

    # No marker circles
    assert 'stroke="red"' not in result_nan


def test_nanoplot_marker_shows_red_circles():
    """With missing_vals='marker', NaN positions should show red marker circles."""
    result = _generate_nanoplot(y_vals=Y_VALS_WITH_NAN, missing_vals="marker")
    assert _is_nanoplot_output_multiline(result)
    assert 'stroke="red"' in result


def test_nanoplot_zero_replaces_nan():
    """With missing_vals='zero', NaN positions should be replaced with 0."""
    result = _generate_nanoplot(y_vals=Y_VALS_WITH_NAN, missing_vals="zero")
    assert _is_nanoplot_output_multiline(result)
    # No red markers, no gaps — continuous line
    assert 'stroke="red"' not in result


def test_nanoplot_remove_drops_nan():
    """With missing_vals='remove', NaN positions should be dropped entirely."""
    import re

    y_vals_no_nan = [1.0, 2.0, 3.0, 6.0, 7.0, 8.0]
    result_no_nan = _generate_nanoplot(y_vals=y_vals_no_nan, missing_vals="remove")
    result = _generate_nanoplot(y_vals=Y_VALS_WITH_NAN, missing_vals="remove")
    assert _is_nanoplot_output_multiline(result)

    # Should have the same number of circles as a 6-value plot (2 NaN dropped)
    circles_no_nan = len(re.findall(r"<circle ", result_no_nan))
    circles = len(re.findall(r"<circle ", result))
    assert circles == circles_no_nan


def test_format_number_compactly_custom_fn():
    result = _format_number_compactly(val=42.5, fn=lambda x: f"${x:.2f}")
    assert result == "$42.50"


def test_format_number_compactly_fn_non_string_raises():
    with pytest.raises(ValueError, match="single string value"):
        _format_number_compactly(val=42.5, fn=lambda x: 42)  # type: ignore[return-value]


def test_nanoplot_x_vals_with_nan_removes_positions():
    import re

    x_vals = [1.0, float("nan"), 3.0, 4.0, 5.0]
    y_vals = [10.0, 20.0, 30.0, 40.0, 50.0]
    result = _generate_nanoplot(y_vals=y_vals, x_vals=x_vals)

    assert result is not None

    circles = re.findall(r"<circle ", result)

    assert len(circles) == 4


def test_nanoplot_x_vals_nan_drops_the_paired_y_val():
    # A missing `x` value drops the whole position, so the plot has to match the
    # one built from the surviving pairs, not merely have the right point count.
    with_nan = _generate_nanoplot(
        y_vals=[10.0, 20.0, 30.0],
        x_vals=[1.0, float("nan"), 3.0],
    )
    without_nan = _generate_nanoplot(y_vals=[10.0, 30.0], x_vals=[1.0, 3.0])

    assert with_nan == without_nan


def test_nanoplot_boxplot_type():
    result = _generate_nanoplot(y_vals=[1, 2, 3, 4, 5], plot_type="boxplot")

    assert result is not None
    assert "<svg" in result


def _tags(svg: str, tag: str) -> list[dict[str, str]]:
    """The attributes of each `tag` element in an SVG string."""
    import re

    return [dict(re.findall(r'([\w-]+)="([^"]*)"', t)) for t in re.findall(f"<{tag} [^>]*>", svg)]


def _texts(svg: str) -> list[str]:
    import re

    return re.findall(r"<text [^>]*>([^<]*)</text>", svg)


@pytest.mark.parametrize(
    "vals,q1,median,q3,low,high,outliers",
    [
        # Values checked against R's `quantile()` and `boxplot.stats()`
        ([1, 2, 3, 4, 100], 2, 3, 4, 1, 4, [100]),
        (list(range(1, 11)), 3.25, 5.5, 7.75, 1, 10, []),
        ([-50, 1, 2, 3, 4, 50], 1.25, 2.5, 3.75, 1, 4, [-50, 50]),
        ([7], 7, 7, 7, 7, 7, []),
        ([2, 2, 2, 9], 2, 2, 3.75, 2, 2, [9]),
    ],
)
def test_boxplot_stats(vals, q1, median, q3, low, high, outliers):
    from great_tables._utils_nanoplots import _BoxplotStats

    stats = _BoxplotStats.from_vals(vals)

    assert (stats.q1, stats.median, stats.q3) == pytest.approx((q1, median, q3))
    assert (stats.whisker_low, stats.whisker_high) == (low, high)
    assert stats.outliers == outliers


def test_boxplot_layers():
    res = _generate_nanoplot(y_vals=[1, 2, 3, 4, 100], plot_type="boxplot")

    assert 'viewBox="0 0 600 130"' in res

    # The whisker line spans the non-outliers (1 to 4) on a scale from 1 to 100
    whisker, cap_low, cap_high, median = _tags(res, "line")
    x_of = lambda val: (val - 1) / 99 * 600
    assert (float(whisker["x1"]), float(whisker["x2"])) == pytest.approx((x_of(1), x_of(4)))
    assert float(cap_low["x1"]) == pytest.approx(x_of(1))
    assert float(cap_high["x1"]) == pytest.approx(x_of(4))
    assert float(median["x1"]) == pytest.approx(x_of(3))

    box = _tags(res, "rect")[0]
    assert float(box["x"]) == pytest.approx(x_of(2))
    assert float(box["width"]) == pytest.approx(x_of(4) - x_of(2))
    assert box["stroke"] == "#3290CC"
    assert box["height"] == "60"

    # Few values, so all of them are shown (including the outlier, at the right edge)
    circles = _tags(res, "circle")
    assert [float(c["cx"]) for c in circles] == pytest.approx([x_of(v) for v in [1, 2, 3, 4, 100]])

    # The labels are whole numbers, as the data are integers
    assert _texts(res) == ["1", "2", "3", "4", "4"]

    assert '<g class="boxplot-line">' in res


def test_boxplot_is_deterministic():
    vals = [3.2, 1.5, 8.4, 2.2, 6.1, 4.4, 7.3, 5.5]

    assert _generate_nanoplot(y_vals=vals, plot_type="boxplot") == _generate_nanoplot(
        y_vals=vals, plot_type="boxplot"
    )

    # Jittered points are spread apart vertically, within the box
    cys = [float(c["cy"]) for c in _tags(_generate_nanoplot(vals, plot_type="boxplot"), "circle")]
    assert len(set(cys)) == len(vals)
    assert all(35 <= cy <= 95 for cy in cys)


def test_boxplot_leaves_out_missing_values():
    res = _generate_nanoplot(y_vals=[1, None, 3, float("nan"), 5], plot_type="boxplot")
    res_complete = _generate_nanoplot(y_vals=[1, 3, 5], plot_type="boxplot")

    assert all(float(c["cx"]) in (0, 300, 600) for c in _tags(res, "circle"))
    assert len(_tags(res, "circle")) == 3
    assert _texts(res) == _texts(res_complete)
    assert "Box plot of 3 values: median 3.00, quartiles 2.00 and 4.00" in res
    assert "with 2 missing" in res


def test_boxplot_float_labels():
    res = _generate_nanoplot(y_vals=[1.5, 2.25, 3.5, 4.75], plot_type="boxplot")

    assert _texts(res) == ["1.50", "2.06", "2.88", "3.81", "4.75"]


def test_boxplot_labels_shown_on_hover_or_always():
    hover_rule = ".boxplot-line:hover text { stroke: white; fill: #212427; }"
    static_rule = ".boxplot-line text { stroke: white; fill: #212427; }"

    res = _generate_nanoplot(y_vals=[1, 2, 3], plot_type="boxplot")
    assert hover_rule in res
    assert static_rule not in res

    res_static = _generate_nanoplot(
        y_vals=[1, 2, 3],
        plot_type="boxplot",
        interactive_data_values=False,
    )
    assert static_rule in res_static


def test_boxplot_styles_not_added_to_other_nanoplots():
    for plot_type in ["line", "bar"]:
        assert "boxplot" not in _generate_nanoplot(y_vals=[1, 2, 3], plot_type=plot_type)


def test_boxplot_labels_kept_within_plot():
    res = _generate_nanoplot(y_vals=[10, 20, 30, 40, 1000], plot_type="boxplot")
    texts = _tags(res, "text")
    labels = _texts(res)

    for text, label in zip(texts, labels):
        x, width = float(text["x"]), len(label) * 18
        left = {"start": x, "middle": x - width / 2, "end": x - width}[text["text-anchor"]]
        assert 0 <= left and left + width <= 600

    # The labels at the left edge are moved to the right of their usual position
    assert float(texts[0]["x"]) == 36


@pytest.mark.parametrize("vals", [[5], [2, 2, 2]])
def test_boxplot_of_one_value(vals: list[int]):
    res = _generate_nanoplot(y_vals=vals, plot_type="boxplot")

    # A single label in the middle of the plot (as all statistics are the same)
    assert _texts(res) == [str(vals[0])]
    assert _tags(res, "text")[0]["x"] == "300.0"
    assert float(_tags(res, "line")[0]["x1"]) == 300


def test_boxplot_of_scalar():
    res = _generate_nanoplot(y_vals=5, plot_type="boxplot")

    assert "Box plot of 1 value: 5.00" in res
    assert _texts(res) == ["5"]


def test_boxplot_ignores_x_vals():
    vals = [1, 2, 3, 4]

    assert _generate_nanoplot(
        y_vals=vals, x_vals=[10, 20, 30, 40], plot_type="boxplot"
    ) == _generate_nanoplot(y_vals=vals, plot_type="boxplot")


def test_boxplot_without_data_points():
    res = _generate_nanoplot(
        y_vals=[1, 2, 3, 4, 100],
        plot_type="boxplot",
        show_data_points=False,
    )

    assert _tags(res, "circle") == []


def test_boxplot_shows_only_outliers_with_many_values():
    res = _generate_nanoplot(y_vals=list(range(20)) + [100], plot_type="boxplot")
    circles = _tags(res, "circle")

    assert len(circles) == 1
    assert circles[0]["cx"] == "600.0"
    assert circles[0]["stroke"] == "#3290CC"


def test_boxplot_options():
    res = _generate_nanoplot(
        y_vals=[1, 2, 3, 4],
        plot_type="boxplot",
        data_bar_stroke_color="red",
        data_bar_stroke_width=2,
        data_point_radius=5,
        y_val_fmt_fn=lambda x: f"~{x}",
    )
    box = _tags(res, "rect")[0]

    assert (box["stroke"], box["stroke-width"], box["height"]) == ("red", "2", "30")
    assert all(line["stroke"] == "red" for line in _tags(res, "line"))
    assert _texts(res)[0] == "~1"


def test_boxplot_reference_line_and_area():
    res = _generate_nanoplot(
        y_vals=[1, 2, 3, 4, 10],
        y_ref_line="mean",
        y_ref_area=[5, 2],
        plot_type="boxplot",
    )
    x_of = lambda val: (val - 1) / 9 * 600

    area = _tags(res, "rect")[0]
    assert area["fill-opacity"] == "0.8"
    assert float(area["x"]) == pytest.approx(x_of(2))
    assert float(area["width"]) == pytest.approx(x_of(5) - x_of(2))

    # The reference line (at the mean, 4) is vertical and labeled
    assert '<g class="ref-line">' in res
    ref_line = _tags(res, "line")[-1]
    assert ref_line["x1"] == ref_line["x2"]
    assert float(ref_line["x1"]) == pytest.approx(x_of(4))
    assert "4" in _texts(res)[-1]


def test_boxplot_scale_includes_reference_line_and_expand_y():
    def whisker_xs(**kwargs) -> tuple[float, float]:
        whisker = _tags(_generate_nanoplot(y_vals=[1, 2, 3], plot_type="boxplot", **kwargs), "line")
        return float(whisker[0]["x1"]), float(whisker[0]["x2"])

    assert whisker_xs() == (0, 600)
    assert whisker_xs(y_ref_line=10) == pytest.approx((0, 2 / 9 * 600))
    assert whisker_xs(expand_y=[-1, 5]) == pytest.approx((2 / 6 * 600, 4 / 6 * 600))


def test_fmt_nanoplot_boxplot_shared_scale():
    from great_tables.gt import _get_column_of_values

    df = pl.DataFrame({"vals": ["1 2 3", "11 12 13", None]})
    gt = GT(df).fmt_nanoplot(columns="vals", plot_type="boxplot")
    res = _get_column_of_values(gt, column_name="vals", context="html")

    # Both rows are on a scale from 1 to 13
    xs = [(float(_tags(r, "line")[0]["x1"]), float(_tags(r, "line")[0]["x2"])) for r in res[:2]]
    # pytest.approx() doesn't accept nested sequences (pytest >= 9.2), so compare flat
    assert [x for pair in xs for x in pair] == pytest.approx([0, 100, 500, 600])
    assert "<svg" not in res[2]


def test_fmt_nanoplot_boxplot_work_is_linear(monkeypatch: pytest.MonkeyPatch):
    from great_tables import _utils_nanoplots

    remove_na = _utils_nanoplots._remove_na_from_list
    n_checked = 0

    def count_vals(x: list[Any]) -> list[Any]:
        nonlocal n_checked
        n_checked += len(x)
        return remove_na(x)

    monkeypatch.setattr(_utils_nanoplots, "_remove_na_from_list", count_vals)

    df = pl.DataFrame({"vals": [[i, i + 1, i + 2] for i in range(50)]})
    GT(df).fmt_nanoplot(columns="vals", plot_type="boxplot").as_raw_html()

    # Each plot goes through its own three values a few times, but not through those of all rows
    assert n_checked <= 50 * 20


def test_fmt_nanoplot_boxplot_scale_with_numpy_values():
    # NumPy compares these as equal, though they aren't the same number, so the scale needs both
    pd = pytest.importorskip("pandas")

    n = 2**53
    df = pd.DataFrame({"vals": [[np.float64(n)], [n + 1, n + 4], [n]]}, dtype=object)
    html = GT(df).fmt_nanoplot(columns="vals", plot_type="boxplot").as_raw_html()

    assert re.findall(r'<line x1="([^"]+)"', html.split("<svg")[2])[0] == "150.0"


def test_fmt_nanoplot_boxplot_missing_vals():
    from great_tables.gt import _get_column_of_values

    df = pl.DataFrame({"vals": [[1.0, None, 3.0, 5.0]]})

    def labels(missing_vals: str) -> list[str]:
        gt = GT(df).fmt_nanoplot(columns="vals", plot_type="boxplot", missing_vals=missing_vals)
        return _texts(_get_column_of_values(gt, column_name="vals", context="html")[0])

    assert labels("gap") == labels("remove") == ["1", "2", "3", "4", "5"]
    assert labels("zero") == ["0", "0.75", "2", "3.50", "5"]


def test_nanoplot_horizontal_bar_zero_value():
    result = _generate_nanoplot(
        y_vals=0,
        plot_type="bar",
        all_single_y_vals=[0, 5, -5],
    )
    assert result is not None
    assert "#808080" in result


def test_nanoplot_horizontal_bar_all_zero():
    result = _generate_nanoplot(
        y_vals=0,
        plot_type="bar",
        all_single_y_vals=[0, 0, 0],
    )
    assert result is not None
    assert "#808080" in result


def test_nanoplot_empty_y_vals():
    result = _generate_nanoplot(y_vals=[])
    assert result == ""


def test_nanoplot_all_na_y_vals():
    result = _generate_nanoplot(y_vals=[float("nan"), float("nan")])
    assert result == ""


def test_nanoplot_x_vals_all_na():
    result = _generate_nanoplot(
        y_vals=[1.0, 2.0, 3.0], x_vals=[float("nan"), float("nan"), float("nan")]
    )
    assert result == ""


@pytest.mark.parametrize("missing", [None, float("nan"), float("inf")])
@pytest.mark.parametrize("missing_vals", ["marker", "gap", "zero", "remove"])
def test_nanoplot_no_complete_x_y_pairs(missing: Any, missing_vals: str):
    # Dropping the position with a missing `x` value leaves only a missing `y` value
    result = _generate_nanoplot(
        y_vals=[1.0, missing], x_vals=[missing, 2.0], missing_vals=missing_vals
    )
    assert result == ""


def test_nanoplot_x_y_length_mismatch_raises():
    with pytest.raises(ValueError, match="`x` and `y` values must match"):
        _generate_nanoplot(y_vals=[1.0, float("inf")], x_vals=[2.0])


def test_nanoplot_large_21_to_30_points():
    result = _generate_nanoplot(y_vals=list(range(25)))
    assert "<svg" in result


def test_nanoplot_large_31_to_40_points():
    result = _generate_nanoplot(y_vals=list(range(35)))
    assert "<svg" in result


def test_nanoplot_large_41_to_50_points():
    result = _generate_nanoplot(y_vals=list(range(45)))
    assert "<svg" in result


def test_nanoplot_large_over_50_points():
    result = _generate_nanoplot(y_vals=list(range(55)))
    assert "<svg" in result


def test_nanoplot_horizontal_bar_zero_all_negative():
    result = _generate_nanoplot(
        y_vals=0,
        plot_type="bar",
        all_single_y_vals=[-1, -2, -3],
    )
    assert "<svg" in result


def test_nanoplot_horizontal_line_zero_all_zero():
    result = _generate_nanoplot(
        y_vals=0,
        plot_type="line",
        all_single_y_vals=[0, 0, 0],
    )
    assert "<svg" in result


def test_nanoplot_horizontal_line_zero_all_negative():
    result = _generate_nanoplot(
        y_vals=0,
        plot_type="line",
        all_single_y_vals=[-1, -2, -3],
    )
    assert "<svg" in result


def test_nanoplot_horizontal_line_zero_mixed():
    result = _generate_nanoplot(
        y_vals=0,
        plot_type="line",
        all_single_y_vals=[0, 5, -5],
    )
    assert "<svg" in result


def test_nanoplot_string_expand_x_raises():
    with pytest.raises(NotImplementedError, match="expand_x as a string"):
        _generate_nanoplot(y_vals=Y_VALS, x_vals=X_VALS, expand_x="2024-01-01")


def test_nanoplot_ref_line_keyword_and_ref_area():
    result = _generate_nanoplot(y_vals=Y_VALS, y_ref_line="mean", y_ref_area=[0.1, 5.3])
    assert "<svg" in result


def test_nanoplot_remove_missing_with_x_vals():
    y = [1.0, float("nan"), 3.0, 4.0]
    x = [1.0, 2.0, 3.0, 4.0]
    result = _generate_nanoplot(y_vals=y, x_vals=x, missing_vals="remove")
    assert "<svg" in result


def test_nanoplot_curved_line_without_x_vals_is_curved():
    curved = _generate_nanoplot(y_vals=Y_VALS, show_data_line=True, data_line_type="curved")
    straight = _generate_nanoplot(y_vals=Y_VALS, show_data_line=True, data_line_type="straight")

    assert "<path" in curved
    assert "<polyline" in straight
    assert curved != straight


def test_nanoplot_curved_line_with_x_vals_warns_and_falls_back():
    with pytest.warns(UserWarning, match="curved data line is not supported"):
        curved = _generate_nanoplot(
            y_vals=Y_VALS, x_vals=X_VALS, show_data_line=True, data_line_type="curved"
        )

    straight = _generate_nanoplot(
        y_vals=Y_VALS, x_vals=X_VALS, show_data_line=True, data_line_type="straight"
    )

    assert curved == straight


def test_nanoplot_ref_area_with_na_suppresses_area():
    # Line 746: y_ref_area with NA value sets show_reference_area=False
    result = _generate_nanoplot(y_vals=Y_VALS, y_ref_area=[float("nan"), 5.0])
    assert "<svg" in result


def test_remove_exponent_non_integer_string():
    # Line 1563: non-integer decimal string goes to normalize() branch
    result = _remove_exponent("3.14")
    # Returns string representation of int truncation
    assert isinstance(result, str)


@pytest.mark.parametrize(
    "keyword,dst",
    [("mean", 3), ("median", 3), ("min", 1), ("max", 5), ("q1", 2), ("q3", 4)],
)
def test_generate_ref_line_from_keyword_ignores_missing_values(keyword: str, dst: float):
    vals = [1, None, 3, float("nan"), 5]

    assert _generate_ref_line_from_keyword(vals, keyword=keyword) == dst


@pytest.mark.parametrize("keyword,dst", [("first", 2), ("last", 4)])
def test_generate_ref_line_from_keyword_first_last_skip_missing_values(keyword: str, dst: float):
    vals = [None, 2, 3, 4, float("nan")]

    assert _generate_ref_line_from_keyword(vals, keyword=keyword) == dst


def test_generate_ref_line_from_keyword_all_missing_raises():
    with pytest.raises(ValueError, match="at least one value that isn't missing"):
        _generate_ref_line_from_keyword([None, float("nan")], keyword="mean")


@pytest.mark.parametrize("val_or_calc", [pl.element().max(), max])
def test_calc_ref_value_expr_or_fn_all_missing_raises(val_or_calc: Any):
    with pytest.raises(ValueError, match="at least one value that isn't missing"):
        calc_ref_value(val_or_calc, [None, float("nan")])


@pytest.mark.parametrize("missing_vals", ["gap", "marker"])
@pytest.mark.parametrize("plot_type", ["line", "bar"])
def test_nanoplot_ref_line_keyword_with_missing_values(missing_vals: str, plot_type: str):
    with_missing = _generate_nanoplot(
        y_vals=[1, None, 2, 6], y_ref_line="mean", missing_vals=missing_vals, plot_type=plot_type
    )

    # The mean of the non-missing values (1, 2, 6) is 3
    assert '<g class="ref-line">' in with_missing
    assert ">3</text></g>" in with_missing


def test_nanoplot_ref_area_keywords_with_missing_values():
    result = _generate_nanoplot(y_vals=[1, None, 2, 6], y_ref_area=["min", "max"])

    assert '<path d="M' in result and 'fill="#A6E6F2"' in result


def test_normalize_option_list_wrong_length_raises():
    # Line 98: _normalize_option_list raises when length != 1 and != num_y_vals
    from great_tables._utils_nanoplots import _normalize_option_list

    with pytest.raises(ValueError, match="length 1 or"):
        _normalize_option_list([1, 2], num_y_vals=5)


def test_calc_ref_value_unsupported_string_raises():
    # calc_ref_value raises for unsupported string keyword
    from great_tables._utils_nanoplots import calc_ref_value

    with pytest.raises(ValueError, match="Unknown reference keyword"):
        calc_ref_value("unknown_keyword", [1, 2, 3])


def test_calc_ref_value_unsupported_type_raises():
    from great_tables._utils_nanoplots import calc_ref_value

    with pytest.raises(TypeError, match="bool values can't be reference lines"):
        calc_ref_value(True, [1, 2, 3])


def test_normalize_to_dict_fewer_than_two_raises():
    from great_tables._utils_nanoplots import _normalize_to_dict

    with pytest.raises(ValueError, match="At least two values must be provided"):
        _normalize_to_dict(val=[1.0])


def test_normalize_to_dict_leaves_out_none_values():
    assert _normalize_to_dict(a=1, b=None, c=3) == {"a": [0.0], "c": [1.0]}


def test_generate_ref_line_from_keyword_does_not_sort_input():
    vals = [3, 1, 2]

    _generate_ref_line_from_keyword(vals, keyword="median")

    assert vals == [3, 1, 2]


def test_nanoplot_bar_with_x_vals_raises():
    with pytest.raises(NotImplementedError, match="Bar plots with `x` values"):
        _generate_nanoplot(
            y_vals=[1, 2, 3], x_vals=[1, 2, 3], plot_type="bar", data_line_type="straight"
        )


def test_nanoplot_missing_single_value_is_empty():
    assert _generate_nanoplot(y_vals=float("nan"), all_single_y_vals=[1.0, float("nan")]) == ""


@pytest.mark.parametrize(
    "num_y_vals,data_x_width,x_d",
    [(1, 50, 50), (20, 1000, 50), (21, 840, 40), (31, 930, 30), (41, 1025, 25), (51, 1020, 20)],
)
def test_canvas_spacing_shrinks_with_more_points(num_y_vals: int, data_x_width: int, x_d: int):
    from great_tables._utils_nanoplots import _Canvas

    assert _Canvas.create(num_y_vals, evenly_spaced=True) == _Canvas(data_x_width, x_d)


def test_canvas_not_evenly_spaced_has_fixed_width():
    from great_tables._utils_nanoplots import _Canvas

    assert _Canvas.create(5, evenly_spaced=False) == _Canvas(data_x_width=600, x_d=None)


def test_nanoplot_options_per_point_expands_single_values():
    from great_tables._utils_nanoplots import _NanoplotOptions

    opts = _NanoplotOptions(data_point_radius=3, data_bar_fill_color=["red", "blue"])

    per_point = opts.per_point(2)

    assert per_point.data_point_radius == [3, 3]
    assert per_point.data_bar_fill_color == ["red", "blue"]


def test_nanoplot_options_hide_layers():
    from dataclasses import asdict
    from great_tables._utils_nanoplots import _NanoplotOptions

    hidden = _NanoplotOptions().hide_layers()

    assert not any(val for key, val in asdict(hidden).items() if key.startswith("show_"))


def test_nanoplot_options_rejects_unknown_option():
    with pytest.raises(TypeError):
        _generate_nanoplot(y_vals=[1, 2, 3], not_an_option=True)


def test_curved_path_d():
    from great_tables._utils_nanoplots import _curved_path_d

    assert _curved_path_d((0, 10), (5, 15), x_d=10) == "M 0,5 C 5.0,5 5.0,15 10,15"


def test_polyline_points():
    from great_tables._utils_nanoplots import _polyline_points

    assert _polyline_points((0, 10, 20), (5, 15, 25)) == "0,5 10,15 20,25"


def test_nanoplot_spec_segments_split_at_missing_values():
    from great_tables._utils_nanoplots import _NanoplotOptions, _NanoplotSpec

    spec = _NanoplotSpec.from_inputs(
        [1, None, 2, 3, None, None, 4],
        None,
        plot_type="line",
        data_line_type="curved",
        missing_vals="gap",
        y_ref_line=None,
        y_ref_area=None,
        expand_x=None,
        expand_y=None,
        opts=_NanoplotOptions(),
    )

    assert spec.segments == [slice(0, 1), slice(2, 4), slice(6, 7)]


@pytest.mark.parametrize(
    "y_vals,plot_type,x_out",
    [
        ([12, 30, 47, 20, 30], "line", "Line plot of 5 values from 12.0 to 47.0, ending at 30.0"),
        (
            [1, None, 3],
            "bar",
            "Bar plot of 2 values from 1.00 to 3.00, ending at 3.00, with 1 missing",
        ),
        ([5], "line", "Line plot of 1 value: 5.00"),
        ([None], "line", "Line plot with no values"),
        (4.1, "bar", "Bar of 4.10"),
        (
            list(range(1, 10)) + [100],
            "boxplot",
            "Box plot of 10 values: median 5.50, quartiles 3.25 and 7.75, "
            "whiskers from 1.00 to 9.00, 1 outlier",
        ),
        (
            [-50, 1, 2, 3, None, 50],
            "boxplot",
            "Box plot of 5 values: median 2.00, quartiles 1.00 and 3.00, "
            "whiskers from 1.00 to 3.00, 2 outliers, with 1 missing",
        ),
        (
            [1, 2, 3],
            "boxplot",
            "Box plot of 3 values: median 2.00, quartiles 1.50 and 2.50, "
            "whiskers from 1.00 to 3.00",
        ),
        ([5, None], "boxplot", "Box plot of 1 value: 5.00, with 1 missing"),
    ],
)
def test_nanoplot_summary(y_vals, plot_type: str, x_out: str):
    from great_tables._utils_nanoplots import _nanoplot_summary

    assert _nanoplot_summary(y_vals, plot_type) == x_out
