# Ontario's Most Crowded Places

*\[Rich HTML output --- view on the documentation site\]*

# About the data

The [towny](../../../reference/data.towny.md#great_tables.data.towny) dataset has every one of Ontario's 414 local municipalities, with its census
populations from 1996 to 2021, its land area, its website and the census division it's in. Most of
the densest ten are around Toronto, and they've grown at very different rates: Toronto itself by
13% in twenty years, and Brampton, next door, has doubled.

# How it's built

The table uses Pandas.

1.  **The rows are chosen and the new columns made in one chain.** `nlargest()` picks the ten
    densest municipalities, `assign()` adds the growth since 2001 and capitalizes the type, and
    `loc[]` keeps the columns in the order of the table.
2.  **The units are in the labels.** [cols\_label()](../../../reference/GT.cols_label.md#great_tables.GT.cols_label) reads units notation between double
    braces, so `"Area, {{km^2}}"` sets the 2 as a superscript, with no HTML.
3.  **The websites are links.** [fmt\_url()](../../../reference/GT.fmt_url.md#great_tables.GT.fmt_url) makes each address a link, and its `label=`
    takes a function, which here drops the `https://` and the `www.` to leave the short name.
4.  **The growth is shaded.** [data\_color()](../../../reference/GT.data_color.md#great_tables.GT.data_color) fills the cells from white for no growth to dark
    green for the most, and sets each value's text in black or white to contrast with its cell.
5.  **A spanner marks the year.** [tab\_spanner()](../../../reference/GT.tab_spanner.md#great_tables.GT.tab_spanner) puts "In 2021" over the population and
    density, which the other columns aren't tied to.

# The code

```python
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
```

# API used

* [tab\_header()](../../../reference/GT.tab_header.md#great_tables.GT.tab_header), [tab\_stubhead()](../../../reference/GT.tab_stubhead.md#great_tables.GT.tab_stubhead), [tab\_spanner()](../../../reference/GT.tab_spanner.md#great_tables.GT.tab_spanner), [cols\_label()](../../../reference/GT.cols_label.md#great_tables.GT.cols_label),
  [tab\_source\_note()](../../../reference/GT.tab_source_note.md#great_tables.GT.tab_source_note)
* [fmt\_number()](../../../reference/GT.fmt_number.md#great_tables.GT.fmt_number), [fmt\_integer()](../../../reference/GT.fmt_integer.md#great_tables.GT.fmt_integer), [fmt\_percent()](../../../reference/GT.fmt_percent.md#great_tables.GT.fmt_percent), [fmt\_url()](../../../reference/GT.fmt_url.md#great_tables.GT.fmt_url)
* [data\_color()](../../../reference/GT.data_color.md#great_tables.GT.data_color)

See also the User Guide on [column labels](../../../user-guide/column-labels.md),
[colorizing with data](../../../user-guide/colorizing-with-data.md) and
[more formatting](../../../user-guide/more-formatting.md).
