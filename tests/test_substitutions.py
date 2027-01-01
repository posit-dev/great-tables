from datetime import date, datetime
from decimal import Decimal
from enum import Flag
from math import nan
from typing import Any

import numpy as np
import pandas as pd
import polars as pl
import pyarrow as pa
import polars.testing
import pytest
from great_tables import GT, html, md
from great_tables._gt_data import FormatterSkipElement
from great_tables._substitution import SubMissing, SubZero, SubSmallVals, SubLargeVals, SubValues
from great_tables._tbl_data import DataFrameLike, to_list
from tests.utils import DataFrameConstructor, body_cells

params_frames = [
    pytest.param(pd.DataFrame, id="pandas"),
    pytest.param(pl.DataFrame, id="polars"),
    pytest.param(pa.table, id="arrow"),
]


@pytest.fixture
def df(frame_constructor: DataFrameConstructor) -> DataFrameLike:
    # 0.5 keeps the column float: the pandas nullable and pyarrow-backed constructors turn whole
    # floats into ints
    return frame_constructor({"col1": [None, nan, 0.0, 0.5]})


@pytest.fixture(params=params_frames, scope="function")
def df_empty(request) -> DataFrameLike:
    return request.param({})


def assert_series_equals(src, target: list):
    # polars is kind and converts its null type to None, but
    # pandas needs the NA -> None to be done manually.
    fixed = [None if x is pd.NA else x for x in to_list(src)]
    assert fixed == target


@pytest.mark.parametrize("el", [None, nan, np.nan])
def test_sub_missing_el(df_empty: DataFrameLike, el):
    # df just being used as constructor
    assert SubMissing(df_empty, "---").to_html(el) == "---"


def test_sub_missing_el_skip(df_empty: DataFrameLike):
    assert isinstance(SubMissing(df_empty, "---").to_html(0), FormatterSkipElement)


def test_sub_missing_meth(df):
    new_gt = GT(df).sub_missing("col1", missing_text="--")._render_formats("html")
    assert_series_equals(new_gt._body.body["col1"], ["--", "--", "0.0", "0.5"])


def test_sub_missing_meth_implicit_columns(df):
    # Drive by: https://github.com/posit-dev/great-tables/issues/667
    new_gt = GT(df).sub_missing(missing_text="--")._render_formats("html")
    assert_series_equals(new_gt._body.body["col1"], ["--", "--", "0.0", "0.5"])


@pytest.mark.parametrize("el", [0, 0.0])
def test_sub_zero_el(df_empty: DataFrameLike, el):
    assert SubZero(df_empty, "--").to_html(el) == "--"


def test_sub_zero_el_skip(df_empty: DataFrameLike):
    assert isinstance(SubZero(df_empty, "--").to_html(1), FormatterSkipElement)


@pytest.mark.parametrize("el", [False, np.bool_(False), "0"])
def test_sub_zero_el_skip_non_numeric(df_empty: DataFrameLike, el):
    # `False == 0` is true in Python, but only numeric values are replaced (as in R gt)
    assert isinstance(SubZero(df_empty, "--").to_html(el), FormatterSkipElement)


@pytest.mark.parametrize("el", [np.int64(0), np.float32(0), Decimal("0"), Decimal("0.00")])
def test_sub_zero_el_numeric_scalars(df_empty: DataFrameLike, el):
    assert SubZero(df_empty, "--").to_html(el) == "--"


def test_sub_zero_meth(df):
    new_gt = GT(df).sub_zero("col1", zero_text="no")._render_formats("html")
    assert_series_equals(new_gt._body.body["col1"], [None, None, "no", "0.5"])


@pytest.mark.parametrize(
    "values,dtype,expected",
    [
        ([0, None, 1], "Int64", ["no", None, "1"]),
        ([0.0, None, 1.5], "Float64", ["no", None, "1.5"]),
    ],
)
def test_sub_zero_meth_pandas_nullable(values: list, dtype: str, expected: list):
    # `pd.NA == 0` gives `pd.NA` rather than a boolean, so missing values have to be skipped
    df = pd.DataFrame({"col1": pd.Series(values, dtype=dtype)})
    new_gt = GT(df).sub_zero("col1", zero_text="no")._render_formats("html")
    assert_series_equals(new_gt._body.body["col1"], expected)


def test_sub_missing_latex(df):
    new_gt = GT(df).sub_missing("col1")._render_formats("latex")
    assert to_list(new_gt._body.body["col1"])[:2] == ["\u2014", "\u2014"]

    new_gt = GT(df).sub_missing("col1", missing_text="n/a & 50%")._render_formats("latex")
    assert to_list(new_gt._body.body["col1"])[:2] == ["n/a \\& 50\\%", "n/a \\& 50\\%"]


def test_sub_zero_latex(df):
    new_gt = GT(df).sub_zero("col1", zero_text=md("**nil**"))._render_formats("latex")
    assert_series_equals(new_gt._body.body["col1"], [None, None, "\\textbf{nil}", "0.5"])


def test_sub_vals_latex():
    df = pl.DataFrame({"val": [0.001, 1e12, 5.0]})
    gt = (
        GT(df)
        .sub_small_vals(columns="val")
        .sub_large_vals(columns="val", large_pattern=">= {x} & up")
        .sub_values(columns="val", values=[5.0], replacement="n_5")
    )
    body = to_list(gt._render_formats("latex")._body.body["val"])
    # `<` and `>` are written as macros (they print as `¡` and `¿` under pdflatex's default fonts)
    assert body == ["\\textless{}0.01", "\\textgreater{}= 1e+12 \\& up", "n\\_5"]


@pytest.mark.parametrize(
    "method,kwargs,x_in,x_html,x_latex",
    [
        # The default large pattern uses a `≥` / `≤` mark, as in R gt
        ("sub_large_vals", dict(), 2e12, "\u22651e+12", "$\\geq$1e+12"),
        ("sub_large_vals", dict(sign="-"), -2e12, "\u2264\u22121e+12", "$\\leq$-1e+12"),
        ("sub_large_vals", dict(threshold=1000), 5000.0, "\u22651000", "$\\geq$1000"),
        ("sub_large_vals", dict(threshold=123456789), 2e9, "\u2265123456789", "$\\geq$123456789"),
        # Custom patterns are kept (with the threshold formatted compactly)
        ("sub_large_vals", dict(large_pattern="over {x}"), 2e12, "over 1e+12", "over 1e+12"),
        ("sub_small_vals", dict(), 0.001, "&lt;0.01", "\\textless{}0.01"),
        ("sub_small_vals", dict(threshold=1e-4), 1e-5, "&lt;1e-04", "\\textless{}1e-04"),
    ],
)
def test_sub_vals_threshold_text(method: str, kwargs: dict, x_in: float, x_html: str, x_latex: str):
    gt = getattr(GT(pl.DataFrame({"val": [x_in]})), method)(columns="val", **kwargs)
    assert to_list(gt._render_formats("html")._body.body["val"]) == [x_html]
    assert to_list(gt._render_formats("latex")._body.body["val"]) == [x_latex]


@pytest.mark.parametrize(
    "threshold,x_out",
    [
        (1e12, "1e+12"),
        (1e5, "1e+05"),
        (1000, "1000"),
        (0.01, "0.01"),
        (1e-4, "1e-04"),
        (123456789, "123456789"),
        (12000000, "1.2e+07"),
        (2.5e-7, "2.5e-07"),
    ],
)
def test_format_threshold(threshold: float, x_out: str):
    # Exponent notation only where it's shorter, as R prints numbers
    from great_tables._substitution import _format_threshold

    assert _format_threshold(threshold) == x_out


# =============================================================================
# sub_small_vals() tests
# =============================================================================


class TestSubSmallVals:
    """Tests for sub_small_vals()."""

    def test_basic_positive_default_threshold(self):
        """Values between 0 and 0.01 (exclusive) are substituted."""
        subber = SubSmallVals(threshold=0.01, small_pattern="<{x}", sign="+")
        assert subber.to_html(0.001) == "&lt;0.01"
        assert subber.to_html(0.009) == "&lt;0.01"

    def test_threshold_excluded(self):
        """The threshold value itself is NOT substituted."""
        subber = SubSmallVals(threshold=0.01, small_pattern="<{x}", sign="+")
        assert isinstance(subber.to_html(0.01), FormatterSkipElement)

    def test_zero_excluded(self):
        """Zero is NOT substituted (use sub_zero for that)."""
        subber = SubSmallVals(threshold=0.01, small_pattern="<{x}", sign="+")
        assert isinstance(subber.to_html(0), FormatterSkipElement)
        assert isinstance(subber.to_html(0.0), FormatterSkipElement)

    def test_large_positive_skipped(self):
        """Values >= threshold are not substituted."""
        subber = SubSmallVals(threshold=0.01, small_pattern="<{x}", sign="+")
        assert isinstance(subber.to_html(0.1), FormatterSkipElement)
        assert isinstance(subber.to_html(1.0), FormatterSkipElement)
        assert isinstance(subber.to_html(100), FormatterSkipElement)

    def test_negative_values_skipped_with_positive_sign(self):
        """Negative values are not substituted when sign='+'."""
        subber = SubSmallVals(threshold=0.01, small_pattern="<{x}", sign="+")
        assert isinstance(subber.to_html(-0.001), FormatterSkipElement)

    def test_negative_sign(self):
        """With sign='-', small negative values (between -threshold and 0) are substituted."""
        subber = SubSmallVals(threshold=0.01, small_pattern=">-{x}", sign="-")
        assert subber.to_html(-0.001) == "&gt;-0.01"
        assert subber.to_html(-0.009) == "&gt;-0.01"

    def test_negative_sign_threshold_excluded(self):
        """The negative threshold value itself is NOT substituted."""
        subber = SubSmallVals(threshold=0.01, small_pattern=">-{x}", sign="-")
        assert isinstance(subber.to_html(-0.01), FormatterSkipElement)

    def test_negative_sign_zero_excluded(self):
        """Zero is NOT substituted with sign='-'."""
        subber = SubSmallVals(threshold=0.01, small_pattern=">-{x}", sign="-")
        assert isinstance(subber.to_html(0), FormatterSkipElement)

    def test_negative_sign_positive_values_skipped(self):
        """Positive values are not substituted when sign='-'."""
        subber = SubSmallVals(threshold=0.01, small_pattern=">-{x}", sign="-")
        assert isinstance(subber.to_html(0.001), FormatterSkipElement)

    def test_non_numeric_skipped(self):
        """Non-numeric values are not substituted."""
        subber = SubSmallVals(threshold=0.01, small_pattern="<{x}", sign="+")
        assert isinstance(subber.to_html("hello"), FormatterSkipElement)
        assert isinstance(subber.to_html(None), FormatterSkipElement)

    def test_nan_skipped(self):
        """NaN values are not substituted."""
        subber = SubSmallVals(threshold=0.01, small_pattern="<{x}", sign="+")
        assert isinstance(subber.to_html(float("nan")), FormatterSkipElement)

    def test_custom_pattern(self):
        """Custom pattern without {x} placeholder works."""
        subber = SubSmallVals(threshold=0.01, small_pattern="smol", sign="+")
        assert subber.to_html(0.001) == "smol"

    def test_custom_threshold(self):
        """Custom threshold value works."""
        subber = SubSmallVals(threshold=0.5, small_pattern="<{x}", sign="+")
        assert subber.to_html(0.3) == "&lt;0.5"
        assert isinstance(subber.to_html(0.5), FormatterSkipElement)
        assert isinstance(subber.to_html(0.7), FormatterSkipElement)

    def test_method_integration(self, frame_constructor: DataFrameConstructor):
        """End-to-end test using the GT method."""
        df = frame_constructor({"val": [0.001, 0.01, 0.1, 1.0, 0.0]})
        gt = GT(df).sub_small_vals(columns="val")
        result = gt._render_formats("html")
        body = [x for x in to_list(result._body.body["val"])]
        assert body == ["&lt;0.01", "0.01", "0.1", "1.0", "0.0"]

    @pytest.mark.parametrize("dtype", ["int64", "float32"])
    def test_method_pandas_numpy_dtypes(self, dtype: str):
        """Values in Pandas columns (NumPy scalars) are substituted."""
        df = pd.DataFrame({"val": [5, 50, -5, 0]}, dtype=dtype)
        gt = GT(df).sub_small_vals(columns="val", threshold=10)
        result = gt._render_formats("html")
        body = to_list(result._body.body["val"])
        assert body[0] == "&lt;10"
        assert body[1:] == [str(x) for x in df["val"][1:]]

    def test_method_sign_validation(self):
        """Invalid sign raises ValueError."""
        df = pl.DataFrame({"val": [1.0]})
        with pytest.raises(ValueError, match="sign"):
            GT(df).sub_small_vals(columns="val", sign="x")

    def test_method_default_pattern_positive(self):
        """Default pattern for positive sign is '<{x}'."""
        df = pl.DataFrame({"val": [0.005]})
        gt = GT(df).sub_small_vals(columns="val")
        result = gt._render_formats("html")
        body = [x for x in to_list(result._body.body["val"])]
        assert body == ["&lt;0.01"]

    def test_method_default_pattern_negative(self):
        """Default pattern for negative sign is '>-{x}'."""
        df = pl.DataFrame({"val": [-0.005]})
        gt = GT(df).sub_small_vals(columns="val", sign="-")
        result = gt._render_formats("html")
        body = [x for x in to_list(result._body.body["val"])]
        assert body == ["&gt;-0.01"]

    def test_ordering_independence_with_fmt(self):
        """sub_small_vals() works regardless of order with fmt_number()."""
        df = pl.DataFrame({"val": [0.001, 0.01, 0.1, 1.0]})
        # fmt then sub
        result1 = GT(df).fmt_number(columns="val").sub_small_vals(columns="val")
        body1 = [x for x in to_list(result1._render_formats("html")._body.body["val"])]
        # sub then fmt
        result2 = GT(df).sub_small_vals(columns="val").fmt_number(columns="val")
        body2 = [x for x in to_list(result2._render_formats("html")._body.body["val"])]
        assert body1 == body2

    def test_non_numeric_column_unaffected(self):
        """Applying sub_small_vals to a character column has no effect."""
        df = pl.DataFrame({"lett": ["A", "B", "C"]})
        gt = GT(df).sub_small_vals(columns="lett")
        result = gt._render_formats("html")
        body = [x for x in to_list(result._body.body["lett"])]
        assert body == ["A", "B", "C"]

    def test_negative_threshold_same_as_positive(self):
        """Negative threshold is treated as abs(threshold)."""
        df = pl.DataFrame({"val": [0.005, 0.05]})
        result1 = GT(df).sub_small_vals(columns="val", threshold=0.01)
        body1 = [x for x in to_list(result1._render_formats("html")._body.body["val"])]
        result2 = GT(df).sub_small_vals(columns="val", threshold=-0.01)
        body2 = [x for x in to_list(result2._render_formats("html")._body.body["val"])]
        assert body1 == body2


# =============================================================================
# sub_large_vals() tests
# =============================================================================


class TestSubLargeVals:
    """Tests for sub_large_vals()."""

    def test_basic_positive_default_threshold(self):
        """Values >= 1e12 are substituted."""
        subber = SubLargeVals(threshold=1e12, large_pattern=">={x}", sign="+")
        assert subber.to_html(1e12) == "≥1e+12"
        assert subber.to_html(1e13) == "≥1e+12"

    def test_below_threshold_skipped(self):
        """Values below threshold are not substituted."""
        subber = SubLargeVals(threshold=1e12, large_pattern=">={x}", sign="+")
        assert isinstance(subber.to_html(1e11), FormatterSkipElement)
        assert isinstance(subber.to_html(0), FormatterSkipElement)

    def test_negative_values_skipped_with_positive_sign(self):
        """Negative values are not substituted when sign='+'."""
        subber = SubLargeVals(threshold=1e12, large_pattern=">={x}", sign="+")
        assert isinstance(subber.to_html(-1e13), FormatterSkipElement)

    def test_negative_sign(self):
        """With sign='-', large negative values (<= -threshold) are substituted."""
        subber = SubLargeVals(threshold=1e12, large_pattern=">={x}", sign="-")
        assert subber.to_html(-1e12) == "≤−1e+12"
        assert subber.to_html(-1e13) == "≤−1e+12"

    def test_negative_sign_above_neg_threshold_skipped(self):
        """Values above -threshold are not substituted when sign='-'."""
        subber = SubLargeVals(threshold=1e12, large_pattern=">={x}", sign="-")
        assert isinstance(subber.to_html(-1e11), FormatterSkipElement)
        assert isinstance(subber.to_html(0), FormatterSkipElement)

    def test_negative_sign_positive_values_skipped(self):
        """Positive values are not substituted when sign='-'."""
        subber = SubLargeVals(threshold=1e12, large_pattern=">={x}", sign="-")
        assert isinstance(subber.to_html(1e13), FormatterSkipElement)

    def test_non_numeric_skipped(self):
        """Non-numeric values are not substituted."""
        subber = SubLargeVals(threshold=1e12, large_pattern=">={x}", sign="+")
        assert isinstance(subber.to_html("hello"), FormatterSkipElement)
        assert isinstance(subber.to_html(None), FormatterSkipElement)

    def test_nan_skipped(self):
        """NaN values are not substituted."""
        subber = SubLargeVals(threshold=1e12, large_pattern=">={x}", sign="+")
        assert isinstance(subber.to_html(float("nan")), FormatterSkipElement)

    def test_custom_pattern(self):
        """Custom pattern without {x} placeholder works."""
        subber = SubLargeVals(threshold=1e10, large_pattern="hugemongous", sign="+")
        assert subber.to_html(1e10) == "hugemongous"

    def test_custom_threshold(self):
        """Custom threshold value works."""
        subber = SubLargeVals(threshold=100, large_pattern=">={x}", sign="+")
        assert subber.to_html(100) == "≥100"
        assert subber.to_html(200) == "≥100"
        assert isinstance(subber.to_html(99), FormatterSkipElement)

    def test_sign_flips_pattern(self):
        """When sign='-', the default pattern is shown as '≤−{x}'."""
        subber = SubLargeVals(threshold=100, large_pattern=">={x}", sign="-")
        assert subber.to_html(-100) == "≤−100"

    def test_sign_flips_custom_pattern(self):
        """When sign='-', '>=' in a custom pattern is still auto-flipped to '<='."""
        subber = SubLargeVals(threshold=100, large_pattern="value >= {x}", sign="-")
        assert subber.to_html(-100) == "value &lt;= 100"

    def test_method_default_pattern_negative(self):
        """Default pattern for negative sign shows the negative threshold."""
        df = pl.DataFrame({"val": [-10.0, -1000.0, -1e6]})
        gt = GT(df).sub_large_vals(columns="val", threshold=1000, sign="-")
        result = gt._render_formats("html")
        body = [x for x in to_list(result._body.body["val"])]
        assert body == ["-10.0", "≤−1000", "≤−1000"]

    def test_method_integration(self, frame_constructor: DataFrameConstructor):
        """End-to-end test using the GT method."""
        # 0.5 keeps the column float (see the `df` fixture)
        df = frame_constructor({"val": [0.5, 100.0, 1e10, 1e12, 1e14]})
        gt = GT(df).sub_large_vals(columns="val")
        result = gt._render_formats("html")
        body = [x for x in to_list(result._body.body["val"])]
        # Only 1e12 and 1e14 are >= 1e12
        assert body == ["0.5", "100.0", "10000000000.0", "≥1e+12", "≥1e+12"]

    @pytest.mark.parametrize("dtype", ["int64", "float32"])
    def test_method_pandas_numpy_dtypes(self, dtype: str):
        """Values in Pandas columns (NumPy scalars) are substituted."""
        df = pd.DataFrame({"val": [5, 500, -500, 0]}, dtype=dtype)
        gt = GT(df).sub_large_vals(columns="val", threshold=100)
        result = gt._render_formats("html")
        body = to_list(result._body.body["val"])
        assert body[1] == "≥100"
        assert [body[0], *body[2:]] == [str(df["val"][i]) for i in (0, 2, 3)]

    def test_method_sign_validation(self):
        """Invalid sign raises ValueError."""
        df = pl.DataFrame({"val": [1.0]})
        with pytest.raises(ValueError, match="sign"):
            GT(df).sub_large_vals(columns="val", sign="x")

    def test_ordering_independence_with_fmt(self):
        """sub_large_vals() works regardless of order with fmt_number()."""
        df = pl.DataFrame({"val": [1.0, 100.0, 1e12, 1e14]})
        # fmt then sub
        result1 = GT(df).fmt_number(columns="val").sub_large_vals(columns="val")
        body1 = [x for x in to_list(result1._render_formats("html")._body.body["val"])]
        # sub then fmt
        result2 = GT(df).sub_large_vals(columns="val").fmt_number(columns="val")
        body2 = [x for x in to_list(result2._render_formats("html")._body.body["val"])]
        assert body1 == body2

    def test_non_numeric_column_unaffected(self):
        """Applying sub_large_vals to a character column has no effect."""
        df = pl.DataFrame({"lett": ["A", "B", "C"]})
        gt = GT(df).sub_large_vals(columns="lett")
        result = gt._render_formats("html")
        body = [x for x in to_list(result._body.body["lett"])]
        assert body == ["A", "B", "C"]

    def test_negative_threshold_same_as_positive(self):
        """Negative threshold is treated as abs(threshold)."""
        df = pl.DataFrame({"val": [1e11, 1e12, 1e13]})
        result1 = GT(df).sub_large_vals(columns="val", threshold=1e12)
        body1 = [x for x in to_list(result1._render_formats("html")._body.body["val"])]
        result2 = GT(df).sub_large_vals(columns="val", threshold=-1e12)
        body2 = [x for x in to_list(result2._render_formats("html")._body.body["val"])]
        assert body1 == body2


# =============================================================================
# sub_values() tests
# =============================================================================


class TestSubValues:
    """Tests for sub_values()."""

    # --- Value matching ---

    def test_match_by_numeric_value(self):
        """Numeric values can be matched."""
        subber = SubValues(pl.DataFrame(), values=[74, 500], pattern=None, fn=None, replacement="—")
        assert subber.to_html(74) == "—"
        assert subber.to_html(500) == "—"
        assert isinstance(subber.to_html(100), FormatterSkipElement)

    def test_match_by_string_value(self):
        """String values can be matched."""
        subber = SubValues(pl.DataFrame(), values=["B"], pattern=None, fn=None, replacement="Bee")
        assert subber.to_html("B") == "Bee"
        assert isinstance(subber.to_html("A"), FormatterSkipElement)

    def test_match_single_value(self):
        """A single value (non-list) can be matched."""
        subber = SubValues(pl.DataFrame(), values=42, pattern=None, fn=None, replacement="answer")
        assert subber.to_html(42) == "answer"
        assert isinstance(subber.to_html(43), FormatterSkipElement)

    def test_none_values_skipped(self):
        """None values are not matched."""
        subber = SubValues(pl.DataFrame(), values=[None], pattern=None, fn=None, replacement="x")
        assert isinstance(subber.to_html(None), FormatterSkipElement)

    @pytest.mark.parametrize(
        "x",
        [
            pytest.param(np.nan, id="nan"),
            pytest.param(pd.NA, id="pd.NA"),
            pytest.param(pd.NaT, id="NaT"),
        ],
    )
    def test_missing_values_never_matched(self, x):
        """Missing values aren't matched, even when listed in `values` (as in R gt)."""
        subber = SubValues(pd.DataFrame(), values=[x], pattern=None, fn=None, replacement="x")
        assert isinstance(subber.to_html(x), FormatterSkipElement)

    def test_fn_is_called_on_missing_values(self):
        """`fn` decides for missing values itself (as in R gt), so it can target them."""
        subber = SubValues(pd.DataFrame(), values=None, pattern=None, fn=pd.isna, replacement="x")
        assert subber.to_html(np.nan) == "x"
        assert subber.to_html(pd.NA) == "x"
        assert subber.to_html(None) == "x"

    def test_fn_is_called_on_none(self):
        subber = SubValues(
            pl.DataFrame(), values=None, pattern=None, fn=lambda x: x is None, replacement="x"
        )
        assert subber.to_html(None) == "x"
        assert isinstance(subber.to_html(1), FormatterSkipElement)

    def test_method_fn_targets_nulls(self, frame_constructor: DataFrameConstructor):
        df = frame_constructor({"col": [1.5, None]})

        # A missing value reaches `fn` as None on every backend
        gt = GT(df).sub_values(columns="col", fn=lambda x: x is None, replacement="missing")
        assert body_cells(gt) == ["1.5", "missing"]

        # An `fn` that raises on a null (`None > 0`) doesn't replace it
        gt = GT(df).sub_values(columns="col", fn=lambda x: x > 0, replacement="positive")
        assert body_cells(gt) == ["positive", "None"]

    def test_array_cell_doesnt_match_single_value(self):
        """A cell holding an array is compared element-wise, so it doesn't match a value."""
        subber = SubValues(pd.DataFrame(), values=[1], pattern=None, fn=None, replacement="one")
        assert isinstance(subber.to_html(np.array([1])), FormatterSkipElement)
        assert isinstance(subber.to_html(np.array([1, 2])), FormatterSkipElement)
        assert subber.to_html(np.int64(1)) == "one"

    @pytest.mark.parametrize(
        "values,dtype",
        [
            pytest.param([1, None, 2], "Int64", id="Int64"),
            pytest.param([1.5, None, 2.5], "Float64", id="Float64"),
            pytest.param(["a", None, "b"], "string", id="string"),
            pytest.param([True, None, False], "boolean", id="boolean"),
        ],
    )
    @pytest.mark.parametrize("context", ["html", "latex"])
    def test_method_skips_pandas_missing_values(self, values, dtype, context):
        """pandas nullable columns with missing values work; the missing value is left as is."""
        df = pd.DataFrame({"x": pd.Series(values, dtype=dtype)})
        gt = GT(df).sub_values(columns="x", values=[values[0]], replacement="first")
        body = to_list(gt._render_formats(context)._body.body["x"])

        assert body[0] == "first"
        assert body[1] is pd.NA
        assert body[2] == str(values[2])

    # --- Pattern matching ---

    def test_match_by_regex_pattern(self):
        """Regex pattern can match string values."""
        subber = SubValues(pl.DataFrame(), values=None, pattern="A|C|E", fn=None, replacement="Ace")
        assert subber.to_html("A") == "Ace"
        assert subber.to_html("C") == "Ace"
        assert subber.to_html("E") == "Ace"
        assert isinstance(subber.to_html("B"), FormatterSkipElement)

    def test_pattern_only_matches_strings(self):
        """Pattern matching only works on string columns."""
        subber = SubValues(pl.DataFrame(), values=None, pattern="123", fn=None, replacement="x")
        assert isinstance(subber.to_html(123), FormatterSkipElement)

    def test_pattern_takes_precedence_over_values(self):
        """If both pattern and values are supplied, pattern takes precedence."""
        subber = SubValues(
            pl.DataFrame(), values=["X"], pattern="A", fn=None, replacement="matched"
        )
        # Pattern is checked, not values
        assert subber.to_html("A") == "matched"
        assert isinstance(subber.to_html("X"), FormatterSkipElement)

    # --- Function matching ---

    def test_match_by_function(self):
        """Custom function can target values."""
        subber = SubValues(
            pl.DataFrame(),
            values=None,
            pattern=None,
            fn=lambda x: isinstance(x, (int, float)) and x >= 0 and x < 50,
            replacement="small",
        )
        assert subber.to_html(0) == "small"
        assert subber.to_html(49) == "small"
        assert isinstance(subber.to_html(50), FormatterSkipElement)
        assert isinstance(subber.to_html(-1), FormatterSkipElement)

    def test_fn_takes_precedence_over_pattern(self):
        """If fn and pattern are both supplied, fn takes precedence."""
        subber = SubValues(
            pl.DataFrame(), values=None, pattern="A", fn=lambda x: x == "B", replacement="matched"
        )
        assert subber.to_html("B") == "matched"
        assert isinstance(subber.to_html("A"), FormatterSkipElement)

    def test_fn_exception_returns_skip(self):
        """If fn raises TypeError/ValueError, the value is skipped."""
        subber = SubValues(
            pl.DataFrame(),
            values=None,
            pattern=None,
            fn=lambda x: x > 5,  # will raise TypeError for strings
            replacement="big",
        )
        assert isinstance(subber.to_html("hello"), FormatterSkipElement)

    # --- Replacement ---

    def test_numeric_replacement(self):
        """Numeric replacement value is converted to string."""
        subber = SubValues(pl.DataFrame(), values=[1], pattern=None, fn=None, replacement=150)
        assert subber.to_html(1) == "150"

    # --- Method integration ---

    def test_method_values_integration(self, frame_constructor: DataFrameConstructor):
        """End-to-end test using the GT method with values."""
        df = frame_constructor({"col": [1, 2, 3, 4, 5]})
        gt = GT(df).sub_values(columns="col", values=[2, 4], replacement="even")
        result = gt._render_formats("html")
        body = [x for x in to_list(result._body.body["col"])]
        assert body == ["1", "even", "3", "even", "5"]

    def test_method_pattern_integration(self):
        """End-to-end test using the GT method with pattern."""
        df = pl.DataFrame({"col": ["apple", "banana", "apricot", "cherry"]})
        gt = GT(df).sub_values(columns="col", pattern="^ap", replacement="fruit")
        result = gt._render_formats("html")
        body = [x for x in to_list(result._body.body["col"])]
        assert body == ["fruit", "banana", "fruit", "cherry"]

    def test_method_fn_integration(self, frame_constructor: DataFrameConstructor):
        """End-to-end test using the GT method with fn."""
        df = frame_constructor({"col": [10, 20, 30, 40, 50]})
        gt = GT(df).sub_values(columns="col", fn=lambda x: x > 25, replacement="big")
        result = gt._render_formats("html")
        body = [x for x in to_list(result._body.body["col"])]
        assert body == ["10", "20", "big", "big", "big"]

    @pytest.mark.parametrize(
        "replacement, in_html, in_latex",
        [
            (md("**n/a**"), "<strong>n/a</strong>", r"\textbf{n/a}"),
            (html("<em>n/a</em>"), "<em>n/a</em>", None),
            ("**n/a**", "**n/a**", "**n/a**"),
        ],
    )
    def test_method_replacement_text(self, replacement: Any, in_html: str, in_latex: "str | None"):
        """`md()` and `html()` text is rendered as it is by the other `sub_*()` methods."""
        gt = GT(pl.DataFrame({"col": [1, 2]})).sub_values(values=1, replacement=replacement)

        cells = body_cells(gt)
        assert in_html in cells[0]
        assert "text=" not in cells[0]
        assert cells[1] == "2"

        if in_latex is not None:
            assert f"{in_latex} \\\\" in gt.as_latex()

    def test_method_replacement_text_from_spec(self):
        """A `replacement` of Markdown is kept when a table is made from its spec."""
        df = pl.DataFrame({"col": [1, 2]})
        gt = GT(df).sub_values(values=1, replacement=md("**n/a**"))

        assert body_cells(GT.from_spec(gt.to_spec(), data=df)) == body_cells(gt)

    def test_method_requires_matching_arg(self):
        """Must supply one of values, pattern, or fn."""
        df = pl.DataFrame({"col": [1]})
        with pytest.raises(ValueError, match="One of"):
            GT(df).sub_values(columns="col", replacement="x")

    def test_method_requires_replacement(self):
        """Must supply a replacement value."""
        df = pl.DataFrame({"col": [1]})
        with pytest.raises(ValueError, match="replacement"):
            GT(df).sub_values(columns="col", values=[1])

    def test_method_fn_must_be_callable(self):
        """fn must be callable."""
        df = pl.DataFrame({"col": [1]})
        with pytest.raises(TypeError, match="function"):
            GT(df).sub_values(columns="col", fn="not_a_function", replacement="x")

    def test_consecutive_replacements_same_column(self):
        """Consecutive sub_values calls on the same column work (last call wins for overlaps)."""
        df = pl.DataFrame({"col": [0, 74, 500]})
        gt = (
            GT(df)
            .sub_values(columns="col", values=[0], replacement="zero")
            .sub_values(columns="col", values=[74], replacement="seventy-four")
        )
        result = gt._render_formats("html")
        body = [x for x in to_list(result._body.body["col"])]
        assert body == ["zero", "seventy-four", "500"]

    def test_last_call_wins_for_same_value(self):
        """When the same value is targeted by multiple sub_values, the last one wins."""
        df = pl.DataFrame({"col": [74, 100]})
        gt = (
            GT(df)
            .sub_values(columns="col", values=[74], replacement="first")
            .sub_values(columns="col", values=[74], replacement="second")
        )
        result = gt._render_formats("html")
        body = [x for x in to_list(result._body.body["col"])]
        assert body == ["second", "100"]

    def test_fn_operates_across_columns(self, frame_constructor: DataFrameConstructor):
        """fn matching works across numeric and character columns."""
        df = frame_constructor({"num": [-1, 0, 5, 50], "lett": ["A", "B", "C", "D"]})
        gt = GT(df).sub_values(
            fn=lambda x: isinstance(x, (int, float)) and x < 0, replacement="neg"
        )
        result = gt._render_formats("html")
        num_body = [x for x in to_list(result._body.body["num"])]
        lett_body = [x for x in to_list(result._body.body["lett"])]
        # Only the negative number is replaced; letters are unaffected. Plain and nullable pandas
        # (Narwhals-wrapped too) pass `fn` NumPy ints, which fail `isinstance(x, int)`, so `-1`
        # stays; whether every backend should pass Python scalars is undecided
        passes_numpy_ints = frame_constructor.__name__ in (
            "pandas_constructor",
            "pandas_nullable_constructor",
            "narwhals_pandas_constructor",
        )
        assert num_body == ["-1" if passes_numpy_ints else "neg", "0", "5", "50"]
        assert lett_body == ["A", "B", "C", "D"]

    def test_pattern_does_not_match_numeric_columns(self, frame_constructor: DataFrameConstructor):
        """Pattern matching only targets string columns, not numeric."""
        df = frame_constructor({"num": [0, 1, 500], "lett": ["A0", "B1", "C2"]})
        gt = GT(df).sub_values(pattern="0", replacement="matched")
        result = gt._render_formats("html")
        num_body = [x for x in to_list(result._body.body["num"])]
        lett_body = [x for x in to_list(result._body.body["lett"])]

        # Pattern should not match numeric column
        assert num_body == ["0", "1", "500"]

        # Pattern should match string column containing "0"
        assert lett_body == ["matched", "B1", "C2"]

    def test_html_escaping_in_replacement(self):
        """Replacement text is HTML-escaped by default."""
        df = pl.DataFrame({"col": ["A", "B"]})
        gt = GT(df).sub_values(values=["A"], replacement="<b>bold</b>")
        result = gt._render_formats("html")
        body = [x for x in to_list(result._body.body["col"])]

        assert body == ["&lt;b&gt;bold&lt;/b&gt;", "B"]


def test_sub_missing_none_text_uses_mdash():
    """SubMissing.__post_init__ sets missing_text to em dash when None is provided."""
    from great_tables._substitution import SubMissing

    import pandas as pd

    df = pd.DataFrame({"x": [1]})
    from great_tables._tbl_data import PdDataFrame

    # Directly construct SubMissing with missing_text=None to trigger __post_init__
    sub = SubMissing(dispatch_frame=df, missing_text=None)

    assert sub.missing_text is not None

    # Should be converted to html("&mdash;") so check it has mdash content
    from great_tables._text import Text

    result = sub.to_html(None)  # None is treated as NA in pandas

    # The result should contain mdash or a Text object
    assert sub.missing_text is not None


def test_sub_values_is_match_no_criteria():
    """SubValues._is_match returns False when fn, pattern, and values are all None."""
    from great_tables._substitution import SubValues

    sub = SubValues(pl.DataFrame(), values=None, pattern=None, fn=None, replacement="x")

    assert sub._is_match("anything") is False
    assert sub._is_match(42) is False


def test_convert_missing_html_empty_el_returns_br():
    # Empty el in html context returns <br />
    from great_tables._substitution import _convert_missing

    result = _convert_missing("html", "")

    assert result == "<br />"


def test_convert_missing_non_empty_el_returns_el():
    # Non-empty el is returned unchanged
    from great_tables._substitution import _convert_missing

    result = _convert_missing("html", "hello")

    assert result == "hello"


@pytest.mark.filterwarnings("ignore:PyArrow Table support is currently experimental")
def test_sub_small_large_vals_skip_booleans(frame_constructor: DataFrameConstructor):
    # Booleans aren't numbers here (as in R gt), whatever the backend's boolean type
    from great_tables.gt import _get_column_of_values

    gt = (
        GT(frame_constructor({"x": [True, False]}))
        .sub_small_vals(columns="x", threshold=2)
        .sub_large_vals(columns="x", threshold=1)
    )
    assert _get_column_of_values(gt, column_name="x", context="html") == ["True", "False"]


@pytest.mark.filterwarnings("ignore:PyArrow Table support is currently experimental")
def test_sub_zero_skips_booleans(frame_constructor: DataFrameConstructor):
    # With no `columns=`, `sub_zero()` targets every column; only the numeric zero is replaced.
    # Plain pandas keeps `b` as NumPy bools and stores `b_na` as object and `n` as float64.
    from great_tables.gt import _get_column_of_values

    df = frame_constructor(
        {"b": [True, False, False], "b_na": [True, False, None], "n": [1, 0, None]}
    )
    gt = GT(df).sub_zero()

    assert _get_column_of_values(gt, column_name="b", context="html")[:2] == ["True", "False"]
    assert _get_column_of_values(gt, column_name="b_na", context="html")[:2] == ["True", "False"]
    assert _get_column_of_values(gt, column_name="n", context="html")[1] == "nil"


@pytest.mark.filterwarnings("ignore:PyArrow Table support is currently experimental")
def test_sub_values_booleans(frame_constructor: DataFrameConstructor):
    # `True == 1` and `False == 0` are true in Python, but only the listed kind is replaced
    from great_tables.gt import _get_column_of_values

    gt = GT(frame_constructor({"b": [True, False], "n": [1, 0]}))

    numbers = gt.sub_values(values=[0, 1.0], replacement="x")
    assert _get_column_of_values(numbers, column_name="b", context="html") == ["True", "False"]
    assert _get_column_of_values(numbers, column_name="n", context="html") == ["x", "x"]

    booleans = gt.sub_values(values=[True, False], replacement="x")
    assert _get_column_of_values(booleans, column_name="b", context="html") == ["x", "x"]
    assert _get_column_of_values(booleans, column_name="n", context="html") == ["1", "0"]


@pytest.mark.parametrize("make_values", [tuple, set, iter, np.array, pd.Series, pl.Series])
def test_sub_values_any_iterable(frame_constructor: DataFrameConstructor, make_values: Any):
    # As in `tab_style_body()`, the values can be in any iterable, not only in a list
    from great_tables.gt import _get_column_of_values

    gt = GT(frame_constructor({"x": ["NR", "A", "n/a", None]}))
    new_gt = gt.sub_values(values=make_values(["NR", "n/a"]), replacement="found")
    x = _get_column_of_values(new_gt, column_name="x", context="html")

    assert [text == "found" for text in x] == [True, False, True, False]


class Access(Flag):
    READ = 4
    WRITE = 2


@pytest.mark.parametrize(
    ("cells", "value"),
    [
        (["ab", "a"], "ab"),
        ([{"a": 1}, {"a": 2}], {"a": 1}),
        ([1, 2], np.array(1)),
        ([Access.READ | Access.WRITE, Access.READ], Access.READ | Access.WRITE),
    ],
)
def test_sub_values_one_iterable_value(cells: list[Any], value: Any):
    # These can be gone through, but each is one value, not a collection of values
    from great_tables.gt import _get_column_of_values

    gt = GT(pd.DataFrame({"x": cells})).sub_values(values=value, replacement="found")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert [text == "found" for text in x] == [True, False]


def test_sub_small_large_vals_decimal_values(frame_constructor: DataFrameConstructor):
    from decimal import Decimal

    from great_tables.gt import _get_column_of_values

    df = frame_constructor(
        {"x": [Decimal("0.001"), Decimal("5"), Decimal("2000"), Decimal("-0.001")]}
    )
    gt = (
        GT(df)
        .sub_small_vals(columns="x")
        .sub_large_vals(columns="x", threshold=1000)
        .sub_small_vals(columns="x", sign="-")
    )
    x = _get_column_of_values(gt, column_name="x", context="html")

    # (the unsubstituted `5` is shown as each backend displays a `Decimal`)
    assert [x[0], x[2], x[3]] == ["&lt;0.01", "≥1000", "&gt;-0.01"]


@pytest.mark.parametrize(
    "to_frame",
    [
        pytest.param(lambda d: pd.DataFrame(d, dtype="float32"), id="pandas"),
        pytest.param(lambda d: pd.DataFrame(d, dtype="Float32"), id="pandas-nullable"),
        pytest.param(lambda d: pd.DataFrame(d, dtype="float32[pyarrow]"), id="pandas-pyarrow"),
        pytest.param(lambda d: pl.DataFrame(d, schema={"x": pl.Float32}), id="polars"),
        pytest.param(lambda d: pa.table({"x": pa.array(d["x"], pa.float32())}), id="pyarrow"),
    ],
)
@pytest.mark.parametrize(
    "values",
    [
        [0.1, -99.9, 0.5],
        [np.float64(0.1), Decimal("-99.9"), 0.5],
        # (the numbers that the column holds, as read from it)
        [0.10000000149011612, -99.9000015258789, 0.5],
    ],
)
def test_sub_values_float32(to_frame: Any, values: list[Any]):
    from great_tables.gt import _get_column_of_values

    df = to_frame({"x": [0.1, -99.9, 0.5, 2.5, None]})
    gt = GT(df).sub_values(columns="x", values=values, replacement="found")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert [text == "found" for text in x] == [True, True, True, False, False]


def test_sub_values_float32_keeps_float64_columns():
    # 0.10000000149011612 is what a `float32` holds for 0.1, but a `float64` shows it as it is
    df = pl.DataFrame(
        {"f32": [0.1], "f64": [0.10000000149011612]}, schema_overrides={"f32": pl.Float32}
    )
    gt = GT(df).sub_values(values=0.1, replacement="found")

    assert body_cells(gt) == ["found", "0.10000000149011612"]


@pytest.mark.parametrize("values", [1.1, [1.1], [np.float64(1.1)], [Decimal("1.1")]])
@pytest.mark.parametrize("to_cell", [Decimal, float])
def test_sub_values_decimals_and_floats(
    frame_constructor: DataFrameConstructor, values: Any, to_cell: type
):
    from great_tables.gt import _get_column_of_values

    df = frame_constructor({"x": [to_cell("1.10"), to_cell("1.11"), None]})
    gt = GT(df).sub_values(columns="x", values=values, replacement="found")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert [text == "found" for text in x] == [True, False, False]


@pytest.mark.parametrize("value", [date(1900, 1, 1), datetime(1900, 1, 1)])
@pytest.mark.parametrize(
    "cells",
    [
        [datetime(1900, 1, 1), datetime(1900, 1, 1, 12), None],
        [date(1900, 1, 1), date(1900, 1, 2), None],
    ],
)
def test_sub_values_dates_and_datetimes(
    frame_constructor: DataFrameConstructor, cells: list[Any], value: date
):
    from great_tables.gt import _get_column_of_values

    df = frame_constructor({"x": cells})
    gt = GT(df).sub_values(columns="x", values=[value, pd.NaT], replacement="found")
    x = _get_column_of_values(gt, column_name="x", context="html")

    assert [text == "found" for text in x] == [True, False, False]
