# Ten Years of the S&P 500, Month by Month

| Ten Years of the S&P 500, Month by Month |  |  |  |  |  |  |  |  |  |  |  |  |  |
|----|----|----|----|----|----|----|----|----|----|----|----|----|----|
| The change in the index in each month and each year from 2016 to 2025 |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  | Month |  |  |  |  |  |  |  |  |  |  |  | Year |
|  | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec |  |
| 2016 | −5.1% | −0.4% | +6.6% | +0.3% | +1.5% | +0.1% | +3.6% | −0.1% | −0.1% | −1.9% | +3.4% | +1.8% | +9.5% |
| 2017 | +1.8% | +3.7% | 0.0% | +0.9% | +1.2% | +0.5% | +1.9% | +0.1% | +1.9% | +2.2% | +2.8% | +1.0% | +19.4% |
| 2018 | +5.6% | −3.9% | −2.7% | +0.3% | +2.2% | +0.5% | +3.6% | +3.0% | +0.4% | −6.9% | +1.8% | −9.2% | −6.2% |
| 2019 | +7.9% | +3.0% | +1.8% | +3.9% | −6.6% | +6.9% | +1.3% | −1.8% | +1.7% | +2.0% | +3.4% | +2.9% | +28.9% |
| 2020 | −0.2% | −8.4% | −12.5% | +12.7% | +4.5% | +1.8% | +5.5% | +7.0% | −3.9% | −2.8% | +10.8% | +3.7% | +16.3% |
| 2021 | −1.1% | +2.6% | +4.2% | +5.2% | +0.5% | +2.2% | +2.3% | +2.9% | −4.8% | +6.9% | −0.8% | +4.4% | +26.9% |
| 2022 | −5.3% | −3.1% | +3.6% | −8.8% | 0.0% | −8.4% | +9.1% | −4.2% | −9.3% | +8.0% | +5.4% | −5.9% | −19.4% |
| 2023 | +6.2% | −2.6% | +3.5% | +1.5% | +0.2% | +6.5% | +3.1% | −1.8% | −4.9% | −2.2% | +8.9% | +4.4% | +24.2% |
| 2024 | +1.6% | +5.2% | +3.1% | −4.2% | +4.8% | +3.5% | +1.1% | +2.3% | +2.0% | −1.0% | +5.7% | −2.5% | +23.3% |
| 2025 | +2.7% | −1.4% | −5.8% | −0.8% | +6.2% | +5.0% | +2.2% | +1.9% | +3.5% | +2.3% | +0.1% | −0.1% | +16.4% |
| Changes are from close to close: each month's from the last close of the month before, and each year's from the last close of the year before. |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Source: the sp500 dataset, of the index's daily prices. |  |  |  |  |  |  |  |  |  |  |  |  |  |

------------------------------------------------------------------------

## About the data

The [sp500](../../../reference/data.sp500.md#great_tables.data.sp500) dataset has the daily prices of the S&P 500 index, an index of 500 large U.S. companies, from 1950 to 2025. These ten years take in the pandemic: the index fell 12.5% in March 2020 and rose 12.7% in April, its largest moves in a month of the ten years. It lost 19.4% in 2022, but rose in eight of the ten years, by the most in 2019, at 28.9%.

## How it's built

The table uses Polars.

1.  **Each month is reduced to its last close.** `group_by_dynamic()` buckets the days by month, and `last()` keeps the close of each month's last trading day. Starting from December 2015 gives January 2016 a month before it to be measured from.
2.  **The changes are computed, then pivoted.** `pct_change()` gives each month's change from the month before, and `pivot()` turns the long table of months into one row a year with a column for each month. The year's own change, from the December closes, is joined on as a last column.
3.  **The colors run from red to blue on domains that center no change.** [data_color()](../../../reference/GT.data_color.md#great_tables.GT.data_color) uses the `"RdBu"` palette on a domain set around zero, so a month that went nowhere is the pale middle. The year gets a wider domain of its own, since a year's change can be far larger than a month's.
4.  **The numbers carry their sign.** [fmt_percent()](../../../reference/GT.fmt_percent.md#great_tables.GT.fmt_percent) with `force_sign=True` writes a gain as `+2.5%`, so a loss is told from a gain by more than its color.
5.  **A rule sets the year apart.** [tab_style()](../../../reference/GT.tab_style.md#great_tables.GT.tab_style) with [borders()](../../../reference/style.borders.md#great_tables.style.borders) draws a thick line to the left of the year's column, over its label and its cells, and [text()](../../../reference/style.text.md#great_tables.style.text) sets its values in bold.

## The code

``` python
import polars as pl

from great_tables import GT, data, loc, style

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

# The index's close on the last trading day of each month, from the end of 2015
month_ends = (
    data.pl.sp500.with_columns(pl.col("date").str.to_date())
    .filter(pl.col("date") >= pl.date(2015, 12, 1))
    .sort("date")
    .group_by_dynamic("date", every="1mo")
    .agg(pl.col("close").last())
)

# Each month's change, from the close of the month before
monthly = month_ends.with_columns(
    year=pl.col("date").dt.year(),
    month=pl.col("date").dt.strftime("%b"),
    change=pl.col("close").pct_change(),
).filter(pl.col("year") >= 2016)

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
        subtitle="The change in the index in each month and each year from 2016 to 2025",
    )
    .tab_spanner(label="Month", columns=MONTHS)
    .cols_label(all_year="Year")
    .fmt_percent(decimals=1, force_sign=True)
    # Losses in red and gains in blue, on domains that center no change; the year has its own,
    # since a year's change can be far larger than a month's
    .data_color(columns=MONTHS, palette="RdBu", domain=[-0.13, 0.13])
    .data_color(columns="all_year", palette="RdBu", domain=[-0.3, 0.3])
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
```

## API used

- [tab_header()](../../../reference/GT.tab_header.md#great_tables.GT.tab_header), [tab_spanner()](../../../reference/GT.tab_spanner.md#great_tables.GT.tab_spanner), [cols_label()](../../../reference/GT.cols_label.md#great_tables.GT.cols_label), [cols_align()](../../../reference/GT.cols_align.md#great_tables.GT.cols_align), [tab_source_note()](../../../reference/GT.tab_source_note.md#great_tables.GT.tab_source_note)
- [fmt_percent()](../../../reference/GT.fmt_percent.md#great_tables.GT.fmt_percent)
- [data_color()](../../../reference/GT.data_color.md#great_tables.GT.data_color)
- [tab_style()](../../../reference/GT.tab_style.md#great_tables.GT.tab_style) with [borders()](../../../reference/style.borders.md#great_tables.style.borders) and [text()](../../../reference/style.text.md#great_tables.style.text), at [body()](../../../reference/loc.body.md#great_tables.loc.body) and [column_labels()](../../../reference/loc.column_labels.md#great_tables.loc.column_labels)

See also the User Guide on [colorizing with data](../../../user-guide/colorizing-with-data.md), [formatting values](../../../user-guide/formatting-values.md) and [styling the table body](../../../user-guide/styling-the-table-body.md).
