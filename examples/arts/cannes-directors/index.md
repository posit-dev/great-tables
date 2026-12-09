# The Regulars of Cannes

*\[Rich HTML output --- view on the documentation site\]*

# About the data

The [films](../../../reference/data.films.md#great_tables.data.films) dataset has the 1,895 films in competition at the Cannes Film Festival from 1946 to
2026, with each one's director, its countries of origin, its languages, its running time and its
page on IMDb. Eleven directors have had eight or more films in competition, and Ken Loach the
most, with 15 from 1981 to 2023. Eight of the eleven made their films in more than one country,
and six in more than one language.

# How it's built

The table uses Polars.

1.  **Each director's films are gathered in one pass.** Sorting the films by year before
    `group_by().agg()` lets `first()` and `last()` give each director's first and latest year, and
    their latest film's title and IMDb page, which `pl.format()` writes as a Markdown link.
2.  **The main country and language of each film are kept.** The data lists them like
    `"fr,it"`, with the main one first. A small function, `leading()`, takes the first of each
    film's and keeps those that differ, in the order the director first used them.
3.  **The codes become flags and names.** [fmt\_flag()](../../../reference/GT.fmt_flag.md#great_tables.GT.fmt_flag) turns the country codes into a row of
    flags, each with the country's name as its text alternative, while a dictionary and
    `replace_strict()` give the languages their names.
4.  **Rows are grouped by decade.** A column of each director's first decade, used as
    `groupname_col=`, makes a row group for each, and sorting by the first year keeps the groups
    in order.
5.  **Two years become a range, and a title a link.** [cols\_merge\_range()](../../../reference/GT.cols_merge_range.md#great_tables.GT.cols_merge_range) joins the first
    and last years with a dash, and [fmt\_url()](../../../reference/GT.fmt_url.md#great_tables.GT.fmt_url) turns each Markdown link into a link.

# The code

```python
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
```

# API used

* [tab\_header()](../../../reference/GT.tab_header.md#great_tables.GT.tab_header), [tab\_stubhead()](../../../reference/GT.tab_stubhead.md#great_tables.GT.tab_stubhead), [cols\_label()](../../../reference/GT.cols_label.md#great_tables.GT.cols_label), [tab\_source\_note()](../../../reference/GT.tab_source_note.md#great_tables.GT.tab_source_note)
* [fmt\_flag()](../../../reference/GT.fmt_flag.md#great_tables.GT.fmt_flag), [fmt\_url()](../../../reference/GT.fmt_url.md#great_tables.GT.fmt_url)
* [cols\_merge\_range()](../../../reference/GT.cols_merge_range.md#great_tables.GT.cols_merge_range)

See also the User Guide on [the header, footer and stub](../../../user-guide/header-footer-stub.md),
[merging columns](../../../user-guide/merging-columns.md) and
[more formatting](../../../user-guide/more-formatting.md).
