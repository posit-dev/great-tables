# Eight Decades of the S&P 500

*\[Rich HTML output --- view on the documentation site\]*

# About the data

The [sp500](../../../reference/data.sp500.md#great_tables.data.sp500) dataset has the daily prices of the S&P 500 index from 1950 to 2025. The 1990s grew
the fastest, at 15.1% a year, and the 2000s were the only decade to end lower than they began.
The 1980s had both the deepest fall, the 20.5% of October 19, 1987, and one of the sharpest
recoveries, two days later. The 2020s have had the next deepest fall, the 12.0% of March 16, 2020,
and the second-best day, the 9.5% of April 9, 2025. The shares traded each day grew more than
two-thousandfold over the eight decades.

# How it's built

The table uses Pandas.

1.  **One function sums up each decade.** `groupby().apply()` passes the days of each decade to
    `summarize()`, which returns a Series: the decade's first and last close, the growth a year
    that takes one to the other, its best and worst days with their dates, and its prices.
2.  **A dictionary in a cell is a whole plot.** `summarize()` keeps the close at the end of each
    month as a dictionary of `x` (years since the decade began) and `y` (the closes), and
    [fmt\_nanoplot()](../../../reference/GT.fmt_nanoplot.md#great_tables.GT.fmt_nanoplot) draws it as a line. `expand_x=[0, 10]` gives every row ten years across,
    so the 2020s, with only six years in the data, stop short.
3.  **Each day's change and date share a cell.** [cols\_merge()](../../../reference/GT.cols_merge.md#great_tables.GT.cols_merge) with a `pattern=` of
    `"{0} on {1}"` writes the change and the date of the best and worst days as one phrase, after
    [fmt\_percent()](../../../reference/GT.fmt_percent.md#great_tables.GT.fmt_percent) and [fmt\_date()](../../../reference/GT.fmt_date.md#great_tables.GT.fmt_date) have formatted each part.
4.  **Spanners group the columns.** [tab\_spanner()](../../../reference/GT.tab_spanner.md#great_tables.GT.tab_spanner) puts the index's path under one label
    and its biggest days under another, so the short labels below them read clearly.
5.  **A footnote marks the short decade.** [tab\_footnote()](../../../reference/GT.tab_footnote.md#great_tables.GT.tab_footnote) on the stub's last row, with
    [stub()](../../../reference/loc.stub.md#great_tables.loc.stub), says that the 2020s run only to 2025.
6.  **Volumes are made compact.** [fmt\_number()](../../../reference/GT.fmt_number.md#great_tables.GT.fmt_number) with `compact=True` and `n_sigfig=3` writes
    the shares traded each day as `2.19M` or `4.50B`.

# The code

```python
import pandas as pd

from great_tables import GT, data, loc, nanoplot_options

sp500 = data.pd.sp500.assign(date=lambda df: pd.to_datetime(df["date"])).sort_values("date")
sp500 = sp500.assign(
    decade=sp500["date"].dt.year // 10 * 10,
    change=sp500["close"].pct_change(),
)


def summarize(days: pd.DataFrame) -> pd.Series:
    """The decade's start and end, its yearly growth, its best and worst days and its prices."""
    first, last = days.iloc[0], days.iloc[-1]
    years = (last["date"] - first["date"]).days / 365.25
    best, worst = days.loc[days["change"].idxmax()], days.loc[days["change"].idxmin()]
    # The close at the end of each month, at its time in years since the decade began
    month_ends = days.groupby(days["date"].dt.to_period("M")).last()
    since = month_ends["date"].dt.year - days.name + month_ends["date"].dt.month / 12
    return pd.Series(
        {
            "start": first["close"],
            "end": last["close"],
            "per_year": (last["close"] / first["close"]) ** (1 / years) - 1,
            "best": best["change"],
            "best_date": best["date"].date(),
            "worst": worst["change"],
            "worst_date": worst["date"].date(),
            "volume": days["volume"].mean(),
            "closes": {"x": since.tolist(), "y": month_ends["close"].tolist()},
        }
    )


decades = (
    sp500.groupby("decade")[sp500.columns]
    .apply(summarize)
    .reset_index()
    .assign(decade=lambda df: df["decade"].astype(str) + "s")
)

decades_table = (
    GT(decades, rowname_col="decade")
    .tab_header(
        title="Eight Decades of the S&P 500",
        subtitle="How the index grew, and its best and worst days, from 1950 to 2025",
    )
    .tab_spanner(label="The index", columns=["start", "end", "per_year", "closes"])
    .tab_spanner(label="Its biggest days", columns=["best", "best_date", "worst", "worst_date"])
    .cols_label(
        start="Start",
        end="End",
        per_year="Per year",
        closes="Each month's close",
        best="Rise",
        worst="Fall",
        volume="Shares a day",
    )
    .fmt_number(columns=["start", "end"], decimals=0)
    .fmt_percent(columns="per_year", decimals=1, force_sign=True)
    .fmt_percent(columns=["best", "worst"], decimals=1, force_sign=True)
    .fmt_date(columns=["best_date", "worst_date"], date_style="m_day_year")
    .cols_merge(columns=["best", "best_date"], pattern="{0} on {1}")
    .cols_merge(columns=["worst", "worst_date"], pattern="{0} on {1}")
    .fmt_number(columns="volume", compact=True, n_sigfig=3)
    .fmt_nanoplot(
        columns="closes",
        plot_type="line",
        # Ten years across, so that the 2020s, with only six, stop short
        expand_x=[0, 10],
        options=nanoplot_options(
            data_line_type="straight",
            show_data_points=False,
            data_area_fill_color="#9BB7D4",
            data_line_stroke_color="#3A5F8A",
        ),
    )
    .tab_footnote(footnote="From 2020 to 2025.", locations=loc.stub(rows=[7]))
    .tab_source_note(
        source_note="Per year: the growth that, compounded over the decade, takes the index from "
        "its start to its end. Each plot spans its own decade's range."
    )
    .tab_source_note(source_note="Source: the sp500 dataset, of the index's daily prices.")
)

decades_table
```

# API used

* [tab\_header()](../../../reference/GT.tab_header.md#great_tables.GT.tab_header), [tab\_spanner()](../../../reference/GT.tab_spanner.md#great_tables.GT.tab_spanner), [cols\_label()](../../../reference/GT.cols_label.md#great_tables.GT.cols_label), [tab\_source\_note()](../../../reference/GT.tab_source_note.md#great_tables.GT.tab_source_note),
  [tab\_footnote()](../../../reference/GT.tab_footnote.md#great_tables.GT.tab_footnote)
* [fmt\_number()](../../../reference/GT.fmt_number.md#great_tables.GT.fmt_number), [fmt\_percent()](../../../reference/GT.fmt_percent.md#great_tables.GT.fmt_percent), [fmt\_date()](../../../reference/GT.fmt_date.md#great_tables.GT.fmt_date)
* [cols\_merge()](../../../reference/GT.cols_merge.md#great_tables.GT.cols_merge)
* [fmt\_nanoplot()](../../../reference/GT.fmt_nanoplot.md#great_tables.GT.fmt_nanoplot) with [nanoplot\_options()](../../../reference/nanoplot_options.md#great_tables.nanoplot_options)

See also the User Guide on [nanoplots](../../../user-guide/nanoplots.md),
[merging columns](../../../user-guide/merging-columns.md) and [footnotes](../../../user-guide/footnotes.md).
