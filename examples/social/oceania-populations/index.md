# The Populations of Oceania

*\[Rich HTML output --- view on the documentation site\]*

# About the data

The [countrypops](../../../reference/data.countrypops.md#great_tables.data.countrypops) dataset is long: a row for each country in each year, from 1960 to 2025. This
table takes the seventeen countries of Oceania in three of those years. Australia and New Zealand
hold more than two thirds of the region's people, and Papua New Guinea has grown fastest. Four
of the islands of Micronesia had fewer people in 2020 than in 2000.

# How it's built

The table uses Polars.

1.  **Codes are mapped to regions.** `oceania` lists the countries of each region, which is easy
    to read and to edit, and a dictionary comprehension turns it around so that
    `replace_strict()` can look up each country's region.
2.  **The long data is pivoted wide.** `pivot(on="year", ...)` gives one column per year, named
    `2000`, `2010` and `2020`, and the change over the twenty years is computed from two of them.
3.  **The regions become row groups.** `groupname_col="region"` groups the countries, which stay
    sorted by their 2020 populations within each group.
4.  **Each group gets a total.** [summary\_rows()](../../../reference/GT.summary_rows.md#great_tables.GT.summary_rows) adds a `Total` row to every group, with a
    Polars expression that sums the three year columns, and [fmt\_integer()](../../../reference/vals.fmt_integer.md#great_tables.vals.fmt_integer) formats the
    results. `missing_text=""` leaves the change blank in those rows.
5.  **The groups are put in order.** [row\_group\_order()](../../../reference/GT.row_group_order.md#great_tables.GT.row_group_order) sets the regions from the most
    populous to the least, rather than in the order in which they first appear.
6.  **The table is made compact.** [opt\_vertical\_padding()](../../../reference/GT.opt_vertical_padding.md#great_tables.GT.opt_vertical_padding) with `scale=0.5` halves the
    space above and below the text, so the 21 rows take less room.

# The code

```python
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
    .cols_label(change="Change, 2000-2020")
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
```

# API used

* [tab\_header()](../../../reference/GT.tab_header.md#great_tables.GT.tab_header), [tab\_stubhead()](../../../reference/GT.tab_stubhead.md#great_tables.GT.tab_stubhead), [tab\_spanner()](../../../reference/GT.tab_spanner.md#great_tables.GT.tab_spanner), [cols\_label()](../../../reference/GT.cols_label.md#great_tables.GT.cols_label),
  [tab\_source\_note()](../../../reference/GT.tab_source_note.md#great_tables.GT.tab_source_note)
* [fmt\_integer()](../../../reference/GT.fmt_integer.md#great_tables.GT.fmt_integer), [fmt\_percent()](../../../reference/GT.fmt_percent.md#great_tables.GT.fmt_percent)
* [summary\_rows()](../../../reference/GT.summary_rows.md#great_tables.GT.summary_rows) with [fmt\_integer()](../../../reference/vals.fmt_integer.md#great_tables.vals.fmt_integer)
* [row\_group\_order()](../../../reference/GT.row_group_order.md#great_tables.GT.row_group_order), [opt\_vertical\_padding()](../../../reference/GT.opt_vertical_padding.md#great_tables.GT.opt_vertical_padding)

See also the User Guide on [summary rows](../../../user-guide/summary-rows.md),
[the header, footer and stub](../../../user-guide/header-footer-stub.md) and
[table options](../../../user-guide/table-options.md).
