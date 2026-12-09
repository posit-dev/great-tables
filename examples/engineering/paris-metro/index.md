# The Busiest Stations of the Paris Métro

*\[Rich HTML output --- view on the documentation site\]*

# About the data

The [metro](../../../reference/data.metro.md#great_tables.data.metro) dataset has the 321 stations of the Paris Métro, with where each one is, the Métro
lines that stop there, its connections to the region's other railways, and the passengers who
entered it in 2021. The five busiest are at mainline railway stations, led by the Gare du Nord
with 34.5 million. Châtelet meets the most lines of the ten, five of the Métro and three of the RER.

# How it's built

The table uses Pandas.

1.  **The ten busiest are picked.** `nlargest()` keeps the ten stations with the most passengers,
    already in order, and `loc[]` keeps the columns of the table.
2.  **The lines are shown as their logos.** The package comes with an SVG logo for each line,
    named like `metro_4.svg` and `rer_B.svg`. [fmt\_image()](../../../reference/GT.fmt_image.md#great_tables.GT.fmt_image), with `path=` set to their folder
    and a `file_pattern=` for each network, turns a cell like `"4, 5"` into the two logos, side by
    side.
3.  **Every logo has a text alternative.** `alt=` takes a pattern too, so a screen reader hears
    "Line 4" or "RER B" rather than a file name.
4.  **A spanner gathers the lines.** [tab\_spanner()](../../../reference/GT.tab_spanner.md#great_tables.GT.tab_spanner) puts the Métro, RER and Transilien
    columns under one label, and the mainline trains, which have no logos, are left as text.
5.  **Large counts are made compact.** [fmt\_number()](../../../reference/GT.fmt_number.md#great_tables.GT.fmt_number) with `compact=True` and `n_sigfig=3`
    writes 34,503,097 as `34.5M`, and [sub\_missing()](../../../reference/GT.sub_missing.md#great_tables.GT.sub_missing) leaves a station with no connections
    blank.

# The code

```python
from importlib.resources import files

from great_tables import GT, data

# The line logos that come with the package, named like "metro_4.svg" and "rer_B.svg"
LOGOS = files("great_tables") / "data/metro_images"

# The columns of the table, in order
COLUMNS = ["name", "location", "lines", "connect_rer", "connect_transilien", "connect_other",
           "passengers"]  # fmt: skip

# The ten busiest stations of the year, by the passengers who entered them
stations = (
    data.pd.metro.nlargest(10, "passengers")
    .loc[:, COLUMNS]
    # "Paris 8th, Paris 9th" is shortened to "Paris 8th, 9th"
    .assign(location=lambda df: df["location"].str.replace(", Paris ", ", "))
    .reset_index(drop=True)
)

metro_table = (
    GT(stations, rowname_col="name")
    .tab_header(
        title="The Busiest Stations of the Paris Métro",
        subtitle="The ten stations the most passengers entered in 2021, and the lines they meet",
    )
    .tab_stubhead(label="Station")
    .tab_spanner(label="Lines", columns=["lines", "connect_rer", "connect_transilien"])
    .cols_label(
        location="In",
        lines="Métro",
        connect_rer="RER",
        connect_transilien="Transilien",
        connect_other="Mainline trains",
        passengers="Passengers",
    )
    # The logos of the lines, with each line's name as the alternative text
    .fmt_image(columns="lines", path=LOGOS, file_pattern="metro_{}.svg", alt="Line {x}")
    .fmt_image(columns="connect_rer", path=LOGOS, file_pattern="rer_{}.svg", alt="RER {x}")
    .fmt_image(
        columns="connect_transilien",
        path=LOGOS,
        file_pattern="transilien_{}.svg",
        alt="Transilien {x}",
    )
    .cols_align(align="left", columns=["lines", "connect_rer", "connect_transilien"])
    .fmt_number(columns="passengers", compact=True, n_sigfig=3)
    .sub_missing(missing_text="")
    .tab_source_note(
        source_note="Passengers are the entries into each station over the year. The RER and the "
        "Transilien are the region's suburban rail networks."
    )
    .tab_source_note(source_note="Source: the metro dataset.")
)

metro_table
```

# API used

* [tab\_header()](../../../reference/GT.tab_header.md#great_tables.GT.tab_header), [tab\_stubhead()](../../../reference/GT.tab_stubhead.md#great_tables.GT.tab_stubhead), [tab\_spanner()](../../../reference/GT.tab_spanner.md#great_tables.GT.tab_spanner), [cols\_label()](../../../reference/GT.cols_label.md#great_tables.GT.cols_label),
  [cols\_align()](../../../reference/GT.cols_align.md#great_tables.GT.cols_align), [tab\_source\_note()](../../../reference/GT.tab_source_note.md#great_tables.GT.tab_source_note)
* [fmt\_image()](../../../reference/GT.fmt_image.md#great_tables.GT.fmt_image), [fmt\_number()](../../../reference/GT.fmt_number.md#great_tables.GT.fmt_number), [sub\_missing()](../../../reference/GT.sub_missing.md#great_tables.GT.sub_missing)

See also the User Guide on [more formatting](../../../user-guide/more-formatting.md) and
[accessibility](../../../user-guide/accessibility.md).
