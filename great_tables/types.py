"""Types for annotating code that works with Great Tables.

A function that wraps a `GT` method, or a package that extends Great Tables, can annotate its
arguments with the types the method's own signature uses: `DateStyle` for the `date_style=` of
`fmt_date()`, say, or `SelectExpr` for a `columns=` argument. A type checker then checks the
wrapper's arguments as it does the method's.

A `Literal` type (like `DateStyle`) can gain values in a minor release, as its method gains
options. Removing or renaming a type here is a breaking change.
"""

from __future__ import annotations

__all__ = (
    "CellStyle",
    "ContrastAlgo",
    "DateStyle",
    "DurationStyle",
    "FontStackName",
    "FormatFn",
    "Loc",
    "MissingVals",
    "NumberSystem",
    "PlacementOptions",
    "PlotType",
    "RowSelectExpr",
    "ScaleBy",
    "SelectExpr",
    "SummaryFormatFn",
    "ThemeMode",
    "TimeStyle",
)

from ._data_color.base import ContrastAlgo
from ._formats import DateStyle, DurationStyle, MissingVals, NumberSystem, PlotType, TimeStyle
from ._gt_data import FormatFn, ScaleBy, SummaryFormatFn
from ._helpers import FontStackName
from ._locations import Loc, PlacementOptions, RowSelectExpr
from ._styles import CellStyle
from ._tbl_data import SelectExpr
from ._theme import ThemeMode
