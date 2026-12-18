# Glossary

Terms used throughout the **Great Tables** documentation, listed alphabetically. Where a term
has a direct counterpart in the API, the relevant class, method, or module is noted.

::: {.definition-list}

* Alignment
  - The horizontal placement of text within its **cells**: left, center, or right. Each column is
    aligned by its dtype to begin with: numbers, dates, and times to the right (as are strings that
    look like them), other text to the left, and anything else centered. Set for columns (their
     **column labels** and **body** cells) with [cols\_align()](../reference/GT.cols_align.md#great_tables.GT.cols_align), or along the decimal mark with
     [cols\_align\_decimal()](../reference/GT.cols_align_decimal.md#great_tables.GT.cols_align_decimal). The **header** is centered unless [opt\_align\_table\_header()](../reference/GT.opt_align_table_header.md#great_tables.GT.opt_align_table_header)
    says otherwise, and any cell can be aligned with `style.text(align=...)`.

:::

::: {.definition-list}

* Body
  - The main data area of the table, consisting of rows and columns of cells that hold the
    underlying data values (after any formatting or substitution has been applied). The body
    excludes the **header**, **column header**, **stub**, **footer**, and any **summary rows**.
    Targetable with [loc.body()](../reference/loc.body.md#great_tables.loc.body).
* brand.yml
  - A [file format](https://posit-dev.github.io/brand-yml/) that describes an organization's
    colors and fonts (and more), for use across its documents, apps, and reports.
     [Theme.from\_brand()](../reference/Theme.md#great_tables.Theme.from_brand) turns one into a [Theme](../reference/Theme.md#great_tables.Theme), taking its background, foreground, and primary
    colors and its base font and font size, and [opt\_theme()](../reference/GT.opt_theme.md#great_tables.GT.opt_theme) applies it to a table (see
     **table theme**). This needs the `brand_yml` package (`pip install great_tables[brand]`).

:::

::: {.definition-list}

* Cell
  - A single value at the intersection of a row and a column within the **body**, **stub**, or
     **summary rows**. Cells are the fundamental unit that **formatters**, **styles**, and
     **footnotes** act upon.
* CLDR
  - The [Unicode Common Locale Data Repository](https://cldr.unicode.org/), the standard source of
    how each **locale** writes numbers, currencies, dates, and times. The locale data behind the
     **formatters** (decimal marks, digit grouping, currency symbols, month and day names, date and
    time patterns, and the plural forms of durations) comes from CLDR, partly by way of the Babel
    package. The flexible styles of [fmt\_date()](../reference/GT.fmt_date.md#great_tables.GT.fmt_date) and [fmt\_time()](../reference/GT.fmt_time.md#great_tables.GT.fmt_time) are named with CLDR
    skeletons (like `"yMMMd"`), and [fmt\_datetime()](../reference/GT.fmt_datetime.md#great_tables.GT.fmt_datetime) takes a CLDR pattern in `format_str=`.
* Column controls
  - In a **GTI table**, the small controls under each **column label**: the column's dtype (with
     [i\_inspect()](../reference/GTI.i_inspect.md#great_tables.GTI.i_inspect)), its **sorting control** (with [i\_sorting()](../reference/GTI.i_sorting.md#great_tables.GTI.i_sorting), on by default), and
    its **filtering control** (with [i\_cols\_filter()](../reference/GTI.i_cols_filter.md#great_tables.GTI.i_cols_filter)). What readers can do with each column (sort,
    search, resize, hide, move or group by it) is set with [i\_cols\_controls()](../reference/GTI.i_cols_controls.md#great_tables.GTI.i_cols_controls).
* Column header
  - The region directly above the **body** that contains all **column labels** and any
     **spanner labels**. It provides the labeling structure that maps data columns to their
    display names and groupings. Targetable as a whole with [loc.column\_header()](../reference/loc.column_header.md#great_tables.loc.column_header).
* Column labels
  - The individual text labels that identify each column in the table. By default they are the
    column names from the input DataFrame, but they can be overridden with [cols\_label()](../reference/GT.cols_label.md#great_tables.GT.cols_label) or
    transformed with [cols\_label\_with()](../reference/GT.cols_label_with.md#great_tables.GT.cols_label_with). Targetable with [loc.column\_labels()](../reference/loc.column_labels.md#great_tables.loc.column_labels).
* Column name
  - The name a column has in the input DataFrame, as distinct from its **column label**, the text
    shown for it in the table. The name stays the same whatever the label says, so it's what
     **column selectors** (e.g., `columns="hp"`) and [from\_column()](../reference/from_column.md#great_tables.from_column) refer to. A column's name is
    also its label until [cols\_label()](../reference/GT.cols_label.md#great_tables.GT.cols_label) gives it another, and [tab\_spanner\_delim()](../reference/GT.tab_spanner_delim.md#great_tables.GT.tab_spanner_delim) makes
     **spanner labels** from parts of the names.
* Column profile
  - In a **GTI table**, a small plot under a **column label** showing how the column's values are
    spread: a histogram for numbers and dates, and a strip of the most common values of other
    columns, with the share of missing values. Profiles follow the rows the **search** and
     **filters** keep. Added with [i\_cols\_profile()](../reference/GTI.i_cols_profile.md#great_tables.GTI.i_cols_profile).
* Column selector
  - An expression passed to a `columns=` parameter to identify which columns an operation
    should act on. Accepts a column name (string), a list of names, an integer index, a Polars
    selector expression (e.g., `cs.numeric()`), or a callable that takes a column name and
    returns a boolean. Column selectors are used throughout the API in methods like
     [fmt\_number()](../reference/GT.fmt_number.md#great_tables.GT.fmt_number), [cols\_align()](../reference/GT.cols_align.md#great_tables.GT.cols_align), [tab\_style()](../reference/GT.tab_style.md#great_tables.GT.tab_style), and many others.
* Control bar
  - The row of controls just below a **GTI table** that brings together what readers can do with
    the table as a whole: the **search** and keyboard shortcuts, the **page controls**, the
     **query** button (`{ }`), the buttons that open the table's **panels**, undo and redo (see
     **view state**), and a Reset button once the **view** has changed. A table made with
     [opt\_interactive()](../reference/GT.opt_interactive.md#great_tables.GT.opt_interactive) has a **pager** instead.
* CSV
  - Comma-separated values, a plain-text file of a table's rows, one line to a row. Readers of a
     **GTI table** can download its rows as a CSV file (or as TSV or JSON, or copy them) from the
    export **panel**, with [i\_export()](../reference/GTI.i_export.md#great_tables.GTI.i_export). The file has the rows the **search** and **filters**
    keep, on every page and in the order shown, with each cell's text as the table shows it and the
     **column labels** as its first row. A cell a spreadsheet would read as a formula starts with a
     `'`, so that it's read as text.

:::

::: {.definition-list}

* Data color
  - A technique for colorizing **cell** backgrounds based on data values, providing a visual
    encoding of magnitude or category directly in the table. Applied with [data\_color()](../reference/GT.data_color.md#great_tables.GT.data_color), which
    supports custom palettes, ColorBrewer palettes, domain specification, and automatic
    contrasting text color.

:::

::: {.definition-list}

* Excel table
  - A table saved as an Excel workbook (`.xlsx`) by [gtsave()](../reference/GT.gtsave.md#great_tables.GT.gtsave), which **gridwell** writes. Each
    cell holds the number, date, or boolean behind its formatted text, so the values can still be
    summed and sorted in the spreadsheet.

:::

::: {.definition-list}

* Filter
  - In an **interactive table**, a control that keeps only the rows matching a condition on one
    column, opened from the column's filter button. A **GTI table** gets filters with
     [i\_cols\_filter()](../reference/GTI.i_cols_filter.md#great_tables.GTI.i_cols_filter), of five types: `"text"`, `"facet"` (a checklist of values), `"range"`,
     `"date"`, and `"bool"`. A row is shown when it passes every filter and the **search**.
* Filter tokens
  - In a **GTI table**, a token for each **filter** in use, shown below the table, that says
    which rows the filter keeps. A token's ✕ removes its filter.
* Filtering control
  - In a **GTI table**, the funnel button under a **column label** (one of its **column controls**)
    that opens the column's **filter**, given to the columns of [i\_cols\_filter()](../reference/GTI.i_cols_filter.md#great_tables.GTI.i_cols_filter). Its funnel
    is filled in while the filter is in use.
* Font stack
  - A list of fonts in order of preference, of which the browser uses the first it has, so a table
    looks much the same on every system. [system\_fonts()](../reference/system_fonts.md#great_tables.system_fonts) gives one of 15 themed stacks (such as
     `"system-ui"`, the default, `"humanist"`, `"monospace-code"`, or `"didone"`), which
     [opt\_table\_font()](../reference/GT.opt_table_font.md#great_tables.GT.opt_table_font) uses for the whole table with `stack=`. Its `font=` puts fonts (including
    web fonts from [google\_font()](../reference/google_font.md#great_tables.google_font)) before those of the stack.
* Footer
  - The bottom region of the table, below the **body** and any **summary rows**. It contains
     **footnotes** and **source notes**. Targetable as a whole with [loc.footer()](../reference/loc.footer.md#great_tables.loc.footer).
* Footnote
  - An annotation consisting of two linked parts: a **footnote mark** placed at a specific
    location in the table, and the corresponding footnote text rendered in the **footer**. Added
    with [tab\_footnote()](../reference/GT.tab_footnote.md#great_tables.GT.tab_footnote). When multiple footnotes share the same text, the mark is reused
    rather than duplicated.
* Footnote mark
  - A small symbol (number, letter, or typographic symbol) attached to a **cell** or label in
    the table that links it to its corresponding **footnote** text in the **footer**. Marks are
    ordered left-to-right, top-to-bottom according to their position in the table. The mark
    style is configured with [opt\_footnote\_marks()](../reference/GT.opt_footnote_marks.md#great_tables.GT.opt_footnote_marks), which accepts keywords like `"numbers"`
    (the default), `"letters"`, `"LETTERS"`, `"standard"` (four traditional symbols), or
     `"extended"` (six symbols), as well as custom lists of strings.
* Formatter
  - A method that transforms how raw data values are displayed in **cells** without altering the
    underlying data. All built-in formatters follow the `fmt_*()` naming convention (e.g.,
     [fmt\_number()](../reference/GT.fmt_number.md#great_tables.GT.fmt_number), [fmt\_currency()](../reference/GT.fmt_currency.md#great_tables.GT.fmt_currency), [fmt\_date()](../reference/GT.fmt_date.md#great_tables.GT.fmt_date)). A general-purpose [fmt()](../reference/GT.fmt.md#great_tables.GT.fmt) method
    accepts a custom formatting function. The `vals` module provides standalone equivalents for use
    outside a [GT](../reference/GT.md#great_tables.GT) object, such as in **summary rows** definitions.

:::

::: {.definition-list}

* Grand summary rows
  - Aggregation rows that summarize the entire table's data, regardless of **row groups**.
    Created with [grand\_summary\_rows()](../reference/GT.grand_summary_rows.md#great_tables.GT.grand_summary_rows) and placed at the very bottom of the **body** (above the
     **footer**). Targetable with [loc.grand\_summary()](../reference/loc.grand_summary.md#great_tables.loc.grand_summary).
* gridwell
  - A table renderer, with an engine written in Rust, that draws the same table (its structure,
    formatting, and styles) in many formats from one description of it, the gridwell IR (a JSON
    document). [as\_gridwell()](../reference/GT.as_gridwell.md#great_tables.GT.as_gridwell) writes a table's IR, and with gridwell installed
    (`pip install "great_tables[gridwell]"`), [gtsave()](../reference/GT.gtsave.md#great_tables.GT.gtsave) uses it to save an **SVG table**,
     **Word table**, **Excel table**, **PowerPoint table**, **RTF table**, or **Typst table**, with no
    browser needed. The [gridwell](https://github.com/rich-iannone/gridwell) package itself also
    writes HTML, LaTeX, terminal text, and the Pandoc and Quarto ASTs.
* GT object
  - The central object in **Great Tables**, created by passing a Polars, Pandas, or PyArrow table
    to [GT()](../reference/GT.md#great_tables.GT). All table-building operations are methods on this object and return a modified copy,
    enabling method chaining. Optional constructor arguments include `rowname_col` (to create a
     **stub**), `groupname_col` (to create **row groups**), `locale`, and `id`.
* GTI table
  - An **interactive table** made with [GTI()](../reference/GTI.md#great_tables.GTI) rather than [GT()](../reference/GT.md#great_tables.GT), built like a **GT object** and
    rendered as a table readers work with. Its `i_` methods set what readers can do with it, column
    by column: which **filters** they get, which columns they can hide, move or pin, how they can
    export the rows, and how the table is first shown (its **view**). [GTI.from\_gt()](../reference/GTI.from_gt.md#great_tables.GTI.from_gt) turns a [GT](../reference/GT.md#great_tables.GT)
    table into a [GTI](../reference/GTI.md#great_tables.GTI) table.

:::

::: {.definition-list}

* Header
  - The topmost region of the table, positioned above the **column header**. It contains the
     **title** and optionally a **subtitle**. Set with [tab\_header()](../reference/GT.tab_header.md#great_tables.GT.tab_header). Targetable as a whole with
     [loc.header()](../reference/loc.header.md#great_tables.loc.header).
* Height handle
  - In a **GTI table** whose body scrolls within a set height (with [i\_scroll()](../reference/GTI.i_scroll.md#great_tables.GTI.i_scroll)), the handle
    at the foot of the body that readers drag for a taller or shorter body. A double click on it
    restores the set height.
* Hidden column
  - A column that is present in the underlying data but not rendered in the output table.
    Columns can be hidden with [cols\_hide()](../reference/GT.cols_hide.md#great_tables.GT.cols_hide) and restored with [cols\_unhide()](../reference/GT.cols_unhide.md#great_tables.GT.cols_unhide). Hidden columns
    remain accessible for operations like **merged columns** patterns, **data color** mapping,
    and [from\_column()](../reference/from_column.md#great_tables.from_column) references.
* HTML
  - The markup language of web pages, and the format a table is made in first (see **HTML table**).
    Text given to [html()](../reference/html.md#great_tables.md) is used as HTML rather than escaped, so it can have tags such as
     `<b>`, `<br>`, or `<span style="...">` wherever a method takes text that may be formatted (a
     **title**, a **column label**, a **source note**, and so on). See also **Markdown**.
* HTML table
  - A table as HTML: a `<table>` element, in a `<div>` with a `<style>` block of the table's CSS
    (scoped to its ID, so that tables on the same page don't restyle each other). It's how a table
    is shown in a notebook, a Quarto document, or a browser ([show()](../reference/GT.show.md#great_tables.GT.show)), and what
     [as\_raw\_html()](../reference/GT.as_raw_html.md#great_tables.GT.as_raw_html) gives as text (see **raw HTML**). An **interactive table** is an HTML table
    too, followed by the script that makes it interactive.

:::

::: {.definition-list}

* Interactive table
  - A table that readers can sort, search, filter, and page through in the browser, with no server
    or other library needed. It's made either by adding [opt\_interactive()](../reference/GT.opt_interactive.md#great_tables.GT.opt_interactive) to a [GT](../reference/GT.md#great_tables.GT) table's method
    chain, for a published table that readers can browse, or as a **GTI table**, for a table that is
    an interface. Both keep the table's formatting, styles, and structure.

:::

::: {.definition-list}

* LaTeX table
  - A table as a LaTeX fragment, for a LaTeX document or a PDF made through LaTeX (as Quarto does),
    given as text by [as\_latex()](../reference/GT.as_latex.md#great_tables.GT.as_latex). It's a `tabular*` environment in a `table` float (placed with
     `tbl_pos=`), or a `longtable` that breaks across pages with `use_longtable=True`, and it needs
    the `booktabs` package. LaTeX output is still experimental, and not every style carries over.
* Linked tables
  - **GTI tables** on the same page that work together through [i\_link()](../reference/GTI.i_link.md#great_tables.GTI.i_link): the rows a reader
    selects in one (see **selection**) filter the others to the rows with the same values in a
    shared column.
* Locale
  - A language/region identifier (e.g., `"en"`, `"de"`, `"fr-CA"`) that controls how **formatters**
    render numbers, currencies, dates, and times. Locale determines things like the decimal mark,
    digit grouping separator, currency symbol, and date/time patterns. Set at the table level with
     `GT(locale=...)` or [with\_locale()](../reference/GT.with_locale.md#great_tables.GT.with_locale), or overridden per formatter call.
* Location selector
  - An object from the `loc` module that identifies a specific region or set of **cells** in
    the table. Location selectors are used in [tab\_style()](../reference/GT.tab_style.md#great_tables.GT.tab_style) to target where styles are applied
    and in [tab\_footnote()](../reference/GT.tab_footnote.md#great_tables.GT.tab_footnote) to place **footnote marks**. Examples include [loc.body()](../reference/loc.body.md#great_tables.loc.body),
     [loc.column\_labels()](../reference/loc.column_labels.md#great_tables.loc.column_labels), [loc.stub()](../reference/loc.stub.md#great_tables.loc.stub), and [loc.header()](../reference/loc.header.md#great_tables.loc.header).

:::

::: {.definition-list}

* Markdown
  - A plain-text way of writing formatted text, with marks such as `**bold**`, `*italic*`,
     `` `code` ``, and `[a link](https://...)`. Text given to [md()](../reference/md.md#great_tables.md) is rendered from Markdown
    wherever a method takes text that may be formatted (a **title**, a **column label**, a
     **footnote**, a **source note**, and so on), and [fmt\_markdown()](../reference/GT.fmt_markdown.md#great_tables.GT.fmt_markdown) renders the Markdown in
     **body** cells. See also **HTML**.
* Merged columns
  - A display technique that combines content from multiple columns into a single column using
    a pattern string. Created with [cols\_merge()](../reference/GT.cols_merge.md#great_tables.GT.cols_merge), where the pattern uses `{0}`, `{1}`, etc. to
    reference column values (e.g., `"{0} ({1})"`). Conditional removal of content when values
    are missing is supported via `<<`/`>>` delimiters in the pattern. Convenience variants
    include [cols\_merge\_uncert()](../reference/GT.cols_merge_uncert.md#great_tables.GT.cols_merge_uncert), [cols\_merge\_range()](../reference/GT.cols_merge_range.md#great_tables.GT.cols_merge_range), and [cols\_merge\_n\_pct()](../reference/GT.cols_merge_n_pct.md#great_tables.GT.cols_merge_n_pct).

:::

::: {.definition-list}

* Nanoplot
  - A tiny inline visualization embedded directly in a table **cell** via [fmt\_nanoplot()](../reference/GT.fmt_nanoplot.md#great_tables.GT.fmt_nanoplot).
    Supports `"line"`, `"bar"`, and `"boxplot"` plot types, with optional reference lines,
    reference areas, and automatic y-axis scaling across rows. Appearance is customized through
     [nanoplot\_options()](../reference/nanoplot_options.md#great_tables.nanoplot_options).

:::

::: {.definition-list}

* Padding
  - The space between a **cell**\'s content and its edges. Each part of the table has its own,
    vertical and horizontal, set with [tab\_options()](../reference/GT.tab_options.md#great_tables.GT.tab_options): e.g., `data_row_padding=` (8px by
    default) and `data_row_padding_horizontal=` (5px) for the **body**\'s rows, and
     `heading_padding=`, `column_labels_padding=`, and `source_notes_padding=` for other parts.
     [opt\_vertical\_padding()](../reference/GT.opt_vertical_padding.md#great_tables.GT.opt_vertical_padding) and [opt\_horizontal\_padding()](../reference/GT.opt_horizontal_padding.md#great_tables.GT.opt_horizontal_padding) scale all of them at once,
    for a tighter or roomier table.
* Page controls
  - In a **GTI table**\'s **control bar**, the buttons for the first, previous, next, and last pages,
    around the page counter ("1 / 2"), which can be clicked to type the page to go to. The page
    size is set with [i\_pagination()](../reference/GTI.i_pagination.md#great_tables.GTI.i_pagination).
* Pager
  - The page buttons and row count below a table made with [opt\_interactive()](../reference/GT.opt_interactive.md#great_tables.GT.opt_interactive), in place of a
     **GTI table**\'s **control bar**. Its style is set with `opt_interactive(pagination_type=...)`.
* Paging
  - Showing an **interactive table**\'s rows a page at a time. A **GTI table** is paged by default,
    ten rows to a page, as set with [i\_pagination()](../reference/GTI.i_pagination.md#great_tables.GTI.i_pagination) (`i_pagination(False)` shows every row).
    Readers go from page to page with the **page controls** (or the arrow keys, Page Up and Page
    Down, and Home and End), choose a page size in the info **panel**, or drag the foot of the rows
    for a row more or fewer on each page. Each page is as tall as a full one, so the controls stay
    in place. A table made with [opt\_interactive()](../reference/GT.opt_interactive.md#great_tables.GT.opt_interactive) is paged with its **pager**. See also
     **scrolling in place**.
* Pandas
  - A DataFrame library for Python, one of those whose tables [GT()](../reference/GT.md#great_tables.GT) and [GTI()](../reference/GTI.md#great_tables.GTI) take (along with
     **Polars** and **PyArrow**). The datasets in `great_tables.data` are Pandas DataFrames when
    imported by name (e.g., `from great_tables.data import towny`), and `data.pd` has them too. With
    a Pandas DataFrame, rows are chosen by position, by a boolean mask, or with a function (see
     **row selector**), as the Polars expressions some methods take need a Polars DataFrame.
* Panel
  - In a **GTI table**, a box opened from a button in the **control bar**: the Columns panel (to
    hide and move columns), the grouping panel (to group the rows by a column), the export panel
    (from [i\_export()](../reference/GTI.i_export.md#great_tables.GTI.i_export)), and the info panel, which says how the table is sorted and can go
    back to the view it was first shown with.
* PDF
  - A table saved as a PDF file by [gtsave()](../reference/GT.gtsave.md#great_tables.GT.gtsave) (with a `.pdf` file name), which draws the
     **HTML table** in a headless Chrome or Chromium browser (through the `nokap` package) and prints
    it to the page. The PDF is vector, so it stays sharp at any size and the `zoom=` of images
    doesn't apply. For a table in a PDF made through LaTeX, see **LaTeX table**.
* Pinned columns
  - In a wide **GTI table** that scrolls sideways, columns that stay in view, on the left (after the
     **stub**, which always stays) or on the right. Set with [i\_cols\_pin()](../reference/GTI.i_cols_pin.md#great_tables.GTI.i_cols_pin).
* PNG
  - A table saved as a PNG image by [gtsave()](../reference/GT.gtsave.md#great_tables.GT.gtsave) (with a `.png` file name, or one with no
    extension), which takes a screenshot of the **HTML table** in a headless Chrome or Chromium
    browser (through the `nokap` package). `zoom=` sets the image's resolution (2, for twice the
    pixels, by default) and `expand=` the space around the table. JPEG (`.jpg`) and WebP (`.webp`)
    images are saved in the same way. Where no browser can run, **gridwell** draws a PNG instead
    (`engine=`).
* Polars
  - A DataFrame library for Python, one of those whose tables [GT()](../reference/GT.md#great_tables.GT) and [GTI()](../reference/GTI.md#great_tables.GTI) take (along with
     **Pandas** and **PyArrow**), and the one the User Guide mostly uses. With a Polars DataFrame,
     **column selectors** can be Polars selectors (e.g., `cs.numeric()`), **row selectors** can be
    Polars expressions (e.g., `pl.col("hp") > 600`), and **summary rows** can be computed with
    Polars expressions. The datasets in `data.pl` are Polars DataFrames, and a DataFrame's `.style`
    property makes a **GT object** of it. A **GTI table** also takes a Polars LazyFrame.
* PowerPoint table
  - A table saved as a PowerPoint presentation (`.pptx`) by [gtsave()](../reference/GT.gtsave.md#great_tables.GT.gtsave), which **gridwell**
    writes: a slide with the table on it as a PowerPoint table that can be edited.
* Preheader
  - Optional content rendered above the table element itself (before the **header**). Set via
     `tab_header(preheader=...)`. Accepts raw HTML strings and is useful for adding
    non-tabular content like badges or links that sit outside the table's visual boundaries.
* Preset
  - The settings a **GTI table** starts with, chosen with `GTI(preset=...)`: `"report"` (the
    default), for a table to be read, or `"explorer"`, for looking through data, with every column
    filtered, profiled, hideable and movable, compact monospaced rows, CSV export, and the
     **row numbers** and **status line** of [i\_inspect()](../reference/GTI.i_inspect.md#great_tables.GTI.i_inspect). The `i_` methods change a preset
    as they would any table.
* PyArrow
  - The Python library of Apache Arrow, a columnar format for data in memory. A PyArrow Table is one
    of the tables [GT()](../reference/GT.md#great_tables.GT) and [GTI()](../reference/GTI.md#great_tables.GTI) take (along with **Polars** and **Pandas** DataFrames), with
    its columns chosen by name or position and its rows by position, by a boolean mask, or with a
    function (see **column selector** and **row selector**).

:::

::: {.definition-list}

* Query
  - A **GTI table**\'s **filters** written as text, such as `mfr in ("Ferrari") and hp >= 600`. The
     `{ }` button in the **control bar** opens the query for readers to edit, and
    the `filter=` argument of [i\_view()](../reference/GTI.i_view.md#great_tables.GTI.i_view) takes one to set the filters the table starts with.

:::

::: {.definition-list}

* Raw HTML
  - The HTML of a table (see **HTML table**) as text, from [as\_raw\_html()](../reference/GT.as_raw_html.md#great_tables.GT.as_raw_html), or written to a
    file by [write\_raw\_html()](../reference/GT.write_raw_html.md#great_tables.GT.write_raw_html), for putting the table in a web page, an app, or an email of
    one's own. By default it's a fragment: the table and its `<style>` block. `inline_css=True` puts
    the CSS on each element instead (as email needs), `make_page=True` makes a complete HTML page of
    it, and `all_important=True` marks each CSS declaration `!important`, to win over the styles of
    the page around it.
* Responsive layout
  - How a **GTI table** fits a container narrower than itself, set with [i\_responsive()](../reference/GTI.i_responsive.md#great_tables.GTI.i_responsive):
     `"scroll"` (the table scrolls sideways), `"stack"` (each row becomes a card, below
     `stack_below=` pixels), or `"collapse"` (columns are dropped by their priority from
     [i\_cols\_priority()](../reference/GTI.i_cols_priority.md#great_tables.GTI.i_cols_priority), and each row gets a button showing what was dropped). The default,
     `"auto"`, picks one from the table's columns.
* Row details
  - In a **GTI table**, more content for each row, shown under it when the reader clicks the arrow
    by the row (or uses Expand all in the info **panel**). Made from each row's values by a
    function given to [i\_row\_details()](../reference/GTI.i_row_details.md#great_tables.GTI.i_row_details), or taken from a column.
* Row group
  - A categorical label that divides the **body** into logical sections of rows. Row groups
    appear as spanning labels across the full width of the table. Created by passing
     `groupname_col=` to [GT()](../reference/GT.md#great_tables.GT) and ordered with [row\_group\_order()](../reference/GT.row_group_order.md#great_tables.GT.row_group_order). Targetable with
     [loc.row\_groups()](../reference/loc.row_groups.md#great_tables.loc.row_groups).
* Row numbers
  - In a **GTI table** with [i\_inspect()](../reference/GTI.i_inspect.md#great_tables.GTI.i_inspect), the number at the start of each row giving its
    place in the data, which stays with the row as the table is sorted and filtered. A DataFrame's
    rows are numbered from 0 and a database's from 1, unless `row_start=` says otherwise.
* Row selector
  - An expression passed to a `rows=` parameter to identify which rows an operation should act
    on. Accepts an integer index, a list of indices, a list of row names (when a **stub** is
    present), a Polars expression, or a callable. Row selectors are used in methods like
     [fmt\_number()](../reference/GT.fmt_number.md#great_tables.GT.fmt_number), [tab\_style()](../reference/GT.tab_style.md#great_tables.GT.tab_style), [cols\_merge()](../reference/GT.cols_merge.md#great_tables.GT.cols_merge), and others.
* RTF table
  - A table saved as an RTF (Rich Text Format) document by [gtsave()](../reference/GT.gtsave.md#great_tables.GT.gtsave) (with an `.rtf` file
    name), which **gridwell** writes. RTF opens in most word processors, and is common in clinical
    reporting.

:::

::: {.definition-list}

* Scrolling in place
  - A **GTI table** whose **body** scrolls within a set height, given to [i\_scroll()](../reference/GTI.i_scroll.md#great_tables.GTI.i_scroll) (as
    pixels or a CSS length such as `"60vh"`), rather than growing with its rows. The **header** and
     **column labels** stay in view, each **row group**\'s heading sticks below them while its rows go
    by, and the **grand summary rows** stick to the bottom. Readers make the body taller or shorter
    with the **height handle**. With **paging** too, each page scrolls within the height.
* Search
  - In an **interactive table**, a field that keeps the rows with what's typed in any searchable
    column's cells, as the table shows them, ignoring case and accents. In a **GTI table** it's in
    the **control bar** (with [i\_search()](../reference/GTI.i_search.md#great_tables.GTI.i_search), on by default) and is opened with `/`.
* Selection
  - The rows a reader has selected in a **GTI table** with [i\_selection()](../reference/GTI.i_selection.md#great_tables.GTI.i_selection), by clicking the
    rows or their checkboxes (one row with `"single"`, any number with `"multiple"`). The selection
    links **linked tables**, can be exported, and can be read from Python.
* Sorting control
  - In a **GTI table**, the arrows button under a **column label** (one of its **column controls**)
    that sorts the rows by the column: one click for ascending order, another for descending, and a
    third to go back to the table's own order (clicking the label does the same). With Shift held,
    the column is added to the sort, and a number by its arrows gives its place in it. Rows are
    sorted by the column's values, not by how they're formatted, and stay in their **row groups**.
    Sorting is on by default (see [i\_sorting()](../reference/GTI.i_sorting.md#great_tables.GTI.i_sorting)).
* Source note
  - Citation or attribution text displayed in the **footer**, below any **footnotes**. Added
    with [tab\_source\_note()](../reference/GT.tab_source_note.md#great_tables.GT.tab_source_note) and supports [md()](../reference/md.md#great_tables.md) and [html()](../reference/html.md#great_tables.md) formatting. Multiple source notes
    can be added and appear in the order they were defined. Targetable with [loc.source\_notes()](../reference/loc.source_notes.md#great_tables.loc.source_notes).
* Spanner label
  - A label in the **column header** that spans across multiple contiguous **column labels**,
    providing a higher-level grouping. Created with [tab\_spanner()](../reference/GT.tab_spanner.md#great_tables.GT.tab_spanner) or automatically with
     [tab\_spanner\_delim()](../reference/GT.tab_spanner_delim.md#great_tables.GT.tab_spanner_delim) (which splits column names at a delimiter character), and relabeled with
     [tab\_spanner\_label\_with()](../reference/GT.tab_spanner_label_with.md#great_tables.GT.tab_spanner_label_with). Spanners can be nested to any depth. Targetable with
     [loc.spanner\_labels()](../reference/loc.spanner_labels.md#great_tables.loc.spanner_labels).
* Status line
  - In a **GTI table** with [i\_inspect()](../reference/GTI.i_inspect.md#great_tables.GTI.i_inspect), the line just above the table saying what the data
    is and how much of it is shown (e.g., "Polars DataFrame · 12 of 47 rows × 4 columns").
* Stub
  - A reserved leftmost column of the table that holds row labels, visually set apart from the
     **body** by a vertical dividing line. Created by passing `rowname_col=` to [GT()](../reference/GT.md#great_tables.GT). The stub
    provides a way to name rows and is required for row-based selection by name. Targetable with
     [loc.stub()](../reference/loc.stub.md#great_tables.loc.stub). The [stub](../reference/stub.md#great_tables.stub) sentinel object (importable from `great_tables`) can be
    used in [cols\_width()](../reference/GT.cols_width.md#great_tables.GT.cols_width) to set the stub column's width.
* Stubhead
  - The cell at the top-left corner of the table, at the intersection of the **stub** and the
     **column header**. It exists only when a **stub** is present and can be labeled with
     [tab\_stubhead()](../reference/GT.tab_stubhead.md#great_tables.GT.tab_stubhead). Targetable with [loc.stubhead()](../reference/loc.stubhead.md#great_tables.loc.stubhead).
* Style
  - A visual property applied to table elements via [tab\_style()](../reference/GT.tab_style.md#great_tables.GT.tab_style). Styles are defined using
    objects from the `style` module: [style.text()](../reference/style.text.md#great_tables.style.text) for text properties (color, font, size,
    weight, alignment), [style.fill()](../reference/style.fill.md#great_tables.style.fill) for background color, [style.borders()](../reference/style.borders.md#great_tables.style.borders) for cell borders,
    and [style.css()](../reference/style.css.md#great_tables.style.css) for arbitrary CSS. Styles are paired with **location selectors** to target
    specific parts of the table.
* Subtitle
  - Secondary descriptive text displayed below the **title** in the **header**. Set via
     `tab_header(subtitle=...)`. Supports [md()](../reference/md.md#great_tables.md) and [html()](../reference/html.md#great_tables.md) formatting. Targetable with
     [loc.subtitle()](../reference/loc.subtitle.md#great_tables.loc.subtitle).
* Summary rows
  - Aggregation rows placed within each **row group** that summarize that group's data. Created
    with [summary\_rows()](../reference/GT.summary_rows.md#great_tables.GT.summary_rows), which accepts aggregation functions (Polars expressions or callables)
    and an optional formatter. Can be placed at the top or bottom of each group with the
     `side=` parameter. Targetable with [loc.summary()](../reference/loc.summary.md#great_tables.loc.summary).
* SVG table
  - A table saved as an SVG image (`.svg`) by [gtsave()](../reference/GT.gtsave.md#great_tables.GT.gtsave), which **gridwell** draws: a vector
    image, sharp at any size, with the table's text as text. SVG output is still experimental in
    gridwell, and its styling may change between releases.

:::

::: {.definition-list}

* Table theme
  - A coordinated set of visual options that control the overall appearance of the table.
     **Great Tables** provides 36 premade themes via [opt\_stylize()](../reference/GT.opt_stylize.md#great_tables.GT.opt_stylize), combining 6 visual styles with 6
    color palettes. Fine-grained control over every aspect of the table's appearance is available
    through [tab\_options()](../reference/GT.tab_options.md#great_tables.GT.tab_options).
* Title
  - The main heading text displayed at the top of the **header**. Set via
     `tab_header(title=...)`. Supports [md()](../reference/md.md#great_tables.md) and [html()](../reference/html.md#great_tables.md) formatting. Targetable with
     [loc.title()](../reference/loc.title.md#great_tables.loc.title).
* Typst table
  - A table saved as Typst markup (`.typ`) by [gtsave()](../reference/GT.gtsave.md#great_tables.GT.gtsave), which **gridwell** writes: a fragment
    using Typst's `#table()` function, to be included in a [Typst](https://typst.app/) document (or
    a Quarto document rendered to PDF with Typst).

:::

::: {.definition-list}

* View
  - How a reader has a **GTI table** set up: its **filters**, sort, **search**, page, page size,
    hidden columns, the column its rows are grouped by, and the height of a body that scrolls. The
    view the table starts with is set with [i\_view()](../reference/GTI.i_view.md#great_tables.GTI.i_view). See also **view state**.
* View state
  - A **GTI table**\'s **view** as it's kept with [i\_view\_state()](../reference/GTI.i_view_state.md#great_tables.GTI.i_view_state): in the page's URL, so a
    reloaded or shared page opens the table as it was, and optionally in the browser's storage
    (`storage=True`). It also gives the **control bar** undo and redo buttons. Keeping the view in
    the URL needs a table ID.

:::

::: {.definition-list}

* Word table
  - A table saved as a Word document (`.docx`) by [gtsave()](../reference/GT.gtsave.md#great_tables.GT.gtsave), which **gridwell** writes: a
    Word table that can be edited, with the title, subtitle, and notes in Word paragraph styles of
    their own, so the document's look can be changed in Word.

:::
