import polars as pl

from great_tables import GT, data, loc, style

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

# The index's close on the last trading day of each month, from the end of 2005
month_ends = (
    data.pl.sp500.with_columns(pl.col("date").str.to_date())
    .filter(pl.col("date") >= pl.date(2005, 12, 1))
    .sort("date")
    .group_by_dynamic("date", every="1mo")
    .agg(pl.col("close").last())
)

# Each month's change, from the close of the month before
monthly = month_ends.with_columns(
    year=pl.col("date").dt.year(),
    month=pl.col("date").dt.strftime("%b"),
    change=pl.col("close").pct_change(),
).filter(pl.col("year") >= 2006)

# Each year's change, from the close of the year before
yearly = (
    month_ends.filter(pl.col("date").dt.month() == 12)
    .select(year=pl.col("date").dt.year(), all_year=pl.col("close").pct_change())
    .drop_nulls()
)

calendar = (
    monthly.pivot(on="month", index="year", values="change")
    .join(yearly, on="year")
    .select("year", *MONTHS, "all_year")
)

calendar_table = (
    GT(calendar, rowname_col="year")
    .tab_header(
        title="Ten Years of the S&P 500, Month by Month",
        subtitle="The change in the index in each month and each year from 2006 to 2015",
    )
    .tab_spanner(label="Month", columns=MONTHS)
    .cols_label(all_year="Year")
    .fmt_percent(decimals=1, force_sign=True)
    # Losses in red and gains in blue, on domains that center no change; the year has its own,
    # since a year's change can be far larger than a month's
    .data_color(columns=MONTHS, palette="RdBu", domain=[-0.17, 0.17])
    .data_color(columns="all_year", palette="RdBu", domain=[-0.4, 0.4])
    # A rule between the months and the year
    .tab_style(
        style=style.borders(sides="left", color="#888888", weight="3px"),
        locations=[loc.body(columns="all_year"), loc.column_labels(columns="all_year")],
    )
    .tab_style(style=style.text(weight="bold"), locations=loc.body(columns="all_year"))
    .cols_align(align="center")
    .tab_source_note(
        source_note="Changes are from close to close: each month's from the last close of the "
        "month before, and each year's from the last close of the year before."
    )
    .tab_source_note(source_note="Source: the sp500 dataset, of the index's daily prices.")
)

calendar_table
