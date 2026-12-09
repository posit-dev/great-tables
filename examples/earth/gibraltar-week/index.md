# A Stormy Week at Gibraltar

*\[Rich HTML output --- view on the documentation site\]*

# About the data

The [gibraltar](../../../reference/data.gibraltar.md#great_tables.data.gibraltar) dataset has the observations made at Gibraltar Airport every half hour through
May 2023: temperature, humidity, wind, pressure, and a description of the conditions such as
`Mostly Cloudy` or `Light Rain with Thunder`. That's 1,431 rows, too many to read, so this table
summarizes one week of them by day. Midweek, the strongest winds start to come from the east,
and the two days with thunderstorms are among the coolest of the month.

# How it's built

The table uses Polars.

1.  **The conditions are ranked.** `kinds` lists the kinds of weather from the worst to the best,
    each with a pattern for the conditions it covers. `pl.coalesce()` over one
    `pl.when().then()` per kind gives each observation the position of the first pattern it
    matches, so the lowest number in a day is its worst weather.
2.  **The observations are grouped by day.** `group_by("date")` collects the times and the
    temperatures into lists, and finds the extremes, the mean humidity and the direction of the
    strongest wind. `pl.struct(x="hours", y="temps")` then packs the two lists into one value.
3.  **Icons and words go in one cell.** [fmt\_icon()](../../../reference/GT.fmt_icon.md#great_tables.GT.fmt_icon) turns names like `cloud-bolt` into
    Font Awesome icons, and its `fill_color=` takes a dictionary of a color for each icon, made
    from `kinds`.
    [cols\_merge()](../../../reference/GT.cols_merge.md#great_tables.GT.cols_merge) then puts the description beside the icon, so it doesn't depend on the
    picture alone.
4.  **The days share a scale.** [fmt\_nanoplot()](../../../reference/GT.fmt_nanoplot.md#great_tables.GT.fmt_nanoplot) with `expand_x=[0, 24]` runs every plot from
    midnight to midnight, and `expand_y=[13, 28]` gives them the same temperature range, so a flat
    line means a day that stayed cool rather than a day with a narrow range of its own.
5.  **Values and their units are merged.** [cols\_merge\_range()](../../../reference/GT.cols_merge_range.md#great_tables.GT.cols_merge_range) makes `18.9-27.2 °C` from
    the low and the high, and a second [cols\_merge()](../../../reference/GT.cols_merge.md#great_tables.GT.cols_merge) makes `11.2 from E` from the wind
    speed and its direction. The wind's units are in units notation in the column label,
    `{m s^-1}`.
6.  **A footnote explains a label.** [tab\_footnote()](../../../reference/GT.tab_footnote.md#great_tables.GT.tab_footnote) with [column\_labels()](../../../reference/loc.column_labels.md#great_tables.loc.column_labels) says what
    "Worst weather" means.

# The code

```python
import polars as pl

from great_tables import GT, data, loc, nanoplot_options

# The kinds of weather, from the worst to the best: a pattern for the conditions in each, its
# name, and an icon with its color
kinds = [
    ("Thunder|T-Storm", "Thunderstorms", "cloud-bolt", "#5B4A8B"),
    ("Rain|Drizzle", "Rain", "cloud-rain", "#3A78B5"),
    ("^(Mostly )?Cloudy", "Cloudy", "cloud", "#7A8590"),
    ("Partly Cloudy", "Partly cloudy", "cloud-sun", "#C99A2E"),
    ("Fair", "Fair", "sun", "#E0A100"),
]

observations = data.pl.gibraltar.filter(
    pl.col("date").is_between(pl.lit("2023-05-15"), pl.lit("2023-05-21"))
).with_columns(
    # The position of the first kind that matches, so a lower number is worse weather
    severity=pl.coalesce(
        pl.when(pl.col("condition").str.contains(pattern)).then(i)
        for i, (pattern, *_) in enumerate(kinds)
    ),
    # The time of day in hours, for the x axis of the nanoplot
    hour=pl.col("time").str.slice(0, 2).cast(pl.Int8)
    + pl.col("time").str.slice(3, 2).cast(pl.Int8) / 60,
)

week = (
    observations.group_by("date", maintain_order=True)
    .agg(
        severity=pl.col("severity").min(),
        hours=pl.col("hour"),
        temps=pl.col("temp"),
        low=pl.col("temp").min(),
        high=pl.col("temp").max(),
        humidity=pl.col("humidity").mean(),
        wind=pl.col("wind_speed").max(),
        wind_dir=pl.col("wind_dir").sort_by("wind_speed").last(),
    )
    .with_columns(
        # The day's times and temperatures, as one value for the nanoplot
        temps=pl.struct(x="hours", y="temps"),
        weather=pl.col("severity").replace_strict({i: kind[1] for i, kind in enumerate(kinds)}),
        icon=pl.col("severity").replace_strict({i: kind[2] for i, kind in enumerate(kinds)}),
    )
    .select("date", "icon", "weather", "temps", "low", "high", "humidity", "wind", "wind_dir")
)

gibraltar_table = (
    GT(week, rowname_col="date")
    .tab_header(
        title="A Stormy Week at Gibraltar",
        subtitle="The weather at Gibraltar Airport from May 15 to 21, 2023",
    )
    .tab_stubhead(label="Day")
    .cols_label(
        icon="Worst weather",
        temps="Temperature through the day",
        low="Low-high",
        humidity="Mean humidity",
        wind="Strongest wind, {{m s^-1}}",
    )
    .fmt_date(columns="date", date_style="day_m")
    .fmt_icon(columns="icon", fill_color={icon: color for *_, icon, color in kinds})
    .cols_merge(columns=["icon", "weather"], pattern="{0} {1}")
    .fmt_nanoplot(
        columns="temps",
        expand_x=[0, 24],
        # The same y range on every day, so the plots can be compared
        expand_y=[13, 28],
        options=nanoplot_options(
            show_data_points=False, show_data_area=False, data_line_type="straight"
        ),
    )
    .fmt_number(columns="low", decimals=1)
    .fmt_number(columns="high", decimals=1, pattern="{x} °C")
    .cols_merge_range(col_begin="low", col_end="high")
    .fmt_percent(columns="humidity", decimals=0)
    .fmt_number(columns="wind", decimals=1)
    .cols_merge(columns=["wind", "wind_dir"], pattern="{0} from {1}")
    .tab_footnote(
        footnote="The worst of the conditions reported through the day.",
        locations=loc.column_labels(columns="icon"),
    )
    .tab_source_note(
        source_note="Each plot spans midnight to midnight, on a scale from 13 to 28 °C."
    )
    .tab_source_note(source_note="Source: the gibraltar dataset.")
)

gibraltar_table
```

# API used

* [tab\_header()](../../../reference/GT.tab_header.md#great_tables.GT.tab_header), [tab\_stubhead()](../../../reference/GT.tab_stubhead.md#great_tables.GT.tab_stubhead), [cols\_label()](../../../reference/GT.cols_label.md#great_tables.GT.cols_label), [tab\_source\_note()](../../../reference/GT.tab_source_note.md#great_tables.GT.tab_source_note)
* [fmt\_date()](../../../reference/GT.fmt_date.md#great_tables.GT.fmt_date), [fmt\_icon()](../../../reference/GT.fmt_icon.md#great_tables.GT.fmt_icon), [fmt\_number()](../../../reference/GT.fmt_number.md#great_tables.GT.fmt_number), [fmt\_percent()](../../../reference/GT.fmt_percent.md#great_tables.GT.fmt_percent)
* [fmt\_nanoplot()](../../../reference/GT.fmt_nanoplot.md#great_tables.GT.fmt_nanoplot) with [nanoplot\_options()](../../../reference/nanoplot_options.md#great_tables.nanoplot_options)
* [cols\_merge()](../../../reference/GT.cols_merge.md#great_tables.GT.cols_merge), [cols\_merge\_range()](../../../reference/GT.cols_merge_range.md#great_tables.GT.cols_merge_range)
* [tab\_footnote()](../../../reference/GT.tab_footnote.md#great_tables.GT.tab_footnote) with [column\_labels()](../../../reference/loc.column_labels.md#great_tables.loc.column_labels)

See also the User Guide on [nanoplots](../../../user-guide/nanoplots.md),
[merging columns](../../../user-guide/merging-columns.md) and
[more formatting](../../../user-guide/more-formatting.md).
