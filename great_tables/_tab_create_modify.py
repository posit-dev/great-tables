from __future__ import annotations

import re
from typing import TYPE_CHECKING, Any, Literal, cast

from ._gt_data import TextTransformInfo
from ._helpers import GoogleFont
from ._locations import Loc, set_style
from ._styles import CellStyle
from ._utils import _is_bool, is_list

if TYPE_CHECKING:
    from collections.abc import Callable

    from ._locations import RowSelectExpr
    from ._tbl_data import SelectExpr
    from ._types import GTSelf


def tab_style(
    self: GTSelf, style: CellStyle | list[CellStyle], locations: Loc | list[Loc]
) -> GTSelf:
    """Add custom style to one or more cells

    Styling a few cells differently from the rest draws the reader's eye to them: a highlighted
    row for the item under discussion, bold text for a total, a border above the last row. The
    `tab_style()` method applies styles to the parts of the table you choose, from single body
    cells to the title or the column labels.

    The `style=` argument takes one style or a list of them, made with
    [`style.fill()`](`great_tables.style.fill`) (the background color),
    [`style.text()`](`great_tables.style.text`) (the text's color, font, size, weight, style,
    alignment and more), [`style.borders()`](`great_tables.style.borders`) (cell borders), or
    [`style.css()`](`great_tables.style.css`) (any CSS declarations). The `locations=` argument
    takes one location or a list of them, from the `loc` module: body cells with
    [`loc.body()`](`great_tables.loc.body`), as in `loc.body(columns="num", rows=[0, 1])`, and
    every other part of the table through locations like
    [`loc.title()`](`great_tables.loc.title`),
    [`loc.column_labels()`](`great_tables.loc.column_labels`),
    [`loc.stub()`](`great_tables.loc.stub`) or [`loc.summary()`](`great_tables.loc.summary`).
    Rows can be chosen by index, by row label, with a Narwhals expression like `nw.col("num") > 10`,
    or (for Polars DataFrames) with a Polars expression like `pl.col("num") > 10`.

    Styles from several calls on the same cell add up, and where two of them set the same
    property, the later call wins: a red fill and then a blue one give a blue cell. A style
    property can also get a value for each row from the data: from a column with
    [`from_column()`](`great_tables.from_column`), as in `style.fill(color=from_column("color"))`
    (the column can be hidden with [`cols_hide()`](`great_tables.GT.cols_hide`)), from a Polars
    expression, or from a function that takes a Pandas DataFrame and returns a Series. Formatting
    and styling can be called in either order. Styles on hidden columns aren't shown, and styles
    apply to HTML output only: [`as_latex()`](`great_tables.GT.as_latex`) warns that they aren't
    supported yet and leaves them out.

    To style body cells by the values they hold rather than by position, use
    [`tab_style_body()`](`great_tables.GT.tab_style_body`), and to color cells on a scale, use
    [`data_color()`](`great_tables.GT.data_color`). Table-wide settings, like the font of the
    whole table or the color of every border, are set with
    [`tab_options()`](`great_tables.GT.tab_options`) or the `opt_*()` methods. The User Guide has
    more on this in [Styling the Table Body](../user-guide/styling-the-table-body.qmd).

    Parameters
    ----------
    style
        The styles to use for the cells at the targeted `locations`: one of `style.fill()`,
        `style.text()`, `style.borders()` and `style.css()`, or a list of them.
    locations
        The cell or set of cells to be associated with the style, given as a location from the
        `loc` module (e.g., `loc.body()`, `loc.column_labels()`, `loc.title()`) or a list of them.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Examples
    --------
    Let's use a small subset of the `exibble` dataset to demonstrate how to use `tab_style()` to
    target specific cells and apply styles to them. We'll start by creating the `exibble_sm` table
    (a subset of the `exibble` table) and then use `tab_style()` to apply a light cyan background
    color to the cells in the `num` column for the first two rows of the table. We'll then apply a
    larger font size to the cells in the `fctr` column for the last four rows of the table.

    ```{python}
    from great_tables import GT, style, loc, exibble

    exibble_sm = exibble[["num", "fctr", "row", "group"]]

    (
        GT(exibble_sm, rowname_col="row", groupname_col="group")
        .tab_style(
            style=style.fill(color="lightcyan"),
            locations=loc.body(columns="num", rows=["row_1", "row_2"]),
        )
        .tab_style(
            style=style.text(size="22px"),
            locations=loc.body(columns=["fctr"], rows=[4, 5, 6, 7]),
        )
    )
    ```

    Let's use `exibble` once again to create a simple, two-column output table (keeping only the
    `num` and `currency` columns). With the `tab_style()` method (called thrice), we'll add style to
    the values already formatted by [`fmt_number()`](`great_tables.GT.fmt_number`) and
    [`fmt_currency()`](`great_tables.GT.fmt_currency`). In the `style` argument of the first two
    `tab_style()` call, we can define multiple types of styling with the `style.fill()` and
    `style.text()` classes (enclosing these in a list). The cells to be targeted for styling require
    the use of `loc.body()`, which is used here with different columns being targeted. For the final
    `tab_style()` call, we demonstrate the use of `style.borders()` class as the `style` argument,
    which is employed in conjunction with `loc.body()` to locate the row to be styled.

    ```{python}
    from great_tables import GT, style, loc, exibble

    (
        GT(exibble[["num", "currency"]])
        .fmt_number(columns="num", decimals=1)
        .fmt_currency(columns="currency")
        .tab_style(
            style=[
                style.fill(color="lightcyan"),
                style.text(weight="bold")
            ],
            locations=loc.body(columns="num")
        )
        .tab_style(
            style=[
                style.fill(color="#F9E3D6"),
                style.text(style="italic")
            ],
            locations=loc.body(columns="currency")
        )
        .tab_style(
            style=style.borders(sides=["top", "bottom"], weight='2px', color="red"),
            locations=loc.body(rows=[4])
        )
    )
    ```
    """

    if not isinstance(style, list):
        style = [style]

    if not isinstance(locations, list):
        locations = [locations]

    new_data = self

    # Add the import statement of each Google Font in a style's `font=` (given alone or in a list of
    # fonts) to the table's font imports; the style itself is left as it is, so that it can be used
    # again (in this table or another one) and still bring its imports
    for s in style:
        font = getattr(s, "font", None) if isinstance(s, CellStyle) else None
        for x in font if is_list(font) else [font]:
            if isinstance(x, GoogleFont):
                new_data = new_data._replace(
                    _google_font_imports=new_data._google_font_imports.add(x.make_import_stmt())
                )

    for loc in locations:
        # (`set_style()` returns a copy of the table it gets, of the same class)
        new_data = cast("GTSelf", set_style(loc, new_data, style))

    return new_data


def tab_style_body(
    self: GTSelf,
    style: CellStyle | list[CellStyle],
    columns: SelectExpr = None,
    rows: RowSelectExpr = None,
    values: list[Any] | Any | None = None,
    pattern: str | None = None,
    fn: Callable[[Any], bool] | None = None,
    targets: Literal["cell", "row", "column"] | list[Literal["cell", "row", "column"]] = "cell",
    extents: Literal["body", "stub"] | list[Literal["body", "stub"]] = "body",
) -> GTSelf:
    """Apply styles to body cells based on their data values.

    Sometimes the cells worth highlighting are defined by what they hold, not where they are: every
    zero, every value over a threshold, every name containing a word. Finding their positions to
    give to [`tab_style()`](`great_tables.GT.tab_style`) is tedious, and the positions change when
    the data does. The `tab_style_body()` method finds the matching body cells itself and styles
    them.

    There are three ways to match a cell. With `values=`, a cell matches if its value equals one of
    those given (`values=0`, or `values=[None]` for missing cells). With `pattern=`, it matches if
    the regular expression is found in the value converted to a string. With `fn=`, it matches if
    the function returns `True` for its value, and a function that raises an error (like
    `lambda x: x > 10` on a text cell) counts as no match. Only one is used, in the order `fn=`,
    then `pattern=`, then `values=`, and giving none of them raises a `ValueError`. Matching uses
    the values in the data, not the formatted text: after `fmt_currency()`, the pattern `"^20$"`
    matches the cell shown as `$20.00`, while `"[$]"` matches nothing. The `columns=` and `rows=`
    arguments limit the cells that are checked; by default, every body column and row is.

    The `targets=` argument widens the styling from each matched cell: `"row"` styles its whole
    row and `"column"` its whole column, within the columns and rows that were checked, and a list
    like `["cell", "row"]` combines them. With `extents=["body", "stub"]`, the row label of each
    styled row is styled too, and `extents="stub"` styles only the row labels. Stub columns are
    checked only when `columns=` names them, and their matches are styled through the `"stub"`
    extent. When nothing matches, the table is returned unchanged. To style cells by position
    instead, use [`tab_style()`](`great_tables.GT.tab_style`), and to color cells on a scale, use
    [`data_color()`](`great_tables.GT.data_color`). The User Guide has more on this in [Value-Driven
    Styling](../user-guide/styling-the-table-body.qmd#value-driven-styling-with-tab_style_body).

    Parameters
    ----------
    style
        The styles to apply to matched cells. Use the `style.text()`, `style.fill()`,
        `style.borders()`, and `style.css()` classes to define styles.
    columns
        The columns to consider for matching. Can be a single column name, a list of column
        names, or a column selection expression. By default, all columns in the body are
        considered.
    rows
        The rows to consider for matching. Can be a single row index or name, a list of row
        indices or names, or a row selection expression. By default, all rows are considered.
    values
        The value, or list of values, to match against. A body cell whose value equals any of them
        will be styled. Include `None` in a list to match missing cells. Booleans aren't taken to be
        numbers, so `1` doesn't match `True`. Ignored when `pattern` or `fn` is supplied.
    pattern
        A regex pattern string. Body cells whose *string representation* matches this pattern
        will be styled. Missing cells are never matched. Takes precedence over `values`; ignored
        when `fn` is supplied.
    fn
        A function that receives a cell's value and returns `True` (style the cell) or `False`
        (skip). A missing value arrives as `None` (`NaN`, `NaT`, and `pd.NA` are converted). This
        is the most flexible matching option and takes the highest precedence.
    targets
        How to expand matched cells. `"cell"` (the default) styles only matched cells;
        `"row"` styles the entire row of each match; `"column"` styles the entire column. A
        list can combine these (e.g., `["cell", "row"]`).
    extents
        Where styling is applied. `"body"` (the default) styles only body cells; `"stub"`
        also projects the styling into the stub (row labels). A list can combine these (e.g.,
        `["body", "stub"]`).

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that
        we can facilitate method chaining.

    Examples
    --------
    Use `tab_style_body()` to highlight specific values in a table. Here we color the background
    of cells that contain the values `49.95` or `33.33`.

    ```{python}
    from great_tables import GT, style, exibble

    (
        GT(exibble, rowname_col="row", groupname_col="group")
        .tab_style_body(
            style=style.fill(color="orange"),
            values=[49.95, 33.33],
        )
    )
    ```

    Apply multiple styles to matched cells using a list of style objects.

    ```{python}
    from great_tables import GT, style, exibble

    (
        GT(exibble, rowname_col="row", groupname_col="group")
        .tab_style_body(
            style=[
                style.text(color="white", weight="bold"),
                style.fill(color="red"),
            ],
            values=[49.95, 33.33],
        )
    )
    ```

    A predicate function (`fn=`) provides the most flexible matching. Below we style all
    numeric cells with a value between 0 and 50.

    ```{python}
    from great_tables import GT, style, exibble

    (
        GT(exibble, rowname_col="row", groupname_col="group")
        .tab_style_body(
            style=style.fill(color="pink"),
            fn=lambda x: isinstance(x, (int, float)) and 0 <= x < 50,
        )
    )
    ```

    Use `pattern=` to target cells by regex. This matches any cell whose string value contains
    "ne" or "na".

    ```{python}
    from great_tables import GT, style, exibble

    (
        GT(exibble, rowname_col="row", groupname_col="group")
        .tab_style_body(
            style=style.fill(color="green"),
            pattern="ne|na",
        )
    )
    ```

    Expand the styling to entire rows using `targets="row"`, and project into the stub with
    `extents=["body", "stub"]`.

    ```{python}
    from great_tables import GT, style, exibble

    (
        GT(exibble, rowname_col="row", groupname_col="group")
        .tab_style_body(
            style=style.fill(color="lightblue"),
            values=[49.95],
            targets="row",
            extents=["body", "stub"],
        )
    )
    ```
    """
    from ._gt_data import ColInfoTypeEnum
    from ._locations import LocBody, LocStub, resolve_cols_i, resolve_rows_i
    from ._tbl_data import _get_cells, is_na
    from ._utils import _held_as_float32, _is_float32, _with_other_types

    if fn is None and pattern is None and values is None:
        raise ValueError(
            "At least one of `values`, `pattern`, or `fn` must be provided to `tab_style_body()`."
        )

    if isinstance(targets, str):
        targets = [targets]
    if isinstance(extents, str):
        extents = [extents]

    data = self._tbl_data

    cols = resolve_cols_i(data=self, expr=columns, excl_stub=False)
    resolved_rows = resolve_rows_i(data=self, expr=rows)

    def _none_if_missing(val: Any) -> Any:
        # Every backend's missing value (NaN, NaT, `pd.NA`) becomes None, so `x is None` finds it
        return None if is_na(data, val) else val

    # The numbers that a `float32` column holds for `values=`
    held: set[float] = set()

    # Determine the matching function (precedence: fn > pattern > values)
    if fn is not None:
        match_fn = fn
    elif pattern is not None:
        compiled = re.compile(pattern)

        def match_fn(x: Any, /) -> bool:
            if x is None:
                return False
            return compiled.search(str(x)) is not None

    else:
        assert values is not None  # (checked above)
        from collections.abc import Iterable

        # As in `sub_values()`, a value can be given by itself (a string isn't a list of letters)
        if isinstance(values, (str, bytes)) or not isinstance(values, Iterable):
            values = [values]
        # Normalized like the cells, so `pd.NA` or NaN in `values` matches a missing cell
        # (`True == 1` in Python, but a boolean only matches a boolean)
        values = _with_other_types(list(values))
        values_set = {(_is_bool(v), _none_if_missing(v)) for v in values}
        held = set(_held_as_float32(values))

        def match_fn(x: Any, /) -> bool:
            return (_is_bool(x), x) in values_set

    def match_float32(x: Any, /) -> bool:
        return x in held or match_fn(x)

    # Find all matching (column_name, row_index) pairs
    matched_cells: list[tuple[str, int]] = []
    row_positions = [row_idx for _row_name, row_idx in resolved_rows]
    for col_name, _col_idx in cols:
        match_cell = match_float32 if held and _is_float32(data, col_name) else match_fn
        for row_idx, cell in zip(row_positions, _get_cells(data, col_name, row_positions)):
            cell_value = _none_if_missing(cell)
            try:
                is_match = match_cell(cell_value)
            except Exception:  # noqa: BLE001
                is_match = False
            if is_match:
                matched_cells.append((col_name, row_idx))

    if not matched_cells:
        return self

    # Expand targets: collect the final set of (column_name, row_index) pairs
    matched_col_names: set[str] = set()
    matched_row_indices: set[int] = set()

    if "row" in targets or "column" in targets:
        for col_name, row_idx in matched_cells:
            matched_col_names.add(col_name)
            matched_row_indices.add(row_idx)

    all_col_names = [name for name, _ in cols]
    all_row_indices = [idx for _, idx in resolved_rows]

    final_cells: set[tuple[str, int]] = set()

    if "cell" in targets:
        final_cells.update(matched_cells)

    if "row" in targets:
        for row_idx in matched_row_indices:
            for col_name in all_col_names:
                final_cells.add((col_name, row_idx))

    if "column" in targets:
        for col_name in matched_col_names:
            for row_idx in all_row_indices:
                final_cells.add((col_name, row_idx))

    # Build location objects and apply the style
    new_self = self

    if "body" in extents and final_cells:
        # Group by column for efficient loc.body() calls; stub columns can hold matches but aren't
        # part of the body (they're styled through the `"stub"` extent), as in R gt
        stub_vars = self._boxhead.vars_from_type(ColInfoTypeEnum.stub)
        col_to_rows: dict[str, list[int]] = {}
        for col_name, row_idx in final_cells:
            if col_name not in stub_vars:
                col_to_rows.setdefault(col_name, []).append(row_idx)

        locations: list[Loc] = [
            LocBody(columns=col_name, rows=sorted(row_indices))
            for col_name, row_indices in col_to_rows.items()
        ]
        if locations:
            new_self = tab_style(new_self, style=style, locations=locations)

    if "stub" in extents:
        # Project to stub for matched rows
        stub_row_indices: set[int] = set()
        if "row" in targets:
            stub_row_indices = matched_row_indices
        else:
            stub_row_indices = {row_idx for _, row_idx in final_cells}

        if stub_row_indices:
            new_self = tab_style(
                new_self,
                style=style,
                locations=LocStub(rows=sorted(stub_row_indices)),
            )

    return new_self


def text_transform(self: GTSelf, locations: Loc | list[Loc], fn: Callable[[str], str]) -> GTSelf:
    """Apply a custom text transformation to cells at specified locations.

    Formatters turn data values into text, but sometimes the finished text needs one more change:
    wrapping it in parentheses, changing its case, adding a marker, or rewriting it entirely. The
    [`text_transform()`](`great_tables.GT.text_transform`) method applies a function of our own to
    the text of the targeted cells, after all formatting has been done. With
    `fn=lambda x: f"({x})"` on a column formatted by
    [`fmt_number()`](`great_tables.GT.fmt_number`), a cell showing `"1,234.50"` becomes
    `"(1,234.50)"`.

    The function is called once for each targeted cell with the cell's text as a string, and it
    must return a string. That text is the output of any formatter or substitution applied to the
    cell (like `"$1,234.50"` from [`fmt_currency()`](`great_tables.GT.fmt_currency`)), not the
    data value, so a number arrives as text and has to be converted with `float()` (or similar)
    before doing arithmetic with it. Cells that hold missing values are skipped, unless a
    [`sub_missing()`](`great_tables.GT.sub_missing`) substitution has given them text.

    The `locations=` argument targets body cells with [`loc.body()`](`great_tables.loc.body`),
    and it can also target the row labels with [`loc.stub()`](`great_tables.loc.stub`), the row
    group labels with [`loc.row_groups()`](`great_tables.loc.row_groups`), and the column labels
    with [`loc.column_labels()`](`great_tables.loc.column_labels`). A list of locations applies the
    same function to each of them. The transformations are applied when the table is rendered, in
    the order that they were called, so a second `text_transform()` call receives the text returned
    by the first.

    The related methods [`text_replace()`](`great_tables.GT.text_replace`),
    [`text_case_match()`](`great_tables.GT.text_case_match`), and
    [`text_case_when()`](`great_tables.GT.text_case_when`) cover common kinds of transformations
    without needing a function of our own. To replace values based on the data rather than the
    text, use [`sub_values()`](`great_tables.GT.sub_values`), and to format values with a function,
    use [`fmt()`](`great_tables.GT.fmt`). The [*Custom Text
    Transformations*](../user-guide/text-transforms.qmd#custom-text-transformations) section of the
    **User Guide** has more examples.

    Parameters
    ----------
    locations
        The cell or set of cells to be associated with the text transformation. Supported
        locations are `loc.body()`, `loc.stub()`, `loc.row_groups()`, and `loc.column_labels()`,
        or a list of them.
    fn
        A function that takes a cell's text as a string and returns the transformed text as a
        string.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Text that the transformation receives
    -------------------------------------
    The function receives the text that will be placed in the table's output, so it has already
    been escaped for that output. In HTML output, a body cell holding `"AT&T"` arrives as
    `"AT&amp;T"` and one holding `"a<b"` arrives as `"a&lt;b"`; in LaTeX output, the same cells
    arrive as `"AT\\&T"` and `"a\\textless{}b"`. Row labels and row group labels are escaped in
    the same way. The text returned by the function is placed in the output as it is, without being
    escaped, so a body cell can be given HTML like `"<em>text</em>"` (and any `&`, `<`, or `>`
    characters that should show as text need to be escaped by the function).

    Column labels are handled differently: the function receives the label text before it is
    escaped, and the text it returns is escaped afterward, so HTML returned for a column label
    shows as text. Labels made with [`md()`](`great_tables.md`) or [`html()`](`great_tables.html`),
    or that use units notation, are left as they are. Other locations, such as the header, the
    footer, and the spanner labels, aren't supported yet, and a transformation that targets them has
    no effect.

    Examples
    --------
    Let's use the `exibble` dataset to demonstrate `text_transform()`. We'll format the `num`
    column and then apply a text transformation to wrap the values in parentheses.

    ```{python}
    from great_tables import GT, loc, exibble

    (
        GT(exibble[["num", "char"]].head(4))
        .fmt_number(columns="num", decimals=1)
        .text_transform(
            locations=loc.body(columns="num"),
            fn=lambda x: f"({x})",
        )
    )
    ```

    Using `text_transform()` we can also convert specific cells to uppercase. Here we target only
    the first two rows of the `char` column.

    ```{python}
    from great_tables import GT, loc, exibble

    (
        GT(exibble[["num", "char"]].head(4))
        .text_transform(
            locations=loc.body(columns="char", rows=[0, 1]),
            fn=lambda x: x.upper(),
        )
    )
    ```

    Multiple locations can be targeted at once by passing a list. In this example, we add a
    prefix to all cells in both the `num` and `char` columns.

    ```{python}
    from great_tables import GT, loc, exibble

    (
        GT(exibble[["num", "char"]].head(4))
        .fmt_number(columns="num", decimals=2)
        .text_transform(
            locations=[loc.body(columns="num"), loc.body(columns="char")],
            fn=lambda x: f"~ {x}",
        )
    )
    ```
    """

    if not isinstance(locations, list):
        locations = [locations]

    new_transforms = [TextTransformInfo(loc=loc, fn=fn) for loc in locations]

    return self._replace(_transforms=self._transforms + new_transforms)


def text_replace(
    self: GTSelf,
    pattern: str,
    replacement: str,
    locations: Loc | list[Loc] | None = None,
) -> GTSelf:
    """Perform targeted text replacement with a regex pattern.

    Small, regular changes to the text of a table (swapping a separator, trimming a prefix, or
    marking up part of a label) are often easiest to express as a regular expression. The
    [`text_replace()`](`great_tables.GT.text_replace`) method replaces every part of the targeted
    cells' text that matches `pattern=` with `replacement=`, after all formatting has been done.
    With `pattern=r"_0*"` and `replacement="-"`, the cells `"NY_001"` and `"CA_042"` become
    `"NY-1"` and `"CA-42"`.

    The replacement is made with Python's `re.sub()`, so the pattern uses the syntax of the `re`
    module and the replacement can refer to the pattern's capture groups (`r"\\1"` for the first
    group, or `r"\\g<name>"` for a named group). Because of that, a backslash that should appear in
    the replacement text needs to be doubled. Cells where the pattern doesn't match are left as
    they are. Without `locations=`, the replacement is made in all body cells, including those of
    numeric columns, and the stub, row group labels, and column labels can also be targeted.

    This method is a shortcut for [`text_transform()`](`great_tables.GT.text_transform`) with a
    function that calls `re.sub()`, so it works on the same text and follows the same rules. To
    replace whole cells by matching their text, use
    [`text_case_match()`](`great_tables.GT.text_case_match`), and to replace values by matching the
    data rather than the text, use [`sub_values()`](`great_tables.GT.sub_values`). The [*Text
    Replacement with Regex*](../user-guide/text-transforms.qmd#text-replacement-with-regex) section
    of the **User Guide** has more examples.

    Parameters
    ----------
    pattern
        A regular expression pattern used to find text fragments in the targeted cells.
    replacement
        The replacement text for any matched text fragments. Backreferences (e.g., `"\\\\1"`)
        can be used to refer to capture groups in the pattern.
    locations
        The cell or set of cells to be associated with the text replacement. Supported locations
        are `loc.body()`, `loc.stub()`, `loc.row_groups()`, and `loc.column_labels()`, or a list
        of them. If `None`, defaults to `loc.body()`.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that
        we can facilitate method chaining.

    Text that the replacement works on
    ----------------------------------
    The pattern is matched against the text that will be placed in the table's output, which is
    the output of any formatter or substitution, already escaped for that output. In HTML output,
    a body cell holding `"AT&T"` arrives as `"AT&amp;T"`, so a pattern like `r"amp"` matches part
    of the entity (and replacing it would break the entity). The replaced text is
    placed in the output without being escaped (except for column labels, which are escaped
    afterward), so HTML tags in the replacement show as markup in body cells. Cells that hold
    missing values are skipped, unless a [`sub_missing()`](`great_tables.GT.sub_missing`)
    substitution has given them text. See
    [`text_transform()`](`great_tables.GT.text_transform`) for more on how each location is
    handled.

    Examples
    --------
    Use `text_replace()` to add HTML emphasis tags around text in parentheses.

    ```{python}
    import pandas as pd
    from great_tables import GT, loc

    df = pd.DataFrame({"item": ["Column A (details)", "Column B (info)"], "value": [1, 2]})

    (
        GT(df)
        .text_replace(
            pattern=r"\\((.+?)\\)",
            replacement=r"(<em>\\1</em>)",
            locations=loc.body(columns="item"),
        )
    )
    ```

    Replace underscores with spaces in the stub (row labels).

    ```{python}
    from great_tables import GT, loc, exibble

    (
        GT(exibble[["num", "char", "row"]].head(4), rowname_col="row")
        .text_replace(pattern="_", replacement=" ", locations=loc.stub())
    )
    ```
    """
    from ._locations import LocBody

    if locations is None:
        locations = LocBody()

    def _replace_fn(x: str) -> str:
        return re.sub(pattern, replacement, x)

    return text_transform(self, locations=locations, fn=_replace_fn)


def text_case_match(
    self: GTSelf,
    *cases: tuple[str | list[str], str],
    default: str | None = None,
    replace: Literal["all", "partial"] = "all",
    locations: Loc | list[Loc] | None = None,
) -> GTSelf:
    """Perform text replacements with a switch-like approach.

    Codes and abbreviations in data often read better as words in a table, as when `"y"` and `"n"`
    should be shown as `"Yes"` and `"No"`. The
    [`text_case_match()`](`great_tables.GT.text_case_match`) method replaces the text of the
    targeted cells by looking it up in a series of `(old_text, new_text)` cases, after all
    formatting has been done. With the cases `("y", "Yes")` and `("n", "No")` and
    `default="Unknown"`, the cells `"y"`, `"n"`, and `"?"` become `"Yes"`, `"No"`, and `"Unknown"`.

    The first element of each case is the text to match, either a single string or a list of
    strings that all get the same replacement (as in `(["no", "nope"], "No")`). With the default
    `replace="all"`, a cell is replaced only when its whole text is equal to one of those strings,
    and the first matching case is used. With `replace="partial"`, every occurrence of each string
    within the text is replaced, with the cases applied one after another (so a later case also
    sees the replacements made by the earlier ones). Matching is exact and case-sensitive, with
    no regular expressions. A `default=` replaces every targeted cell that isn't matched by any case
    (with `replace="partial"`, every cell whose text wasn't changed), and without it those cells
    are left as they are.

    Without `locations=`, the cases are matched against all body cells, including those of numeric
    columns, so a `default=` would also replace every number in the table. It's usually best to
    target the columns that hold the codes, as in `locations=loc.body(columns="status")`. This
    method is a shortcut for [`text_transform()`](`great_tables.GT.text_transform`), so it works on
    the same text and follows the same rules. To match text with conditions rather than fixed
    strings, use [`text_case_when()`](`great_tables.GT.text_case_when`), and to match with a
    regular expression, use [`text_replace()`](`great_tables.GT.text_replace`). The [*Case
    Matching*](../user-guide/text-transforms.qmd#case-matching) section of the **User Guide** has
    more examples.

    Parameters
    ----------
    *cases
        One or more tuples of the form `(old_text, new_text)` where `old_text` is a string or
        list of strings to match, and `new_text` is the replacement string.
    default
        The replacement text to use when cell values aren't matched by any of the supplied
        cases. If `None` (the default), unmatched cells are left unchanged.
    replace
        The method for text replacement. Use `"all"` (the default) to match and replace the
        entire cell text, or `"partial"` to match and replace substrings within the cell text.
    locations
        The cell or set of cells to be associated with the text replacement. Supported locations
        are `loc.body()`, `loc.stub()`, `loc.row_groups()`, and `loc.column_labels()`, or a list
        of them. If `None`, defaults to `loc.body()`.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that
        we can facilitate method chaining.

    Text that the cases are matched against
    ---------------------------------------
    The cases are matched against the text that will be placed in the table's output, which is
    the output of any formatter or substitution, already escaped for that output. A number
    formatted by [`fmt_percent()`](`great_tables.GT.fmt_percent`) is matched as text like
    `"50%"`, and in HTML output a body cell holding `"AT&T"` arrives as `"AT&amp;T"`, so the case
    `("AT&T", "AT and T")` doesn't match it. For the same reason, `replace="partial"` can match
    part of an escaped entity (the case `("amp", "and")` turns `"AT&amp;T"` into the broken
    `"AT&and;T"`), so it's best to match strings that don't contain characters like `&`, `<`, or
    `>`. The new text is placed in the output without being escaped (except for column labels,
    which are escaped afterward). Cells that hold missing values are skipped, unless a
    [`sub_missing()`](`great_tables.GT.sub_missing`) substitution has given them text.

    Examples
    --------
    Replace specific cell values in the `char` column with different text.

    ```{python}
    from great_tables import GT, loc, exibble

    (
        GT(exibble[["num", "char"]].head(4))
        .text_case_match(
            ("apricot", "APRICOT"),
            (["banana", "coconut"], "tropical fruit"),
            default="other",
            locations=loc.body(columns="char"),
        )
    )
    ```

    Use `replace="partial"` to perform substring replacements.

    ```{python}
    from great_tables import GT, loc, exibble

    (
        GT(exibble[["num", "char"]].head(4))
        .text_case_match(
            ("an", "@"),
            replace="partial",
            locations=loc.body(columns="char"),
        )
    )
    ```
    """
    from ._locations import LocBody

    if locations is None:
        locations = LocBody()

    # Build the mapping from all old_text values to their replacement
    match_map: list[tuple[list[str], str]] = []
    for old_text, new_text in cases:
        if isinstance(old_text, str):
            old_text = [old_text]
        match_map.append((old_text, new_text))

    if replace == "all":

        def _match_fn(x: str) -> str:
            for old_values, new_text in match_map:
                if x in old_values:
                    return new_text
            return default if default is not None else x

    else:  # partial

        def _match_fn(x: str) -> str:
            result = x
            for old_values, new_text in match_map:
                for old_val in old_values:
                    result = result.replace(old_val, new_text)
            if result == x and default is not None:
                return default
            return result

    return text_transform(self, locations=locations, fn=_match_fn)


def text_case_when(
    self: GTSelf,
    *cases: tuple[Callable[[str], bool], str],
    default: str | None = None,
    locations: Loc | list[Loc] | None = None,
) -> GTSelf:
    """Perform text replacements using a case-when approach.

    Some replacements depend on a condition rather than on fixed text, as when scores should be
    shown as letter grades or long entries should be replaced by a note. The
    [`text_case_when()`](`great_tables.GT.text_case_when`) method replaces the text of the
    targeted cells using a series of `(predicate, new_text)` cases, after all formatting has been
    done. Each predicate is a function that takes the cell's text and returns `True` or `False`,
    and the first case whose predicate returns `True` gives the new text, much like a chain of
    `if`/`elif` statements. With the cases `(lambda x: int(x) >= 90, "A")` and
    `(lambda x: int(x) >= 80, "B")` and `default="C"`, the cells `"95"`, `"88"`, and `"61"` become
    `"A"`, `"B"`, and `"C"`.

    A `default=` replaces every targeted cell for which no predicate returns `True`, and without it
    those cells are left as they are. Because the predicates receive text, a number has to be
    converted (with `int()`, `float()`, or similar) before it's compared, and the text is the
    formatted output: a value formatted as `"1,250"` or `"$12.50"` needs the separators or symbols
    removed first. An error raised by a predicate isn't caught, so it stops the table from
    rendering (as when `int()` is given a cell of text). Without `locations=`, the cases are
    applied to all body cells, including those of other columns, so it's usually best to target
    the columns of interest, as in `locations=loc.body(columns="score")`.

    This method is a shortcut for [`text_transform()`](`great_tables.GT.text_transform`), so it
    works on the same text and follows the same rules. To match fixed strings, use
    [`text_case_match()`](`great_tables.GT.text_case_match`), and to replace values based on the
    data rather than the text (with a function that receives the data values), use
    [`sub_values()`](`great_tables.GT.sub_values`). The [*Conditional Text
    Replacement*](../user-guide/text-transforms.qmd#conditional-text-replacement) section of the
    **User Guide** has more examples.

    Parameters
    ----------
    *cases
        One or more tuples of the form `(predicate_fn, new_text)` where `predicate_fn` is a
        callable that accepts a string and returns a boolean, and `new_text` is the replacement
        string to use when the predicate is `True`.
    default
        The replacement text to use when no predicate matches. If `None` (the default),
        unmatched cells are left unchanged.
    locations
        The cell or set of cells to be associated with the text replacement. Supported locations
        are `loc.body()`, `loc.stub()`, `loc.row_groups()`, and `loc.column_labels()`, or a list
        of them. If `None`, defaults to `loc.body()`.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that
        we can facilitate method chaining.

    Text that the predicates receive
    --------------------------------
    The predicates receive the text that will be placed in the table's output, which is the output
    of any formatter or substitution, already escaped for that output. In HTML output, a body cell
    holding `"AT&T"` arrives as `"AT&amp;T"`, so a predicate like `lambda x: x == "AT&T"` returns
    `False` for it. The new text is placed in the output without being escaped (except for column
    labels, which are escaped afterward), so HTML tags in it show as markup in body cells. Cells
    that hold missing values are skipped, unless a [`sub_missing()`](`great_tables.GT.sub_missing`)
    substitution has given them text.

    Examples
    --------
    Conditionally replace cell values based on their content.

    ```{python}
    import pandas as pd
    from great_tables import GT, loc

    df = pd.DataFrame({"score": [95, 72, 88, 61, 100]})

    (
        GT(df)
        .fmt_number(columns="score", decimals=0)
        .text_case_when(
            (lambda x: int(x) >= 90, "A"),
            (lambda x: int(x) >= 80, "B"),
            (lambda x: int(x) >= 70, "C"),
            default="F",
            locations=loc.body(columns="score"),
        )
    )
    ```

    Use string methods in predicates to match patterns.

    ```{python}
    from great_tables import GT, loc, exibble

    (
        GT(exibble[["num", "char"]].head(4))
        .text_case_when(
            (lambda x: x.startswith("a"), "Starts with A"),
            (lambda x: len(x) > 6, "Long text"),
            default="other",
            locations=loc.body(columns="char"),
        )
    )
    ```
    """
    from ._locations import LocBody

    if locations is None:
        locations = LocBody()

    def _case_when_fn(x: str) -> str:
        for predicate, new_text in cases:
            if predicate(x):
                return new_text
        return default if default is not None else x

    return text_transform(self, locations=locations, fn=_case_when_fn)
