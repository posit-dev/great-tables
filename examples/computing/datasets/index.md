# The Datasets That Come With Great Tables

| The Datasets That Come With Great Tables |  |  |  |  |  |  |
|----|----|----|----|----|----|----|
| Their sizes, and how many of their values are missing |  |  |  |  |  |  |
| Dataset | About | Rows | Columns | Values missing |  | File |
|  |  |  |  |  |  |  |
| [countrypops](../../../reference/data.countrypops.md) | Yearly populations of countries from 1960 to 2025. | 14,190 | 5 | 0.0% | 4.2E−04 | 432.2 kB |
| [sza](../../../reference/data.sza.md) | Twice hourly solar zenith angles by month & latitude. | 816 | 4 | 6.6% | 0.066 | 12.9 kB |
| [gtcars](../../../reference/data.gtcars.md) | Deluxe automobiles from the 2014-2017 period. | 47 | 15 | 0.4% | 4.3E−03 | 4.2 kB |
| [sp500](../../../reference/data.sp500.md) | Daily S&P 500 Index data from 1950 to 2025. | 19,121 | 7 | 0.0% | 0 | 1.1 MB |
| [pizzaplace](../../../reference/data.pizzaplace.md) | A year of pizza sales from a pizza place. | 49,574 | 7 | 0.0% | 0 | 2.8 MB |
| [exibble](../../../reference/data.exibble.md) | A toy example table for testing with great_tables: exibble. | 8 | 9 | 8.3% | 0.083 | 574 B |
| [towny](../../../reference/data.towny.md) | Populations of all municipalities in Ontario from 1996 to 2021. | 414 | 25 | 0.3% | 2.6E−03 | 81 kB |
| [peeps](../../../reference/data.peeps.md) | A table of personal information for people all over the world. | 100 | 14 | 5.0% | 0.050 | 12.5 kB |
| [films](../../../reference/data.films.md) | Feature films in competition at the Cannes Film Festival. | 1,895 | 8 | 6.4% | 0.064 | 194.7 kB |
| [metro](../../../reference/data.metro.md) | The stations of the Paris Metro. | 321 | 11 | 42.6% | 0.43 | 21.8 kB |
| [gibraltar](../../../reference/data.gibraltar.md) | Weather conditions in Gibraltar, May 2023. | 1,431 | 10 | 0.0% | 0 | 79 kB |
| [constants](../../../reference/data.constants.md) | The fundamental physical constants. | 354 | 6 | 12.0% | 0.12 | 21 kB |
| [illness](../../../reference/data.illness.md) | Lab tests for one suffering from an illness. | 39 | 11 | 7.7% | 0.077 | 2.1 kB |
| [reactions](../../../reference/data.reactions.md) | Reaction rates for gas-phase atmospheric reactions of organic compounds. | 1,683 | 39 | 68.5% | 0.68 | 362.2 kB |
| [photolysis](../../../reference/data.photolysis.md) | Data on photolysis rates for gas-phase organic compounds. | 34 | 10 | 5.3% | 0.053 | 60.6 kB |
| [nuclides](../../../reference/data.nuclides.md) | Nuclide data. | 3,383 | 29 | 46.6% | 0.47 | 378.3 kB |
| File sizes are of the CSV files that the datasets are read from. |  |  |  |  |  |  |
| Source: the great_tables.data module. |  |  |  |  |  |  |

------------------------------------------------------------------------

## About the data

The `great_tables.data` module has 16 datasets, from the 8 rows of [exibble](../../../reference/data.exibble.md#great_tables.data.exibble) to the 49,574 pizzas of [pizzaplace](../../../reference/data.pizzaplace.md#great_tables.data.pizzaplace), each read from a CSV file that comes with the package. Their missing values range from none at all, in the stock prices, the pizza sales and the weather of [gibraltar](../../../reference/data.gibraltar.md#great_tables.data.gibraltar), to more than two thirds of [reactions](../../../reference/data.reactions.md#great_tables.data.reactions), which has rate constants for four oxidants, most of them measured for only some of its compounds.

## How it's built

The table uses Polars.

1.  **The table describes the package itself.** A function, `describe()`, takes the name of a dataset and returns a dictionary of its facts: its size from `height` and `width`, its missing values from `null_count()`, the first line of its docstring, and the size of its CSV file, found with `importlib.resources`. A `pl.DataFrame()` of those dictionaries is the table.
2.  **Each name links to its reference page.** The name is written as a Markdown link, and [fmt_url()](../../../reference/GT.fmt_url.md#great_tables.GT.fmt_url) turns it into a link.
3.  **The share of missing values is a number and a bar.** The share appears twice, once for [fmt_percent()](../../../reference/GT.fmt_percent.md#great_tables.GT.fmt_percent) and once for [fmt_nanoplot()](../../../reference/GT.fmt_nanoplot.md#great_tables.GT.fmt_nanoplot), which draws it as a bar. `autoscale=True` puts every bar on one scale, so the longest is the dataset with the most missing, and a spanner over both columns labels them together.
4.  **File sizes are made readable.** [fmt_bytes()](../../../reference/GT.fmt_bytes.md#great_tables.GT.fmt_bytes) writes 2,848,391 bytes as `2.8 MB`, and [tab_style()](../../../reference/GT.tab_style.md#great_tables.GT.tab_style) with `~~style.text(whitespace="nowrap")` keeps each size on one line.

## The code

``` python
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
```

## API used

- [tab_header()](../../../reference/GT.tab_header.md#great_tables.GT.tab_header), [tab_spanner()](../../../reference/GT.tab_spanner.md#great_tables.GT.tab_spanner), [cols_label()](../../../reference/GT.cols_label.md#great_tables.GT.cols_label), [tab_source_note()](../../../reference/GT.tab_source_note.md#great_tables.GT.tab_source_note)
- [fmt_url()](../../../reference/GT.fmt_url.md#great_tables.GT.fmt_url), [fmt_integer()](../../../reference/GT.fmt_integer.md#great_tables.GT.fmt_integer), [fmt_percent()](../../../reference/GT.fmt_percent.md#great_tables.GT.fmt_percent), [fmt_bytes()](../../../reference/GT.fmt_bytes.md#great_tables.GT.fmt_bytes)
- [fmt_nanoplot()](../../../reference/GT.fmt_nanoplot.md#great_tables.GT.fmt_nanoplot) with [nanoplot_options()](../../../reference/nanoplot_options.md#great_tables.nanoplot_options)
- [tab_style()](../../../reference/GT.tab_style.md#great_tables.GT.tab_style) with [text()](../../../reference/style.text.md#great_tables.style.text), at [body()](../../../reference/loc.body.md#great_tables.loc.body)

See also the User Guide on [datasets](../../../user-guide/datasets.md), [nanoplots](../../../user-guide/nanoplots.md) and [more formatting](../../../user-guide/more-formatting.md).
