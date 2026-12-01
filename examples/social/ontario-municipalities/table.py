from great_tables import GT, data

densest = (
    data.pd.towny.nlargest(10, "density_2021")
    .assign(
        kind=lambda df: df["csd_type"].str.capitalize(),
        growth=lambda df: df["population_2021"] / df["population_2001"] - 1,
    )
    .loc[
        :,
        [
            "name",
            "kind",
            "census_div",
            "land_area_km2",
            "population_2021",
            "density_2021",
            "growth",
            "website",
        ],
    ]
)

municipalities_table = (
    GT(densest, rowname_col="name")
    .tab_header(
        title="Ontario's Most Crowded Places",
        subtitle="The ten municipalities with the most people per square kilometer in 2021",
    )
    .tab_stubhead(label="Municipality")
    .tab_spanner(label="In 2021", columns=["population_2021", "density_2021"])
    .cols_label(
        kind="Type",
        census_div="Census division",
        land_area_km2="Area, {{km^2}}",
        population_2021="Population",
        density_2021="People per {{km^2}}",
        growth="Growth since 2001",
        website="Website",
    )
    .fmt_number(columns="land_area_km2", decimals=1)
    .fmt_integer(columns=["population_2021", "density_2021"])
    .fmt_percent(columns="growth", decimals=0, force_sign=True)
    # Shade the growth from none (white) to the most
    .data_color(columns="growth", palette="Greens", domain=[0, densest["growth"].max()])
    # Link each website, showing its address without the scheme and the "www."
    .fmt_url(
        columns="website",
        label=lambda url: url.removeprefix("https://").removeprefix("www."),
    )
    .tab_source_note(source_note="Source: the towny dataset, from the Canadian census.")
)

municipalities_table
