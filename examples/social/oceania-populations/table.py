import polars as pl

from great_tables import GT, data, vals

# The countries of each region of Oceania, by their two-letter codes
oceania = {
    "Australasia": ["AU", "NZ"],
    "Melanesia": ["NC", "PG", "SB", "VU"],
    "Micronesia": ["FM", "GU", "KI", "MH", "MP", "NR", "PW"],
    "Polynesia": ["PF", "WS", "TO", "TV"],
}
country_to_region = {
    country: region for region, countries in oceania.items() for country in countries
}

populations = (
    data.pl.countrypops.filter(
        pl.col("country_code_2").is_in(list(country_to_region)),
        pl.col("year").is_in([2000, 2010, 2020]),
    )
    .with_columns(region=pl.col("country_code_2").replace_strict(country_to_region))
    # One column for each year
    .pivot(on="year", index=["region", "country_name"], values="population")
    .with_columns(change=pl.col("2020") / pl.col("2000") - 1)
    .sort("2020", descending=True)
)

oceania_table = (
    GT(populations, rowname_col="country_name", groupname_col="region")
    .tab_header(
        title="The Populations of Oceania",
        subtitle="Its countries in 2000, 2010 and 2020, grouped by region",
    )
    .tab_stubhead(label="Country")
    .tab_spanner(label="Population", columns=["2000", "2010", "2020"])
    .cols_label(change="Change, 2000–2020")
    .fmt_integer(columns=["2000", "2010", "2020"])
    .fmt_percent(columns="change", decimals=0, force_sign=True)
    .summary_rows(
        fns={"Total": pl.col("2000", "2010", "2020").sum()},
        fmt=vals.fmt_integer,
        missing_text="",
    )
    # The regions from the most populous to the least, rather than in the order of the data
    .row_group_order(groups=["Australasia", "Melanesia", "Polynesia", "Micronesia"])
    .opt_vertical_padding(scale=0.5)
    .tab_source_note(source_note="Source: the countrypops dataset, from the World Bank.")
)

oceania_table
