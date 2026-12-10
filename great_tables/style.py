"""
Styles for table cells, applied with `GT.tab_style()`.

`style.fill()` sets the background color, `style.text()` the text's font, color, size and
alignment, `style.borders()` the borders, and `style.css()` any CSS rule.
"""

from __future__ import annotations

from ._styles import (
    CellStyleBorders as borders,
)
from ._styles import (
    CellStyleCss as css,
)
from ._styles import (
    CellStyleFill as fill,
)
from ._styles import (
    CellStyleText as text,
)

__all__ = ("borders", "css", "fill", "text")
