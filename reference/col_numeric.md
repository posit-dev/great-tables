# col_numeric()

Create a color-mapping function for continuous numeric values.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_data_color/col_fns.py#L28-L249)

``` python
col_numeric(
    palette=None,
    domain=None,
    midpoint=None,
    stops=None,
    na_color=None,
    reverse=False,
    truncate=False,
)
```

A continuous gradient is the natural way to color measurements, amounts, and other quantities, since the strength of a color can then show where each value lies within a range. The [`col_numeric()`](../reference/col_numeric.md#great_tables.col_numeric) helper creates a color-mapping function that does this, mapping numeric values linearly onto a palette and interpolating between the palette's colors. The function is made to be given to the `fn=` argument of [`data_color()`](../reference/GT.data_color.md#great_tables.GT.data_color), and it can also be called directly on a list of values: `col_numeric(palette=["white", "red"], domain=[0, 100])` returns a function that maps `[0, 50, 100]` to `["#FFFFFF", "#FF9E81", "#FF0000"]`.

Without `domain=`, the domain is the range of the values that the function is given, so each column colored by [`data_color()`](../reference/GT.data_color.md#great_tables.GT.data_color) spans the full palette. A `midpoint=` centers the colors on a value (like `0` for changes), and `stops=` pins each palette color to a value or to a percentage of the way through the range of values, which allows for uneven gradients and sharp changes in color. Missing values and values outside of the domain are given the `na_color=` color (or, if that isn't set, the `na_color=` of [`data_color()`](../reference/GT.data_color.md#great_tables.GT.data_color)), and `truncate=True` instead gives the values outside of the domain the color at the nearest end of the palette.

Using [col_numeric()](../reference/col_numeric.md#great_tables.col_numeric) with [`data_color()`](../reference/GT.data_color.md#great_tables.GT.data_color) gives much the same colors as the `palette=`, `domain=`, and `midpoint=` arguments of that method, and it adds the `stops=` option along with the ability to call the function inside a color-mapping function of our own. For numeric values cut into bins of one color each, use [`col_bin()`](../reference/col_bin.md#great_tables.col_bin). The [*Continuous Gradients with `col_numeric()`*](../user-guide/colorizing-with-data.md#continuous-gradients-with-col_numeric) section of the **User Guide** has more examples.

The function only accepts numeric values (integers and floats) and missing values (`None`, `NaN`, `NaT`, and `pd.NA`). A value of any other type, including a boolean, a `Decimal`, or a number stored as a string, raises a `TypeError`, and an infinite value raises a `ValueError`.

## Parameters

`palette: str | list[str] | None = None`  
The colors to interpolate between. This can be a list of colors (as hexadecimal values or color names) or the name of a ColorBrewer or viridis palette (see [`data_color()`](../reference/GT.data_color.md#great_tables.GT.data_color) for the available names). If `None`, then a default palette will be used.

`domain: list[int] | list[float] | None = None`  
The range of values to map onto the palette, given as `[min, max]`. Values outside of this range receive the missing-value color (unless `truncate=True`). If `None`, then the domain is taken from the range of the (non-missing) values supplied to the returned function each time it is called (or, with `midpoint=`, a range made symmetric around the midpoint). This can't be used together with `stops=`.

`midpoint: float | None = None`  
A value that receives the color at the center of the palette. If `domain=` is `None`, then the domain is made symmetric around the midpoint, reaching as far as the value furthest from it. If `domain=` is supplied, then each side of the midpoint is scaled separately to its end of the domain (and the midpoint must lie within the domain). This works in the same way as the `midpoint=` argument of [`data_color()`](../reference/GT.data_color.md#great_tables.GT.data_color) and can't be used together with `stops=`.

`stops: list[int | float | str] | None = None`  
A list giving the value at which each palette color is reached, with one entry per color in the palette (after any ColorBrewer or viridis palette name is expanded). Colors are interpolated between neighboring stops. Each stop can be either a number (a data value) or a percentage string from `"0%"` to `"100%"` (a position within the range of the values supplied to the returned function, extended to include any numeric stops). For example, `stops=["0%", 0, "100%"]` pins the lowest value, zero, and the highest value, whatever the range of the values. Stops must be in non-decreasing order once resolved. A repeated stop creates a sharp change between two colors, with a value exactly at that stop taking the later color. The outermost stops act as the domain, so values beyond them receive the missing-value color (unless `truncate=True`).

`na_color: str | None = None`  
The color to use for missing values and values outside of the domain. If `None`, then the returned function gives `None` for those values, which lets [data_color()](../reference/GT.data_color.md#great_tables.GT.data_color) apply its own `na_color=` color.

`reverse: bool = False`  
Should the order of the palette colors be reversed? This doesn't affect `stops=`, which apply to the colors in their reversed order.

`truncate: bool = False`  
If `True`, then values outside of the domain (or the outermost `stops=`) are treated as the nearest end of it, so they receive the first or last color of the palette. If `False` (the default), then they receive the missing-value color.

## Returns

`Callable[[list[Any]], list[str | None]]`  
A function that takes a list of numeric values and returns a list of hexadecimal colors.

## Examples

A diverging palette with a domain centered on zero colors negative values increasingly red and positive values increasingly green, the further they are from zero:

``` python
import pandas as pd
from great_tables import GT, col_numeric

df = pd.DataFrame(
    {
        "region": ["North", "South", "East", "West", "Central"],
        "change": [12.5, -8.1, 0.0, 3.2, -1.0],
    }
)

GT(df).data_color(
    columns="change",
    fn=col_numeric(palette=["#D7191C", "white", "#1A9641"], domain=[-15, 15]),
)
```

| region  | change |
|---------|--------|
| North   | 12.5   |
| South   | -8.1   |
| East    | 0.0    |
| West    | 3.2    |
| Central | -1.0   |

Rather than fixing the domain, we can give a `midpoint=`. The domain is then made symmetric around the midpoint, reaching as far as the value furthest from it:

``` python
GT(df).data_color(
    columns="change",
    fn=col_numeric(palette=["#D7191C", "white", "#1A9641"], midpoint=0),
)
```

| region  | change |
|---------|--------|
| North   | 12.5   |
| South   | -8.1   |
| East    | 0.0    |
| West    | 3.2    |
| Central | -1.0   |

With `stops=`, every palette color can be pinned to a value. Stops can be data values or percentages of the way through the range of values. Here, the lowest value is fully red, zero is white, and the highest value is fully green, so each side uses its full range of colors:

``` python
GT(df).data_color(
    columns="change",
    fn=col_numeric(palette=["#D7191C", "white", "#1A9641"], stops=["0%", 0, "100%"]),
)
```

| region  | change |
|---------|--------|
| North   | 12.5   |
| South   | -8.1   |
| East    | 0.0    |
| West    | 3.2    |
| Central | -1.0   |

Repeating a stop makes a sharp change in color at that value. Here, values below zero are shades of orange and values from zero up are shades of purple:

``` python
GT(df).data_color(
    columns="change",
    fn=col_numeric(
        palette=["#E66101", "#FDB863", "#B2ABD2", "#5E3C99"],
        stops=["0%", 0, 0, "100%"],
    ),
)
```

| region  | change |
|---------|--------|
| North   | 12.5   |
| South   | -8.1   |
| East    | 0.0    |
| West    | 3.2    |
| Central | -1.0   |

With a narrower domain, `truncate=True` saturates the colors of values beyond its limits rather than leaving them uncolored. Here, anything above `5` is fully green and anything below `-5` is fully red:

``` python
GT(df).data_color(
    columns="change",
    fn=col_numeric(palette=["#D7191C", "white", "#1A9641"], domain=[-5, 5], truncate=True),
)
```

| region  | change |
|---------|--------|
| North   | 12.5   |
| South   | -8.1   |
| East    | 0.0    |
| West    | 3.2    |
| Central | -1.0   |
