from dataclasses import fields
from typing import Any

import narwhals as nw
import pandas as pd
import polars as pl
import pyarrow.compute as pc
import pytest
from great_tables import GT, from_column, loc, style
from great_tables._locations import Loc
from great_tables._styles import (
    CellStyleCss,
    CellStyleFill,
    CellStyleText,
    CellStyleBorders,
    FromColumn,
)
from great_tables._helpers import GoogleFont
from tests.utils import DataFrameConstructor, by_backend


def test_from_column_replace(frame_constructor: DataFrameConstructor):
    """FromColumn is replaced by the specified column's value in a row of data"""

    df = frame_constructor({"x": [1, 2], "color": ["red", "blue"]})
    from_col = FromColumn("color")

    style = CellStyleText(color=from_col)
    new_style = style._from_row(df, 0)

    assert style.color is from_col
    assert new_style.color == "red"


def test_from_column_fn(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"x": [1, 2], "color": ["red", "blue"]})
    from_col = FromColumn("color", fn=lambda x: x.upper())

    style = CellStyleText(color=from_col)
    new_style = style._from_row(df, 0)

    assert new_style.color == "RED"


def test_cell_value_from_function(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"x": [1, 2], "color": ["red", "blue"]})
    uppercase_color = by_backend(
        df,
        pandas=lambda D: D["color"].str.upper(),
        polars=lambda D: D["color"].str.to_uppercase(),
        pyarrow=lambda D: pc.utf8_upper(D["color"]),
        narwhals=lambda D: D["color"].str.to_uppercase(),
    )

    style = CellStyleText(color=uppercase_color)
    new_style = style._evaluate_expressions(df)._from_row(df, 0)

    assert new_style.color == "RED"


def test_cell_value_from_polars_expr():
    df = pl.DataFrame({"x": [1, 2], "color": ["red", "blue"]})

    style = CellStyleText(color=pl.col("color").str.to_uppercase())
    new_style = style._evaluate_expressions(df)._from_row(df, 0)

    assert new_style.color == "RED"


def test_cell_style_borders_all():
    res = CellStyleBorders(sides=["all"], color="blue")._to_html_style()
    assert res.split(";") == [
        "border-top: 1px solid blue",
        "border-bottom: 1px solid blue",
        "border-left: 1px solid blue",
        "border-right: 1px solid blue",
        "",
    ]


def test_cell_style_text_with_google_font():
    style = CellStyleText(font=GoogleFont("Roboto"), color="red")

    res = style._to_html_style()

    assert res == "color: red;font-family: Roboto;"


def test_cell_style_text_google_font_no_spaces():
    style = CellStyleText(font=GoogleFont("Inter"))

    result = style._to_html_style()

    assert result == "font-family: Inter;"


def test_cell_style_text_google_font_has_spaces():
    style = CellStyleText(font=GoogleFont("Open Sans"), size="14px")

    result = style._to_html_style()

    assert "font-family: Open Sans;" in result
    assert "font-size: 14px;" in result


def test_cell_style_text_multiple_properties_with_google_font():
    style = CellStyleText(
        font=GoogleFont("IBM Plex Mono"),
        color="#333333",
        size="16px",
        weight="bold",
        align="center",
    )

    res = style._to_html_style()

    # Check that all defined CSS properties are present
    assert "font-family: IBM Plex Mono;" in res
    assert "color: #333333;" in res
    assert "font-size: 16px;" in res
    assert "font-weight: bold;" in res
    assert "text-align: center;" in res


def test_tab_style_spanner_id_differs_from_label():
    # Regression test for #829: a style targeting a spanner by its `id` should be
    # applied to the spanner header cell, even when the `id` differs from the
    # displayed `label`.
    from great_tables import GT, loc, style

    df = pl.DataFrame({"a": [1], "b": [2]})
    gt_table = (
        GT(df)
        .tab_spanner(label="Displayed Group", id="internal_id", columns=["a", "b"])
        .tab_style(style=style.text(color="red"), locations=loc.spanner_labels(ids=["internal_id"]))
    )

    html = gt_table.as_raw_html()

    assert "color: red" in html


def test_tab_style_multilevel_spanner_id_differs_from_label():
    # Regression test for #829 covering higher-level (nested) spanners.
    from great_tables import GT, loc, style

    df = pl.DataFrame({"a": [1], "b": [2]})
    gt_table = (
        GT(df)
        .tab_spanner(label="Inner", id="inner_id", columns=["a", "b"])
        .tab_spanner(label="Outer", id="outer_id", columns=["a", "b"])
        .tab_style(style=style.text(color="red"), locations=loc.spanner_labels(ids=["outer_id"]))
    )

    html = gt_table.as_raw_html()

    assert "color: red" in html


def test_cell_style_text_all_properties():
    style_obj = CellStyleText(
        v_align="middle",
        style="italic",
        weight="bold",
        stretch="condensed",
        decorate="underline",
        transform="uppercase",
        whitespace="nowrap",
    )
    res = style_obj._to_html_style()

    assert "vertical-align: middle;" in res
    assert "font-style: italic;" in res
    assert "font-weight: bold;" in res
    assert "font-stretch: condensed;" in res
    assert "text-decoration: underline;" in res
    assert "text-transform: uppercase;" in res
    assert "white-space: nowrap;" in res


@pytest.mark.parametrize("name", [field.name for field in fields(CellStyleText)])
def test_cell_style_text_empty_string_renders_no_rule(name: str):
    assert CellStyleText(**{name: ""})._to_html_style() == ""


def test_cell_style_text_empty_font_list_renders_no_rule():
    assert CellStyleText(font=[])._to_html_style() == ""


def test_cell_style_text_font_list():
    # A list of fonts gives a `font-family` list, with names that have spaces quoted
    style = CellStyleText(font=["Iowan Old Style", GoogleFont("Open Sans"), "serif"])

    assert style._to_html_style() == "font-family: 'Iowan Old Style', 'Open Sans', serif;"


def test_cell_style_text_invalid_font_raises():
    style_obj = CellStyleText(font=123)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="Invalid font type"):
        style_obj._to_html_style()


def test_cell_style_text_invalid_font_in_list_raises():
    style_obj = CellStyleText(font=["Georgia", 123])  # type: ignore[list-item]
    with pytest.raises(ValueError, match="Invalid font type"):
        style_obj._to_html_style()


def test_cell_style_borders_empty_sides_returns_empty():
    style_obj = CellStyleBorders(sides=[])

    assert style_obj._to_html_style() == ""


def test_cell_style_borders_invalid_side_raises():
    style_obj = CellStyleBorders(sides=["diagonal"])  # type: ignore[list-item]
    with pytest.raises(ValueError, match="Invalid side"):
        style_obj._to_html_style()


def test_cell_style_borders_weight_as_int():
    style_obj = CellStyleBorders(sides=["top"], weight=2)  # type: ignore[arg-type]
    res = style_obj._to_html_style()

    assert "border-top:" in res
    assert "2px" in res


def test_cell_style_css_to_html_style():
    style_obj = CellStyleCss(rule="color: red; font-size: 14px;")
    assert style_obj._to_html_style() == "color: red; font-size: 14px;"


def test_cell_style_css_empty_rule():
    style_obj = CellStyleCss(rule="")
    assert style_obj._to_html_style() == ""


def test_cell_style_fill_to_html_style():
    style_obj = CellStyleFill(color="blue")
    assert style_obj._to_html_style() == "background-color: blue;"


def test_cell_style_fill_hex_color():
    style_obj = CellStyleFill(color="#ff5733")
    assert style_obj._to_html_style() == "background-color: #ff5733;"


def test_evaluate_expressions_no_expressions_returns_self():
    """_evaluate_expressions returns self unchanged when no Polars expressions are present."""
    df = pd.DataFrame({"x": [1, 2], "color": ["red", "blue"]})
    style_obj = CellStyleText(color="red")
    result = style_obj._evaluate_expressions(df)
    assert result is style_obj


def test_from_row_no_special_fields_returns_self():
    """_from_row returns self unchanged when no FromColumn or FromValues fields are present."""
    df = pd.DataFrame({"x": [1, 2], "color": ["red", "blue"]})
    style_obj = CellStyleText(color="red", size="14px")
    result = style_obj._from_row(df, 0)
    assert result is style_obj


def test_raise_if_requires_data_with_from_column():
    """_raise_if_requires_data raises TypeError when a FromColumn field is present."""
    from great_tables import loc as loc_mod

    style_obj = CellStyleText(color=FromColumn("color"))
    location = loc_mod.body(columns=["x"])

    with pytest.raises(TypeError, match="FromColumn"):
        style_obj._raise_if_requires_data(location)


def test_raise_if_requires_data_no_from_column():
    """_raise_if_requires_data does not raise when no FromColumn fields are present."""
    from great_tables import loc as loc_mod

    style_obj = CellStyleText(color="red")
    location = loc_mod.body(columns=["x"])
    # Should not raise
    style_obj._raise_if_requires_data(location)


@pytest.mark.parametrize(
    "location",
    [
        loc.title(),
        loc.stubhead(),
        loc.spanner_labels(ids=["s"]),
        loc.column_labels(columns="a"),
        loc.row_groups(),
        loc.stub(),
        loc.source_notes(),
    ],
    ids=lambda location: type(location).__name__,
)
@pytest.mark.parametrize(
    "value",
    [from_column("color"), pl.col("color"), nw.col("color"), lambda df: df["color"]],
    ids=["from_column", "polars", "narwhals", "function"],
)
def test_tab_style_values_from_data_raise_outside_the_body(location: Loc, value: Any):
    gt = GT(pl.DataFrame({"a": [1, 2], "color": ["red", "blue"]})).tab_spanner("s", ["a"])

    with pytest.raises(TypeError, match="Field with .*: color"):
        gt.tab_style(style=style.text(color=value), locations=location)


def test_cell_style_text_zero_renders_rule():
    # `0` is a valid size, and can come from a column of numbers
    assert CellStyleText(size=0)._to_html_style() == "font-size: 0;"  # type: ignore[arg-type]


def test_from_column_missing_values_omitted(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"x": [1, 2], "color": ["red", None]})

    assert CellStyleFill(color=from_column("color"))._from_row(df, 1)._to_html_style() == ""
    assert CellStyleBorders(color=from_column("color"))._from_row(df, 1)._to_html_style() == ""
    assert (
        CellStyleText(color=from_column("color"), weight="bold")._from_row(df, 1)._to_html_style()
        == "font-weight: bold;"
    )


def test_from_column_missing_pandas_na():
    df = pd.DataFrame(
        {
            "x": [1, 2],
            "color": pd.Series(["red", pd.NA], dtype="string"),
            "fill": [None, float("nan")],
        }
    )

    text_style = CellStyleText(color=from_column("color"), weight="bold")._from_row(df, 1)
    assert text_style.color is None
    assert text_style._to_html_style() == "font-weight: bold;"

    fill_style = CellStyleFill(color=from_column("fill"))._from_row(df, 1)
    assert fill_style.color is None
    assert fill_style._to_html_style() == ""

    expr_fill_style = CellStyleFill(color=nw.col("fill"))._evaluate_expressions(df)._from_row(df, 1)
    assert expr_fill_style.color is None
    assert expr_fill_style._to_html_style() == ""

    fallback_style = CellStyleText(
        color=from_column("color", fn=lambda c: c if c is not None else "blue"),
        weight="bold",
    )._from_row(df, 1)
    assert fallback_style._to_html_style() == "color: blue;font-weight: bold;"


def test_flatten_styles_skips_empty_entries():
    from great_tables._gt_data import StyleInfo
    from great_tables._locations import LocBody
    from great_tables._utils_render_html import _flatten_styles

    empty_fill = StyleInfo(
        locname=LocBody(),
        colname="x",
        rownum=0,
        styles=[CellStyleFill(color=None)],  # type: ignore[arg-type]
    )
    assert _flatten_styles([empty_fill], wrap=True) == ""
    assert _flatten_styles([empty_fill], wrap=False) is None

    bold_after_empty = StyleInfo(
        locname=LocBody(),
        colname="x",
        rownum=0,
        styles=[CellStyleFill(color=None), CellStyleText(weight="bold")],  # type: ignore[arg-type]
    )
    assert _flatten_styles([bold_after_empty], wrap=True) == ' style="font-weight: bold;"'
