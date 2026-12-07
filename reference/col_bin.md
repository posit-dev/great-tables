# col_bin()

Create a color-mapping function for numeric values cut into bins.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_data_color/col_fns.py#L252-L401)

``` python
col_bin(
    palette=None,
    domain=None,
    bins=7,
    na_color=None,
    right=False,
    reverse=False,
    truncate=False,
)
```

A handful of distinct colors is often easier to read than a gradient, especially when values fall into meaningful ranges like income brackets, risk levels, or grades. The [`col_bin()`](../reference/col_bin.md#great_tables.col_bin) helper creates a color-mapping function that cuts numeric values into bins and gives every value in a bin the same color, with the bin colors spaced evenly along the palette. The function is made to be given to the `fn=` argument of [`data_color()`](../reference/GT.data_color.md#great_tables.GT.data_color), and it can also be called directly on a list of values: with `palette=["#FEE5D9", "#FCAE91", "#CB181D"]` and `bins=[0, 10, 50, 100]`, the values `[5, 10, 75]` are given `["#FEE5D9", "#FCAE91", "#CB181D"]`.

The `bins=` argument is either a list of bin boundaries, as above, or a number of bins of equal width that span the domain (so `bins=4` with `domain=[0, 100]` makes bins with boundaries at `0`, `25`, `50`, `75`, and `100`). Without `domain=`, the domain is the range of the values that the function is given. By default each bin includes its lower boundary but not its upper one (so `10` is in the second bin above, and the last bin also includes `100`), and `right=True` makes the bins include their upper boundaries instead.

Missing values and values outside of the outermost boundaries are given the `na_color=` color (or, if that isn't set, the `na_color=` of [`data_color()`](../reference/GT.data_color.md#great_tables.GT.data_color)), and `truncate=True` instead places the values outside of the boundaries in the first or last bin. For a continuous gradient, use [`col_numeric()`](../reference/col_numeric.md#great_tables.col_numeric), and for categories, use [`col_factor()`](../reference/col_factor.md#great_tables.col_factor). The [*Bins with `col_bin()`*](../user-guide/colorizing-with-data.md#bins-with-col_bin) section of the **User Guide** has more examples.

The function only accepts numeric values (integers and floats) and missing values (`None`, `NaN`, `NaT`, and `pd.NA`). A value of any other type, including a boolean, a `Decimal`, or a number stored as a string, raises a `TypeError`, and an infinite value raises a `ValueError`.

## Parameters

`palette: str | list[str] | None = None`  
The colors to use. This can be a list of colors (as hexadecimal values or color names) or the name of a ColorBrewer or viridis palette (see [`data_color()`](../reference/GT.data_color.md#great_tables.GT.data_color) for the available names). If `None`, then a default palette will be used.

`domain: list[int] | list[float] | None = None`  
The range of values to divide into bins, given as `[min, max]`. This is only used when `bins=` is an integer. If `None`, then the domain is taken from the range of the (non-missing) values supplied to the returned function each time it is called.

`bins: int | list[int] | list[float] = 7`  
Either the number of equal-width bins to cut the domain into, or a list of two or more bin boundaries (e.g., `[0, 10, 50, 100]`). Values outside of the outermost boundaries receive the missing-value color (unless `truncate=True`).

`na_color: str | None = None`  
The color to use for missing values and values outside of the bins. If `None`, then the returned function gives `None` for those values, which lets [data_color()](../reference/GT.data_color.md#great_tables.GT.data_color) apply its own `na_color=` color.

`right: bool = False`  
Should the bins be closed on the right (and open on the left)? By default, bins include their lower boundary but not their upper one (the last bin includes both). With `right=True`, bins include their upper boundary but not their lower one (the first bin includes both).

`reverse: bool = False`  
Should the order of the palette colors be reversed?

`truncate: bool = False`  
If `True`, then values below the lowest boundary are placed in the first bin and values above the highest boundary are placed in the last bin. If `False` (the default), then they receive the missing-value color.

## Returns

`Callable[[list[Any]], list[str | None]]`  
A function that takes a list of numeric values and returns a list of hexadecimal colors.

## Examples

Let's color the `currency` column of the [exibble](../reference/data.exibble.md#great_tables.data.exibble) dataset in three bins with explicit boundaries:

``` python
from great_tables import GT, col_bin
from great_tables.data import exibble

GT(exibble[["currency", "char"]]).data_color(
    columns="currency",
    fn=col_bin(palette="Blues", bins=[0, 10, 1000, 100000]),
    na_color="lightgray",
)
```

| currency | char       |
|----------|------------|
| 49.95    | apricot    |
| 17.95    | banana     |
| 1.39     | coconut    |
| 65100.0  | durian     |
| 1325.81  | None       |
| 13.255   | fig        |
| None     | grapefruit |
| 0.44     | honeydew   |
