# Making Tables Interactive

**Great Tables** can make a table that readers work with in the browser: sorting it by its columns,
searching and filtering its rows, and paging through them. The table is the one you made, with all
its formatting, styles and structure; a small script that comes with its HTML adds the controls.
Nothing else is needed to view it (no server, internet connection, or other library), and the table
can be read before the script runs, or if it never does. It's interactive wherever its HTML is
shown: in Jupyter notebooks, Quarto documents, and HTML files written with
[write\_raw\_html()](../reference/GT.write_raw_html.md#great_tables.GT.write_raw_html).

Interactive tables are ideal for exploratory contexts where the reader needs to find specific values
in a larger dataset (e.g., dashboards, internal tools, or notebook-based analysis). Sorting and
filtering let readers answer their own questions about the data without you having to anticipate
every view. For static outputs like PDF reports, printed documents, or email, stick with static
tables since the interactivity features won't be functional in those formats.

# Which One Do I Want?

There are two ways to make an interactive table, and they render it with the same engine.

* **[opt\_interactive()](../reference/GT.opt_interactive.md#great_tables.GT.opt_interactive)** makes a published table browsable. It's one method, added at the
  end of a [GT](../reference/GT.md#great_tables.GT) table's method chain, with options for sorting, searching, filtering, paging, and
  a few things about how the table looks. These options are the same as those of R gt's
  [opt\_interactive()](../reference/GT.opt_interactive.md#great_tables.GT.opt_interactive).
* **[GTI](../reference/GTI.md#great_tables.GTI)** makes the table an interface, one that readers work with. A [GTI](../reference/GTI.md#great_tables.GTI) table is made just
  like a [GT](../reference/GT.md#great_tables.GT) table, and its `i_` methods set what readers can do with it, column by column: which
  filters they get, which columns they can hide, move, or pin, how they can export the rows, how
  the table is first shown, and whether their view is kept for the next visit. A control bar below
  the table brings these together. [GTI.from\_gt()](../reference/GTI.from_gt.md#great_tables.GTI.from_gt) turns a [GT](../reference/GT.md#great_tables.GT) table into a [GTI](../reference/GTI.md#great_tables.GTI) one.
  [GTI Tables](gti-tables.md) is about them.

If you're publishing a table and want readers to be able to sort, search and page through it,
[opt\_interactive()](../reference/GT.opt_interactive.md#great_tables.GT.opt_interactive) is all you need. If the table is a focal point of the page (a lookup tool, a
dashboard, a view of the data that readers come back to, etc.), it's probably better to use [GTI](../reference/GTI.md#great_tables.GTI).

# Enabling Interactivity

A single call to [opt\_interactive()](../reference/GT.opt_interactive.md#great_tables.GT.opt_interactive) switches the table from static to interactive. The formatting
methods continue to work exactly as before.

```{.python .cell-code}
import polars as pl
from great_tables import GT, data

gtcars_pl = data.pl.gtcars.select(["mfr", "model", "year", "hp", "trq", "msrp"])

(
    GT(gtcars_pl)
    .tab_header(title="GT Cars", subtitle="The full dataset, interactively")
    .cols_label(mfr="Make", model="Model", year="Year", hp="HP", trq="Torque", msrp="MSRP")
    .fmt_integer(columns=["year", "hp", "trq"], use_seps=False)
    .fmt_currency(columns="msrp")
    .opt_interactive()
)
```

*\[Rich HTML output --- view on the documentation site\]*

Click the arrows under any column label to sort (or the label itself), and again to reverse the
order. Columns are sorted by their values, not by how they're formatted, so the `MSRP` column sorts
as numbers. The table is paginated by default with 10 rows per page.

You don't need to rebuild your table or learn a separate API. Instead, just append
`.opt_interactive()` to the end of your method chain. Every part of the table is kept: the header,
the stub and row groups, spanners, footnotes, source notes, and summary rows. When the rows are
sorted, they're sorted within their groups.

```{.python .cell-code}
gtcars_grouped = (
    data.pl.gtcars
    .filter(pl.col("ctry_origin").is_in(["Germany", "Italy"]))
    .select(["ctry_origin", "model", "year", "hp", "trq", "msrp"])
)

(
    GT(gtcars_grouped, rowname_col="model", groupname_col="ctry_origin")
    .tab_header(title="German and Italian cars")
    .tab_spanner(label="Performance", columns=["hp", "trq"])
    .cols_label(year="Year", hp="HP", trq="Torque", msrp="MSRP")
    .fmt_integer(columns=["year", "hp", "trq"], use_seps=False)
    .fmt_currency(columns="msrp", decimals=0)
    .opt_interactive(use_pagination=False)
)
```

*\[Rich HTML output --- view on the documentation site\]*

# Search and Filters

Pass `use_search=True` to add a search box above the table, and `use_filters=True` to give every
column a filter. Each column label then has a filter button, which opens a filter suited to the
column: a range for numbers (and dates), a list of values for a column with only a few of them,
and text to match for the rest.

```{.python .cell-code}
(
    GT(gtcars_pl)
    .tab_header(title="GT Cars: Search and Filter")
    .cols_label(mfr="Make", model="Model", year="Year", hp="HP", trq="Torque", msrp="MSRP")
    .fmt_integer(columns=["year", "hp", "trq"], use_seps=False)
    .fmt_currency(columns="msrp")
    .opt_interactive(use_search=True, use_filters=True)
)
```

*\[Rich HTML output --- view on the documentation site\]*

Try typing `Audi` in the search box, or setting a range in the `HP` filter, to narrow the results.

# Pagination Options

Control the number of rows per page and let users choose from a list of sizes with
`page_size_default=` and `page_size_values=` (shown with `use_page_size_select=True`). The page
controls can also be changed with `pagination_type=`: `"numbers"` (a button for each page, the
default), `"simple"` (previous and next), `"full"` (first, previous, next and last, with the page
number), or `"jump"` (previous and next, with a box to type the page number in).

```{.python .cell-code}
(
    GT(gtcars_pl)
    .tab_header(title="GT Cars: Pagination options")
    .cols_label(mfr="Make", model="Model", year="Year", hp="HP", trq="Torque", msrp="MSRP")
    .fmt_integer(columns=["year", "hp", "trq"], use_seps=False)
    .fmt_currency(columns="msrp")
    .opt_interactive(
        use_page_size_select=True,
        page_size_default=5,
        page_size_values=[5, 10, 25, 50],
        pagination_type="full",
    )
)
```

*\[Rich HTML output --- view on the documentation site\]*

Set `use_pagination=False` to display the full table without paging. This is useful for smaller
datasets, and with `height=`, which limits the table's height and has it scroll within it, keeping
its header and column labels in view.

```{.python .cell-code}
(
    GT(gtcars_pl)
    .tab_header(title="GT Cars: Scrolling")
    .cols_label(mfr="Make", model="Model", year="Year", hp="HP", trq="Torque", msrp="MSRP")
    .fmt_integer(columns=["year", "hp", "trq"], use_seps=False)
    .fmt_currency(columns="msrp")
    .opt_interactive(use_pagination=False, height=400, use_compact_mode=True)
)
```

*\[Rich HTML output --- view on the documentation site\]*

A table with thousands of rows is quicker to sort, search and filter with pagination, as only a
page of its rows is shown at a time. In Chrome and Edge, sorting a long table also takes longer if
the page it's on has CSS rules of its own that use the `:has()` selector, as these make moving
rows slower in those browsers.

An interactive table has all of its rows in its HTML, so a very large one can be slow to load,
especially on phones. You'll get a warning when a table has more than 3,000 rows (or, for most
tables with pagination, 100,000: see below) or more than 10 MB of HTML, as it's quicker to load with
fewer rows (e.g., by filtering the data first) or fewer columns. You'll also get one when a table
shows more than 1,000 rows at once, all on one page or on a page of that size, as every row shown is
laid out again when the rows are sorted, searched or filtered. To turn the warning off, use
`warnings.filterwarnings("ignore", message="This interactive table may be slow")`.

A table with pagination and more than 3,000 rows, or more than 10,000 cells (its rows times its
columns), has the rows past its first page in its HTML as data, which the browser makes into rows as
they're shown, so the page it's on is smaller and shows sooner, even with tens of thousands of rows.
(A table whose rows have details, or that collapses its columns on a narrow screen, keeps them all
as rows, and is warned about with more than 3,000.) Where the table can't run its script (e.g., in a
notebook preview on GitHub), you'll see its first page. A table written as a page with
[write\_raw\_html()](../reference/GT.write_raw_html.md#great_tables.GT.write_raw_html) can have those rows in a file of their own beside the page instead, with
`GTI.i_scale(rows="asset")`: the page is smaller still, and the browser keeps the file for later
visits, but the page has to be served with the file (a page opened from your disk can't fetch it, in
most browsers).

# Styling with `tab_style()`

Styles set with [tab\_style()](../reference/GT.tab_style.md#great_tables.GT.tab_style) are part of the table's cells, so they follow the data when you sort
or filter.

```{.python .cell-code}
from great_tables import style, loc

(
    GT(gtcars_pl)
    .tab_header(title="GT Cars: Targeted styles")
    .cols_label(mfr="Make", model="Model", year="Year", hp="HP", trq="Torque", msrp="MSRP")
    .fmt_integer(columns=["year", "hp", "trq"], use_seps=False)
    .fmt_currency(columns="msrp")
    .tab_style(
        style=style.fill(color="#fff3cd"),
        locations=loc.body(columns="hp", rows=pl.col("hp") > 500),
    )
    .tab_style(
        style=[style.text(color="#c0392b", weight="bold")],
        locations=loc.body(columns="msrp", rows=pl.col("msrp") > 200_000),
    )
    .tab_style(
        style=[style.fill(color="#ddeeff"), style.text(weight="bold")],
        locations=loc.column_labels(columns=["hp", "trq"]),
    )
    .opt_interactive(use_search=True, use_filters=True)
)
```

*\[Rich HTML output --- view on the documentation site\]*

From the output you might notice:

* HP values over 500 are highlighted in amber
* MSRP values over \$200,000 appear in bold red
* The `HP` and `Torque` column labels have a blue-tinted background

Sort by `HP` or `MSRP` to confirm that the styling moves with the data.

# Colorizing with `data_color()`

The [data\_color()](../reference/GT.data_color.md#great_tables.GT.data_color) method also works in interactive tables. It applies a continuous color scale to
each cell based on the underlying value, and the colors follow the data when you sort or filter.

```{.python .cell-code}
(
    GT(gtcars_pl)
    .tab_header(title="GT Cars: data_color()")
    .cols_label(mfr="Make", model="Model", year="Year", hp="HP", trq="Torque", msrp="MSRP")
    .fmt_integer(columns=["year", "hp", "trq"], use_seps=False)
    .fmt_currency(columns="msrp")
    .data_color(columns="hp", palette=["#fff7ec", "#ef6c00"])
    .data_color(columns="msrp", palette="Blues")
    .opt_interactive(use_search=True, use_filters=True)
)
```

*\[Rich HTML output --- view on the documentation site\]*

Each column uses its own independent scale: orange for `HP` and blue for `MSRP`. The scales are
computed from the full dataset, so a cell keeps its color when you filter by `Make`. (A [GTI](../reference/GTI.md#great_tables.GTI) table
can color them again from the rows a filter keeps instead: see
[Colors from the rows kept](gti-tables.md#colors-from-the-rows-kept).)

## Multiple Columns, Shared Scale

Pass `domain=` to lock the color range across columns so they share a common scale.

```{.python .cell-code}
(
    GT(gtcars_pl)
    .tab_header(
        title="GT Cars: HP and Torque on a shared scale",
        subtitle="Higher values are darker and both columns use the same domain",
    )
    .cols_label(mfr="Make", model="Model", year="Year", hp="HP", trq="Torque", msrp="MSRP")
    .fmt_integer(columns=["year", "hp", "trq"], use_seps=False)
    .fmt_currency(columns="msrp")
    .data_color(
        columns=["hp", "trq"],
        palette=["#edf8fb", "#006d2c"],
        domain=[200, 1000],
    )
    .opt_interactive(use_search=True)
)
```

*\[Rich HTML output --- view on the documentation site\]*

# Going Further with `GTI`

When readers need more than [opt\_interactive()](../reference/GT.opt_interactive.md#great_tables.GT.opt_interactive) gives them, make the table a [GTI](../reference/GTI.md#great_tables.GTI) table: its
filters, column profiles, grouping, linked tables and the explorer preset are in
[GTI Tables](gti-tables.md). Reading and setting an interactive table's view from Python (in a
notebook, in marimo, or in a Shiny, Streamlit, Panel or Solara app, which take [opt\_interactive()](../reference/GT.opt_interactive.md#great_tables.GT.opt_interactive)
tables too) is in [GTI in Python and Apps](gti-in-python-and-apps.md), as is showing tables in
pages an app makes itself, with Flask, Django or FastHTML.
