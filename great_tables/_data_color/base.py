from __future__ import annotations

import math
from bisect import bisect_right
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal
from functools import lru_cache
from math import isinf, isnan
from typing import TYPE_CHECKING, Any, Literal, TypeAlias, cast

from great_tables._gt_data import DataColorInfo, StyleInfo
from great_tables._locations import RowSelectExpr, resolve_cols_c, resolve_rows_i
from great_tables._styles import _FillWithoutContrastText
from great_tables._tbl_data import (
    DataFrameLike,
    SelectExpr,
    _get_column_levels,
    get_rows,
    is_na,
    to_list,
)
from great_tables.loc import body
from great_tables.style import fill, text

from .constants import ALL_PALETTES, COLORBREWER_PALETTE_KINDS, DEFAULT_PALETTE
from .palettes import GradientPalette
from .utils import (
    RGBColor,
    _float_to_hex,
    _hex_to_rgb,
    _html_color,
    rgb_to_hex,
)
from .utils import _add_alpha as _add_alpha  # noqa: PLC0414 (gt-extras imports it from here)

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence

    from great_tables._styles import CellStyle
    from great_tables._types import GTSelf


ContrastAlgo: TypeAlias = Literal["apca", "wcag"]
"""A color-contrast algorithm.

The `contrast_algo=` argument of [`data_color()`](`great_tables.GT.data_color`) takes one.
"""

# Coefficients for the SAPC APCA (Accessible Perceptual Contrast Algorithm); these values are
# current as of Beta 0.0.98G-4g (Oct 1, 2021)
_APCA_COEFFS = {
    "mainTRC": 2.4,
    "sRco": 0.2126729,
    "sGco": 0.7151522,
    "sBco": 0.0721750,
    "normBG": 0.56,
    "normTXT": 0.57,
    "revTXT": 0.62,
    "revBG": 0.65,
    "blkThrs": 0.022,
    "blkClmp": 1.414,
    "scaleBoW": 1.14,
    "scaleWoB": 1.14,
    "loBoWoffset": 0.027,
    "deltaYmin": 0.0005,
}


def data_color(
    self: GTSelf,
    columns: SelectExpr = None,
    rows: RowSelectExpr = None,
    palette: str | list[str] | None = None,
    domain: (
        list[str]
        | list[int]
        | list[float]
        | list[date]
        | list[datetime]
        | list[time]
        | list[timedelta]
        | None
    ) = None,
    midpoint: float | str | date | time | timedelta | None = None,
    na_color: str | None = None,
    alpha: float | None = None,
    reverse: bool = False,
    autocolor_text: bool = True,
    contrast_algo: ContrastAlgo = "apca",
    truncate: bool = False,
    fn: Callable[[list[Any]], list[str | None]] | None = None,
    direction: Literal["column", "row"] = "column",
) -> GTSelf:
    """
    Perform data cell colorization.

    Color lets readers take in the pattern of a column at a glance, picking out its high and low
    values, the categories it holds, or how far values are from a target, before they read any
    of the numbers. The [`data_color()`](`great_tables.GT.data_color`) method colors the background
    of body cells according to their values, so that with `palette=["white", "red"]` a column
    running from `0` to `100` goes from white at `0` to full red at `100`, with `50` in between
    (`"#FF9E81"`, since the colors between those of a palette are interpolated in the perceptually
    even CIELAB color space).

    Numeric columns are colored along a continuous gradient spanning their values, and string
    columns are treated as categories, with each one taking its own color from the palette. The
    `palette=` can be a list of colors (as hexadecimal values or color names) or the name of a
    ColorBrewer or viridis palette (like `"Blues"` or `"viridis"`), and `reverse=True` runs it the
    other way. By default the domain of each column is the range of its values, and `domain=` sets
    one explicitly, which is the way to color several columns on the same scale. Values outside of
    the domain and missing values are given the `na_color=` color (gray, `"#808080"`, by default),
    unless `truncate=True` gives values outside of the domain the color at the nearest end.
    `midpoint=` centers the colors on a value like `0`, and `direction="row"` computes the colors
    across each row rather than down each column.

    The text of each colored cell is recolored as well, in black or white, whichever has the better
    contrast with the background color (as judged by the APCA algorithm, or by the WCAG one with
    `contrast_algo="wcag"`). This can be turned off with `autocolor_text=False`, and `alpha=` makes
    the background colors partly transparent. For complete control over the mapping of values to
    colors, a function can be given to `fn=`, and the
    [`col_numeric()`](`great_tables.col_numeric`), [`col_bin()`](`great_tables.col_bin`), and
    [`col_factor()`](`great_tables.col_factor`) helpers create such functions for gradients, bins,
    and categories.

    The colors are applied as cell styles, like those of
    [`tab_style()`](`great_tables.GT.tab_style`), so when both methods set the background color of
    a cell, the one called last is used. Styles aren't yet supported in LaTeX output, where the
    cells aren't colored. The
    [*Colorizing with Data*](../user-guide/colorizing-with-data.qmd) page of the **User Guide**
    shows every palette and goes through each of these options.

    Parameters
    ----------
    columns
        The columns to target. Can either be a single column name or a series of column names
        provided in a list.
    rows
        In conjunction with `columns=`, we can specify which rows should be colored. By default,
        all rows in the targeted columns will be colored. Alternatively, we can supply a row index,
        a list of row indices, a Narwhals expression such as `nw.col("x") > 0`, or (for Polars
        DataFrames) a Polars expression such as `pl.col("x") > 0`.
    palette
        The color palette to use. This should be a list of colors (e.g., `["#FF0000", "#00FF00",
        "#0000FF"]`). A ColorBrewer palette could also be used, just supply the name (reference
        available in the *Color palette access from ColorBrewer* section). A single color (e.g.,
        `"lightgreen"`) is given to every value, other than those that take the `na_color=` color
        (missing values and values outside of the `domain=`, except numeric and temporal values with
        `truncate=True`). If `None`, then a default palette will be used. Colors for values between
        those of the palette are interpolated in the CIELAB color space, giving the same colors as
        R's gt.
    domain
        The domain of values to use for the color scheme. This can be a list of floats, integers, or
        strings, or of two dates, datetimes, times or durations for a column of these (where all but
        durations can also be ISO 8601 strings, like `"2024-05-01"`). If `None`, then the domain
        will be inferred from the data values (see the *How column values are mapped to colors*
        section for details).
    midpoint
        A value to center the color scale on, for numeric columns (e.g., `0` for values that
        represent a change) and for columns of dates, datetimes, times or durations (e.g., a due
        date, which can be an ISO 8601 string like `"2024-05-01"`). The midpoint receives the color
        at the center of the palette, which makes this most useful with a diverging palette like
        `["red", "white", "green"]` or `"RdBu"`. If `domain=` is `None`, then the domain is made
        symmetric around the midpoint so that values equally far from it on either side are equally
        strong in color. If `domain=` is supplied, then each side of the midpoint is scaled
        separately to its end of the domain (and the midpoint must lie within the domain). See the
        *Centering colors on a midpoint* section for details.
    na_color
        The color to use for missing values. If `None`, then the default color (`"#808080"`) will be
        used.
    alpha
        An optional, fixed alpha transparency value that will be applied to all color palette
        values.
    reverse
        Should the colors computed operate in the reverse order? If `True` then colors that normally
        change from red to blue will change in the opposite direction.
    autocolor_text
        Whether or not to automatically color the text of the data values. If `True`, then the text
        will be colored according to the background color of the cell.
    contrast_algo
        The color contrast algorithm to use when `autocolor_text=True`. By default this is
        `"apca"` (Accessible Perceptual Contrast Algorithm) and the alternative to this is
        `"wcag"` (Web Content Accessibility Guidelines). The chosen algorithm determines whether
        light or dark text provides better contrast against each cell's background color.
    truncate
        If `True`, then any values that fall outside of the domain will be truncated to the
        minimum or maximum value of the domain (will have the same color). If `False`, then any
        values that fall outside of the domain will be set to `NaN` and will follow the `na_color=`
        color.
    fn
        A color-mapping function. The function should take a list of data values (from a single
        column, or from a single row with `direction="row"`) as input and return a list of colors of
        the same length. Each color may be a hexadecimal color value (e.g., `"#FF0000"`) or a color
        name (e.g., `"red"`). All values are passed to the function, including missing values (as
        `None`), so the function must handle those itself. Any position where the function returns
        `None` receives the `na_color=` color. If a function is supplied, then the `palette=`,
        `domain=`, `reverse=`, `truncate=`, and `midpoint=` arguments are ignored. The `alpha=`,
        `autocolor_text=`, and `contrast_algo=` arguments still apply to the returned colors. The
        [`col_numeric()`](`great_tables.col_numeric`), [`col_bin()`](`great_tables.col_bin`), and
        [`col_factor()`](`great_tables.col_factor`) helpers create ready-made color-mapping
        functions that can be supplied here.
    direction
        Should the color computations be performed column-wise or row-wise? By default this is
        `"column"` and the colors are computed down each targeted column. With `"row"`, the colors
        are computed across each targeted row instead, using the values of that row in the
        targeted columns (so each row has its own domain when the domain is inferred).

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    How column values are mapped to colors
    --------------------------------------
    Without `fn=`, each targeted column is mapped to colors in one of two ways, depending on the
    values it contains (missing values are set aside first):

    - numeric values (integers, floats, and `Decimal` values) are spread along the palette as a
    continuous gradient, from the lowest value in the domain to the highest
    - dates, datetimes, times and durations are spread along the palette in the same way, from the
    earliest (or shortest) to the latest (or longest)
    - string values (including categorical columns) are treated as categories, with each one
    taking its own color from the palette: the palette's colors in order, when there are no more
    categories than colors and the palette is a list of colors, the default palette or a
    qualitative ColorBrewer palette (like `"Set2"`), and otherwise colors spread evenly along the
    palette (so a sequential, diverging or viridis palette, like `"Blues"`, is used from end to end)

    Columns of any other type (e.g., lists) or with a mix of types will raise an error. To color
    these, supply a color-mapping function to `fn=` (see the *Custom color-mapping functions*
    section). Some further details on how values are handled:

    - missing values (`None`, `NaN`, and `pd.NA`) always receive the `na_color=` color
    - booleans are treated as numbers, so `True` takes the high end of the palette and `False` the
    low end
    - an inferred numeric domain spans the finite values only; any infinite values are given the
    color at the matching end of the palette (with a supplied `domain=`, infinite values are treated
    like any other value outside of the domain, following the `truncate=` setting)
    - an inferred categorical domain lists the categories in the order they first appear in the
    column, except for ordered categorical columns (an ordered Pandas `Categorical` or a Polars
    `Enum`), where the declared levels are used in their declared order (this includes any levels
    that don't appear in the data, so colors stay consistent no matter which `rows=` are colored)

    Supplying `domain=` overrides any of the inferred domains described above.

    With `direction="row"`, all of this applies to the values of each targeted row (across the
    targeted columns) instead of to each column. An inferred categorical domain then lists the
    categories in the order they first appear in the row.

    Centering colors on a midpoint
    ------------------------------
    For numeric values that are naturally centered on some value (changes centered on `0`, ratios
    centered on `1`, scores centered on a target), the `midpoint=` argument pins that value to the
    center color of the palette. How the rest of the values map to colors depends on whether
    `domain=` is supplied. As an example, suppose a column spans from `-2` to `10` and we use
    `palette=["red", "white", "green"]` with `midpoint=0`:

    - without `domain=`, the domain becomes symmetric around the midpoint (here, `[-10, 10]`), so
    `10` is fully green while `-2` is only a pale red: the strength of a color reflects the distance
    from the midpoint, the same on both sides
    - with `domain=[-2, 10]`, each side of the midpoint is scaled separately, so `-2` is fully red
    and `10` is fully green (this is how three-color scales work in spreadsheet software, where both
    sides always use their full range of colors)

    For finer control (such as pinning every palette color to a specific value, or to a percentage
    of the way through the range of values), use `fn=col_numeric(stops=...)` (see
    [`col_numeric()`](`great_tables.col_numeric`)).

    Color palette access from ColorBrewer and viridis
    -------------------------------------------------
    All palettes from the ColorBrewer package can be accessed by providing the palette name in
    `palette=`. There are 35 available palettes:

    |    | Palette Name      | Colors  | Category    | Colorblind Friendly |
    |----|-------------------|---------|-------------|---------------------|
    | 1  | `"BrBG"`          | 11      | Diverging   | Yes                 |
    | 2  | `"PiYG"`          | 11      | Diverging   | Yes                 |
    | 3  | `"PRGn"`          | 11      | Diverging   | Yes                 |
    | 4  | `"PuOr"`          | 11      | Diverging   | Yes                 |
    | 5  | `"RdBu"`          | 11      | Diverging   | Yes                 |
    | 6  | `"RdYlBu"`        | 11      | Diverging   | Yes                 |
    | 7  | `"RdGy"`          | 11      | Diverging   | No                  |
    | 8  | `"RdYlGn"`        | 11      | Diverging   | No                  |
    | 9  | `"Spectral"`      | 11      | Diverging   | No                  |
    | 10 | `"Dark2"`         | 8       | Qualitative | Yes                 |
    | 11 | `"Paired"`        | 12      | Qualitative | Yes                 |
    | 12 | `"Set1"`          | 9       | Qualitative | No                  |
    | 13 | `"Set2"`          | 8       | Qualitative | Yes                 |
    | 14 | `"Set3"`          | 12      | Qualitative | No                  |
    | 15 | `"Accent"`        | 8       | Qualitative | No                  |
    | 16 | `"Pastel1"`       | 9       | Qualitative | No                  |
    | 17 | `"Pastel2"`       | 8       | Qualitative | No                  |
    | 18 | `"Blues"`         | 9       | Sequential  | Yes                 |
    | 19 | `"BuGn"`          | 9       | Sequential  | Yes                 |
    | 20 | `"BuPu"`          | 9       | Sequential  | Yes                 |
    | 21 | `"GnBu"`          | 9       | Sequential  | Yes                 |
    | 22 | `"Greens"`        | 9       | Sequential  | Yes                 |
    | 23 | `"Greys"`         | 9       | Sequential  | Yes                 |
    | 24 | `"Oranges"`       | 9       | Sequential  | Yes                 |
    | 25 | `"OrRd"`          | 9       | Sequential  | Yes                 |
    | 26 | `"PuBu"`          | 9       | Sequential  | Yes                 |
    | 27 | `"PuBuGn"`        | 9       | Sequential  | Yes                 |
    | 28 | `"PuRd"`          | 9       | Sequential  | Yes                 |
    | 29 | `"Purples"`       | 9       | Sequential  | Yes                 |
    | 30 | `"RdPu"`          | 9       | Sequential  | Yes                 |
    | 31 | `"Reds"`          | 9       | Sequential  | Yes                 |
    | 32 | `"YlGn"`          | 9       | Sequential  | Yes                 |
    | 33 | `"YlGnBu"`        | 9       | Sequential  | Yes                 |
    | 34 | `"YlOrBr"`        | 9       | Sequential  | Yes                 |
    | 35 | `"YlOrRd"`        | 9       | Sequential  | Yes                 |

    We can also use the *viridis* and associated color palettes by providing to `palette=` any of
    the following string values: `"viridis"`, `"plasma"`, `"inferno"`, `"magma"`, or `"cividis"`.
    The colors of every palette are shown in the
    [*Named Palettes*](../user-guide/colorizing-with-data.qmd#named-palettes) section of the
    **User Guide**.

    Custom color-mapping functions
    ------------------------------
    When the built-in mapping (a palette spread across a domain) isn't what you need, you can
    supply your own color-mapping function to `fn=`. This gives complete control over how values
    become colors. Here's how such a function is used:

    - it's called once per targeted column, receiving a list of that column's values (only for the
    rows selected by `rows=`, in table order); with `direction="row"`, it's called once per
    targeted row instead, receiving that row's values in the targeted columns
    - it must return a list of colors of the same length, where each color is a hexadecimal value
    (`"#RRGGBB"`, `"#RRGGBBAA"`, or the short `"#RGB"` form) or a CSS/X11 color name
    - missing values are included in the list as `None` (`NaN`, `NaT`, and `pd.NA` are converted),
    so the function must handle them
    - returning `None` at any position gives that cell the `na_color=` color, which is the easiest
    way to deal with missing values
    - columns of any type can be colored (e.g., lists), since the requirements of the built-in
    mapping don't apply

    When `fn=` is used, the `palette=`, `domain=`, `reverse=`, `truncate=`, and `midpoint=`
    arguments are ignored because the function takes over their roles. The `na_color=`, `alpha=`,
    `autocolor_text=`, and `contrast_algo=` arguments still apply to the colors that the function
    returns.

    Rather than writing a function from scratch, you can create one with these helpers (modeled on
    the color-mapping functions of the R **scales** package, which are commonly used with gt):

    - [`col_numeric()`](`great_tables.col_numeric`): a continuous gradient across a numeric domain,
    optionally with each palette color pinned to a specific value (or a percentage of the way
    through the range of values) with `stops=`
    - [`col_bin()`](`great_tables.col_bin`): numeric values cut into bins, with one color per bin
    - [`col_factor()`](`great_tables.col_factor`): one color per category, optionally with a fixed
    set of levels so colors stay consistent across tables

    Each helper accepts a palette in the same forms as `palette=` here (including ColorBrewer and
    viridis palette names). The numeric helpers also have their own `domain=` and `truncate=`
    arguments. Missing values, and values outside of the domain, give `None` by default, so the
    `na_color=` value given to `data_color()` is used for those cells. Because the helpers return
    ordinary functions, they can also be called inside your own function, for instance to compute a
    domain from the data before mapping it.

    Examples
    --------
    The `data_color()` method can be used without any supplied arguments to colorize a table. Let's
    do this with the `exibble` dataset:

    ```{python}
    from great_tables import GT
    from great_tables.data import exibble

    GT(exibble).data_color()
    ```

    What's happened is that `data_color()` applies background colors to all cells of every column
    with the palette of eight colors. Numeric columns will use 'numeric' methodology for color
    scaling whereas string-based columns will use the 'factor' methodology. The text color undergoes
    an automatic modification that maximizes contrast (since `autocolor_text=True` by default).

    We can target specific colors and apply color to just those columns. Let's do that and also
    supply `palette=` values of `"red"` and `"green"`.

    ```{python}
    GT(exibble).data_color(
        columns=["num", "currency"],
        palette=["red", "green"]
    )
    ```

    With those options in place we see that only the numeric columns `num` and `currency` received
    color treatments. Moreover, the palette colors were mapped to the lower and upper limits of the
    data in each column; interpolated colors were used for the values in between the numeric limits
    of the two columns.

    We can manually set the limits of the data with the `domain=` argument (which is preferable in
    most cases). Let's colorize just the currency column and set `domain=[0, 50]`. Any values that
    are either missing or lie outside of the domain will be colorized with the `na_color=` color
    (so we'll set that to `"lightgray"`).

    ```{python}
    GT(exibble).data_color(
        columns="currency",
        palette=["red", "green"],
        domain=[0, 50],
        na_color="lightgray"
    )
    ```

    For complete control over how values map to colors, we can supply a function to `fn=`. The
    function receives the list of values in a column (missing values included, as `None`) and must
    return a list of colors of the same length. Here, values in the `num` column are colored
    according to whether they are below or above `100`. Returning `None` for the missing value
    means that it gets the `na_color=` color:

    ```{python}
    def above_below_100(vals):
        return [None if x is None else "lightblue" if x < 100 else "orange" for x in vals]

    GT(exibble).data_color(
        columns="num",
        fn=above_below_100,
        na_color="lightgray"
    )
    ```

    A color-mapping function is also useful for highlighting the sign of values. Here, positive
    changes are colored green, negative changes orange, and zero values are left white. Because
    the function assigns its own color to the missing value, `na_color=` isn't needed:

    ```{python}
    import pandas as pd

    df = pd.DataFrame(
        {
            "region": ["North", "South", "East", "West", "Central"],
            "change": [12.5, -8.1, 0.0, 3.2, None],
        }
    )

    def sign_colors(vals):
        return [
            "#E0E0E0" if x is None else "#1B9E77" if x > 0 else "#D95F02" if x < 0 else "#FFFFFF"
            for x in vals
        ]

    (
        GT(df)
        .data_color(columns="change", fn=sign_colors)
        .fmt_number(columns="change", decimals=1, force_sign=True)
    )
    ```

    For a gradient that's centered on zero, rather than fixed colors, we can use `midpoint=0` with a
    diverging palette. Negative changes become increasingly red and positive changes increasingly
    green, the further they are from zero. Because no `domain=` is given, the domain is made
    symmetric around zero, so the largest decrease (`-8.1`) is a less intense red than the largest
    increase (`12.5`) is green:

    ```{python}
    (
        GT(df)
        .data_color(columns="change", palette=["#D7191C", "white", "#1A9641"], midpoint=0)
        .fmt_number(columns="change", decimals=1, force_sign=True)
    )
    ```

    The midpoint doesn't have to be zero, and it doesn't have to sit in the middle of the domain.
    Here, sales are shown as a fraction of a target, so the midpoint is `1`. Supplying a `domain=`
    means that each side of the midpoint is scaled separately: the colors go from red to white over
    the wide range from 50% of the target up to the target, and from white to green over the
    narrower range from the target up to 120% of it:

    ```{python}
    sales_df = pd.DataFrame(
        {
            "rep": ["Ana", "Ben", "Cai", "Dee", "Eli"],
            "pct_of_target": [0.62, 0.88, 1.0, 1.08, 1.17],
        }
    )

    (
        GT(sales_df)
        .data_color(
            columns="pct_of_target",
            palette=["#D7191C", "white", "#1A9641"],
            domain=[0.5, 1.2],
            midpoint=1,
        )
        .fmt_percent(columns="pct_of_target", decimals=0)
    )
    ```

    Colors are computed down each column by default. With `direction="row"`, they're computed
    across each row instead, which is useful when the values within a row are comparable but the
    rows are on different scales. Here, each region's quarterly sales are colored relative to that
    region's own lowest and highest quarter:

    ```{python}
    quarterly_df = pd.DataFrame(
        {
            "region": ["North", "South", "East"],
            "q1": [120, 45, 300],
            "q2": [135, 52, 280],
            "q3": [128, 61, 310],
            "q4": [150, 58, 295],
        }
    )

    GT(quarterly_df, rowname_col="region").data_color(palette="Blues", direction="row")
    ```

    To pin more than the midpoint, we can build the function with
    [`col_numeric()`](`great_tables.col_numeric`) and its `stops=` argument, which gives a value
    for each palette color. A stop can be a data value or a percentage of the way through the range
    of values in the column. Here, the lowest value is red, zero is white, and the highest value is
    green, so both sides use their full range of colors:

    ```{python}
    from great_tables import col_numeric

    (
        GT(df)
        .data_color(
            columns="change",
            fn=col_numeric(palette=["#D7191C", "white", "#1A9641"], stops=["0%", 0, "100%"]),
        )
        .fmt_number(columns="change", decimals=1, force_sign=True)
    )
    ```
    """

    _validate_contrast_algo(contrast_algo)

    if direction not in ("column", "row"):
        raise ValueError(f'`direction=` must be either "column" or "row", not {direction!r}.')

    # If no color is provided to `na_color`, use a light gray color as a default
    na_color = "#808080" if na_color is None else _html_color(colors=[na_color], alpha=alpha)[0]

    # Categories take the palette's colors in order, unless it's a named palette made to be spread
    # (a sequential, diverging or viridis one), as in R gt
    in_order = _palette_in_order(palette)

    # Resolve the palette to a list of hexadecimal color values
    palette = _resolve_palette(palette=palette, reverse=reverse, alpha=alpha)

    # A single color is used for every value: a gradient needs two, so it goes from it to itself
    one_color = len(palette) == 1
    if one_color:
        palette = palette * 2

    if midpoint is not None and fn is None:
        # (a string is a date, datetime or time in ISO 8601 form, and so are those of its domain)
        midpoint = cast("float | date | time | timedelta", _read_temporal(midpoint))
        if _temporal_kind(midpoint) is not None and domain is not None:
            domain = [_read_temporal(x) for x in domain]
        _numeric_domain(domain)
        _validate_midpoint(midpoint, domain=domain, allow_temporal=True)

    # Get the internal data table
    data_table = self._tbl_data

    # Get the targeted columns; with no `columns=`, these are all of the columns in the table body
    # (the stub and row group columns are excluded, as in R gt)
    columns_resolved = resolve_cols_c(data=self, expr=columns)

    row_res = resolve_rows_i(self, rows)
    row_pos = [name_pos[1] for name_pos in row_res]

    # The styles are collected and added to the table once, as copying the table for each cell takes
    # time that grows with the square of the number of cells
    color_styles: list[StyleInfo] = []

    # Build the CIELAB gradient once for this call rather than per column or per row
    base_gradient = GradientPalette(colors=palette) if fn is None and len(palette) >= 2 else None

    def map_colors(vals: list[Any], column: str | None = None, row: int | None = None) -> list[str]:
        return _map_data_colors(
            vals,
            column=column,
            row=row,
            data_table=data_table,
            palette=palette,
            domain=domain,
            midpoint=cast("float | date | time | timedelta | None", midpoint),
            na_color=na_color,
            alpha=alpha,
            truncate=truncate,
            fn=fn,
            in_order=in_order,
            gradient=base_gradient,
        )

    if direction == "column":
        # For each column targeted, get the data values as a new list object and color them
        for col in columns_resolved:
            # This line handles both pandas and polars dataframes
            column_vals = to_list(get_rows(data_table[col], indexes=row_pos))

            color_vals = map_colors(column_vals, column=col)

            color_styles += _get_data_color_styles(
                cells=[(col, i) for i in row_pos],
                color_vals=color_vals,
                autocolor_text=autocolor_text,
                contrast_algo=contrast_algo,
            )

    else:
        # For each row targeted, color the values across the targeted columns
        columns_vals = [
            to_list(get_rows(data_table[col], indexes=row_pos)) for col in columns_resolved
        ]

        for k, i in enumerate(row_pos):
            row_vals = [column_vals[k] for column_vals in columns_vals]

            color_vals = map_colors(row_vals, row=i)

            color_styles += _get_data_color_styles(
                cells=[(col, i) for col in columns_resolved],
                color_vals=color_vals,
                autocolor_text=autocolor_text,
                contrast_algo=contrast_algo,
            )

    gt_obj = self._replace(_styles=[*self._styles, *color_styles])

    # Keep how the columns were colored where their colors depend on the rows colored, so that an
    # interactive table can color them again from the rows it shows (a single color doesn't)
    if (
        direction == "column"
        and domain is None
        and fn is None
        and not one_color
        and columns_resolved
        and row_pos
    ):
        info = DataColorInfo(
            columns=list(columns_resolved),
            rows=row_pos,
            palette=[color[:7] for color in palette],
            alpha="" if alpha is None else _float_to_hex(float(alpha)),
            midpoint=_temporal_number(midpoint),
            contrast_algo=contrast_algo if autocolor_text else None,
            last=gt_obj._styles[-1],
            in_order=in_order,
        )
        gt_obj = gt_obj._replace(_data_colors=[*gt_obj._data_colors, info])

    return gt_obj


def _map_data_colors(
    vals: list[Any],
    data_table: DataFrameLike,
    palette: list[str],
    domain: Sequence[Any] | None,
    midpoint: float | date | time | timedelta | None,
    na_color: str,
    alpha: float | None,
    truncate: bool,
    fn: Callable[[list[Any]], list[str | None]] | None,
    column: str | None = None,
    row: int | None = None,
    in_order: bool = True,
    gradient: GradientPalette | None = None,
) -> list[str]:
    """
    Map the values of a column (given by `column=`) or of a row (given by `row=`) to colors.

    With `in_order=True`, categories take the palette's colors in order (when there are no more
    of them than colors), and otherwise they're spread along the whole palette.
    """

    # Name the values in error messages
    label = f"column '{column}'" if column is not None else f"row {row}"

    # If a color-mapping function is provided, it determines the colors directly (bypassing
    # the palette, domain, and rescaling logic below)
    if fn is not None:
        # `fn=` gets every backend's missing value as None
        vals = [None if is_na(data_table, x) else x for x in vals]
        return _apply_color_fn(fn=fn, label=label, vals=vals, na_color=na_color, alpha=alpha)

    # Set a flag to indicate whether or not the domain should be calculated automatically
    autocalc_domain = domain is None

    # Convert any `Decimal` values to floats so that they can be scaled like other numbers
    vals = [float(x) if isinstance(x, Decimal) else x for x in vals]

    # Filter out NA values from `vals`
    filtered_vals = [x for x in vals if not is_na(data_table, x)]

    # Dates, datetimes, times and durations are scaled as numbers, along with the domain and the
    # midpoint (which have to be of the same kind)
    kinds = {_temporal_kind(x) for x in filtered_vals}
    if len(kinds) == 1:
        kind = kinds.pop()
        if kind is not None and domain is not None:
            domain = [_read_temporal(x) for x in domain]
        for bound in [*(domain or []), *([] if midpoint is None else [midpoint])]:
            if _temporal_kind(bound) != kind and not (kind is None and isinstance(bound, str)):
                raise TypeError(
                    f"`domain=` and `midpoint=` can't have {bound!r} for the values in {label}, "
                    f"which are {_KIND_NAMES[kind]}."
                )

        if kind is not None:
            vals = [None if is_na(data_table, x) else _temporal_number(x) for x in vals]
            filtered_vals = [x for x in vals if x is not None]
        domain = None if domain is None else [_temporal_number(x) for x in domain]

    center: float | None = _temporal_number(midpoint)

    # The methodology for domain calculation and rescaling depends on the values being:
    # (1) numeric (integers or floats), then the method should be 'numeric'
    # (2) strings, then the method should be 'factor'
    if filtered_vals and all(isinstance(x, (int, float)) for x in filtered_vals):
        numeric_domain = _numeric_domain(domain)

        if center is not None:
            # Pin the midpoint to the center of the palette (an inferred domain is made
            # symmetric around the midpoint, a supplied one is scaled separately on each side)
            present_vals = [None if is_na(data_table, x) else x for x in vals]
            stops, positions = _midpoint_stops(center, domain=numeric_domain, vals=present_vals)
            scaled_vals = _rescale_stops(
                present_vals, stops=stops, positions=positions, truncate=truncate
            )

        else:
            # If `domain` is not provided, then infer it from the data values
            if numeric_domain is None:
                numeric_domain = _get_domain_numeric(df=data_table, vals=vals)

            # Rescale only the non-NA values in `vals` to the range [0, 1]
            scaled_vals = _rescale_numeric(
                df=data_table, vals=vals, domain=numeric_domain, truncate=truncate
            )

        # Infinite values are left out of an inferred domain, so place them at either end of it
        if autocalc_domain:
            scaled_vals = [
                (1.0 if x > 0 else 0.0) if _is_infinite(x) else scaled
                for x, scaled in zip(vals, scaled_vals)
            ]

    elif all(isinstance(x, str) for x in filtered_vals):
        # (all-missing values also land here, and that's fine to color with `na_color=`)
        if midpoint is not None and filtered_vals:
            raise ValueError(
                f"`midpoint=` can only be used with numeric columns, but {label} contains string "
                "values."
            )

        # If `domain` is not provided, then infer it from the data values
        # (for ordered categorical columns, use the declared levels instead)
        factor_domain: Sequence[object] | None = domain
        if factor_domain is None:
            levels = _get_column_levels(data_table, column) if column is not None else None
            factor_domain = levels or _get_domain_factor(df=data_table, vals=vals)

        # Clip the palette to the number of categories so that each category takes its own
        # color from the palette, as `col_factor()` does (a single category takes the first
        # color, and the gradient needs two)
        if in_order and factor_domain and len(palette) > len(factor_domain):
            palette = palette[: max(len(factor_domain), 2)]
            gradient = None

        # Rescale only the non-NA values in `vals` to the range [0, 1]
        scaled_vals = _rescale_factor(
            df=data_table, vals=vals, domain=factor_domain, palette=palette
        )

    elif column is not None:
        raise ValueError(
            f"Invalid column type provided ({column}). Please ensure that all columns are either "
            "numeric, strings, dates, datetimes, times or durations."
        )

    else:
        raise ValueError(
            f'Invalid values in {label}. With `direction="row"`, please ensure that the targeted '
            "columns are either all numeric, all strings, or all of the same type of date or time."
        )

    # Replace NA values in `scaled_vals` with `None`
    scaled_vals = [None if is_na(data_table, x) else x for x in scaled_vals]

    # Reuse the prebuilt color scale function when the palette was not clipped
    color_scale_fn = gradient if gradient is not None else GradientPalette(colors=palette)

    # Call the color scale function on the scaled values to get a list of colors
    color_vals = color_scale_fn(scaled_vals)

    # `alpha=` replaces the alpha interpolated from the palette, so reapply it to the interpolated
    # colors (skipping `None` entries, which stand in for NA values); a fully transparent color (a
    # `"transparent"` end of the palette) stays transparent
    if alpha is not None:
        not_na_idx = [i for i, x in enumerate(color_vals) if x is not None]
        not_na_colors = [x for x in color_vals if x is not None]
        not_na_vals = _html_color(colors=not_na_colors, alpha=alpha)
        for i, val in zip(not_na_idx, not_na_vals):
            color_vals[i] = val

    # Replace 'None' values in `color_vals` with the `na_color=` color
    return [na_color if x is None else x for x in color_vals]


def _palette_in_order(palette: str | list[str] | None) -> bool:
    """
    Whether categories take the colors of `palette` in order: they do for a list of colors, the
    default palette and the qualitative ColorBrewer palettes, and are spread along the sequential,
    diverging and viridis palettes (as R gt has them, from `brewer.pal(n)` and `viridis(n)`).
    """
    if not isinstance(palette, str) or palette not in ALL_PALETTES:
        return True
    return COLORBREWER_PALETTE_KINDS.get(palette, ("Sequential", True))[0] == "Qualitative"


def _resolve_palette(
    palette: str | list[str] | None,
    reverse: bool = False,
    alpha: float | None = None,
) -> list[str]:
    """
    Resolve a palette specification to a list of hexadecimal color values.

    A value of `None` gives the default palette. A string is first checked against the names of
    the ColorBrewer and viridis palettes; if it isn't one of those, it's treated as a single color.
    """

    # If palette is not provided, use a default palette
    if palette is None:
        palette = DEFAULT_PALETTE
    elif isinstance(palette, str):
        # Check if the `palette` value refers to a ColorBrewer or viridis palette
        # and, if it is, then convert it to a list of hexadecimal color values; otherwise,
        # convert it to a list (this assumes that the value is a single color)
        palette = ALL_PALETTES.get(palette, [palette])

    # Reverse the palette if `reverse` is set to `True`
    if reverse:
        palette = palette[::-1]

    # Standardize values in `palette` to hexadecimal color values
    return _html_color(colors=list(palette), alpha=alpha)


def _get_data_color_styles(
    cells: list[tuple[str, int]],
    color_vals: list[str],
    autocolor_text: bool,
    contrast_algo: ContrastAlgo,
) -> list[StyleInfo]:
    # For every color value in `color_vals`, make the style that fills the corresponding cell (given
    # as a column name and a row index), as `tab_style()` does with `loc.body()`
    color_styles: list[StyleInfo] = []

    for (col, i), color_val in zip(cells, color_vals):
        styles: list[CellStyle]
        if autocolor_text:
            fgnd_color = _ideal_fgnd_color(bgnd_color=color_val, algo=contrast_algo)
            styles = [text(color=fgnd_color), fill(color=color_val)]
        else:
            styles = [_FillWithoutContrastText(color=color_val)]

        color_styles.append(
            StyleInfo(locname=body(columns=col, rows=[i]), colname=col, rownum=i, styles=styles)
        )

    return color_styles


def _apply_color_fn(
    fn: Callable[[list[Any]], list[str | None]],
    label: str,
    vals: list[Any],
    na_color: str,
    alpha: float | None,
) -> list[str]:
    """
    Map column (or row) values to colors with a user-supplied color-mapping function.

    All values in `vals=` (including missing values) are passed to `fn=`, as in gt. Any positions
    where `fn=` returns `None` receive the `na_color=` color. All other colors are normalized to
    hexadecimal values (with `alpha=` applied, if provided).
    """

    fn_colors = list(fn(vals))

    if len(fn_colors) != len(vals):
        raise ValueError(
            f"The function supplied to `fn=` returned {len(fn_colors)} colors for {label} "
            f"but {len(vals)} were expected. The function must return a list of "
            "colors with the same length as its input."
        )

    for color in fn_colors:
        if color is not None and not isinstance(color, str):
            raise TypeError(
                "The function supplied to `fn=` must return colors as strings (or `None`), "
                f"but returned a value of type {type(color).__name__} for {label}."
            )

    color_vals = [na_color] * len(vals)

    # Normalize the returned colors (skipping `None` entries, which get the `na_color=` color)
    mapped = [(i, color) for i, color in enumerate(fn_colors) if color is not None]

    if mapped:
        normalized = _html_color(colors=[color for _, color in mapped], alpha=alpha)

        for (i, _), color in zip(mapped, normalized):
            color_vals[i] = color

    return color_vals


def _validate_contrast_algo(algo: str) -> None:
    if algo not in ("apca", "wcag"):
        raise ValueError(f'`contrast_algo=` must be either "apca" or "wcag", not {algo!r}.')


def _ideal_fgnd_color(
    bgnd_color: str,
    light: str = "#FFFFFF",
    dark: str = "#000000",
    algo: ContrastAlgo = "apca",
) -> str:
    _validate_contrast_algo(algo)

    if type(bgnd_color) is str and type(light) is str and type(dark) is str and type(algo) is str:
        return _ideal_fgnd_color_cached(bgnd_color, light, dark, algo)

    return _compute_ideal_fgnd_color(bgnd_color, light, dark, algo)


@lru_cache(maxsize=4096)
def _ideal_fgnd_color_cached(
    bgnd_color: str,
    light: str,
    dark: str,
    algo: ContrastAlgo,
) -> str:
    return _compute_ideal_fgnd_color(bgnd_color, light, dark, algo)


def _compute_ideal_fgnd_color(
    bgnd_color: str,
    light: str,
    dark: str,
    algo: ContrastAlgo,
) -> str:
    # Compose alpha value from hexadecimal color value in `bgnd_color=`
    bgnd_color = _alpha_composite_with_white(bgnd_color)
    bgnd_rgb = _hex_to_rgb(hex_color=bgnd_color)
    dark_rgb = _hex_to_rgb(hex_color=dark)
    light_rgb = _hex_to_rgb(hex_color=light)

    if algo == "apca":
        # The APCA contrast value is signed (its sign reflects polarity) so `abs()` is used below
        bgnd_lum = _relative_luminance_apca(rgb=bgnd_rgb)
        contrast_dark = _get_apca_contrast_from_luminance(
            txt_lum=_relative_luminance_apca(rgb=dark_rgb), bgnd_lum=bgnd_lum
        )
        contrast_light = _get_apca_contrast_from_luminance(
            txt_lum=_relative_luminance_apca(rgb=light_rgb), bgnd_lum=bgnd_lum
        )
    else:
        bgnd_lum = _relative_luminance(rgb=bgnd_rgb)
        dark_lum = _relative_luminance(rgb=dark_rgb)
        light_lum = _relative_luminance(rgb=light_rgb)
        contrast_dark = (max(dark_lum, bgnd_lum) + 0.05) / (min(dark_lum, bgnd_lum) + 0.05)
        contrast_light = (max(light_lum, bgnd_lum) + 0.05) / (min(light_lum, bgnd_lum) + 0.05)

    return dark if abs(contrast_dark) >= abs(contrast_light) else light


def _alpha_composite_with_white(color: str) -> str:
    """
    Alpha composite a color with white background

    Parameters
    ----------
    color : str
        Hexadecimal color value, either #RRGGBB or #RRGGBBAA format

    Returns
    -------
    str
        Composited color in #RRGGBB format
    """

    # If no alpha channel, return as-is
    if len(color) != 9:
        return color

    # Extract RGB and alpha components
    r = int(color[1:3], 16)
    g = int(color[3:5], 16)
    b = int(color[5:7], 16)
    alpha = int(color[7:9], 16) / 255.0

    # White background (255, 255, 255) with full opacity
    white_r, white_g, white_b = 255, 255, 255

    # Apply alpha compositing formula: cr = cf * af + cb * ab * (1 - af)
    result_r = int(r * alpha + white_r * (1 - alpha))
    result_g = int(g * alpha + white_g * (1 - alpha))
    result_b = int(b * alpha + white_b * (1 - alpha))

    # Clamp values to [0, 255] range
    result_r = max(0, min(255, result_r))
    result_g = max(0, min(255, result_g))
    result_b = max(0, min(255, result_b))

    # Convert back to hex format
    return rgb_to_hex((result_r, result_g, result_b)).upper()


def _get_wcag_contrast_ratio(color_1: str, color_2: str) -> float:
    """
    Calculate the WCAG contrast ratio between two colors.

    Parameters
    ----------
    color_1
        The first color.
    color_2
        The second color.

    Returns
    -------
    float
        The WCAG contrast ratio between the two colors.
    """

    # Convert the colors to RGB values
    rgb_1 = _hex_to_rgb(hex_color=color_1)
    rgb_2 = _hex_to_rgb(hex_color=color_2)

    # Calculate the relative luminance values for each color
    l_1 = _relative_luminance(rgb=rgb_1)
    l_2 = _relative_luminance(rgb=rgb_2)

    # Calculate the contrast ratio between the two colors
    contrast_ratio = (max(l_1, l_2) + 0.05) / (min(l_1, l_2) + 0.05)

    return contrast_ratio


def _get_apca_contrast(txt_color: str, bgnd_color: str) -> float:
    """
    Calculate the APCA lightness contrast (Lc) of text overlaid on a background color.

    Parameters
    ----------
    txt_color
        The text (foreground) color.
    bgnd_color
        The background color.

    Returns
    -------
    float
        The Lc contrast value, which lies roughly in the range of -108 to 106. Positive values
        indicate dark text on a light background whereas negative values indicate light text on a
        dark background.
    """

    txt_lum = _relative_luminance_apca(rgb=_hex_to_rgb(hex_color=txt_color))
    bgnd_lum = _relative_luminance_apca(rgb=_hex_to_rgb(hex_color=bgnd_color))

    return _get_apca_contrast_from_luminance(txt_lum=txt_lum, bgnd_lum=bgnd_lum)


def _get_apca_contrast_from_luminance(txt_lum: float, bgnd_lum: float) -> float:
    c = _APCA_COEFFS

    # If the luminance difference between background and text is nearly the same, treat that
    # as zero contrast
    if abs(bgnd_lum - txt_lum) < c["deltaYmin"]:
        return 0.0

    if bgnd_lum > txt_lum:
        # Normal polarity: dark text on a light background
        ratio = (math.pow(bgnd_lum, c["normBG"]) - math.pow(txt_lum, c["normTXT"])) * c["scaleBoW"]
        ratio = 0.0 if ratio < 0.1 else ratio - c["loBoWoffset"]
    else:
        # Reverse polarity: light text on a dark background
        ratio = (math.pow(bgnd_lum, c["revBG"]) - math.pow(txt_lum, c["revTXT"])) * c["scaleWoB"]
        ratio = 0.0 if ratio > -0.1 else ratio + c["loBoWoffset"]

    return ratio * 100


def _relative_luminance_apca(rgb: RGBColor) -> float:
    """
    Calculate the APCA screen luminance (Y) of an RGB color.

    Parameters
    ----------
    rgb
        The RGB color.

    Returns
    -------
    float
        The screen luminance, with a soft clamp applied to very dark colors.
    """

    c = _APCA_COEFFS

    r, g, b = (math.pow(x / 255, c["mainTRC"]) for x in rgb)
    lum = r * c["sRco"] + g * c["sGco"] + b * c["sBco"]

    # Soft clamp near-black colors
    if lum <= c["blkThrs"]:
        lum += math.pow(c["blkThrs"] - lum, c["blkClmp"])

    return lum


def _relative_luminance(rgb: RGBColor) -> float:
    """
    Calculate the relative luminance of an RGB color.

    Parameters
    ----------
    rgb
        The RGB color.

    Returns
    -------
    float
        The relative luminance.
    """

    # Convert the RGB values to the sRGB color space
    srgb = [_srgb(x=x) for x in rgb]

    # Calculate the relative luminance
    relative_luminance = 0.2126 * srgb[0] + 0.7152 * srgb[1] + 0.0722 * srgb[2]

    return relative_luminance


def _srgb(x: int) -> float:
    """
    Convert an integer to the sRGB color space.

    Parameters
    ----------
    x
        The integer to convert.

    Returns
    -------
    float
        The converted value.
    """

    x_frac = x / 255

    x_frac = x_frac / 12.92 if x_frac <= 0.03928 else math.pow((x_frac + 0.055) / 1.055, 2.4)

    return x_frac


def _rescale_numeric(
    df: DataFrameLike,
    vals: Sequence[float | None],
    domain: Sequence[float],
    truncate: bool = False,
) -> list[float | None]:
    """
    Rescale numeric values

    Rescale the numeric values in `vals=` to the range [0, 1] using the domain provided.
    """

    # Get the minimum and maximum values from `domain`
    domain_min, domain_max = domain

    # Get the range of values in `domain`
    domain_range = domain_max - domain_min

    if domain_range == 0:
        # In the case where the domain range is 0, all scaled values in `vals` will be `0`
        return [0.0 if not is_na(df, x) else x for x in vals]

    # Rescale the values in `vals` to the range [0, 1], pass through NA values
    scaled: list[float | None] = [
        None if x is None or is_na(df, x) else (x - domain_min) / domain_range for x in vals
    ]

    min_val, max_val = (0, 1) if truncate else (None, None)

    return [None if x is None else min_val if x < 0 else max_val if x > 1 else x for x in scaled]


# The kinds of `_temporal_kind()`, in words
_KIND_NAMES = {
    None: "numbers or strings",
    "naive": "dates or datetimes without a time zone",
    "aware": "datetimes with a time zone",
    "time": "times",
    "duration": "durations",
}


def _temporal_kind(x: Any) -> str | None:
    """The kind of a date, datetime, time or duration, or `None` for any other value (as a missing
    one, `NaT`). Values of the same kind can be compared."""
    if isinstance(x, datetime) and x == x:
        return "naive" if x.utcoffset() is None else "aware"
    if isinstance(x, date) and x == x:
        return "naive"
    if isinstance(x, time):
        return "time"
    if isinstance(x, timedelta) and x == x:
        return "duration"
    return None


def _read_temporal(x: Any) -> Any:
    """The date, datetime or time that a string has in ISO 8601 form. Other values are kept, as is a
    string that has none."""
    if isinstance(x, str) and ("-" in x or ":" in x):
        for read in (datetime.fromisoformat, time.fromisoformat):
            try:
                return read(x)
            except ValueError:
                pass
    return x


def _temporal_number(x: Any) -> Any:
    """A date, datetime, time or duration as a number of seconds. Other values are kept."""
    if _temporal_kind(x) is None:
        return x
    if isinstance(x, datetime):
        epoch = datetime(1970, 1, 1, tzinfo=None if x.utcoffset() is None else timezone.utc)
        return (x - epoch).total_seconds()
    if isinstance(x, date):
        return float((x - date(1970, 1, 1)).days * 86400)
    if isinstance(x, time):
        return x.hour * 3600 + x.minute * 60 + x.second + x.microsecond / 1e6
    if isinstance(x, timedelta):
        return x.total_seconds()
    return x


def _numeric_domain(domain: Sequence[Any] | None) -> list[float] | None:
    """Get the `domain=` of numeric values, which can't contain strings."""
    if domain is None:
        return None

    numbers: list[float] = [x for x in domain if not isinstance(x, str)]
    if len(numbers) < len(domain):
        raise TypeError(
            "`domain=` must contain numbers to color numeric values or to use `midpoint=`, not "
            f"strings: {domain!r}."
        )

    return numbers


def _validate_midpoint(
    midpoint: Any, domain: Sequence[Any] | None, allow_temporal: bool = False
) -> None:
    # (dates and times are compared as numbers)
    number = _temporal_number(midpoint) if allow_temporal else midpoint
    if (
        isinstance(number, bool)
        or not isinstance(number, (int, float))
        or isinf(number)
        or isnan(number)
    ):
        raise ValueError(f"`midpoint=` must be a finite number, not {midpoint!r}.")

    if domain is None:
        return

    if allow_temporal:
        kind = _temporal_kind(midpoint)
        if any(_temporal_kind(x) != kind for x in domain if not isinstance(x, str)):
            raise TypeError(
                f"`midpoint=` ({midpoint!r}) must be of the same type as `domain=` ({domain!r})."
            )

    lower, upper = (_temporal_number(x) for x in domain)
    if not lower <= number <= upper:
        raise ValueError(
            f"`midpoint=` ({midpoint!r}) must lie within the range of `domain=` ({domain!r})."
        )


def _midpoint_stops(
    midpoint: float, domain: list[float] | None, vals: list[float | None]
) -> tuple[list[float], list[float]]:
    """
    Get the stops (data values) and palette positions for a scale centered on `midpoint=`.

    The midpoint takes the center of the palette (position `0.5`) and the ends of the domain take
    the ends of the palette. Without a `domain=`, the domain is made symmetric around the midpoint,
    reaching as far as the furthest finite value in `vals=` (which may contain `None` values).
    """

    if domain is None:
        finite = [x for x in vals if x is not None and not _is_infinite(x)]
        extent = max((abs(x - midpoint) for x in finite), default=0)
        domain = [midpoint - extent, midpoint + extent]

    stops = [domain[0], midpoint, domain[1]]
    positions = [0.0, 0.5, 1.0]

    # Drop any ends of the domain that coincide with the midpoint, so that the midpoint itself
    # always resolves to the center of the palette
    keep = [i for i in range(3) if i == 1 or stops[i] != midpoint]

    return [stops[i] for i in keep], [positions[i] for i in keep]


def _rescale_stops(
    vals: list[float | None], stops: list[float], positions: list[float], truncate: bool = False
) -> list[float | None]:
    """
    Rescale numeric values to palette positions in the range [0, 1] with piecewise-linear stops.

    Each value in `stops=` (a non-decreasing list of data values) is pinned to the palette position
    at the same index in `positions=`, and values in between are linearly interpolated. A value
    that exactly matches a repeated stop takes the position of the last of those stops. Values
    outside of the outermost stops give `None` (unless `truncate=True`, which moves them to the
    nearest outermost stop), as do `None` values in `vals=`.
    """

    lo, hi = stops[0], stops[-1]

    scaled: list[float | None] = []

    for x in vals:
        if x is None:
            scaled.append(None)
            continue

        if truncate:
            x = min(max(x, lo), hi)

        if x < lo or x > hi:
            scaled.append(None)
            continue

        # The number of stops at or below `x` (at least 1, since `x >= lo`)
        i = bisect_right(stops, x)

        if stops[i - 1] == x:
            scaled.append(positions[i - 1])
        else:
            frac = (x - stops[i - 1]) / (stops[i] - stops[i - 1])
            scaled.append(positions[i - 1] + frac * (positions[i] - positions[i - 1]))

    return scaled


# Exact types where equal values always share a hash, so dict/set lookup matches `==`
_SAFE_HASH_TYPES = (str, int, float, bool, date, type(None))


def _rescale_factor(
    df: DataFrameLike, vals: Sequence[str | None], domain: Sequence[object], palette: list[str]
) -> list[float | None]:
    """
    Rescale factor values

    Rescale the factor values in `vals=` to the range [0, 1] using the domain provided.
    """

    domain_length = len(domain)
    palette_length = len(palette)

    if domain_length <= palette_length:
        # If the length of `domain` is less than or equal to the length of `palette`, then clip the
        # length of `palette` to the length of `domain`
        palette = palette[:domain_length]

    # For each value in `vals`, get the index of the value in `domain` but if not present then
    # use NA; then scale these index values to the range [0, 1]
    if all(type(item) in _SAFE_HASH_TYPES for item in domain):
        domain_index: dict[Any, int] = {}
        for idx, item in enumerate(domain):
            domain_index.setdefault(item, idx)
        indexed = [
            None
            if is_na(df, x)
            else domain_index.get(x)
            if type(x) in _SAFE_HASH_TYPES
            else (domain.index(x) if x in domain else None)
            for x in vals
        ]
    else:
        indexed = [None if is_na(df, x) or x not in domain else domain.index(x) for x in vals]

    scaled_vals = _rescale_numeric(
        df=df,
        vals=indexed,
        domain=[0, domain_length - 1],
    )

    return scaled_vals


def _get_domain_numeric(df: DataFrameLike, vals: list[int | float]) -> list[float]:
    """
    Get the domain of numeric values.

    Get the domain of numeric values in `vals=` as a list of two values: the min and max values.
    """

    # Exclude any NA and infinite values from `vals`
    vals = [x for x in vals if not is_na(df, x) and not _is_infinite(x)]

    # Without any finite values there is no range to infer, so use a zero-width domain
    if not vals:
        return [0, 0]

    # Get the minimum and maximum values from `vals`
    domain_min = min(vals)
    domain_max = max(vals)

    # Create the domain
    domain = [domain_min, domain_max]

    return domain


def _is_infinite(x: Any) -> bool:
    return isinstance(x, float) and isinf(x)


def _get_domain_factor(df: DataFrameLike, vals: list[str]) -> list[str]:
    """
    Get the domain of factor values.

    Get the domain of factor values in `vals=` as a list of the unique values in the order provided.
    """

    # Exclude any NA values from `vals`
    vals = [x for x in vals if not is_na(df, x)]

    # Create the domain by getting the unique values in `vals` in order provided
    if all(type(item) in _SAFE_HASH_TYPES for item in vals):
        return list(dict.fromkeys(vals))

    seen: list[str] = []

    for item in vals:
        if item not in seen:
            seen.append(item)

    return seen
