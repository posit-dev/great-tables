import polars as pl
import polars.selectors as cs

from great_tables import GT, data, loc, nanoplot_options, style

# The tests to show, their full names and the panel each belongs to
panels = pl.DataFrame(
    [
        ("WBC", "White blood cells", "Blood count"),
        ("Hb", "Hemoglobin", "Blood count"),
        ("PLT", "Platelets", "Blood count"),
        ("ALT", "Alanine aminotransferase", "Liver"),
        ("AST", "Aspartate aminotransferase", "Liver"),
        ("TBIL", "Total bilirubin", "Liver"),
        ("PT", "Prothrombin time", "Clotting"),
        ("Fibrinogen", "Fibrinogen", "Clotting"),
        ("CREA", "Creatinine", "Kidneys"),
        ("BUN", "Blood urea nitrogen", "Kidneys"),
        ("TnI", "Troponin I", "Heart"),
    ],
    schema=["test", "name", "panel"],
    orient="row",
)

labs = panels.join(data.pl.illness, on="test", how="left", maintain_order="left").select(
    "panel",
    "name",
    "units",
    "day_3",
    "day_9",
    # All seven days in one list, for the nanoplot
    pl.concat_list(cs.starts_with("day_")).alias("trend"),
    "norm_l",
    "norm_u",
)

labs_table = (
    GT(labs, rowname_col="name", groupname_col="panel")
    .tab_header(
        title="A Week of Lab Results",
        subtitle="One patient's tests from the third to the ninth day of Yellow Fever",
    )
    .tab_stubhead(label="Test")
    .cols_label(
        units="Units",
        day_3="Day 3",
        day_9="Day 9",
        trend="Days 3 to 9",
        norm_l="Normal range",
    )
    .fmt_units(columns="units")
    .fmt_number(
        columns=["day_3", "day_9", "norm_l", "norm_u"], decimals=3, drop_trailing_zeros=True
    )
    .cols_merge_range(col_begin="norm_l", col_end="norm_u")
    .tab_source_note(
        source_note="Bold values are outside the normal range. The shaded band in each plot "
        "is the normal range."
    )
    .tab_source_note(source_note="Source: the illness dataset (artificial data).")
)

# Mark the values outside the normal range with an arrow and set them in bold
for day in ["day_3", "day_9"]:
    high = pl.col(day) > pl.col("norm_u")
    low = pl.col(day) < pl.col("norm_l")
    labs_table = (
        labs_table.fmt_number(
            columns=day, rows=high, decimals=3, drop_trailing_zeros=True, pattern="{x} ↑"
        )
        .fmt_number(columns=day, rows=low, decimals=3, drop_trailing_zeros=True, pattern="{x} ↓")
        .tab_style(
            style=style.text(weight="bold"), locations=loc.body(columns=day, rows=high | low)
        )
    )

# Each test has its own normal range, so each row's plot gets its own reference area, and
# its y range is widened to show it
for i, (lower, upper) in enumerate(labs.select("norm_l", "norm_u").iter_rows()):
    labs_table = labs_table.fmt_nanoplot(
        columns="trend",
        rows=[i],
        reference_area=[lower, upper],
        expand_y=[lower, upper],
        options=nanoplot_options(show_data_area=False),
    )

labs_table
