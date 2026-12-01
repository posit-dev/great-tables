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
