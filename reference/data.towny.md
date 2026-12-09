# data.towny

Populations of all municipalities in Ontario from 1996 to 2021.

`data.towny=_read_csv(_towny_fname, dtype=_towny_dtype)`

A dataset containing census population data from six census years (1996 to 2021) for all 414 of
Ontario's local municipalities. The Municipal Act of Ontario (2001) defines a local municipality as
"a single-tier municipality or a lower-tier municipality". There are 173 single-tier municipalities
and 241 lower-tier municipalities representing 99 percent of Ontario's population and 17 percent of
its land use.

In the towny dataset we include information specific to each municipality such as location (in the
latitude and longitude columns), their website URLs, their classifications, and land area sizes
according to 2021 boundaries. Additionally, there are computed columns containing population density
values for each census year and population change values from adjacent census years.

The [towny](data.towny.md#great_tables.data.towny) dataset has a good deal to show in one table: the municipalities\' websites (for
[`fmt_url()`](GT.fmt_url.md#great_tables.GT.fmt_url)), populations as integers (for
[`fmt_integer()`](GT.fmt_integer.md#great_tables.GT.fmt_integer)), land areas and densities as decimals (for
[`fmt_number()`](GT.fmt_number.md#great_tables.GT.fmt_number)), and population changes as proportions (for
[`fmt_percent()`](GT.fmt_percent.md#great_tables.GT.fmt_percent)). The columns for the census years come in sets
that suit [`tab_spanner()`](GT.tab_spanner.md#great_tables.GT.tab_spanner), and the densities or the changes can be
colored with [`data_color()`](GT.data_color.md#great_tables.GT.data_color).

Imported from `great_tables.data`, [towny](data.towny.md#great_tables.data.towny) is a Pandas DataFrame (or a Polars one, if Pandas isn't
installed), and `data.pl.towny` gives it as a Polars DataFrame, as does
[`load_dataset()`](load_dataset.md#great_tables.load_dataset) with `tbl_type="polars"`. The examples gallery makes
a table from it in [Ontario's Most Crowded
Places](../examples/social/ontario-municipalities/index.md). The [*Working with
Datasets*](../user-guide/datasets.md) page of the **User Guide** has more on getting the datasets.

## Details

This is a dataset with 414 rows and 25 columns.

* `name`: The name of the municipality.
* `website`: The website for the municipality. This is missing if there isn't an official site.
* `status`: The status of the municipality. This is either `"lower-tier"` or `"single-tier"`. A
  single-tier municipality, which takes on all municipal duties outlined in the Municipal Act and
  other Provincial laws, is independent of an upper-tier municipality. Part of an upper-tier
  municipality is a lower-tier municipality. The upper-tier and lower-tier municipalities are
  responsible for carrying out the duties laid out in the Municipal Act and other provincial laws.
* `csd_type`: The Census Subdivision Type. This can be one of `"village"`, `"town"`, `"township"`,
  `"municipality"`, or `"city"`.
* `census_div`: The Census division, of which there are 49. This is made up of single-tier
  municipalities, regional municipalities, counties, and districts.
* `latitude`, `longitude`: The location of the municipality, given as latitude and longitude values
  in decimal degrees.
* `land_area_km2`: The total area of the local municipality in square kilometers.
* `population_1996`, `population_2001`, `population_2006`, `population_2011`, `population_2016`,
  `population_2021`: Population values for each municipality from the 1996 to 2021 census years.
* `density_1996`, `density_2001`, `density_2006`, `density_2011`, `density_2016`, `density_2021`:
  Population density values, calculated as persons per square kilometer, for each municipality from
  the 1996 to 2021 census years.
* `pop_change_1996_2001_pct`, `pop_change_2001_2006_pct`, `pop_change_2006_2011_pct`,
  `pop_change_2011_2016_pct`, `pop_change_2016_2021_pct`: Population changes between adjacent pairs
  of census years, from 1996 to 2021.

## Preview

Here is the dataset as an interactive table. Each column has its dtype and a profile of its values,
and the rows can be sorted, searched, and filtered by any column.

*\[Rich HTML output --- view on the documentation site\]*
