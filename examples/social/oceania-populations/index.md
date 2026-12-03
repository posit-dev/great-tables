# The Populations of Oceania

| The Populations of Oceania |  |  |  |  |
|----|----|----|----|----|
| Its countries in 2000, 2010 and 2020, grouped by region |  |  |  |  |
| Country | Population |  |  | Change, 2000-2020 |
|  | 2000 | 2010 | 2020 |  |
| Australasia |  |  |  |  |
| Australia | 19,028,802 | 22,031,750 | 25,649,248 | +35% |
| New Zealand | 3,857,700 | 4,350,700 | 5,072,400 | +31% |
| Total | 22,886,502 | 26,382,450 | 30,721,648 |  |
| Melanesia |  |  |  |  |
| Papua New Guinea | 5,537,064 | 7,633,523 | 9,815,746 | +77% |
| Solomon Islands | 440,469 | 532,968 | 744,498 | +69% |
| Vanuatu | 186,281 | 238,248 | 298,858 | +60% |
| New Caledonia | 223,098 | 261,582 | 284,176 | +27% |
| Total | 6,386,912 | 8,666,321 | 11,143,278 |  |
| Polynesia |  |  |  |  |
| French Polynesia | 240,337 | 270,580 | 279,209 | +16% |
| Samoa | 181,685 | 193,023 | 211,944 | +17% |
| Tonga | 102,677 | 107,400 | 105,704 | +3% |
| Tuvalu | 9,544 | 10,614 | 10,399 | +9% |
| Total | 534,243 | 581,617 | 607,256 |  |
| Micronesia |  |  |  |  |
| Guam | 160,065 | 166,522 | 162,158 | +1% |
| Kiribati | 88,613 | 108,704 | 126,099 | +42% |
| Micronesia (Federated States) | 112,044 | 107,540 | 110,916 | −1% |
| Northern Mariana Islands | 68,356 | 54,091 | 47,528 | −30% |
| Marshall Islands | 50,706 | 52,044 | 42,706 | −16% |
| Palau | 19,178 | 18,396 | 17,792 | −7% |
| Nauru | 10,168 | 10,043 | 11,643 | +15% |
| Total | 509,130 | 517,340 | 518,842 |  |
| Source: the countrypops dataset, from the World Bank. |  |  |  |  |

------------------------------------------------------------------------

## About the data

The [countrypops](../../../reference/data.countrypops.md#great_tables.data.countrypops) dataset is long: a row for each country in each year, from 1960 to 2025. This table takes the seventeen countries of Oceania in three of those years. Australia and New Zealand hold more than two thirds of the region's people, and Papua New Guinea has grown fastest. Four of the islands of Micronesia had fewer people in 2020 than in 2000.

## How it's built

The table uses Polars.

1.  **Codes are mapped to regions.** `oceania` lists the countries of each region, which is easy to read and to edit, and a dictionary comprehension turns it around so that `replace_strict()` can look up each country's region.
2.  **The long data is pivoted wide.** `pivot(on="year", ...)` gives one column per year, named `2000`, `2010` and `2020`, and the change over the twenty years is computed from two of them.
3.  **The regions become row groups.** `groupname_col="region"` groups the countries, which stay sorted by their 2020 populations within each group.
4.  **Each group gets a total.** [summary_rows()](../../../reference/GT.summary_rows.md#great_tables.GT.summary_rows) adds a `Total` row to every group, with a Polars expression that sums the three year columns, and [fmt_integer()](../../../reference/vals.fmt_integer.md#great_tables.vals.fmt_integer) formats the results. `missing_text=""` leaves the change blank in those rows.
5.  **The groups are put in order.** [row_group_order()](../../../reference/GT.row_group_order.md#great_tables.GT.row_group_order) sets the regions from the most populous to the least, rather than in the order in which they first appear.
6.  **The table is made compact.** [opt_vertical_padding()](../../../reference/GT.opt_vertical_padding.md#great_tables.GT.opt_vertical_padding) with `scale=0.5` halves the space above and below the text, so the 21 rows take less room.

## The code

``` python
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

## API used

- [tab_header()](../../../reference/GT.tab_header.md#great_tables.GT.tab_header), [tab_stubhead()](../../../reference/GT.tab_stubhead.md#great_tables.GT.tab_stubhead), [tab_spanner()](../../../reference/GT.tab_spanner.md#great_tables.GT.tab_spanner), [cols_label()](../../../reference/GT.cols_label.md#great_tables.GT.cols_label), [tab_source_note()](../../../reference/GT.tab_source_note.md#great_tables.GT.tab_source_note)
- [fmt_integer()](../../../reference/GT.fmt_integer.md#great_tables.GT.fmt_integer), [fmt_percent()](../../../reference/GT.fmt_percent.md#great_tables.GT.fmt_percent)
- [summary_rows()](../../../reference/GT.summary_rows.md#great_tables.GT.summary_rows) with [fmt_integer()](../../../reference/vals.fmt_integer.md#great_tables.vals.fmt_integer)
- [row_group_order()](../../../reference/GT.row_group_order.md#great_tables.GT.row_group_order), [opt_vertical_padding()](../../../reference/GT.opt_vertical_padding.md#great_tables.GT.opt_vertical_padding)

See also the User Guide on [summary rows](../../../user-guide/summary-rows.md), [the header, footer and stub](../../../user-guide/header-footer-stub.md) and [table options](../../../user-guide/table-options.md).
