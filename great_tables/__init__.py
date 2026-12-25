# Set version ----
from importlib.metadata import version as _v

__version__ = _v("great_tables")

del _v

# Main gt imports ----
from typing import TYPE_CHECKING

from . import info, loc, style, vals

if TYPE_CHECKING:
    from ._image import TableImage as TableImage
    from .data import exibble as exibble
    from .data import load_dataset as load_dataset
from ._data_color.col_fns import col_bin, col_factor, col_numeric
from ._helpers import (
    LETTERS,
    define_units,
    google_font,
    html,
    letters,
    md,
    nanoplot_options,
    pct,
    px,
    random_id,
    stub,
    system_fonts,
)
from ._namespaces import register_gt_namespace
from ._shared_css import shared_css
from ._spec import spec_to_python
from ._spec_schema import spec_schema
from ._styles import FromColumn as from_column
from ._theme import Theme
from .gt import GT
from .gti import GTI

__all__ = (
    "GT",
    "GTI",
    "LETTERS",
    "TableImage",
    "Theme",
    "col_bin",
    "col_factor",
    "col_numeric",
    "define_units",
    "exibble",
    "from_column",
    "google_font",
    "html",
    "info",
    "letters",
    "load_dataset",
    "loc",
    "md",
    "nanoplot_options",
    "pct",
    "px",
    "random_id",
    "register_gt_namespace",
    "shared_css",
    "spec_schema",
    "spec_to_python",
    "stub",
    "style",
    "system_fonts",
    "vals",
)


def __getattr__(k: str):
    # exibble dataset available on top-level module, but is a pandas DataFrame.
    # Since pandas is an optional dependency, we import exibble dynamically.
    if k == "exibble":
        from great_tables.data import exibble

        return exibble

    if k == "load_dataset":
        from great_tables.data import load_dataset

        return load_dataset

    # TableImage subclasses nokap's Capture, so nokap is imported only when it's asked for
    if k == "TableImage":
        from great_tables._image import TableImage

        return TableImage

    # allow the data submodule to be accessed directly, as if it were a top-level import
    if k == "data":
        import great_tables.data

        return great_tables.data

    raise AttributeError(f"cannot get attribute {k} from great_tables ({__file__})")
