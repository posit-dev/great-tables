# Ten Years of the S&P 500, Month by Month

| Ten Years of the S&P 500, Month by Month |  |  |  |  |  |  |  |  |  |  |  |  |  |
|----|----|----|----|----|----|----|----|----|----|----|----|----|----|
| The change in the index in each month and each year from 2006 to 2015 |  |  |  |  |  |  |  |  |  |  |  |  |  |
|  | Month |  |  |  |  |  |  |  |  |  |  |  | Year |
|  | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec |  |
| 2006 | +2.5% | 0.0% | +1.1% | +1.2% | −3.1% | 0.0% | +0.5% | +2.1% | +2.5% | +3.2% | +1.6% | +1.3% | +13.6% |
| 2007 | +1.4% | −2.2% | +1.0% | +4.3% | +3.3% | −1.8% | −3.2% | +1.3% | +3.6% | +1.5% | −4.4% | −0.9% | +3.5% |
| 2008 | −6.1% | −3.5% | −0.6% | +4.8% | +1.1% | −8.6% | −1.0% | +1.2% | −9.1% | −16.9% | −7.5% | +0.8% | −38.5% |
| 2009 | −8.6% | −11.0% | +8.5% | +9.4% | +5.3% | 0.0% | +7.4% | +3.4% | +3.6% | −2.0% | +5.7% | +1.8% | +23.5% |
| 2010 | −3.7% | +2.9% | +5.9% | +1.5% | −8.2% | −5.4% | +6.9% | −4.7% | +8.8% | +3.7% | −0.2% | +6.5% | +12.8% |
| 2011 | +2.3% | +3.2% | −0.1% | +2.8% | −1.4% | −1.8% | −2.1% | −5.7% | −7.2% | +10.8% | −0.5% | +0.9% | 0.0% |
| 2012 | +4.4% | +4.1% | +3.1% | −0.7% | −6.3% | +4.0% | +1.3% | +2.0% | +2.4% | −2.0% | +0.3% | +0.7% | +13.4% |
| 2013 | +5.0% | +1.1% | +3.6% | +1.8% | +2.1% | −1.5% | +4.9% | −3.1% | +3.0% | +4.5% | +2.8% | +2.4% | +29.6% |
| 2014 | −3.6% | +4.3% | +0.7% | +0.6% | +2.1% | +1.9% | −1.5% | +3.8% | −1.6% | +2.3% | +2.5% | −0.4% | +11.4% |
| 2015 | −3.1% | +5.5% | −1.7% | +0.9% | +1.0% | −2.1% | +2.0% | −6.3% | −2.6% | +8.3% | +0.1% | −1.8% | −0.7% |
| Changes are from close to close: each month's from the last close of the month before, and each year's from the last close of the year before. |  |  |  |  |  |  |  |  |  |  |  |  |  |
| Source: the sp500 dataset, of the index's daily prices. |  |  |  |  |  |  |  |  |  |  |  |  |  |

## About the data

The [sp500](../../../reference/data.sp500.md#great_tables.data.sp500) dataset has the daily prices of the S&P 500 index, an index of 500 large U.S. companies, from 1950 to 2015. These ten years take in the financial crisis: the index lost 38.5% in 2008, falling 16.9% in October alone, and then rose in four of the next five years, by the most in 2013, at 29.6%.

## How it's built

The table uses Polars.

1.  **Each month is reduced to its last close.** `group_by_dynamic()` buckets the days by month, and `last()` keeps the close of each month's last trading day. Starting from December 2005 gives January 2006 a month before it to be measured from.
2.  **The changes are computed, then pivoted.** `pct_change()` gives each month's change from the month before, and `pivot()` turns the long table of months into one row a year with a column for each month. The year's own change, from the December closes, is joined on as a last column.
3.  **The colors run from red to blue on domains that center no change.** [data_color()](../../../reference/GT.data_color.md#great_tables.GT.data_color) uses the `"RdBu"` palette on a domain set around zero, so a month that went nowhere is the pale middle. The year gets a wider domain of its own, since a year's change can be far larger than a month's.
4.  **The numbers carry their sign.** [fmt_percent()](../../../reference/GT.fmt_percent.md#great_tables.GT.fmt_percent) with `force_sign=True` writes a gain as `+2.5%`, so a loss is told from a gain by more than its color.
5.  **A rule sets the year apart.** [tab_style()](../../../reference/GT.tab_style.md#great_tables.GT.tab_style) with [borders()](../../../reference/style.borders.md#great_tables.style.borders) draws a thick line to the left of the year's column, over its label and its cells, and [text()](../../../reference/style.text.md#great_tables.style.text) sets its values in bold.

## The code

``` python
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
```

## API used

- [tab_header()](../../../reference/GT.tab_header.md#great_tables.GT.tab_header), [tab_spanner()](../../../reference/GT.tab_spanner.md#great_tables.GT.tab_spanner), [cols_label()](../../../reference/GT.cols_label.md#great_tables.GT.cols_label), [cols_align()](../../../reference/GT.cols_align.md#great_tables.GT.cols_align), [tab_source_note()](../../../reference/GT.tab_source_note.md#great_tables.GT.tab_source_note)
- [fmt_percent()](../../../reference/GT.fmt_percent.md#great_tables.GT.fmt_percent)
- [data_color()](../../../reference/GT.data_color.md#great_tables.GT.data_color)
- [tab_style()](../../../reference/GT.tab_style.md#great_tables.GT.tab_style) with [borders()](../../../reference/style.borders.md#great_tables.style.borders) and [text()](../../../reference/style.text.md#great_tables.style.text), at [body()](../../../reference/loc.body.md#great_tables.loc.body) and [column_labels()](../../../reference/loc.column_labels.md#great_tables.loc.column_labels)

See also the User Guide on [colorizing with data](../../../user-guide/colorizing-with-data.md), [formatting values](../../../user-guide/formatting-values.md) and [styling the table body](../../../user-guide/styling-the-table-body.md).
