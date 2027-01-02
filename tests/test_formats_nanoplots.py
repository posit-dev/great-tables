import re
import math
from decimal import Decimal
from itertools import count
from typing import Any

import polars as pl
import pytest
from great_tables import GT, _utils_nanoplots, nanoplot_options
from great_tables._formats import _generate_data_vals, _process_number_stream
from great_tables._utils_nanoplots import _normalize_vals


@pytest.mark.parametrize(
    "src",
    [
        "1 2 3",
        "1  2, 3",
        "a1 b2 c3",
        [1, 2, 3],
        {"x": [1, 2, 3]},
        {"any_name": [1, 2, 3]},
        pl.Series([1, 2, 3]),
    ],
)
def test_generate_data_vals(src: Any):
    assert _generate_data_vals(src) == [1, 2, 3]


@pytest.mark.xfail
def test_generate_data_vals_fails_ambig():
    with pytest.raises(ValueError):
        _generate_data_vals("a1b2c3")


def test_generate_data_vals_fails_novals():
    with pytest.raises(ValueError):
        _generate_data_vals("abc")


def test_fmt_nanoplot_pandas_nullable_float_with_missing_value():
    np = pytest.importorskip("numpy")
    pd = pytest.importorskip("pandas")

    values = [1.5, None, 3.0]
    gt_nullable = GT(pd.DataFrame({"x": pd.array(values, dtype="Float64")}), id="t")
    gt_numpy = GT(pd.DataFrame({"x": [1.5, np.nan, 3.0]}), id="t")

    html_nullable = gt_nullable.fmt_nanoplot("x").as_raw_html()

    # The missing value gets no plot, and the others share the scale as with a NumPy column
    assert html_nullable.count("<svg") == 2
    assert html_nullable == gt_numpy.fmt_nanoplot("x").as_raw_html()


@pytest.mark.usefixtures("no_polars_import")
def test_fmt_nanoplot_pandas_without_polars():
    pd = pytest.importorskip("pandas")

    html = GT(pd.DataFrame({"x": ["1 2 3"]})).fmt_nanoplot("x").as_raw_html()

    assert "<svg" in html


def test_generate_data_vals_fails_date_strings():
    with pytest.raises(ValueError) as exc_info:
        _generate_data_vals(["2022-01-01"])

    assert "Only the x-axis of a nanoplot allows strings." in exc_info.value.args[0]


def test_generate_data_vals_fails_scalar_date_string():
    with pytest.raises(ValueError) as exc_info:
        _generate_data_vals("2022-01-01")

    assert exc_info.value.args[0] == (
        "The input data values must be numbers separated by spaces, commas, or semicolons."
        "\n\nValue received: '2022-01-01'"
    )


@pytest.mark.parametrize("nested_el", [[2, 3], (2, 3), "2 3", "abc"])
def test_generate_data_vals_fails_nested_list(nested_el):
    with pytest.raises(ValueError) as exc_info:
        _generate_data_vals([1, nested_el])

    assert f"Value received: {nested_el}" in exc_info.value.args[0]


@pytest.mark.xfail
def test_nanoplot_ref_line_area():
    # TODO: add this test
    assert False


@pytest.mark.parametrize(
    "src,dst",
    [
        ("1 2 3", [1, 2, 3]),
        ("1,   2,3, 4.5", [1, 2, 3, 4.5]),
        ("1.1; 2;3;   4.5", [1.1, 2, 3, 4.5]),
        (" 1.1, 2 3;   4.5 5 ", [1.1, 2, 3, 4.5, 5]),
        (" 1.342e12, 2.e-2 3,  4.55634 -5.23 ", [1.342e12, 2.0e-2, 3, 4.55634, -5.23]),
        (" +1.342e12, +2.E-2 +3,  4.55634 -5.23 ", [1.342e12, 2.0e-2, 3, 4.55634, -5.23]),
        ("1 2 3 nan 5", [1, 2, 3, float("nan"), 5]),
        (
            "1 2 3 NaN NaN NaN 7 8 9 10 11 12",
            [1, 2, 3, float("nan"), float("nan"), float("nan"), 7, 8, 9, 10, 11, 12],
        ),
        ("1 NA 3", [1, float("nan"), 3]),
        ("[1, 2, 3]", [1, 2, 3]),
        ("[1,2.5;-3]", [1, 2.5, -3]),
        (" [ 1 NA 3 ] ", [1, float("nan"), 3]),
        ("na, 2; NA", [float("nan"), 2, float("nan")]),
    ],
)
def test_process_number_stream(src: str, dst: list[float]):
    res = _process_number_stream(data_vals=src)
    assert len(res) == len(dst)
    for r, d in zip(res, dst):
        if math.isnan(d):
            assert math.isnan(r)
        else:
            assert r == d


@pytest.mark.parametrize(
    "src,received",
    [("abc", "'abc'"), ("1,2,x", "'x' (in '1,2,x')"), ("1 2 3-", "'3-' (in '1 2 3-')")],
)
def test_process_number_stream_names_the_bad_value(src: str, received: str):
    with pytest.raises(ValueError) as exc_info:
        _process_number_stream(data_vals=src)

    assert exc_info.value.args[0] == (
        "The input data values must be numbers separated by spaces, commas, or semicolons."
        f"\n\nValue received: {received}"
    )


def test_fmt_nanoplot_value_stream_error():
    with pytest.raises(ValueError, match="Value received: 'abc'"):
        GT(pl.DataFrame({"x": ["1 2 3", "abc"]})).fmt_nanoplot("x").as_raw_html()


def test_generate_data_vals_date_list_is_x_axis():
    # List of date strings with is_x_axis=True triggers ISO date parsing
    result = _generate_data_vals(["2022-01-01", "2022-01-02", "2022-01-03"], is_x_axis=True)
    assert isinstance(result, list)
    assert len(result) == 3
    # Should be ordinal integers
    assert all(isinstance(v, int) for v in result)


def test_generate_data_vals_dict_xy_mismatched_lengths():
    # Dict with 'x' and 'y' of different lengths raises ValueError
    with pytest.raises(ValueError, match="lengths"):
        _generate_data_vals({"x": [1, 2], "y": [1, 2, 3]})


def test_generate_data_vals_dict_wrong_keys():
    # Dict without 'x' and 'y' keys raises ValueError
    with pytest.raises(ValueError, match="'x' and 'y' keys"):
        _generate_data_vals({"a": [1, 2], "b": [3, 4]})


def test_generate_data_vals_unsupported_type():
    # Unsupported type raises NotImplementedError
    with pytest.raises(NotImplementedError):
        _generate_data_vals(object())


def _y_axis_bounds(html: str) -> list[tuple[float, float]]:
    """The (max, min) values labeled on the y-axis guide of each nanoplot."""

    import re

    labels = re.findall(
        r'class="y-axis-line">.*?<text[^>]*>([^<]*)</text><text[^>]*>([^<]*)</text>', html
    )

    return [(float(max_label), float(min_label)) for max_label, min_label in labels]


def test_fmt_nanoplot_na_in_number_stream():
    gt = GT(pl.DataFrame({"v": ["1 NA 3", "NA 5 NA"]})).fmt_nanoplot(columns="v")

    # The second plot has a single value, so its scale is centered on it
    assert _y_axis_bounds(gt.as_raw_html()) == [(3, 1), (6, 4)]


@pytest.mark.parametrize(
    "vals",
    [
        pytest.param(["NA 5 1", "2 3 40"], id="na_in_stream"),
        pytest.param(["nan 5 1", "2 3 40"], id="nan_in_stream"),
        pytest.param([[None, 5, 1], [2, 3, 40]], id="none_in_list"),
        pytest.param(["5 1", "2 3 40", None], id="missing_cell"),
    ],
)
def test_fmt_nanoplot_autoscale_ignores_missing_values(vals: list[Any]):
    gt = GT(pl.DataFrame({"v": vals})).fmt_nanoplot(columns="v", autoscale=True)

    # Every nanoplot shares the scale of all of the values, from 1 to 40
    assert set(_y_axis_bounds(gt.as_raw_html())) == {(40, 1)}


@pytest.mark.parametrize("plot_type", ["line", "bar", "boxplot"])
@pytest.mark.parametrize("expand_y", [[0, 100], [50], (-20, 5), 50])
def test_fmt_nanoplot_autoscale_keeps_expand_y(plot_type: str, expand_y: Any):
    df = pl.DataFrame({"v": [[1, 5, 9], [2, 3, 4]]})

    def body(**kwargs: Any) -> str:
        gt = GT(df, id="tbl").fmt_nanoplot(columns="v", plot_type=plot_type, **kwargs)
        return gt.as_raw_html()

    # The common scale spans the values of all cells and the values given to `expand_y=`
    expand_vals = [expand_y] if isinstance(expand_y, int) else expand_y
    assert body(autoscale=True, expand_y=expand_y) == body(expand_y=[1, 9, *expand_vals])
    assert body(autoscale=True) == body(expand_y=[1, 9])


def test_fmt_nanoplot_autoscale_all_missing():
    gt = GT(pl.DataFrame({"v": [[None, None], None]})).fmt_nanoplot(columns="v", autoscale=True)

    assert "<svg" not in gt.as_raw_html()


@pytest.mark.parametrize("frame", ["polars", "pandas"])
def test_fmt_nanoplot_empty_list_cell(frame: str):
    pd = pytest.importorskip("pandas")
    make_df = pl.DataFrame if frame == "polars" else pd.DataFrame

    def draw(vals: list[Any]) -> str:
        # the alignment is fixed: it is inferred from the dtype, which is not under test here
        gt = GT(make_df({"v": vals}), id="t").fmt_nanoplot("v").cols_align("right", columns="v")
        return gt.as_raw_html()

    # An empty list gets no plot, just like an empty value stream
    assert draw([[1.0, 2.0], []]) == draw(["1 2", ""])


@pytest.mark.parametrize("frame", ["polars", "pandas"])
@pytest.mark.parametrize("inf_val", [float("inf"), float("-inf")])
@pytest.mark.parametrize("missing_vals", ["marker", "gap", "zero", "remove"])
def test_fmt_nanoplot_infinite_list_values_are_missing(
    frame: str, inf_val: float, missing_vals: str
):
    if frame == "polars":
        make_df = pl.DataFrame
    else:
        pd = pytest.importorskip("pandas")
        make_df = pd.DataFrame

    def draw(vals: list[Any]) -> str:
        # the alignment is fixed: it is inferred from the dtype, which is not under test here
        gt = GT(make_df({"v": vals}), id="t")
        return (
            gt.fmt_nanoplot("v", missing_vals=missing_vals)
            .cols_align("right", columns="v")
            .as_raw_html()
        )

    assert draw([[2.0, 3.0, 4.0], [1.5, inf_val, 2.5]]) == draw([[2.0, 3.0, 4.0], [1.5, None, 2.5]])


def _nanoplot_frame(frame: str, vals: list[Any]) -> Any:
    if frame == "polars":
        return pl.DataFrame({"v": vals})
    if frame == "pandas":
        return pytest.importorskip("pandas").DataFrame({"v": vals})
    return pytest.importorskip("pyarrow").table({"v": vals})


@pytest.mark.parametrize("frame", ["polars", "pandas", "pyarrow"])
@pytest.mark.parametrize("plot_type", ["line", "bar", "boxplot"])
@pytest.mark.parametrize("missing_vals", ["marker", "gap", "zero", "remove"])
def test_fmt_nanoplot_all_infinite_cells_are_missing(frame: str, plot_type: str, missing_vals: str):
    inf, nan = float("inf"), float("nan")

    def draw(vals: list[Any]) -> str:
        gt = GT(_nanoplot_frame(frame, vals), id="t", auto_align=False)
        return gt.fmt_nanoplot(
            "v", plot_type=plot_type, missing_vals=missing_vals, autoscale=True
        ).as_raw_html()

    # The cells without a finite value get no plot; the others keep theirs, on the same scale
    # (a list of zeros is still plotted)
    finite = [[2.0, 3.0, 4.0], [0.0, 0.0]]
    html = draw([*finite, [inf, -inf], [inf, None], [nan, -inf]])
    assert html.count("<svg") == 2
    assert html == draw([*finite, [None, None], [None, None], [None, None]])

    html = draw(["2 3 4", "inf, -inf"])
    assert html.count("<svg") == 1
    assert html == draw(["2 3 4", "NA, NA"])

    html = draw([{"x": [1.0, 2.0], "y": [inf, -inf]}])
    assert "<svg" not in html
    assert html == draw([{"x": [1.0, 2.0], "y": [nan, nan]}])


@pytest.mark.parametrize("frame", ["polars", "pandas", "pyarrow"])
@pytest.mark.parametrize("missing_vals", ["marker", "gap", "zero", "remove"])
@pytest.mark.parametrize("missing", [None, float("nan"), float("inf")])
def test_fmt_nanoplot_no_complete_x_y_pairs(frame: str, missing_vals: str, missing: float | None):
    def draw(cells: list[Any], plot_type: str = "line") -> str:
        gt = GT(_nanoplot_frame(frame, cells), id="t", auto_align=False)
        return gt.fmt_nanoplot("v", plot_type=plot_type, missing_vals=missing_vals).as_raw_html()

    all_missing_x = {"x": [missing, missing], "y": [1.0, 2.0]}
    disjoint = {"x": [missing, 2.0], "y": [1.0, missing]}
    partial = {"x": [missing, 2.0, 3.0], "y": [1.0, missing, 4.0]}

    # Only the first cell has a position with both an `x` and a `y` value (placed first so
    # Polars 0.20 does not infer the struct field `x` as `List(Null)` from `[None, None]`)
    assert draw([partial, all_missing_x, disjoint]).count("<svg") == 1

    # Bar plots don't support `x` values, but there is nothing to plot here
    # (`disjoint` first so Polars 0.20 does not infer struct field `x` as `List(Null)`)
    assert "<svg" not in draw([disjoint, all_missing_x], plot_type="bar")


@pytest.mark.parametrize("frame", ["polars", "pandas", "pyarrow"])
@pytest.mark.parametrize("missing_vals", ["marker", "gap", "zero", "remove"])
@pytest.mark.parametrize("autoscale", [False, True])
@pytest.mark.parametrize(
    "x, x_present",
    [
        ([None, 1.0, float("nan"), 2.0, float("inf"), 4.0], [1.0, 2.0, 4.0]),
        (
            [None, "2024-01-01", None, "2024-01-03", None, "2024-01-08"],
            ["2024-01-01", "2024-01-03", "2024-01-08"],
        ),
    ],
    ids=["numbers", "dates"],
)
def test_fmt_nanoplot_missing_x_removes_pair(
    frame: str, missing_vals: str, autoscale: bool, x: list[Any], x_present: list[Any]
):
    def draw(cells: list[Any]) -> str:
        gt = GT(_nanoplot_frame(frame, cells), id="t", auto_align=False)
        return gt.fmt_nanoplot("v", missing_vals=missing_vals, autoscale=autoscale).as_raw_html()

    # The missing `y` value has an `x` value, so it's still handled by `missing_vals=`; the `y`
    # values to be removed are within the range of the others, so they don't affect the autoscaling
    other = {"x": x_present, "y": [1.0, 9.0, 5.0]}
    html = draw([{"x": x, "y": [3.0, 2.0, 4.0, None, 5.0, 6.0]}, other])

    assert html.count("<svg") == 2
    assert html == draw([{"x": x_present, "y": [2.0, None, 6.0]}, other])

    # Without any `x` values, there is nothing to plot (`other` first for Polars 0.20 dtype inference)
    html = draw([other, {"x": [None], "y": [2.0]}, {"x": [None, None], "y": [2.0, 3.0]}])
    assert html.count("<svg") == 1


@pytest.mark.parametrize(
    "x, y, match",
    [
        ([None, "a"], [1.0, 2.0], "must be numeric"),
        ([None, 1.0, "2024-01-01"], [1.0, 2.0, 3.0], "must be numeric"),
        ([1.0, 2.0], [None, "2024-01-01"], "must be numeric"),
        ([None, 1.0], [1.0], "lengths of the 'x' and 'y' values must be the same"),
    ],
)
def test_generate_data_vals_fails_invalid_with_missing(x: list[Any], y: list[Any], match: str):
    with pytest.raises(ValueError, match=match):
        _generate_data_vals({"x": x, "y": y})


@pytest.mark.parametrize("frame", ["polars", "pandas", "pyarrow"])
@pytest.mark.parametrize(
    "x, days",
    [
        (["2024-01-01T00:00", "2024-01-01T06:00", "2024-01-02 12:00"], [0.0, 0.25, 1.5]),
        (["2024-01-01T00:00+00:00", "2024-01-01T08:00+02:00", "2024-01-02"], [0.0, 0.25, 1.0]),
        (
            [
                "2024-01-01T23:59:59.999999",
                "2024-01-02T00:00:00.000000",
                "2024-01-02T00:00:00.000001",
            ],
            [0.0, 1.0, 2.0],
        ),
        ("2024-01-01, 2024-01-02, 2024-01-09", [0.0, 1.0, 8.0]),
        ("2024-01-01T00:00; 2024-01-01 06:00; 2024-01-01T18:00", [0.0, 0.25, 0.75]),
        (
            "2024-01-01T00:00+00:00, 2024-01-01T08:00+02:00, 2024-01-02T00:00+00:00",
            [0.0, 0.25, 1.0],
        ),
    ],
    ids=[
        "list",
        "utc_offsets",
        "microsecond_midnight",
        "date_string",
        "datetime_string",
        "utc_offset_string",
    ],
)
def test_fmt_nanoplot_x_dates_are_spaced_by_time(frame: str, x: Any, days: list[float]):
    def draw(x_vals: Any) -> str:
        cells = [{"x": x_vals, "y": [3.0, 1.0, 2.0]}]
        return GT(_nanoplot_frame(frame, cells), id="t").fmt_nanoplot("v").as_raw_html()

    assert draw(x) == draw(days)


@pytest.mark.parametrize("frame", ["polars", "pandas", "pyarrow"])
@pytest.mark.parametrize("plot_type", ["line", "bar", "boxplot"])
@pytest.mark.parametrize(
    "vals, n_plots",
    [
        ([1.0, 2.0, 3.0], 3),
        ([0.0, 0.0], 2),
        ([1, None, 3], 2),
        ([Decimal("1.5"), None, Decimal("-3")], 2),
        ([1.0, None, 2.0], 2),
        ([1.0, float("nan"), 2.0], 2),
        ([1.0, float("inf"), 2.0], 2),
        ([1.0, float("-inf"), 2.0], 2),
        ([None, float("nan"), float("inf"), float("-inf")], 0),
    ],
)
def test_fmt_nanoplot_number_column_missing_vals(
    frame: str, plot_type: str, vals: list[Any], n_plots: int
):
    def draw(missing_vals: str) -> str:
        gt = GT(_nanoplot_frame(frame, vals), id="t")
        return gt.fmt_nanoplot("v", plot_type=plot_type, missing_vals=missing_vals).as_raw_html()

    html = draw("gap")

    # Each number gets a plot and a missing cell gets none, whichever option is used
    assert html.count("<svg") == n_plots
    for missing_vals in ["marker", "zero", "remove"]:
        assert draw(missing_vals) == html


@pytest.mark.parametrize("plot_type", ["line", "bar", "boxplot"])
def test_fmt_nanoplot_pandas_nullable_integer_missing_vals(plot_type: str):
    pd = pytest.importorskip("pandas")
    df = pd.DataFrame({"v": pd.array([1, None, 3], dtype="Int64")})

    def draw(missing_vals: str) -> str:
        gt = GT(df, id="t")
        return gt.fmt_nanoplot("v", plot_type=plot_type, missing_vals=missing_vals).as_raw_html()

    html = draw("gap")

    assert html.count("<svg") == 2
    for missing_vals in ["marker", "zero", "remove"]:
        assert draw(missing_vals) == html


@pytest.mark.parametrize("plot_type", ["line", "bar"])
def test_fmt_nanoplot_single_number_in_struct_raises(plot_type: str):
    gt = GT(pl.DataFrame({"v": [{"a": 5}, {"a": 8}]}))

    with pytest.raises(TypeError, match="single number needs a numeric column"):
        gt.fmt_nanoplot("v", plot_type=plot_type).as_raw_html()


@pytest.mark.parametrize("plot_type", ["line", "bar"])
def test_fmt_nanoplot_single_number_among_lists_raises(plot_type: str):
    pd = pytest.importorskip("pandas")
    gt = GT(pd.DataFrame({"v": [5, [1, 2, 3]]}))

    with pytest.raises(TypeError, match="single number needs a numeric column"):
        gt.fmt_nanoplot("v", plot_type=plot_type).as_raw_html()


@pytest.mark.parametrize("frame", ["polars", "pandas"])
@pytest.mark.parametrize("inf_val", [float("inf"), float("-inf")])
def test_fmt_nanoplot_infinite_number_column_uses_finite_scale(frame: str, inf_val: float):
    if frame == "polars":
        make_df = pl.DataFrame
    else:
        pd = pytest.importorskip("pandas")
        make_df = pd.DataFrame

    def draw(vals: list[Any]) -> str:
        return GT(make_df({"v": vals}), id="t").fmt_nanoplot("v").as_raw_html()

    html = draw([1.0, inf_val, 3.0, -2.0])
    expected = draw([1.0, None, 3.0, -2.0])

    # The infinite cell is treated like a missing one, and the finite values keep the scale
    assert html.count("<svg") == 3
    circles = re.findall(r'<circle cx="([^"]*)"', html)
    assert circles == re.findall(r'<circle cx="([^"]*)"', expected)
    assert circles == ["360.0", "600.0", "0.0"]


@pytest.mark.parametrize("plot_type", ["line", "bar"])
def test_fmt_nanoplot_na_in_number_stream_with_ref_keywords(plot_type: str):
    gt = GT(pl.DataFrame({"v": ["1 NA 2 6", "NA 4 8"]})).fmt_nanoplot(
        columns="v", plot_type=plot_type, reference_line="mean", reference_area=["min", "max"]
    )

    import re

    ref_line_labels = re.findall(r'<g class="ref-line">.*?>([^<>]*)</text></g>', gt.as_raw_html())

    # The means of the non-missing values in each row are 3 and 6
    assert [float(label) for label in ref_line_labels] == [3, 6]


@pytest.mark.parametrize("plot_type", ["line", "bar", "boxplot"])
@pytest.mark.parametrize("keyword,dst", [("first", [2, 7]), ("last", [4, 6])])
def test_fmt_nanoplot_ref_keywords_first_last(plot_type: str, keyword: str, dst: list[float]):
    gt = GT(pl.DataFrame({"v": ["2 5 3 9 4", "7 1 6"]})).fmt_nanoplot(
        columns="v", plot_type=plot_type, reference_line=keyword, reference_area=["first", "last"]
    )

    import re

    ref_line_labels = re.findall(r'<g class="ref-line">.*?>([^<>]*)</text></g>', gt.as_raw_html())

    assert [float(label) for label in ref_line_labels] == dst


@pytest.mark.parametrize("plot_type", ["line", "bar", "boxplot"])
@pytest.mark.parametrize(
    "reference_line,dst",
    [
        (pl.element().max(), [9, 7]),
        (pl.element().first(), [2, 7]),
        (pl.element().mean() + 1, [5.6, 5.33]),
        (max, [9, 7]),
        (lambda y: sorted(y)[1], [3, 4]),
    ],
)
def test_fmt_nanoplot_ref_line_expr_or_fn(plot_type: str, reference_line: Any, dst: list[float]):
    # Expressions on `pl.element()` and functions get each row's values without the missing ones
    gt = GT(pl.DataFrame({"v": ["NA 2 5 3 9 4", "7 4 NA 2"]})).fmt_nanoplot(
        columns="v", plot_type=plot_type, reference_line=reference_line
    )

    ref_line_labels = re.findall(r'<g class="ref-line">.*?>([^<>]*)</text></g>', gt.as_raw_html())

    assert [float(label) for label in ref_line_labels] == dst


@pytest.mark.parametrize("plot_type", ["line", "bar", "boxplot"])
def test_fmt_nanoplot_ref_area_expr_or_fn_matches_keywords(plot_type: str):
    df = pl.DataFrame({"v": [[3, 1, 4, 1, 5, 9], [2.0, 7.0, None, 1.0]]})

    def render(reference_line: Any, reference_area: Any) -> str:
        gt = GT(df, id="t").fmt_nanoplot(
            columns="v",
            plot_type=plot_type,
            reference_line=reference_line,
            reference_area=reference_area,
        )
        return gt.as_raw_html()

    keywords = render("median", ["min", "max"])

    assert render(pl.element().median(), [pl.element().min(), max]) == keywords
    assert render(pl.element().median(), (min, pl.element().max())) == keywords


@pytest.mark.parametrize("plot_type", ["line", "bar"])
def test_fmt_nanoplot_single_value_ref_line_fn_gets_all_rows(plot_type: str):
    seen: list[list[float]] = []

    def total(y: list[float]) -> float:
        seen.append(y)
        return sum(y)

    gt = GT(pl.DataFrame({"x": [4.0, 1.0, None, 8.0]})).fmt_nanoplot(
        columns="x", plot_type=plot_type, reference_line=total
    )
    gt.as_raw_html()

    # The function gets the values of all of the rows (without the missing one), once per plot
    assert seen == [[4.0, 1.0, 8.0]] * 3


@pytest.mark.parametrize("plot_type", ["line", "bar"])
@pytest.mark.parametrize("missing", [[], [None]])
def test_fmt_nanoplot_single_value_work_is_linear(
    plot_type: str, missing: list[None], monkeypatch: pytest.MonkeyPatch
):
    n_scaled = 0
    n_ref_lines = 0

    def normalize_vals(x: list[Any]) -> list[Any]:
        nonlocal n_scaled
        n_scaled += len(x)
        return _normalize_vals(x)

    def mean(x: list[Any]) -> float:
        nonlocal n_ref_lines
        n_ref_lines += 1
        return sum(x) / len(x)

    monkeypatch.setattr(_utils_nanoplots, "_normalize_vals", normalize_vals)
    monkeypatch.setitem(_utils_nanoplots._REFERENCE_LINE_FNS, "mean", mean)

    df = pl.DataFrame({"x": [*range(50), *missing]})
    GT(df).fmt_nanoplot("x", plot_type=plot_type, reference_line="mean").as_raw_html()

    # Each plot scales a fixed number of values (not those of all rows), and the line is shared
    assert n_scaled <= 50 * 6
    assert n_ref_lines == 1


@pytest.mark.parametrize("plot_type", ["line", "bar"])
def test_fmt_nanoplot_zero_after_missing_value(plot_type: str):
    # The order of the rows doesn't matter: a zero below a missing value is plotted too
    def labels(vals: list[int | None]) -> list[str]:
        gt = GT(pl.DataFrame({"x": vals})).fmt_nanoplot("x", plot_type=plot_type)
        return re.findall(r'<g class="horizontal-line">.*?</g>', gt.as_raw_html())

    assert len(labels([None, 0, 5])) == 2
    assert labels([None, 0, 5]) == labels([0, 5, None])


@pytest.mark.parametrize("plot_type", ["line", "bar"])
def test_fmt_nanoplot_zero_after_missing_value_with_numpy_objects(plot_type: str):
    # NumPy numbers held as objects keep the values of all rows for the scale, and a zero below a
    # missing value is plotted all the same
    pd = pytest.importorskip("pandas")
    np = pytest.importorskip("numpy")

    def labels(vals: list[float | None]) -> list[str]:
        x = pd.Series([None if v is None else np.float64(v) for v in vals], dtype=object)
        gt = GT(pd.DataFrame({"x": x})).fmt_nanoplot("x", plot_type=plot_type)
        return re.findall(r'<g class="horizontal-line">.*?</g>', gt.as_raw_html())

    assert len(labels([None, 0, 5])) == 2
    assert labels([None, 0, 5]) == labels([0, 5, None])


def test_fmt_nanoplot_single_value_ref_line_expr_is_evaluated_per_plot():
    # An expression can give each plot another line, so only a keyword's is shared
    # (The lines are close together, as some versions of Polars call the function more often)
    lines = count(1.0, 0.01)
    expr = pl.element().map_batches(lambda _: pl.Series([next(lines)]), return_dtype=pl.Float64)
    gt = GT(pl.DataFrame({"x": [1, 2, 3]})).fmt_nanoplot("x", reference_line=expr)

    xs = re.findall(r'<line class="ref-line" x1="([^"]+)"', gt.as_raw_html())
    assert len(set(xs)) == 3


def test_fmt_nanoplot_ref_line_fn_with_pandas():
    pd = pytest.importorskip("pandas")

    gt = GT(pd.DataFrame({"v": [[3, 1, 4], [1, 5, 9]]})).fmt_nanoplot(
        columns="v", reference_line=lambda y: max(y) - 1
    )

    ref_line_labels = re.findall(r'<g class="ref-line">.*?>([^<>]*)</text></g>', gt.as_raw_html())

    assert [float(label) for label in ref_line_labels] == [3, 8]


@pytest.mark.parametrize(
    "kwargs,error,match",
    [
        (dict(reference_line="avg"), ValueError, 'Unknown reference keyword `"avg"`'),
        (dict(reference_area=["min", "avg"]), ValueError, 'Unknown reference keyword `"avg"`'),
        (dict(reference_line=[1, 2]), TypeError, "not list values"),
        (dict(reference_line=True), TypeError, "not bool values"),
        (dict(reference_area=["min"]), ValueError, "list or tuple of two values"),
        (dict(reference_area="min"), ValueError, "list or tuple of two values"),
        (dict(reference_area=[1, {}]), TypeError, "not dict values"),
    ],
)
def test_fmt_nanoplot_ref_args_checked_when_called(kwargs: dict[str, Any], error: type, match: str):
    gt = GT(pl.DataFrame({"v": [[1, 2, 3]]}))

    # The arguments are checked by `fmt_nanoplot()` itself, before the table is rendered
    with pytest.raises(error, match=re.escape(match)):
        gt.fmt_nanoplot(columns="v", **kwargs)


@pytest.mark.parametrize(
    "reference_line,match",
    [
        # The expression's repr varies across Polars versions, so it isn't matched
        (pl.element() * 2, r"must give a single value, but `.+` gave 3\."),
        (pl.element().filter(pl.element() > 9).mean(), "must be a number"),
        (pl.element().sum() > 2, "must be a number"),
        (lambda y: None, re.escape("must be a number, but `<lambda>` gave None")),
        (lambda y: "3", "must be a number"),
    ],
)
def test_fmt_nanoplot_ref_line_expr_or_fn_must_give_a_number(reference_line: Any, match: str):
    gt = GT(pl.DataFrame({"v": [[1, 2, 3]]})).fmt_nanoplot(
        columns="v", reference_line=reference_line
    )

    with pytest.raises(ValueError, match=match):
        gt.as_raw_html()


@pytest.mark.parametrize("plot_type", ["line", "bar"])
def test_fmt_nanoplot_bracketed_number_stream(plot_type: str):
    def render(vals: list[str]) -> str:
        # Only the bare stream is number-like and right-aligns, so compare with alignment off
        gt = GT(pl.DataFrame({"v": vals}), id="t", auto_align=False)
        return gt.fmt_nanoplot(columns="v", plot_type=plot_type).as_raw_html()

    assert render(["[1, 5, 3]", "[2; 4]"]) == render(["1 5 3", "2 4"])


@pytest.mark.parametrize("dtype", ["int64", "int32", "float32"])
def test_generate_data_vals_numpy_scalars(dtype: str):
    np = pytest.importorskip("numpy")

    scalar = _generate_data_vals(np.dtype(dtype).type(3))
    values = _generate_data_vals([np.dtype(dtype).type(1), None, np.dtype(dtype).type(3)])

    assert scalar == 3 and type(scalar) in (int, float)
    assert values == [1, None, 3] and all(type(v) in (int, float) for v in values if v is not None)


@pytest.mark.parametrize("dtype", ["int64", "int32", "float32"])
def test_fmt_nanoplot_pandas_numpy_columns(dtype: str):
    pd = pytest.importorskip("pandas")

    pl_dtypes = {"int64": pl.Int64, "int32": pl.Int32, "float32": pl.Float32}
    values = [1, 2, 3]
    gt_pandas = GT(pd.DataFrame({"x": pd.Series(values, dtype=dtype)}), id="t").fmt_nanoplot("x")
    gt_polars = GT(
        pl.DataFrame({"x": pl.Series(values, dtype=pl_dtypes[dtype])}), id="t"
    ).fmt_nanoplot("x")

    # The nanoplots of a pandas column match those of a Polars column of the same dtype
    assert gt_pandas.as_raw_html().count("<svg") == 3
    assert gt_pandas.as_raw_html() == gt_polars.as_raw_html()


@pytest.mark.parametrize("plot_type", ["line", "bar", "boxplot"])
def test_fmt_nanoplot_pandas_numpy_array_cells(plot_type: str):
    pytest.importorskip("numpy")
    pytest.importorskip("pandas")
    pytest.importorskip("pyarrow")

    tbl = pl.DataFrame({"v": [[1.5, 2.0, None, 4.0], [], None, [3.0]]})

    def draw(tbl) -> str:
        # the alignment is fixed: it is inferred from the dtype, which is not under test here
        gt = GT(tbl, id="t").fmt_nanoplot("v", plot_type=plot_type, autoscale=True)
        return gt.sub_missing().cols_align("right", columns="v").as_raw_html()

    # A list column converted to pandas (or read from a Parquet file) holds NumPy arrays, which give
    # the same nanoplots as the lists
    assert draw(tbl.to_pandas()) == draw(tbl)
    assert draw(tbl).count("<svg") >= 2


def test_fmt_nanoplot_pandas_numpy_array_x_and_y():
    pytest.importorskip("numpy")
    pytest.importorskip("pandas")
    pytest.importorskip("pyarrow")

    tbl = pl.DataFrame({"v": [{"x": [1, 5, 6], "y": [2.5, 3.0, 1.0]}]})

    def draw(tbl) -> str:
        return GT(tbl, id="t", auto_align=False).fmt_nanoplot("v").as_raw_html()

    assert draw(tbl.to_pandas()) == draw(tbl)


@pytest.mark.parametrize("frame", ["polars", "pandas"])
def test_fmt_nanoplot_decimal_list_column(frame: str):
    from decimal import Decimal

    pd = pytest.importorskip("pandas")
    vals = [[1.0, 2.5, None], [4.0]]
    decimals = [[None if v is None else Decimal(str(v)) for v in row] for row in vals]
    if frame == "polars":
        tbl = pl.DataFrame({"v": pl.Series(decimals, dtype=pl.List(pl.Decimal(5, 2)))})
    else:
        tbl = pd.DataFrame({"v": decimals})

    def draw(tbl) -> str:
        # the alignment is fixed: it is inferred from the dtype, which is not under test here
        gt = GT(tbl, id="t").fmt_nanoplot("v").cols_align("right", columns="v")
        return gt.as_raw_html()

    # Lists of Decimal values give the same nanoplots as lists of floats
    assert draw(tbl) == draw(pl.DataFrame({"v": vals}))


def _numeric_column(kind: str):
    import pyarrow as pa
    from decimal import Decimal

    vals = ["1.5", "2.5", "4.0"]
    if kind == "polars_float":
        return pl.DataFrame({"x": [float(v) for v in vals]})
    if kind == "pyarrow_float64":
        return pa.table({"x": pa.array([float(v) for v in vals])})
    if kind == "polars_decimal":
        return pl.DataFrame({"x": [Decimal(v) for v in vals]}, schema={"x": pl.Decimal(10, 2)})
    if kind == "pyarrow_decimal":
        return pa.table({"x": pa.array([Decimal(v) for v in vals], type=pa.decimal128(10, 2))})
    raise ValueError(kind)


@pytest.mark.parametrize("plot_type", ["line", "bar"])
@pytest.mark.parametrize("kind", ["pyarrow_float64", "polars_decimal", "pyarrow_decimal"])
def test_fmt_nanoplot_numeric_column_dtypes_match_polars_float(kind: str, plot_type: str):
    pytest.importorskip("pyarrow")

    def draw(tbl):
        # the alignment is fixed: it is inferred from the dtype, which is not under test here
        gt = GT(tbl).fmt_nanoplot("x", plot_type=plot_type).cols_align("right", columns="x")
        html = gt.as_raw_html()
        # the table id and the ids of the SVG elements differ between tables
        return re.sub(r'id="[^"]*"|#[a-z]+\w*', "", html)

    assert draw(_numeric_column(kind)) == draw(_numeric_column("polars_float"))


@pytest.mark.parametrize("plot_type", ["line", "bar"])
@pytest.mark.parametrize("kind", ["decimal", "int_with_none"])
def test_fmt_nanoplot_pandas_object_column_of_numbers(kind: str, plot_type: str):
    pd = pytest.importorskip("pandas")
    from decimal import Decimal

    vals = [1, None, 3, -2]
    if kind == "decimal":
        col = [None if v is None else Decimal(v) for v in vals]
        # `Decimal` values are plotted as floats, and `int` values as integers
        typed = pd.Series(vals, dtype="float64")
    else:
        col = vals
        typed = pd.Series(vals, dtype="Int64")

    def draw(column):
        tbl = pd.DataFrame({"x": column})
        # the alignment and the missing cell's text depend on the dtype, so both are set here
        gt = GT(tbl).fmt_nanoplot("x", plot_type=plot_type).cols_align("right", columns="x")
        html = gt.sub_missing().as_raw_html()
        # the table id and the ids of the SVG elements differ between tables
        return re.sub(r'id="[^"]*"|#[a-z]+\w*', "", html)

    assert draw(pd.Series(col, dtype=object)) == draw(typed)


@pytest.mark.parametrize(
    "vals,dst",
    [([20, 23, 6, 37], ["37", "0"]), ([-5, -9, -3], ["0", "−9"]), ([-4, 8], ["8", "−4"])],
)
@pytest.mark.parametrize(
    "refs",
    [
        {},
        {"reference_line": "mean"},
        {"reference_area": ["min", "median"]},
        {"reference_line": "mean", "reference_area": ["min", "median"]},
    ],
)
def test_fmt_nanoplot_bar_axis_includes_zero(vals: list[int], dst: list[str], refs: dict[str, Any]):
    # Bars are drawn from zero, so it's a bound of the axis whichever references are drawn
    html = GT(pl.DataFrame({"v": [vals]})).fmt_nanoplot("v", plot_type="bar", **refs).as_raw_html()

    guide = re.search(r'<g class="y-axis-line">(.*?)</g>', html)
    assert guide is not None
    assert re.findall(r">([^<>]+)</text>", guide.group(1)) == dst


@pytest.mark.parametrize("plot_type", ["line", "bar"])
@pytest.mark.parametrize("missing", [None, float("nan")])
def test_fmt_nanoplot_y_val_fmt_fn_missing_values(plot_type: str, missing: float | None):
    # A missing value is labeled as `NA` and isn't given to the formatting function
    html = (
        GT(pl.DataFrame({"v": [[1.0, missing, 3.0]]}, strict=False))
        .fmt_nanoplot(
            "v",
            plot_type=plot_type,
            options=nanoplot_options(y_val_fmt_fn=lambda x: f"{x:.1f} kg"),
        )
        .as_raw_html()
    )

    assert re.findall(r">([^<>]+)</text>", html)[-3:] == ["1.0 kg", "NA", "3.0 kg"]


@pytest.mark.parametrize("plot_type", ["line", "bar"])
@pytest.mark.parametrize(
    "vals, currency, dst",
    [
        ([-1, -2, 3], None, ["3", "−2", "−1", "−2", "3"]),
        ([-1.5, -2.0, 3.0], None, ["3.00", "−2.00", "−1.50", "−2.00", "3.00"]),
        ([-1000, -2500, 3], None, ["3", "−2.50K", "−1.00K", "−2.50K", "3"]),
        ([-1, -2, 3], "USD", ["$3.00", "−$2.00", "−$1.00", "−$2.00", "$3.00"]),
    ],
)
def test_fmt_nanoplot_negative_labels_have_minus_sign(
    plot_type: str, vals: list[float], currency: "str | None", dst: list[str]
):
    # Whole numbers get the same minus sign (U+2212) as other numbers
    html = (
        GT(pl.DataFrame({"v": [vals]}))
        .fmt_nanoplot("v", plot_type=plot_type, options=nanoplot_options(currency=currency))
        .as_raw_html()
    )

    assert re.findall(r"<text[^>]*>([^<]*)</text>", html) == dst


@pytest.mark.parametrize("plot_type", ["line", "bar"])
@pytest.mark.parametrize("vals", ["5 -7 1200", "5.5 -7 1200"])
def test_fmt_nanoplot_fmt_fn_output_kept_as_is(plot_type: str, vals: str):
    # What the formatting functions return is shown as is, even if all values are whole numbers
    html = (
        GT(pl.DataFrame({"vals": [vals]}))
        .fmt_nanoplot(
            "vals",
            plot_type=plot_type,
            options=nanoplot_options(
                y_val_fmt_fn=lambda x: f"{x:.2f}", y_axis_fmt_fn=lambda x: f"{x:.1f}"
            ),
        )
        .as_raw_html()
    )

    labels = re.findall(r"<text[^>]*>([^<]*)</text>", html)
    y_vals = [float(val) for val in vals.split()]

    assert labels == ["1200.0", "-7.0", *(f"{val:.2f}" for val in y_vals)]
