<div align="center">

<a href="https://posit-dev.github.io/great-tables/"><img src="https://posit-dev.github.io/great-tables/assets/GT_logo.svg" width="350px"/></a>

_Absolutely Delightful Table-making in Python_

[![Python Versions](https://img.shields.io/pypi/pyversions/great_tables.svg)](https://pypi.python.org/pypi/great_tables)
[![PyPI](https://img.shields.io/pypi/v/great_tables)](https://pypi.org/project/great-tables/#history)
[![PyPI Downloads](https://img.shields.io/pypi/dm/great-tables)](https://pypistats.org/packages/great-tables)
[![License](https://img.shields.io/github/license/posit-dev/great-tables)](https://img.shields.io/github/license/posit-dev/great-tables)

[![CI Build](https://github.com/posit-dev/great-tables/actions/workflows/ci-tests.yaml/badge.svg)](https://github.com/posit-dev/great-tables/actions/workflows/ci-tests.yaml)
[![Codecov branch](https://img.shields.io/codecov/c/github/posit-dev/great-tables/main.svg)](https://codecov.io/gh/posit-dev/great-tables)
[![Repo Status](https://www.repostatus.org/badges/latest/active.svg)](https://www.repostatus.org/#active)
[![Documentation](https://img.shields.io/badge/docs-project_website-blue.svg)](https://posit-dev.github.io/great-tables/)
[![Great Tables Book](https://img.shields.io/badge/book-Great_Tables_Book-blue.svg)](https://rich-iannone.github.io/great-tables-the-book/)
[![Ask DeepWiki](https://img.shields.io/badge/Ask-DeepWiki-blue.svg)](https://deepwiki.com/posit-dev/great-tables)

[![Contributors](https://img.shields.io/github/contributors/posit-dev/great-tables)](https://github.com/posit-dev/great-tables/graphs/contributors)
[![Discord](https://img.shields.io/discord/1086103944280952992?color=%237289da&label=Discord)](https://discord.com/invite/Ux7nrcXHVV)
[![pyOpenSci Peer-Reviewed](https://pyopensci.org/badges/peer-reviewed.svg)](https://github.com/pyOpenSci/software-review/issues/202)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.14618357.svg)](https://doi.org/10.5281/zenodo.14618357)
[![Contributor Covenant](https://img.shields.io/badge/Contributor%20Covenant-v2.1%20adopted-ff69b4.svg)](https://www.contributor-covenant.org/version/2/1/code_of_conduct.html)

</div>

With **Great Tables** anyone can make wonderful-looking tables in Python. The philosophy here is that we can construct a wide variety of useful tables by working with a cohesive set of table components. You can mix and match things like a _header_ and _footer_, attach a _stub_ (which contains row labels), arrange _spanner labels_ over top of the _column labels_, and much more. Not only that, but you can format the cell values in a variety of awesome ways.

<div align="center">
<a href="https://posit-dev.github.io/great-tables/examples/"><img src="https://posit-dev.github.io/great-tables/assets/readme_showcase.webp" width="880px" alt="An animation that cycles through eight tables made with Great Tables: country populations with flags and nanoplots, S&P 500 months with line and bar nanoplots, the fastest cars in gtcars with spanners and a footnote, a heatmap of solar zenith angles, Paris Métro stations with line logos, gas-phase reaction rates with chemical formulas, best-selling pizzas with summary rows, and an interactive table of Ontario's municipalities with column filters and profiles."></a>
</div>

## What You Can Do

- **Structure a table** with a header, a stub of row labels, row groups, spanners over the column labels, footnotes, and source notes ([User Guide](https://posit-dev.github.io/great-tables/user-guide/header-footer-stub.html)).
- **Format values** with nearly 30 `fmt_*()` methods: numbers, currencies, percentages, dates and times, durations, scientific notation, units, chemical formulas, Markdown, icons, flags, and images, in any of over 500 locales ([User Guide](https://posit-dev.github.io/great-tables/user-guide/formatting-values.html)).
- **Plot in cells** with nanoplots: small line, bar, and box plots made from a cell's values ([User Guide](https://posit-dev.github.io/great-tables/user-guide/nanoplots.html)).
- **Color cells by their values** with `data_color()`, for heatmaps and highlights ([User Guide](https://posit-dev.github.io/great-tables/user-guide/colorizing-with-data.html)).
- **Style anything**, from a single cell to the whole table, with `tab_style()`, `tab_options()`, and premade themes from `opt_stylize()` ([User Guide](https://posit-dev.github.io/great-tables/user-guide/themes.html)).
- **Summarize** groups of rows, and the whole table, with summary rows ([User Guide](https://posit-dev.github.io/great-tables/user-guide/summary-rows.html)).
- **Make it interactive** with `GTI`: sorting, searching, column filters, column profiles, pagination, and row selection, in the browser or in Shiny, Streamlit, Panel, Solara, and marimo apps ([User Guide](https://posit-dev.github.io/great-tables/user-guide/interactive-tables.html)).
- **Export** to HTML, LaTeX, or an image or PDF file, and save as a Word document, an Excel workbook, a PowerPoint slide, Typst, RTF, or SVG ([User Guide](https://posit-dev.github.io/great-tables/user-guide/exporting-and-saving.html)).

<div align="center">
<img src="https://posit-dev.github.io/great-tables/assets/the_components_of_a_table.svg" width="800px">
</div>

It all begins with **table data** in the form of a Polars or Pandas DataFrame, or a PyArrow table. You then decide how to compose your output table with the elements and formatting you need for the task at hand. Finally, the table is rendered to HTML (the default option), to LaTeX, to an image file, or to a document, spreadsheet, or slide of its own.

## A Quick Example

The **Great Tables** package is designed to be both straightforward yet powerful. The emphasis is on simple methods for the everyday display table needs (but power when you need it). Here is a brief example of how to use **Great Tables** to create a table from the included `sp500` dataset:

```python
import polars as pl
from great_tables import GT, data

# Define the start and end dates for the data range
start_date = "2010-06-07"
end_date = "2010-06-14"

# Filter sp500 to the dates between `start_date` and `end_date`
sp500_mini = data.pl.sp500.filter((pl.col("date") >= start_date) & (pl.col("date") <= end_date))

# Create a display table based on the `sp500_mini` table data
(
    GT(sp500_mini)
    .tab_header(title="S&P 500", subtitle=f"{start_date} to {end_date}")
    .fmt_currency(columns=["open", "high", "low", "close"])
    .fmt_date(columns="date", date_style="wd_m_day_year")
    .fmt_number(columns="volume", compact=True)
    .cols_hide(columns="adj_close")
)
```

<div align="center">
<img src="https://posit-dev.github.io/great-tables/assets/gt_sp500_table.svg" width="800px">
</div>

Typically we use **Great Tables** in a notebook environment or within a [**Quarto**](https://quarto.org) document. Tables won't print to the console, but using the [`show()` method](https://posit-dev.github.io/great-tables/reference/GT.show.html#great_tables.GT.show) on a table object while in the console will open the HTML table in your default browser.

## Interactive Tables

A `GTI` table is a `GT` table that readers can work with: it has all the same methods for structuring, formatting, and styling, and `i_*()` methods that set up what readers can do with it. Out of the box, it can be sorted, searched, and paged through.

```python
import polars as pl
from great_tables import GTI, data

cars = data.pl.gtcars.select(
    "mfr", "model", "year", "bdy_style", "ctry_origin", "hp", "mpg_h", "msrp"
).with_columns(pl.col("bdy_style").str.to_titlecase())

(
    GTI(cars)
    .tab_header(title="Grand Touring Cars", subtitle="47 cars from the gtcars dataset")
    .cols_label(
        mfr="Make",
        model="Model",
        year="Year",
        bdy_style="Body",
        ctry_origin="Origin",
        hp="HP",
        mpg_h="MPG",
        msrp="Price",
    )
    .fmt_integer(columns=["year", "hp", "mpg_h"], use_seps=False)
    .fmt_currency(columns="msrp", decimals=0)
    .data_color(columns="hp", palette=["#FFF5EB", "#FDAE6B"])
    .i_cols_filter()
    .i_cols_profile(columns=["hp", "msrp"])
    .i_export("csv")
    .i_pagination(page_size=8)
)
```

<div align="center">
<a href="https://posit-dev.github.io/great-tables/user-guide/interactive-tables.html"><img src="https://posit-dev.github.io/great-tables/assets/readme_gti_demo.webp" width="880px" alt="An animation of a GTI table of the cars in gtcars being used: the cars are sorted by horsepower, filtered to convertibles with the Body column's filter, searched for Ferrari, the two cars left are downloaded as a CSV file, and the filters are shown as text, before the view is reset. Profiles of the HP and Price columns change with the rows shown."></a>
</div>

Beyond that, a few more `i_*()` methods give readers:

- **Filters and profiles** for each column: facets, ranges, dates, and text, with small charts of each column's values that follow the rows kept (`i_cols_filter()`, `i_cols_profile()`).
- **A starting view**, set as a filter query, a sort, and row groups, like `i_view(filter='mfr in ("Ferrari", "Lamborghini")', sort="-hp")`. Readers can see the view as that same text and edit it.
- **Row selection, row details, and linked tables**: details (a text or a whole `GT` table) open under a row, and the rows selected in one table filter another on the same page, with no server (`i_selection()`, `i_row_details()`, `i_link()`).
- **Wide tables made to fit**: pinned columns, and narrow screens that scroll the table, stack its rows as cards, or hide the less important columns (`i_cols_pin()`, `i_responsive()`).
- **Exports** of the rows shown, or only those selected, to the clipboard or as CSV, TSV, or JSON files (`i_export()`).

The table works on its own in the browser: in a notebook, a Quarto document, or a saved HTML file. It also works in Python apps, where the app can read and set what the reader filters, sorts, and selects. There's a notebook widget, and components for marimo, Shiny, Streamlit, Panel, and Solara. Flask, Django, and FastHTML can serve it in their own pages. An existing `GT` table can also get sorting, searching, and paging with `opt_interactive()`.

To get started, see [Making Tables Interactive](https://posit-dev.github.io/great-tables/user-guide/interactive-tables.html) in the User Guide. [GTI Tables](https://posit-dev.github.io/great-tables/user-guide/gti-tables.html) goes through each feature. [GTI in Python and Apps](https://posit-dev.github.io/great-tables/user-guide/gti-in-python-and-apps.html) has an app for each framework, and most of them run right in your browser.

## Word, Excel, PowerPoint, Typst, and SVG

A table can leave the web page, too. With [gridwell](https://github.com/rich-iannone/gridwell) installed, `gtsave()` saves it as a Word document, an Excel workbook, a PowerPoint slide, Typst, RTF, or SVG, and the file's extension picks the format. Each file has a table of that format's own kind, written without a browser:

- **Word and PowerPoint** get native tables that can be edited. In Word, the title and notes have paragraph styles of their own, so the document's look can be changed there.
- **Excel** gets cells that hold the numbers behind the formatted text, with number formats to show them, so the values can still be summed and sorted.
- **Typst** gets a `#table()` to include in a Typst document, or in a Quarto document rendered to PDF with Typst.
- **SVG** gets a vector image of the table that stays sharp at any size, with its text kept as text.

<div align="center">
<a href="https://posit-dev.github.io/great-tables/user-guide/exporting-and-saving.html#saving-documents"><img src="https://posit-dev.github.io/great-tables/assets/readme_formats.webp" width="880px" alt="One table of pizza sales by type and quarter, saved by gtsave() in six file formats. It is shown as a Word page, an Excel sheet with its row and column headings, a PowerPoint slide, a Typst page, and an SVG image. Each has the title, the Quarter spanner, the colored Total column, the All types grand summary row, and the source note."></a>
</div>

The table's code, and each of these files to download, are in [Exporting and Saving Tables](https://posit-dev.github.io/great-tables/user-guide/exporting-and-saving.html#saving-documents) in the User Guide.

## Datasets

There are 16 datasets provided by **Great Tables**: `countrypops`, `sza`, `gtcars`, `sp500`, `pizzaplace`, `exibble`, `towny`, `peeps`, `films`, `metro`, `gibraltar`, `constants`, `illness`, `reactions`, `photolysis`, and `nuclides`. Each one is available as a Polars DataFrame (e.g., `data.pl.gtcars`) or as a Pandas DataFrame (e.g., `data.pd.gtcars`).

<div align="center" style="padding-top:20px">
<img src="https://posit-dev.github.io/great-tables/assets/datasets.png" style="width:100%;">
</div>

All of this tabular data is great for experimenting with the functionality available inside **Great Tables** and we make extensive use of these datasets in our documentation.

## Learning More

Beyond the methods shown here, there are many possible ways to create super-customized tables. Check out the [documentation website](https://posit-dev.github.io/great-tables/) to get started via the [User Guide](https://posit-dev.github.io/great-tables/user-guide/introduction.html), and see the [Examples](https://posit-dev.github.io/great-tables/examples/) for complete tables made with **Great Tables**. There's a handy [_Reference_](https://posit-dev.github.io/great-tables/reference/) section that has detailed help for every method and function in the package.

[![Documentation Site](https://img.shields.io/badge/Project%20Website-Documentation%20and%20Reference-blue?style=social)](https://posit-dev.github.io/great-tables/)

For a longer read, there's [_The Great Tables Book_](https://rich-iannone.github.io/great-tables-the-book/). Its chapters work through the package from start to finish, from the parts of a table to formatting, styling, nanoplots, interactive tables and saving in other formats.

[![The Great Tables Book](https://img.shields.io/badge/The%20Great%20Tables%20Book-Read%20it%20online-blue?style=social)](https://rich-iannone.github.io/great-tables-the-book/)

## Community

Let's talk about how to make **Great Tables**! There are a few locations where there is much potential for discussion.

One such place is in [_GitHub Discussions_](https://github.com/posit-dev/great-tables/discussions). This discussion board is especially great for Q&A, and many people have had their problems solved in there.

[![GitHub Discussions](https://img.shields.io/badge/GitHub%20Discussions-Ask%20about%20anything-blue?style=social&logo=github&logoColor=gray)](https://github.com/posit-dev/great-tables/discussions)

Another fine venue for discussion is in our [_Discord server_](https://discord.com/invite/Ux7nrcXHVV). This is a good option for asking about the development of **Great Tables**, pitching ideas that may become features, and sharing your table creations!

[![Discord Server](https://img.shields.io/badge/Discord-Chat%20with%20us-blue?style=social&logo=discord&logoColor=purple)](https://discord.com/invite/Ux7nrcXHVV)

Finally, there is the [_X account_](https://twitter.com/gt_package). There you'll find posts about **Great Tables** (including sneak previews about in-development features) and other table-generation packages.

[![X Follow](https://img.shields.io/twitter/follow/gt_package?style=social)](https://twitter.com/gt_package)

These are all great places to ask questions about how to use the package, discuss some ideas, engage with others, and much more!

## Installation

The **Great Tables** package can be installed from **PyPI** with:

```bash
pip install great_tables
```

You can also install [Great Tables from Conda-Forge](https://anaconda.org/conda-forge/great_tables) by using:

```bash
conda install conda-forge::great_tables
```

Saving a table as a Word, Excel, PowerPoint, RTF, Typst, or SVG file needs the `gridwell` extra:

```bash
pip install "great_tables[gridwell]"
```

Some ways of using interactive tables from Python need an extra: `great_tables[widget]` for a Jupyter widget, or `great_tables[streamlit]`, `great_tables[panel]`, `great_tables[solara]`, or `great_tables[marimo]` for those apps (e.g., `pip install "great_tables[widget]"`).

If you encounter a bug, have usage questions, or want to share ideas to make this package better, please feel free to file an [issue](https://github.com/posit-dev/great-tables/issues).

## Code of Conduct

Please note that the **Great Tables** project is released with a [contributor code of conduct](https://www.contributor-covenant.org/version/2/1/code_of_conduct/).<br>By participating in this project you agree to abide by its terms.

## Contributing to **Great Tables**

There are many ways to contribute to the ongoing development of the **Great Tables** package. Some contributions can be simple (like fixing typos, improving documentation, filing issues for feature requests or problems, etc.) and others might take more time and care (like answering questions and submitting PRs with code changes). Just know that anything you can do to help would be very much appreciated!

Please read over the [contributing guidelines](https://github.com/posit-dev/great-tables/blob/main/CONTRIBUTING.md) for information on how to get started.

## 📄 License

**Great Tables** is licensed under the MIT license.

© Posit Software, PBC.

## Citation

If you use **Great Tables** in your research/project/product, we would appreciate a citation to the package. You can cite the package using the following BibTeX entry:

```bibtex
@software{Iannone_great_tables,
author = {Iannone, Richard},
license = {MIT},
title = {{great-tables: Make awesome display tables using Python.}},
url = {https://github.com/posit-dev/great-tables},
doi = {10.5281/zenodo.14618357}
}
```

## 🏛️ Governance

This project is primarily maintained by [Rich Iannone](https://twitter.com/riannone). Other authors
may occasionally assist with some of these duties.
