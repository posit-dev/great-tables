from pathlib import Path

import pytest

from great_tables import types
from great_tables._data_color.base import ContrastAlgo
from great_tables._formats import (
    DateStyle,
    DurationStyle,
    MissingVals,
    NumberSystem,
    PlotType,
    TimeStyle,
)
from great_tables._gt_data import FormatFn, ScaleBy, SummaryFormatFn
from great_tables._helpers import FontStackName
from great_tables._locations import Loc, PlacementOptions, RowSelectExpr
from great_tables._styles import CellStyle
from great_tables._tbl_data import SelectExpr
from great_tables._theme import ThemeMode


def test_types_are_the_ones_the_signatures_use():
    # The types are re-exported, so a wrapper's annotations are the same as the methods'
    expected = {
        "CellStyle": CellStyle,
        "ContrastAlgo": ContrastAlgo,
        "DateStyle": DateStyle,
        "DurationStyle": DurationStyle,
        "FontStackName": FontStackName,
        "FormatFn": FormatFn,
        "Loc": Loc,
        "MissingVals": MissingVals,
        "NumberSystem": NumberSystem,
        "PlacementOptions": PlacementOptions,
        "PlotType": PlotType,
        "RowSelectExpr": RowSelectExpr,
        "ScaleBy": ScaleBy,
        "SelectExpr": SelectExpr,
        "SummaryFormatFn": SummaryFormatFn,
        "ThemeMode": ThemeMode,
        "TimeStyle": TimeStyle,
    }

    assert list(types.__all__) == sorted(expected)
    for name, obj in expected.items():
        assert getattr(types, name) is obj


def test_types_are_in_the_reference():
    yaml = pytest.importorskip("yaml")

    config = yaml.safe_load((Path(__file__).parents[1] / "great-docs.yml").read_text())
    sections = config["reference"]["sections"]
    (section,) = [section for section in sections if section["title"] == "Types"]

    assert sorted(section["contents"]) == sorted(f"types.{name}" for name in types.__all__)
