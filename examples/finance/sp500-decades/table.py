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
        title="Seven Decades of the S&P 500",
        subtitle="How the index grew, and its best and worst days, from 1950 to 2015",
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
        # Ten years across, so that the 2010s, with only six, stop short
        expand_x=[0, 10],
        options=nanoplot_options(
            data_line_type="straight",
            show_data_points=False,
            data_area_fill_color="#9BB7D4",
            data_line_stroke_color="#3A5F8A",
        ),
    )
    .tab_footnote(footnote="From 2010 to 2015.", locations=loc.stub(rows=[6]))
    .tab_source_note(
        source_note="Per year: the growth that, compounded over the decade, takes the index from "
        "its start to its end. Each plot spans its own decade's range."
    )
    .tab_source_note(source_note="Source: the sp500 dataset, of the index's daily prices.")
)

decades_table
