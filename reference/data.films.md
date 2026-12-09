# data.films

Feature films in competition at the Cannes Film Festival.

`data.films=_read_csv(_films_fname, dtype=_films_dtype)`

Each entry in the [films](data.films.md#great_tables.data.films) is a feature film that appeared in the official selection during a
festival year (starting in 1946 and active to the present day). The `year` column refers to the
year of the festival and this figure doesn't always coincide with the release year of the film. The
film's title reflects the most common title of the film in English, where the `original_title`
column provides the title of the film in its spoken language (transliterated to Roman script where
necessary).

Most of the columns of [films](data.films.md#great_tables.data.films) are text, and several hold lists in a string: the directors, the
languages and the countries of origin are separated by commas. That makes [films](data.films.md#great_tables.data.films) a good dataset for
[`fmt_flag()`](GT.fmt_flag.md#great_tables.GT.fmt_flag), which shows a flag for each code in `"IT,FR"`, and for
[`fmt_url()`](GT.fmt_url.md#great_tables.GT.fmt_url), with the IMDB links. At 1,895 rows, it's also large enough
for an interactive [`GTI`](GTI.md#great_tables.GTI) table, with filters for the year or the country.

Imported from `great_tables.data`, [films](data.films.md#great_tables.data.films) is a Pandas DataFrame (or a Polars one, if Pandas isn't
installed), and `data.pl.films` gives it as a Polars DataFrame, as does
[`load_dataset()`](load_dataset.md#great_tables.load_dataset) with `tbl_type="polars"`. The examples gallery makes
tables from it in [The Regulars of Cannes](../examples/arts/cannes-directors/index.md) and [Every
Film in Competition at Cannes](../examples/interactive/cannes-films/index.md). The [*Working with
Datasets*](../user-guide/datasets.md) page of the **User Guide** has more on getting the datasets.

## Details

This is a dataset with 1,895 rows and 8 columns.

* `year`: The year of the festival in which the film was in competition.
* [title](loc.title.md#great_tables.loc.title), `original_title`: The [title](loc.title.md#great_tables.loc.title) field provides the film title used for English-speaking
  audiences. The `original_title` field is populated when [title](loc.title.md#great_tables.loc.title) differs greatly from the non-English
  original.
* `director`: The director or set of co-directors for the film. Multiple directors are separated by
  a comma.
* `languages`: The languages spoken in the film in the order of appearance. This consists of ISO 639
  language codes (primarily as two-letter codes, but using three-letter codes where necessary).
* `countries_of_origin`: The country or countries of origin for the production. Here, 2-letter ISO
  3166-1 country codes (set in uppercase) are used.
* `run_time`: The run time of the film in hours and minutes. This is given as a string in the format
  `<x>h <y>m`.
* `imdb_url`: The URL of the film's information page in the Internet Movie Database (IMDB).

## Preview

Here is the dataset as an interactive table. Each column has its dtype and a profile of its values,
and the rows can be sorted, searched, and filtered by any column.

*\[Rich HTML output --- view on the documentation site\]*
