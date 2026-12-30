# Reference

## Table Creation

All tables created in Great Tables begin by using [GT()](GT.md#great_tables.GT). With this class, we supply the input data table and some basic options for creating a stub and row groups (with the `rowname_col=` and `groupname_col=` arguments). A table can also be made from a Markdown table, such as one in a model's reply, with [GT.from\_markdown()](GT.from_markdown.md#great_tables.GT.from_markdown), or from a spec (JSON that says how the table is made) with [GT.from\_spec()](GT.from_spec.md#great_tables.GT.from_spec). In a shinychat app, [shinychat.gt\_tables()](shinychat.gt_tables.md#great_tables.shinychat.gt_tables) swaps each table in a model's reply for a GT table as the reply streams in. All GT methods are documented on their own pages.

::: {.definition-list}

* [GT](GT.md#great_tables.GT)
  - Create a **Great Tables** object.
* [GT.from\_markdown()](GT.from_markdown.md#great_tables.GT.from_markdown)
  - Make a table from a Markdown table.
* [shinychat.gt\_tables()](shinychat.gt_tables.md#great_tables.shinychat.gt_tables)
  - Show the tables in a model's reply as GT tables, in a shinychat app.
* [GT.from\_spec()](GT.from_spec.md#great_tables.GT.from_spec)
  - Make a table from a spec.

:::

## Major structural table parts

A table can contain a few useful components for conveying additional information. These include a header (with a titles and subtitle), a footer (with source notes), and additional areas for labels (row group labels, column spanner labels, the stubhead label). We can perform styling on targeted table locations with the [`tab_style()`](GT.tab_style.md#great_tables.GT.tab_style) method.

::: {.definition-list}

* [GT.tab\_header()](GT.tab_header.md#great_tables.GT.tab_header)
  - Add a table header.
* [GT.tab\_spanner()](GT.tab_spanner.md#great_tables.GT.tab_spanner)
  - Insert a spanner above a selection of column headings.
* [GT.tab\_spanner\_delim()](GT.tab_spanner_delim.md#great_tables.GT.tab_spanner_delim)
  - Insert spanners by splitting column names with a delimiter.
* [GT.tab\_spanner\_label\_with()](GT.tab_spanner_label_with.md#great_tables.GT.tab_spanner_label_with)
  - Relabel column spanners using a function.
* [GT.tab\_stub()](GT.tab_stub.md#great_tables.GT.tab_stub)
  - Add a table stub, to emphasize row and group information.
* [GT.tab\_stubhead()](GT.tab_stubhead.md#great_tables.GT.tab_stubhead)
  - Add label text to the stubhead.
* [GT.tab\_stub\_indent()](GT.tab_stub_indent.md#great_tables.GT.tab_stub_indent)
  - Control indentation of row labels in the stub.
* [GT.row\_group\_order()](GT.row_group_order.md#great_tables.GT.row_group_order)
  - Set the order of the row groups.
* [GT.tab\_footnote()](GT.tab_footnote.md#great_tables.GT.tab_footnote)
  - Add a table footnote.
* [GT.tab\_source\_note()](GT.tab_source_note.md#great_tables.GT.tab_source_note)
  - Add a source note citation.
* [GT.rm\_header()](GT.rm_header.md#great_tables.GT.rm_header)
  - Remove the table header.
* [GT.rm\_stubhead()](GT.rm_stubhead.md#great_tables.GT.rm_stubhead)
  - Remove the stubhead label.
* [GT.rm\_spanners()](GT.rm_spanners.md#great_tables.GT.rm_spanners)
  - Remove column spanners.
* [GT.rm\_footnotes()](GT.rm_footnotes.md#great_tables.GT.rm_footnotes)
  - Remove table footnotes.
* [GT.rm\_source\_notes()](GT.rm_source_notes.md#great_tables.GT.rm_source_notes)
  - Remove table source notes.
* [GT.tab\_style()](GT.tab_style.md#great_tables.GT.tab_style)
  - Add custom style to one or more cells
* [GT.tab\_style\_body()](GT.tab_style_body.md#great_tables.GT.tab_style_body)
  - Apply styles to body cells based on their data values.
* [GT.tab\_options()](GT.tab_options.md#great_tables.GT.tab_options)
  - Modify the table output options.

:::

## Formatting column data

Columns of data can be formatted with the `fmt_*()` methods. We can specify the rows of these columns quite precisely with the `rows` argument. We get to apply these methods exactly once to each data cell (last call wins). Need to do custom formatting? Use the [`fmt()`](GT.fmt.md#great_tables.GT.fmt) method and define your own formatter. The `sub_*()` methods allow you to perform substitution operations and [data\_color()](GT.data_color.md#great_tables.GT.data_color) provides a lot of power for colorizing body cells based on their data values. The [col\_numeric()](col_numeric.md#great_tables.col_numeric), [col\_bin()](col_bin.md#great_tables.col_bin), and [col\_factor()](col_factor.md#great_tables.col_factor) helpers create color-mapping functions for use with its `fn=` argument.

::: {.definition-list}

* [GT.fmt\_number()](GT.fmt_number.md#great_tables.GT.fmt_number)
  - Format numeric values.
* [GT.fmt\_integer()](GT.fmt_integer.md#great_tables.GT.fmt_integer)
  - Format values as integers.
* [GT.fmt\_scientific()](GT.fmt_scientific.md#great_tables.GT.fmt_scientific)
  - Format values to scientific notation.
* [GT.fmt\_engineering()](GT.fmt_engineering.md#great_tables.GT.fmt_engineering)
  - Format values to engineering notation.
* [GT.fmt\_number\_si()](GT.fmt_number_si.md#great_tables.GT.fmt_number_si)
  - Format values with SI (metric) prefixes.
* [GT.fmt\_percent()](GT.fmt_percent.md#great_tables.GT.fmt_percent)
  - Format values as a percentage.
* [GT.fmt\_partsper()](GT.fmt_partsper.md#great_tables.GT.fmt_partsper)
  - Format values as parts-per quantities.
* [GT.fmt\_currency()](GT.fmt_currency.md#great_tables.GT.fmt_currency)
  - Format values as currencies.
* [GT.fmt\_roman()](GT.fmt_roman.md#great_tables.GT.fmt_roman)
  - Format values as Roman numerals.
* [GT.fmt\_fraction()](GT.fmt_fraction.md#great_tables.GT.fmt_fraction)
  - Format values as mixed fractions.
* [GT.fmt\_chem()](GT.fmt_chem.md#great_tables.GT.fmt_chem)
  - Format chemical formulas.
* [GT.fmt\_index()](GT.fmt_index.md#great_tables.GT.fmt_index)
  - Format values as index characters.
* [GT.fmt\_url()](GT.fmt_url.md#great_tables.GT.fmt_url)
  - Format values as URL links.
* [GT.fmt\_email()](GT.fmt_email.md#great_tables.GT.fmt_email)
  - Format values as email links.
* [GT.fmt\_bytes()](GT.fmt_bytes.md#great_tables.GT.fmt_bytes)
  - Format values as bytes.
* [GT.fmt\_date()](GT.fmt_date.md#great_tables.GT.fmt_date)
  - Format values as dates.
* [GT.fmt\_time()](GT.fmt_time.md#great_tables.GT.fmt_time)
  - Format values as times.
* [GT.fmt\_datetime()](GT.fmt_datetime.md#great_tables.GT.fmt_datetime)
  - Format values as datetimes.
* [GT.fmt\_duration()](GT.fmt_duration.md#great_tables.GT.fmt_duration)
  - Format numeric or duration values as styled time duration strings.
* [GT.fmt\_tf()](GT.fmt_tf.md#great_tables.GT.fmt_tf)
  - Format True and False values.
* [GT.fmt\_markdown()](GT.fmt_markdown.md#great_tables.GT.fmt_markdown)
  - Format Markdown text.
* [GT.fmt\_units()](GT.fmt_units.md#great_tables.GT.fmt_units)
  - Format measurement units.
* [GT.fmt\_image()](GT.fmt_image.md#great_tables.GT.fmt_image)
  - Format image paths to generate images in cells.
* [GT.fmt\_flag()](GT.fmt_flag.md#great_tables.GT.fmt_flag)
  - Generate flag icons for countries from their country codes.
* [GT.fmt\_icon()](GT.fmt_icon.md#great_tables.GT.fmt_icon)
  - Use icons within a table's body cells.
* [GT.fmt\_nanoplot()](GT.fmt_nanoplot.md#great_tables.GT.fmt_nanoplot)
  - Format data for nanoplot visualizations.
* [GT.fmt\_passthrough()](GT.fmt_passthrough.md#great_tables.GT.fmt_passthrough)
  - Format values by passing them through, optionally escaping and decorating.
* [GT.fmt\_auto()](GT.fmt_auto.md#great_tables.GT.fmt_auto)
  - Format the values of columns automatically.
* [GT.fmt()](GT.fmt.md#great_tables.GT.fmt)
  - Set a column format with a formatter function.
* [GT.sub\_missing()](GT.sub_missing.md#great_tables.GT.sub_missing)
  - Substitute missing values in the table body.
* [GT.sub\_zero()](GT.sub_zero.md#great_tables.GT.sub_zero)
  - Substitute zero values in the table body.
* [GT.sub\_small\_vals()](GT.sub_small_vals.md#great_tables.GT.sub_small_vals)
  - Substitute small values in the table body.
* [GT.sub\_large\_vals()](GT.sub_large_vals.md#great_tables.GT.sub_large_vals)
  - Substitute large values in the table body.
* [GT.sub\_values()](GT.sub_values.md#great_tables.GT.sub_values)
  - Substitute targeted values in the table body.
* [GT.data\_color()](GT.data_color.md#great_tables.GT.data_color)
  - Perform data cell colorization.
* [col\_numeric()](col_numeric.md#great_tables.col_numeric)
  - Create a color-mapping function for continuous numeric values.
* [col\_bin()](col_bin.md#great_tables.col_bin)
  - Create a color-mapping function for numeric values cut into bins.
* [col\_factor()](col_factor.md#great_tables.col_factor)
  - Create a color-mapping function for categorical values.

:::

## Text transformation

The `text_*()` methods take cell data that are solidified into strings and allow for flexible transformations of those string values. Whereas the `fmt_*()` and `sub_*()` methods are phases 1 and 2 of cell data metamorphoses, the text transformation functions are the final phase, acting on strings generated by formatting and substitution functions with no reference to the source values.

::: {.definition-list}

* [GT.text\_replace()](GT.text_replace.md#great_tables.GT.text_replace)
  - Perform targeted text replacement with a regex pattern.
* [GT.text\_case\_when()](GT.text_case_when.md#great_tables.GT.text_case_when)
  - Perform text replacements using a case-when approach.
* [GT.text\_case\_match()](GT.text_case_match.md#great_tables.GT.text_case_match)
  - Perform text replacements with a switch-like approach.
* [GT.text\_transform()](GT.text_transform.md#great_tables.GT.text_transform)
  - Apply a custom text transformation to cells at specified locations.

:::

## Modifying columns

The `cols_*()` methods allow for modifications that act on entire columns. This includes alignment of the data in columns ([`cols_align()`](GT.cols_align.md#great_tables.GT.cols_align)), hiding columns from view ([`cols_hide()`](GT.cols_hide.md#great_tables.GT.cols_hide)), re-labeling the column labels ([`cols_label()`](GT.cols_label.md#great_tables.GT.cols_label)), and moving columns around (with the `cols_move*()` methods).

::: {.definition-list}

* [GT.cols\_align()](GT.cols_align.md#great_tables.GT.cols_align)
  - Set the alignment of one or more columns.
* [GT.cols\_align\_decimal()](GT.cols_align_decimal.md#great_tables.GT.cols_align_decimal)
  - Align all numeric values in a column along the decimal mark.
* [GT.cols\_width()](GT.cols_width.md#great_tables.GT.cols_width)
  - Set the widths of columns.
* [GT.cols\_label()](GT.cols_label.md#great_tables.GT.cols_label)
  - Relabel one or more columns.
* [GT.cols\_label\_with()](GT.cols_label_with.md#great_tables.GT.cols_label_with)
  - Relabel one or more columns using a function.
* [GT.cols\_label\_rotate()](GT.cols_label_rotate.md#great_tables.GT.cols_label_rotate)
  - Rotate the column label for one or more columns.
* [GT.cols\_move()](GT.cols_move.md#great_tables.GT.cols_move)
  - Move one or more columns.
* [GT.cols\_move\_to\_start()](GT.cols_move_to_start.md#great_tables.GT.cols_move_to_start)
  - Move one or more columns to the start.
* [GT.cols\_move\_to\_end()](GT.cols_move_to_end.md#great_tables.GT.cols_move_to_end)
  - Move one or more columns to the end.
* [GT.cols\_reorder()](GT.cols_reorder.md#great_tables.GT.cols_reorder)
  - Reorder all columns in a specified order.
* [GT.cols\_hide()](GT.cols_hide.md#great_tables.GT.cols_hide)
  - Hide one or more columns.
* [GT.cols\_unhide()](GT.cols_unhide.md#great_tables.GT.cols_unhide)
  - Unhide one or more columns.
* [GT.cols\_merge()](GT.cols_merge.md#great_tables.GT.cols_merge)
  - Merge data from two or more columns into a single column.
* [GT.cols\_merge\_uncert()](GT.cols_merge_uncert.md#great_tables.GT.cols_merge_uncert)
  - Merge columns to a value-with-uncertainty column.
* [GT.cols\_merge\_range()](GT.cols_merge_range.md#great_tables.GT.cols_merge_range)
  - Merge two columns to a value range column.
* [GT.cols\_merge\_n\_pct()](GT.cols_merge_n_pct.md#great_tables.GT.cols_merge_n_pct)
  - Merge two columns to combine counts and percentages.

:::

## Adding rows

The [`summary_rows()`](GT.summary_rows.md#great_tables.GT.summary_rows) function adds rows to summarize data within each row group, while [`grand_summary_rows()`](GT.grand_summary_rows.md#great_tables.GT.grand_summary_rows) summarizes across the entire table.

::: {.definition-list}

* [GT.summary\_rows()](GT.summary_rows.md#great_tables.GT.summary_rows)
  - Add group-wise summary rows to the table.
* [GT.grand\_summary\_rows()](GT.grand_summary_rows.md#great_tables.GT.grand_summary_rows)
  - Add grand summary rows to the table.

:::

## Location Targeting and Styling Classes

Location targeting is a powerful feature of Great Tables. It allows for the precise selection of table locations for styling (using the [tab\_style()](GT.tab_style.md#great_tables.GT.tab_style) method). The styling classes allow for the specification of the styling properties to be applied to the targeted locations.

::: {.definition-list}

* [loc.header](loc.header.md#great_tables.loc.header)
  - Target the table header (title and subtitle).
* [loc.title](loc.title.md#great_tables.loc.title)
  - Target the table title.
* [loc.subtitle](loc.subtitle.md#great_tables.loc.subtitle)
  - Target the table subtitle.
* [loc.stubhead](loc.stubhead.md#great_tables.loc.stubhead)
  - Target the stubhead.
* [loc.column\_header](loc.column_header.md#great_tables.loc.column_header)
  - Target column spanners and column labels.
* [loc.spanner\_labels](loc.spanner_labels.md#great_tables.loc.spanner_labels)
  - Target spanner labels.
* [loc.column\_labels](loc.column_labels.md#great_tables.loc.column_labels)
  - Target column labels.
* [loc.grand\_summary\_stub](loc.grand_summary_stub.md#great_tables.loc.grand_summary_stub)
  - Target the grand summary stub.
* [loc.summary\_stub](loc.summary_stub.md#great_tables.loc.summary_stub)
  - Target the group summary stub.
* [loc.stub](loc.stub.md#great_tables.loc.stub)
  - Target the table stub.
* [loc.row\_groups](loc.row_groups.md#great_tables.loc.row_groups)
  - Target row groups.
* [loc.grand\_summary](loc.grand_summary.md#great_tables.loc.grand_summary)
  - Target the data cells in grand summary rows.
* [loc.summary](loc.summary.md#great_tables.loc.summary)
  - Target the data cells in group summary rows.
* [loc.body](loc.body.md#great_tables.loc.body)
  - Target data cells in the table body.
* [loc.footer](loc.footer.md#great_tables.loc.footer)
  - Target the entire table footer.
* [loc.source\_notes](loc.source_notes.md#great_tables.loc.source_notes)
  - Target the source notes.
* [loc.footnotes](loc.footnotes.md#great_tables.loc.footnotes)
  - Target the footnotes section of the footer.
* [style.fill](style.fill.md#great_tables.style.fill)
  - A style specification for the background fill of targeted cells.
* [style.text](style.text.md#great_tables.style.text)
  - A style specification for cell text.
* [style.borders](style.borders.md#great_tables.style.borders)
  - A style specification for cell borders.
* [style.css](style.css.md#great_tables.style.css)
  - A style specification for custom CSS rules.

:::

## Helper Functions

An assortment of helper functions is available in the Great Tables package. The [md()](md.md#great_tables.md) and [html()](html.md#great_tables.md) helper functions can be used during label creation with the [tab\_header()](GT.tab_header.md#great_tables.GT.tab_header), [tab\_spanner()](GT.tab_spanner.md#great_tables.GT.tab_spanner), [tab\_stubhead()](GT.tab_stubhead.md#great_tables.GT.tab_stubhead), and [tab\_source\_note()](GT.tab_source_note.md#great_tables.GT.tab_source_note) methods.

::: {.definition-list}

* [GT.with\_id()](GT.with_id.md#great_tables.GT.with_id)
  - Set the id for this table.
* [GT.with\_locale()](GT.with_locale.md#great_tables.GT.with_locale)
  - Set the default locale of the table.
* [md()](md.md#great_tables.md)
  - Interpret input text as Markdown-formatted text.
* [html()](html.md#great_tables.md)
  - Interpret input text as HTML-formatted text.
* [from\_column](from_column.md#great_tables.from_column)
  - Specify that a style value should be fetched from a column in the data.
* [stub](stub.md#great_tables.stub)
  - Sentinel for selecting the stub column(s).
* [google\_font()](google_font.md#great_tables.google_font)
  - Specify a font from the *Google Fonts* service.
* [system\_fonts()](system_fonts.md#great_tables.system_fonts)
  - Get a themed font stack that works well across systems.
* [Theme](Theme.md#great_tables.Theme)
  - A set of design tokens and table options that style a table.
* [Theme.from\_brand()](Theme.from_brand.md#great_tables.Theme.from_brand)
  - Build a [Theme](Theme.md#great_tables.Theme) from a brand.yml file.
* [shared\_css()](shared_css.md#great_tables.shared_css)
  - The CSS shared by the tables of a page, for the page to have once.
* [define\_units()](define_units.md#great_tables.define_units)
  - Turn a string of units notation into units for HTML or LaTeX.
* [nanoplot\_options()](nanoplot_options.md#great_tables.nanoplot_options)
  - Helper for setting the options for a nanoplot.
* [px()](px.md#great_tables.px)
  - Helper for providing a CSS length value in pixels.
* [pct()](pct.md#great_tables.pct)
  - Helper for providing a CSS length value as a percentage.
* [random\_id()](random_id.md#great_tables.random_id)
  - Helper for creating a random `id` for an output table.

:::

## Table options

With the `opt_*()` functions, we have an easy way to set commonly-used table options without having to use [tab\_options()](GT.tab_options.md#great_tables.GT.tab_options) directly.

::: {.definition-list}

* [GT.opt\_stylize()](GT.opt_stylize.md#great_tables.GT.opt_stylize)
  - Stylize your table with a colorful look.
* [GT.opt\_theme()](GT.opt_theme.md#great_tables.GT.opt_theme)
  - Apply a theme to the table and choose its color mode.
* [GT.opt\_shared\_css()](GT.opt_shared_css.md#great_tables.GT.opt_shared_css)
  - Leave the CSS that every table has to the page.
* [GT.opt\_footnote\_marks()](GT.opt_footnote_marks.md#great_tables.GT.opt_footnote_marks)
  - Option to modify the set of footnote marks.
* [GT.opt\_footnote\_spec()](GT.opt_footnote_spec.md#great_tables.GT.opt_footnote_spec)
  - Option to modify the formatting of footnote marks.
* [GT.opt\_footnote\_order()](GT.opt_footnote_order.md#great_tables.GT.opt_footnote_order)
  - Option to modify the ordering of footnotes.
* [GT.opt\_row\_striping()](GT.opt_row_striping.md#great_tables.GT.opt_row_striping)
  - Option to add or remove row striping.
* [GT.opt\_align\_table\_header()](GT.opt_align_table_header.md#great_tables.GT.opt_align_table_header)
  - Option to align the table header.
* [GT.opt\_vertical\_padding()](GT.opt_vertical_padding.md#great_tables.GT.opt_vertical_padding)
  - Option to scale the vertical padding of the table.
* [GT.opt\_horizontal\_padding()](GT.opt_horizontal_padding.md#great_tables.GT.opt_horizontal_padding)
  - Option to scale the horizontal padding of the table.
* [GT.opt\_all\_caps()](GT.opt_all_caps.md#great_tables.GT.opt_all_caps)
  - Option to use all caps in select table locations.
* [GT.opt\_table\_outline()](GT.opt_table_outline.md#great_tables.GT.opt_table_outline)
  - Option to wrap an outline around the entire table.
* [GT.opt\_table\_font()](GT.opt_table_font.md#great_tables.GT.opt_table_font)
  - Options to define font choices for the entire table.
* [GT.opt\_css()](GT.opt_css.md#great_tables.GT.opt_css)
  - Option to add custom CSS for the table.

:::

## Interactive tables

An interactive table is one readers can sort, search, filter and page through in the browser. [`opt_interactive()`](GT.opt_interactive.md#great_tables.GT.opt_interactive) makes a [GT](GT.md#great_tables.GT) table browsable, with the options R gt has for that. A [GTI](GTI.md#great_tables.GTI) table is a [GT](GT.md#great_tables.GT) table (all of the methods above can be used to make it) that is an interface readers work with, set up with the `i_*()` methods that only [GTI](GTI.md#great_tables.GTI) tables have. [GTI](GTI.md#great_tables.GTI) is experimental.

::: {.definition-list}

* [GTI](GTI.md#great_tables.GTI)
  - Create an interactive **Great Tables** object.
* [GTI.from\_gt()](GTI.from_gt.md#great_tables.GTI.from_gt)
  - Make an interactive table from a [GT](GT.md#great_tables.GT) table.
* [GT.opt\_interactive()](GT.opt_interactive.md#great_tables.GT.opt_interactive)
  - Option to enable an interactive table.

:::

## Interactive table controls

These [GTI](GTI.md#great_tables.GTI) methods set what readers can do with the table and how it's laid out: sorting, searching, resizing, paging and selecting, how its rows look and scroll, how it fits a narrow screen, the view it starts with and keeps, exporting it, and showing what's in the data.

::: {.definition-list}

* [GTI.i\_sorting()](GTI.i_sorting.md#great_tables.GTI.i_sorting)
  - Let readers sort the table by its columns.
* [GTI.i\_search()](GTI.i_search.md#great_tables.GTI.i_search)
  - Let readers search the table.
* [GTI.i\_resizing()](GTI.i_resizing.md#great_tables.GTI.i_resizing)
  - Let readers resize the table's columns.
* [GTI.i\_pagination()](GTI.i_pagination.md#great_tables.GTI.i_pagination)
  - Split the table's rows into pages.
* [GTI.i\_selection()](GTI.i_selection.md#great_tables.GTI.i_selection)
  - Let readers select the table's rows.
* [GTI.i\_display()](GTI.i_display.md#great_tables.GTI.i_display)
  - Set how the table's rows look, and whether its parts are named.
* [GTI.i\_scroll()](GTI.i_scroll.md#great_tables.GTI.i_scroll)
  - Make the table's body scroll, within a height.
* [GTI.i\_responsive()](GTI.i_responsive.md#great_tables.GTI.i_responsive)
  - Set how the table fits a narrow container.
* [GTI.i\_view()](GTI.i_view.md#great_tables.GTI.i_view)
  - Show the table filtered and sorted, as readers first see it.
* [GTI.i\_view\_state()](GTI.i_view_state.md#great_tables.GTI.i_view_state)
  - Keep the reader's view of the table, for when the page is opened again, and let them undo their changes to it.
* [GTI.i\_export()](GTI.i_export.md#great_tables.GTI.i_export)
  - Let readers export the table's rows.
* [GTI.i\_inspect()](GTI.i_inspect.md#great_tables.GTI.i_inspect)
  - Show readers what's in the data: its rows\' numbers, its columns\' dtypes, its size, and where its values are missing.

:::

## Interactive columns and exploration

The `i_cols_*()` methods set up the table's columns for readers: their filters, their controls, which are pinned and which give way on a narrow screen, and small plots of their values under their labels. Rows can have details that readers open, and tables can be linked, so that the rows selected in one filter another.

::: {.definition-list}

* [GTI.i\_cols\_filter()](GTI.i_cols_filter.md#great_tables.GTI.i_cols_filter)
  - Let readers filter the table by its columns.
* [GTI.i\_cols\_controls()](GTI.i_cols_controls.md#great_tables.GTI.i_cols_controls)
  - Choose which columns readers can sort by, search, resize, hide, move, and group the rows by, which are only for querying, and whose colors follow the rows kept.
* [GTI.i\_cols\_pin()](GTI.i_cols_pin.md#great_tables.GTI.i_cols_pin)
  - Pin columns to a side of the table, so they stay in view as it scrolls sideways.
* [GTI.i\_cols\_priority()](GTI.i_cols_priority.md#great_tables.GTI.i_cols_priority)
  - Give columns a priority, for when the table drops columns to fit its container.
* [GTI.i\_cols\_profile()](GTI.i_cols_profile.md#great_tables.GTI.i_cols_profile)
  - Show how the columns\' values are spread, in a small plot under their labels.
* [GTI.i\_row\_details()](GTI.i_row_details.md#great_tables.GTI.i_row_details)
  - Let readers show more about each row, under it.
* [GTI.i\_link()](GTI.i_link.md#great_tables.GTI.i_link)
  - Link the table to others on the page, so that the rows selected in one filter the others.

:::

## Interactive tables in Python and apps

An interactive table's view (its search, filters and sort) and selection can be read and set from Python: in a notebook, with the table as a widget; in marimo, as a UI element; and in Shiny, Streamlit, Panel and Solara apps. A table with many rows can keep them in Python and send the browser a page at a time. Pages an app makes itself (with Flask, Django or FastHTML) can show the tables, with their runtime once.

::: {.definition-list}

* [GTI.i\_as\_widget()](GTI.i_as_widget.md#great_tables.GTI.i_as_widget)
  - Show the table as a widget, whose view and selection can be read and set from Python.
* [GTI.i\_scale()](GTI.i_scale.md#great_tables.GTI.i_scale)
  - Set where the rows of the table are searched, filtered and sorted (shown as a widget or in a Shiny app), and where a large table's rows are kept (written as a page).
* [shiny.render\_gt()](shiny.render_gt.md#great_tables.shiny.render_gt)
  - Render a great\_tables table.
* [shiny.output\_gt()](shiny.output_gt.md#great_tables.shiny.output_gt)
  - Output UI for a great\_tables table.
* [shiny.update\_gti()](shiny.update_gti.md#great_tables.shiny.update_gti)
  - Change an interactive table's view or selection, from a Shiny app's server.
* [streamlit.st\_gti()](streamlit.st_gti.md#great_tables.streamlit.st_gti)
  - Show an interactive table in a Streamlit app, and get its state.
* [streamlit.update\_gti()](streamlit.update_gti.md#great_tables.streamlit.update_gti)
  - Change an interactive table's view or selection, from a Streamlit app.
* [streamlit.GTIState](streamlit.GTIState.md#great_tables.streamlit.GTIState)
  - An interactive table's state in a Streamlit app, as [st\_gti()](streamlit.st_gti.md#great_tables.streamlit.st_gti) gives it.
* [panel.GTIPane](panel.GTIPane.md#great_tables.panel.GTIPane)
  - An interactive table in a Panel app or notebook, whose view and selection are parameters.
* [solara.GTITable()](solara.GTITable.md#great_tables.solara.GTITable)
  - An interactive table in a Solara app, whose view and selection are the app's to read and set.
* [web.runtime\_tags()](web.runtime_tags.md#great_tables.web.runtime_tags)
  - The tags that give a page the runtime its interactive tables need.
* [web.write\_runtime()](web.write_runtime.md#great_tables.web.write_runtime)
  - Write the runtime's files, for an app to serve.

:::

## Export

There may come a day when you need to export a table to some specific format. A great method for that is [gtsave()](GT.gtsave.md#great_tables.GT.gtsave), which allows us to save the table as an image file, a PDF, or (with gridwell) a format such as Word or Excel. To get the image as bytes instead of a file, use [as\_image()](GT.as_image.md#great_tables.GT.as_image), which gives it with its alternative text (from [describe()](GT.describe.md#great_tables.GT.describe), which describes the table in words). You can also get the table code as an HTML fragment with the `*_raw_html()` methods, as LaTeX with [as\_latex()](GT.as_latex.md#great_tables.GT.as_latex), as Markdown with [as\_markdown()](GT.as_markdown.md#great_tables.GT.as_markdown) (which [GT.from\_markdown()](GT.from_markdown.md#great_tables.GT.from_markdown) can read back as the same table), as text for a terminal with [as\_text()](GT.as_text.md#great_tables.GT.as_text), and as gridwell's JSON description of the table with [as\_gridwell()](GT.as_gridwell.md#great_tables.GT.as_gridwell).

::: {.definition-list}

* [GT.gtsave()](GT.gtsave.md#great_tables.GT.gtsave)
  - Save a GT table to a file (PNG, JPEG, WebP, AVIF, PDF, SVG, Word, Excel, PowerPoint, RTF, or Typst).
* [GT.as\_image()](GT.as_image.md#great_tables.GT.as_image)
  - Get a GT table as an image or PDF, in memory.
* [TableImage](TableImage.md#great_tables.TableImage)
  - An image or PDF of a table, with its alternative text.
* [GT.describe()](GT.describe.md#great_tables.GT.describe)
  - Describe a table in a few plain sentences.
* [GT.show()](GT.show.md#great_tables.GT.show)
  - Display the table in a notebook, a web browser, or as text.
* [GT.as\_raw\_html()](GT.as_raw_html.md#great_tables.GT.as_raw_html)
  - Get the HTML content of a GT object.
* [GT.write\_raw\_html()](GT.write_raw_html.md#great_tables.GT.write_raw_html)
  - Write the table to an HTML file.
* [GT.as\_latex()](GT.as_latex.md#great_tables.GT.as_latex)
  - Output a GT object as LaTeX
* [GT.as\_markdown()](GT.as_markdown.md#great_tables.GT.as_markdown)
  - Output a table as Markdown.
* [GT.as\_text()](GT.as_text.md#great_tables.GT.as_text)
  - Output a table as text, for a terminal.
* [GT.as\_gridwell()](GT.as_gridwell.md#great_tables.GT.as_gridwell)
  - Output a GT object as gridwell IR.

:::

## Pipeline

Sometimes, you might want to programmatically manipulate the table while still benefiting from the chained API that **Great Tables** offers. [pipe()](GT.pipe.md#great_tables.GT.pipe) is designed to tackle this issue, and [register\_gt\_namespace()](register_gt_namespace.md#great_tables.register_gt_namespace) gathers add-on methods under a name on every table.

::: {.definition-list}

* [GT.pipe()](GT.pipe.md#great_tables.GT.pipe)
  - Provide a structured way to chain a function for a GT object.
* [register\_gt\_namespace()](register_gt_namespace.md#great_tables.register_gt_namespace)
  - Register a class of add-on methods as a namespace on [GT](GT.md#great_tables.GT) tables.

:::

## Table Specs

A spec describes a table in JSON: its data, the arguments for [GT()](GT.md#great_tables.GT), and the GT methods to call. Every table records the methods called on it, so [GT.to\_spec()](GT.to_spec.md#great_tables.GT.to_spec) can write any table as a spec, [GT.from\_spec()](GT.from_spec.md#great_tables.GT.from_spec) makes the table back, and [spec\_to\_python()](spec_to_python.md#great_tables.spec_to_python) writes the Python code that makes it. Specs suit tables written by a model or kept in a file, since a spec that can't be followed says which part of it is wrong. [spec\_schema()](spec_schema.md#great_tables.spec_schema) gives the JSON Schema that a spec follows, for a tool that writes specs or checks them. [chatlas.table\_tool()](chatlas.table_tool.md#great_tables.chatlas.table_tool) is such a tool, for a chat app that uses chatlas.

::: {.definition-list}

* [GT.to\_spec()](GT.to_spec.md#great_tables.GT.to_spec)
  - Write the table as a spec.
* [spec\_to\_python()](spec_to_python.md#great_tables.spec_to_python)
  - Write a spec as the Python code that makes its table.
* [spec\_schema()](spec_schema.md#great_tables.spec_schema)
  - The JSON Schema of a spec.
* [chatlas.table\_tool()](chatlas.table_tool.md#great_tables.chatlas.table_tool)
  - A chatlas tool that makes a table from a spec.

:::

## Value Formatting Functions

If you have single values (or lists of them) in need of formatting, we have a set of `vals.fmt_*()` functions that have been adapted from the corresponding `fmt_*()` methods.

::: {.definition-list}

* [vals.fmt\_number()](vals.fmt_number.md#great_tables.vals.fmt_number)
  - Format numeric values.
* [vals.fmt\_integer()](vals.fmt_integer.md#great_tables.vals.fmt_integer)
  - Format values as integers.
* [vals.fmt\_scientific()](vals.fmt_scientific.md#great_tables.vals.fmt_scientific)
  - Format values to scientific notation.
* [vals.fmt\_engineering()](vals.fmt_engineering.md#great_tables.vals.fmt_engineering)
  - Format values to engineering notation.
* [vals.fmt\_number\_si()](vals.fmt_number_si.md#great_tables.vals.fmt_number_si)
  - Format values with SI (metric) prefixes.
* [vals.fmt\_percent()](vals.fmt_percent.md#great_tables.vals.fmt_percent)
  - Format values as a percentage.
* [vals.fmt\_partsper()](vals.fmt_partsper.md#great_tables.vals.fmt_partsper)
  - Format values as parts-per quantities.
* [vals.fmt\_currency()](vals.fmt_currency.md#great_tables.vals.fmt_currency)
  - Format values as currencies.
* [vals.fmt\_roman()](vals.fmt_roman.md#great_tables.vals.fmt_roman)
  - Format values as Roman numerals.
* [vals.fmt\_fraction()](vals.fmt_fraction.md#great_tables.vals.fmt_fraction)
  - Format values as mixed fractions.
* [vals.fmt\_chem()](vals.fmt_chem.md#great_tables.vals.fmt_chem)
  - Format chemical formulas.
* [vals.fmt\_index()](vals.fmt_index.md#great_tables.vals.fmt_index)
  - Format values as index characters.
* [vals.fmt\_url()](vals.fmt_url.md#great_tables.vals.fmt_url)
  - Format values as URL links.
* [vals.fmt\_email()](vals.fmt_email.md#great_tables.vals.fmt_email)
  - Format values as email links.
* [vals.fmt\_bytes()](vals.fmt_bytes.md#great_tables.vals.fmt_bytes)
  - Format values as bytes.
* [vals.fmt\_duration()](vals.fmt_duration.md#great_tables.vals.fmt_duration)
  - Format values as time duration strings.
* [vals.fmt\_date()](vals.fmt_date.md#great_tables.vals.fmt_date)
  - Format values as dates.
* [vals.fmt\_time()](vals.fmt_time.md#great_tables.vals.fmt_time)
  - Format values as times.
* [vals.fmt\_datetime()](vals.fmt_datetime.md#great_tables.vals.fmt_datetime)
  - Format values as datetimes.
* [vals.fmt\_markdown()](vals.fmt_markdown.md#great_tables.vals.fmt_markdown)
  - Format Markdown text.
* [vals.fmt\_image()](vals.fmt_image.md#great_tables.vals.fmt_image)
  - Format image paths to generate images in cells.

:::

## Information Tables

The `info.*()` functions make tables of the values that some arguments take: the currency codes for `fmt_currency()`, the locales for the `locale=` argument of the formatting methods, and the flags (with their country codes) for [fmt\_flag()](GT.fmt_flag.md#great_tables.GT.fmt_flag). Each one returns a GT table.

::: {.definition-list}

* [info.currencies()](info.currencies.md#great_tables.info.currencies)
  - View a table of the currencies that can be used in `fmt_currency()`.
* [info.locales()](info.locales.md#great_tables.info.locales)
  - View a table of the locales that can be used in formatting.
* [info.flags()](info.flags.md#great_tables.info.flags)
  - View a table of the flags that can be used in [fmt\_flag()](GT.fmt_flag.md#great_tables.GT.fmt_flag).

:::

## Types

The `great_tables.types` module has the types that the methods\' signatures use, for annotating a function that wraps a method, or a package that extends Great Tables. A `Literal` type (like [DateStyle](types.DateStyle.md#great_tables.types.DateStyle)) can gain values in a minor release, as its method gains options.

::: {.definition-list}

* [types.DateStyle](types.DateStyle.md#great_tables.types.DateStyle)
  - A date style.
* [types.TimeStyle](types.TimeStyle.md#great_tables.types.TimeStyle)
  - A time style.
* [types.DurationStyle](types.DurationStyle.md#great_tables.types.DurationStyle)
  - A duration style.
* [types.NumberSystem](types.NumberSystem.md#great_tables.types.NumberSystem)
  - A numbering system for grouping digits.
* [types.PlotType](types.PlotType.md#great_tables.types.PlotType)
  - A kind of nanoplot.
* [types.MissingVals](types.MissingVals.md#great_tables.types.MissingVals)
  - How a nanoplot shows missing values.
* [types.ContrastAlgo](types.ContrastAlgo.md#great_tables.types.ContrastAlgo)
  - A color-contrast algorithm.
* [types.PlacementOptions](types.PlacementOptions.md#great_tables.types.PlacementOptions)
  - Where a footnote mark goes in a cell.
* [types.FontStackName](types.FontStackName.md#great_tables.types.FontStackName)
  - A font stack's name.
* [types.ThemeMode](types.ThemeMode.md#great_tables.types.ThemeMode)
  - A color mode, for the `mode=` argument of [`opt_theme()`](GT.opt_theme.md#great_tables.GT.opt_theme).
* [types.SelectExpr](types.SelectExpr.md#great_tables.types.SelectExpr)
  - A column selection, as the `columns=` arguments take.
* [types.RowSelectExpr](types.RowSelectExpr.md#great_tables.types.RowSelectExpr)
  - A row selection, as the `rows=` arguments take.
* [types.ScaleBy](types.ScaleBy.md#great_tables.types.ScaleBy)
  - A factor to multiply numbers by: a `float`, an integer (also a NumPy one) or a `Decimal`.
* [types.FormatFn](types.FormatFn.md#great_tables.types.FormatFn)
  - A formatting function, which takes a value and returns its text.
* [types.SummaryFormatFn](types.SummaryFormatFn.md#great_tables.types.SummaryFormatFn)
  - A function that formats summary values: it takes a list of values and returns their texts, as the `vals.fmt_*()` functions do.
* [types.CellStyle](types.CellStyle.md#great_tables.types.CellStyle)
  - A style specification.
* [types.Loc](types.Loc.md#great_tables.types.Loc)
  - A location.

:::

## Built-in Datasets

The Great Tables package is equipped with 16 datasets that come in all shapes and sizes. Many examples throughout the help docs use these datasets to quickly demonstrate the features of the package. The [load\_dataset()](load_dataset.md#great_tables.load_dataset) function provides a convenient way to load any dataset as either a Pandas or Polars DataFrame.

::: {.definition-list}

* [load\_dataset()](load_dataset.md#great_tables.load_dataset)
  - Load a dataset from the library as a specified table type.
* [data.countrypops](data.countrypops.md#great_tables.data.countrypops)
  - Yearly populations of countries from 1960 to 2025.
* [data.sza](data.sza.md#great_tables.data.sza)
  - Twice hourly solar zenith angles by month & latitude.
* [data.gtcars](data.gtcars.md#great_tables.data.gtcars)
  - Deluxe automobiles from the 2014-2017 period.
* [data.sp500](data.sp500.md#great_tables.data.sp500)
  - Daily S&P 500 Index data from 1950 to 2025.
* [data.pizzaplace](data.pizzaplace.md#great_tables.data.pizzaplace)
  - A year of pizza sales from a pizza place.
* [data.exibble](data.exibble.md#great_tables.data.exibble)
  - A toy example table for testing with great\_tables: exibble.
* [data.towny](data.towny.md#great_tables.data.towny)
  - Populations of all municipalities in Ontario from 1996 to 2021.
* [data.peeps](data.peeps.md#great_tables.data.peeps)
  - A table of personal information for people all over the world.
* [data.films](data.films.md#great_tables.data.films)
  - Feature films in competition at the Cannes Film Festival.
* [data.metro](data.metro.md#great_tables.data.metro)
  - The stations of the Paris Metro.
* [data.gibraltar](data.gibraltar.md#great_tables.data.gibraltar)
  - Weather conditions in Gibraltar, May 2023.
* [data.constants](data.constants.md#great_tables.data.constants)
  - The fundamental physical constants.
* [data.illness](data.illness.md#great_tables.data.illness)
  - Lab tests for one suffering from an illness.
* [data.reactions](data.reactions.md#great_tables.data.reactions)
  - Reaction rates for gas-phase atmospheric reactions of organic compounds.
* [data.photolysis](data.photolysis.md#great_tables.data.photolysis)
  - Data on photolysis rates for gas-phase organic compounds.
* [data.nuclides](data.nuclides.md#great_tables.data.nuclides)
  - Nuclide data.

:::
