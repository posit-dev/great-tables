from great_tables import GT, data, nanoplot_options

pops = data.pd.countrypops
in_1960 = pops[pops["year"] == 1960].set_index("country_code_3")["population"]
in_2022 = pops[pops["year"] == 2022]

# Each country's population in every year as a multiple of its population in 1960, as one list
# for the nanoplot
histories = (
    pops.assign(growth=pops["population"] / pops["country_code_3"].map(in_1960))
    .sort_values("year")
    .groupby("country_code_3")["growth"]
    .agg(list)
)

top_ten = (
    in_2022.nlargest(10, "population")
    .assign(
        rank=range(1, 11),
        share=lambda df: df["population"] / in_2022["population"].sum(),
        growth=lambda df: df["population"] / df["country_code_3"].map(in_1960),
        history=lambda df: df["country_code_3"].map(histories),
    )
    .loc[:, ["rank", "country_code_2", "country_name", "population", "share", "growth", "history"]]
)

countries_table = (
    GT(top_ten)
    .tab_header(
        title="The World's Most Populous Countries",
        subtitle="The ten largest in 2022, and how each has grown since 1960",
    )
    .cols_label(
        rank="",
        country_code_2="Country",
        population="Population",
        share="Share of the world",
        growth="Growth since 1960",
        history="1960 to 2022",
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
