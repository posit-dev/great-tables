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
