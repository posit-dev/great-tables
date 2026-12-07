from __future__ import annotations

import re
from functools import partial
from typing import TYPE_CHECKING, Literal

from ._locations import LocBody, LocColumnLabels, resolve_cols_c
from ._styles import CellStyleCss
from ._tbl_data import SelectExpr, _is_numeric_dtype
from ._text import BaseText
from ._utils import _assert_list_is_subset

if TYPE_CHECKING:
    from collections.abc import Callable

    from ._types import GTSelf


def cols_label(
    self: GTSelf, cases: dict[str, str | BaseText] | None = None, **kwargs: str | BaseText
) -> GTSelf:
    """
    Relabel one or more columns.

    Column names in data are often short, lowercase, or full of underscores (like `pop_2021` or
    `gdp_usd`), which suits code but not a table meant for readers. The
    [`cols_label()`](`great_tables.GT.cols_label`) method gives columns new labels, which are
    shown in the column labels row instead of the column names. Each label is given as a keyword
    argument of the form `column_name="New Label"` (so `cols_label(pop_2021="Population")`), or as
    a dictionary in `cases=` for column names that aren't valid Python identifiers. If a column is
    given a label both ways, the keyword argument's label is used.

    A label can be a plain string, which is shown as text (so `"a<b"` shows the `<` rather than
    being taken as HTML), or text made with [`md()`](`great_tables.md`) or
    [`html()`](`great_tables.html`) for formatted labels. Plain strings can also use units
    notation inside double curly braces, so `"Area ({{ft^2}})"` shows as "Area (ft²)" (see
    [`define_units()`](`great_tables.define_units`) for the syntax). Several columns may share the
    same label, and calling `cols_label()` again on a column replaces its label.

    Relabeling a column doesn't rename it: every other method still refers to the column by its
    name in the data. Naming a column that isn't in the table raises an error. The label of the
    stub column (set with `rowname_col=` in [`GT()`](`great_tables.GT`)) isn't shown, since the
    stub has a stubhead instead, which is labeled with
    [`tab_stubhead()`](`great_tables.GT.tab_stubhead`).

    To relabel many columns with a function (for example, to make them all uppercase), use
    [`cols_label_with()`](`great_tables.GT.cols_label_with`), and to group labels under a shared
    heading, use [`tab_spanner()`](`great_tables.GT.tab_spanner`). The [*Moving and Relabeling
    Columns*](../user-guide/column-labels.qmd#moving-and-relabeling-columns) section of the
    **User Guide** has more examples.

    Parameters
    ----------
    cases
        A dictionary where the keys are column names and the values are the labels. Labels may use
        [`md()`](`great_tables.md`) or [`html()`](`great_tables.html`) helpers for formatting.

    **kwargs
        Keyword arguments to specify column labels. Each keyword corresponds to a column name, with
        its value indicating the new label.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Examples
    --------

    The example below relabels columns from the `countrypops` data to start with uppercase.

    ```{python}
    from great_tables import GT
    from great_tables.data import countrypops

    countrypops_mini = countrypops.loc[countrypops["country_name"] == "Uganda"][
        ["country_name", "year", "population"]
    ].tail(5)

    (
        GT(countrypops_mini)
        .cols_label(
            country_name="Country Name",
            year="Year",
            population="Population"
        )
    )
    ```

    Note that we supplied the name of the column as the key, and the new label as the value.

    We can also use Markdown formatting for the column labels. In this example, we'll use
    `md("*Population*")` to make the label italicized.

    ```{python}
    from great_tables import GT, md
    from great_tables.data import countrypops

    (
        GT(countrypops_mini)
        .cols_label(
            country_name="Name",
            year="Year",
            population=md("*Population*")
        )
    )
    ```

    We can also use unit notation to format the column labels. In this example, we'll use
    `{{cm^3 molecules^-1 s^-1}}` for part of the label for the `OH_k298` column.

    ```{python}
    from great_tables import GT, data
    import polars as pl

    reactions_mini = (
        data.pl.reactions
        .filter(pl.col("cmpd_type") == "mercaptan")
        .select(["cmpd_name", "OH_k298"])
    )

    (
        GT(reactions_mini)
        .fmt_scientific("OH_k298")
        .sub_missing()
        .cols_label(
            cmpd_name="Compound Name",
            OH_k298="OH, {{cm^3 molecules^-1 s^-1}}",
        )
    )
    ```
    """
    from great_tables._helpers import UnitStr

    cases = cases if cases is not None else {}
    new_cases = cases | kwargs

    # If nothing is provided, return `data` unchanged
    if not new_cases:
        return self

    # Get the full list of column names for the data
    column_names = self._boxhead._get_columns()
    mod_columns = list(new_cases.keys())

    # Stop function if any of the column names specified are not in `cols_labels`
    # msg: "All column names provided must exist in the input `.data` table."
    _assert_list_is_subset(mod_columns, set_list=column_names)

    # Handle units syntax in labels (e.g., "Density ({{ppl / mi^2}})")
    new_kwargs: dict[str, UnitStr | str | BaseText] = {}

    for k, v in new_cases.items():
        if isinstance(v, str):
            unitstr_v = UnitStr.from_str(v)

            if len(unitstr_v.units_str) == 1 and isinstance(unitstr_v.units_str[0], str):
                new_kwargs[k] = unitstr_v.units_str[0]
            else:
                new_kwargs[k] = unitstr_v

        elif isinstance(v, BaseText):
            new_kwargs[k] = v

        else:
            raise ValueError(
                "Column labels must be strings or BaseText objects. Use `md()` or `html()` for formatting."
            )

    boxhead = self._boxhead._set_column_labels(new_kwargs)

    return self._replace(_boxhead=boxhead)


def cols_label_with(
    self: GTSelf, columns: SelectExpr = None, fn: Callable[[str], str | BaseText] | None = None
) -> GTSelf:
    """
    Relabel one or more columns using a function.

    When the column labels should all be changed in the same way (made uppercase, stripped of a
    prefix, or have their underscores replaced with spaces), writing them out one by one with
    [`cols_label()`](`great_tables.GT.cols_label`) is tedious. The
    [`cols_label_with()`](`great_tables.GT.cols_label_with`) method relabels columns with a
    function instead: the function is called with each column's label and returns its new label.
    With `fn=str.upper`, the label `"adj_close"` becomes `"ADJ_CLOSE"`, and with
    `fn=lambda x: x.replace("_", " ").title()`, it becomes `"Adj Close"`.

    By default, every column is relabeled, and `columns=` limits the change to some of them. The
    function receives each column's current label, which is the column name unless an earlier
    [`cols_label()`](`great_tables.GT.cols_label`) call changed it, so the two methods can be
    combined. It can return a plain string or a label made with [`md()`](`great_tables.md`) or
    [`html()`](`great_tables.html`) (as in `fn=lambda x: md(f"**{x}**")` for bold labels). Only
    plain-text labels are passed to the function: a label that was already made with `md()` or
    `html()`, or that uses units notation, is left as it is.

    As with [`cols_label()`](`great_tables.GT.cols_label`), relabeling a column doesn't rename it,
    so other methods still refer to the column by its name in the data. The [*Moving and
    Relabeling Columns*](../user-guide/column-labels.qmd#moving-and-relabeling-columns) section
    of the **User Guide** has more examples.

    Parameters
    ----------
    columns
        The columns to target. Can either be a single column name or a series of column names
        provided in a list.
    fn
        A function that accepts a column label as input and returns a new label as output. It can
        return a string or a label made with the [`md()`](`great_tables.md`) or
        [`html()`](`great_tables.html`) helper functions.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Examples
    --------
    Let's use a subset of the `sp500` dataset to create a table.

    ```{python}
    from great_tables import GT, md
    from great_tables.data import sp500

    gt_tbl = GT(sp500.head())
    gt_tbl
    ```

    We can pass `str.upper` to the `fn` parameter to convert all column labels to uppercase.

    ```{python}
    gt_tbl.cols_label_with(fn=str.upper)
    ```

    One useful use case is using [`md()`](`great_tables.md`), provided by **Great Tables**, to
    format column labels. For example, the following code demonstrates how to make the `date` and
    `adj_close` column labels bold using Markdown syntax.

    ```{python}
    gt_tbl.cols_label_with(["date", "adj_close"], lambda x: md(f"**{x}**"))
    ```
    """
    if fn is None:
        raise ValueError("Must provide the `fn=` parameter to use `cols_label_with()`.")

    # Get the full list of column names for the data
    column_names = self._boxhead._get_columns()

    if isinstance(columns, str):
        columns = [columns]
    if isinstance(columns, list):
        _assert_list_is_subset(
            [col for col in columns if isinstance(col, str)], set_list=column_names
        )
    elif columns is None:
        columns = column_names

    sel_cols = resolve_cols_c(data=self, expr=columns)

    # `fn` gets each column's current label (the column name, unless `cols_label()` changed it);
    # labels made with `md()`, `html()`, or units notation are left as they are
    labels = {col.var: col.column_label for col in self._boxhead}
    new_cases: dict[str, str | BaseText] = {}
    for col in sel_cols:
        label = labels[col]
        if isinstance(label, str):
            new_cases[col] = fn(label)

    boxhead = self._boxhead._set_column_labels(new_cases)

    return self._replace(_boxhead=boxhead)


def cols_align(self: GTSelf, align: str = "left", columns: SelectExpr = None) -> GTSelf:
    """
    Set the alignment of one or more columns.

    Alignment helps readers scan a column: numbers are easiest to compare when they're
    right-aligned, so their digits line up, while text reads best from the left. Great Tables
    already aligns each column by its type when the table is made (with `GT(auto_align=True)`, the
    default): numbers, dates, and times are right-aligned, booleans are centered, and text is
    left-aligned, unless every value is a number stored as text (like `"12"`), in which case the
    column is right-aligned too. The [`cols_align()`](`great_tables.GT.cols_align`) method
    changes that for the columns we choose, so `cols_align(align="center", columns="grade")`
    centers a column of letter grades.

    The alignment applies to both the column's label and its body cells. The `align=` argument
    takes `"left"` (the default), `"center"`, or `"right"`, and any other value raises an error.
    Without `columns=`, every column is aligned, so `cols_align()` with no arguments left-aligns
    the whole table. The stub (the row labels set with `rowname_col=` in
    [`GT()`](`great_tables.GT`)) is always left-aligned for now. Calling `cols_align()` again on a
    column replaces its alignment.

    To line up the numbers of a column on their decimal marks, use
    [`cols_align_decimal()`](`great_tables.GT.cols_align_decimal`). The alignment of single cells
    can be set with [`style.text()`](`great_tables.style.text`)'s `align=` in
    [`tab_style()`](`great_tables.GT.tab_style`). The [*Column Widths and
    Alignment*](../user-guide/column-labels.qmd#column-widths-and-alignment) section of the
    **User Guide** has more examples.

    Parameters
    ----------
    align
        The alignment to apply. Must be one of `"left"`, `"center"`, or `"right"`. By default,
        this is `"left"`.
    columns
        The columns to target. Can either be a single column name or a series of column names
        provided in a list. If `None`, the alignment is applied to all columns.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Examples
    --------
    Let's use the `countrypops` to create a small table. We can change the alignment of the
    `population` column with `cols_align()`. In this example, the column label and body cells of
    `population` will be aligned to the left.

    ```{python}
    from great_tables import GT
    from great_tables.data import countrypops

    countrypops_mini = countrypops.loc[countrypops["country_name"] == "San Marino"][
        ["country_name", "year", "population"]
    ].tail(5)

    (
        GT(countrypops_mini, rowname_col="year", groupname_col="country_name")
        .cols_align(align="left", columns="population")
    )
    ```

    """

    # Throw if `align` is not one of the three allowed values
    if align not in ("left", "center", "right"):
        raise ValueError("Align must be one of 'left', 'center', or 'right'.")

    # Get the full list of column names for the data
    column_names = self._boxhead._get_columns()

    # Upgrade `columns` to a list if `columns` is a string and not None
    if isinstance(columns, str):
        columns = [columns]
    if isinstance(columns, list):
        _assert_list_is_subset(
            [col for col in columns if isinstance(col, str)], set_list=column_names
        )
    elif columns is None:
        columns = column_names

    sel_cols = resolve_cols_c(data=self, expr=columns, excl_stub=False)

    # Set the alignment for each column
    return self._replace(_boxhead=self._boxhead._set_column_aligns(sel_cols, align=align))


def cols_align_decimal(
    self: GTSelf,
    columns: SelectExpr = None,
    dec_mark: str = ".",
    locale: str | None = None,
) -> GTSelf:
    """
    Align all numeric values in a column along the decimal mark.

    When the values of a column have different numbers of decimal places (as with
    `drop_trailing_zeros=True`, or with numbers that have a different precision), right-aligning
    them doesn't line up their digits: `1.2` and `-33.52` end at the same place, so their decimal
    marks don't. The [`cols_align_decimal()`](`great_tables.GT.cols_align_decimal`) method lines
    the values up on their decimal marks, which makes them much easier to scan and compare.

    It does this by padding the formatted values with figure spaces (spaces as wide as a digit)
    on both sides of the decimal mark, and by right-aligning the columns. A value without a
    decimal mark gets a space in its place, and suffixes like `%` or a closing parenthesis are
    taken into account. The padding is added after all formatting, so the method works with
    values formatted by any of the `fmt_*()` methods, and in LaTeX output the padding is written
    with `\\hphantom{}`. Only columns that are numeric in the data are aligned (by default, all of
    them), and any other targeted columns are left as they are. Missing values aren't padded.

    The decimal mark is `"."` by default, and `dec_mark=` sets another one, such as `","` for
    values formatted with `dec_mark=","`. A `locale=` (or the table's locale, set in
    [`GT()`](`great_tables.GT`)) takes precedence and supplies the locale's decimal mark, so the
    alignment matches values formatted for that locale. Since figure spaces are only as wide as
    the digits of fonts with tabular (fixed-width) numbers, the alignment is exact with those
    fonts. To set a column's alignment to left, center, or right instead, use
    [`cols_align()`](`great_tables.GT.cols_align`). The [*Column Widths and
    Alignment*](../user-guide/column-labels.qmd#column-widths-and-alignment) section of the
    **User Guide** covers column alignment more generally.

    Parameters
    ----------
    columns
        The columns to target. Can either be a single column name or a series of column names
        provided in a list. If `None`, all numeric columns are targeted.
    dec_mark
        The character used as the decimal mark in the formatted values. This is ignored if a
        `locale` is supplied.
    locale
        An optional locale identifier that can be used to obtain the decimal mark. If not set,
        the locale set in `GT(locale=...)`, if any, is used.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Examples
    --------
    Let's put some numbers with different numbers of decimal places in a table, format them with
    [`fmt_number()`](`great_tables.GT.fmt_number`) and align them on the decimal mark.

    ```{python}
    import polars as pl
    from great_tables import GT

    df = pl.DataFrame({"num": [1.2, -33.52, 9023.2, -283.527, None, 0.401, 41.0]})

    (
        GT(df)
        .fmt_number(columns="num", decimals=3, drop_trailing_zeros=True)
        .cols_align_decimal()
    )
    ```
    """
    from ._formats import _get_locale_dec_mark, _resolve_locale
    from ._gt_data import TextTransformInfo

    locale = _resolve_locale(self, locale=locale)
    dec_mark = _get_locale_dec_mark(default=dec_mark, locale=locale)

    if columns is None:
        columns = self._boxhead._get_columns()

    # Only columns that are numeric in the input data are aligned
    numeric_cols = [
        col
        for col in resolve_cols_c(data=self, expr=columns)
        if _is_numeric_dtype(self._tbl_data, col)
    ]

    if not numeric_cols:
        return self

    res = cols_align(self, align="right", columns=numeric_cols)

    # A `per_column` transform also receives the output context (the padding differs in LaTeX)
    transform = TextTransformInfo(
        loc=LocBody(columns=numeric_cols),
        fn=partial(_align_to_char, align_at=dec_mark),
        per_column=True,
    )
    return res._replace(_transforms=[*res._transforms, transform])


FIGURE_SPACE = "\u2007"
NO_BREAK_SPACE = "\u00a0"


def _align_to_char(values: list[str], align_at: str = ".", context: str = "html") -> list[str]:
    """Pad the formatted values of a column with figure spaces so that they line up on
    `align_at`. This follows `align_to_char()` in the R gt package.

    In LaTeX, the padding is written with `\\hphantom{}` (Unicode spaces such as the figure space
    aren't available in pdfLaTeX), and the values' escape sequences (e.g., `\\%`) are measured as
    the single character they print.
    """

    if context == "latex":
        return _align_to_char_latex(values, align_at=align_at)

    def _can_align(value: str) -> bool:
        return value != "NA" and (align_at in value or re.search(r"[0-9]", value) is not None)

    idx = [i for i, value in enumerate(values) if _can_align(value)]
    if not idx:
        return list(values)

    to_align = [values[i] for i in idx]

    lhs: list[str] = []
    rhs: list[str] = []
    for value in to_align:
        pieces = value.split(align_at)
        # Drop the empty piece left by a trailing decimal mark (e.g. "41.")
        if len(pieces) > 1 and pieces[-1] == "":
            pieces = pieces[:-1]
        lhs.append(pieces[0])
        rhs.append(align_at.join(pieces[1:]))

    max_lhs = max(len(x) for x in lhs)
    max_rhs = max(len(x) for x in rhs)
    lhs_pieces = [FIGURE_SPACE * (max_lhs - len(x)) + x for x in lhs]
    rhs_pieces = [x + FIGURE_SPACE * (max_rhs - len(x)) for x in rhs]

    # A suffix after the integer part of a value without a decimal mark (e.g. "41%" or "(41)") is
    # moved after the decimal mark, where it takes the place of padding
    for i, lhs_piece in enumerate(lhs_pieces):
        suffix = re.search(r"[^0-9]+$", lhs_piece)
        if suffix:
            extracted = suffix.group(0)
            lhs_pieces[i] = lhs_piece.replace(extracted, "")
            rhs_pieces[i] = re.sub(
                re.escape(FIGURE_SPACE * len(extracted)) + "$", "", extracted + rhs_pieces[i]
            )

    aligned = [left + align_at + right for left, right in zip(lhs_pieces, rhs_pieces)]
    has_parens = [re.search(r"\(.+?\)", x) is not None for x in aligned]
    no_dec_mark = [len(r) == 0 and align_at not in v for r, v in zip(rhs, to_align)]

    if any(align_at in value for value in to_align):
        # Values without a decimal mark get a space in its place
        aligned = [
            x.replace(align_at, " ", 1) if no_mark else x
            for x, no_mark in zip(aligned, no_dec_mark)
        ]
        aligned = [x + NO_BREAK_SPACE if parens else x for x, parens in zip(aligned, has_parens)]
    else:
        aligned = [
            x.replace(align_at, "", 1) if no_mark else x for x, no_mark in zip(aligned, no_dec_mark)
        ]
        aligned = [x if parens else x + NO_BREAK_SPACE for x, parens in zip(aligned, has_parens)]

    out = list(values)
    for i, x in zip(idx, aligned):
        out[i] = x
    return out


# A placeholder for the space that takes the place of a missing decimal mark in LaTeX, so that it
# can be written as a phantom decimal mark (a space isn't as wide)
_MISSING_MARK = "\ue0ff"


def _align_to_char_latex(values: list[str], align_at: str) -> list[str]:
    """`_align_to_char()` for LaTeX output (see there)."""

    from ._text import _latex_escape

    # Each escape sequence (e.g., `\%`, `\textless{}`) prints a single character, so it's
    # replaced by a single placeholder character while the values are aligned
    sequences: list[str] = []

    def encode(value: str) -> str:
        def placeholder(match: re.Match[str]) -> str:
            if match.group(0) not in sequences:
                sequences.append(match.group(0))
            return chr(0xE000 + sequences.index(match.group(0)))

        return re.sub(r"\\(?:[a-zA-Z]+(?:\{\})?|.)", placeholder, value)

    def decode(value: str) -> str:
        for k, sequence in enumerate(sequences):
            value = value.replace(chr(0xE000 + k), sequence)
        return value

    encoded = [encode(value) for value in values]
    aligned = _align_to_char(encoded, align_at=align_at)

    # Mark the spaces that replaced a missing decimal mark (the only spaces added by alignment)
    aligned = [
        x if x == e else x.replace(" ", _MISSING_MARK) if " " not in e else x
        for x, e in zip(aligned, encoded)
    ]

    phantom_mark = f"\\hphantom{{{_latex_escape(align_at)}}}"
    return [
        decode(
            x.replace(FIGURE_SPACE, "\\hphantom{0}")
            .replace(NO_BREAK_SPACE, "~")
            .replace(_MISSING_MARK, phantom_mark)
        )
        for x in aligned
    ]


def cols_label_rotate(
    self: GTSelf,
    columns: SelectExpr = None,
    dir: Literal["sideways-lr", "sideways-rl", "vertical-lr"] = "sideways-lr",
    align: Literal["left", "center", "right"] | None = None,
    padding: int = 8,
) -> GTSelf:
    """
    Rotate the column label for one or more columns.

    A table with many narrow columns (like a grid of yes/no answers, or counts by year) often has
    labels much wider than the values below them, so the labels set the widths of the columns.
    The [`cols_label_rotate()`](`great_tables.GT.cols_label_rotate`) method turns the text of the
    column labels so that it runs vertically, and the columns can then be as narrow as their
    values. Without `columns=`, every column label is rotated.

    The `dir=` argument sets the direction of the text: with the default `"sideways-lr"`, it reads
    from bottom to top, and with `"sideways-rl"` or `"vertical-lr"`, from top to bottom (the two
    differ only for CJK characters, which `"vertical-lr"` keeps upright; see the note below). A
    rotated label is kept on one line and centered across its column, so a long label makes the
    column labels row taller. The `align=` argument places a shorter label along that height:
    `"left"` puts it where its text starts (the bottom for `"sideways-lr"`, the top otherwise),
    `"right"` where it ends, and `"center"` in the middle, and by default the label sits at the
    bottom. The `padding=` argument sets the padding above and below the labels, in pixels.

    The rotation is done with CSS, so it applies to HTML output only: LaTeX output shows the
    labels unrotated. Line breaks in a label made with [`html()`](`great_tables.html`) aren't
    supported, since Safari shows only the first line. To relabel the columns first, use
    [`cols_label()`](`great_tables.GT.cols_label`), and to set the columns' widths, use
    [`cols_width()`](`great_tables.GT.cols_width`). The [*Rotating Column
    Labels*](../user-guide/column-labels.qmd#rotating-column-labels) section of the
    **User Guide** has more examples.

    Parameters
    ----------
    columns
        The columns to target. Can either be a single column name or a series of column names
        provided in a list. If `None`, the labels of all columns are rotated.
    dir
        A string that gives the direction of the text. Options: `"sideways-lr"`, `"sideways-rl"`,
        `"vertical-lr"`. See note for information on text layout.
    align
        The alignment to apply along the height of the column labels row. Must be one of `"left"`,
        `"center"`, `"right"`, or `None`. `"left"` places the label where its text starts (the
        bottom for `"sideways-lr"`, the top otherwise), `"right"` where it ends, and `"center"` in
        the middle. With `None`, the label is placed at the bottom.
    padding
        The vertical padding to apply to the column labels, in pixels. By default, this is `8`.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Notes
    -----
    The `dir` parameter uses the following keywords to alter the direction of the column label text.

    ##### `"sideways-lr"`

    For ltr scripts, content flows vertically from bottom to top. For rtl scripts, content flows
    vertically from top to bottom. Characters are set sideways toward the left.

    ##### `"sideways-rl"`

    For ltr scripts, content flows vertically from top to bottom. For rtl scripts, content flows
    vertically from bottom to top. Characters are set sideways toward the right.

    ##### `"vertical-lr"`

    Like `"sideways-rl"`, but CJK characters are kept upright rather than set sideways.

    Examples
    --------
    The example below rotates column labels such that the text is set to the left.

    ```{python}
    from great_tables import GT, style, loc, exibble

    exibble_sm = exibble[["num", "fctr", "row", "group"]]

    (
        GT(exibble_sm, rowname_col="row", groupname_col="group")
        .cols_label_rotate(columns=["num", "fctr"])
    )
    ```

    All three `dir` values can be compared side by side by assigning each direction to a different
    column and renaming the labels to the direction names.

    ```{python}
    (
        GT(exibble[["num", "char", "fctr"]])
        .cols_label(num="sideways-lr", char="sideways-rl", fctr="vertical-lr")
        .cols_label_rotate(columns="num", dir="sideways-lr")
        .cols_label_rotate(columns="char", dir="sideways-rl")
        .cols_label_rotate(columns="fctr", dir="vertical-lr")
    )
    ```

    `"sideways-rl"` and `"vertical-lr"` look the same with Latin text. They differ with CJK
    characters, which `"vertical-lr"` keeps upright.

    Other styles you provide won't override the column label rotation directives. Here we set the
    text to the right with `dir="vertical-lr"` and make the `fctr` label bold.

    ```{python}
    (
        GT(exibble_sm, rowname_col="row", groupname_col="group")
        .cols_label_rotate(columns=["num", "fctr"], dir="vertical-lr")
        .tab_style(style=style.text(weight="bold"), locations=loc.column_labels(["fctr"]))
    )
    ```

    A long label makes the column labels row taller, since a rotated label isn't wrapped. The
    `align=` argument places a shorter label along that height. Here `"center"` puts the `num`
    label in the middle.

    ```{python}
    (
        GT(exibble_sm, rowname_col="row", groupname_col="group")
        .cols_label({"fctr": "A longer description of the values"})
        .cols_label_rotate(columns="fctr")
        .cols_label_rotate(columns="num", align="center")
    )
    ```
    """
    # Throw if `align` is not one of the four allowed values
    if align not in (None, "left", "center", "right"):
        raise ValueError("Align must be one of `None`, 'left', 'center', or 'right'.")

    # Throw if `dir` is not one of the three allowed values
    if dir not in ("sideways-lr", "sideways-rl", "vertical-lr"):
        raise ValueError("Dir must be one of 'sideways-lr', 'sideways-rl', or 'vertical-lr'.")

    # If user doesn't set an align value then align to the bottom, which is left in the case of
    # "sideways-lr" and right in all other cases
    if not align:
        align = "left" if dir == "sideways-lr" else "right"

    # The label is rotated in a span (see `_wrap_rotated_column_label()`), so the cell centers it
    # across the column and `align` places it along the cell's height: "left" is where the text
    # starts, which is the bottom for "sideways-lr" and the top otherwise
    starts_at_bottom = dir == "sideways-lr"
    valign = {
        "left": "bottom" if starts_at_bottom else "top",
        "center": "middle",
        "right": "top" if starts_at_bottom else "bottom",
    }[align]

    # Select the columns as the style below does, so that the same columns are rotated
    sel_cols = resolve_cols_c(data=self, expr=columns)

    boxhead = self._boxhead._set_column_label_rotate(sel_cols, dir=dir)
    res = self._replace(_boxhead=boxhead).tab_style(
        style=CellStyleCss(
            f"text-align: center; vertical-align: {valign}; padding: {padding}px 0px;"
        ),
        locations=LocColumnLabels(columns=columns),
    )
    return res
