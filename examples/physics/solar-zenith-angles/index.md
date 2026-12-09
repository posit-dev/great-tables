# How High the Sun Climbs at 40°N

*\[Rich HTML output --- view on the documentation site\]*

# About the data

The [sza](../../../reference/data.sza.md#great_tables.data.sza) dataset holds the solar zenith angle, the angle between the sun and the point
straight overhead, averaged over each month. It's given for four latitudes, every half hour
from 4:00 to noon. At 40°N (Madrid, Philadelphia or Beijing), the June sun climbs to within 18°
of overhead, while the December sun never gets higher than 28° above the horizon.

# How it's built

The table uses Polars.

1.  **Long data becomes a grid.** The dataset has one row per month and time. After filtering to
    one latitude, `pivot()` makes a column per time. Dropping the null angles first leaves out
    the times before any sunrise, and the pivot leaves the remaining gaps as nulls.
2.  **The time columns share one selector.** All 15 are numeric and the month isn't, so
    `cs.numeric()` from `polars.selectors` picks them out for every call: the spanner, the
    labels, the format and the colors.
3.  **The labels are computed.** The columns are named `0530` and so on. [cols\_label\_with()](../../../reference/GT.cols_label_with.md#great_tables.GT.cols_label_with)
    runs a function over those names to write `5:30` without a long dictionary of labels.
4.  **The color carries the shape of the day.** [data\_color()](../../../reference/GT.data_color.md#great_tables.GT.data_color) maps 90° (the horizon) to
    deep purple and 0° (overhead) to yellow. Listing the domain as `[90, 0]` reverses the scale,
    so a higher sun is brighter. The palette has no white end, so it holds up in dark mode.
5.  **Night stays blank.** `na_color="transparent"` leaves the missing cells unfilled, and
    [sub\_missing()](../../../reference/GT.sub_missing.md#great_tables.GT.sub_missing) with empty text keeps them from saying "None". A source note says what
    the blanks mean.
6.  **A footnote explains the spanner.** True solar time isn't clock time, so
    [tab\_footnote()](../../../reference/GT.tab_footnote.md#great_tables.GT.tab_footnote) attaches a note to the spanner, found by its `id` with
    [loc.spanner\_labels()](../../../reference/loc.spanner_labels.md#great_tables.loc.spanner_labels).

# The code

```python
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
```

# API used

* [tab\_header()](../../../reference/GT.tab_header.md#great_tables.GT.tab_header), [tab\_spanner()](../../../reference/GT.tab_spanner.md#great_tables.GT.tab_spanner), [cols\_label\_with()](../../../reference/GT.cols_label_with.md#great_tables.GT.cols_label_with), [tab\_source\_note()](../../../reference/GT.tab_source_note.md#great_tables.GT.tab_source_note)
* [fmt\_number()](../../../reference/GT.fmt_number.md#great_tables.GT.fmt_number), [data\_color()](../../../reference/GT.data_color.md#great_tables.GT.data_color), [sub\_missing()](../../../reference/GT.sub_missing.md#great_tables.GT.sub_missing)
* [tab\_footnote()](../../../reference/GT.tab_footnote.md#great_tables.GT.tab_footnote) with [spanner\_labels()](../../../reference/loc.spanner_labels.md#great_tables.loc.spanner_labels)

See also the User Guide on [colorizing with data](../../../user-guide/colorizing-with-data.md),
[column selection](../../../user-guide/column-selection.md) and
[footnotes](../../../user-guide/footnotes.md).
