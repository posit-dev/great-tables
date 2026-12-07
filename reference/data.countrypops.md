# data.countrypops

Yearly populations of countries from 1960 to 2025.

`data.countrypops=_read_csv(_countrypops_fname, dtype=_countrypops_dtype)`

A dataset that presents yearly, total populations of countries. Total population is based on counts of all residents regardless of legal status or citizenship. Country identifiers include the English-language country names, and the 2- and 3-letter ISO 3166-1 country codes. Each row contains a population value for a given year (from 1960 to 2025). Any missing values for populations indicate the non-existence of the entity during that year.

With one row for each country and year, [countrypops](../reference/data.countrypops.md#great_tables.data.countrypops) is a long table, and most tables made from it take a slice of it first: a few countries over the years, or every country in one year. The populations are large integers, which read well with [`fmt_integer()`](../reference/GT.fmt_integer.md#great_tables.GT.fmt_integer) or, shortened (as `43.84M`), with [`fmt_number()`](../reference/GT.fmt_number.md#great_tables.GT.fmt_number) and `compact=True`. The country codes can be shown as flags with [`fmt_flag()`](../reference/GT.fmt_flag.md#great_tables.GT.fmt_flag), and a country's populations over the years, gathered into a list, make a [`fmt_nanoplot()`](../reference/GT.fmt_nanoplot.md#great_tables.GT.fmt_nanoplot). Namibia's 2-letter code is `"NA"`, which is read as text, not as a missing value.

Imported from `great_tables.data`, [countrypops](../reference/data.countrypops.md#great_tables.data.countrypops) is a Pandas DataFrame (or a Polars one, if Pandas isn't installed), and `data.pl.countrypops` gives it as a Polars DataFrame, as does [`load_dataset()`](../reference/load_dataset.md#great_tables.load_dataset) with `tbl_type="polars"`. The examples gallery makes tables from it in [The World's Most Populous Countries](../examples/social/most-populous-countries/index.md) and [The Populations of Oceania](../examples/social/oceania-populations/index.md). The [*Working with Datasets*](../user-guide/datasets.md) page of the **User Guide** has more on getting the datasets.

## Details

This is a dataset with 14,190 rows and 5 columns.

- `country_name`: The name of the country.
- `country_code_2`, `country_code_3`: The 2- and 3-letter ISO 3166-1 country codes.
- `year`: The year for the population estimate.
- `population`: The population estimate, midway through the year.

## Preview

Here is the dataset as an interactive table. Each column has its dtype and a profile of its values, and the rows can be sorted, searched, and filtered by any column.

| country_name | country_code_2 | country_code_3 | year | population |
|--------------|----------------|----------------|------|------------|
| Aruba        | AW             | ABW            | 1960 | 54922      |
| Aruba        | AW             | ABW            | 1961 | 55578      |
| Aruba        | AW             | ABW            | 1962 | 56320      |
| Aruba        | AW             | ABW            | 1963 | 57002      |
| Aruba        | AW             | ABW            | 1964 | 57619      |
| Aruba        | AW             | ABW            | 1965 | 58190      |
| Aruba        | AW             | ABW            | 1966 | 58694      |
| Aruba        | AW             | ABW            | 1967 | 58990      |
| Aruba        | AW             | ABW            | 1968 | 59069      |
| Aruba        | AW             | ABW            | 1969 | 59052      |
