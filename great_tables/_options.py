from __future__ import annotations

import re
import warnings
from collections.abc import Iterable
from dataclasses import dataclass, fields, replace
from typing import TYPE_CHECKING, Any, ClassVar, cast

from . import _utils
from ._helpers import FontStackName, GoogleFont, _scaled_px, px

if TYPE_CHECKING:
    from ._gt_data import Options
    from ._locations import LocColumnLabels, LocRowGroups, LocStub
    from ._types import GTSelf

# A CSS length (not negative), e.g. "400px" or "60vh", or a `calc()`, `min()`, `max()` or `clamp()`
# of lengths, e.g. "min(60vh, 600px)"
_CSS_LENGTH = re.compile(
    r"(?:\d+(?:\.\d+)?|\.\d+)(?:px|em|rem|ex|ch|lh|rlh|vw|vh|vmin|vmax|[sld]v[hw]|%|cm|mm|q|in|pt|pc)"
    r"|(?:calc|min|max|clamp)\([0-9a-z.%+\-*/(), ]+\)",
    re.IGNORECASE,
)


def tab_options(
    self: GTSelf,
    container_width: str | None = None,
    container_height: str | None = None,
    container_padding_x: str | None = None,
    container_padding_y: str | None = None,
    container_overflow_x: str | None = None,
    container_overflow_y: str | None = None,
    table_width: str | None = None,
    table_layout: str | None = None,
    # table_align: str | None = None,
    table_margin_left: str | None = None,
    table_margin_right: str | None = None,
    table_background_color: str | None = None,
    table_additional_css: str | list[str] | None = None,
    table_font_names: str | list[str] | None = None,
    table_font_size: str | None = None,
    table_font_weight: str | float | None = None,
    table_font_style: str | None = None,
    table_font_color: str | None = None,
    table_font_color_light: str | None = None,
    table_border_top_style: str | None = None,
    table_border_top_width: str | None = None,
    table_border_top_color: str | None = None,
    table_border_bottom_style: str | None = None,
    table_border_bottom_width: str | None = None,
    table_border_bottom_color: str | None = None,
    table_border_left_style: str | None = None,
    table_border_left_width: str | None = None,
    table_border_left_color: str | None = None,
    table_border_right_style: str | None = None,
    table_border_right_width: str | None = None,
    table_border_right_color: str | None = None,
    heading_background_color: str | None = None,
    heading_align: str | None = None,
    heading_title_font_size: str | None = None,
    heading_title_font_weight: str | float | None = None,
    heading_subtitle_font_size: str | None = None,
    heading_subtitle_font_weight: str | float | None = None,
    heading_padding: str | None = None,
    heading_padding_horizontal: str | None = None,
    heading_border_bottom_style: str | None = None,
    heading_border_bottom_width: str | None = None,
    heading_border_bottom_color: str | None = None,
    heading_border_lr_style: str | None = None,
    heading_border_lr_width: str | None = None,
    heading_border_lr_color: str | None = None,
    column_labels_background_color: str | None = None,
    column_labels_font_size: str | None = None,
    column_labels_font_weight: str | float | None = None,
    column_labels_text_transform: str | None = None,
    column_labels_padding: str | None = None,
    column_labels_padding_horizontal: str | None = None,
    column_labels_vlines_style: str | None = None,
    column_labels_vlines_width: str | None = None,
    column_labels_vlines_color: str | None = None,
    column_labels_border_top_style: str | None = None,
    column_labels_border_top_width: str | None = None,
    column_labels_border_top_color: str | None = None,
    column_labels_border_bottom_style: str | None = None,
    column_labels_border_bottom_width: str | None = None,
    column_labels_border_bottom_color: str | None = None,
    column_labels_border_lr_style: str | None = None,
    column_labels_border_lr_width: str | None = None,
    column_labels_border_lr_color: str | None = None,
    column_labels_hidden: bool | None = None,
    row_group_background_color: str | None = None,
    row_group_font_size: str | None = None,
    row_group_font_weight: str | float | None = None,
    row_group_text_transform: str | None = None,
    row_group_padding: str | None = None,
    row_group_padding_horizontal: str | None = None,
    row_group_border_top_style: str | None = None,
    row_group_border_top_width: str | None = None,
    row_group_border_top_color: str | None = None,
    row_group_border_bottom_style: str | None = None,
    row_group_border_bottom_width: str | None = None,
    row_group_border_bottom_color: str | None = None,
    row_group_border_left_style: str | None = None,
    row_group_border_left_width: str | None = None,
    row_group_border_left_color: str | None = None,
    row_group_border_right_style: str | None = None,
    row_group_border_right_width: str | None = None,
    row_group_border_right_color: str | None = None,
    # row_group_default_label: str | None = None,
    row_group_as_column: bool | None = None,
    table_body_hlines_style: str | None = None,
    table_body_hlines_width: str | None = None,
    table_body_hlines_color: str | None = None,
    table_body_vlines_style: str | None = None,
    table_body_vlines_width: str | None = None,
    table_body_vlines_color: str | None = None,
    table_body_border_top_style: str | None = None,
    table_body_border_top_width: str | None = None,
    table_body_border_top_color: str | None = None,
    table_body_border_bottom_style: str | None = None,
    table_body_border_bottom_width: str | None = None,
    table_body_border_bottom_color: str | None = None,
    stub_background_color: str | None = None,
    stub_font_size: str | None = None,
    stub_font_weight: str | float | None = None,
    stub_text_transform: str | None = None,
    stub_border_style: str | None = None,
    stub_border_width: str | None = None,
    stub_border_color: str | None = None,
    stub_indent_length: str | None = None,
    stub_row_group_font_size: str | None = None,
    stub_row_group_font_weight: str | float | None = None,
    stub_row_group_text_transform: str | None = None,
    stub_row_group_border_style: str | None = None,
    stub_row_group_border_width: str | None = None,
    stub_row_group_border_color: str | None = None,
    data_row_padding: str | None = None,
    data_row_padding_horizontal: str | None = None,
    summary_row_background_color: str | None = None,
    summary_row_text_transform: str | None = None,
    summary_row_padding: str | None = None,
    summary_row_padding_horizontal: str | None = None,
    summary_row_border_style: str | None = None,
    summary_row_border_width: str | None = None,
    summary_row_border_color: str | None = None,
    grand_summary_row_background_color: str | None = None,
    grand_summary_row_text_transform: str | None = None,
    grand_summary_row_padding: str | None = None,
    grand_summary_row_padding_horizontal: str | None = None,
    grand_summary_row_border_style: str | None = None,
    grand_summary_row_border_width: str | None = None,
    grand_summary_row_border_color: str | None = None,
    # footnotes_background_color: str | None = None,
    # footnotes_font_size: str | None = None,
    # footnotes_padding: str | None = None,
    # footnotes_padding_horizontal: str | None = None,
    # footnotes_border_bottom_style: str | None = None,
    # footnotes_border_bottom_width: str | None = None,
    # footnotes_border_bottom_color: str | None = None,
    # footnotes_border_lr_style: str | None = None,
    # footnotes_border_lr_width: str | None = None,
    # footnotes_border_lr_color: str | None = None,
    footnotes_marks: str | list[str] | None = None,
    footnotes_spec_ref: str | None = None,
    footnotes_spec_ftr: str | None = None,
    footnotes_order: str | None = None,
    # footnotes_multiline: bool | None = None,
    # footnotes_sep: str | None = None,
    source_notes_background_color: str | None = None,
    source_notes_font_size: str | None = None,
    source_notes_padding: str | None = None,
    source_notes_padding_horizontal: str | None = None,
    source_notes_border_bottom_style: str | None = None,
    source_notes_border_bottom_width: str | None = None,
    source_notes_border_bottom_color: str | None = None,
    source_notes_border_lr_style: str | None = None,
    source_notes_border_lr_width: str | None = None,
    source_notes_border_lr_color: str | None = None,
    source_notes_multiline: bool | None = None,
    source_notes_sep: str | None = None,
    row_striping_background_color: str | None = None,
    row_striping_include_stub: bool | None = None,
    row_striping_include_table_body: bool | None = None,
    quarto_disable_processing: bool | None = None,
    ihtml_active: bool | None = None,
    ihtml_use_pagination: bool | None = None,
    ihtml_use_pagination_info: bool | None = None,
    ihtml_use_sorting: bool | None = None,
    ihtml_use_search: bool | None = None,
    ihtml_use_filters: bool | None = None,
    ihtml_use_resizers: bool | None = None,
    ihtml_use_highlight: bool | None = None,
    ihtml_use_compact_mode: bool | None = None,
    ihtml_use_text_wrapping: bool | None = None,
    ihtml_use_page_size_select: bool | None = None,
    ihtml_page_size_default: int | None = None,
    ihtml_page_size_values: list[int] | None = None,
    ihtml_pagination_type: str | None = None,
    ihtml_height: str | float | None = None,
    ihtml_selection_mode: str | None = None,
) -> GTSelf:
    """
    Modify the table output options.

    A table's look is made of many small settings: the width of the table, its fonts and font
    sizes, the color and thickness of each border, the padding around every kind of row. The
    `tab_options()` method changes any of them, for a whole part of the table at once, such as all
    of the column labels, the heading, or the lines between body rows. To style particular cells
    instead, use [`tab_style()`](`great_tables.GT.tab_style`).

    Each option is named for the part of the table it belongs to, then what it changes:
    `heading_title_font_size` is the font size of the title in the heading, and
    `table_body_hlines_color` is the color of the lines between body rows. Every argument is `None`
    by default, which leaves the option as it is, so each call changes only the options it's
    given and keeps those set before (the defaults listed below are the values a new table starts
    with). Lengths can be any CSS length, like `"3px"`, `"1em"` or `"100%"`, and a number means
    pixels (`table_width=500` gives `"500px"`). A value of the wrong type, like a string for an
    option that takes `True` or `False`, raises a `TypeError`.

    Options apply to HTML output, and LaTeX output from
    [`as_latex()`](`great_tables.GT.as_latex`) uses only `table_width`, `table_font_size`,
    `stub_indent_length` and `row_group_as_column`. An option set here takes precedence over the
    same option from a theme set with [`opt_theme()`](`great_tables.GT.opt_theme`), whichever is
    called first.

    Many of these options have shortcuts in the `opt_*()` methods (e.g.,
    [`opt_footnote_marks()`](`great_tables.GT.opt_footnote_marks`),
    [`opt_row_striping()`](`great_tables.GT.opt_row_striping`) or
    [`opt_interactive()`](`great_tables.GT.opt_interactive`)), and a set of them can be kept as a
    reusable [`Theme`](`great_tables.Theme`). The User Guide has more on this in [Table
    Options](../user-guide/table-options.qmd).

    Parameters
    ----------
    container_width
        The width of the table's container. Can be specified as a string with units of pixels or as
        a percentage. If provided as a numeric value, it is assumed that the value is given in units
        of pixels. The default is `"auto"`.
    container_height
        The height of the table's container. Same rules apply as for `container_width`.
    container_padding_x
        The horizontal padding of the table's container. Can be specified as a string with units of
        pixels or as a percentage. If provided as a numeric value, it is assumed that the value is
        given in units of pixels.
    container_padding_y
        The vertical padding of the table's container. Same rules apply as for
        `container_padding_x`.
    container_overflow_x
        How the container handles table content that overflows it in the horizontal direction, as a
        value of the CSS `overflow-x` property. The default, `"auto"`, enables horizontal scrolling
        when the table is wider than the container (see `container_width`). With `"hidden"`, the
        table may be clipped instead; `"scroll"` and `"visible"` are other options.
    container_overflow_y
        How the container handles table content that overflows it in the vertical direction, as a
        value of the CSS `overflow-y` property. Same rules apply as for `container_overflow_x`; the
        dependency here is that of the container's height (`container_height`).
    table_width
        The width of the table. Can be specified as a string with units of pixels or as a
        percentage. If provided as a numeric value, it is assumed that the value is given in
        units of pixels.
    table_layout
        The value for the `table-layout` CSS style in the HTML output context. By default, this
        is `"fixed"` but another valid option is `"auto"`.
    table_margin_left
        The size of the margins on the left of the table within the container. Can be specified as
        a string with units of pixels or as a percentage. If provided as a numeric value, it is
        assumed that the value is given in units of pixels. The default is `"auto"`, which (with
        `table_margin_right="auto"`) centers the table; `table_margin_left="0px"` aligns it to the
        left.
    table_margin_right
        The size of the margins on the right of the table within the container. Same rules apply
        as for `table_margin_left`.
    table_background_color
        The background color for the table. A color name or a hexadecimal color code should be
        provided.
    table_additional_css
        Additional CSS that can be added to the table. This can be used to add any custom CSS
        that is not covered by the other options.
    table_font_names
        The names of the fonts used for the table. This should be provided as a list of font
        names. If the first font isn't available, then the next font is tried (and so on).
    table_font_size
        The font size for the table. Can be specified as a string with units of pixels or as a
        percentage. If provided as a numeric value, it is assumed that the value is given in
        units of pixels.
    table_font_weight
        The font weight of the table. Can be a text-based keyword such as `"normal"`, `"bold"`,
        `"lighter"`, `"bolder"`, or, a numeric value between `1` and `1000`, inclusive. Note that
        only variable fonts may support the numeric mapping of weight.
    table_font_style
        The font style for the table. Can be one of either `"normal"`, `"italic"`, or `"oblique"`.
    table_font_color
        The text color used throughout the table. A color name or a hexadecimal color code should be
        provided.
    table_font_color_light
        The text color used throughout the table when the background color is dark. A color name or
        a hexadecimal color code should be provided.
    table_border_top_style
        The style of the table's absolute top border. Can be one of either `"solid"`, `"dotted"`,
        `"dashed"`, `"double"`, `"groove"`, `"ridge"`, `"inset"`, or `"outset"`.
    table_border_top_width
        The width of the table's absolute top border. Can be specified as a string with units of
        pixels or as a percentage. If provided as a numeric value, it is assumed that the value is
        given in units of pixels.
    table_border_top_color
        The color of the table's absolute top border. A color name or a hexadecimal color code
        should be provided.
    table_border_bottom_style
        The style of the table's absolute bottom border.
    table_border_bottom_width
        The width of the table's absolute bottom border.
    table_border_bottom_color
        The color of the table's absolute bottom border.
    table_border_left_style
        The style of the table's absolute left border.
    table_border_left_width
        The width of the table's absolute left border.
    table_border_left_color
        The color of the table's absolute left border.
    table_border_right_style
        The style of the table's absolute right border.
    table_border_right_width
        The width of the table's absolute right border.
    table_border_right_color
        The color of the table's absolute right border.
    heading_background_color
        The background color for the heading. A color name or a hexadecimal color code should be
        provided.
    heading_align
        Controls the horizontal alignment of the heading title and subtitle. We can either use
        `"center"`, `"left"`, or `"right"`.
    heading_title_font_size
        The font size for the heading title element.
    heading_title_font_weight
        The font weight of the heading title.
    heading_subtitle_font_size
        The font size for the heading subtitle element.
    heading_subtitle_font_weight
        The font weight of the heading subtitle.
    heading_padding
        The amount of vertical padding to incorporate in the `heading` (title and subtitle). Can be
        specified as a string with units of pixels or as a percentage. If provided as a numeric
        value, it is assumed that the value is given in units of pixels.
    heading_padding_horizontal
        The amount of horizontal padding to incorporate in the `heading` (title and subtitle). Can
        be specified as a string with units of pixels or as a percentage. If provided as a numeric
        value, it is assumed that the value is given in units of pixels.
    heading_border_bottom_style
        The style of the header's bottom border.
    heading_border_bottom_width
        The width of the header's bottom border. If the `width` of this border is larger, then it
        will be the visible border.
    heading_border_bottom_color
        The color of the header's bottom border.
    heading_border_lr_style
        The style of the left and right borders of the `heading` location.
    heading_border_lr_width
        The width of the left and right borders of the `heading` location. If the `width` of this
        border is larger, then it will be the visible border.
    heading_border_lr_color
        The color of the left and right borders of the `heading` location.
    column_labels_background_color
        The background color for the column labels. A color name or a hexadecimal color code should
        be provided.
    column_labels_font_size
        The font size to use for all column labels.
    column_labels_font_weight
        The font weight of the table's column labels.
    column_labels_text_transform
        The text transformation for the column labels. Either of the `"uppercase"`, `"lowercase"`,
        or `"capitalize"` keywords can be used.
    column_labels_padding
        The amount of vertical padding to incorporate in the `column_labels` (this includes the
        column spanners).
    column_labels_padding_horizontal
        The amount of horizontal padding to incorporate in the `column_labels` (this includes the
        column spanners).
    column_labels_vlines_style
        The style of all vertical lines ('vlines') of the `column_labels`.
    column_labels_vlines_width
        The width of all vertical lines ('vlines') of the `column_labels`.
    column_labels_vlines_color
        The color of all vertical lines ('vlines') of the `column_labels`.
    column_labels_border_top_style
        The style of the top border of the `column_labels` location.
    column_labels_border_top_width
        The width of the top border of the `column_labels` location. If the `width` of this border
        is larger, then it will be the visible border.
    column_labels_border_top_color
        The color of the top border of the `column_labels` location.
    column_labels_border_bottom_style
        The style of the bottom border of the `column_labels` location.
    column_labels_border_bottom_width
        The width of the bottom border of the `column_labels` location. If the `width` of this
        border is larger, then it will be the visible border.
    column_labels_border_bottom_color
        The color of the bottom border of the `column_labels` location.
    column_labels_border_lr_style
        The style of the left and right borders of the `column_labels` location.
    column_labels_border_lr_width
        The width of the left and right borders of the `column_labels` location. If the `width` of
        this border is larger, then it will be the visible border.
    column_labels_border_lr_color
        The color of the left and right borders of the `column_labels` location.
    column_labels_hidden
        An option to hide the column labels. If providing `True` then the entire `column_labels`
        location won't be seen and the table header (if present) will collapse downward.
    row_group_background_color
        The background color for the row group labels. A color name or a hexadecimal color code
        should be provided.
    row_group_font_size
        The font size to use for all row group labels.
    row_group_font_weight
        The font weight for all row group labels present in the table.
    row_group_text_transform
        The text transformation for the row group labels. Either of the `"uppercase"`,
        `"lowercase"`, or `"capitalize"` keywords can be used.
    row_group_padding
        The amount of vertical padding to incorporate in the row group labels.
    row_group_padding_horizontal
        The amount of horizontal padding to incorporate in the row group labels.
    row_group_border_top_style
        The style of the top border of the `row_group` location.
    row_group_border_top_width
        The width of the top border of the `row_group` location. If the `width` of this border is
        larger, then it will be the visible border.
    row_group_border_top_color
        The color of the top border of the `row_group` location.
    row_group_border_bottom_style
        The style of the bottom border of the `row_group` location.
    row_group_border_bottom_width
        The width of the bottom border of the `row_group` location. If the `width` of this border
        is larger, then it will be the visible border.
    row_group_border_bottom_color
        The color of the bottom border of the `row_group` location.
    row_group_border_left_style
        The style of the left border of the `row_group` location.
    row_group_border_left_width
        The width of the left border of the `row_group` location. If the `width` of this border is
        larger, then it will be the visible border.
    row_group_border_left_color
        The color of the left border of the `row_group` location.
    row_group_border_right_style
        The style of the right border of the `row_group` location.
    row_group_border_right_width
        The width of the right border of the `row_group` location. If the `width` of this border is
        larger, then it will be the visible border.
    row_group_border_right_color
        The color of the right border of the `row_group` location.
    row_group_as_column
        An option to render the row group labels as a column. If `True`, then the row group labels
        will be rendered as a column to the left of the table body. If `False`, then the row group
        labels will be rendered as a separate row above the grouping of rows.
    table_body_hlines_style
        The style of all horizontal lines ('hlines') in the `table_body`.
    table_body_hlines_width
        The width of all horizontal lines ('hlines') in the `table_body`.
    table_body_hlines_color
        The color of all horizontal lines ('hlines') in the `table_body`.
    table_body_vlines_style
        The style of all vertical lines ('vlines') in the `table_body`.
    table_body_vlines_width
        The width of all vertical lines ('vlines') in the `table_body`.
    table_body_vlines_color
        The color of all vertical lines ('vlines') in the `table_body`.
    table_body_border_top_style
        The style of the top border of the `table_body` location.
    table_body_border_top_width
        The width of the top border of the `table_body` location. If the `width` of this border is
        larger, then it will be the visible border.
    table_body_border_top_color
        The color of the top border of the `table_body` location.
    table_body_border_bottom_style
        The style of the bottom border of the `table_body` location.
    table_body_border_bottom_width
        The width of the bottom border of the `table_body` location. If the `width` of this border
        is larger, then it will be the visible border.
    table_body_border_bottom_color
        The color of the bottom border of the `table_body` location.
    stub_background_color
        The background color for the stub. A color name or a hexadecimal color code should be
        provided.
    stub_font_size
        The font size to use for all row labels present in the table stub.
    stub_font_weight
        The font weight for all row labels present in the table stub.
    stub_text_transform
        The text transformation for the row labels present in the table stub.
    stub_border_style
        The style of the vertical border of the table stub.
    stub_border_width
        The width of the vertical border of the table stub.
    stub_border_color
        The color of the vertical border of the table stub.
    stub_indent_length
        The width of each indentation level for row labels set by
        [`tab_stub_indent()`](`great_tables.GT.tab_stub_indent`). Defaults to `"5px"`.
    stub_row_group_font_size
        The font size for the row group column in the stub.
    stub_row_group_font_weight
        The font weight for the row group column in the stub.
    stub_row_group_text_transform
        The text transformation for the row group column in the stub.
    stub_row_group_border_style
        The style of the vertical border of the row group column in the stub.
    stub_row_group_border_width
        The width of the vertical border of the row group column in the stub.
    stub_row_group_border_color
        The color of the vertical border of the row group column in the stub.
    data_row_padding
        The amount of vertical padding to incorporate in the body/stub rows.
    data_row_padding_horizontal
        The amount of horizontal padding to incorporate in the body/stub rows.
    summary_row_background_color
        The background color for the group summary rows (made with
        [`summary_rows()`](`great_tables.GT.summary_rows`)). A color name or a hexadecimal color
        code should be provided. By default, these rows have no background color of their own.
    summary_row_text_transform
        The text transformation for the group summary rows. Either of the `"uppercase"`,
        `"lowercase"`, or `"capitalize"` keywords can be used.
    summary_row_padding
        The amount of vertical padding to incorporate in the group summary rows.
    summary_row_padding_horizontal
        The amount of horizontal padding to incorporate in the group summary rows.
    summary_row_border_style
        The style of the border between the group summary rows and the group's data rows. The
        default is `"solid"`.
    summary_row_border_width
        The width of the border between the group summary rows and the group's data rows. The
        default is `"2px"`.
    summary_row_border_color
        The color of the border between the group summary rows and the group's data rows.
    grand_summary_row_background_color
        The background color for the grand summary rows (made with
        [`grand_summary_rows()`](`great_tables.GT.grand_summary_rows`)). A color name or a
        hexadecimal color code should be provided. By default, these rows have no background color
        of their own.
    grand_summary_row_text_transform
        The text transformation for the grand summary rows. Either of the `"uppercase"`,
        `"lowercase"`, or `"capitalize"` keywords can be used.
    grand_summary_row_padding
        The amount of vertical padding to incorporate in the grand summary rows.
    grand_summary_row_padding_horizontal
        The amount of horizontal padding to incorporate in the grand summary rows.
    grand_summary_row_border_style
        The style of the border between the grand summary rows and the table body. The default is
        `"double"`.
    grand_summary_row_border_width
        The width of the border between the grand summary rows and the table body. The default is
        `"6px"`.
    grand_summary_row_border_color
        The color of the border between the grand summary rows and the table body.
    footnotes_marks
        The set of footnote marks: a keyword (`"numbers"`, the default, `"letters"`, `"LETTERS"`,
        `"standard"`, or `"extended"`) or a list of marks. See
        [`opt_footnote_marks()`](`great_tables.GT.opt_footnote_marks`), a shortcut for this option.
    footnotes_spec_ref
        A spec string for the formatting of the footnote marks next to cell content. The default is
        `"^i"` (superscript and italic). See
        [`opt_footnote_spec()`](`great_tables.GT.opt_footnote_spec`) for the codes it can have.
    footnotes_spec_ftr
        A spec string for the formatting of the footnote marks in the footer. The default is `"^i"`
        (superscript and italic). See [`opt_footnote_spec()`](`great_tables.GT.opt_footnote_spec`)
        for the codes it can have.
    footnotes_order
        The order of the marked footnotes and those without marks in the footer: `"marks_last"`
        (the default), `"marks_first"`, or `"preserve_order"`. See
        [`opt_footnote_order()`](`great_tables.GT.opt_footnote_order`).
    source_notes_background_color
        The background color for the source notes. A color name or a hexadecimal color code should
        be provided.
    source_notes_font_size
        The font size to use for all source note text.
    source_notes_padding
        The amount of vertical padding to incorporate in the source notes.
    source_notes_padding_horizontal
        The amount of horizontal padding to incorporate in the source notes.
    source_notes_border_bottom_style
        The style of the bottom border of the `source_notes` location.
    source_notes_border_bottom_width
        The width of the bottom border of the `source_notes` location. If the `width` of this border
        is larger, then it will be the visible border.
    source_notes_border_bottom_color
        The color of the bottom border of the `source_notes` location.
    source_notes_border_lr_style
        The style of the left and right borders of the `source_notes` location.
    source_notes_border_lr_width
        The width of the left and right borders of the `source_notes` location. If the `width` of
        this border is larger, then it will be the visible border.
    source_notes_border_lr_color
        The color of the left and right borders of the `source_notes` location.
    source_notes_multiline
        An option to either put source notes in separate lines (the default, or `True`) or render
        them as a continuous line of text with `source_notes_sep` providing the separator (by
        default `" "`) between notes.
    source_notes_sep
        The separating characters between adjacent source notes when rendered as a continuous line
        of text (when `source_notes_multiline` is `False`). The default value is a single space
        character (`" "`).
    row_striping_background_color
        The background color for striped table body rows. A color name or a hexadecimal color code
        should be provided.
    row_striping_include_stub
        An option for whether to include the stub when striping rows.
    row_striping_include_table_body
        An option for whether to include the table body when striping rows.
    quarto_disable_processing
        Whether to disable Quarto table processing. The default is `False`.
    ihtml_active
        Whether the table is interactive in HTML output. The default is `False`. This and the other
        `ihtml_*` options are set together by
        [`opt_interactive()`](`great_tables.GT.opt_interactive`), whose arguments (`active=`,
        `use_pagination=`, and so on) they match, and which describes them in full.
    ihtml_use_pagination
        Whether an interactive table is split into pages. The default is `True`.
    ihtml_use_pagination_info
        Whether an interactive table shows the rows on its page (e.g., "1–10 of 32 rows"). The
        default is `True`.
    ihtml_use_sorting
        Whether readers can sort an interactive table by its columns. The default is `True`.
    ihtml_use_search
        Whether an interactive table has a search box. The default is `False`.
    ihtml_use_filters
        Whether an interactive table has a filter for each column. The default is `False`.
    ihtml_use_resizers
        Whether readers can resize an interactive table's columns. The default is `False`.
    ihtml_use_highlight
        Whether an interactive table highlights the row under the pointer. The default is `False`.
    ihtml_use_compact_mode
        Whether an interactive table's rows are more compact. The default is `False`.
    ihtml_use_text_wrapping
        Whether an interactive table's cell text wraps. The default is `True`.
    ihtml_use_page_size_select
        Whether an interactive table lets readers choose the number of rows on a page. The default
        is `False`.
    ihtml_page_size_default
        The number of rows on an interactive table's page. The default is `10`.
    ihtml_page_size_values
        The page sizes readers can choose from (with `ihtml_use_page_size_select=True`). The
        default is `[10, 25, 50, 100]`.
    ihtml_pagination_type
        The kind of page controls an interactive table has: `"numbers"` (the default), `"jump"`,
        `"simple"`, or `"full"`.
    ihtml_height
        The most an interactive table can be in height (it scrolls within it), as a CSS length or a
        number of pixels. The default, `"auto"`, lets the table grow with its content.
    ihtml_selection_mode
        Whether readers can select rows of an interactive table: `"single"` or `"multiple"`. The
        table starts without selection. Since `None` leaves an option as it is, this can't turn
        selection off again: use `opt_interactive()`, where `selection_mode=None` does.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Examples
    --------
    Using select columns from the `exibble` dataset, let's create a new table with a number of table
    components added. We can use this object going forward to demonstrate some of the features
    available in the `tab_options()` method.

    ```{python}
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

    We can modify the table width to be set as `"100%"`. In effect, this spans the table to entirely
    fill the content width area. This is done with the `table_width` option.

    ```{python}
    gt_tbl.tab_options(table_width="100%")
    ```

    With the `table_background_color` option, we can modify the table's background color. Here, we
    want that to be `"lightcyan"`.

    ```{python}
    gt_tbl.tab_options(table_background_color="lightcyan")
    ```

    The data rows of a table typically take up the most physical space but we have some control over
    the extent of that. With the `data_row_padding` option, it's possible to modify the top and
    bottom padding of data rows. We'll do just that in the following example, reducing the padding
    to a value of `"3px"`.

    ```{python}
    gt_tbl.tab_options(data_row_padding="3px")
    ```

    The size of the title and the subtitle text in the header of the table can be altered with the
    `heading_title_font_size` and `heading_subtitle_font_size` options. Here, we'll use the
    `"small"` and `"x-small"` keyword values.

    ```{python}
    gt_tbl.tab_options(heading_title_font_size="small", heading_subtitle_font_size="x-small")
    ```
    """
    saved_args = locals()

    del saved_args["self"]

    validated = validate_option_values(self._options, saved_args)

    new_options_info = {
        k: replace(getattr(self._options, k), value=v, is_set=True) for k, v in validated.items()
    }

    new_options = replace(self._options, **new_options_info)

    return self._replace(_options=new_options)


def validate_option_values(options: Options, args: dict[str, Any]) -> dict[str, Any]:
    """Validate and coerce `tab_options()` values, returning option name to validated value.

    Entries that are `None` are treated as not given and left out.
    """

    known = {f.name for f in fields(options)}
    unknown = [k for k in args if k not in known]
    if unknown:
        raise ValueError(f"Unknown table option(s): {', '.join(unknown)}")

    modified_args = {k: v for k, v in args.items() if v is not None}

    # Intercept modified args and modify before replacing options:
    # - `table_font_names` should be a list but if given as a string, ensure it is list
    if "table_font_names" in modified_args and isinstance(modified_args["table_font_names"], str):
        modified_args["table_font_names"] = [modified_args["table_font_names"]]

    # - `table_additional_css` should be a list but if given as a string, ensure it is list
    #   Also filter out empty strings to avoid extra newlines in CSS output
    if "table_additional_css" in modified_args and isinstance(
        modified_args["table_additional_css"], str
    ):
        css_val = modified_args["table_additional_css"].strip()
        modified_args["table_additional_css"] = [css_val] if css_val else []

    # - `ihtml_selection_mode` is "single" or "multiple" (or `None`, leaving it as it is)
    selection_mode = modified_args.get("ihtml_selection_mode")
    if selection_mode is not None and selection_mode not in ("single", "multiple"):
        raise ValueError(
            f"The chosen option for `ihtml_selection_mode` ({selection_mode!r}) is invalid. "
            'Use either "single" or "multiple".'
        )

    # - `ihtml_pagination_type` is "numbers", "jump", "simple" or "full"
    pagination_type = modified_args.get("ihtml_pagination_type")
    if pagination_type is not None and pagination_type not in _PAGINATION_TYPES:
        raise ValueError(
            f"The chosen option for `ihtml_pagination_type` ({pagination_type!r}) is invalid. "
            'Use "numbers", "jump", "simple", or "full".'
        )

    # - `ihtml_height` is "auto", a CSS length, or a number of pixels
    height = modified_args.get("ihtml_height")
    if height is not None and not _is_height(height):
        raise ValueError(
            f'The chosen option for `ihtml_height` ({height!r}) is invalid. Use "auto", a CSS '
            'length (e.g., "400px" or "60vh"), or a number of pixels.'
        )

    # Validate and coerce option values based on their declared types
    return {
        k: getattr(options, k)._validate_value(v, option_name=k) for k, v in modified_args.items()
    }


# (R gt's, and "full", which GTI draws as first/previous/next/last)
_PAGINATION_TYPES = ("numbers", "jump", "simple", "full")


def _is_height(value: object) -> bool:
    if isinstance(value, bool):
        return False
    if isinstance(value, (int, float)):
        return value >= 0 and value != float("inf")
    return isinstance(value, str) and (value == "auto" or _CSS_LENGTH.fullmatch(value) is not None)


def opt_footnote_marks(self: GTSelf, marks: str | list[str] = "numbers") -> GTSelf:
    """
    Option to modify the set of footnote marks.

    Footnote marks are numbers by default, which suits most tables. But numbers can be mistaken
    for exponents or part of a value in a table full of figures, and some publications call for
    letters or the traditional symbols. The `opt_footnote_marks()` method chooses the set of marks
    used for the footnotes added with [`tab_footnote()`](`great_tables.GT.tab_footnote`).

    The `marks=` argument takes a keyword or a list of marks. The keywords are `"numbers"` (the
    default: `1`, `2`, `3`, ...), `"letters"` (`a` to `z`), `"LETTERS"` (`A` to `Z`), `"standard"`
    (`*`, `†`, `‡` and `§`) and `"extended"` (the standard four with `‖` and `¶`). A list, like
    `["α", "β", "γ"]`, gives marks of your own, used in order. When a table has more footnotes than
    a set has marks, the marks repeat, doubled and then tripled: the 27th letter mark is `aa`, and
    the fifth standard mark is `**`. Numbers never run out.

    This method is a shortcut for `tab_options(footnotes_marks=)`. The look of the marks (such as
    superscript, bold, or parentheses around them) is set with
    [`opt_footnote_spec()`](`great_tables.GT.opt_footnote_spec`), and the order of the notes in the
    footer with [`opt_footnote_order()`](`great_tables.GT.opt_footnote_order`). The User Guide has
    more on this in [Choosing the Footnote
    Marks](../user-guide/footnotes.qmd#choosing-the-footnote-marks).

    Parameters
    ----------
    marks
        Either a list of strings that will represent the series of marks or a keyword string
        that represents a preset sequence of marks. The valid keywords are: `"numbers"` (for
        numeric marks), `"letters"` and `"LETTERS"` (for lowercase and uppercase alphabetic
        marks), `"standard"` (for a traditional set of four symbol marks), and `"extended"`
        (which adds two more symbols to the standard set).

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Examples
    --------
    Let's make a table with three footnotes, which are marked with numbers by default.

    ```{python}
    from great_tables import GT, exibble, loc

    gt_tbl = (
        GT(exibble[["num", "char", "currency"]].head(4))
        .tab_footnote("A number.", locations=loc.body(columns="num", rows=[0]))
        .tab_footnote("A fruit.", locations=loc.body(columns="char", rows=[1]))
        .tab_footnote("Money.", locations=loc.column_labels(columns="currency"))
    )

    gt_tbl
    ```

    With the `"standard"` keyword, the marks are symbols instead.

    ```{python}
    gt_tbl.opt_footnote_marks(marks="standard")
    ```

    A list of strings gives marks of our own (here, Greek letters), used in order.

    ```{python}
    gt_tbl.opt_footnote_marks(marks=["α", "β", "γ"])
    ```
    """
    # Validate the marks keyword passed in as a string
    if marks is str:
        marks = _utils._match_arg(
            x=cast("str", marks),
            lst=["numbers", "letters", "LETTERS", "standard", "extended"],
        )

    return tab_options(self, footnotes_marks=marks)


def opt_footnote_spec(
    self: GTSelf,
    spec_ref: str | None = None,
    spec_ftr: str | None = None,
) -> GTSelf:
    """
    Option to modify the formatting of footnote marks.

    By default, footnote marks are small italic superscripts, both next to the cell content and in
    front of the notes in the footer. Some style guides want something else: bold marks, marks in
    parentheses at the size of the text, or a period after the mark in the footer. The
    `opt_footnote_spec()` method sets the look of the marks in the table (`spec_ref=`) and in the
    footer (`spec_ftr=`) separately.

    Each spec is a short string of codes: `^` for superscript, `b` for bold, `i` for italic, `()`
    or `[]` for parentheses or square brackets around the mark, and `.` for a period after it. An
    `x` can stand for the mark to make a spec easier to read, so `"(x)"` is the same as `"()"`.
    The default for both is `"^i"`. With `"(x)"`, the mark `1` shows as `(1)` at the baseline;
    with `"[x]."`, it shows as `[1].`; and with `"^b"`, as a bold superscript. Without `^`, the
    mark is at the full size of the text. Any other character raises a `ValueError`, and a spec
    given as `None` is left as it is.

    This method is a shortcut for the `footnotes_spec_ref` and `footnotes_spec_ftr` options of
    [`tab_options()`](`great_tables.GT.tab_options`). The marks themselves (numbers, letters or
    symbols) are chosen with [`opt_footnote_marks()`](`great_tables.GT.opt_footnote_marks`), and
    footnotes are added with [`tab_footnote()`](`great_tables.GT.tab_footnote`).

    Parameters
    ----------
    spec_ref
        A spec string controlling the formatting of inline reference marks (marks that appear
        next to cell content). If `None`, the current setting is unchanged. The default value in
        the options system is `"^i"` (superscript + italic).
    spec_ftr
        A spec string controlling the formatting of footer marks (marks that appear in the
        footnote listing at the bottom of the table). If `None`, the current setting is unchanged.
        The default value in the options system is `"^i"` (superscript + italic).

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Examples
    --------
    Let's create a table with footnotes to demonstrate the spec DSL. We'll use superscript bold
    marks for inline references and superscript italic marks in the footer (the default).

    ```{python}
    from great_tables import GT, loc
    import pandas as pd

    df = pd.DataFrame({"city": ["Paris", "London", "Tokyo"], "pop_m": [2.1, 8.8, 13.9]})

    (
        GT(df)
        .tab_header(title="Major Cities")
        .tab_footnote("2023 estimate", locations=loc.body(columns="pop_m", rows=[0, 1, 2]))
        .tab_footnote("Metropolitan area", locations=loc.column_labels(columns="pop_m"))
        .opt_footnote_spec(spec_ref="^b", spec_ftr="^i")
    )
    ```

    Use parenthesized marks at baseline (no superscript) in both the inline references and the
    footer listing.

    ```{python}
    (
        GT(df)
        .tab_header(title="Major Cities")
        .tab_footnote("2023 estimate", locations=loc.body(columns="pop_m", rows=[0, 1, 2]))
        .tab_footnote("Metropolitan area", locations=loc.column_labels(columns="pop_m"))
        .opt_footnote_spec(spec_ref="(x)", spec_ftr="(x)")
    )
    ```

    Use superscript bold marks inline with bracketed marks and a trailing period in the footer.

    ```{python}
    (
        GT(df)
        .tab_header(title="Major Cities")
        .tab_footnote("2023 estimate", locations=loc.body(columns="pop_m", rows=[0, 1, 2]))
        .tab_footnote("Metropolitan area", locations=loc.column_labels(columns="pop_m"))
        .opt_footnote_spec(spec_ref="^b", spec_ftr="[x].")
    )
    ```
    """
    valid_chars = set("^bi()[].x")

    if spec_ref is not None:
        invalid = set(spec_ref) - valid_chars
        if invalid:
            raise ValueError(
                f"Invalid characters in `spec_ref`: {', '.join(repr(c) for c in sorted(invalid))}. "
                f"Valid characters are: ^, b, i, (, ), [, ], ., x"
            )

    if spec_ftr is not None:
        invalid = set(spec_ftr) - valid_chars
        if invalid:
            raise ValueError(
                f"Invalid characters in `spec_ftr`: {', '.join(repr(c) for c in sorted(invalid))}. "
                f"Valid characters are: ^, b, i, (, ), [, ], ., x"
            )

    kwargs: dict[str, str] = {}
    if spec_ref is not None:
        kwargs["footnotes_spec_ref"] = spec_ref
    if spec_ftr is not None:
        kwargs["footnotes_spec_ftr"] = spec_ftr

    return tab_options(self, **kwargs)


def opt_footnote_order(
    self: GTSelf,
    order: str = "marks_last",
) -> GTSelf:
    """
    Option to modify the ordering of footnotes.

    A table's footer can hold two kinds of footnotes: marked ones, linked by their mark to a cell
    or label, and unmarked ones, general notes added with
    [`tab_footnote()`](`great_tables.GT.tab_footnote`) without `locations=`. The
    `opt_footnote_order()` method sets how the two kinds are arranged in the footer.

    With `"marks_last"` (the default), the unmarked notes come first, so general remarks introduce
    the specific ones. With `"marks_first"`, the marked notes come first. In both, the marked notes
    are listed in mark order, and marks are given in reading order (title first, then the column
    labels, then the body from top to bottom). With `"preserve_order"`, every note is listed in the
    order the `tab_footnote()` calls were made, and the marks are given in that order too, so a
    note added first gets mark `1` wherever its cell is.

    This method is a shortcut for `tab_options(footnotes_order=)`, and an order that isn't one of
    the three raises a `ValueError`. The marks are chosen with
    [`opt_footnote_marks()`](`great_tables.GT.opt_footnote_marks`) and their look with
    [`opt_footnote_spec()`](`great_tables.GT.opt_footnote_spec`).

    Parameters
    ----------
    order
        The ordering mode. One of:

        - `"marks_last"`: unmarked footnotes first, then marked (the default)
        - `"marks_first"`: marked footnotes first, then unmarked
        - `"preserve_order"`: all footnotes in the order they were added

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Examples
    --------
    Let's create a table with both marked and unmarked footnotes to demonstrate the ordering modes.
    With `"marks_first"`, the marked footnotes appear before the unmarked ones.

    ```{python}
    from great_tables import GT, loc
    import pandas as pd

    df = pd.DataFrame({"city": ["Paris", "London"], "pop_m": [2.1, 8.8]})

    (
        GT(df)
        .tab_header(title="Major Cities")
        .tab_footnote("2023 estimate", locations=loc.body(columns="pop_m", rows=[0, 1]))
        .tab_footnote("Rounded to nearest 100k", locations=None)
        .tab_footnote("Source: UN World Urbanization Prospects", locations=None)
        .opt_footnote_order(order="marks_first")
    )
    ```

    With `"preserve_order"`, all footnotes appear in the order they were added, and marks are
    assigned by insertion order rather than visual reading order.

    ```{python}
    (
        GT(df)
        .tab_header(title="Major Cities")
        .tab_footnote("2023 estimate", locations=loc.body(columns="pop_m", rows=[0, 1]))
        .tab_footnote("Source: UN World Urbanization Prospects", locations=None)
        .tab_footnote("City proper only", locations=loc.body(columns="city", rows=[0]))
        .opt_footnote_order(order="preserve_order")
    )
    ```
    """
    order = _utils._match_arg(
        x=order,
        lst=["marks_last", "marks_first", "preserve_order"],
    )

    return tab_options(self, footnotes_order=order)


def opt_row_striping(self: GTSelf, row_striping: bool = True) -> GTSelf:
    """
    Option to add or remove row striping.

    In a wide table with many rows, the eye can slip from one row to the next while following a
    row across. Striping, a light background on every second row, makes each row easier to
    follow. The `opt_row_striping()` method turns striping on (or off, with `row_striping=False`).

    Tables aren't striped by default. With striping on, the second, fourth and every other
    even-numbered body row get the stripe color, `#F4F4F4` unless the
    `row_striping_background_color=` option of [`tab_options()`](`great_tables.GT.tab_options`)
    changes it. The rows are counted through the whole table, so with row groups the striping
    carries on from one group to the next rather than restarting. The row labels in the stub
    aren't striped unless the `row_striping_include_stub=True` option is set too.

    This method is a shortcut for `tab_options(row_striping_include_table_body=)`. To color
    particular rows instead, use [`tab_style()`](`great_tables.GT.tab_style`) with
    [`loc.body()`](`great_tables.loc.body`). The User Guide has more on this in [Stripe the
    Rows](../user-guide/table-options.qmd#stripe-the-rows).

    Parameters
    ----------
    row_striping
        A boolean that indicates whether row striping should be added or removed. Defaults to
        `True`.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Examples
    --------
    Using only a few columns from the `exibble` dataset, let's create a table with a number of
    components added. Following that, we'll add row striping to every second row with the
    `opt_row_striping()` method.

    ```{python}
    from great_tables import GT, exibble, md

    (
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
        .opt_row_striping()
    )
    ```
    """

    return tab_options(self, row_striping_include_table_body=row_striping)


def opt_align_table_header(self: GTSelf, align: str = "center") -> GTSelf:
    """
    Option to align the table header.

    A table header, added with [`tab_header()`](`great_tables.GT.tab_header`), is centered over
    the table by default. A left-aligned title often reads better, though: it lines up with the
    first column and with left-aligned text around the table, as in many reports and
    publications. The `opt_align_table_header()` method sets the alignment of the title and the
    subtitle together.

    The `align=` argument takes `"left"`, `"center"` (the default) or `"right"`, and any other
    value raises a `ValueError`. The alignment is stored with the table's options, so it can be set
    before or after the header is added, and it applies to HTML output (in LaTeX output, the
    header becomes the table's caption).

    This method is a shortcut for `tab_options(heading_align=)`. To align only the title or only
    the subtitle, use [`tab_style()`](`great_tables.GT.tab_style`) with
    `style.text(align="left")` and [`loc.title()`](`great_tables.loc.title`) or
    [`loc.subtitle()`](`great_tables.loc.subtitle`). The User Guide has more on this in [Align
    the Table Header](../user-guide/table-options.qmd#align-the-table-header).

    Parameters
    ----------
    align
        The alignment of the title and subtitle elements in the table header. Options are `"center"`
        (the default), `"left"`, or `"right"`.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Examples
    --------
    Using select columns from the `exibble` dataset, let's create a table with a number of
    components added. Following that, we'll align the header contents (consisting of the title and
    the subtitle) to the left with the `opt_align_table_header()` method.

    ```{python}
    from great_tables import GT, exibble, md

    (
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
      .opt_align_table_header(align="left")
    )
    ```
    """

    align = _utils._match_arg(x=align, lst=["left", "center", "right"])

    return tab_options(self, heading_align=align)


def opt_vertical_padding(self: GTSelf, scale: float = 1.0) -> GTSelf:
    """
    Option to scale the vertical padding of the table.

    The space above and below the text in a table's rows sets how dense the table looks. A table
    with many rows fits better on a page or slide with less of it, and a short table can look more
    relaxed with more. The `opt_vertical_padding()` method changes this space throughout the table
    at once, by scaling it with a single factor.

    The `scale=` factor multiplies the current top and bottom padding of the heading, the column
    labels, the body rows, the row group labels and the source notes. With `scale=0.5`, the body
    rows' default of `8px` becomes `4px` and the heading's `4px` becomes `2px`. Since the factor
    applies to the current values, calls add up: calling `opt_vertical_padding(scale=0.5)` twice
    leaves the body rows at `2px`. The factor must be between `0` and `3`, and the padding values
    being scaled must be in pixels (a value set in other units with
    [`tab_options()`](`great_tables.GT.tab_options`) raises a `ValueError`).

    This method is a shortcut for setting the `heading_padding=`, `column_labels_padding=`,
    `data_row_padding=`, `row_group_padding=` and `source_notes_padding=` options of
    [`tab_options()`](`great_tables.GT.tab_options`), which can also set any of them on its own.
    The space to the left and right of the text is scaled with
    [`opt_horizontal_padding()`](`great_tables.GT.opt_horizontal_padding`). The User Guide has
    more on this in [Reduce or Expand
    Padding](../user-guide/table-options.qmd#reduce-or-expand-padding).

    Parameters
    ----------
    scale
        The factor by which to scale the vertical padding. The default value is `1.0`. A value
        less than `1.0` will reduce the padding, and a value greater than `1.0` will increase the
        padding. The value must be between `0` and `3`.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Examples
    --------
    Using select columns from the `exibble` dataset, let's create a table with a number of
    components added. Following that, we'll scale the vertical padding of the table by a factor of
    `3` using the `opt_vertical_padding()` method.

    ```{python}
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

    gt_tbl.opt_vertical_padding(scale=3)
    ```

    Now that's a tall table! The overall effect of scaling the vertical padding is that the table
    will appear taller and there will be more buffer space between the table elements. A value of
    `3` is pretty extreme and is likely to be too much in most cases, so, feel free to experiment
    with different values when looking to increase the vertical padding.

    Let's go the other way (using a value less than `1`) and try to condense the content vertically
    with a `scale` factor of `0.5`. This will reduce the top and bottom padding globally and make
    the table appear more compact.

    ```{python}
    gt_tbl.opt_vertical_padding(scale=0.5)
    ```

    A value of `0.5` provides a reasonable amount of vertical padding and the table will appear more
    compact. This is useful when space is limited and, in such a situation, this is a practical
    solution to that problem.
    """

    # Stop if `scale` is beyond an acceptable range
    if scale < 0 or scale > 3:
        raise ValueError("`scale` must be a value between `0` and `3`.")

    # Get the parameters from the options that relate to vertical padding
    vertical_padding_params = (
        "heading_padding",
        "column_labels_padding",
        "data_row_padding",
        "row_group_padding",
        "source_notes_padding",
    )

    # Get the current values for the vertical padding parameters
    vertical_padding_vals = (
        self._options.heading_padding.value,
        self._options.column_labels_padding.value,
        self._options.data_row_padding.value,
        self._options.row_group_padding.value,
        self._options.source_notes_padding.value,
    )

    # Multiply each of the padding values by the `scale` factor but strip off the units first
    # then reattach the units after the multiplication
    # TODO: a current limitation is that the padding values must be in pixels and not percentages
    new_vertical_padding_vals = [px(_scaled_px(v, scale)) for v in vertical_padding_vals]

    return tab_options(self, **dict(zip(vertical_padding_params, new_vertical_padding_vals)))


def opt_horizontal_padding(self: GTSelf, scale: float = 1.0) -> GTSelf:
    """
    Option to scale the horizontal padding of the table.

    The space to the left and right of the text in each cell keeps neighboring columns apart. A
    table with many columns may need less of it to fit the page, while a table of short values can
    look cramped without more. The `opt_horizontal_padding()` method changes this space throughout
    the table at once, by scaling it with a single factor.

    The `scale=` factor multiplies the current left and right padding of the heading, the column
    labels, the body cells, the row group labels and the source notes, which are all `5px` by
    default: `scale=0.5` makes them `2.5px` and `scale=2` makes them `10px`. Since the factor
    applies to the current values, calls add up. The factor must be between `0` and `3`, and the
    padding values being scaled must be in pixels (a value set in other units with
    [`tab_options()`](`great_tables.GT.tab_options`) raises a `ValueError`).

    This method is a shortcut for setting the `heading_padding_horizontal=`,
    `column_labels_padding_horizontal=`, `data_row_padding_horizontal=`,
    `row_group_padding_horizontal=` and `source_notes_padding_horizontal=` options of
    [`tab_options()`](`great_tables.GT.tab_options`), which can also set any of them on its own.
    The space above and below the text is scaled with
    [`opt_vertical_padding()`](`great_tables.GT.opt_vertical_padding`), and the widths of
    particular columns are set with [`cols_width()`](`great_tables.GT.cols_width`). The User Guide
    has more on this in [Reduce or Expand
    Padding](../user-guide/table-options.qmd#reduce-or-expand-padding).

    Parameters
    ----------
    scale
        The factor by which to scale the horizontal padding. The default value is `1.0`. A value
        less than `1.0` will reduce the padding, and a value greater than `1.0` will increase the
        padding. The value must be between `0` and `3`.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Examples
    --------
    Using select columns from the `exibble` dataset, let's create a table with a number of
    components added. Following that, we'll scale the horizontal padding of the table by a factor of
    `3` using the `opt_horizontal_padding()` method.

    ```{python}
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

    gt_tbl.opt_horizontal_padding(scale=3)
    ```

    The overall effect of scaling the horizontal padding is that the table will appear wider or
    and there will added buffer space between the table elements. The overall look of the table will
    be more spacious and neighboring pieces of text will be less cramped.

    Let's go the other way and scale the horizontal padding of the table by a factor of `0.5` using
    the `opt_horizontal_padding()` method.

    ```{python}
    gt_tbl.opt_horizontal_padding(scale=0.5)
    ```

    What you get in this case is more condensed text across the horizontal axis. This may not always
    be desired when cells consist mainly of text, but it could be useful when the table is more
    visual and the cells are filled with graphics or other non-textual elements.
    """

    # Stop if `scale` is beyond an acceptable range
    if scale < 0 or scale > 3:
        raise ValueError("`scale` must be a value between `0` and `3`.")

    # Get the parameters from the options that relate to horizontal padding
    horizontal_padding_params = (
        "heading_padding_horizontal",
        "column_labels_padding_horizontal",
        "data_row_padding_horizontal",
        "row_group_padding_horizontal",
        "source_notes_padding_horizontal",
    )

    # Get the current values for the horizontal padding parameters
    horizontal_padding_vals = (
        self._options.heading_padding_horizontal.value,
        self._options.column_labels_padding_horizontal.value,
        self._options.data_row_padding_horizontal.value,
        self._options.row_group_padding_horizontal.value,
        self._options.source_notes_padding_horizontal.value,
    )

    # Multiply each of the padding values by the `scale` factor but strip off the units first
    # then reattach the units after the multiplication
    # TODO: a current limitation is that the padding values must be in pixels and not percentages
    new_horizontal_padding_vals = [px(_scaled_px(v, scale)) for v in horizontal_padding_vals]

    return tab_options(self, **dict(zip(horizontal_padding_params, new_horizontal_padding_vals)))


def opt_all_caps(
    self: GTSelf,
    all_caps: bool = True,
    locations: type[LocColumnLabels | LocRowGroups | LocStub]
    | list[type[LocColumnLabels | LocRowGroups | LocStub]]
    | str
    | list[str]
    | None = None,
) -> GTSelf:
    """
    Option to use all caps in select table locations.

    Small capital letters are a common way to set the labels of a table apart from its data: the
    column labels, row labels and group labels read as headings, while the values stay as they
    are. The `opt_all_caps()` method gives the labels this look without changing their text.

    The labels are shown in uppercase, at 80% of the font size and with a bolder weight; the text
    itself isn't changed, so the column names used to select columns stay the same. By default
    this applies to the column labels, the stub and the row group labels, and `locations=` picks
    some of them, given as the classes [`loc.column_labels`](`great_tables.loc.column_labels`),
    [`loc.stub`](`great_tables.loc.stub`) and [`loc.row_groups`](`great_tables.loc.row_groups`)
    (not called, so `loc.stub` rather than `loc.stub()`). With `all_caps=False`, the three
    locations go back to their regular look, whatever `locations=` says. The location names as
    strings (like `"stub"`) still work but are deprecated.

    This method is a shortcut for setting the `*_text_transform=`, `*_font_size=` and
    `*_font_weight=` options of [`tab_options()`](`great_tables.GT.tab_options`) for the chosen
    locations. To change the case or the font of other parts of the table, use
    [`tab_style()`](`great_tables.GT.tab_style`) with `style.text(transform="uppercase")`. The
    User Guide has more on this in [Make Text ALL
    CAPS](../user-guide/table-options.qmd#make-text-all-caps).

    Parameters
    ----------
    all_caps
        Indicates whether the text transformation to all caps should be performed (`True`, the
        default) or reset to default values (`False`). The reset applies to all three locations,
        whatever is given in `locations=`.

    locations
        Which locations should undergo this text transformation? By default it includes all of
        the `loc.column_labels`, the `loc.stub`, and the `loc.row_groups` locations. However, we
        could just choose one or two of those.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Examples
    --------
    Using select columns from the `exibble` dataset, let's create a table with a number of
    components added. Following that, we'll ensure that all text in the column labels, the stub, and
    in all row groups is transformed to all caps using the `opt_all_caps()` method.

    ```{python}
    from great_tables import GT, exibble, loc, md

    (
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
      .opt_all_caps()
    )
    ```
    `opt_all_caps()` accepts a `locations` parameter that allows us to specify which components
    should be transformed. For example, if we only want to ensure that all text in the stub and all
    row groups is converted to all caps:
    ```{python}
    (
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
      .opt_all_caps(locations=[loc.stub, loc.row_groups])
    )
    ```
    """
    # Importing `great_tables._locations` at the top will cause a circular import error.
    from great_tables._locations import Loc, LocColumnLabels, LocRowGroups, LocStub

    if locations is None:
        locations = [LocColumnLabels, LocStub, LocRowGroups]

    # If providing a single value, normalize it to be in a list
    if not isinstance(locations, list):
        locations = [locations]

    # Support legacy string-based locations for backward compatibility
    _str_to_loc: dict[str, type[Loc]] = {
        "column_labels": LocColumnLabels,
        "stub": LocStub,
        "row_groups": LocRowGroups,
    }

    if any(isinstance(x, str) for x in locations):
        warnings.warn(
            "Using string-based locations in `opt_all_caps()` is deprecated and support will be "
            "removed in a future release. Please use the location classes from `great_tables.loc` "
            "instead (e.g., `loc.column_labels`, `loc.stub`, and `loc.row_groups`).",
            DeprecationWarning,
        )
        invalid = [x for x in locations if isinstance(x, str) and x not in _str_to_loc]
        if invalid:
            raise ValueError(f"Invalid location string: {invalid[0]!r}")
        locations = [_str_to_loc[x] for x in locations]

    # Ensure that all values within `locations` are valid
    # A `try-except` block is needed here because the first argument of `issubclass()` must be a
    # class.
    for location in locations:
        try:
            issubclass(location, Loc)
        except TypeError as exc:
            raise AssertionError(
                "Only `loc.column_labels`, `loc.stub` and `loc.row_groups` are allowed in the locations."
            ) from exc

    # if `all_caps` is False, reset options to default, or, set new options
    # for `locations` selected
    if not all_caps:
        return tab_options(
            self,
            column_labels_font_size="100%",
            column_labels_font_weight="normal",
            column_labels_text_transform="inherit",
            stub_font_size="100%",
            stub_font_weight="initial",
            stub_text_transform="inherit",
            row_group_font_size="100%",
            row_group_font_weight="initial",
            row_group_text_transform="inherit",
        )

    info = [
        (
            LocColumnLabels,
            {
                "column_labels_font_size": "80%",
                "column_labels_font_weight": "bolder",
                "column_labels_text_transform": "uppercase",
            },
        ),
        (
            LocStub,
            {
                "stub_font_size": "80%",
                "stub_font_weight": "bolder",
                "stub_text_transform": "uppercase",
            },
        ),
        (
            LocRowGroups,
            {
                "row_group_font_size": "80%",
                "row_group_font_weight": "bolder",
                "row_group_text_transform": "uppercase",
            },
        ),
    ]
    d = {}
    for location, params in info:
        if location in locations:
            d |= params

    return tab_options(self, **d)


def opt_table_outline(
    self: GTSelf, style: str = "solid", width: str = "3px", color: str = "#D3D3D3"
) -> GTSelf:
    """
    Option to wrap an outline around the entire table.

    By default, a table has lines above and below it but none at its sides, which suits a table
    that sits within running text. When a table stands on its own (in a dashboard, beside other
    tables, or on a slide), a full outline can frame it better. The `opt_table_outline()` method
    draws a line of the same style, width and color on all four sides of the table.

    The `style=` argument takes `"solid"` (the default), `"dashed"`, `"dotted"` or `"none"`, and
    any other value raises a `ValueError`; `"none"` removes the outline on all four sides,
    including the default top and bottom lines. The `width=` argument takes a CSS length, like
    `"4px"` or `"0.25em"`. The defaults draw a solid `3px` line in light gray (`#D3D3D3`), which
    replaces the table's default `2px` top and bottom lines.

    This method is a shortcut for setting the `table_border_*_style=`, `table_border_*_width=` and
    `table_border_*_color=` options of [`tab_options()`](`great_tables.GT.tab_options`) for the
    top, bottom, left and right sides, so `tab_options()` can set a side on its own. Lines inside
    the table are styled with [`tab_style()`](`great_tables.GT.tab_style`) and
    [`style.borders()`](`great_tables.style.borders`). The User Guide has more on this in [Set a
    Table Outline](../user-guide/table-options.qmd#set-a-table-outline).

    Parameters
    ----------
    style
        The style of the table outline. The default value is `"solid"`. The valid values are
        `"solid"`, `"dashed"`, `"dotted"`, and `"none"`.
    width
        The width of the table outline. The default value is `"3px"`. The value can be any CSS
        length, like `"4px"` or `"0.25em"`.
    color
        The color of the table outline, where the default is `"#D3D3D3"`. The value must be either
        a hexadecimal color code or a color name.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Examples
    --------
    Using select columns from the `exibble` dataset, let's create a table with a number of
    components added. Following that, we'll put an outline around the entire table using the
    `opt_table_outline()` method.

    ```{python}
    from great_tables import GT, exibble, md

    (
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
      .opt_table_outline()
    )
    ```
    """

    # Validate the `style` argument
    style = _utils._match_arg(x=style, lst=["solid", "dashed", "dotted", "none"])

    # Create a dictionary of parameters to pass to the `tab_options()` method
    params = {
        "table_border_top_style": style,
        "table_border_bottom_style": style,
        "table_border_left_style": style,
        "table_border_right_style": style,
        "table_border_top_width": width,
        "table_border_bottom_width": width,
        "table_border_left_width": width,
        "table_border_right_width": width,
        "table_border_top_color": color,
        "table_border_bottom_color": color,
        "table_border_left_color": color,
        "table_border_right_color": color,
    }

    # Set the table outline options
    res = tab_options(self=self, **params)

    return res


def opt_table_font(
    self: GTSelf,
    font: str | list[str] | dict[str, str] | GoogleFont | None = None,
    stack: FontStackName | None = None,
    weight: str | float | None = None,
    style: str | None = None,
    add: bool = True,
) -> GTSelf:
    """Options to define font choices for the entire table.

    A table's font does much to set its tone: a serif face suits a formal report, a rounded one a
    friendly dashboard, and a monospaced one a table of code or identifiers. A table can also
    match the fonts of the page or slide it sits in. The `opt_table_font()` method sets the font
    for the whole table, along with its weight and style if you like.

    A table's font is a list of names (a font stack), and the browser uses the first one that's
    available. The names given in `font=` go at the front of the current stack, so the table's
    default fonts (starting with `-apple-system`) remain as fallbacks; with `add=False`, the given
    names replace the stack instead. A font from Google Fonts can be given with
    [`google_font()`](`great_tables.google_font`), which also adds the import that loads it. The
    `stack=` argument replaces the stack with one of the themed stacks of
    [`system_fonts()`](`great_tables.system_fonts`), listed below, made of fonts commonly
    installed on different systems (any `font=` names go in front of it). One of `font=` or
    `stack=` must be given, or a `ValueError` is raised.

    The `weight=` argument applies to the body and the column labels, and `style=` (like
    `"italic"`) to the whole table. These settings are options of the HTML table
    (`table_font_names=`, `table_font_weight=` and `table_font_style=` in
    [`tab_options()`](`great_tables.GT.tab_options`)), so they don't change LaTeX output. To give
    particular parts of the table a different font, use
    [`tab_style()`](`great_tables.GT.tab_style`) with
    [`style.text(font=)`](`great_tables.style.text`). The User Guide has more on this in [Set the
    Table Font](../user-guide/table-options.qmd#set-the-table-font).

    Parameters
    ----------
    font
        One or more font names available on the user's system. This can be provided as a string or
        a list of strings. Alternatively, you can specify font names using the `google_font()`
        helper function. The default value is `None` since you could instead opt to use `stack` to
        define a list of fonts.
    stack
        A name that is representative of a font stack (obtained internally via the
        `system_fonts()` helper function). If provided, this new stack will replace any defined
        fonts and any `font=` values will be prepended.
    style
        An option to modify the text style. Can be one of either `"normal"`, `"italic"`, or
        `"oblique"`.
    weight
        Option to set the weight of the font. Can be a text-based keyword such as `"normal"`,
        `"bold"`, `"lighter"`, `"bolder"`, or, a numeric value between `1` and `1000`. Please note
        that typefaces have varying support for the numeric mapping of weight.
    add
        Should fonts be added to the beginning of any already-defined fonts for the table? By
        default, this is `True` and is recommended since those fonts already present can serve as
        fallbacks when everything specified in `font` is not available. If a `stack=` value is
        provided, then `add` will automatically set to `False`.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Possibilities for the `stack` argument
    --------------------------------------

    There are several themed font stacks available via the
    [`system_fonts()`](`great_tables.system_fonts`) helper function. That function can be used to
    generate all or a segment of a list supplied to the `font=` argument. However, using the
    `stack=` argument with one of the 15 keywords for the font stacks available in
    [`system_fonts()`](`great_tables.system_fonts`), we could be sure that the typeface class will
    work across multiple computer systems. Any of the following keywords can be used with
    `stack=`:

    - `"system-ui"`
    - `"transitional"`
    - `"old-style"`
    - `"humanist"`
    - `"geometric-humanist"`
    - `"classical-humanist"`
    - `"neo-grotesque"`
    - `"monospace-slab-serif"`
    - `"monospace-code"`
    - `"industrial"`
    - `"rounded-sans"`
    - `"slab-serif"`
    - `"antique"`
    - `"didone"`
    - `"handwritten"`

    To see how each of these stacks looks, on your own device and in an example table, see the
    [*Themed Font Stacks*](../user-guide/table-options.qmd#themed-font-stacks) section of the
    **User Guide**.

    Examples
    --------
    Let's use a subset of the `sp500` dataset to create a small table. With `opt_table_font()` we
    can add some preferred font choices for modifying the text of the entire table. Here we'll use
    the `"Superclarendon"` and `"Georgia"` fonts (the second font serves as a fallback).

    ```{python}
    import polars as pl
    from great_tables import GT, data

    sp500_mini = data.pl.sp500.slice(0, 10).drop(["volume", "adj_close"])

    (
        GT(sp500_mini, rowname_col="date")
        .fmt_currency(use_seps=False)
        .opt_table_font(font=["Superclarendon", "Georgia"])
    )
    ```

    In practice, both of these fonts are not likely to be available on all systems. The
    `opt_table_font()` method safeguards against this by prepending the fonts in the `font=` list to
    the existing font stack. This way, if both fonts are not available, the table will fall back to
    using the list of default table fonts. This behavior is controlled by the `add=` argument, which
    is `True` by default.

    With the `sza` dataset we'll create a two-column, eleven-row table. Within `opt_table_font()`,
    the `stack=` argument will be supplied with the "rounded-sans" font stack. This sets up a family
    of fonts with rounded, curved letterforms that should be locally available in different
    computing environments.

    ```{python}
    from great_tables import data

    sza_mini = (
        data.pl.sza
        .filter((pl.col("latitude") == "20") & (pl.col("month") == "jan"))
        .drop_nulls()
        .drop(["latitude", "month"])
    )

    (
        GT(sza_mini)
        .opt_table_font(stack="rounded-sans")
        .opt_all_caps()
    )
    ```
    """

    if font is None and stack is None:
        raise ValueError("Either `font=` or `stack=` must be provided.")

    # Get the existing fonts for the table from the options; we may either prepend to this
    # list or replace it entirely
    existing_fonts = self._options.table_font_names.value

    # If `existing_fonts` is not a list, throw an error
    if not isinstance(existing_fonts, list):  # pragma: no cover
        raise ValueError("The value from `_options.table_font_names` must be a list.")

    res = self

    if font is not None:
        # If font is a string or GoogleFont object, convert to a list
        if isinstance(font, (str, GoogleFont)):
            font: list[str | GoogleFont] = [font]

        if not isinstance(font, Iterable):
            # We need to raise an exception here. Otherwise, if the provided `font` is not iterable,
            # the `for item in font` loop will raise a `TypeError` with a message stating that the
            # object is not iterable.
            raise TypeError(
                "`font=` must be a string/GoogleFont object or a list of strings/GoogleFont objects."
            )

        new_font_list: list[str] = []

        for item in font:
            if isinstance(item, str):
                # Case where list item is a string; here, it's converted to a list
                new_font_list.append(item)

            elif isinstance(item, GoogleFont):
                # Case where the list item is a GoogleFont object
                new_font_list.append(item.get_font_name())

                # Add the Google Font import statement to the internal font imports
                import_stmt = item.make_import_stmt()
                res = res._replace(_google_font_imports=res._google_font_imports.add(import_stmt))

            else:
                raise TypeError(
                    "`font=` must be a string/GoogleFont object or a list of strings/GoogleFont objects."
                )

        font: list[str] = new_font_list

    else:
        font = []

    if stack is not None:
        # Case where value is given to `stack=` and this is a keyword that returns a
        # list of fonts (i.e., the font stack); in this case we combine with `font=` values
        # (if provided) and we *always* replace the existing fonts (`add=` is ignored)
        from great_tables._helpers import system_fonts

        font_stack = system_fonts(name=stack)
        combined_fonts = font + font_stack
    elif add:
        # Case where `font=` is prepended to existing fonts
        combined_fonts = font + existing_fonts
    else:
        # Case where  `font=` replacing existing fonts
        combined_fonts = font

    res = tab_options(res, table_font_names=combined_fonts)

    if weight is not None:
        if isinstance(weight, (int, float)):
            weight = str(round(weight))

        elif not isinstance(weight, str):
            raise TypeError(
                "`weight=` must be a numeric value between 1 and 1000 or a text-based keyword."
            )

        res = tab_options(res, table_font_weight=weight)
        res = tab_options(res, column_labels_font_weight=weight)

    if style is not None:
        res = tab_options(res, table_font_style=style)

    return res


def opt_stylize(
    self: GTSelf, style: int = 1, color: str = "blue", add_row_striping: bool = True
) -> GTSelf:
    """
    Stylize your table with a colorful look.

    Choosing background colors, line colors and line styles that work well together takes time,
    and a table often just needs to look finished and distinct. The `opt_stylize()` method gives a
    table a complete, coordinated look in one call, from a set of premade styles.

    There are six styles, numbered `1` to `6` with `style=`, and they differ mostly in how much of
    the table they color. Some color the column labels or the stub, styles `2`, `4` and `5` put a
    `3px` outline around the table and add vertical lines between the body columns, and all of
    them color the grand summary rows. Each style comes in six colors, chosen with `color=`
    (`"blue"`, the default, `"cyan"`, `"pink"`, `"green"`, `"red"` or `"gray"`), whose tints were
    picked so that text stays readable on them. The body rows are striped as well, unless
    `add_row_striping=False`. A style or a color that isn't one of these raises a `ValueError`.

    The style is a set of options of [`tab_options()`](`great_tables.GT.tab_options`), applied when
    `opt_stylize()` is called: options set before it are replaced, and options set after it (with
    `tab_options()` or another `opt_*()` method) change the style. For a look of your own that can
    be reused across tables, and that can follow light and dark pages, write a
    [`Theme`](`great_tables.Theme`) and apply it with
    [`opt_theme()`](`great_tables.GT.opt_theme`). Examples of the styles are in the [Premade
    Themes](../user-guide/themes.qmd#premade-themes-with-opt_stylize) section of the User Guide.

    Parameters
    ----------
    style
        Six numbered styles are available. Simply provide a number from `1` (the default) to `6` to
        choose a distinct look.
    color
        The color scheme of the table. The default value is `"blue"`. The valid values are `"blue"`,
        `"cyan"`, `"pink"`, `"green"`, `"red"`, and `"gray"`.
    add_row_striping
        An option to enable row striping in the table body for the style chosen.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Examples
    --------
    Using select columns from the `exibble` dataset, let's create a table with a number of
    components added. Following that, we'll apply a predefined style to the table using the
    `opt_stylize()` method.

    ```{python}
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
          .opt_stylize()
        )

    gt_tbl
    ```

    The table has been stylized with the default style and color. The default style is `1` and the
    default color is `"blue"`. The resulting table style is a combination of color and border
    settings that are applied to the table.

    We can modify the overall style and choose a different color theme by providing different values
    to the `style=` and `color=` arguments.

    ```{python}
    gt_tbl.opt_stylize(style=2, color="green")
    ```
    """

    # Validate the `style` and `color` arguments
    if style not in (1, 2, 3, 4, 5, 6):
        raise ValueError("`style` must be an integer value from `1` to `6`.")
    color = _utils._match_arg(x=color, lst=["gray", "blue", "cyan", "pink", "green", "red"])

    # Get the style parameters based on the `style` and `color` arguments
    params = _dict_styles_colors_params[f"{color}-{style}"]

    # Omit keys that are not needed for the `tab_options()` method
    # TODO: the omitted keys are for future use when:
    #  (1) summary rows are implemented
    omit_keys = {
        "summary_row_background_color",
    }

    def dict_omit_keys(dict: dict[str, str], omit_keys: set[str]) -> dict[str, str]:
        return {x: v for x, v in dict.items() if x not in omit_keys}

    params = dict_omit_keys(dict=params, omit_keys=omit_keys)

    mapped_params = StyleMapper(**params).map_all()

    # Add the `add_row_striping` parameter to the `mapped_params` dictionary
    if add_row_striping:
        mapped_params["row_striping_include_table_body"] = True

    if style in (2, 4, 5):
        # For styles 2, 4, and 5 we need to set the border colors and widths

        # Use a dictionary comprehension to generate the border parameters
        directions = ("top", "bottom", "left", "right")
        attributes = ("color", "width", "style")

        border_params: dict[str, str] = {
            f"table_border_{d}_{a}": (
                "#D5D5D5" if a == "color" else "3px" if a == "width" else "solid"
            )
            for d in directions
            for a in attributes
        }

        # Append the border parameters to the `mapped_params` dictionary
        mapped_params.update(border_params)

    # Apply the style parameters to the table using the `tab_options()` method
    res = tab_options(self=self, **mapped_params)

    return res


def opt_css(
    self: GTSelf,
    css: str,
    add: bool = True,
    allow_duplicates: bool = False,
) -> GTSelf:
    """
    Option to add custom CSS for the table.

    The options of [`tab_options()`](`great_tables.GT.tab_options`) cover most of a table's look,
    but not everything CSS can do: a hover effect, a rule for a class added by your own HTML, or a
    change to a part of the table that has no option. The `opt_css()` method adds CSS rules of
    your own to the table's `<style>` element, after the CSS that Great Tables writes, so a rule
    of yours wins over a built-in rule that is just as specific.

    The rules apply to the whole page the table is in, so they should start with the table's ID
    (as in `#one .gt_table`), which keeps them from reaching other tables. Without an ID, the table
    gets a random one each time it's rendered, so set one with `GT(id=)` (or
    [`with_id()`](`great_tables.GT.with_id`)) to have something fixed to write the rules against.
    Each call adds to the CSS from earlier calls, the same CSS isn't added twice (unless
    `allow_duplicates=True`), and `add=False` replaces the earlier CSS. The rules are part of the
    HTML output only, and with `as_raw_html(inline_css=True)` they're inlined like the rest.

    To style particular cells, use [`tab_style()`](`great_tables.GT.tab_style`) with
    [`style.css()`](`great_tables.style.css`), which needs no selectors. The User Guide has more
    on this in [Adding Your Own CSS](../user-guide/table-options.qmd#adding-your-own-css).

    Parameters
    ----------
    css
        The CSS to include as part of the rendered table's `<style>` element.
    add
        If `True`, the default, the CSS is added to any already-defined CSS (typically from
        previous calls of `opt_css()` or `tab_options(table_additional_css=...)`). If this is set to
        `False`, the CSS provided here will replace any previously-stored CSS.
    allow_duplicates
        When this is `False` (the default), the CSS provided here won't be added (provided that
        `add=True`) if it is seen in the already-defined CSS.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that
        we can facilitate method chaining.

    Examples
    --------
    Let's use the `exibble` dataset to create a simple, two-column table (keeping only the `num` and
    `currency` columns). Through use of the `opt_css()` method, we can insert CSS rulesets as a
    string. We need to ensure that the table ID is set explicitly (we've done so here with the ID
    value of `"one"`, setting it up with `GT(id=)`).

    ```{python}
    from great_tables import GT, data
    import polars as pl

    exibble_mini = data.pl.exibble.select(["num", "currency"])

    (
        GT(exibble_mini, id="one")
        .fmt_currency(columns="currency", currency="HKD")
        .fmt_scientific(columns="num")
        .opt_css(
            css='''
            #one .gt_table {
              background-color: skyblue;
            }
            #one .gt_row {
              padding: 20px 30px;
            }
            #one .gt_col_heading {
              text-align: center !important;
            }
            '''
        )
    )
    ```
    """

    # Get the current additional CSS from `_options.table_additional_css`
    existing_additional_css: list[str] = self._options.table_additional_css.value or []

    # Convert CSS to a consistent format by stripping any leading or trailing whitespace
    css = css.strip()

    if not add:
        # If `add=False`, or if `css` is empty, replace the existing CSS
        additional_css = [css] if css else []
    elif not css:
        # If `css` is empty and we are adding CSS, keep the existing CSS
        additional_css = existing_additional_css
    elif not allow_duplicates and css in existing_additional_css:
        # If CSS already exists and we don't allow duplicates, return self
        return self
    else:
        # Add the new CSS to the existing CSS
        additional_css = [*existing_additional_css, css]

    # Use tab_options() to set the additional CSS
    res = tab_options(self, table_additional_css=additional_css)

    return res


def opt_interactive(
    self: GTSelf,
    active: bool = True,
    use_pagination: bool = True,
    use_pagination_info: bool = True,
    use_sorting: bool = True,
    use_search: bool = False,
    use_filters: bool = False,
    use_resizers: bool = False,
    use_highlight: bool = False,
    use_compact_mode: bool = False,
    use_text_wrapping: bool = True,
    use_page_size_select: bool = False,
    page_size_default: int = 10,
    page_size_values: list[int] | None = None,
    pagination_type: str = "numbers",
    height: str | float = "auto",
    selection_mode: str | None = None,
) -> GTSelf:
    """
    Option to enable an interactive table.

    With `opt_interactive()`, a GT table becomes one that readers can browse in the browser: they
    can sort it by its columns, search and filter its rows, and page through them. Everything else
    about the table stays as it is: its formatting, styles, header and footer, stub, row groups,
    spanners and summary rows are all kept, as they'd be in the static table. The interactivity is
    added to the table's own HTML by a small script that comes with it, so no server, internet
    connection, or other library is needed, and the table can be read before (or without) the
    script running. The table is interactive wherever its HTML is shown: in notebooks, in Quarto
    documents, and in HTML files written with
    [`write_raw_html()`](`great_tables.GT.write_raw_html`).

    The options here are those of R gt's `opt_interactive()`, so that a published table can be made
    browsable without changing what it is. For a table that's more of an interface (with filters
    chosen column by column, exports, views that can be saved and shared, pinned and hideable
    columns, and a control bar that brings these together), use [`GTI`](`great_tables.GTI`), or turn
    a finished table into one with [`GTI.from_gt()`](`great_tables.GTI.from_gt`). Both render the
    table with the same engine.

    Each call sets all of the options, so that a later `opt_interactive()` puts back the defaults of
    those it isn't given (`opt_interactive(use_search=True)` followed by
    `opt_interactive(use_filters=True)` has filters, but no search). The table is interactive only
    as HTML: as LaTeX (with [`as_latex()`](`great_tables.GT.as_latex`)), it's the table it would be
    without `opt_interactive()`. A `GTI` table has its `i_` methods instead, and raises an error
    with this one.

    Its tables can be read and set from Python in marimo and in Shiny, Streamlit, Panel and Solara
    apps, as `GTI` tables can (see [*GTI in Python and
    Apps*](../user-guide/gti-in-python-and-apps.qmd)). The [*Making Tables
    Interactive*](../user-guide/interactive-tables.qmd) page of the **User Guide** has more
    examples, and its [*Which One Do I
    Want?*](../user-guide/interactive-tables.qmd#which-one-do-i-want) section says when to use `GTI`
    instead.

    Parameters
    ----------
    active
        Whether to activate interactive mode. Set to `False` to disable while keeping the
        stored options.
    use_pagination
        Whether to paginate rows. Enabled by default.
    use_pagination_info
        Whether to show which rows are on the page, next to the page controls (e.g., "1–10 of 100
        rows").
    use_sorting
        Whether to enable column sorting by clicking the column labels. Columns are sorted by their
        values, not by how they're formatted.
    use_search
        Whether to add a global search box above the table. It searches the text shown in the
        cells.
    use_filters
        Whether readers can filter the rows by each column, with a filter button on its column
        label (the stub and the row group column don't have one). The filter is suited to the
        column's type: a range of numbers or dates, a choice of values for a column with only a few
        of them (or a categorical one), true or false for a boolean column, and text to match for
        the rest.
    use_resizers
        Whether to allow columns to be resized by dragging their edges.
    use_highlight
        Whether to highlight the row under the cursor on hover.
    use_compact_mode
        Whether to use compact row padding to fit more rows on screen.
    use_text_wrapping
        Whether to allow cell text to wrap. When `False`, cell text stays on one line, ending with
        an ellipsis where it doesn't fit.
    use_page_size_select
        Whether to show a dropdown for the user to change the number of rows per page.
    page_size_default
        The default number of rows displayed per page.
    page_size_values
        The list of page-size options available in the page-size dropdown. Defaults to
        `[10, 25, 50, 100]`.
    pagination_type
        The pagination control style. One of `"numbers"` (page number buttons),
        `"simple"` (previous/next only), `"full"` (first/previous/next/last, with the page
        number), or `"jump"` (previous/next, with a box to type the page number in).
    height
        The most the table can be in height. Use `"auto"` (the default) to let the table grow with
        its content, or supply a CSS length (e.g., `"400px"` or `"60vh"`) or a number of pixels to
        limit the height and have the table scroll within it, with its header and column labels
        staying in view.
    selection_mode
        Row selection mode. One of `"single"`, `"multiple"`, or `None` (the default,
        which disables row selection). Rows are selected by clicking them or their checkboxes.
        With `"single"`, selecting a row clears the one selected before; with `"multiple"`,
        Shift-click selects a range of rows, and a checkbox in the column labels selects every
        row that matches the search.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that
        we can facilitate method chaining.

    Examples
    --------
    Using the `exibble` dataset, create an interactive table with search and filtering enabled.

    ```{python}
    from great_tables import GT, exibble

    GT(exibble).opt_interactive(use_search=True, use_filters=True)
    ```
    """
    if page_size_values is None:
        page_size_values = [10, 25, 50, 100]

    res = tab_options(
        self,
        ihtml_active=active,
        ihtml_use_pagination=use_pagination,
        ihtml_use_pagination_info=use_pagination_info,
        ihtml_use_sorting=use_sorting,
        ihtml_use_search=use_search,
        ihtml_use_filters=use_filters,
        ihtml_use_resizers=use_resizers,
        ihtml_use_highlight=use_highlight,
        ihtml_use_compact_mode=use_compact_mode,
        ihtml_use_text_wrapping=use_text_wrapping,
        ihtml_use_page_size_select=use_page_size_select,
        ihtml_page_size_default=page_size_default,
        ihtml_page_size_values=page_size_values,
        ihtml_pagination_type=pagination_type,
        ihtml_height=height,
        ihtml_selection_mode=selection_mode,
    )

    # (`tab_options()` leaves an option given as `None` as it was, but `selection_mode=None` turns
    # selection off, as every other option here is set to the value given)
    if selection_mode is None:
        options = res._options
        selection = replace(options.ihtml_selection_mode, value=None, is_set=True)
        res = res._replace(_options=replace(options, ihtml_selection_mode=selection))

    return res


@dataclass
class StyleMapper:
    table_hlines_color: str
    location_hlines_color: str
    column_labels_background_color: str
    stub_background_color: str
    stub_border_style: str
    stub_border_color: str
    data_hlines_style: str
    data_hlines_color: str
    data_vlines_style: str
    data_vlines_color: str
    row_striping_background_color: str
    grand_summary_row_background_color: str
    # summary_row_background_color: str

    mappings: ClassVar[dict[str, list[str]]] = {
        "table_hlines_color": ["table_border_top_color", "table_border_bottom_color"],
        "location_hlines_color": [
            "heading_border_bottom_color",
            "column_labels_border_top_color",
            "column_labels_border_bottom_color",
            "row_group_border_top_color",
            "row_group_border_bottom_color",
            "table_body_border_top_color",
            "table_body_border_bottom_color",
        ],
        "column_labels_background_color": ["column_labels_background_color"],
        "stub_background_color": ["stub_background_color"],
        "stub_border_style": ["stub_border_style"],
        "stub_border_color": ["stub_border_color"],
        "data_hlines_style": ["table_body_hlines_style"],
        "data_hlines_color": ["table_body_hlines_color"],
        "data_vlines_style": ["table_body_vlines_style"],
        "data_vlines_color": ["table_body_vlines_color"],
        "row_striping_background_color": ["row_striping_background_color"],
        "grand_summary_row_background_color": ["grand_summary_row_background_color"],
        # "summary_row_background_color": ["summary_row_background_color"],
    }

    def map_entry(self, name: str) -> dict[str, list[str]]:
        return {k: getattr(self, name) for k in self.mappings[name]}

    def map_all(self) -> dict[str, list[str]]:
        items: dict[str, list[str]] = {}
        for field in fields(self):
            items.update(self.map_entry(field.name))
        return items


_dict_styles_colors_params = {
    "gray-1": {
        "table_hlines_color": "#000000",
        "location_hlines_color": "#5F5F5F",
        "column_labels_background_color": "#FFFFFF",
        "stub_background_color": "#5F5F5F",
        "stub_border_style": "solid",
        "stub_border_color": "#5F5F5F",
        "data_hlines_style": "none",
        "data_hlines_color": "#D5D5D5",
        "data_vlines_style": "none",
        "data_vlines_color": "#D5D5D5",
        "summary_row_background_color": "#FFFFFF",
        "grand_summary_row_background_color": "#D5D5D5",
        "row_striping_background_color": "#F4F4F4",
    },
    "blue-1": {
        "table_hlines_color": "#004D80",
        "location_hlines_color": "#0076BA",
        "column_labels_background_color": "#FFFFFF",
        "stub_background_color": "#0076BA",
        "stub_border_style": "solid",
        "stub_border_color": "#0076BA",
        "data_hlines_style": "none",
        "data_hlines_color": "#89D3FE",
        "data_vlines_style": "none",
        "data_vlines_color": "#89D3FE",
        "summary_row_background_color": "#FFFFFF",
        "grand_summary_row_background_color": "#89D3FE",
        "row_striping_background_color": "#F4F4F4",
    },
    "cyan-1": {
        "table_hlines_color": "#016763",
        "location_hlines_color": "#01837B",
        "column_labels_background_color": "#FFFFFF",
        "stub_background_color": "#01837B",
        "stub_border_style": "solid",
        "stub_border_color": "#01837B",
        "data_hlines_style": "none",
        "data_hlines_color": "#A5FEF2",
        "data_vlines_style": "none",
        "data_vlines_color": "#A5FEF2",
        "summary_row_background_color": "#FFFFFF",
        "grand_summary_row_background_color": "#A5FEF2",
        "row_striping_background_color": "#F4F4F4",
    },
    "pink-1": {
        "table_hlines_color": "#99195F",
        "location_hlines_color": "#CB2A7B",
        "column_labels_background_color": "#FFFFFF",
        "stub_background_color": "#CB2A7B",
        "stub_border_style": "solid",
        "stub_border_color": "#CB2A7B",
        "data_hlines_style": "none",
        "data_hlines_color": "#FFC6E3",
        "data_vlines_style": "none",
        "data_vlines_color": "#FFC6E3",
        "summary_row_background_color": "#FFFFFF",
        "grand_summary_row_background_color": "#FFC6E3",
        "row_striping_background_color": "#F4F4F4",
    },
    "green-1": {
        "table_hlines_color": "#027101",
        "location_hlines_color": "#038901",
        "column_labels_background_color": "#FFFFFF",
        "stub_background_color": "#038901",
        "stub_border_style": "solid",
        "stub_border_color": "#038901",
        "data_hlines_style": "none",
        "data_hlines_color": "#CAFFAF",
        "data_vlines_style": "none",
        "data_vlines_color": "#CAFFAF",
        "summary_row_background_color": "#FFFFFF",
        "grand_summary_row_background_color": "#CAFFAF",
        "row_striping_background_color": "#F4F4F4",
    },
    "red-1": {
        "table_hlines_color": "#A81600",
        "location_hlines_color": "#E4220C",
        "column_labels_background_color": "#FFFFFF",
        "stub_background_color": "#E4220C",
        "stub_border_style": "solid",
        "stub_border_color": "#E4220C",
        "data_hlines_style": "none",
        "data_hlines_color": "#FFCCC7",
        "data_vlines_style": "none",
        "data_vlines_color": "#FFCCC7",
        "summary_row_background_color": "#FFFFFF",
        "grand_summary_row_background_color": "#FFCCC7",
        "row_striping_background_color": "#F4F4F4",
    },
    "gray-2": {
        "table_hlines_color": "#D5D5D5",
        "location_hlines_color": "#D5D5D5",
        "column_labels_background_color": "#000000",
        "stub_background_color": "#FFFFFF",
        "stub_border_style": "solid",
        "stub_border_color": "#5F5F5F",
        "data_hlines_style": "solid",
        "data_hlines_color": "#D5D5D5",
        "data_vlines_style": "solid",
        "data_vlines_color": "#D5D5D5",
        "summary_row_background_color": "#D5D5D5",
        "grand_summary_row_background_color": "#929292",
        "row_striping_background_color": "#F4F4F4",
    },
    "blue-2": {
        "table_hlines_color": "#D5D5D5",
        "location_hlines_color": "#D5D5D5",
        "column_labels_background_color": "#004D80",
        "stub_background_color": "#FFFFFF",
        "stub_border_style": "solid",
        "stub_border_color": "#5F5F5F",
        "data_hlines_style": "solid",
        "data_hlines_color": "#89D3FE",
        "data_vlines_style": "solid",
        "data_vlines_color": "#89D3FE",
        "summary_row_background_color": "#89D3FE",
        "grand_summary_row_background_color": "#00A1FF",
        "row_striping_background_color": "#F4F4F4",
    },
    "cyan-2": {
        "table_hlines_color": "#D5D5D5",
        "location_hlines_color": "#D5D5D5",
        "column_labels_background_color": "#016763",
        "stub_background_color": "#FFFFFF",
        "stub_border_style": "solid",
        "stub_border_color": "#5F5F5F",
        "data_hlines_style": "solid",
        "data_hlines_color": "#A5FEF2",
        "data_vlines_style": "solid",
        "data_vlines_color": "#A5FEF2",
        "summary_row_background_color": "#A5FEF2",
        "grand_summary_row_background_color": "#7FE9DB",
        "row_striping_background_color": "#F4F4F4",
    },
    "pink-2": {
        "table_hlines_color": "#D5D5D5",
        "location_hlines_color": "#D5D5D5",
        "column_labels_background_color": "#99195F",
        "stub_background_color": "#FFFFFF",
        "stub_border_style": "solid",
        "stub_border_color": "#5F5F5F",
        "data_hlines_style": "solid",
        "data_hlines_color": "#FFC6E3",
        "data_vlines_style": "solid",
        "data_vlines_color": "#FFC6E3",
        "summary_row_background_color": "#FFC6E3",
        "grand_summary_row_background_color": "#EF5FA7",
        "row_striping_background_color": "#F4F4F4",
    },
    "green-2": {
        "table_hlines_color": "#D5D5D5",
        "location_hlines_color": "#D5D5D5",
        "column_labels_background_color": "#027101",
        "stub_background_color": "#FFFFFF",
        "stub_border_style": "solid",
        "stub_border_color": "#5F5F5F",
        "data_hlines_style": "solid",
        "data_hlines_color": "#CAFFAF",
        "data_vlines_style": "solid",
        "data_vlines_color": "#CAFFAF",
        "summary_row_background_color": "#CAFFAF",
        "grand_summary_row_background_color": "#89FD61",
        "row_striping_background_color": "#F4F4F4",
    },
    "red-2": {
        "table_hlines_color": "#D5D5D5",
        "location_hlines_color": "#D5D5D5",
        "column_labels_background_color": "#A81600",
        "stub_background_color": "#FFFFFF",
        "stub_border_style": "solid",
        "stub_border_color": "#5F5F5F",
        "data_hlines_style": "solid",
        "data_hlines_color": "#FFCCC7",
        "data_vlines_style": "solid",
        "data_vlines_color": "#FFCCC7",
        "summary_row_background_color": "#FFCCC7",
        "grand_summary_row_background_color": "#FF644E",
        "row_striping_background_color": "#F4F4F4",
    },
    "gray-3": {
        "table_hlines_color": "#929292",
        "location_hlines_color": "#929292",
        "column_labels_background_color": "#000000",
        "stub_background_color": "#D5D5D5",
        "stub_border_style": "none",
        "stub_border_color": "#FFFFFF",
        "data_hlines_style": "dashed",
        "data_hlines_color": "#929292",
        "data_vlines_style": "none",
        "data_vlines_color": "#929292",
        "summary_row_background_color": "#FFFFFF",
        "grand_summary_row_background_color": "#D5D5D5",
        "row_striping_background_color": "#F4F4F4",
    },
    "blue-3": {
        "table_hlines_color": "#929292",
        "location_hlines_color": "#929292",
        "column_labels_background_color": "#004D80",
        "stub_background_color": "#D5D5D5",
        "stub_border_style": "none",
        "stub_border_color": "#FFFFFF",
        "data_hlines_style": "dashed",
        "data_hlines_color": "#929292",
        "data_vlines_style": "none",
        "data_vlines_color": "#929292",
        "summary_row_background_color": "#FFFFFF",
        "grand_summary_row_background_color": "#D5D5D5",
        "row_striping_background_color": "#F4F4F4",
    },
    "cyan-3": {
        "table_hlines_color": "#929292",
        "location_hlines_color": "#929292",
        "column_labels_background_color": "#016763",
        "stub_background_color": "#D5D5D5",
        "stub_border_style": "none",
        "stub_border_color": "#FFFFFF",
        "data_hlines_style": "dashed",
        "data_hlines_color": "#929292",
        "data_vlines_style": "none",
        "data_vlines_color": "#929292",
        "summary_row_background_color": "#FFFFFF",
        "grand_summary_row_background_color": "#D5D5D5",
        "row_striping_background_color": "#F4F4F4",
    },
    "pink-3": {
        "table_hlines_color": "#929292",
        "location_hlines_color": "#929292",
        "column_labels_background_color": "#99195F",
        "stub_background_color": "#D5D5D5",
        "stub_border_style": "none",
        "stub_border_color": "#FFFFFF",
        "data_hlines_style": "dashed",
        "data_hlines_color": "#929292",
        "data_vlines_style": "none",
        "data_vlines_color": "#929292",
        "summary_row_background_color": "#FFFFFF",
        "grand_summary_row_background_color": "#D5D5D5",
        "row_striping_background_color": "#F4F4F4",
    },
    "green-3": {
        "table_hlines_color": "#929292",
        "location_hlines_color": "#929292",
        "column_labels_background_color": "#027101",
        "stub_background_color": "#D5D5D5",
        "stub_border_style": "none",
        "stub_border_color": "#FFFFFF",
        "data_hlines_style": "dashed",
        "data_hlines_color": "#929292",
        "data_vlines_style": "none",
        "data_vlines_color": "#929292",
        "summary_row_background_color": "#FFFFFF",
        "grand_summary_row_background_color": "#D5D5D5",
        "row_striping_background_color": "#F4F4F4",
    },
    "red-3": {
        "table_hlines_color": "#929292",
        "location_hlines_color": "#929292",
        "column_labels_background_color": "#A81600",
        "stub_background_color": "#D5D5D5",
        "stub_border_style": "none",
        "stub_border_color": "#FFFFFF",
        "data_hlines_style": "dashed",
        "data_hlines_color": "#929292",
        "data_vlines_style": "none",
        "data_vlines_color": "#929292",
        "summary_row_background_color": "#FFFFFF",
        "grand_summary_row_background_color": "#D5D5D5",
        "row_striping_background_color": "#F4F4F4",
    },
    "gray-4": {
        "table_hlines_color": "#D5D5D5",
        "location_hlines_color": "#D5D5D5",
        "column_labels_background_color": "#5F5F5F",
        "stub_background_color": "#929292",
        "stub_border_style": "dashed",
        "stub_border_color": "#D5D5D5",
        "data_hlines_style": "dashed",
        "data_hlines_color": "#D5D5D5",
        "data_vlines_style": "dashed",
        "data_vlines_color": "#D5D5D5",
        "summary_row_background_color": "#FFFFFF",
        "grand_summary_row_background_color": "#5F5F5F",
        "row_striping_background_color": "#F4F4F4",
    },
    "blue-4": {
        "table_hlines_color": "#D5D5D5",
        "location_hlines_color": "#D5D5D5",
        "column_labels_background_color": "#0076BA",
        "stub_background_color": "#929292",
        "stub_border_style": "dashed",
        "stub_border_color": "#D5D5D5",
        "data_hlines_style": "dashed",
        "data_hlines_color": "#D5D5D5",
        "data_vlines_style": "dashed",
        "data_vlines_color": "#D5D5D5",
        "summary_row_background_color": "#FFFFFF",
        "grand_summary_row_background_color": "#0076BA",
        "row_striping_background_color": "#F4F4F4",
    },
    "cyan-4": {
        "table_hlines_color": "#D5D5D5",
        "location_hlines_color": "#D5D5D5",
        "column_labels_background_color": "#01837B",
        "stub_background_color": "#929292",
        "stub_border_style": "dashed",
        "stub_border_color": "#D5D5D5",
        "data_hlines_style": "dashed",
        "data_hlines_color": "#D5D5D5",
        "data_vlines_style": "dashed",
        "data_vlines_color": "#D5D5D5",
        "summary_row_background_color": "#FFFFFF",
        "grand_summary_row_background_color": "#01837B",
        "row_striping_background_color": "#F4F4F4",
    },
    "pink-4": {
        "table_hlines_color": "#D5D5D5",
        "location_hlines_color": "#D5D5D5",
        "column_labels_background_color": "#CB2A7B",
        "stub_background_color": "#929292",
        "stub_border_style": "dashed",
        "stub_border_color": "#D5D5D5",
        "data_hlines_style": "dashed",
        "data_hlines_color": "#D5D5D5",
        "data_vlines_style": "dashed",
        "data_vlines_color": "#D5D5D5",
        "summary_row_background_color": "#FFFFFF",
        "grand_summary_row_background_color": "#CB2A7B",
        "row_striping_background_color": "#F4F4F4",
    },
    "green-4": {
        "table_hlines_color": "#D5D5D5",
        "location_hlines_color": "#D5D5D5",
        "column_labels_background_color": "#038901",
        "stub_background_color": "#929292",
        "stub_border_style": "dashed",
        "stub_border_color": "#D5D5D5",
        "data_hlines_style": "dashed",
        "data_hlines_color": "#D5D5D5",
        "data_vlines_style": "dashed",
        "data_vlines_color": "#D5D5D5",
        "summary_row_background_color": "#FFFFFF",
        "grand_summary_row_background_color": "#038901",
        "row_striping_background_color": "#F4F4F4",
    },
    "red-4": {
        "table_hlines_color": "#D5D5D5",
        "location_hlines_color": "#D5D5D5",
        "column_labels_background_color": "#E4220C",
        "stub_background_color": "#929292",
        "stub_border_style": "dashed",
        "stub_border_color": "#D5D5D5",
        "data_hlines_style": "dashed",
        "data_hlines_color": "#D5D5D5",
        "data_vlines_style": "dashed",
        "data_vlines_color": "#D5D5D5",
        "summary_row_background_color": "#FFFFFF",
        "grand_summary_row_background_color": "#E4220C",
        "row_striping_background_color": "#F4F4F4",
    },
    "gray-5": {
        "table_hlines_color": "#D5D5D5",
        "location_hlines_color": "#D5D5D5",
        "column_labels_background_color": "#000000",
        "stub_background_color": "#929292",
        "stub_border_style": "solid",
        "stub_border_color": "#D5D5D5",
        "data_hlines_style": "solid",
        "data_hlines_color": "#D5D5D5",
        "data_vlines_style": "solid",
        "data_vlines_color": "#D5D5D5",
        "summary_row_background_color": "#5F5F5F",
        "grand_summary_row_background_color": "#929292",
        "row_striping_background_color": "#F4F4F4",
    },
    "blue-5": {
        "table_hlines_color": "#D5D5D5",
        "location_hlines_color": "#D5D5D5",
        "column_labels_background_color": "#004D80",
        "stub_background_color": "#929292",
        "stub_border_style": "solid",
        "stub_border_color": "#D5D5D5",
        "data_hlines_style": "solid",
        "data_hlines_color": "#D5D5D5",
        "data_vlines_style": "solid",
        "data_vlines_color": "#D5D5D5",
        "summary_row_background_color": "#5F5F5F",
        "grand_summary_row_background_color": "#929292",
        "row_striping_background_color": "#F4F4F4",
    },
    "cyan-5": {
        "table_hlines_color": "#D5D5D5",
        "location_hlines_color": "#D5D5D5",
        "column_labels_background_color": "#016763",
        "stub_background_color": "#929292",
        "stub_border_style": "solid",
        "stub_border_color": "#D5D5D5",
        "data_hlines_style": "solid",
        "data_hlines_color": "#D5D5D5",
        "data_vlines_style": "solid",
        "data_vlines_color": "#D5D5D5",
        "summary_row_background_color": "#5F5F5F",
        "grand_summary_row_background_color": "#929292",
        "row_striping_background_color": "#F4F4F4",
    },
    "pink-5": {
        "table_hlines_color": "#D5D5D5",
        "location_hlines_color": "#D5D5D5",
        "column_labels_background_color": "#99195F",
        "stub_background_color": "#929292",
        "stub_border_style": "solid",
        "stub_border_color": "#D5D5D5",
        "data_hlines_style": "solid",
        "data_hlines_color": "#D5D5D5",
        "data_vlines_style": "solid",
        "data_vlines_color": "#D5D5D5",
        "summary_row_background_color": "#5F5F5F",
        "grand_summary_row_background_color": "#929292",
        "row_striping_background_color": "#F4F4F4",
    },
    "green-5": {
        "table_hlines_color": "#D5D5D5",
        "location_hlines_color": "#D5D5D5",
        "column_labels_background_color": "#027101",
        "stub_background_color": "#929292",
        "stub_border_style": "solid",
        "stub_border_color": "#D5D5D5",
        "data_hlines_style": "solid",
        "data_hlines_color": "#D5D5D5",
        "data_vlines_style": "solid",
        "data_vlines_color": "#D5D5D5",
        "summary_row_background_color": "#5F5F5F",
        "grand_summary_row_background_color": "#929292",
        "row_striping_background_color": "#F4F4F4",
    },
    "red-5": {
        "table_hlines_color": "#D5D5D5",
        "location_hlines_color": "#D5D5D5",
        "column_labels_background_color": "#A81600",
        "stub_background_color": "#929292",
        "stub_border_style": "solid",
        "stub_border_color": "#D5D5D5",
        "data_hlines_style": "solid",
        "data_hlines_color": "#D5D5D5",
        "data_vlines_style": "solid",
        "data_vlines_color": "#D5D5D5",
        "summary_row_background_color": "#5F5F5F",
        "grand_summary_row_background_color": "#929292",
        "row_striping_background_color": "#F4F4F4",
    },
    "gray-6": {
        "table_hlines_color": "#5F5F5F",
        "location_hlines_color": "#5F5F5F",
        "column_labels_background_color": "#5F5F5F",
        "stub_background_color": "#D5D5D5",
        "stub_border_style": "solid",
        "stub_border_color": "#D5D5D5",
        "data_hlines_style": "none",
        "data_hlines_color": "#D5D5D5",
        "data_vlines_style": "none",
        "data_vlines_color": "#D5D5D5",
        "summary_row_background_color": "#FFFFFF",
        "grand_summary_row_background_color": "#D5D5D5",
        "row_striping_background_color": "#F4F4F4",
    },
    "blue-6": {
        "table_hlines_color": "#5F5F5F",
        "location_hlines_color": "#5F5F5F",
        "column_labels_background_color": "#0076BA",
        "stub_background_color": "#89D3FE",
        "stub_border_style": "solid",
        "stub_border_color": "#D5D5D5",
        "data_hlines_style": "none",
        "data_hlines_color": "#D5D5D5",
        "data_vlines_style": "none",
        "data_vlines_color": "#D5D5D5",
        "summary_row_background_color": "#FFFFFF",
        "grand_summary_row_background_color": "#D5D5D5",
        "row_striping_background_color": "#EDF7FC",
    },
    "cyan-6": {
        "table_hlines_color": "#5F5F5F",
        "location_hlines_color": "#5F5F5F",
        "column_labels_background_color": "#01837B",
        "stub_background_color": "#A5FEF2",
        "stub_border_style": "solid",
        "stub_border_color": "#D5D5D5",
        "data_hlines_style": "none",
        "data_hlines_color": "#D5D5D5",
        "data_vlines_style": "none",
        "data_vlines_color": "#D5D5D5",
        "summary_row_background_color": "#FFFFFF",
        "grand_summary_row_background_color": "#D5D5D5",
        "row_striping_background_color": "#EBFBF9",
    },
    "pink-6": {
        "table_hlines_color": "#5F5F5F",
        "location_hlines_color": "#5F5F5F",
        "column_labels_background_color": "#CB2A7B",
        "stub_background_color": "#FFC6E3",
        "stub_border_style": "solid",
        "stub_border_color": "#D5D5D5",
        "data_hlines_style": "none",
        "data_hlines_color": "#D5D5D5",
        "data_vlines_style": "none",
        "data_vlines_color": "#D5D5D5",
        "summary_row_background_color": "#FFFFFF",
        "grand_summary_row_background_color": "#D5D5D5",
        "row_striping_background_color": "#FCF2F7",
    },
    "green-6": {
        "table_hlines_color": "#5F5F5F",
        "location_hlines_color": "#5F5F5F",
        "column_labels_background_color": "#038901",
        "stub_background_color": "#CAFFAF",
        "stub_border_style": "solid",
        "stub_border_color": "#D5D5D5",
        "data_hlines_style": "none",
        "data_hlines_color": "#D5D5D5",
        "data_vlines_style": "none",
        "data_vlines_color": "#D5D5D5",
        "summary_row_background_color": "#FFFFFF",
        "grand_summary_row_background_color": "#D5D5D5",
        "row_striping_background_color": "#EDF6E8",
    },
    "red-6": {
        "table_hlines_color": "#5F5F5F",
        "location_hlines_color": "#5F5F5F",
        "column_labels_background_color": "#E4220C",
        "stub_background_color": "#FFCCC7",
        "stub_border_style": "solid",
        "stub_border_color": "#D5D5D5",
        "data_hlines_style": "none",
        "data_hlines_color": "#D5D5D5",
        "data_vlines_style": "none",
        "data_vlines_color": "#D5D5D5",
        "summary_row_background_color": "#FFFFFF",
        "grand_summary_row_background_color": "#D5D5D5",
        "row_striping_background_color": "#FEEDEC",
    },
}
