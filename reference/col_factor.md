# col_factor()

Create a color-mapping function for categorical values.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_data_color/col_fns.py#L404-L512)

``` python
col_factor(
    palette=None,
    domain=None,
    na_color=None,
    reverse=False,
)
```

Coloring a column of categories (like product lines, regions, or status labels) helps readers spot the rows that share a category at a glance. The [`col_factor()`](../reference/col_factor.md#great_tables.col_factor) helper creates a color-mapping function that gives each distinct value (or level) its own color. The function is made to be given to the `fn=` argument of [`data_color()`](../reference/GT.data_color.md#great_tables.GT.data_color), and it can also be called directly on a list of values: with `palette=["#1B9E77", "#D95F02", "#7570B3"]`, the values `["b", "a", "b", "c"]` are given `["#1B9E77", "#D95F02", "#1B9E77", "#7570B3"]`.

Without `domain=`, the levels are the distinct values that the function is given, in their order of appearance (which is why `"b"` takes the first color above). Because of that, the color of a level can change when the values change, as when the same function is used on two columns. A `domain=` list fixes the levels and their order, so with `domain=["a", "b", "c"]` the values `["c", "b"]` are given `["#7570B3", "#D95F02"]`. If the palette has at least as many colors as there are levels, then the levels take the palette colors in order; otherwise, the colors are interpolated along the palette (so `palette=["white", "black"]` with three levels gives `"#FFFFFF"`, `"#777777"`, and `"#000000"`).

Missing values and values that aren't in the `domain=` are given the `na_color=` color (or, if that isn't set, the `na_color=` of [`data_color()`](../reference/GT.data_color.md#great_tables.GT.data_color)). The levels can be values of any type that can be compared for equality and hashed, such as strings, numbers, or booleans. For numeric values, use [`col_numeric()`](../reference/col_numeric.md#great_tables.col_numeric) or [`col_bin()`](../reference/col_bin.md#great_tables.col_bin) instead. The [*Categories with `col_factor()`*](../user-guide/colorizing-with-data.md#categories-with-col_factor) section of the **User Guide** has more examples.

## Parameters

`palette: str | list[str] | None = None`  
The colors to use. This can be a list of colors (as hexadecimal values or color names) or the name of a ColorBrewer or viridis palette (see [`data_color()`](../reference/GT.data_color.md#great_tables.GT.data_color) for the available names). If `None`, then a default palette will be used.

`domain: list[Any] | None = None`  
The levels to map to colors, in order. Values that aren't in the domain receive the missing-value color. If `None`, then the levels are the distinct (non-missing) values supplied to the returned function each time it is called, in their order of appearance.

`na_color: str | None = None`  
The color to use for missing values and values not in the domain. If `None`, then the returned function gives `None` for those values, which lets [data_color()](../reference/GT.data_color.md#great_tables.GT.data_color) apply its own `na_color=` color.

`reverse: bool = False`  
Should the order of the palette colors be reversed?

## Returns

`Callable[[list[Any]], list[str | None]]`  
A function that takes a list of values and returns a list of hexadecimal colors.

## Examples

Setting the `domain=` fixes the color of each level, no matter which levels are present in the column or in what order they appear:

``` python
import pandas as pd
from great_tables import GT, col_factor

df = pd.DataFrame(
    {
        "ticket": [101, 102, 103, 104, 105],
        "priority": ["low", "high", "medium", "high", "urgent"],
    }
)

GT(df).data_color(
    columns="priority",
    fn=col_factor(
        palette=["#FEF0D9", "#FDCC8A", "#FC8D59"],
        domain=["low", "medium", "high"],
        na_color="#D7301F",
    ),
)
```

| ticket | priority |
|--------|----------|
| 101    | low      |
| 102    | high     |
| 103    | medium   |
| 104    | high     |
| 105    | urgent   |
