# How High the Sun Climbs at 40°N

| How High the Sun Climbs at 40°N |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|----|----|----|----|----|----|----|----|----|----|----|----|----|----|----|----|
| Average solar zenith angle in degrees: 0° is straight overhead, 90° the horizon |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  | True solar time1 |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  | 5:00 | 5:30 | 6:00 | 6:30 | 7:00 | 7:30 | 8:00 | 8:30 | 9:00 | 9:30 | 10:00 | 10:30 | 11:00 | 11:30 | 12:00 |
| Jan |  |  |  |  |  | 89 | 84 | 80 | 76 | 72 | 69 | 66 | 65 | 63 | 63 |
| Feb |  |  |  |  |  | 85 | 80 | 75 | 71 | 67 | 64 | 61 | 59 | 58 | 57 |
| Mar |  |  |  | 89 | 84 | 78 | 73 | 68 | 63 | 59 | 55 | 52 | 50 | 48 | 48 |
| Apr |  |  | 87 | 81 | 76 | 70 | 64 | 59 | 54 | 49 | 45 | 41 | 38 | 36 | 36 |
| May |  | 86 | 80 | 75 | 69 | 63 | 58 | 52 | 46 | 41 | 36 | 32 | 28 | 26 | 25 |
| Jun | 87 | 82 | 76 | 70 | 65 | 59 | 53 | 48 | 42 | 36 | 31 | 26 | 22 | 19 | 18 |
| Jul | 86 | 81 | 75 | 70 | 64 | 59 | 53 | 47 | 41 | 36 | 30 | 25 | 21 | 18 | 17 |
| Aug | 89 | 84 | 78 | 73 | 67 | 61 | 56 | 50 | 44 | 39 | 34 | 29 | 25 | 23 | 22 |
| Sep |  |  | 85 | 79 | 73 | 68 | 62 | 56 | 51 | 46 | 41 | 38 | 34 | 32 | 32 |
| Oct |  |  |  | 86 | 81 | 75 | 70 | 64 | 60 | 55 | 51 | 48 | 45 | 44 | 43 |
| Nov |  |  |  |  | 88 | 83 | 78 | 73 | 69 | 64 | 61 | 58 | 56 | 55 | 54 |
| Dec |  |  |  |  |  | 88 | 83 | 79 | 75 | 71 | 68 | 65 | 63 | 62 | 62 |
| 1 Time by the sun: noon is when it's highest. The afternoon mirrors the morning. |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Blank cells: the sun hasn't risen yet. |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Source: the sza dataset. |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |

------------------------------------------------------------------------

## About the data

The [sza](../../../reference/data.sza.md#great_tables.data.sza) dataset holds the solar zenith angle, the angle between the sun and the point straight overhead, averaged over each month. It's given for four latitudes, every half hour from 4:00 to noon. At 40°N (Madrid, Philadelphia or Beijing), the June sun climbs to within 18° of overhead, while the December sun never gets higher than 28° above the horizon.

## How it's built

The table uses Polars.

1.  **Long data becomes a grid.** The dataset has one row per month and time. After filtering to one latitude, `pivot()` makes a column per time. Dropping the null angles first leaves out the times before any sunrise, and the pivot leaves the remaining gaps as nulls.
2.  **The time columns share one selector.** All 15 are numeric and the month isn't, so `cs.numeric()` from `polars.selectors` picks them out for every call: the spanner, the labels, the format and the colors.
3.  **The labels are computed.** The columns are named `0530` and so on. [cols_label_with()](../../../reference/GT.cols_label_with.md#great_tables.GT.cols_label_with) runs a function over those names to write `5:30` without a long dictionary of labels.
4.  **The color carries the shape of the day.** [data_color()](../../../reference/GT.data_color.md#great_tables.GT.data_color) maps 90° (the horizon) to deep purple and 0° (overhead) to yellow. Listing the domain as `[90, 0]` reverses the scale, so a higher sun is brighter. The palette has no white end, so it holds up in dark mode.
5.  **Night stays blank.** `na_color="transparent"` leaves the missing cells unfilled, and [sub_missing()](../../../reference/GT.sub_missing.md#great_tables.GT.sub_missing) with empty text keeps them from saying "None". A source note says what the blanks mean.
6.  **A footnote explains the spanner.** True solar time isn't clock time, so [tab_footnote()](../../../reference/GT.tab_footnote.md#great_tables.GT.tab_footnote) attaches a note to the spanner, found by its `id` with [loc.spanner_labels()](../../../reference/loc.spanner_labels.md#great_tables.loc.spanner_labels).

## The code

``` python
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

## API used

- [tab_header()](../../../reference/GT.tab_header.md#great_tables.GT.tab_header), [tab_spanner()](../../../reference/GT.tab_spanner.md#great_tables.GT.tab_spanner), [cols_label_with()](../../../reference/GT.cols_label_with.md#great_tables.GT.cols_label_with), [tab_source_note()](../../../reference/GT.tab_source_note.md#great_tables.GT.tab_source_note)
- [fmt_number()](../../../reference/GT.fmt_number.md#great_tables.GT.fmt_number), [data_color()](../../../reference/GT.data_color.md#great_tables.GT.data_color), [sub_missing()](../../../reference/GT.sub_missing.md#great_tables.GT.sub_missing)
- [tab_footnote()](../../../reference/GT.tab_footnote.md#great_tables.GT.tab_footnote) with [spanner_labels()](../../../reference/loc.spanner_labels.md#great_tables.loc.spanner_labels)

See also the User Guide on [colorizing with data](../../../user-guide/colorizing-with-data.md), [column selection](../../../user-guide/column-selection.md) and [footnotes](../../../user-guide/footnotes.md).
