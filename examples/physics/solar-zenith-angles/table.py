import polars as pl
import polars.selectors as cs

from great_tables import GT, data, loc

sza_wide = (
    # A missing angle means the sun is below the horizon. Dropping those rows leaves out the
    # times before any sunrise, and the pivot fills the rest of the gaps with nulls.
    data.pl.sza.filter(pl.col("latitude") == "40")
    .drop_nulls("sza")
    .with_columns(month=pl.col("month").str.to_titlecase())
    .pivot(on="tst", index="month", values="sza", sort_columns=True)
)

sza_table = (
    GT(sza_wide, rowname_col="month")
    .tab_header(
        title="How High the Sun Climbs at 40°N",
        subtitle="Average solar zenith angle in degrees: 0° is straight overhead, 90° the horizon",
    )
    .tab_spanner(label="True solar time", columns=cs.numeric(), id="tst")
    .cols_label_with(columns=cs.numeric(), fn=lambda tst: f"{int(tst[:2])}:{tst[2:]}")
    .fmt_number(columns=cs.numeric(), decimals=0)
    .data_color(
        columns=cs.numeric(),
        palette=["#2c115f", "#b63679", "#fb8861", "#fcd34d"],
        domain=[90, 0],
        na_color="transparent",
    )
    .sub_missing(missing_text="")
    .tab_footnote(
        footnote="Time by the sun: noon is when it's highest. The afternoon mirrors the morning.",
        locations=loc.spanner_labels(ids=["tst"]),
    )
    .tab_source_note(source_note="Blank cells: the sun hasn't risen yet.")
    .tab_source_note(source_note="Source: the sza dataset.")
)

sza_table
