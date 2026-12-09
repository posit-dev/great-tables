# The World's Most Populous Countries

*\[Rich HTML output --- view on the documentation site\]*

# About the data

The [countrypops](../../../reference/data.countrypops.md#great_tables.data.countrypops) dataset has the population of 215 countries in every year from 1960 to 2025,
from the World Bank. India passed China in 2021, and China's population has fallen since. Some of
the other eight have grown far faster: Pakistan and Nigeria are more than five times their size in
1960 and Ethiopia six times, while Russia's population peaked in 1992 and is smaller now.

# How it's built

The table uses Pandas.

1.  **The table is computed in a few lines.** `nlargest()` picks the ten countries, and
    `assign()` adds their rank, their share of the total for 2025 and their growth since 1960,
    which `map()` looks up from a Series of the 1960 populations indexed by country code.
2.  **A list in each cell holds a whole history.** `groupby().agg(list)` gives each country its
    66 yearly populations as one list, each divided by the 1960 value, and `map()` puts it in a
    column of the table.
3.  **The plots share a scale.** By default, each nanoplot spans its own values, so every line
    would look alike. `expand_y=` widens every row to the same range, from 1 (no growth) to the
    largest growth, so the steeper lines are the faster-growing countries.
4.  **Codes become flags.** [fmt\_flag()](../../../reference/GT.fmt_flag.md#great_tables.GT.fmt_flag) turns the two-letter codes into flag icons, and
    [cols\_merge()](../../../reference/GT.cols_merge.md#great_tables.GT.cols_merge) puts the name beside each flag.
5.  **Large numbers are made compact.** [fmt\_number()](../../../reference/GT.fmt_number.md#great_tables.GT.fmt_number) with `compact=True` and `n_sigfig=3`
    writes 1,463,865,525 as `1.46B`, and a `pattern=` adds the `×` to the growth.

# The code

```python
from great_tables import GT, data, nanoplot_options

pops = data.pd.countrypops
in_1960 = pops[pops["year"] == 1960].set_index("country_code_3")["population"]
in_2025 = pops[pops["year"] == 2025]

# Each country's population in every year as a multiple of its population in 1960, as one list
# for the nanoplot
histories = (
    pops.assign(growth=pops["population"] / pops["country_code_3"].map(in_1960))
    .sort_values("year")
    .groupby("country_code_3")["growth"]
    .agg(list)
)

top_ten = (
    in_2025.nlargest(10, "population")
    .assign(
        rank=range(1, 11),
        share=lambda df: df["population"] / in_2025["population"].sum(),
        growth=lambda df: df["population"] / df["country_code_3"].map(in_1960),
        history=lambda df: df["country_code_3"].map(histories),
    )
    .loc[:, ["rank", "country_code_2", "country_name", "population", "share", "growth", "history"]]
)

countries_table = (
    GT(top_ten)
    .tab_header(
        title="The World's Most Populous Countries",
        subtitle="The ten largest in 2025, and how each has grown since 1960",
    )
    .cols_label(
        rank="",
        country_code_2="Country",
        population="Population",
        share="Share of the world",
        growth="Growth since 1960",
        history="1960 to 2025",
    )
    .fmt_flag(columns="country_code_2")
    .cols_merge(columns=["country_code_2", "country_name"], pattern="{0} {1}")
    .fmt_number(columns="population", compact=True, n_sigfig=3)
    .fmt_percent(columns="share", decimals=1)
    .fmt_number(columns="growth", decimals=1, pattern="{x}×")
    .fmt_nanoplot(
        columns="history",
        plot_type="line",
        # The same range on every row, from no growth to the most
        expand_y=[1, top_ten["growth"].max()],
        options=nanoplot_options(
            show_data_points=False,
            data_area_fill_color="#9BB7D4",
            data_line_stroke_color="#3A5F8A",
        ),
    )
    .cols_align(align="left", columns="country_code_2")
    .tab_source_note(
        source_note="The plots show each population as a multiple of its size in 1960, all on "
        "the same scale."
    )
    .tab_source_note(source_note="Source: the countrypops dataset, from the World Bank.")
)

countries_table
```

# API used

* [tab\_header()](../../../reference/GT.tab_header.md#great_tables.GT.tab_header), [cols\_label()](../../../reference/GT.cols_label.md#great_tables.GT.cols_label), [cols\_align()](../../../reference/GT.cols_align.md#great_tables.GT.cols_align), [tab\_source\_note()](../../../reference/GT.tab_source_note.md#great_tables.GT.tab_source_note)
* [fmt\_flag()](../../../reference/GT.fmt_flag.md#great_tables.GT.fmt_flag), [fmt\_number()](../../../reference/GT.fmt_number.md#great_tables.GT.fmt_number), [fmt\_percent()](../../../reference/GT.fmt_percent.md#great_tables.GT.fmt_percent)
* [fmt\_nanoplot()](../../../reference/GT.fmt_nanoplot.md#great_tables.GT.fmt_nanoplot) with [nanoplot\_options()](../../../reference/nanoplot_options.md#great_tables.nanoplot_options)
* [cols\_merge()](../../../reference/GT.cols_merge.md#great_tables.GT.cols_merge)

See also the User Guide on [nanoplots](../../../user-guide/nanoplots.md),
[formatting values](../../../user-guide/formatting-values.md) and
[merging columns](../../../user-guide/merging-columns.md).
