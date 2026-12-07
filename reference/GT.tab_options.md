# GT.tab_options()

Modify the table output options.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_options.py#L26-L729)

``` python
GT.tab_options(
    container_width=None,
    container_height=None,
    container_padding_x=None,
    container_padding_y=None,
    container_overflow_x=None,
    container_overflow_y=None,
    table_width=None,
    table_layout=None,
    table_margin_left=None,
    table_margin_right=None,
    table_background_color=None,
    table_additional_css=None,
    table_font_names=None,
    table_font_size=None,
    table_font_weight=None,
    table_font_style=None,
    table_font_color=None,
    table_font_color_light=None,
    table_border_top_style=None,
    table_border_top_width=None,
    table_border_top_color=None,
    table_border_bottom_style=None,
    table_border_bottom_width=None,
    table_border_bottom_color=None,
    table_border_left_style=None,
    table_border_left_width=None,
    table_border_left_color=None,
    table_border_right_style=None,
    table_border_right_width=None,
    table_border_right_color=None,
    heading_background_color=None,
    heading_align=None,
    heading_title_font_size=None,
    heading_title_font_weight=None,
    heading_subtitle_font_size=None,
    heading_subtitle_font_weight=None,
    heading_padding=None,
    heading_padding_horizontal=None,
    heading_border_bottom_style=None,
    heading_border_bottom_width=None,
    heading_border_bottom_color=None,
    heading_border_lr_style=None,
    heading_border_lr_width=None,
    heading_border_lr_color=None,
    column_labels_background_color=None,
    column_labels_font_size=None,
    column_labels_font_weight=None,
    column_labels_text_transform=None,
    column_labels_padding=None,
    column_labels_padding_horizontal=None,
    column_labels_vlines_style=None,
    column_labels_vlines_width=None,
    column_labels_vlines_color=None,
    column_labels_border_top_style=None,
    column_labels_border_top_width=None,
    column_labels_border_top_color=None,
    column_labels_border_bottom_style=None,
    column_labels_border_bottom_width=None,
    column_labels_border_bottom_color=None,
    column_labels_border_lr_style=None,
    column_labels_border_lr_width=None,
    column_labels_border_lr_color=None,
    column_labels_hidden=None,
    row_group_background_color=None,
    row_group_font_size=None,
    row_group_font_weight=None,
    row_group_text_transform=None,
    row_group_padding=None,
    row_group_padding_horizontal=None,
    row_group_border_top_style=None,
    row_group_border_top_width=None,
    row_group_border_top_color=None,
    row_group_border_bottom_style=None,
    row_group_border_bottom_width=None,
    row_group_border_bottom_color=None,
    row_group_border_left_style=None,
    row_group_border_left_width=None,
    row_group_border_left_color=None,
    row_group_border_right_style=None,
    row_group_border_right_width=None,
    row_group_border_right_color=None,
    row_group_as_column=None,
    table_body_hlines_style=None,
    table_body_hlines_width=None,
    table_body_hlines_color=None,
    table_body_vlines_style=None,
    table_body_vlines_width=None,
    table_body_vlines_color=None,
    table_body_border_top_style=None,
    table_body_border_top_width=None,
    table_body_border_top_color=None,
    table_body_border_bottom_style=None,
    table_body_border_bottom_width=None,
    table_body_border_bottom_color=None,
    stub_background_color=None,
    stub_font_size=None,
    stub_font_weight=None,
    stub_text_transform=None,
    stub_border_style=None,
    stub_border_width=None,
    stub_border_color=None,
    stub_indent_length=None,
    stub_row_group_font_size=None,
    stub_row_group_font_weight=None,
    stub_row_group_text_transform=None,
    stub_row_group_border_style=None,
    stub_row_group_border_width=None,
    stub_row_group_border_color=None,
    data_row_padding=None,
    data_row_padding_horizontal=None,
    summary_row_background_color=None,
    summary_row_text_transform=None,
    summary_row_padding=None,
    summary_row_padding_horizontal=None,
    summary_row_border_style=None,
    summary_row_border_width=None,
    summary_row_border_color=None,
    grand_summary_row_background_color=None,
    grand_summary_row_text_transform=None,
    grand_summary_row_padding=None,
    grand_summary_row_padding_horizontal=None,
    grand_summary_row_border_style=None,
    grand_summary_row_border_width=None,
    grand_summary_row_border_color=None,
    footnotes_marks=None,
    footnotes_spec_ref=None,
    footnotes_spec_ftr=None,
    footnotes_order=None,
    source_notes_background_color=None,
    source_notes_font_size=None,
    source_notes_padding=None,
    source_notes_padding_horizontal=None,
    source_notes_border_bottom_style=None,
    source_notes_border_bottom_width=None,
    source_notes_border_bottom_color=None,
    source_notes_border_lr_style=None,
    source_notes_border_lr_width=None,
    source_notes_border_lr_color=None,
    source_notes_multiline=None,
    source_notes_sep=None,
    row_striping_background_color=None,
    row_striping_include_stub=None,
    row_striping_include_table_body=None,
    quarto_disable_processing=None,
    ihtml_active=None,
    ihtml_use_pagination=None,
    ihtml_use_pagination_info=None,
    ihtml_use_sorting=None,
    ihtml_use_search=None,
    ihtml_use_filters=None,
    ihtml_use_resizers=None,
    ihtml_use_highlight=None,
    ihtml_use_compact_mode=None,
    ihtml_use_text_wrapping=None,
    ihtml_use_page_size_select=None,
    ihtml_page_size_default=None,
    ihtml_page_size_values=None,
    ihtml_pagination_type=None,
    ihtml_height=None,
    ihtml_selection_mode=None,
)
```

A table's look is made of many small settings: the width of the table, its fonts and font sizes, the color and thickness of each border, the padding around every kind of row. The [tab_options()](../reference/GT.tab_options.md#great_tables.GT.tab_options) method changes any of them, for a whole part of the table at once, such as all of the column labels, the heading, or the lines between body rows. To style particular cells instead, use [`tab_style()`](../reference/GT.tab_style.md#great_tables.GT.tab_style).

Each option is named for the part of the table it belongs to, then what it changes: `heading_title_font_size` is the font size of the title in the heading, and `table_body_hlines_color` is the color of the lines between body rows. Every argument is `None` by default, which leaves the option as it is, so each call changes only the options it's given and keeps those set before (the defaults listed below are the values a new table starts with). Lengths can be any CSS length, like `"3px"`, `"1em"` or `"100%"`, and a number means pixels (`table_width=500` gives `"500px"`). A value of the wrong type, like a string for an option that takes `True` or `False`, raises a `TypeError`.

Options apply to HTML output, and LaTeX output from [`as_latex()`](../reference/GT.as_latex.md#great_tables.GT.as_latex) uses only `table_width`, `table_font_size`, `stub_indent_length` and `row_group_as_column`. An option set here takes precedence over the same option from a theme set with [`opt_theme()`](../reference/GT.opt_theme.md#great_tables.GT.opt_theme), whichever is called first.

Many of these options have shortcuts in the `opt_*()` methods (e.g., [`opt_footnote_marks()`](../reference/GT.opt_footnote_marks.md#great_tables.GT.opt_footnote_marks), [`opt_row_striping()`](../reference/GT.opt_row_striping.md#great_tables.GT.opt_row_striping) or [`opt_interactive()`](../reference/GT.opt_interactive.md#great_tables.GT.opt_interactive)), and a set of them can be kept as a reusable [`Theme`](../reference/Theme.md#great_tables.Theme). The User Guide has more on this in [Table Options](../user-guide/table-options.md).

## Parameters

`container_width: str | None = None`  
The width of the table's container. Can be specified as a string with units of pixels or as a percentage. If provided as a numeric value, it is assumed that the value is given in units of pixels. The default is `"auto"`.

`container_height: str | None = None`  
The height of the table's container. Same rules apply as for `container_width`.

`container_padding_x: str | None = None`  
The horizontal padding of the table's container. Can be specified as a string with units of pixels or as a percentage. If provided as a numeric value, it is assumed that the value is given in units of pixels.

`container_padding_y: str | None = None`  
The vertical padding of the table's container. Same rules apply as for `container_padding_x`.

`container_overflow_x: str | None = None`  
How the container handles table content that overflows it in the horizontal direction, as a value of the CSS `overflow-x` property. The default, `"auto"`, enables horizontal scrolling when the table is wider than the container (see `container_width`). With `"hidden"`, the table may be clipped instead; `"scroll"` and `"visible"` are other options.

`container_overflow_y: str | None = None`  
How the container handles table content that overflows it in the vertical direction, as a value of the CSS `overflow-y` property. Same rules apply as for `container_overflow_x`; the dependency here is that of the container's height (`container_height`).

`table_width: str | None = None`  
The width of the table. Can be specified as a string with units of pixels or as a percentage. If provided as a numeric value, it is assumed that the value is given in units of pixels.

`table_layout: str | None = None`  
The value for the `table-layout` CSS style in the HTML output context. By default, this is `"fixed"` but another valid option is `"auto"`.

`table_margin_left: str | None = None`  
The size of the margins on the left of the table within the container. Can be specified as a string with units of pixels or as a percentage. If provided as a numeric value, it is assumed that the value is given in units of pixels. The default is `"auto"`, which (with `table_margin_right="auto"`) centers the table; `table_margin_left="0px"` aligns it to the left.

`table_margin_right: str | None = None`  
The size of the margins on the right of the table within the container. Same rules apply as for `table_margin_left`.

`table_background_color: str | None = None`  
The background color for the table. A color name or a hexadecimal color code should be provided.

`table_additional_css: str | list[str] | None = None`  
Additional CSS that can be added to the table. This can be used to add any custom CSS that is not covered by the other options.

`table_font_names: str | list[str] | None = None`  
The names of the fonts used for the table. This should be provided as a list of font names. If the first font isn't available, then the next font is tried (and so on).

`table_font_size: str | None = None`  
The font size for the table. Can be specified as a string with units of pixels or as a percentage. If provided as a numeric value, it is assumed that the value is given in units of pixels.

`table_font_weight: str | float | None = None`  
The font weight of the table. Can be a text-based keyword such as `"normal"`, `"bold"`, `"lighter"`, `"bolder"`, or, a numeric value between `1` and `1000`, inclusive. Note that only variable fonts may support the numeric mapping of weight.

`table_font_style: str | None = None`  
The font style for the table. Can be one of either `"normal"`, `"italic"`, or `"oblique"`.

`table_font_color: str | None = None`  
The text color used throughout the table. A color name or a hexadecimal color code should be provided.

`table_font_color_light: str | None = None`  
The text color used throughout the table when the background color is dark. A color name or a hexadecimal color code should be provided.

`table_border_top_style: str | None = None`  
The style of the table's absolute top border. Can be one of either `"solid"`, `"dotted"`, `"dashed"`, `"double"`, `"groove"`, `"ridge"`, `"inset"`, or `"outset"`.

`table_border_top_width: str | None = None`  
The width of the table's absolute top border. Can be specified as a string with units of pixels or as a percentage. If provided as a numeric value, it is assumed that the value is given in units of pixels.

`table_border_top_color: str | None = None`  
The color of the table's absolute top border. A color name or a hexadecimal color code should be provided.

`table_border_bottom_style: str | None = None`  
The style of the table's absolute bottom border.

`table_border_bottom_width: str | None = None`  
The width of the table's absolute bottom border.

`table_border_bottom_color: str | None = None`  
The color of the table's absolute bottom border.

`table_border_left_style: str | None = None`  
The style of the table's absolute left border.

`table_border_left_width: str | None = None`  
The width of the table's absolute left border.

`table_border_left_color: str | None = None`  
The color of the table's absolute left border.

`table_border_right_style: str | None = None`  
The style of the table's absolute right border.

`table_border_right_width: str | None = None`  
The width of the table's absolute right border.

`table_border_right_color: str | None = None`  
The color of the table's absolute right border.

`heading_background_color: str | None = None`  
The background color for the heading. A color name or a hexadecimal color code should be provided.

`heading_align: str | None = None`  
Controls the horizontal alignment of the heading title and subtitle. We can either use `"center"`, `"left"`, or `"right"`.

`heading_title_font_size: str | None = None`  
The font size for the heading title element.

`heading_title_font_weight: str | float | None = None`  
The font weight of the heading title.

`heading_subtitle_font_size: str | None = None`  
The font size for the heading subtitle element.

`heading_subtitle_font_weight: str | float | None = None`  
The font weight of the heading subtitle.

`heading_padding: str | None = None`  
The amount of vertical padding to incorporate in the `heading` (title and subtitle). Can be specified as a string with units of pixels or as a percentage. If provided as a numeric value, it is assumed that the value is given in units of pixels.

`heading_padding_horizontal: str | None = None`  
The amount of horizontal padding to incorporate in the `heading` (title and subtitle). Can be specified as a string with units of pixels or as a percentage. If provided as a numeric value, it is assumed that the value is given in units of pixels.

`heading_border_bottom_style: str | None = None`  
The style of the header's bottom border.

`heading_border_bottom_width: str | None = None`  
The width of the header's bottom border. If the `width` of this border is larger, then it will be the visible border.

`heading_border_bottom_color: str | None = None`  
The color of the header's bottom border.

`heading_border_lr_style: str | None = None`  
The style of the left and right borders of the `heading` location.

`heading_border_lr_width: str | None = None`  
The width of the left and right borders of the `heading` location. If the `width` of this border is larger, then it will be the visible border.

`heading_border_lr_color: str | None = None`  
The color of the left and right borders of the `heading` location.

`column_labels_background_color: str | None = None`  
The background color for the column labels. A color name or a hexadecimal color code should be provided.

`column_labels_font_size: str | None = None`  
The font size to use for all column labels.

`column_labels_font_weight: str | float | None = None`  
The font weight of the table's column labels.

`column_labels_text_transform: str | None = None`  
The text transformation for the column labels. Either of the `"uppercase"`, `"lowercase"`, or `"capitalize"` keywords can be used.

`column_labels_padding: str | None = None`  
The amount of vertical padding to incorporate in the [column_labels](../reference/loc.column_labels.md#great_tables.loc.column_labels) (this includes the column spanners).

`column_labels_padding_horizontal: str | None = None`  
The amount of horizontal padding to incorporate in the [column_labels](../reference/loc.column_labels.md#great_tables.loc.column_labels) (this includes the column spanners).

`column_labels_vlines_style: str | None = None`  
The style of all vertical lines ('vlines') of the [column_labels](../reference/loc.column_labels.md#great_tables.loc.column_labels).

`column_labels_vlines_width: str | None = None`  
The width of all vertical lines ('vlines') of the [column_labels](../reference/loc.column_labels.md#great_tables.loc.column_labels).

`column_labels_vlines_color: str | None = None`  
The color of all vertical lines ('vlines') of the [column_labels](../reference/loc.column_labels.md#great_tables.loc.column_labels).

`column_labels_border_top_style: str | None = None`  
The style of the top border of the [column_labels](../reference/loc.column_labels.md#great_tables.loc.column_labels) location.

`column_labels_border_top_width: str | None = None`  
The width of the top border of the [column_labels](../reference/loc.column_labels.md#great_tables.loc.column_labels) location. If the `width` of this border is larger, then it will be the visible border.

`column_labels_border_top_color: str | None = None`  
The color of the top border of the [column_labels](../reference/loc.column_labels.md#great_tables.loc.column_labels) location.

`column_labels_border_bottom_style: str | None = None`  
The style of the bottom border of the [column_labels](../reference/loc.column_labels.md#great_tables.loc.column_labels) location.

`column_labels_border_bottom_width: str | None = None`  
The width of the bottom border of the [column_labels](../reference/loc.column_labels.md#great_tables.loc.column_labels) location. If the `width` of this border is larger, then it will be the visible border.

`column_labels_border_bottom_color: str | None = None`  
The color of the bottom border of the [column_labels](../reference/loc.column_labels.md#great_tables.loc.column_labels) location.

`column_labels_border_lr_style: str | None = None`  
The style of the left and right borders of the [column_labels](../reference/loc.column_labels.md#great_tables.loc.column_labels) location.

`column_labels_border_lr_width: str | None = None`  
The width of the left and right borders of the [column_labels](../reference/loc.column_labels.md#great_tables.loc.column_labels) location. If the `width` of this border is larger, then it will be the visible border.

`column_labels_border_lr_color: str | None = None`  
The color of the left and right borders of the [column_labels](../reference/loc.column_labels.md#great_tables.loc.column_labels) location.

`column_labels_hidden: bool | None = None`  
An option to hide the column labels. If providing `True` then the entire [column_labels](../reference/loc.column_labels.md#great_tables.loc.column_labels) location won't be seen and the table header (if present) will collapse downward.

`row_group_background_color: str | None = None`  
The background color for the row group labels. A color name or a hexadecimal color code should be provided.

`row_group_font_size: str | None = None`  
The font size to use for all row group labels.

`row_group_font_weight: str | float | None = None`  
The font weight for all row group labels present in the table.

`row_group_text_transform: str | None = None`  
The text transformation for the row group labels. Either of the `"uppercase"`, `"lowercase"`, or `"capitalize"` keywords can be used.

`row_group_padding: str | None = None`  
The amount of vertical padding to incorporate in the row group labels.

`row_group_padding_horizontal: str | None = None`  
The amount of horizontal padding to incorporate in the row group labels.

`row_group_border_top_style: str | None = None`  
The style of the top border of the `row_group` location.

`row_group_border_top_width: str | None = None`  
The width of the top border of the `row_group` location. If the `width` of this border is larger, then it will be the visible border.

`row_group_border_top_color: str | None = None`  
The color of the top border of the `row_group` location.

`row_group_border_bottom_style: str | None = None`  
The style of the bottom border of the `row_group` location.

`row_group_border_bottom_width: str | None = None`  
The width of the bottom border of the `row_group` location. If the `width` of this border is larger, then it will be the visible border.

`row_group_border_bottom_color: str | None = None`  
The color of the bottom border of the `row_group` location.

`row_group_border_left_style: str | None = None`  
The style of the left border of the `row_group` location.

`row_group_border_left_width: str | None = None`  
The width of the left border of the `row_group` location. If the `width` of this border is larger, then it will be the visible border.

`row_group_border_left_color: str | None = None`  
The color of the left border of the `row_group` location.

`row_group_border_right_style: str | None = None`  
The style of the right border of the `row_group` location.

`row_group_border_right_width: str | None = None`  
The width of the right border of the `row_group` location. If the `width` of this border is larger, then it will be the visible border.

`row_group_border_right_color: str | None = None`  
The color of the right border of the `row_group` location.

`row_group_as_column: bool | None = None`  
An option to render the row group labels as a column. If `True`, then the row group labels will be rendered as a column to the left of the table body. If `False`, then the row group labels will be rendered as a separate row above the grouping of rows.

`table_body_hlines_style: str | None = None`  
The style of all horizontal lines ('hlines') in the `table_body`.

`table_body_hlines_width: str | None = None`  
The width of all horizontal lines ('hlines') in the `table_body`.

`table_body_hlines_color: str | None = None`  
The color of all horizontal lines ('hlines') in the `table_body`.

`table_body_vlines_style: str | None = None`  
The style of all vertical lines ('vlines') in the `table_body`.

`table_body_vlines_width: str | None = None`  
The width of all vertical lines ('vlines') in the `table_body`.

`table_body_vlines_color: str | None = None`  
The color of all vertical lines ('vlines') in the `table_body`.

`table_body_border_top_style: str | None = None`  
The style of the top border of the `table_body` location.

`table_body_border_top_width: str | None = None`  
The width of the top border of the `table_body` location. If the `width` of this border is larger, then it will be the visible border.

`table_body_border_top_color: str | None = None`  
The color of the top border of the `table_body` location.

`table_body_border_bottom_style: str | None = None`  
The style of the bottom border of the `table_body` location.

`table_body_border_bottom_width: str | None = None`  
The width of the bottom border of the `table_body` location. If the `width` of this border is larger, then it will be the visible border.

`table_body_border_bottom_color: str | None = None`  
The color of the bottom border of the `table_body` location.

`stub_background_color: str | None = None`  
The background color for the stub. A color name or a hexadecimal color code should be provided.

`stub_font_size: str | None = None`  
The font size to use for all row labels present in the table stub.

`stub_font_weight: str | float | None = None`  
The font weight for all row labels present in the table stub.

`stub_text_transform: str | None = None`  
The text transformation for the row labels present in the table stub.

`stub_border_style: str | None = None`  
The style of the vertical border of the table stub.

`stub_border_width: str | None = None`  
The width of the vertical border of the table stub.

`stub_border_color: str | None = None`  
The color of the vertical border of the table stub.

`stub_indent_length: str | None = None`  
The width of each indentation level for row labels set by [`tab_stub_indent()`](../reference/GT.tab_stub_indent.md#great_tables.GT.tab_stub_indent). Defaults to `"5px"`.

`stub_row_group_font_size: str | None = None`  
The font size for the row group column in the stub.

`stub_row_group_font_weight: str | float | None = None`  
The font weight for the row group column in the stub.

`stub_row_group_text_transform: str | None = None`  
The text transformation for the row group column in the stub.

`stub_row_group_border_style: str | None = None`  
The style of the vertical border of the row group column in the stub.

`stub_row_group_border_width: str | None = None`  
The width of the vertical border of the row group column in the stub.

`stub_row_group_border_color: str | None = None`  
The color of the vertical border of the row group column in the stub.

`data_row_padding: str | None = None`  
The amount of vertical padding to incorporate in the body/stub rows.

`data_row_padding_horizontal: str | None = None`  
The amount of horizontal padding to incorporate in the body/stub rows.

`summary_row_background_color: str | None = None`  
The background color for the group summary rows (made with [`summary_rows()`](../reference/GT.summary_rows.md#great_tables.GT.summary_rows)). A color name or a hexadecimal color code should be provided. By default, these rows have no background color of their own.

`summary_row_text_transform: str | None = None`  
The text transformation for the group summary rows. Either of the `"uppercase"`, `"lowercase"`, or `"capitalize"` keywords can be used.

`summary_row_padding: str | None = None`  
The amount of vertical padding to incorporate in the group summary rows.

`summary_row_padding_horizontal: str | None = None`  
The amount of horizontal padding to incorporate in the group summary rows.

`summary_row_border_style: str | None = None`  
The style of the border between the group summary rows and the group's data rows. The default is `"solid"`.

`summary_row_border_width: str | None = None`  
The width of the border between the group summary rows and the group's data rows. The default is `"2px"`.

`summary_row_border_color: str | None = None`  
The color of the border between the group summary rows and the group's data rows.

`grand_summary_row_background_color: str | None = None`  
The background color for the grand summary rows (made with [`grand_summary_rows()`](../reference/GT.grand_summary_rows.md#great_tables.GT.grand_summary_rows)). A color name or a hexadecimal color code should be provided. By default, these rows have no background color of their own.

`grand_summary_row_text_transform: str | None = None`  
The text transformation for the grand summary rows. Either of the `"uppercase"`, `"lowercase"`, or `"capitalize"` keywords can be used.

`grand_summary_row_padding: str | None = None`  
The amount of vertical padding to incorporate in the grand summary rows.

`grand_summary_row_padding_horizontal: str | None = None`  
The amount of horizontal padding to incorporate in the grand summary rows.

`grand_summary_row_border_style: str | None = None`  
The style of the border between the grand summary rows and the table body. The default is `"double"`.

`grand_summary_row_border_width: str | None = None`  
The width of the border between the grand summary rows and the table body. The default is `"6px"`.

`grand_summary_row_border_color: str | None = None`  
The color of the border between the grand summary rows and the table body.

`footnotes_marks: str | list[str] | None = None`  
The set of footnote marks: a keyword (`"numbers"`, the default, `"letters"`, `"LETTERS"`, `"standard"`, or `"extended"`) or a list of marks. See [`opt_footnote_marks()`](../reference/GT.opt_footnote_marks.md#great_tables.GT.opt_footnote_marks), a shortcut for this option.

`footnotes_spec_ref: str | None = None`  
A spec string for the formatting of the footnote marks next to cell content. The default is `"^i"` (superscript and italic). See [`opt_footnote_spec()`](../reference/GT.opt_footnote_spec.md#great_tables.GT.opt_footnote_spec) for the codes it can have.

`footnotes_spec_ftr: str | None = None`  
A spec string for the formatting of the footnote marks in the footer. The default is `"^i"` (superscript and italic). See [`opt_footnote_spec()`](../reference/GT.opt_footnote_spec.md#great_tables.GT.opt_footnote_spec) for the codes it can have.

`footnotes_order: str | None = None`  
The order of the marked footnotes and those without marks in the footer: `"marks_last"` (the default), `"marks_first"`, or `"preserve_order"`. See [`opt_footnote_order()`](../reference/GT.opt_footnote_order.md#great_tables.GT.opt_footnote_order).

`source_notes_background_color: str | None = None`  
The background color for the source notes. A color name or a hexadecimal color code should be provided.

`source_notes_font_size: str | None = None`  
The font size to use for all source note text.

`source_notes_padding: str | None = None`  
The amount of vertical padding to incorporate in the source notes.

`source_notes_padding_horizontal: str | None = None`  
The amount of horizontal padding to incorporate in the source notes.

`source_notes_border_bottom_style: str | None = None`  
The style of the bottom border of the [source_notes](../reference/loc.source_notes.md#great_tables.loc.source_notes) location.

`source_notes_border_bottom_width: str | None = None`  
The width of the bottom border of the [source_notes](../reference/loc.source_notes.md#great_tables.loc.source_notes) location. If the `width` of this border is larger, then it will be the visible border.

`source_notes_border_bottom_color: str | None = None`  
The color of the bottom border of the [source_notes](../reference/loc.source_notes.md#great_tables.loc.source_notes) location.

`source_notes_border_lr_style: str | None = None`  
The style of the left and right borders of the [source_notes](../reference/loc.source_notes.md#great_tables.loc.source_notes) location.

`source_notes_border_lr_width: str | None = None`  
The width of the left and right borders of the [source_notes](../reference/loc.source_notes.md#great_tables.loc.source_notes) location. If the `width` of this border is larger, then it will be the visible border.

`source_notes_border_lr_color: str | None = None`  
The color of the left and right borders of the [source_notes](../reference/loc.source_notes.md#great_tables.loc.source_notes) location.

`source_notes_multiline: bool | None = None`  
An option to either put source notes in separate lines (the default, or `True`) or render them as a continuous line of text with `source_notes_sep` providing the separator (by default `" "`) between notes.

`source_notes_sep: str | None = None`  
The separating characters between adjacent source notes when rendered as a continuous line of text (when `source_notes_multiline` is `False`). The default value is a single space character (`" "`).

`row_striping_background_color: str | None = None`  
The background color for striped table body rows. A color name or a hexadecimal color code should be provided.

`row_striping_include_stub: bool | None = None`  
An option for whether to include the stub when striping rows.

`row_striping_include_table_body: bool | None = None`  
An option for whether to include the table body when striping rows.

`quarto_disable_processing: bool | None = None`  
Whether to disable Quarto table processing. The default is `False`.

`ihtml_active: bool | None = None`  
Whether the table is interactive in HTML output. The default is `False`. This and the other `ihtml_*` options are set together by [`opt_interactive()`](../reference/GT.opt_interactive.md#great_tables.GT.opt_interactive), whose arguments (`active=`, `use_pagination=`, and so on) they match, and which describes them in full.

`ihtml_use_pagination: bool | None = None`  
Whether an interactive table is split into pages. The default is `True`.

`ihtml_use_pagination_info: bool | None = None`  
Whether an interactive table shows the rows on its page (e.g., "1-10 of 32 rows"). The default is `True`.

`ihtml_use_sorting: bool | None = None`  
Whether readers can sort an interactive table by its columns. The default is `True`.

`ihtml_use_search: bool | None = None`  
Whether an interactive table has a search box. The default is `False`.

`ihtml_use_filters: bool | None = None`  
Whether an interactive table has a filter for each column. The default is `False`.

`ihtml_use_resizers: bool | None = None`  
Whether readers can resize an interactive table's columns. The default is `False`.

`ihtml_use_highlight: bool | None = None`  
Whether an interactive table highlights the row under the pointer. The default is `False`.

`ihtml_use_compact_mode: bool | None = None`  
Whether an interactive table's rows are more compact. The default is `False`.

`ihtml_use_text_wrapping: bool | None = None`  
Whether an interactive table's cell text wraps. The default is `True`.

`ihtml_use_page_size_select: bool | None = None`  
Whether an interactive table lets readers choose the number of rows on a page. The default is `False`.

`ihtml_page_size_default: int | None = None`  
The number of rows on an interactive table's page. The default is `10`.

`ihtml_page_size_values: list[int] | None = None`  
The page sizes readers can choose from (with `ihtml_use_page_size_select=True`). The default is `[10, 25, 50, 100]`.

`ihtml_pagination_type: str | None = None`  
The kind of page controls an interactive table has: `"numbers"` (the default), `"jump"`, `"simple"`, or `"full"`.

`ihtml_height: str | float | None = None`  
The most an interactive table can be in height (it scrolls within it), as a CSS length or a number of pixels. The default, `"auto"`, lets the table grow with its content.

`ihtml_selection_mode: str | None = None`  
Whether readers can select rows of an interactive table: `"single"` or `"multiple"`. The table starts without selection. Since `None` leaves an option as it is, this can't turn selection off again: use [opt_interactive()](../reference/GT.opt_interactive.md#great_tables.GT.opt_interactive), where `selection_mode=None` does.

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Examples

Using select columns from the [exibble](../reference/data.exibble.md#great_tables.data.exibble) dataset, let's create a new table with a number of table components added. We can use this object going forward to demonstrate some of the features available in the [tab_options()](../reference/GT.tab_options.md#great_tables.GT.tab_options) method.

``` python
from great_tables import GT, exibble, md

gt_tbl = (
  GT(
    exibble[["num", "char", "currency", "row", "group"]],
    rowname_col="row",
    groupname_col="group"
  )
  .tab_header(
    title=md("Data listing from **exibble**"),
    subtitle=md("`exibble` is a **Great Tables** dataset.")
  )
  .fmt_number(columns="num")
  .fmt_currency(columns="currency")
  .tab_source_note(source_note="This is only a subset of the dataset.")
)

gt_tbl
```

| Data listing from **exibble** |  |  |  |
|----|----|----|----|
| `exibble` is a **Great Tables** dataset. |  |  |  |
|  | num | char | currency |
| grp_a |  |  |  |
| row_1 | 0.11 | apricot | \$49.95 |
| row_2 | 2.22 | banana | \$17.95 |
| row_3 | 33.33 | coconut | \$1.39 |
| row_4 | 444.40 | durian | \$65,100.00 |
| grp_b |  |  |  |
| row_5 | 5,550.00 | None | \$1,325.81 |
| row_6 | None | fig | \$13.26 |
| row_7 | 777,000.00 | grapefruit | None |
| row_8 | 8,880,000.00 | honeydew | \$0.44 |
| This is only a subset of the dataset. |  |  |  |

We can modify the table width to be set as `"100%"`. In effect, this spans the table to entirely fill the content width area. This is done with the `table_width` option.

``` python
gt_tbl.tab_options(table_width="100%")
```

| Data listing from **exibble** |  |  |  |
|----|----|----|----|
| `exibble` is a **Great Tables** dataset. |  |  |  |
|  | num | char | currency |
| grp_a |  |  |  |
| row_1 | 0.11 | apricot | \$49.95 |
| row_2 | 2.22 | banana | \$17.95 |
| row_3 | 33.33 | coconut | \$1.39 |
| row_4 | 444.40 | durian | \$65,100.00 |
| grp_b |  |  |  |
| row_5 | 5,550.00 | None | \$1,325.81 |
| row_6 | None | fig | \$13.26 |
| row_7 | 777,000.00 | grapefruit | None |
| row_8 | 8,880,000.00 | honeydew | \$0.44 |
| This is only a subset of the dataset. |  |  |  |

With the `table_background_color` option, we can modify the table's background color. Here, we want that to be `"lightcyan"`.

``` python
gt_tbl.tab_options(table_background_color="lightcyan")
```

| Data listing from **exibble** |  |  |  |
|----|----|----|----|
| `exibble` is a **Great Tables** dataset. |  |  |  |
|  | num | char | currency |
| grp_a |  |  |  |
| row_1 | 0.11 | apricot | \$49.95 |
| row_2 | 2.22 | banana | \$17.95 |
| row_3 | 33.33 | coconut | \$1.39 |
| row_4 | 444.40 | durian | \$65,100.00 |
| grp_b |  |  |  |
| row_5 | 5,550.00 | None | \$1,325.81 |
| row_6 | None | fig | \$13.26 |
| row_7 | 777,000.00 | grapefruit | None |
| row_8 | 8,880,000.00 | honeydew | \$0.44 |
| This is only a subset of the dataset. |  |  |  |

The data rows of a table typically take up the most physical space but we have some control over the extent of that. With the `data_row_padding` option, it's possible to modify the top and bottom padding of data rows. We'll do just that in the following example, reducing the padding to a value of `"3px"`.

``` python
gt_tbl.tab_options(data_row_padding="3px")
```

| Data listing from **exibble** |  |  |  |
|----|----|----|----|
| `exibble` is a **Great Tables** dataset. |  |  |  |
|  | num | char | currency |
| grp_a |  |  |  |
| row_1 | 0.11 | apricot | \$49.95 |
| row_2 | 2.22 | banana | \$17.95 |
| row_3 | 33.33 | coconut | \$1.39 |
| row_4 | 444.40 | durian | \$65,100.00 |
| grp_b |  |  |  |
| row_5 | 5,550.00 | None | \$1,325.81 |
| row_6 | None | fig | \$13.26 |
| row_7 | 777,000.00 | grapefruit | None |
| row_8 | 8,880,000.00 | honeydew | \$0.44 |
| This is only a subset of the dataset. |  |  |  |

The size of the title and the subtitle text in the header of the table can be altered with the `heading_title_font_size` and `heading_subtitle_font_size` options. Here, we'll use the `"small"` and `"x-small"` keyword values.

``` python
gt_tbl.tab_options(heading_title_font_size="small", heading_subtitle_font_size="x-small")
```

| Data listing from **exibble** |  |  |  |
|----|----|----|----|
| `exibble` is a **Great Tables** dataset. |  |  |  |
|  | num | char | currency |
| grp_a |  |  |  |
| row_1 | 0.11 | apricot | \$49.95 |
| row_2 | 2.22 | banana | \$17.95 |
| row_3 | 33.33 | coconut | \$1.39 |
| row_4 | 444.40 | durian | \$65,100.00 |
| grp_b |  |  |  |
| row_5 | 5,550.00 | None | \$1,325.81 |
| row_6 | None | fig | \$13.26 |
| row_7 | 777,000.00 | grapefruit | None |
| row_8 | 8,880,000.00 | honeydew | \$0.44 |
| This is only a subset of the dataset. |  |  |  |
