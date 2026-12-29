from __future__ import annotations

import re
import warnings
from typing import TYPE_CHECKING, Any

# Main gt imports ----
from ._body import body_reassemble
from ._boxhead import (
    cols_align,
    cols_align_decimal,
    cols_label,
    cols_label_rotate,
    cols_label_with,
)
from ._cols_merge import perform_col_merge
from ._data_color import data_color
from ._describe import describe
from ._export import as_image, as_latex, as_raw_html, gtsave, save, show, write_raw_html
from ._footnotes import tab_footnote
from ._formats import (
    fmt,
    fmt_auto,
    fmt_bytes,
    fmt_chem,
    fmt_currency,
    fmt_date,
    fmt_datetime,
    fmt_duration,
    fmt_email,
    fmt_engineering,
    fmt_flag,
    fmt_fraction,
    fmt_icon,
    fmt_image,
    fmt_index,
    fmt_integer,
    fmt_markdown,
    fmt_nanoplot,
    fmt_number,
    fmt_number_si,
    fmt_partsper,
    fmt_passthrough,
    fmt_percent,
    fmt_roman,
    fmt_scientific,
    fmt_tf,
    fmt_time,
    fmt_units,
    fmt_url,
)
from ._from_markdown import from_markdown
from ._gridwell import as_gridwell
from ._gt_data import GTData
from ._heading import tab_header
from ._helpers import random_id
from ._html import html_escape
from ._locale import page_lang
from ._locations import (
    LocBody,
    LocColumnLabels,
    LocRowGroups,
    LocStub,
    _resolve_body,
    _resolve_column_labels,
    _resolve_row_groups,
    resolve_stub_cells,
)
from ._markdown import as_markdown
from ._modify_rows import (
    grand_summary_rows,
    row_group_order,
    summary_rows,
    tab_stub,
    with_id,
    with_locale,
)
from ._options import (
    opt_align_table_header,
    opt_all_caps,
    opt_css,
    opt_footnote_marks,
    opt_footnote_order,
    opt_footnote_spec,
    opt_horizontal_padding,
    opt_interactive,
    opt_row_striping,
    opt_stylize,
    opt_table_font,
    opt_table_outline,
    opt_vertical_padding,
    tab_options,
)
from ._pipe import pipe
from ._render import infer_render_env_defaults
from ._render_checks import _render_check
from ._rm import rm_footnotes, rm_header, rm_source_notes, rm_spanners, rm_stubhead
from ._shared_css import opt_shared_css
from ._source_notes import tab_source_note
from ._spanners import (
    cols_hide,
    cols_merge,
    cols_merge_n_pct,
    cols_merge_range,
    cols_merge_uncert,
    cols_move,
    cols_move_to_end,
    cols_move_to_start,
    cols_reorder,
    cols_unhide,
    cols_width,
    tab_spanner,
    tab_spanner_delim,
    tab_spanner_label_with,
)
from ._spec import from_spec, record_calls, to_spec
from ._stub import reorder_stub_df
from ._stubhead import tab_stubhead
from ._substitution import sub_large_vals, sub_missing, sub_small_vals, sub_values, sub_zero
from ._tab_create_modify import (
    tab_style,
    tab_style_body,
    text_case_match,
    text_case_when,
    text_replace,
    text_transform,
)
from ._tab_stub_indent import tab_stub_indent
from ._tbl_data import _get_cell, _set_cells, n_rows
from ._terminal import as_text
from ._theme import color_scheme_style_attr, opt_theme, render_mode, resolve_options, uses_variables
from ._utils import _fill_null_cells, _migrate_unformatted_to_output
from ._utils_render_html import (
    _get_table_aria_attrs,
    _get_table_defs,
    create_body_component_h,
    create_columns_component_h,
    create_footer_component_h,
    create_heading_component_h,
)

if TYPE_CHECKING:
    from typing_extensions import Self

    from ._gt_data import Body, Boxhead, Stub
    from ._helpers import BaseText
    from ._locations import CellPos

__all__ = ["GT"]


# =============================================================================
# Helper for text transforms
# =============================================================================
def _apply_text_transforms(data: GT, body: Body, context: str = "html") -> Body:
    """Apply all registered text transforms to the body cells."""
    from ._tbl_data import is_na

    if not data._transforms:
        return body

    for transform in data._transforms:
        loc = transform.loc
        fn = transform.fn

        if isinstance(loc, LocBody):
            positions = _resolve_body(loc, data)
            cells = []
            for pos in positions:
                cell_value = _get_cell(body.body, pos.row, pos.colname)
                # If the cell is NA (unformatted), fall back to the raw data value
                if is_na(body.body, cell_value):
                    cell_value = _get_cell(data._tbl_data, pos.row, pos.colname)
                    if is_na(data._tbl_data, cell_value):
                        continue
                cells.append((pos, str(cell_value)))

            if transform.per_column:
                by_column: dict[str, list[tuple[CellPos, str]]] = {}
                for pos, value in cells:
                    by_column.setdefault(pos.colname, []).append((pos, value))
                cells = [
                    (pos, new_value)
                    for col_cells in by_column.values()
                    for (pos, _), new_value in zip(
                        col_cells, fn([value for _, value in col_cells], context=context)
                    )
                ]
            else:
                cells = [(pos, fn(value)) for pos, value in cells]

            # The transformed values of each column, set one column at a time
            new_values: dict[str, dict[int, str]] = {}
            for pos, new_value in cells:
                new_values.setdefault(pos.colname, {})[pos.row] = new_value

            for col, values in new_values.items():
                body.body = _set_cells(body.body, col, values)

    return body


def _apply_text_transforms_stub(data: GT, stub: Stub, body: Body) -> tuple[Stub, Body]:
    """Apply text transforms targeting loc.stub() and loc.row_groups()."""

    from ._gt_data import GroupRows, Stub
    from ._tbl_data import is_na

    if not data._transforms:
        return stub, body

    for transform in data._transforms:
        loc = transform.loc
        fn = transform.fn

        if isinstance(loc, LocStub):
            # Apply the transform to every stub column (all levels of a multi-col stub), or to the
            # columns given in `loc.stub(columns=)`
            stub_cols = [col.var for col in data._boxhead._get_stub_columns()]
            if not stub_cols:
                continue

            cells = [
                (row_idx, stub_col)
                for row_idx, col in resolve_stub_cells(loc, data)
                for stub_col in (stub_cols if col is None else [col])
            ]

            # The transformed values of each column, set one column at a time (no cell is given twice)
            new_values: dict[str, dict[int, str]] = {}
            for row_idx, stub_col in cells:
                cell_value = _get_cell(body.body, row_idx, stub_col)
                if is_na(body.body, cell_value):
                    cell_value = _get_cell(data._tbl_data, row_idx, stub_col)
                    if is_na(data._tbl_data, cell_value):
                        continue
                new_values.setdefault(stub_col, {})[row_idx] = fn(str(cell_value))

            for col, values in new_values.items():
                body.body = _set_cells(body.body, col, values)

        elif isinstance(loc, LocRowGroups):
            resolved_groups = _resolve_row_groups(loc, data)
            new_group_rows = []
            for group_row in stub.group_rows:
                if group_row.group_id in resolved_groups:
                    label = group_row.defaulted_label()
                    if label is None:
                        # A missing group has a blank heading, so there is no text to transform
                        new_group_rows.append(group_row)
                        continue
                    new_group_rows.append(group_row.with_group_label(fn(str(label))))
                else:
                    new_group_rows.append(group_row)
            stub = Stub(stub.rows, GroupRows(new_group_rows))

    return stub, body


def _apply_text_transforms_boxhead(data: GT) -> Boxhead:
    """Apply text transforms targeting loc.column_labels()."""
    from ._gt_data import Boxhead
    from ._text import BaseText

    boxhead = data._boxhead

    if not data._transforms:
        return boxhead

    for transform in data._transforms:
        loc = transform.loc
        fn = transform.fn

        if isinstance(loc, LocColumnLabels):
            resolved_cols = _resolve_column_labels(loc, data)
            col_names = {name for name, _ in resolved_cols}
            new_cols = []
            for col_info in boxhead:
                label = col_info.column_label
                # Labels made with `md()`, `html()`, or units notation are left as they are, as in
                # `cols_label_with()`
                if col_info.var in col_names and not (label is None or isinstance(label, BaseText)):
                    new_cols.append(col_info.replace_column_label(fn(label)))
                else:
                    new_cols.append(col_info)
            boxhead = Boxhead(new_cols)

    return boxhead


# =============================================================================
# GT class
# =============================================================================
class GT(
    GTData,
):
    """
    Create a **Great Tables** object.

    A DataFrame is made for working with data, and a table is made for reading it: with a title,
    labels that say what the columns hold, values formatted for people, and notes on where the
    data came from. The `GT()` class creates the `GT` object when provided with tabular data (a
    Polars or Pandas DataFrame, or a PyArrow Table; other types raise a `NotImplementedError`).
    Using this class is the first step in a typical **Great Tables** workflow. Once we have this
    object, we can take advantage of numerous methods to get the desired display table for
    publication.

    Each method returns a new `GT` object and leaves the one it's called on as it was, so the
    methods can be chained, as in `GT(df).tab_header(title="Sales").fmt_currency(columns="price")`,
    and a table can be the start of several others. The table is drawn as HTML when shown in a
    notebook, and [`as_raw_html()`](`great_tables.GT.as_raw_html`),
    [`as_latex()`](`great_tables.GT.as_latex`) and [`gtsave()`](`great_tables.GT.gtsave`) give it
    in other forms.

    There are a few table structuring options we can consider at this stage. We can choose to create
    a table stub containing row labels through the use of the `rowname_col=` argument. Further to
    this, row groups can be created with the `groupname_col=` argument. Both arguments take the name
    of a column in the input table data. Typically, the data in the `groupname_col=` column will
    consist of categorical text whereas the data in the `rowname_col=` column will often contain
    unique labels (perhaps being unique across the entire table or unique only within the different
    row groups).

    Parameters
    ----------
    data
        A DataFrame object.
    rowname_col
        The column name in the input `data=` table to use as row labels to be placed in the table
        stub. A list of column names creates a hierarchical stub, where the last column holds the
        row labels and the columns before it are outer levels (outermost first). Repeated values in
        the outer levels are merged across adjacent rows. A merged cell takes its row striping and
        any style (e.g., a `data_color()` fill) from the first of the rows it spans.
    groupname_col
        The column name in the input `data=` table to use as group labels for generation of row
        groups.
    auto_align
        Optionally have column data be aligned depending on the content contained in each column of
        the input `data=`.
    id
        By default (with `None`) the table ID will be a random, ten-letter string as generated
        through internal use of the `random_id()` function. A custom table ID can be used here by
        providing a string.
    locale
        An optional locale identifier that can be set as the default locale for all functions that
        take a `locale` argument. Examples include `"en"` for English (United States) and `"fr"`
        for French (France).

    Returns
    -------
    GT
        A GT object is returned.

    Examples
    --------
    Let's use the `exibble` dataset for the next few examples, we'll learn how to make simple
    output tables with the `GT()` class. The most basic thing to do is to just use `GT()` with the
    dataset as the input.

    ```{python}
    from great_tables import GT, exibble

    GT(exibble)
    ```

    This dataset has the `row` and `group` columns. The former contains unique values that are ideal
    for labeling rows, and this often happens in what is called the 'stub' (a reserved area that
    serves to label rows). With the `GT()` class, we can immediately place the contents of the `row`
    column into the stub column. To do this, we use the `rowname_col=` argument with the appropriate
    column name.

    ```{python}
    from great_tables import GT, exibble

    GT(exibble, rowname_col="row")
    ```

    This sets up a table with a stub, the row labels are placed within the stub column, and a
    vertical dividing line has been placed on the right-hand side.

    The `group` column contains categorical values that are ideal for grouping rows. We can use the
    `groupname_col=` argument to place these values into row groups.

    ```{python}
    from great_tables import GT, exibble

    GT(exibble, rowname_col="row", groupname_col="group")
    ```

    By default, values in the body of a table (and their column labels) are automatically aligned.
    The alignment is governed by the types of values in a column. If you'd like to disable this form
    of auto-alignment, the `auto_align=False` option can be taken.

    ```{python}
    from great_tables import GT, exibble

    GT(exibble, rowname_col="row", auto_align=False)
    ```

    What you'll get from that is center-alignment of all table body values and all column labels.
    Note that row labels in the the stub are still left-aligned; and `auto_align=` has no effect on
    alignment within the table stub.

    However which way you generate the initial table object, you can modify it with a huge variety
    of methods to further customize the presentation. Formatting body cells is commonly done with
    the family of formatting methods (e.g., [`fmt_number()`](`great_tables.GT.fmt_number`),
    [`fmt_date()`](`great_tables.GT.fmt_date`), etc.). The package supports formatting with
    internationalization ('i18n' features) and so locale-aware methods all come with a `locale=`
    argument. To avoid having to use that argument repeatedly, the `GT()` class has its own
    `locale=` argument. Setting a locale in that will make it available globally. Here's an example
    of how that works in practice when setting `locale = "fr"` in `GT()` prior to using formatting
    methods:

    ```{python}
    from great_tables import GT, exibble

    (
        GT(exibble, rowname_col="row", locale="fr")
        .fmt_currency(columns="currency")
        .fmt_scientific(columns="num")
        .fmt_date(columns="date", date_style="day_month_year")
    )
    ```

    In this example, the [`fmt_currency()`](`great_tables.GT.fmt_currency`),
    [`fmt_scientific()`](`great_tables.GT.fmt_scientific`), and
    [`fmt_date()`](`great_tables.GT.fmt_date`) methods understand that the locale for this table is
    `"fr"` (French), so the appropriate formatting for that locale is apparent in the `currency`,
    `num`, and `date` columns.
    """

    def __init__(
        self,
        data: Any,
        rowname_col: str | list[str] | None = None,
        groupname_col: str | None = None,
        auto_align: bool = True,
        id: str | None = None,
        locale: str | None = None,
    ):
        gtdata = GTData.from_data(
            data,
            rowname_col=rowname_col,
            groupname_col=groupname_col,
            auto_align=auto_align,
            id=id,
            locale=locale,
        )
        super().__init__(**gtdata.__dict__)

    fmt = fmt
    fmt_number = fmt_number
    fmt_integer = fmt_integer
    fmt_percent = fmt_percent
    fmt_partsper = fmt_partsper
    fmt_scientific = fmt_scientific
    fmt_engineering = fmt_engineering
    fmt_currency = fmt_currency
    fmt_bytes = fmt_bytes
    fmt_number_si = fmt_number_si
    fmt_duration = fmt_duration
    fmt_roman = fmt_roman
    fmt_fraction = fmt_fraction
    fmt_chem = fmt_chem
    fmt_email = fmt_email
    fmt_index = fmt_index
    fmt_url = fmt_url
    fmt_date = fmt_date
    fmt_time = fmt_time
    fmt_datetime = fmt_datetime
    fmt_markdown = fmt_markdown
    fmt_image = fmt_image
    fmt_icon = fmt_icon
    fmt_flag = fmt_flag
    fmt_units = fmt_units
    fmt_nanoplot = fmt_nanoplot
    fmt_tf = fmt_tf
    fmt_passthrough = fmt_passthrough
    fmt_auto = fmt_auto
    data_color = data_color

    sub_missing = sub_missing
    sub_zero = sub_zero
    sub_small_vals = sub_small_vals
    sub_large_vals = sub_large_vals
    sub_values = sub_values

    opt_stylize = opt_stylize
    opt_theme = opt_theme
    opt_shared_css = opt_shared_css
    opt_align_table_header = opt_align_table_header
    opt_all_caps = opt_all_caps
    opt_css = opt_css
    opt_footnote_marks = opt_footnote_marks
    opt_footnote_spec = opt_footnote_spec
    opt_footnote_order = opt_footnote_order
    opt_row_striping = opt_row_striping
    opt_vertical_padding = opt_vertical_padding
    opt_horizontal_padding = opt_horizontal_padding
    opt_table_outline = opt_table_outline
    opt_table_font = opt_table_font
    opt_interactive = opt_interactive

    cols_align = cols_align
    cols_align_decimal = cols_align_decimal
    cols_width = cols_width
    cols_label = cols_label
    cols_label_with = cols_label_with
    cols_merge = cols_merge
    cols_merge_uncert = cols_merge_uncert
    cols_merge_range = cols_merge_range
    cols_merge_n_pct = cols_merge_n_pct
    cols_move = cols_move
    cols_move_to_start = cols_move_to_start
    cols_move_to_end = cols_move_to_end
    cols_reorder = cols_reorder
    cols_hide = cols_hide
    cols_unhide = cols_unhide
    cols_label_rotate = cols_label_rotate

    tab_header = tab_header
    tab_source_note = tab_source_note
    tab_footnote = tab_footnote
    tab_spanner = tab_spanner
    tab_spanner_delim = tab_spanner_delim
    tab_spanner_label_with = tab_spanner_label_with
    tab_stubhead = tab_stubhead
    tab_stub_indent = tab_stub_indent
    tab_style = tab_style
    tab_style_body = tab_style_body
    tab_options = tab_options

    rm_header = rm_header
    rm_stubhead = rm_stubhead
    rm_source_notes = rm_source_notes
    rm_footnotes = rm_footnotes
    rm_spanners = rm_spanners
    text_transform = text_transform
    text_replace = text_replace
    text_case_match = text_case_match
    text_case_when = text_case_when

    row_group_order = row_group_order
    tab_stub = tab_stub
    with_id = with_id
    with_locale = with_locale
    summary_rows = summary_rows
    grand_summary_rows = grand_summary_rows

    save = save
    gtsave = gtsave
    as_image = as_image
    describe = describe
    show = show
    as_raw_html = as_raw_html
    write_raw_html = write_raw_html
    as_latex = as_latex
    as_markdown = as_markdown
    from_markdown = classmethod(from_markdown)
    from_spec = classmethod(from_spec)
    to_spec = to_spec
    as_text = as_text
    as_gridwell = as_gridwell

    pipe = pipe

    # -----

    def __str__(self) -> str:
        # The table drawn as text (what `print()` shows), without color, so that the string is
        # the same wherever it's written; `repr()` is the summary of the table's parts
        return self.as_text(color=False)

    def _repr_html_(self):
        # Some rendering environments expect that the HTML provided is a full page; however, quite
        # a few others accept a fragment of HTML. Within `as_raw_html()` can use the `make_page=`
        # argument to control this behavior. When `True` the table's HTML fragment (`<div><table>`)
        # is wrapped in a full page

        defaults = infer_render_env_defaults()
        make_page = defaults["make_page"]
        all_important = defaults["all_important"]

        rendered = self.as_raw_html(
            make_page=make_page,
            all_important=all_important,
        )

        return rendered

    def _repr_latex_(self) -> str | None:
        # The table as LaTeX, for what can't show HTML, like a notebook exported to PDF with
        # nbconvert (Jupyter and VS Code show the HTML). It's a `longtable`, which stays where the
        # cell's output is (a float would go to the top of a page). A table that `as_latex()`
        # can't make (as one with footnotes) has no LaTeX, rather than a warning or an error on
        # every display
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            try:
                return self.as_latex(use_longtable=True)
            except Exception:  # noqa: BLE001 (the HTML is still shown)
                return None

    def __html__(self) -> str:
        # The table's HTML, as it is, in a page made with a Jinja template (as Flask's are) or with
        # FastHTML, which take what has an `__html__()` as HTML (Django makes it a string first)
        return self.as_raw_html()

    def __ft__(self) -> str:
        # The table's HTML, for FastHTML, as one of its components: so a route can return the table
        # on its own (or in a tuple), which it shows as HTML, in a page (rather than as its repr)
        from .web import _HTML

        return _HTML(self.as_raw_html())

    # (Not seen by type checkers, which can still tell when an attribute is misspelled)
    if not TYPE_CHECKING:

        def __getattr__(self, name: str) -> Any:
            # The `i_` methods are those of `GTI` tables
            if name.startswith("i_"):
                from .gti import GTI

                if hasattr(GTI, name):
                    raise AttributeError(
                        f"`{name}()` is a method of interactive tables, made with `GTI()` in place "
                        "of `GT()` (or from a `GT` table, with `GTI.from_gt()`).",
                        name=name,
                        obj=self,
                    )
            # (With `name=` and `obj=`, Python can suggest a name that's close)
            raise AttributeError(
                f"{type(self).__name__!r} object has no attribute {name!r}", name=name, obj=self
            )

    def _render_formats(self, context: str, condense_floats: bool = False) -> Self:
        new_body = self._body.copy()

        # TODO: this body method performs a mutation. Should we make a copy of body?
        formatted_cells = new_body.render_formats(self._tbl_data, self._formats, context)
        formatted_cells |= new_body.render_formats(self._tbl_data, self._substitutions, context)

        # Escape unformatted cells before extracting group labels so that
        # group labels derived from body cells are already safe for the output context
        result = self._replace(_body=new_body)
        result = _migrate_unformatted_to_output(
            data=result,
            data_tbl=self._tbl_data,
            formatted_cells=formatted_cells,
            context=context,
            condense_floats=condense_floats,
        )

        # Update group row labels with formatted values when a row_group column exists
        new_stub = self._stub.update_group_row_labels(result._body, self._tbl_data, self._boxhead)

        return result._replace(_stub=new_stub)

    def _build_data(self, context: str, condense_floats: bool = False) -> Self:
        # Build the body of the table by generating a dictionary
        # of lists with cells initially set to nan values
        built = self._render_formats(context, condense_floats=condense_floats)

        # Perform column merging
        built = perform_col_merge(built, context=context)

        final_body = body_reassemble(built._body)

        # Reordering of the metadata elements of the table

        final_stub = reorder_stub_df(built._stub)
        # self = self.reorder_footnotes()
        # self = self.reorder_styles()

        # Transformations of individual cells at supported locations
        final_body = _apply_text_transforms(built, final_body, context=context)
        final_stub, final_body = _apply_text_transforms_stub(built, final_stub, final_body)
        final_boxhead = _apply_text_transforms_boxhead(built)

        # A cell left null by a formatter, a text transform or a NaN value shows its unformatted text
        final_body.body = _fill_null_cells(
            final_body.body, built._tbl_data, context, condense_floats=condense_floats
        )

        # ...

        return built._replace(
            _body=final_body,
            _stub=final_stub,
            _boxhead=final_boxhead,
            _options=resolve_options(built, "light"),
        )

    def render(
        self,
        context: str,
    ) -> str:
        """
        Render the table as an HTML fragment (the `<div>` holding its styles and `<table>`).

        Parameters
        ----------
        context
            The output its values are formatted for, usually `"html"`.

        Returns
        -------
        str
            The table's HTML. Use `as_raw_html()` for more control over it.
        """
        # Note ideally, this function will forward to things like .as_raw_html(), using a
        # context dataclass to set the options on those functions. E.g. a LatexContext
        # would have the options for a .as_latex() method, etc..
        html_table = self._build_data(context=context)._render_as_html()
        return html_table

    # =============================================================================
    # HTML Rendering
    # =============================================================================
    def _render_as_html(
        self,
        make_page: bool = False,
        all_important: bool = False,
        variables: bool = True,
        lean: bool = False,
    ) -> str:
        # TODO: better to put these checks in a pre render hook?
        _render_check(self)

        # Non-HTML Quarto formats (like Typst or Word) can't use CSS variables or media queries,
        # and lean CSS has the table's literal values
        variables = uses_variables(variables) and not lean

        heading_component = create_heading_component_h(data=self)
        column_labels_component = create_columns_component_h(data=self)
        body_component = create_body_component_h(data=self)
        footer_component = create_footer_component_h(data=self)

        # Get attributes for the table
        table_defs = _get_table_defs(data=self)

        # Determine whether Quarto processing of the table is enabled
        quarto_disable_processing = str(self._options.quarto_disable_processing.value).lower()
        quarto_use_bootstrap = str(self._options.quarto_use_bootstrap.value).lower()

        # If table_defs["table_colgroups"] is None, then we set table_colgroups to an empty string;
        # if present, wrap the value with newlines
        if table_defs["table_colgroups"] is None:
            table_colgroups = ""
        else:
            table_colgroups = f"\n{table_defs['table_colgroups']}\n"

        # A table with a title is named after it (and described by its subtitle, if present)
        table_aria = _get_table_aria_attrs(data=self)

        if table_defs["table_style"] is None:
            table_tag_open = f'<table class="gt_table"{table_aria} data-quarto-disable-processing="{quarto_disable_processing}" data-quarto-bootstrap="{quarto_use_bootstrap}">'
        else:
            table_style = html_escape(str(table_defs["table_style"]), attr=True)
            table_tag_open = f'<table style="{table_style}" class="gt_table"{table_aria} data-quarto-disable-processing="{quarto_disable_processing}" data-quarto-bootstrap="{quarto_use_bootstrap}">'

        html_table = f"""{table_tag_open}{table_colgroups}
<thead>
{heading_component}
{column_labels_component}
</thead>
{body_component}
{footer_component}
</table>
"""

        if not variables:
            html_table = _resolve_cell_colors(self, html_table)

        # Obtain the `table_id` value from the Options (might be set, might be None)
        table_id = self._options.table_id.value

        id = random_id() if table_id is None else table_id

        # Compile the SCSS as CSS
        from ._scss import compile_scss, html_classes

        # (A page that the table makes has no shared stylesheet, so the table has its own CSS)
        shared = self._shared_css and variables and not make_page

        css = compile_scss(
            data=self,
            id=id,
            all_important=all_important,
            variables=variables,
            shared=shared,
            used_classes=html_classes(html_table) if lean else None,
        )
        class_attr = ' class="gt_shared"' if shared else ""
        style = f"<style>\n{css}\n</style>\n" if css or not shared else ""

        # Obtain options set for overflow and container dimensions

        container_padding_x = html_escape(str(self._options.container_padding_x.value), attr=True)
        container_padding_y = html_escape(str(self._options.container_padding_y.value), attr=True)
        container_overflow_x = html_escape(str(self._options.container_overflow_x.value), attr=True)
        container_overflow_y = html_escape(str(self._options.container_overflow_y.value), attr=True)
        container_width = html_escape(str(self._options.container_width.value), attr=True)
        container_height = html_escape(str(self._options.container_height.value), attr=True)

        finalized_table = f"""<div id="{html_escape(id, attr=True)}"{class_attr} style="padding-left:{container_padding_x};padding-right:{container_padding_x};padding-top:{container_padding_y};padding-bottom:{container_padding_y};overflow-x:{container_overflow_x};overflow-y:{container_overflow_y};width:{container_width};height:{container_height};">
{style}{html_table}
</div>
"""

        if make_page:
            # Declare which color schemes the page supports, so that its own chrome follows suit
            color_scheme = color_scheme_style_attr(self, variables)

            # Declare the table's language (from its locale), for screen readers and translators
            lang = page_lang(self)

            # Create an HTML page and place the table within it
            finalized_table = f"""<!DOCTYPE html>
<html lang="{lang}"{color_scheme}>
<head>
<meta charset="utf-8"/>
</head>
<body>
{finalized_table}
</body>
</html>
"""
        return finalized_table


def _resolve_cell_colors(data: GT, html_table: str) -> str:
    """Replace the cell colors that depend on the mode with literal ones: the authored colors stay."""
    mode = render_mode(data)
    options = resolve_options(data, mode)

    html_table = html_table.replace("var(--_gt-text-dark)", options.table_font_color.value)
    html_table = html_table.replace("var(--_gt-text-light)", options.table_font_color_light.value)

    # (A `data_color(autocolor_text=False)` fill's text color is the inherited one in light mode)
    html_table = re.sub(
        r"color: light-dark\(currentcolor, ([^;]+?)\); ",
        r"color: \1; " if mode == "dark" else "",
        html_table,
    )

    # (Only the blends that `_dark_aware_color()` and `_dark_aware_borders()` write: a declaration
    # the user wrote stays)
    return re.sub(
        r" ((?:border-(?:top|right|bottom|left)-)?color): light-dark\(([^;]+?), "
        r"color-mix\(in srgb, \2 35%, currentcolor\)\);",
        "",
        html_table,
    )


# =============================================================================
# End of GT class
# =============================================================================

# (Each of the methods that build a table records its calls, for `GT.to_spec()`)
record_calls(GT)


# =============================================================================
# Functions that operate on GT objects
# =============================================================================


def _get_column_labels(gt: GT, context: str) -> list[str | BaseText | None]:
    gt_built = gt._build_data(context=context)
    column_labels = [x.column_label for x in gt_built._boxhead]
    return column_labels


def _get_column_of_values(gt: GT, column_name: str, context: str) -> list[str]:
    gt_built = gt._build_data(context=context)
    tbl_data = gt_built._body.body
    cell_values: list[str] = []

    for i in range(n_rows(tbl_data)):
        cell_content: Any = _get_cell(tbl_data, i, column_name)
        cell_str: str = str(cell_content)
        cell_values.append(cell_str)

    return cell_values
