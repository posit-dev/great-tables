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
        low="Low–high",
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
