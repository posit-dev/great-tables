# What Goes with What in a Supercar?

*\[Rich HTML output --- view on the documentation site\]*

# About the data

The [gtcars](../../../reference/data.gtcars.md#great_tables.data.gtcars) dataset has 47 high-performance cars from the 2014 to 2017 model years, with their
engines\' power and torque, the engine speeds those peak at, their fuel economy and their price.
More power goes with a higher price and with fewer miles to the gallon, while the torque has
almost nothing to do with how fast the engine spins when the power peaks.

# How it's built

The table uses Pandas.

1.  **Pandas computes the correlations.** `corr()` gives the matrix of Pearson correlations between
    the seven specs, and renaming its index and columns gives the labels of both.
2.  **Only the lower triangle is kept.** The cells above the diagonal mirror those below it, so
    `where()` turns them into missing values, `iloc[]` drops the first row and the last column
    (which are then empty), and [sub\_missing()](../../../reference/GT.sub_missing.md#great_tables.GT.sub_missing) shows the rest as blanks.
3.  **The colors run from red to blue on a fixed domain.** [data\_color()](../../../reference/GT.data_color.md#great_tables.GT.data_color) uses the `"RdBu"`
    palette over `domain=[-1, 1]`, so a correlation of 0 is always the pale middle of the palette,
    whatever the range of the values. The blank cells get `na_color="transparent"`, which keeps
    them the color of the page in light and dark mode.
4.  **The column labels are rotated.** [cols\_label\_rotate()](../../../reference/GT.cols_label_rotate.md#great_tables.GT.cols_label_rotate) sets the labels sideways, so
    long names fit over narrow columns. The columns of numbers then come out about the same
    width, which keeps the cells nearly square.
5.  **The numbers are there as well as the colors.** [fmt\_number()](../../../reference/GT.fmt_number.md#great_tables.GT.fmt_number) shows each correlation to
    two decimals, and [data\_color()](../../../reference/GT.data_color.md#great_tables.GT.data_color) sets its text in black or white to contrast with its cell.

# The code

```python
import numpy as np

from great_tables import GT, data

# The specs to compare, with their labels
specs = {
    "hp": "Horsepower",
    "hp_rpm": "Speed at peak power",
    "trq": "Torque",
    "trq_rpm": "Speed at peak torque",
    "mpg_c": "City mileage",
    "mpg_h": "Highway mileage",
    "msrp": "Price",
}

correlations = data.pd.gtcars[list(specs)].corr()

# Only the cells below the diagonal, since those above mirror them (the rest become NaN)
below = np.tril(np.ones(correlations.shape, dtype=bool), k=-1)
lower = (
    correlations.where(below)
    # The first row and the last column are then empty
    .iloc[1:, :-1]
    .rename(index=specs, columns=specs)
    .reset_index(names="spec")
)

correlations_table = (
    GT(lower, rowname_col="spec")
    .tab_header(
        title="What Goes with What in a Supercar?",
        subtitle="The correlations between seven specs of 47 high-performance cars",
    )
    .cols_label_rotate()
    .fmt_number(decimals=2)
    .sub_missing(missing_text="")
    # A fixed domain, so that a correlation of 0 is always the middle of the palette
    .data_color(palette="RdBu", domain=[-1, 1], na_color="transparent")
    .cols_align(align="center")
    .tab_source_note(
        source_note="Pearson correlations, from −1 (red) to 1 (blue). The speeds are engine rpm."
    )
    .tab_source_note(source_note="Source: the gtcars dataset.")
)

correlations_table
```

# API used

* [tab\_header()](../../../reference/GT.tab_header.md#great_tables.GT.tab_header), [tab\_source\_note()](../../../reference/GT.tab_source_note.md#great_tables.GT.tab_source_note), [cols\_label\_rotate()](../../../reference/GT.cols_label_rotate.md#great_tables.GT.cols_label_rotate), [cols\_align()](../../../reference/GT.cols_align.md#great_tables.GT.cols_align)
* [fmt\_number()](../../../reference/GT.fmt_number.md#great_tables.GT.fmt_number), [sub\_missing()](../../../reference/GT.sub_missing.md#great_tables.GT.sub_missing)
* [data\_color()](../../../reference/GT.data_color.md#great_tables.GT.data_color)

See also the User Guide on [colorizing with data](../../../user-guide/colorizing-with-data.md),
[column labels](../../../user-guide/column-labels.md) and
[substituting values](../../../user-guide/substituting-values.md).
