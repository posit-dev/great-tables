from __future__ import annotations

import math
import re
from contextlib import nullcontext
from enum import Enum
from typing import Any

import numpy as np
import pytest
from great_tables import GT, col_bin, col_factor, col_numeric
from great_tables._data_color.base import (
    _alpha_composite_with_white,
    _get_domain_factor,
    _get_apca_contrast,
    _get_domain_numeric,
    _get_wcag_contrast_ratio,
    _ideal_fgnd_color,
    _relative_luminance,
    _relative_luminance_apca,
    _rescale_numeric,
    _srgb,
)
from great_tables._data_color.constants import (
    COLORBREWER_NAME_TO_PALETTE,
    COLORBREWER_PALETTE_KINDS,
)
from great_tables._data_color.palettes import GradientPalette
from great_tables._data_color.utils import (
    _add_alpha,
    _color_name_list,
    _color_name_to_hex,
    _expand_short_hex,
    _float_to_hex,
    _hex_to_rgb,
    _html_color,
    _is_hex_col,
    _is_short_hex,
    _is_standard_hex_col,
    rgb_to_hex,
)
from great_tables._styles import CellStyleFill
from great_tables._tbl_data import is_na, DataFrameLike

from tests.utils import DataFrameConstructor


def assert_equal_with_na(df: DataFrameLike, x: list[Any], y: list[Any]) -> None:
    """Assert two lists are equal, evaluating all NAs as equivalent

    Note that some cases like [np.nan] == [np.nan] will be True (since it checks id), but this
    function handles cases that trigger equality checks (since np.nan == np.nan is False).
    """
    assert len(x) == len(y)
    for xi, yi in zip(x, y):
        assert (is_na(df, xi) and is_na(df, yi)) or (xi == yi)


@pytest.mark.parametrize(
    ("bgnd_color", "fgnd_color"),
    [
        ("#FFFFFF", "#000000"),  # White background color -> Expected dark foreground color
        ("#000000", "#FFFFFF"),  # Black background color -> Expected light foreground color
    ],
)
def test_ideal_fgnd_color_contrast(bgnd_color: str, fgnd_color: str) -> None:
    assert _ideal_fgnd_color(bgnd_color) == fgnd_color


def test_colors_as_str_subclasses() -> None:
    class Color(str, Enum):
        RED = "#FF0000"
        WHITE = "#FFFFFF"

    # Colors of these types skip the caches, which would mix them up with an equal `str`
    for red in (Color.RED, np.str_("#FF0000"), "#FF0000"):
        assert col_numeric([red, "blue"])([0, 1]) == ["#FF0000", "#0000FF"]

    assert _ideal_fgnd_color(Color.WHITE) == "#000000"
    assert _ideal_fgnd_color("#000000", light=Color.WHITE) is Color.WHITE
    assert type(_ideal_fgnd_color("#000000", light="#FFFFFF")) is str


@pytest.mark.parametrize(
    ("bgnd_color", "light_color", "dark_color", "fgnd_color"),
    [
        (
            "#FF0000",  # Red background color
            "#00FF00",  # Green light color
            "#0000FF",  # Blue dark color
            "#00FF00",  # Expected custom light foreground color
        ),
        (
            "#FF0000FF",  # Red background color with alpha
            "#00FF00",  # Green light color
            "#0000FF",  # Blue dark color
            "#00FF00",  # Expected custom light foreground color
        ),
    ],
)
def test_ideal_fgnd_color_custom_contrast(
    bgnd_color: str, fgnd_color: str, light_color: str, dark_color: str
) -> None:
    assert _ideal_fgnd_color(bgnd_color, light=light_color, dark=dark_color) == fgnd_color


@pytest.mark.parametrize(
    ("bgnd_color", "apca_fgnd", "wcag_fgnd"),
    [
        ("#FF0000", "#FFFFFF", "#000000"),  # Red: algorithms disagree
        ("#808080", "#FFFFFF", "#000000"),  # Mid gray: algorithms disagree
        ("#00FF00", "#000000", "#000000"),  # Green: both choose dark text
        ("#0000FF", "#FFFFFF", "#FFFFFF"),  # Blue: both choose light text
    ],
)
def test_ideal_fgnd_color_algo(bgnd_color: str, apca_fgnd: str, wcag_fgnd: str) -> None:
    assert _ideal_fgnd_color(bgnd_color) == apca_fgnd
    assert _ideal_fgnd_color(bgnd_color, algo="apca") == apca_fgnd
    assert _ideal_fgnd_color(bgnd_color, algo="wcag") == wcag_fgnd


@pytest.mark.parametrize("algo", ["apca", "wcag"])
def test_ideal_fgnd_color_tie_prefers_dark(algo: str) -> None:
    # Equal contrast for both options resolves to the dark color (as in R's gt)
    assert _ideal_fgnd_color("#808080", light="#123456", dark="#123456AA", algo=algo) == "#123456AA"


def test_ideal_fgnd_color_invalid_algo() -> None:
    with pytest.raises(ValueError, match="contrast_algo"):
        _ideal_fgnd_color("#FFFFFF", algo="foo")  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("txt_color", "bgnd_color", "contrast"),
    [
        # Reference values from the APCA (0.0.98G-4g) implementation
        ("#000000", "#FFFFFF", 106.04067321268862),  # Dark text on light background
        ("#FFFFFF", "#000000", -107.88473318309848),  # Light text on dark background
        ("#888888", "#FFFFFF", 63.056469930209424),
        ("#FFFFFF", "#888888", -68.54146436644962),
        ("#FF0000", "#FF0000", 0.0),  # Same color -> no contrast
        ("#FF0000FF", "#FF0000", 0.0),  # Alpha channel is ignored
    ],
)
def test_get_apca_contrast(txt_color: str, bgnd_color: str, contrast: float) -> None:
    assert _get_apca_contrast(txt_color, bgnd_color) == pytest.approx(contrast)


@pytest.mark.parametrize(
    ("rgb", "luminance"),
    [
        ((255, 255, 255), 1.0),  # White color
        ((0, 0, 0), 0.022**1.414),  # Black color (soft clamped)
        ((255, 0, 0), 0.2126729),  # Red color
        ((0, 255, 0), 0.7151522),  # Green color
    ],
)
def test_relative_luminance_apca(rgb: tuple[int, int, int], luminance: float) -> None:
    assert _relative_luminance_apca(rgb) == pytest.approx(luminance)


@pytest.mark.parametrize(
    ("color_1", "color_2", "contrast_ratio"),
    [
        ("#FFFFFF", "#000000", 21.0),  # Colors: (White, Black) -> high contrast ratio
        ("#FF0000", "#00FF00", 2.9139375476009137),  # colors: (Red, Green) -> low contrast ratio
        (
            "#FF0000FF",
            "#00FF00",
            2.9139375476009137,
        ),  # colors: (Red with alpha, Green) -> Contrast ratio unchanged with alpha
        (
            "#FF0000",
            "#FF0000",
            1.0,
        ),  # colors: (Red, Red) -> Contrast ratio always 1.0 for same color
        (
            "#FF0000FF",
            "#FF0000FF",
            1.0,
        ),  # colors: (Red with alpha, Red with alpha) -> Contrast ratio unchanged with alpha
    ],
)
def test_get_wcag_contrast_ratio(color_1: str, color_2: str, contrast_ratio: float) -> None:
    assert _get_wcag_contrast_ratio(color_1, color_2) == contrast_ratio


@pytest.mark.parametrize(
    ("hex_color", "rgb"),
    [
        ("#FF0000", (255, 0, 0)),  # Red color
        ("#00FF00", (0, 255, 0)),  # Green color
        ("#0000FF", (0, 0, 255)),  # Blue color
        ("#FFFFFF", (255, 255, 255)),  # White color
        ("#000000", (0, 0, 0)),  # Black color
        ("#FF0000FF", (255, 0, 0)),  # Red color with alpha
        ("#00FF00FF", (0, 255, 0)),  # Green color with alpha
        ("#0000FFFF", (0, 0, 255)),  # Blue color with alpha
        ("#FFFFFFFF", (255, 255, 255)),  # White color with alpha
        ("#000000FF", (0, 0, 0)),  # Black color with alpha
    ],
)
def test_hex_to_rgb(hex_color: str, rgb: tuple[int, int, int]) -> None:
    assert _hex_to_rgb(hex_color) == rgb


@pytest.mark.parametrize(
    ("rgb", "luminance"),
    [
        ((255, 255, 255), 1.0),  # White color
        ((0, 0, 0), 0.0),  # Black color
        ((255, 0, 0), 0.2126),  # Red color
        ((0, 255, 0), 0.7152),  # Green color
        ((0, 0, 255), 0.0722),  # Blue color
    ],
)
def test_relative_luminance(rgb: tuple[int, int, int], luminance: float) -> None:
    assert _relative_luminance(rgb) == luminance


@pytest.mark.parametrize(
    ("x", "srgb"),
    [
        (0, 0.0),
        (255, 1.0),
        (128, 0.21586050011389926),
        (100, 0.12743768043564743),
        (200, 0.5775804404296506),
    ],
)
def test_srgb(x: int, srgb: float) -> None:
    assert _srgb(x) == srgb


@pytest.mark.parametrize(
    ("colors", "alpha", "result"),
    [
        (["#FF0000", "#00FF00", "#0000FF"], None, ["#FF0000", "#00FF00", "#0000FF"]),
        (["red", "green", "blue"], None, ["#FF0000", "#008000", "#0000FF"]),
        (["#FF0000", "green", "#0000FF"], None, ["#FF0000", "#008000", "#0000FF"]),
        (["#FF0000", "#00FF00", "#0000FF"], 0.5, ["#FF00007F", "#00FF007F", "#0000FF7F"]),
        (["red", "green", "blue"], 0.5, ["#FF00007F", "#0080007F", "#0000FF7F"]),
        (["#FF0000", "green", "#0000FF"], 0.5, ["#FF00007F", "#0080007F", "#0000FF7F"]),
    ],
)
def test_html_color_hex_colors(colors: list[str], alpha: float | None, result: list[str]) -> None:
    assert _html_color(colors, alpha=alpha) == result


@pytest.mark.parametrize(
    ("color", "result"),
    [
        ("rgb(253, 246, 227)", "#FDF6E3"),
        ("rgb(253 246 227)", "#FDF6E3"),
        ("RGB(100%, 0%, 50%)", "#FF0080"),
        ("rgba(0, 0, 0, 0.5)", "#00000080"),
        ("rgb(0 0 0 / 50%)", "#00000080"),
        ("rgb(1 2 3 / 1)", "#010203"),
        ("rgb(300 -5 12.5)", "#FF000D"),
        (" rgb(0,0,0) ", "#000000"),
        ("hsl(120, 100%, 25%)", "#008000"),
        ("hsl(120 50% 50%)", "#40BF40"),
        ("hsl(-240deg 100% 25%)", "#008000"),
        ("hsl(0.5turn 100% 50%)", "#00FFFF"),
        ("hsl(200grad 100 50)", "#00FFFF"),
        ("hsl(3.14159265rad 100% 50%)", "#00FFFF"),
        ("hsla(0, 100%, 50%, .25)", "#FF000040"),
    ],
)
def test_html_color_color_functions(color: str, result: str) -> None:
    assert _html_color([color]) == [result]


def test_html_color_color_function_with_alpha() -> None:
    assert _html_color(["rgb(255 0 0)", "red"], alpha=0.5) == ["#FF00007F", "#FF00007F"]


@pytest.mark.parametrize(
    "color",
    [
        "rgb()",
        "rgb(1, 2)",
        "rgb(1 2 3 4)",
        "rgb(1, 2 3)",
        "rgb(a, b, c)",
        "rgb(1, 2, 3,)",
        "hsl(1 2% 3% /)",
        "hsl(1px 2% 3%)",
        "rgb(1 2 3 / 4 5)",
    ],
)
def test_html_color_invalid_color_functions(color: str) -> None:
    with pytest.raises(ValueError, match=r"Invalid color provided .* three values"):
        _html_color([color])


@pytest.mark.parametrize(
    ("alpha", "context"),
    [
        (0.5, nullcontext()),
        (
            1.5,
            pytest.raises(
                ValueError,
                match=r"Invalid alpha value provided \(1.5\). Please ensure that alpha is a value between 0 and 1.",
            ),
        ),
    ],
)
def test_add_alpha_float_alpha(alpha: float, context: Any) -> None:
    colors = ["#FF0000", "#00FF00", "#0000FF"]

    with context:
        result = _add_alpha(colors, alpha)
        assert result == ["#FF00007F", "#00FF007F", "#0000FF7F"]


@pytest.mark.parametrize(
    ("colors", "expected"),
    [
        (["#FF000040", "#00FF0040", "#0000FF40"], ["#FFBFBF", "#BFFFBF", "#BFBFFF"]),  # 25% alpha
        (["#FF000080", "#00FF0080", "#0000FF80"], ["#FF7F7F", "#7FFF7F", "#7F7FFF"]),  # 50% alpha
        (["#FF0000FF", "#00FF00FF", "#0000FFFF"], ["#FF0000", "#00FF00", "#0000FF"]),  # 100% alpha
        (["#FF000000", "#00FF0000", "#0000FF00"], ["#FFFFFF", "#FFFFFF", "#FFFFFF"]),  # 0% alpha
        (
            ["#FF0000", "#00FF00", "#0000FF"],
            ["#FF0000", "#00FF00", "#0000FF"],
        ),  # colors without alpha
    ],
)
def test_alpha_composite_with_white(colors: list[str], expected: list[str]) -> None:
    result = [_alpha_composite_with_white(color) for color in colors]
    assert result == expected


@pytest.mark.parametrize(
    ("x", "hex"),
    [
        (0.0, "00"),  # Test case 1: x = 0.0
        (1.0, "FF"),  # Test case 2: x = 1.0
        (0.5, "7F"),  # Test case 3: x = 0.5
        (0.25, "3F"),  # Test case 4: x = 0.25
        (0.75, "BF"),  # Test case 5: x = 0.75
        (0.125, "1F"),  # Test case 6: x = 0.125
    ],
)
def test_float_to_hex(x: float, hex: str) -> None:
    assert _float_to_hex(x) == hex


@pytest.mark.parametrize(
    ("colors", "result"),
    [
        # Test case 1: All colors are already in hexadecimal format
        (["#FF0000", "#00FF00", "#0000FF"], ["#FF0000", "#00FF00", "#0000FF"]),
        # Test case 2: All colors are in color name format
        (["red", "green", "blue"], ["#FF0000", "#008000", "#0000FF"]),
        # Test case 3: Empty list of colors []
        ([], []),
        # Test case 4: Colors with mixed formats
        (["#FF0000", "green", "#0000FF"], ["#FF0000", "#008000", "#0000FF"]),
    ],
)
def test_color_name_to_hex(colors: list[str], result: list[str]) -> None:
    assert _color_name_to_hex(colors) == result


def test_color_name_to_hex_invalid() -> None:
    # Test case 6: Colors with invalid names
    colors = ["#FF0000", "green", "invalid"]
    with pytest.raises(ValueError) as e:
        _color_name_to_hex(colors)

    assert "Invalid color name provided (invalid)" in e.value.args[0]


@pytest.mark.parametrize(
    ("color", "is_short_hex"),
    [
        ("#F00", True),
        ("#0F0", True),
        ("#00F", True),
        ("#123", True),
        ("#FF0000", False),
        ("#00FF00", False),
        ("#0000FF", False),
        ("#123456", False),
    ],
)
def test_is_short_hex(color: str, is_short_hex: bool) -> None:
    assert _is_short_hex(color) is is_short_hex


@pytest.mark.parametrize(
    ("colors", "is_valid"),
    [
        (["#FF0000", "#00FF00", "#0000FF"], [True, True, True]),
        (["#123456", "#ABCDEF", "#abcdef"], [True, True, True]),
        (["#F00", "#0F0", "#00F"], [False, False, False]),
        (["#FF0000FF", "#00FF00FF", "#0000FFFF"], [True, True, True]),
        (["#FF000", "#00FF00F", "#0000FFG"], [False, False, False]),
        (["#12345", "#ABCDEF1", "#abcdefg"], [False, False, False]),
        (["#F0", "#0F00", "#00FG"], [False, False, False]),
        (["#FF0000F", "#00FF00F", "#0000FFG"], [False, False, False]),
    ],
)
def test_is_hex_col_valid_hex_colors(colors: list[str], is_valid: list[bool]) -> None:
    assert _is_hex_col(colors) == is_valid


@pytest.mark.parametrize(
    ("colors", "result"),
    [
        (["#FF0000", "#00FF00", "#0000FF"], [True, True, True]),
        (["#F00", "#0F0", "#00F"], [False, False, False]),
        (["#123456", "#ABCDEF", "#abcdef"], [True, True, True]),
        (["#123", "#abc", "#ABC"], [False, False, False]),
        (
            [
                "#FF0000",
                "#00FF00",
                "#0000FF",
                "#F00",
                "#0F0",
                "#00F",
                "#123456",
                "#ABCDEF",
                "#abcdef",
                "#123",
                "#abc",
                "#ABC",
            ],
            [True, True, True, False, False, False, True, True, True, False, False, False],
        ),
    ],
)
def test_is_standard_hex_col(colors: list[str], result: list[bool]) -> None:
    assert _is_standard_hex_col(colors) == result


@pytest.mark.parametrize(
    ("hex_color", "expanded"),
    [
        ("#F00", "#FF0000"),
        ("#0F0", "#00FF00"),
        ("#00F", "#0000FF"),
        ("#123", "#112233"),
    ],
)
def test_expand_short_hex_valid_short_hex(hex_color: str, expanded: str) -> None:
    assert _expand_short_hex(hex_color) == expanded


@pytest.mark.parametrize(
    ("vals", "data", "expected"),
    [
        ([2, 3, 4], [1, 2, 3, 4, 5], [0.25, 0.5, 0.75]),  # Rescale values within the domain range
        (
            [0, 6],
            [1, 2, 3, 4, 5],
            [float("nan"), float("nan")],
        ),  # Rescale values outside the domain range
        (
            [2.0, float("nan"), 4.0],
            [1.0, 2, float("nan"), 4, 5],
            [0.25, float("nan"), 0.75],
        ),  # Rescale values with NA values
    ],
)
def test_rescale_numeric(
    frame_constructor: DataFrameConstructor,
    vals: list[float],
    data: list[float],
    expected: list[float],
) -> None:
    domain: list[float] = [1, 5]
    df = frame_constructor({"col": data})
    result = _rescale_numeric(df=df, vals=vals, domain=domain)
    assert_equal_with_na(df, result, expected)


@pytest.mark.parametrize(
    "vals",
    [
        (1, 2, 3, 4, 5, 6, 7, 8, 9, 10),
        (1.0, 2, 3, 4, 5, 6, 7, 8, 9, 10, float("nan")),
        (1.0, 2, 3, 4, 5, 6, 7, 8, 9, 10, float("nan"), float("nan")),
    ],
)
def test_get_domain_numeric(frame_constructor: DataFrameConstructor, vals: list[float]) -> None:
    data = {"col1": [1, 2, 3, 4, 5], "col2": [6, 7, 8, 9, 10]}
    df = frame_constructor(data)
    domain = _get_domain_numeric(df=df, vals=vals)
    assert domain == [1, 10]


def test_get_domain_factor_empty_frame(frame_constructor: DataFrameConstructor) -> None:
    df = frame_constructor({})
    domain = _get_domain_factor(df=df, vals=[])
    assert domain == []


@pytest.mark.parametrize(
    ("data", "vals"),
    [
        (["A", "B", "A", "C", "B"], ["A", "B", "C"]),  # DataFrame with factor values
        (
            ["A", "B", None, "C", "B"],
            ["A", "B", "C"],
        ),  #  DataFrame with factor values and NA values
        (
            ["A", "B", "C"],
            ["A", "B", None, "C"],
        ),  # DataFrame with factor values and NA values in `vals`
        (
            ["A", "B", "C"],
            ["A", "B", "B", "C"],
        ),  # DataFrame with factor values and duplicate values in `vals`
    ],
)
def test_get_domain_factor(
    frame_constructor: DataFrameConstructor, data: list[str], vals: list[str]
) -> None:
    expected = ["A", "B", "C"]
    df = frame_constructor({"col1": data})
    domain = _get_domain_factor(df=df, vals=vals)
    assert domain == expected


def test_gradient_n_pal() -> None:
    palette = GradientPalette(["red", "blue"])

    # Interpolated in CIELAB, as R's `scales::colour_ramp()` does (values checked against R)
    res = palette([0, 0.25, 0.5, 0.75, 1])
    assert res == ["#ff0000", "#e80050", "#ca0088", "#9a00c3", "#0000ff"]


@pytest.mark.parametrize(
    ("src", "dst"), [(0.001, "#ff0001"), (0.004, "#ff0002"), (0.999, "#0500ff"), (0.996, "#1100fe")]
)
def test_gradient_n_pal_rounds(src: float, dst: str) -> None:
    palette = GradientPalette(["red", "blue"])

    res = palette([src])
    assert res == [dst]


@pytest.mark.parametrize(
    ("src", "dst"),
    [
        ([-math.inf, 0, math.nan, 1, math.inf], [None, "#ff0000", None, "#0000ff", None]),
        # same but with numpy
        ([-np.inf, 0, np.nan, 1, np.inf], [None, "#ff0000", None, "#0000ff", None]),
    ],
)
def test_gradient_n_pal_inf(src: list[float], dst: list[str]) -> None:
    palette = GradientPalette(["red", "blue"])

    res = palette(src)
    assert res == dst


def test_gradient_n_pal_symmetric() -> None:
    # based on mizani unit tests
    palette = GradientPalette(["red", "blue", "red"], values=[0, 0.5, 1])

    res = palette([0.2, 0.5, 0.8])
    assert res == ["#d70072", "#0000ff", "#d70072"]


def test_gradient_n_pal_manual_values() -> None:
    # note that green1 is #0000ff (and green is not!)
    palette = GradientPalette(["red", "blue", "green1"], values=[0, 0.8, 1])

    res = palette([0, 0.8, 0.9, 1])
    assert res == ["#ff0000", "#0000ff", "#7d93a6", "#00ff00"]


@pytest.mark.parametrize(
    ("colors", "expected"),
    [
        (["#ff000080", "#0000ff80"], ["#ff000080", "#ca008880", "#0000ff80"]),
        (["red", "#0000ff00"], ["#ff0000ff", "#ca008880", "#0000ff00"]),
        (["transparent", "black"], ["#ffffff00", "#77777780", "#000000ff"]),
    ],
)
def test_gradient_n_pal_keeps_alpha(colors: list[str], expected: list[str]) -> None:
    # Like R's `scales::colour_ramp()`, alpha is interpolated linearly alongside the color
    assert GradientPalette(colors)([0, 0.5, 1, None]) == [*expected, None]


def test_gradient_n_pal_opaque_colors_have_no_alpha() -> None:
    assert GradientPalette(["red", "#0000ffff"])([0, 1]) == ["#ff0000", "#0000ff"]


@pytest.mark.parametrize("vals", [[0, 50, 100], ["a", "b", "c"]])
def test_data_color_keeps_palette_alpha(
    frame_constructor: DataFrameConstructor, vals: list[Any]
) -> None:
    # Numeric and string columns keep the alpha of #RRGGBBAA palette colors
    df = frame_constructor({"x": vals})
    new_gt = GT(df).data_color(columns="x", palette=["#FF000080", "#0000FF80"])

    fills = [s for info in new_gt._styles for s in info.styles if isinstance(s, CellStyleFill)]
    colors = [fill.color.lower() for fill in fills]
    assert colors == ["#ff000080", "#ca008880", "#0000ff80"]


def test_col_fns_keep_palette_alpha() -> None:
    # The color functions that interpolate along the palette keep its alpha too
    palette = ["#FF000080", "#0000FF80"]
    expected = ["#FF000080", "#CA008880", "#0000FF80"]

    assert col_numeric(palette, domain=[1, 3])([1, 2, 3]) == expected
    assert col_bin(palette, bins=3, domain=[0, 3])([0.5, 1.5, 2.5]) == expected
    # (`col_factor()` interpolates when there are more levels than palette colors)
    assert col_factor(palette, domain=["a", "b", "c"])(["a", "b", "c"]) == expected


@pytest.mark.parametrize(
    ("colors", "values", "context"),
    [
        (["red"], None, pytest.raises(ValueError, match="only 1 provided")),
        # values must start with 0
        (["red", "blue"], [0.1, 1], pytest.raises(ValueError, match="start with 0")),
        # values must end with 1
        (["red", "blue"], [0, 0.1], pytest.raises(ValueError, match="end with 1")),
        # len(color) != len(values)
        (
            ["red", "blue"],
            [0, 1.1, 1],
            pytest.raises(ValueError, match="Received 3 values and 2 colors"),
        ),
        (
            [(255, 0, 0), (0, 255, 0)],
            None,
            pytest.raises(
                NotImplementedError, match="Currently, rgb tuples can't be passed directly."
            ),
        ),
    ],
)
def test_gradient_n_pal_guard_raises(
    colors: list[str], values: list[float] | None, context: Any
) -> None:
    with context:
        GradientPalette(colors=colors, values=values)


@pytest.mark.parametrize(
    ("data", "msg"),
    [
        ([0, 1.1], "Value: 1.1"),
        ([0, -0.1], "Value: -0.1"),
    ],
)
def test_gradient_n_pal_out_of_bounds_raises(data: list[float], msg: str) -> None:
    palette = GradientPalette(["red", "blue"])

    with pytest.raises(ValueError, match=msg):
        palette(data)


def test_add_alpha_int_alpha_converts_to_float():
    """_add_alpha converts int alpha to float."""
    colors = ["#FF0000"]
    result = _add_alpha(colors, alpha=1)  # int, not float
    assert result == ["#FF0000FF"]


def test_add_alpha_strips_existing_alpha():
    """_add_alpha strips existing alpha from #RRGGBBAA colors."""
    colors = ["#FF0000AA"]  # already has alpha (9 chars)
    result = _add_alpha(colors, alpha=1.0)
    assert result == ["#FF0000FF"]


@pytest.mark.parametrize("transparent", ["#FFFFFF00", "#ffffff00"])
def test_add_alpha_leaves_transparent(transparent: str):
    """_add_alpha leaves fully transparent white as it is, in either case."""
    assert _add_alpha([transparent, "#000000"], alpha=0.5) == [transparent, "#0000007F"]


def test_data_color_alpha_keeps_transparent_palette_end(frame_constructor: DataFrameConstructor):
    # The interpolated `"transparent"` end is lowercase, and `alpha=` mustn't make it half white
    df = frame_constructor({"x": [0, 50, 100]})
    new_gt = GT(df).data_color(columns="x", palette=["transparent", "black"], alpha=0.5)

    fills = [s for info in new_gt._styles for s in info.styles if isinstance(s, CellStyleFill)]
    assert [fill.color.lower() for fill in fills] == ["#ffffff00", "#7777777f", "#0000007f"]


def test_color_name_list_returns_list_of_strings():
    result = _color_name_list()
    assert isinstance(result, list)
    assert len(result) > 0
    assert all(isinstance(name, str) for name in result)
    assert "red" in result


@pytest.mark.parametrize(
    ("rgb", "hex_color"),
    [
        ((255, 0, 0), "#ff0000"),
        ((0, 255, 0), "#00ff00"),
        ((0, 0, 255), "#0000ff"),
        ((255, 255, 255), "#ffffff"),
        ((0, 0, 0), "#000000"),
        ((1, 171, 205), "#01abcd"),
    ],
)
def test_rgb_to_hex(rgb: tuple[int, int, int], hex_color: str) -> None:
    assert rgb_to_hex(rgb) == hex_color


def test_base_keeps_helpers_imported_by_gt_extras():
    # gt-extras imports these from `great_tables._data_color.base`, so they stay importable there
    from great_tables._data_color import base, utils

    assert base._add_alpha is utils._add_alpha
    assert base._html_color is utils._html_color


def test_coeff_sequence_lookup_returns_correct_coeff():
    from great_tables._data_color.palettes import CoeffSequence

    coeffs = [
        {"starting": 0.0, "a": 1.0, "b": 0.0},
        {"starting": 0.5, "a": 0.5, "b": 0.5},
    ]
    seq = CoeffSequence(coeffs)
    result = seq.lookup(0.7)
    assert result["starting"] == 0.5


def test_coeff_sequence_lookup_no_match_raises():
    from great_tables._data_color.palettes import CoeffSequence

    coeffs = [{"starting": 0.5, "a": 1.0, "b": 0.0}]
    seq = CoeffSequence(coeffs)
    with pytest.raises(ValueError, match="No coefficients found"):
        seq.lookup(0.1)


@pytest.mark.parametrize(
    ("colors", "x", "expected"),
    [
        (["white", "blue"], 0.5, "#b38bff"),
        (["#440154", "#21908C", "#FDE725"], 0.25, "#475070"),
        (["#440154", "#21908C", "#FDE725"], 0.75, "#a6bb68"),
        (["black", "white"], 0.25, "#3b3b3b"),
        (["#FF0000", "#FFFFFF", "#008000"], 0.25, "#ff9e81"),
    ],
)
def test_gradient_n_pal_matches_r_gt(colors: list[str], x: float, expected: str) -> None:
    # Colors are interpolated in CIELAB; the expected values come from R's
    # `scales::colour_ramp()`, which R gt's `data_color()` uses
    assert GradientPalette(colors)([x]) == [expected]


def test_colorbrewer_palette_kinds_match_palettes_and_docs() -> None:
    # The kinds shown on the Colorizing with Data page cover every palette, in the same order,
    # and agree with the table in the docs of `GT.data_color()`
    assert list(COLORBREWER_PALETTE_KINDS) == list(COLORBREWER_NAME_TO_PALETTE)
    rows = re.findall(
        r'^ *\| \d+ +\| `"(\w+)"` +\| (\d+) +\| (\w+) +\| (Yes|No) +\|$',
        GT.data_color.__doc__ or "",
        flags=re.MULTILINE,
    )
    assert len(rows) == len(COLORBREWER_NAME_TO_PALETTE)
    for name, n_colors, kind, friendly in rows:
        assert len(COLORBREWER_NAME_TO_PALETTE[name]) == int(n_colors)
        assert COLORBREWER_PALETTE_KINDS[name] == (kind, friendly == "Yes")
