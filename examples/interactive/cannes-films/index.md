# Every Film in Competition at Cannes

*\[Rich HTML output --- view on the documentation site\]*

# About the data

The [films](../../../reference/data.films.md#great_tables.data.films) dataset has the 1,895 films in competition at the Cannes Film Festival from 1946 to
2026, with each one's director, its original title when it was released in English under
another, its running time and its page on IMDb. That's too many rows for a static table, so this
one is interactive: search for a title or a director, narrow the years or the running times with
the filters under the column labels, sort by any column, and page through the rest.

# How it's built

The table uses Polars.

1.  **The running times become numbers.** The data writes them like `"1h 30m"`, so
    `str.extract()` pulls out the hours and the minutes, and the table has the total in minutes,
    which can be sorted and filtered as a number.
2.  **A [GTI](../../../reference/GTI.md#great_tables.GTI) table is built like a [GT](../../../reference/GT.md#great_tables.GT) table.** [GTI()](../../../reference/GTI.md#great_tables.GTI) takes the data, and [tab\_header()](../../../reference/GT.tab_header.md#great_tables.GT.tab_header),
    [cols\_label()](../../../reference/GT.cols_label.md#great_tables.GT.cols_label), the `fmt_*()` methods and [tab\_source\_note()](../../../reference/GT.tab_source_note.md#great_tables.GT.tab_source_note) work as they do
    for a static table. [fmt\_url()](../../../reference/GT.fmt_url.md#great_tables.GT.fmt_url) makes each title a link to its IMDb page.
3.  **Searching, sorting and paging come with the table.** The search button in the bar below
    the table (or the `/` key) opens a field that finds a title, an original title or a director
    in any row, not only those on the page. Each column sorts from the arrows under its label, and
    the rows come in pages of ten.
4.  **Two columns get range filters.** [i\_cols\_filter()](../../../reference/GTI.i_cols_filter.md#great_tables.GTI.i_cols_filter) with `type="range"` gives the
    year and the running time a filter of a lowest and a highest value.
5.  **The table opens sorted.** [i\_view()](../../../reference/GTI.i_view.md#great_tables.GTI.i_view) with `sort="-year"` shows the latest films
    first, as the table's starting view, and the reader can sort by any column from there.

# The code

```python
import polars as pl

from great_tables import GTI, data

# Every film in competition, with its run time (given like "1h 30m") in minutes
films = data.pl.films.select(
    "year",
    title=pl.format("[{}]({})", "title", "imdb_url"),
    original_title="original_title",
    director="director",
    minutes=pl.col("run_time").str.extract(r"(\d+)h").cast(pl.Int32).fill_null(0) * 60
    + pl.col("run_time").str.extract(r"(\d+)m").cast(pl.Int32).fill_null(0),
)

films_table = (
    GTI(films)
    .tab_header(
        title="Every Film in Competition at Cannes",
        subtitle="The 1,895 films from 1946 to 2026, to search, filter and sort",
    )
    .cols_label(
        year="Year",
        title="Film",
        original_title="Original title",
        director="Director",
        minutes="Minutes",
    )
    .fmt_integer(columns="year", use_seps=False)
    # Each title links to the film's page on IMDb
    .fmt_url(columns="title")
    .sub_missing(columns="original_title", missing_text="")
    .tab_source_note(
        source_note="An original title is given for the films released under another title in "
        "English. Each title links to the film's page on IMDb."
    )
    .tab_source_note(source_note="Source: the films dataset.")
    # Searching, sorting and paging are on by default; the year and the run time get filters,
    # and the latest films are shown first
    .i_cols_filter(columns=["year", "minutes"], type="range")
    .i_view(sort="-year")
)

films_table
```

# API used

* [GTI](../../../reference/GTI.md#great_tables.GTI), with [tab\_header()](../../../reference/GT.tab_header.md#great_tables.GT.tab_header), [cols\_label()](../../../reference/GT.cols_label.md#great_tables.GT.cols_label), [tab\_source\_note()](../../../reference/GT.tab_source_note.md#great_tables.GT.tab_source_note)
* [fmt\_integer()](../../../reference/GT.fmt_integer.md#great_tables.GT.fmt_integer), [fmt\_url()](../../../reference/GT.fmt_url.md#great_tables.GT.fmt_url), [sub\_missing()](../../../reference/GT.sub_missing.md#great_tables.GT.sub_missing)
* [i\_cols\_filter()](../../../reference/GTI.i_cols_filter.md#great_tables.GTI.i_cols_filter), [i\_view()](../../../reference/GTI.i_view.md#great_tables.GTI.i_view)

See also the User Guide on [GTI tables](../../../user-guide/gti-tables.md) and
[interactive tables](../../../user-guide/interactive-tables.md).
