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
