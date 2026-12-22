<div align="center">

<a href="https://posit-dev.github.io/great-tables/"><picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://posit-dev.github.io/great-tables/assets/readme_logo.dark.svg">
  <img src="https://posit-dev.github.io/great-tables/assets/readme_logo.svg" width="480" alt="Great Tables">
</picture></a>

_Absolutely Delightful Table-making in Python_

[![PyPI](https://img.shields.io/pypi/v/great_tables)](https://pypi.org/project/great-tables/#history)
[![Python Versions](https://img.shields.io/pypi/pyversions/great_tables.svg)](https://pypi.python.org/pypi/great_tables)
[![PyPI Downloads](https://img.shields.io/pypi/dm/great-tables)](https://pypistats.org/packages/great-tables)
[![CI Build](https://github.com/posit-dev/great-tables/actions/workflows/ci-tests.yaml/badge.svg)](https://github.com/posit-dev/great-tables/actions/workflows/ci-tests.yaml)
[![Codecov branch](https://img.shields.io/codecov/c/github/posit-dev/great-tables/main.svg)](https://codecov.io/gh/posit-dev/great-tables)
[![pyOpenSci Peer-Reviewed](https://pyopensci.org/badges/peer-reviewed.svg)](https://github.com/pyOpenSci/software-review/issues/202)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.14618357.svg)](https://doi.org/10.5281/zenodo.14618357)

**[Documentation](https://posit-dev.github.io/great-tables/)** ·
**[User Guide](https://posit-dev.github.io/great-tables/user-guide/introduction.html)** ·
**[Examples](https://posit-dev.github.io/great-tables/examples/)** ·
**[Reference](https://posit-dev.github.io/great-tables/reference/)** ·
**[The Book](https://rich-iannone.github.io/great-tables-the-book/)** ·
**[Ask DeepWiki](https://deepwiki.com/posit-dev/great-tables)**

</div>

<br>

**Tables are visualizations too.** A good table does what a good chart does: it shows how the
data is organized, says what each number means, and takes the reader's eye straight to what
matters. **Great Tables** gives you everything you need to make that table in Python, starting
from a Polars or Pandas DataFrame (or a PyArrow table, or a DataFrame wrapped with
[Narwhals](https://narwhals-dev.github.io/narwhals/)). The same table works in a notebook, a
Quarto report, a website, or an app. It can also be interactive, or saved as a Word document,
an Excel workbook, a PowerPoint slide, or an image.

```bash
pip install great_tables
```

<div align="center">
<a href="https://posit-dev.github.io/great-tables/examples/"><img src="https://posit-dev.github.io/great-tables/assets/readme_showcase.webp" width="880px" alt="An animation that cycles through eight tables made with Great Tables: country populations with flags and nanoplots, S&P 500 months with line and bar nanoplots, the fastest cars in gtcars with spanners and a footnote, a heatmap of solar zenith angles, Paris Métro stations with line logos, gas-phase reaction rates with chemical formulas, best-selling pizzas with summary rows, and an interactive table of Ontario's municipalities with column filters and profiles."></a>
</div>

## The Parts of a Table

Every table made with **Great Tables** is built from the same set of parts: a **header** with a
title and subtitle, a **stub** of row labels (which can be gathered into row groups and given
summary rows), **column labels** with **spanners** over them, the **body** of cells, and a
**footer** of footnotes and source notes. You add the parts you need, each with its own method,
and leave out the rest. Each part also has its own styles and its own place in the HTML, so you
can style and format every part separately.

<div align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://posit-dev.github.io/great-tables/assets/readme_parts.dark.svg">
  <img src="https://posit-dev.github.io/great-tables/assets/readme_parts.svg" width="880px" alt="The parts of a table, built up one at a time: the table body (made with GT(data) and formatted with fmt_*() methods), the column labels and a spanner label (cols_label(), tab_spanner()), the stub's row labels, row group label, and summary label (rowname_col=, groupname_col=, summary_rows()), the stubhead label (tab_stubhead()), the title and subtitle of the table header (tab_header()), and the footnotes and source notes of the table footer (tab_footnote(), tab_source_note()).">
</picture>
</div>

## Structure: Build It the Way It's Read

Readers go through a table in a certain order. They read the title to see what the table is
about, then read across the column labels, and then read down the rows. A table with a good
structure follows that order. Name the rows and group them, gather related columns under a
spanner, put units in the labels, and add a note wherever something needs explaining. Each step
below is one method call on the table, and each part goes exactly where the reader will look for
it.

<div align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://posit-dev.github.io/great-tables/assets/readme_structure.dark.webp">
  <img src="https://posit-dev.github.io/great-tables/assets/readme_structure.webp" width="880px" alt="An animation of a table of six Italian supercars built up step by step, with each step's code beside it: the plain DataFrame; the car models as row labels, grouped by maker (Ferrari and Lamborghini); a header, 'Italian Supercars'; the spanners Performance and MPG over their columns; column labels with units, such as 'Power (hp)' and 'Torque (lb ft)', and 'Car' over the stub; a footnote on the MPG spanner and a source note; and finally prices formatted as dollars.">
</picture>
</div>

<details>
<summary>The code for this table</summary>

```python
import polars as pl
from great_tables import GT, data, loc

cars = (
    data.pl.gtcars.filter(pl.col("mfr").is_in(["Ferrari", "Lamborghini"]))
    .sort("hp", descending=True)
    .group_by("mfr", maintain_order=True)
    .head(3)
    .select("mfr", "model", "hp", "trq", "mpg_c", "mpg_h", "msrp")
    .with_columns(pl.col("hp", "trq", "mpg_c", "mpg_h", "msrp").cast(pl.Int64))
)

(
    GT(cars, rowname_col="model", groupname_col="mfr")
    .tab_header(
        title="Italian Supercars",
        subtitle="Each maker's three most powerful cars",
    )
    .tab_spanner("Performance", columns=["hp", "trq"])
    .tab_spanner("MPG", columns=["mpg_c", "mpg_h"])
    .tab_stubhead(label="Car")
    .cols_label(
        hp="Power ({{hp}})",
        trq="Torque ({{lb ft}})",
        mpg_c="City",
        mpg_h="Highway",
        msrp="Price",
    )
    .tab_footnote(
        footnote="Miles per US gallon.",
        locations=loc.spanner_labels(ids="MPG"),
    )
    .tab_source_note("Source: the gtcars dataset.")
    .fmt_currency(columns="msrp", decimals=0)
)
```

</details>

There's more to structure than that. You can merge columns (a value and its uncertainty, or a
range), indent rows in the stub, add summary rows to each group and a grand summary for the
whole table, and number your footnotes with marks of your choosing. The User Guide has a page on
[the header, footer, and stub](https://posit-dev.github.io/great-tables/user-guide/header-footer-stub.html),
on [column labels and spanners](https://posit-dev.github.io/great-tables/user-guide/column-labels.html),
and on [summary rows](https://posit-dev.github.io/great-tables/user-guide/summary-rows.html).

## Formatting: Values That Read the Way They Should

The values in a DataFrame are made for computing, and a table needs values that people can read.
That means a number to three significant figures instead of every digit it has, an amount in euros, a
date with its weekday, and a dash where a value is missing. Each `fmt_*()` method formats the
columns (and rows) you point it to, and leaves the data underneath unchanged. Set the table's
`locale=` and every formatted value follows that locale's conventions, with its own separators,
date order, and month and weekday names.

<div align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://posit-dev.github.io/great-tables/assets/readme_formatting.dark.webp">
  <img src="https://posit-dev.github.io/great-tables/assets/readme_formatting.webp" width="880px" alt="An animation of the exibble dataset's char, num, currency, and date columns being formatted step by step, with each step's code beside it: the raw values; the numbers to three significant figures; the amounts as euros; the dates with their weekdays, as in 'Thu, Jan 15, 2015'; the missing values as dashes; and then the same table in German ('Do., 15. Jan. 2015', '8.880.000'), French ('jeu. 15 janv. 2015'), and Japanese ('2015年1月15日(木)'), each set with GT(df, locale=...).">
</picture>
</div>

<details>
<summary>The code for this table</summary>

```python
from great_tables import GT, exibble

df = exibble[["char", "num", "currency", "date"]]

(
    GT(df, locale="ja")
    .fmt_number(columns="num", n_sigfig=3)
    .fmt_currency(columns="currency", currency="EUR")
    .fmt_date(columns="date", date_style="yMMMEd")
    .sub_missing(missing_text="–")
)
```

</details>

Formatting is where **Great Tables** has the most to offer, with close to 30 `fmt_*()` methods,
and each one has options to fine-tune the result:

| For | Methods | For example |
|---|---|---|
| Numbers | `fmt_number()`, `fmt_integer()`, `fmt_percent()`, `fmt_fraction()` | `8,880,000` → `8.88M`, `0.75` → `3/4` |
| Science and engineering | `fmt_scientific()`, `fmt_engineering()`, `fmt_number_si()`, `fmt_partsper()` | `777000` → `7.77 × 10⁵`, `12345678` → `12.35 MHz` |
| Money | `fmt_currency()` | `65100` → `$65,100.00`, or in any of over 170 currencies |
| Dates and times | `fmt_date()`, `fmt_time()`, `fmt_datetime()`, `fmt_duration()` | `3725` seconds → `1h 2m 5s` |
| Units and chemistry | `fmt_units()`, `fmt_chem()` | `"m s^-2"` → m s⁻², `"H2SO4"` → H₂SO₄ |
| Text and links | `fmt_markdown()`, `fmt_url()`, `fmt_email()` | `"**bold**"` → **bold** |
| Pictures in cells | `fmt_image()`, `fmt_flag()`, `fmt_icon()`, `fmt_nanoplot()` | a country code → its flag, a list of values → a small plot |
| And more | `fmt_bytes()`, `fmt_roman()`, `fmt_index()`, `fmt_tf()`, `fmt_auto()` | `1536000` → `1.5 MB`, `2026` → `MMXXVI` |
| Missing and special values | `sub_missing()`, `sub_zero()`, `sub_small_vals()`, `sub_large_vals()`, `sub_values()` | `None` → `–`, `0.00001` → `<0.01` |

The User Guide covers each kind in [Formatting Values](https://posit-dev.github.io/great-tables/user-guide/formatting-values.html),
[Formatting Dates and Times](https://posit-dev.github.io/great-tables/user-guide/formatting-dates-and-times.html),
and [Substituting Values](https://posit-dev.github.io/great-tables/user-guide/substituting-values.html).

## Styling: Make the Table Sing

With its structure and formatting in place, a table is correct, but every value still looks the
same. Styling is how a table says what's important. You can color cells by their values, so that
a pattern shows before a single number is read. A plot in a cell can show a whole series in the
space of one value. A font and a bold title give the table a voice, and a border and bold text
point the reader to the one row that matters most.

<div align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://posit-dev.github.io/great-tables/assets/readme_styling.dark.webp">
  <img src="https://posit-dev.github.io/great-tables/assets/readme_styling.webp" width="880px" alt="An animation of a table of the S&P 500's months in 2008 being styled step by step, with each step's code beside it: the plain formatted table; the Change column colored from red to green with data_color(); a line plot of each month's daily closes with fmt_nanoplot(); the monthly volumes as bars; a humanist font with a bold, left-aligned title; and finally October, the worst month at -16.8%, in bold between magenta borders.">
</picture>
</div>

<details>
<summary>The code for this table</summary>

```python
import polars as pl
from great_tables import GT, data, loc, nanoplot_options, style

months = (
    data.pl.sp500.with_columns(pl.col("date").str.to_date())
    .filter(pl.col("date").dt.year() == 2008)
    .sort("date")
    .group_by(pl.col("date").dt.truncate("1mo").alias("month"), maintain_order=True)
    .agg(
        pl.col("open").first(),
        pl.col("close").last(),
        pl.col("close").alias("trend"),
        (pl.col("volume").sum() / 1e9).alias("volume"),
    )
    .with_columns(change=pl.col("close") / pl.col("open") - 1)
    .select("month", "open", "close", "change", "trend", "volume")
)

worst = pl.col("change") == pl.col("change").min()

(
    GT(months, rowname_col="month")
    .tab_header(
        title="The S&P 500 in 2008",
        subtitle="Month by month, through the crisis",
    )
    .fmt_date("month", date_style="month")
    .fmt_currency(["open", "close"])
    .fmt_percent("change", decimals=1, force_sign=True)
    .cols_label(
        open="Open",
        close="Close",
        change="Change",
        trend="Daily Close",
        volume="Volume (billions)",
    )
    .data_color(
        "change",
        palette=["#C0392B", "#F7F7F7", "#1E8449"],
        domain=[-0.17, 0.17],
    )
    .fmt_nanoplot(
        "trend",
        options=nanoplot_options(
            data_line_stroke_color="#2C5282",
            data_area_fill_color="#90CDF4",
            show_data_points=False,
        ),
    )
    .fmt_nanoplot(
        "volume",
        plot_type="bar",
        options=nanoplot_options(
            data_bar_fill_color="#B39DDB",
            data_bar_stroke_color="#9575CD",
        ),
    )
    .opt_table_font(stack="humanist")
    .opt_align_table_header(align="left")
    .tab_options(heading_title_font_weight="bold")
    .tab_style(
        style=[
            style.text(weight="bold"),
            style.borders(
                sides=["top", "bottom"],
                color="#F900C3",
            ),
        ],
        locations=[
            loc.stub(rows=worst),
            loc.body(rows=worst),
        ],
    )
)
```

</details>

`tab_style()` can style any part of the table: a single cell, the rows that meet a condition, a
column's label, or the title. `tab_options()` has well over a hundred settings for the table as
a whole. If you'd rather start from a finished look, there are themes. `opt_stylize()` has a set
of premade styles, a `Theme` can be saved and reused (or made from a `_brand.yml` file), and
every table follows light and dark mode on its own. To learn more, see
[Styling the Table Body](https://posit-dev.github.io/great-tables/user-guide/styling-the-table-body.html),
[Colorizing with Data](https://posit-dev.github.io/great-tables/user-guide/colorizing-with-data.html),
[Nanoplots](https://posit-dev.github.io/great-tables/user-guide/nanoplots.html), and
[Themes](https://posit-dev.github.io/great-tables/user-guide/themes.html).

## What You Can Do

- **Structure a table** with a header, a stub of row labels, row groups, spanners over the column labels, merged columns, footnotes, and source notes ([User Guide](https://posit-dev.github.io/great-tables/user-guide/header-footer-stub.html)).
- **Format values** with nearly 30 `fmt_*()` methods, in any of over 500 locales ([User Guide](https://posit-dev.github.io/great-tables/user-guide/formatting-values.html)).
- **Plot in cells** with nanoplots: small line, bar, and box plots made from a cell's values ([User Guide](https://posit-dev.github.io/great-tables/user-guide/nanoplots.html)).
- **Color cells by their values** with `data_color()`, for heatmaps and highlights ([User Guide](https://posit-dev.github.io/great-tables/user-guide/colorizing-with-data.html)).
- **Style anything**, from a single cell to the whole table, with `tab_style()`, `tab_options()`, and themes ([User Guide](https://posit-dev.github.io/great-tables/user-guide/themes.html)).
- **Summarize** groups of rows, and the whole table, with summary rows ([User Guide](https://posit-dev.github.io/great-tables/user-guide/summary-rows.html)).
- **Make it interactive** with `GTI`: sorting, searching, column filters and profiles, pagination, and row selection, in the browser or in an app ([User Guide](https://posit-dev.github.io/great-tables/user-guide/interactive-tables.html)).
- **Export** to HTML, LaTeX, Markdown, text, an image, or a PDF, and save as a Word document, an Excel workbook, a PowerPoint slide, Typst, RTF, or SVG ([User Guide](https://posit-dev.github.io/great-tables/user-guide/exporting-and-saving.html)).
- **Make it accessible**, with a table that screen readers can follow ([User Guide](https://posit-dev.github.io/great-tables/user-guide/accessibility.html)).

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

## One Table, Everywhere It's Needed

You make a table once, and **Great Tables** can show it wherever your readers are:

| Where | How |
|---|---|
| Notebooks: Jupyter, VS Code, Positron, Colab, Databricks, and marimo | The table shows itself as a cell's output, and follows the notebook's light or dark theme wherever the notebook says which it has |
| Quarto documents and web pages | It's HTML with its styles scoped to the table, so it fits into the page as it is (`as_raw_html()`, `write_raw_html()`) |
| Apps | Shiny, Streamlit, Panel, Solara, marimo, Flask, Django, and FastHTML |
| Documents, slides, and spreadsheets | `gtsave()` to Word, PowerPoint, Excel, RTF, Typst, or PDF, or `as_latex()` for LaTeX |
| Images | `gtsave()` to PNG, JPEG, WebP, AVIF, or SVG, ready for a slide deck or a post |
| The console | `print()` draws the table as text, and `show()` opens it in your browser |
| Chats and agents | `as_markdown()` and `as_text()` for a chat reply or a model's context, an [MCP server](https://posit-dev.github.io/great-tables/user-guide/mcp-server.html) that makes tables for an agent, tools for chatlas and shinychat, and agent skills |

To see how a table looks in each place, see [Supported Environments](https://posit-dev.github.io/great-tables/user-guide/supported-environments.html),
[Dark Mode and Web Pages](https://posit-dev.github.io/great-tables/user-guide/dark-mode-and-web-pages.html),
and [Tables for Agents](https://posit-dev.github.io/great-tables/user-guide/tables-for-agents.html).

## Datasets

There are 16 datasets provided by **Great Tables**: `countrypops`, `sza`, `gtcars`, `sp500`, `pizzaplace`, `exibble`, `towny`, `peeps`, `films`, `metro`, `gibraltar`, `constants`, `illness`, `reactions`, `photolysis`, and `nuclides`. Each one is available as a Polars DataFrame (e.g., `data.pl.gtcars`) or as a Pandas DataFrame (e.g., `data.pd.gtcars`).

<div align="center" style="padding-top:20px">
<img src="https://posit-dev.github.io/great-tables/assets/datasets.png" style="width:100%;" alt="A grid of the 16 datasets in Great Tables, each shown with a few of its rows.">
</div>

All of this tabular data is great for experimenting with the functionality available inside **Great Tables** and we make extensive use of these datasets in our documentation.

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

Some ways of using interactive tables from Python need an extra: `great_tables[widget]` for a Jupyter widget, or `great_tables[streamlit]`, `great_tables[panel]`, `great_tables[solara]`, or `great_tables[marimo]` for those apps (e.g., `pip install "great_tables[widget]"`). For agents, the MCP server needs `great_tables[mcp]`, and the chatlas and shinychat tools need `great_tables[chatlas]` and `great_tables[shinychat]`. Making a `Theme` from a `_brand.yml` file needs `great_tables[brand]`.

If you encounter a bug, have usage questions, or want to share ideas to make this package better, please feel free to file an [issue](https://github.com/posit-dev/great-tables/issues).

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
[![Discord](https://img.shields.io/discord/1086103944280952992?color=%237289da&label=Discord)](https://discord.com/invite/Ux7nrcXHVV)

Finally, there is the [_X account_](https://twitter.com/gt_package). There you'll find posts about **Great Tables** (including sneak previews about in-development features) and other table-generation packages.

[![X Follow](https://img.shields.io/twitter/follow/gt_package?style=social)](https://twitter.com/gt_package)

These are all great places to ask questions about how to use the package, discuss some ideas, engage with others, and much more!

## Code of Conduct

Please note that the **Great Tables** project is released with a [contributor code of conduct](https://www.contributor-covenant.org/version/2/1/code_of_conduct/).<br>By participating in this project you agree to abide by its terms.

[![Contributor Covenant](https://img.shields.io/badge/Contributor%20Covenant-v2.1%20adopted-ff69b4.svg)](https://www.contributor-covenant.org/version/2/1/code_of_conduct.html)

## Contributing to **Great Tables**

There are many ways to contribute to the ongoing development of the **Great Tables** package. Some contributions can be simple (like fixing typos, improving documentation, filing issues for feature requests or problems, etc.) and others might take more time and care (like answering questions and submitting PRs with code changes). Just know that anything you can do to help would be very much appreciated!

Please read over the [contributing guidelines](https://github.com/posit-dev/great-tables/blob/main/CONTRIBUTING.md) for information on how to get started.

[![Contributors](https://img.shields.io/github/contributors/posit-dev/great-tables)](https://github.com/posit-dev/great-tables/graphs/contributors)
[![Repo Status](https://www.repostatus.org/badges/latest/active.svg)](https://www.repostatus.org/#active)

## 📄 License

**Great Tables** is licensed under the MIT license.

[![License](https://img.shields.io/github/license/posit-dev/great-tables)](https://github.com/posit-dev/great-tables/blob/main/LICENSE)

© Posit Software, PBC.

## Citation

If you use **Great Tables** in your research/project/product, we would appreciate a citation to the package. You can cite the package using the following BibTeX entry:

```bibtex
@software{Iannone_great_tables,
author = {Iannone, Richard and Bruzzesi, Francesco},
license = {MIT},
title = {{great-tables: Make awesome display tables using Python.}},
url = {https://github.com/posit-dev/great-tables},
doi = {10.5281/zenodo.14618357}
}
```

## 🏛️ Governance

This project is maintained by [Rich Iannone](https://github.com/rich-iannone) and
[Francesco Bruzzesi](https://github.com/FBruzzesi). Other authors may occasionally assist with
some of these duties.
