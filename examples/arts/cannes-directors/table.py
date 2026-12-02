import polars as pl

from great_tables import GT, data

# The names of the languages these directors made their films in
LANGUAGES = {"da": "Danish", "de": "German", "en": "English", "es": "Spanish", "fr": "French",
             "it": "Italian", "ja": "Japanese", "ko": "Korean", "sco": "Scots"}  # fmt: skip


def leading(column: str) -> pl.Expr:
    """The first value listed for each film (the main one), without repeats."""
    return pl.col(column).str.split(",").list.first().unique(maintain_order=True)


# The directors with eight or more films in competition (a pair of directors counts as one)
directors = (
    data.pl.films.sort("year")
    .group_by("director")
    .agg(
        films=pl.len(),
        first=pl.col("year").first(),
        last=pl.col("year").last(),
        countries=leading("countries_of_origin"),
        languages=leading("languages"),
        # The latest film, as a Markdown link to its IMDb page
        latest=pl.format("[{}]({})", pl.col("title").last(), pl.col("imdb_url").last()),
    )
    .filter(pl.col("films") >= 8)
    .with_columns(
        director=pl.col("director").str.replace(", ", " and "),
        countries=pl.col("countries").list.join(","),
        languages=pl.col("languages")
        .list.eval(pl.element().replace_strict(LANGUAGES))
        .list.join(", "),
        decade=pl.format("First in competition in the {}s", pl.col("first") // 10 * 10),
    )
    .sort("first", "films", descending=[False, True])
)

directors_table = (
    GT(directors, rowname_col="director", groupname_col="decade")
    .tab_header(
        title="The Regulars of Cannes",
        subtitle="The directors with eight or more films in competition at the festival, "
        "from 1946 to 2026",
    )
    .tab_stubhead(label="Director")
    .cols_label(
        films="Films",
        first="Years",
        countries="Countries",
        languages="Languages",
        latest="Latest film",
    )
    .cols_merge_range(col_begin="first", col_end="last")
    .fmt_flag(columns="countries")
    .fmt_url(columns="latest")
    .tab_source_note(
        source_note="The countries and languages are those listed first for each of their films. "
        "Each title links to the film's page on IMDb."
    )
    .tab_source_note(source_note="Source: the films dataset.")
)

directors_table
