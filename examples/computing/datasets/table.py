from importlib.resources import files

import polars as pl

from great_tables import GT, data, loc, nanoplot_options, style

# The CSV files the datasets are read from, named like "01-countrypops.csv"
CSV_FILES = files("great_tables") / "data"


def describe(name: str) -> dict:
    """A dataset's size, its share of missing values, and the size of its file."""
    dataset = getattr(data.pl, name)
    (csv_file,) = (f for f in CSV_FILES.iterdir() if f.name.endswith(f"-{name}.csv"))
    missing = dataset.null_count().sum_horizontal().item()
    return {
        "dataset": f"[{name}](../../../reference/data.{name}.html)",
        # The first line of the dataset's docstring
        "about": getattr(data, name).__doc__.strip().splitlines()[0],
        "rows": dataset.height,
        "columns": dataset.width,
        "missing": missing / (dataset.height * dataset.width),
        "missing_bar": missing / (dataset.height * dataset.width),
        "size": len(csv_file.read_bytes()),
    }


datasets = pl.DataFrame([describe(name) for name in data.__all__ if name != "load_dataset"])

datasets_table = (
    GT(datasets)
    .tab_header(
        title="The Datasets That Come With Great Tables",
        subtitle="Their sizes, and how many of their values are missing",
    )
    .tab_spanner(label="Values missing", columns=["missing", "missing_bar"])
    .cols_label(
        dataset="Dataset",
        about="About",
        rows="Rows",
        columns="Columns",
        missing="",
        missing_bar="",
        size="File",
    )
    # Each name links to its page in the reference
    .fmt_url(columns="dataset")
    .fmt_integer(columns=["rows", "columns"])
    .fmt_percent(columns="missing", decimals=1)
    .fmt_nanoplot(
        columns="missing_bar",
        plot_type="bar",
        # One scale for every row, so the longest bar is the dataset with the most missing
        autoscale=True,
        plot_height="1.25em",
        options=nanoplot_options(
            data_bar_fill_color="#7A6FAC",
            data_bar_stroke_color="#4B4382",
            show_data_line=False,
        ),
    )
    .fmt_bytes(columns="size")
    # Keeps a size like "412.4 kB" on one line
    .tab_style(style=style.text(whitespace="nowrap"), locations=loc.body(columns="size"))
    .tab_source_note(source_note="File sizes are of the CSV files that the datasets are read from.")
    .tab_source_note(source_note="Source: the great_tables.data module.")
)

datasets_table
