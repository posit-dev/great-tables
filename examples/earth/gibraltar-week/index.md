# A Stormy Week at Gibraltar

| A Stormy Week at Gibraltar |  |  |  |  |  |
|----|----|----|----|----|----|
| The weather at Gibraltar Airport from May 15 to 21, 2023 |  |  |  |  |  |
| Day | Worst weather1 | Temperature through the day | Low-high | Mean humidity | Strongest wind, m s⁻¹ |
| 15 May | Sun Fair | 281321.120.020.020.020.020.020.018.920.018.918.918.918.918.920.020.020.021.122.222.222.823.923.925.026.127.227.227.227.223.926.125.025.025.025.026.123.923.923.922.822.222.222.222.222.2 | 18.9-27.2 °C | 53% | 7.2 from W |
| 16 May | Cloud Cloudy | 281322.221.121.121.121.121.121.121.121.121.120.018.918.917.818.920.020.022.222.823.923.925.025.026.126.126.125.025.023.922.822.822.221.121.121.121.121.120.020.020.018.918.918.918.918.9 | 17.8-26.1 °C | 59% | 8.0 from W |
| 17 May | Cloud Rain Rain | 281318.918.918.918.918.918.918.918.918.918.918.918.918.918.918.918.918.920.020.020.020.020.018.918.918.918.918.920.020.020.020.021.121.118.918.918.918.917.817.817.817.817.817.817.818.9 | 17.8-21.1 °C | 70% | 7.6 from ENE |
| 18 May | Cloud Bolt Thunderstorms | 281318.918.918.917.817.817.817.817.817.817.817.817.817.217.817.818.918.920.020.020.020.020.020.020.017.816.115.017.216.115.016.116.117.217.217.216.117.217.216.117.216.116.116.115.015.015.015.016.115.016.115.015.015.015.017.2 | 15.0-20.0 °C | 75% | 11.2 from E |
| 19 May | Cloud Cloudy | 281315.015.016.113.913.913.913.913.913.913.913.913.913.913.913.915.016.117.217.818.918.920.020.021.121.121.122.222.822.822.222.825.022.822.821.121.122.222.822.822.221.121.120.020.018.9 | 13.9-25.0 °C | 65% | 5.8 from S |
| 20 May | Cloud Cloudy | 281318.917.817.817.817.817.216.117.216.116.116.116.115.016.116.117.217.217.218.918.920.021.121.121.121.121.122.222.222.823.922.822.822.822.222.222.222.220.020.020.020.020.018.918.917.8 | 15.0-23.9 °C | 68% | 7.6 from SE |
| 21 May | Cloud Bolt Thunderstorms | 281317.817.817.818.917.818.918.917.817.817.817.817.817.817.818.917.816.117.217.217.817.817.817.217.817.817.817.217.217.217.217.217.217.217.217.217.217.217.217.217.217.217.217.217.217.217.217.217.2 | 16.1-18.9 °C | 79% | 7.6 from ENE |
| 1 The worst of the conditions reported through the day. |  |  |  |  |  |
| Each plot spans midnight to midnight, on a scale from 13 to 28 °C. |  |  |  |  |  |
| Source: the gibraltar dataset. |  |  |  |  |  |

------------------------------------------------------------------------

## About the data

The [gibraltar](../../../reference/data.gibraltar.md#great_tables.data.gibraltar) dataset has the observations made at Gibraltar Airport every half hour through May 2023: temperature, humidity, wind, pressure, and a description of the conditions such as `Mostly Cloudy` or `Light Rain with Thunder`. That's 1,431 rows, too many to read, so this table summarizes one week of them by day. Midweek, the strongest winds start to come from the east, and the two days with thunderstorms are among the coolest of the month.

## How it's built

The table uses Polars.

1.  **The conditions are ranked.** `kinds` lists the kinds of weather from the worst to the best, each with a pattern for the conditions it covers. `pl.coalesce()` over one `pl.when().then()` per kind gives each observation the position of the first pattern it matches, so the lowest number in a day is its worst weather.
2.  **The observations are grouped by day.** `group_by("date")` collects the times and the temperatures into lists, and finds the extremes, the mean humidity and the direction of the strongest wind. `pl.struct(x="hours", y="temps")` then packs the two lists into one value.
3.  **Icons and words go in one cell.** [fmt_icon()](../../../reference/GT.fmt_icon.md#great_tables.GT.fmt_icon) turns names like `cloud-bolt` into Font Awesome icons, and its `fill_color=` takes a dictionary of a color for each icon, made from `kinds`. [cols_merge()](../../../reference/GT.cols_merge.md#great_tables.GT.cols_merge) then puts the description beside the icon, so it doesn't depend on the picture alone.
4.  **The days share a scale.** [fmt_nanoplot()](../../../reference/GT.fmt_nanoplot.md#great_tables.GT.fmt_nanoplot) with `expand_x=[0, 24]` runs every plot from midnight to midnight, and `expand_y=[13, 28]` gives them the same temperature range, so a flat line means a day that stayed cool rather than a day with a narrow range of its own.
5.  **Values and their units are merged.** [cols_merge_range()](../../../reference/GT.cols_merge_range.md#great_tables.GT.cols_merge_range) makes `18.9-27.2 °C` from the low and the high, and a second [cols_merge()](../../../reference/GT.cols_merge.md#great_tables.GT.cols_merge) makes `11.2 from E` from the wind speed and its direction. The wind's units are in units notation in the column label, `{m s^-1}`.
6.  **A footnote explains a label.** [tab_footnote()](../../../reference/GT.tab_footnote.md#great_tables.GT.tab_footnote) with [column_labels()](../../../reference/loc.column_labels.md#great_tables.loc.column_labels) says what "Worst weather" means.

## The code

``` python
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

## API used

- [tab_header()](../../../reference/GT.tab_header.md#great_tables.GT.tab_header), [tab_stubhead()](../../../reference/GT.tab_stubhead.md#great_tables.GT.tab_stubhead), [cols_label()](../../../reference/GT.cols_label.md#great_tables.GT.cols_label), [tab_source_note()](../../../reference/GT.tab_source_note.md#great_tables.GT.tab_source_note)
- [fmt_date()](../../../reference/GT.fmt_date.md#great_tables.GT.fmt_date), [fmt_icon()](../../../reference/GT.fmt_icon.md#great_tables.GT.fmt_icon), [fmt_number()](../../../reference/GT.fmt_number.md#great_tables.GT.fmt_number), [fmt_percent()](../../../reference/GT.fmt_percent.md#great_tables.GT.fmt_percent)
- [fmt_nanoplot()](../../../reference/GT.fmt_nanoplot.md#great_tables.GT.fmt_nanoplot) with [nanoplot_options()](../../../reference/nanoplot_options.md#great_tables.nanoplot_options)
- [cols_merge()](../../../reference/GT.cols_merge.md#great_tables.GT.cols_merge), [cols_merge_range()](../../../reference/GT.cols_merge_range.md#great_tables.GT.cols_merge_range)
- [tab_footnote()](../../../reference/GT.tab_footnote.md#great_tables.GT.tab_footnote) with [column_labels()](../../../reference/loc.column_labels.md#great_tables.loc.column_labels)

See also the User Guide on [nanoplots](../../../user-guide/nanoplots.md), [merging columns](../../../user-guide/merging-columns.md) and [more formatting](../../../user-guide/more-formatting.md).
