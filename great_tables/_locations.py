from __future__ import annotations

import itertools
import operator
from collections.abc import Sequence
from dataclasses import dataclass, fields, replace
from datetime import date
from functools import singledispatch
from numbers import Number
from typing import TYPE_CHECKING, Any, Literal, TypeAlias, TypeGuard, cast

from ._gt_data import (
    ColInfoTypeEnum,
    FootnoteInfo,
    FootnotePlacement,
    GTData,
    Spanners,
    StyleInfo,
)

# note that CellStyle is only used in annotations, but we need to import it at runtime, since
# singledispatch looks up the annotations of functions registered with a bare `@set_style.register`
# (not of those registered with their class, like the concretes of the resolve generic)
from ._styles import CellStyle, FromColumn
from ._tbl_data import (
    NpBool,
    NwExpr,
    PlDataFrame,
    PlExpr,
    PlSelectExpr,
    eval_filter,
    eval_mask,
    eval_select,
    eval_transform,
    get_column_names,
    is_na,
    is_series,
    n_rows,
    to_list,
)
from ._text import _process_text
from ._utils import is_list

if TYPE_CHECKING:
    from collections.abc import Callable

    import numpy as np
    from numpy.typing import NDArray

    from ._tbl_data import SelectExpr, SeriesLike, TblData
    from ._text import Text


@dataclass(frozen=True)
class FootnoteEntry:
    """A footnote specification that can be applied to a location along with styles."""

    footnote: str | Text
    placement: PlacementOptions = "auto"


def footnotes_split_style_list(
    entries: Sequence[CellStyle | FootnoteEntry],
) -> tuple[list[CellStyle], list[FootnoteInfo]]:
    """Split a list containing both styles and footnote entries.

    Returns a tuple of (styles, footnote_infos).
    """
    styles: list[CellStyle] = []
    footnote_infos: list[FootnoteInfo] = []

    for entry in entries:
        if isinstance(entry, FootnoteEntry):
            place = FootnotePlacement[entry.placement]
            # Convert Text to string using `_process_text()`
            footnote_str = _process_text(entry.footnote)
            footnote_info = FootnoteInfo(footnotes=[footnote_str], placement=place)
            footnote_infos.append(footnote_info)
        else:
            # It's a CellStyle
            styles.append(entry)

    return styles, footnote_infos


# Misc Types ===========================================================================

PlacementOptions: TypeAlias = Literal["auto", "left", "right"]
"""Where a footnote mark goes in a cell.

The `placement=` argument of [`tab_footnote()`](`great_tables.GT.tab_footnote`) takes one.
"""
RowMask: TypeAlias = "list[bool] | list[bool | None] | NDArray[Any]"
RowList: TypeAlias = "list[int] | list[str] | list[int | str] | RowMask"
RowScalar: TypeAlias = "bool | int | str | np.bool_ | np.integer[Any] | np.str_"
RowSelectCallable: TypeAlias = "Callable[[TblData], SeriesLike | PlExpr | RowMask]"
# Rows chosen without the data, as summary rows have no frame
RowLiteralSelectExpr: TypeAlias = "RowScalar | RowList | None"
RowSelectExpr: TypeAlias = "RowLiteralSelectExpr | PlExpr | NwExpr | RowSelectCallable"
"""A row selection, as the `rows=` arguments take.

It's a row index or (with a stub) a row name, a list of them, a list of booleans (one for each
row), a Polars or Narwhals expression, a function that takes the table's data and returns one of
those, or `None` for every row. A row name that is a number, boolean or date can be given by its
text, as in its label before any formatting (`"2024-01-01"` for a date). If a row name is exactly
that text, only that name is matched.
"""

# Locations ============================================================================
# TODO: these are called cells_* in gt. I prefixed them with Loc just to keep things
# straight while going through helpers.R, but no strong opinion on naming!


@dataclass
class CellPos:
    """The position of a cell in a DataFrame."""

    column: int
    row: int
    colname: str
    rowname: str | None = None


@dataclass
class Loc:
    """A location.

    The `loc.*()` classes, like [`loc.body()`](`great_tables.loc.body`), are locations, for the
    `locations=` argument of [`tab_style()`](`great_tables.GT.tab_style`) and
    [`tab_footnote()`](`great_tables.GT.tab_footnote`).
    """


@dataclass
class LocHeader(Loc):
    """Target the table header (title and subtitle).

    The header, added with [`tab_header()`](`great_tables.GT.tab_header`), holds the table's title
    and subtitle. The `loc.header()` location targets both of them at once, for use in the
    `locations=` argument of [`tab_style()`](`great_tables.GT.tab_style`): a fill or a font set
    this way applies to the title and the subtitle alike.

    To style only one of the two, use [`loc.title()`](`great_tables.loc.title`) or
    [`loc.subtitle()`](`great_tables.loc.subtitle`). A style can be set before the header is
    added, and it applies once there is one. Since a footnote mark needs a particular piece of
    text to go on, [`tab_footnote()`](`great_tables.GT.tab_footnote`) takes `loc.title()` or
    `loc.subtitle()` rather than `loc.header()`. The User Guide has more on this in [Location
    Selection](../user-guide/location-selection.qmd).

    Returns
    -------
    LocHeader
        A LocHeader object, which is used for a `locations=` argument if specifying the title of the
        table.

    Examples
    --------
    Let's use a subset of the `gtcars` dataset in a new table. We will style the entire table header
    (the 'title' and 'subtitle' parts. This can be done by using `locations=loc.header()` within
    [`tab_style()`](`great_tables.GT.tab_style`).

    ```{python}
    from great_tables import GT, style, loc
    from great_tables.data import gtcars

    (
        GT(gtcars[["mfr", "model", "msrp"]].head(5))
        .tab_header(
            title="Select Cars from the gtcars Dataset",
            subtitle="Only the first five cars are displayed"
        )
        .tab_style(
            style=style.fill(color="lightblue"),
            locations=loc.header()
        )
        .fmt_currency(columns="msrp", decimals=0)
    )
    ```
    """


@dataclass
class LocTitle(Loc):
    """Target the table title.

    The title is the first line of the table's header, added with
    [`tab_header()`](`great_tables.GT.tab_header`). The `loc.title()` location targets it, for use
    in the `locations=` argument of [`tab_style()`](`great_tables.GT.tab_style`) (to change its
    font, color or background, say) or of [`tab_footnote()`](`great_tables.GT.tab_footnote`) (to
    put a footnote mark after it).

    A style can be set before the header is added, and it applies once there is one; on a table
    without a title, it has no effect. The subtitle is targeted with
    [`loc.subtitle()`](`great_tables.loc.subtitle`), and both together with
    [`loc.header()`](`great_tables.loc.header`). The User Guide has more on this in [Location
    Selection](../user-guide/location-selection.qmd).

    Returns
    -------
    LocTitle
        A LocTitle object, which is used for a `locations=` argument if specifying the title of the
        table.

    Examples
    --------
    Let's use a subset of the `gtcars` dataset in a new table. We will style only the 'title' part
    of the table header (leaving the 'subtitle' part unaffected). This can be done by using
    `locations=loc.title()` within [`tab_style()`](`great_tables.GT.tab_style`).

    ```{python}
    from great_tables import GT, style, loc
    from great_tables.data import gtcars

    (
        GT(gtcars[["mfr", "model", "msrp"]].head(5))
        .tab_header(
            title="Select Cars from the gtcars Dataset",
            subtitle="Only the first five cars are displayed"
        )
        .tab_style(
            style=style.text(color="blue", size="large", weight="bold"),
            locations=loc.title()
        )
        .fmt_currency(columns="msrp", decimals=0)
    )
    ```
    """


@dataclass
class LocSubTitle(Loc):
    """Target the table subtitle.

    The subtitle is the second line of the table's header, added with the `subtitle=` argument of
    [`tab_header()`](`great_tables.GT.tab_header`). The `loc.subtitle()` location targets it, for
    use in the `locations=` argument of [`tab_style()`](`great_tables.GT.tab_style`) or of
    [`tab_footnote()`](`great_tables.GT.tab_footnote`) (to put a footnote mark after it).

    A style can be set before the header is added, and it applies once there is one; on a table
    without a subtitle, it has no effect. The title is targeted with
    [`loc.title()`](`great_tables.loc.title`), and both together with
    [`loc.header()`](`great_tables.loc.header`). The User Guide has more on this in [Location
    Selection](../user-guide/location-selection.qmd).

    Returns
    -------
    LocSubTitle
        A LocSubTitle object, which is used for a `locations=` argument if specifying the subtitle
        of the table.

    Examples
    --------
    Let's use a subset of the `gtcars` dataset in a new table. We will style only the 'subtitle'
    part of the table header (leaving the 'title' part unaffected). This can be done by using
    `locations=loc.subtitle()` within [`tab_style()`](`great_tables.GT.tab_style`).

    ```{python}
    from great_tables import GT, style, loc
    from great_tables.data import gtcars

    (
        GT(gtcars[["mfr", "model", "msrp"]].head(5))
        .tab_header(
            title="Select Cars from the gtcars Dataset",
            subtitle="Only the first five cars are displayed"
        )
        .tab_style(
            style=style.fill(color="lightblue"),
            locations=loc.subtitle()
        )
        .fmt_currency(columns="msrp", decimals=0)
    )
    ```
    """


@dataclass
class LocStubhead(Loc):
    """Target the stubhead.

    The stubhead is the cell above the stub, beside the column labels, where a label for the row
    labels can go (set with [`tab_stubhead()`](`great_tables.GT.tab_stubhead`)). The
    `loc.stubhead()` location targets it, for use in the `locations=` argument of
    [`tab_style()`](`great_tables.GT.tab_style`) or of
    [`tab_footnote()`](`great_tables.GT.tab_footnote`).

    The stubhead exists only in a table with a stub (made with `rowname_col=` in `GT()` or with
    [`tab_stub()`](`great_tables.GT.tab_stub`)), so on a table without one, a style here has no
    effect. The row labels below it are targeted with [`loc.stub()`](`great_tables.loc.stub`),
    and the column labels beside it with
    [`loc.column_labels()`](`great_tables.loc.column_labels`). The User Guide has more on this in
    [Location Selection](../user-guide/location-selection.qmd).

    Returns
    -------
    LocStubhead
        A LocStubhead object, which is used for a `locations=` argument if specifying the stubhead
        of the table.

    Examples
    --------
    Let's use a subset of the `gtcars` dataset in a new table. This table contains a stub (produced
    by setting `rowname_col="model"` in the initial `GT()` call). The stubhead is given a label by
    way of the [`tab_stubhead()`](`great_tables.GT.tab_stubhead`) method and this label can be
    styled by using `locations=loc.stubhead()` within [`tab_style()`](`great_tables.GT.tab_style`).

    ```{python}
    from great_tables import GT, style, loc
    from great_tables.data import gtcars

    (
        GT(
            gtcars[["mfr", "model", "hp", "trq", "msrp"]].head(5),
            rowname_col="model",
            groupname_col="mfr"
        )
        .tab_stubhead(label="car")
        .tab_style(
            style=style.text(color="red", weight="bold"),
            locations=loc.stubhead()
        )
        .fmt_integer(columns=["hp", "trq"])
        .fmt_currency(columns="msrp", decimals=0)
    )
    ```
    """


@dataclass
class LocStubheadLabel(Loc):
    """Target the stubhead label."""


@dataclass
class LocColumnHeader(Loc):
    """Target column spanners and column labels.

    The column header is the part of the table above the body that holds the column labels and,
    above them, any spanner labels. The `loc.column_header()` location targets all of these at
    once, for use in the `locations=` argument of [`tab_style()`](`great_tables.GT.tab_style`), so
    that the whole column header can be given one look.

    The stubhead, beside the column labels, isn't part of it, and is targeted with
    [`loc.stubhead()`](`great_tables.loc.stubhead`). To target only some of the labels, use
    [`loc.column_labels()`](`great_tables.loc.column_labels`) or
    [`loc.spanner_labels()`](`great_tables.loc.spanner_labels`), which also work with
    [`tab_footnote()`](`great_tables.GT.tab_footnote`) (a footnote mark needs a particular label
    to go on). The User Guide has more on this in [Location
    Selection](../user-guide/location-selection.qmd).

    Returns
    -------
    LocColumnHeader
        A LocColumnHeader object, which is used for a `locations=` argument if specifying the column
        header of the table.

    Examples
    --------
    Let's use a subset of the `gtcars` dataset in a new table. We create spanner labels through
    use of the [`tab_spanner()`](`great_tables.GT.tab_spanner`) method; this gives us a column
    header with a mix of column labels and spanner labels. We will style the entire column header at
    once by using `locations=loc.column_header()` within
    [`tab_style()`](`great_tables.GT.tab_style`).

    ```{python}
    from great_tables import GT, style, loc
    from great_tables.data import gtcars

    (
        GT(gtcars[["mfr", "model", "hp", "trq", "msrp"]].head(5))
        .tab_spanner(
            label="performance",
            columns=["hp", "trq"]
        )
        .tab_spanner(
            label="make and model",
            columns=["mfr", "model"]
        )
        .tab_style(
            style=[
                style.text(color="white", weight="bold"),
                style.fill(color="steelblue")
            ],
            locations=loc.column_header()
        )
        .fmt_integer(columns=["hp", "trq"])
        .fmt_currency(columns="msrp", decimals=0)
    )
    ```
    """


@dataclass
class LocColumnLabels(Loc):
    """Target column labels.

    The column labels sit at the top of each column, naming what's in it. The `loc.column_labels()`
    location targets them, for use in the `locations=` argument of
    [`tab_style()`](`great_tables.GT.tab_style`) or of
    [`tab_footnote()`](`great_tables.GT.tab_footnote`) (a footnote on a label often explains a
    column's units or how its values were measured).

    By default, every column label is targeted, and `columns=` picks some of them, in the same
    ways as in the `columns=` arguments of the formatting methods: by name, by position, or with a
    Narwhals or Polars selector (like `ncs.matches("^n")` or `cs.starts_with("n")`). A name that
    isn't a column of the table raises a `ValueError`. The stub and row group columns have no column
    label, so they're skipped; the label above the stub is the stubhead, targeted with
    [`loc.stubhead()`](`great_tables.loc.stubhead`). The spanner labels above the column labels
    are targeted with [`loc.spanner_labels()`](`great_tables.loc.spanner_labels`), and both
    together with [`loc.column_header()`](`great_tables.loc.column_header`). The User Guide has
    more on this in [Location Selection](../user-guide/location-selection.qmd#column-labels).

    Parameters
    ----------
    columns
        The columns to target. Can either be a single column name or a series of column names
        provided in a list, as well as column positions or a Narwhals or Polars selector. If no
        columns are specified, all columns are targeted.

    Returns
    -------
    LocColumnLabels
        A LocColumnLabels object, which is used for a `locations=` argument if specifying the
        table's column labels.

    Examples
    --------
    Let's use a subset of the `gtcars` dataset in a new table. We will style all three of the column
    labels by using `locations=loc.column_labels()` within
    [`tab_style()`](`great_tables.GT.tab_style`). Note that no specification of `columns=` is needed
    here because we want to target all columns.

    ```{python}
    from great_tables import GT, style, loc
    from great_tables.data import gtcars

    (
        GT(gtcars[["mfr", "model", "msrp"]].head(5))
        .tab_style(
            style=style.text(color="blue", size="large", weight="bold"),
            locations=loc.column_labels()
        )
    )
    ```
    """

    columns: SelectExpr = None


@dataclass
class LocSpannerLabels(Loc):
    """Target spanner labels.

    Spanner labels sit above the column labels, each spanning the group of columns it names (made
    with [`tab_spanner()`](`great_tables.GT.tab_spanner`) or
    [`tab_spanner_delim()`](`great_tables.GT.tab_spanner_delim`)). The `loc.spanner_labels()`
    location targets some of them by their IDs, for use in the `locations=` argument of
    [`tab_style()`](`great_tables.GT.tab_style`) or of
    [`tab_footnote()`](`great_tables.GT.tab_footnote`).

    The `ids=` argument selects spanners by their IDs, where a spanner's ID is its label unless
    another was given with `id=` in `tab_spanner()`. It also takes index positions, a function of
    the ID, or a Polars selector (or a list mixing these), and leaving it as `None` targets every
    spanner. However they're selected, the spanners come back in the table's order. An ID that
    isn't in the table raises a `ValueError` and a position past the last spanner raises an
    `IndexError`. To style every spanner along with the column labels, use
    [`loc.column_header()`](`great_tables.loc.column_header`), and to target column labels, use
    [`loc.column_labels()`](`great_tables.loc.column_labels`). The User Guide has more on this in
    [Location Selection](../user-guide/location-selection.qmd#column-labels).

    Parameters
    ----------
    ids
        The spanner labels to target. Can either be a single ID value or index position, a list of
        these, a function that takes a spanner ID and returns `True` or `False`, or a Polars
        selector. Providing `None` (the default) targets all spanner labels.

    Returns
    -------
    LocSpannerLabels
        A LocSpannerLabels object, which is used for a `locations=` argument if specifying the
        table's spanner labels.

    Examples
    --------
    Let's use a subset of the `gtcars` dataset in a new table. We create two spanner labels through
    two separate calls of the [`tab_spanner()`](`great_tables.GT.tab_spanner`) method. In each of
    those, the text supplied to `label=` argument is used as the ID value (since no `id=` is
    given). We will style only the spanner label having the text
    `"performance"` by using `locations=loc.spanner_labels(ids=["performance"])` within
    [`tab_style()`](`great_tables.GT.tab_style`).

    ```{python}
    from great_tables import GT, style, loc
    from great_tables.data import gtcars

    (
        GT(gtcars[["mfr", "model", "hp", "trq", "msrp"]].head(5))
        .tab_spanner(
            label="performance",
            columns=["hp", "trq"]
        )
        .tab_spanner(
            label="make and model",
            columns=["mfr", "model"]
        )
        .tab_style(
            style=style.text(color="blue", weight="bold"),
            locations=loc.spanner_labels(ids=["performance"])
        )
        .fmt_integer(columns=["hp", "trq"])
        .fmt_currency(columns="msrp", decimals=0)
    )
    ```
    """

    ids: SelectExpr = None


@dataclass
class LocStub(Loc):
    """Target the table stub.

    The stub is the column of row labels at the left of the table, made with `rowname_col=` in
    `GT()` or with [`tab_stub()`](`great_tables.GT.tab_stub`). The `loc.stub()` location targets
    its cells, for use in the `locations=` argument of
    [`tab_style()`](`great_tables.GT.tab_style`) or of
    [`tab_footnote()`](`great_tables.GT.tab_footnote`).

    By default, every row label is targeted, and `rows=` picks some of them: by label (like
    `"banana"`), by row index (from `0`, in the order of the data), with a Narwhals or Polars
    expression on the data's columns (like `nw.col("n") > 3` or `pl.col("n") > 3`), or with a list
    that mixes labels and indices. A label that isn't in the stub matches nothing, and on a table
    without a stub, a style here has no effect. With a hierarchical stub (`rowname_col=` given a
    list of columns), `columns=` picks the stub columns to target.

    The labels of the summary rows are targeted with
    [`loc.summary_stub()`](`great_tables.loc.summary_stub`) and
    [`loc.grand_summary_stub()`](`great_tables.loc.grand_summary_stub`), the cell above the stub
    with [`loc.stubhead()`](`great_tables.loc.stubhead`), and the rest of a row with
    [`loc.body()`](`great_tables.loc.body`). The User Guide has more on this in [Location
    Selection](../user-guide/location-selection.qmd#row-and-group-names).

    Parameters
    ----------
    rows
        The rows to target within the stub. Can either be a single row name or a series of row names
        provided in a list. If no rows are specified, all rows are targeted. With a hierarchical
        stub and no `columns=`, row names are matched against the values in every stub column, so
        the name of an outer level targets all of the rows under it. A row name that is a number,
        boolean or date can also be given by its text, as in its label before any formatting
        (`"2022"` for `2022`, `"1.50"` for `Decimal("1.50")`, `"2024-01-01"` for a date). If a row
        name is exactly that text, only that name is matched.
    columns
        For a hierarchical stub (where `rowname_col=` is a list of columns), the stub column(s) to
        target, as a column name or a list of names. By default, all of the stub columns are
        targeted. When `columns=` is given, row names in `rows=` are matched against the values in
        those columns (rather than against the row labels), and a cell that is merged across
        several rows is targeted if any of its rows are.

    Returns
    -------
    LocStub
        A LocStub object, which is used for a `locations=` argument if specifying the table's stub.

    Examples
    --------
    Let's use a subset of the `gtcars` dataset in a new table. We will style the entire table stub
    (the row labels) by using `locations=loc.stub()` within
    [`tab_style()`](`great_tables.GT.tab_style`).

    ```{python}
    from great_tables import GT, style, loc
    from great_tables.data import gtcars

    (
        GT(
            gtcars[["mfr", "model", "hp", "trq", "msrp"]].head(5),
            rowname_col="model",
            groupname_col="mfr"
        )
        .tab_stubhead(label="car")
        .tab_style(
            style=[
                style.text(color="crimson", weight="bold"),
                style.fill(color="lightgray")
            ],
            locations=loc.stub()
        )
        .fmt_integer(columns=["hp", "trq"])
        .fmt_currency(columns="msrp", decimals=0)
    )
    ```

    With a hierarchical stub, `columns=` targets a single level. Here, the manufacturer cells for
    the Ferrari rows are highlighted, leaving the model names as they are.

    ```{python}
    (
        GT(gtcars[["mfr", "model", "hp", "trq", "msrp"]].head(6), rowname_col=["mfr", "model"])
        .tab_style(
            style=style.fill(color="lightgray"),
            locations=loc.stub(rows="Ferrari", columns="mfr")
        )
        .fmt_integer(columns=["hp", "trq"])
        .fmt_currency(columns="msrp", decimals=0)
    )
    ```
    """

    rows: RowSelectExpr = None
    columns: str | list[str] | None = None


@dataclass
class LocRowGroups(Loc):
    """Target row groups.

    In a table with row groups (made with `groupname_col=` in `GT()` or with
    [`tab_stub()`](`great_tables.GT.tab_stub`)), each group's rows are introduced by a label that
    spans the table. The `loc.row_groups()` location targets these group labels, for use in the
    `locations=` argument of [`tab_style()`](`great_tables.GT.tab_style`) or of
    [`tab_footnote()`](`great_tables.GT.tab_footnote`).

    By default, every group label is targeted, and `rows=` picks some of them: by group name, or by
    the rows of the data, in which case the groups that those rows belong to are targeted. So
    `rows=1` targets the group of the data's second row, and `rows=pl.col("group") == "b"` targets
    group `"b"`. A name that isn't a group matches nothing, and on a table without row groups, a
    style here has no effect.

    The rows within the groups are targeted with [`loc.stub()`](`great_tables.loc.stub`) and
    [`loc.body()`](`great_tables.loc.body`), and a group's summary rows with
    [`loc.summary()`](`great_tables.loc.summary`). The User Guide has more on this in [Groups by
    Name and Position](../user-guide/location-selection.qmd#groups-by-name-and-position).

    Parameters
    ----------
    rows
        The row groups to target. Can either be a single group name or a series of group names
        provided in a list, as well as row indices or a Narwhals or Polars expression (the groups
        that the selected rows belong to are targeted). If no groups are specified, all are
        targeted. A group of numbers, booleans or dates can also be given by its text, as in its
        heading before any formatting (`"2022"` for `2022`, `"1.50"` for `Decimal("1.50")`,
        `"2024-01-01"` for a date). If a group name is exactly that text, only that group is
        matched. Otherwise, a text that more than one group has (`"0.1"` for both `0.1` and
        `Decimal("0.1")`) matches none of them.

    Returns
    -------
    LocRowGroups
        A LocRowGroups object, which is used for a `locations=` argument if specifying the table's
        row groups.

    Examples
    --------
    Let's use a subset of the `gtcars` dataset in a new table. We will style all of the cells
    comprising the row group labels by using `locations=loc.row_groups()` within
    [`tab_style()`](`great_tables.GT.tab_style`).

    ```{python}
    from great_tables import GT, style, loc
    from great_tables.data import gtcars

    (
        GT(
            gtcars[["mfr", "model", "hp", "trq", "msrp"]].head(5),
            rowname_col="model",
            groupname_col="mfr"
        )
        .tab_stubhead(label="car")
        .tab_style(
            style=[
                style.text(color="crimson", weight="bold"),
                style.fill(color="lightgray")
            ],
            locations=loc.row_groups()
        )
        .fmt_integer(columns=["hp", "trq"])
        .fmt_currency(columns="msrp", decimals=0)
    )
    ```
    """

    rows: RowSelectExpr = None


@dataclass
class LocSummaryStub(Loc):
    """Target the group summary stub.

    Group summary rows, added with [`summary_rows()`](`great_tables.GT.summary_rows`), each have a
    label in the stub (like `"Min"` or `"Max"`). The `loc.summary_stub()` location targets these
    labels, for use in the `locations=` argument of
    [`tab_style()`](`great_tables.GT.tab_style`) or of
    [`tab_footnote()`](`great_tables.GT.tab_footnote`).

    By default, the labels of every group's summary rows are targeted. The `groups=` argument
    picks the groups by name, and `rows=` picks summary rows by label or by position within each
    group's summary rows (from `0`), so `rows="Max"` targets the `"Max"` label of every group. A
    group or a label that doesn't match matches nothing, and on a table without group summary rows,
    a style here has no effect.

    The values in the summary rows are targeted with [`loc.summary()`](`great_tables.loc.summary`),
    and the labels of the grand summary rows with
    [`loc.grand_summary_stub()`](`great_tables.loc.grand_summary_stub`). The User Guide has more on
    this in [Styling the Whole
    Table](../user-guide/styling-the-whole-table.qmd#group-summary-rows).

    Parameters
    ----------
    groups
        The groups to target. Can be a list of group IDs or a single group ID string. A group of
        numbers, booleans or dates can also be given by its text, as in its heading (`"2022"` for
        `2022`). If `None`, all groups with summary rows are targeted.
    rows
        The rows to target within the summary stub. Can either be a single row name or a
        series of row names provided in a list. If no rows are specified, all summary rows
        are targeted.

    Returns
    -------
    LocSummaryStub
        A LocSummaryStub object, which is used for a `locations=` argument if specifying the
        table's group summary rows' labels.

    Examples
    --------
    Let's use a subset of the `gtcars` dataset in a new table. We will style the entire group
    summary stub (the row labels) by using `locations=loc.summary_stub()` within
    [`tab_style()`](`great_tables.GT.tab_style`).

    ```{python}
    import polars as pl
    from great_tables import GT, data, style, loc, vals

    gtcars_mini = (
        data.pl.gtcars
        .select(["mfr", "model", "hp", "trq"])
        .head(12)
    )

    (
        GT(gtcars_mini, rowname_col="model", groupname_col="mfr")
        .summary_rows(
            fns={
                "Min": pl.col("hp", "trq").min(),
                "Max": pl.col("hp", "trq").max(),
            },
            fmt=vals.fmt_integer,
        )
        .tab_style(
            style=[style.text(color="crimson", weight="bold"), style.fill(color="lightgray")],
            locations=loc.summary_stub(),
        )
    )
    ```
    """

    groups: list[str] | str | None = None
    rows: RowLiteralSelectExpr = None


@dataclass
class LocGrandSummaryStub(Loc):
    """Target the grand summary stub.

    Grand summary rows, added with [`grand_summary_rows()`](`great_tables.GT.grand_summary_rows`),
    summarize the whole table, and each has a label in the stub (like `"Total"`). The
    `loc.grand_summary_stub()` location targets these labels, for use in the `locations=` argument
    of [`tab_style()`](`great_tables.GT.tab_style`) or of
    [`tab_footnote()`](`great_tables.GT.tab_footnote`).

    By default, every grand summary row's label is targeted, and `rows=` picks some of them by
    label or by position (from `0`). Positions count the rows at the top of the table
    (`side="top"`) first, then those at the bottom. A label that doesn't match matches nothing,
    and on a table without grand summary rows, a style here has no effect.

    The values in the grand summary rows are targeted with
    [`loc.grand_summary()`](`great_tables.loc.grand_summary`), and the labels of the group summary
    rows with [`loc.summary_stub()`](`great_tables.loc.summary_stub`). The User Guide has more on
    this in [Styling the Whole
    Table](../user-guide/styling-the-whole-table.qmd#grand-summary-rows).

    Parameters
    ----------
    rows
        The rows to target within the grand summary stub. Can either be a single row name or a
        series of row names provided in a list. If no rows are specified, all grand summary rows
        are targeted. Note that if rows are targeted by index, top and bottom grand summary rows
        are indexed as one combined list starting with the top rows.

    Returns
    -------
    LocGrandSummaryStub
        A LocGrandSummaryStub object, which is used for a `locations=` argument if specifying the
        table's grand summary rows' labels.

    Examples
    --------
    Let's use a subset of the `gtcars` dataset in a new table. We will style the entire table grand
    summary stub (the row labels) by using `locations=loc.grand_summary_stub()` within
    [`tab_style()`](`great_tables.GT.tab_style`).

    ```{python}
    from great_tables import GT, style, loc, vals
    from great_tables.data import gtcars

    (
        GT(
            gtcars[["mfr", "model", "hp", "trq", "mpg_c"]].head(6),
            rowname_col="model",
        )
        .fmt_integer(columns=["hp", "trq", "mpg_c"])
        .grand_summary_rows(
            fns={
                "Min": lambda df: df.min(numeric_only=True),
                "Max": lambda x: x.max(numeric_only=True),
            },
            side="top",
            fmt=vals.fmt_integer,
        )
        .tab_style(
            style=[style.text(color="crimson", weight="bold"), style.fill(color="lightgray")],
            locations=loc.grand_summary_stub(),
        )
    )
    ```
    """

    rows: RowLiteralSelectExpr = None


@dataclass
class LocBody(Loc):
    # TODO: these can be tidyselectors
    """Target data cells in the table body.

    The body holds the table's data cells, the values of each row and column. The `loc.body()`
    location targets them, for use in the `locations=` argument of
    [`tab_style()`](`great_tables.GT.tab_style`) (to highlight a column, the rows that meet a
    condition, or particular cells) or of [`tab_footnote()`](`great_tables.GT.tab_footnote`) (to
    explain a particular value).

    By default, every body cell is targeted. The `columns=` argument picks columns by name, by
    position, or with a Narwhals or Polars selector, and a name that isn't a column raises a
    `ValueError`. The `rows=` argument picks rows by index (from `0`, in the order of the data, with
    `-1` for the last row), by stub label, with a Narwhals expression (like `nw.col("n") > 3`, on
    any table), with a Polars expression (on a Polars table), or with a function that takes the
    DataFrame and returns a boolean Series; a label that doesn't match matches nothing. The cells
    targeted are those in both the chosen columns and the chosen rows. The `mask=` argument targets
    cells by a condition on each cell instead (like `mask=nw.col("a", "b") > 25`, for every cell of
    `a` and `b` over 25), and it can't be combined with `columns=` or `rows=` (doing so raises a
    `ValueError`).

    Styles on hidden columns aren't shown, and to style cells by their values without writing the
    condition as a location, use [`tab_style_body()`](`great_tables.GT.tab_style_body`). The row
    labels are targeted with [`loc.stub()`](`great_tables.loc.stub`), and the summary rows with
    [`loc.summary()`](`great_tables.loc.summary`) and
    [`loc.grand_summary()`](`great_tables.loc.grand_summary`). The User Guide has more on this in
    [Styling the Table Body](../user-guide/styling-the-table-body.qmd).

    :::{.callout-warning}
    `mask=` is still experimental.
    :::

    Parameters
    ----------
    columns
        The columns to target. Can either be a single column name or a series of column names
        provided in a list. The stub and row group columns aren't part of the body: naming one
        raises an error (use [`loc.stub()`](`great_tables.loc.stub`) or
        [`loc.row_groups()`](`great_tables.loc.row_groups`) instead), and column selectors skip
        them.
    rows
        The rows to target. Can either be a single row name or a series of row names provided in a
        list, as well as row indices, a Narwhals expression, a Polars expression (on a Polars
        DataFrame), or a function that takes the DataFrame and returns a boolean Series. A row
        where the expression's value is missing isn't targeted. If no rows are specified, all rows
        are targeted. A row name that is a number, boolean or date can also be given by its text,
        as in its label before any formatting (`"2022"` for `2022`, `"1.50"` for
        `Decimal("1.50")`, `"2024-01-01"` for a date). If a row name is exactly that text, only that
        name is matched.
        On a `GTI` table of a lazy frame, the expression applies to each page of rows separately. A
        row-by-row condition gives the correct rows. An aggregation (like a comparison with the mean
        or the maximum) uses only the rows of that page.
    mask
        The cells to target, as a Narwhals expression (or, on a Polars DataFrame, a Polars
        expression) that gives a boolean column for each column whose cells it targets. A cell
        whose value is missing isn't targeted. This argument must be used exclusively and cannot
        be combined with the `columns=` or `rows=` arguments.
        On a `GTI` table of a lazy frame, the expression applies to each page of rows separately, as
        with `rows=`.

    Returns
    -------
    LocBody
        A LocBody object, which is used for a `locations=` argument if specifying the table body.

    Examples
    --------
    Let's use a subset of the `gtcars` dataset in a new table. We will style all of the body cells
    by using `locations=loc.body()` within [`tab_style()`](`great_tables.GT.tab_style`).

    ```{python}
    from great_tables import GT, style, loc
    from great_tables.data import gtcars

    (
        GT(
            gtcars[["mfr", "model", "hp", "trq", "msrp"]].head(5),
            rowname_col="model",
            groupname_col="mfr"
        )
        .tab_stubhead(label="car")
        .tab_style(
            style=[
                style.text(color="darkblue", weight="bold"),
                style.fill(color="gainsboro")
            ],
            locations=loc.body()
        )
        .fmt_integer(columns=["hp", "trq"])
        .fmt_currency(columns="msrp", decimals=0)
    )
    ```
    """

    columns: SelectExpr = None
    rows: RowSelectExpr = None
    mask: PlExpr | NwExpr | None = None


@dataclass
class LocSummary(Loc):
    """Target the data cells in group summary rows.

    Group summary rows, added with [`summary_rows()`](`great_tables.GT.summary_rows`), show values
    computed from each group's rows (like a group's minimum or total). The `loc.summary()` location
    targets the cells with these values, for use in the `locations=` argument of
    [`tab_style()`](`great_tables.GT.tab_style`) or of
    [`tab_footnote()`](`great_tables.GT.tab_footnote`).

    By default, every cell of every group's summary rows is targeted. The `groups=` argument picks
    the groups by name, `columns=` picks columns as in [`loc.body()`](`great_tables.loc.body`),
    and `rows=` picks summary rows by label (like `"Max"`) or by position within each group's
    summary rows (from `0`). A group or a label that doesn't match matches nothing, and on a table
    without group summary rows, a style here has no effect.

    The labels of the summary rows are targeted with
    [`loc.summary_stub()`](`great_tables.loc.summary_stub`), and the grand summary rows with
    [`loc.grand_summary()`](`great_tables.loc.grand_summary`). The User Guide has more on this in
    [Styling the Whole Table](../user-guide/styling-the-whole-table.qmd#group-summary-rows).

    Parameters
    ----------
    groups
        The groups to target. Can be a list of group IDs or a single group ID string. A group of
        numbers, booleans or dates can also be given by its text, as in its heading (`"2022"` for
        `2022`). If `None`, all groups with summary rows are targeted.
    columns
        The columns to target. Can either be a single column name or a series of column names
        provided in a list. If no columns are specified, all columns are targeted.
    rows
        The rows to target, by the labels of the summary rows or by their positions (from `0`)
        within each group's summary rows. If no rows are specified, all summary rows are targeted.

    Returns
    -------
    LocSummary
        A LocSummary object, which is used for a `locations=` argument if specifying the
        table's group summary rows.

    Examples
    --------
    Let's use a subset of the `gtcars` dataset in a new table. We will style all of the group
    summary cells by using `locations=loc.summary()` within
    [`tab_style()`](`great_tables.GT.tab_style`).

    ```{python}
    import polars as pl
    from great_tables import GT, data, style, loc, vals

    gtcars_mini = (
        data.pl.gtcars
        .select(["mfr", "model", "hp", "trq"])
        .head(12)
    )

    (
        GT(gtcars_mini, rowname_col="model", groupname_col="mfr")
        .summary_rows(
            fns={
                "Min": pl.col("hp", "trq").min(),
                "Max": pl.col("hp", "trq").max(),
            },
            fmt=vals.fmt_integer,
        )
        .tab_style(
            style=[style.text(color="crimson"), style.fill(color="lightgray")],
            locations=loc.summary(),
        )
    )
    ```
    """

    groups: list[str] | str | None = None
    columns: SelectExpr = None
    rows: RowLiteralSelectExpr = None


@dataclass
class LocGrandSummary(Loc):
    """Target the data cells in grand summary rows.

    Grand summary rows, added with [`grand_summary_rows()`](`great_tables.GT.grand_summary_rows`),
    show values computed from all of the table's rows (like a total for each column). The
    `loc.grand_summary()` location targets the cells with these values, for use in the
    `locations=` argument of [`tab_style()`](`great_tables.GT.tab_style`) or of
    [`tab_footnote()`](`great_tables.GT.tab_footnote`).

    By default, every cell of the grand summary rows is targeted. The `columns=` argument picks
    columns as in [`loc.body()`](`great_tables.loc.body`), and `rows=` picks rows by label (like
    `"Total"`) or by position (from `0`), where the rows at the top of the table (`side="top"`)
    come first, then those at the bottom. A label that doesn't match matches nothing, and on a
    table without grand summary rows, a style here has no effect.

    The labels of the grand summary rows are targeted with
    [`loc.grand_summary_stub()`](`great_tables.loc.grand_summary_stub`), and the group summary
    rows with [`loc.summary()`](`great_tables.loc.summary`). The User Guide has more on this in
    [Styling the Whole Table](../user-guide/styling-the-whole-table.qmd#grand-summary-rows).

    Parameters
    ----------
    columns
        The columns to target. Can either be a single column name or a series of column names
        provided in a list. If no columns are specified, all columns are targeted.
    rows
        The rows to target. Can either be a single row name or a series of row names provided in a
        list. Note that if rows are targeted by index, top and bottom grand summary rows are indexed
        as one combined list starting with the top rows.
    mask
        Reserved for cell-based selection with a Polars expression (as in
        [`loc.body()`](`great_tables.loc.body`)). This isn't yet implemented for grand summary
        rows: using it raises a `NotImplementedError`.

    Returns
    -------
    LocGrandSummary
        A LocGrandSummary object, which is used for a `locations=` argument if specifying the
        table's grand summary rows.

    Examples
    --------
    Let's use a subset of the `gtcars` dataset in a new table. We will style all of the grand
    summary cells by using `locations=loc.grand_summary()` within
    [`tab_style()`](`great_tables.GT.tab_style`).

    ```{python}
    from great_tables import GT, style, loc, vals
    from great_tables.data import gtcars

    (
        GT(
            gtcars[["mfr", "model", "hp", "trq", "mpg_c"]].head(6),
            rowname_col="model",
        )
        .fmt_integer(columns=["hp", "trq", "mpg_c"])
        .grand_summary_rows(
            fns={
                "Min": lambda df: df.min(numeric_only=True),
                "Max": lambda x: x.max(numeric_only=True),
            },
            side="top",
            fmt=vals.fmt_integer,
        )
        .tab_style(
            style=[style.text(color="crimson", weight="bold"), style.fill(color="lightgray")],
            locations=loc.grand_summary(),
        )
    )
    ```
    """

    # TODO: these can be tidyselectors
    columns: SelectExpr = None
    rows: RowLiteralSelectExpr = None
    mask: PlExpr | None = None


@dataclass
class LocFooter(Loc):
    """Target the entire table footer.

    The footer, below the table body, holds the footnotes (added with
    [`tab_footnote()`](`great_tables.GT.tab_footnote`)) and the source notes (added with
    [`tab_source_note()`](`great_tables.GT.tab_source_note`)). The `loc.footer()` location targets
    both sections at once, for use in the `locations=` argument of
    [`tab_style()`](`great_tables.GT.tab_style`), so that the notes can be set in a smaller or
    lighter style than the data, say.

    On a table without notes, a style here has no effect. To target only one of the two sections,
    use [`loc.footnotes()`](`great_tables.loc.footnotes`) or
    [`loc.source_notes()`](`great_tables.loc.source_notes`). The footer locations are for styling:
    a footnote mark needs a title, label or cell to go on, so they aren't places for
    `tab_footnote()`. The User Guide has more on this in [Styling the Whole
    Table](../user-guide/styling-the-whole-table.qmd#footer).

    Returns
    -------
    LocFooter
        A `LocFooter` object, which is used for a `locations=` argument if specifying the footer of
        the table.

    Examples
    --------
    Let's use a subset of the `gtcars` dataset in a new table. Add a source note (with
    [`tab_source_note()`](`great_tables.GT.tab_source_note`)) and style the entire footer section
    inside of [`tab_style()`](`great_tables.GT.tab_style`) with `locations=loc.footer()`.

    ```{python}
    from great_tables import GT, style, loc
    from great_tables.data import gtcars

    (
        GT(gtcars[["mfr", "model", "msrp"]].head(5))
        .tab_source_note(source_note="From edmunds.com")
        .tab_style(
            style=style.text(color="blue", size="small", weight="bold"),
            locations=loc.footer()
        )
    )
    ```
    """


@dataclass
class LocFootnotes(Loc):
    """Target the footnotes section of the footer.

    Footnotes, added with [`tab_footnote()`](`great_tables.GT.tab_footnote`), are listed in the
    table's footer, each with its mark. The `loc.footnotes()` location targets this list (and not
    the source notes below it), for use in the `locations=` argument of
    [`tab_style()`](`great_tables.GT.tab_style`).

    The style applies to all of the footnotes together, those with marks and those without; on a
    table without footnotes, it has no effect. The source notes are targeted with
    [`loc.source_notes()`](`great_tables.loc.source_notes`), and both sections together with
    [`loc.footer()`](`great_tables.loc.footer`). The marks themselves are styled with
    [`opt_footnote_spec()`](`great_tables.GT.opt_footnote_spec`). The User Guide has more on this
    in [Styling the Whole Table](../user-guide/styling-the-whole-table.qmd#footer).

    Returns
    -------
    LocFootnotes
        A `LocFootnotes` object, which is used for a `locations=` argument if specifying the
        footnotes section.

    Examples
    --------
    Let's use a subset of the `gtcars` dataset in a new table. We'll add a footnote (with
    [`tab_footnote()`](`great_tables.GT.tab_footnote`)) and a source note, then style only the
    footnotes section inside [`tab_style()`](`great_tables.GT.tab_style`) with
    `locations=loc.footnotes()`.

    ```{python}
    from great_tables import GT, style, loc
    from great_tables.data import gtcars

    gtcars_mini = gtcars[["mfr", "model", "msrp"]].head(5)

    (
        GT(gtcars_mini)
        .tab_footnote(
            footnote="Prices in USD.",
            locations=loc.column_labels(columns="msrp")
        )
        .tab_source_note(source_note="From edmunds.com")
        .tab_style(
            style=style.fill(color="#FFFFDD"),
            locations=loc.footnotes()
        )
    )
    ```

    Styling footnotes separately from source notes lets you visually distinguish the two sections.
    Here we apply different background fills to each.

    ```{python}
    (
        GT(gtcars_mini)
        .tab_footnote(
            footnote="Prices in USD.",
            locations=loc.column_labels(columns="msrp")
        )
        .tab_footnote(
            footnote="All models from 2017.",
            locations=None
        )
        .tab_source_note(source_note="From edmunds.com")
        .tab_style(
            style=style.fill(color="#FFFFDD"),
            locations=loc.footnotes()
        )
        .tab_style(
            style=style.fill(color="#DDECFF"),
            locations=loc.source_notes()
        )
    )
    ```
    """


@dataclass
class LocSourceNotes(Loc):
    """Target the source notes.

    Source notes, added with [`tab_source_note()`](`great_tables.GT.tab_source_note`), sit at the
    bottom of the table's footer, below any footnotes. The `loc.source_notes()` location targets
    them, for use in the `locations=` argument of [`tab_style()`](`great_tables.GT.tab_style`).

    The style applies to all of the source notes together; on a table without source notes, it has
    no effect. The footnotes are targeted with [`loc.footnotes()`](`great_tables.loc.footnotes`),
    and both sections together with [`loc.footer()`](`great_tables.loc.footer`). The User Guide has
    more on this in [Styling the Whole
    Table](../user-guide/styling-the-whole-table.qmd#footer).

    Returns
    -------
    LocSourceNotes
        A `LocSourceNotes` object, which is used for a `locations=` argument if specifying the
        source notes.

    Examples
    --------
    Let's use a subset of the `gtcars` dataset in a new table. Add a source note (with
    [`tab_source_note()`](`great_tables.GT.tab_source_note`) and style the source notes section
    inside [`tab_style()`](`great_tables.GT.tab_style`) with `locations=loc.source_notes()`.

    ```{python}
    from great_tables import GT, style, loc
    from great_tables.data import gtcars

    (
        GT(gtcars[["mfr", "model", "msrp"]].head(5))
        .tab_source_note(source_note="From edmunds.com")
        .tab_style(
            style=style.text(color="blue", size="small", weight="bold"),
            locations=loc.source_notes()
        )
    )
    ```
    """


# Utils ================================================================================
# Note that there are three kinds of functions below:
#   * resolve_vector_* functions are largely for selecting from spanner names.
#   * resolve_rows_* are for resolving locations for styles. These can select by name,
#     or a predicate.
#   * resolve_cols_* functions select columns using tidyselect.


def resolve_vector_i(expr: list[str], candidates: list[str], item_label: str) -> list[int]:
    """Return list of indices for candidates, selected by expr."""

    mask = resolve_vector_l(expr, candidates, item_label)
    return [ii for ii, val in enumerate(mask) if val]


def resolve_vector_l(expr: list[str], candidates: list[str], item_label: str) -> list[bool]:
    """Return list of logical index for candidates, selected by expr."""

    if not (isinstance(expr, list) and all(isinstance(x, str) for x in expr)):
        raise NotImplementedError("Selecting entries currently requires a list of strings.")

    set_expr = set(expr)
    if missing := (set_expr - set(candidates)):
        raise ValueError(f"Cannot find these entries: {missing}")

    return [candidate in set_expr for candidate in candidates]


def resolve_cols_c(
    data: GTData,
    expr: SelectExpr,
    strict: bool = True,
    excl_stub: bool = True,
    excl_group: bool = True,
    null_means: Literal["everything", "nothing"] = "everything",
) -> list[str]:
    """Return a list of column names, selected by expr."""
    selected = resolve_cols_i(
        data=data,
        expr=expr,
        strict=strict,
        excl_stub=excl_stub,
        excl_group=excl_group,
        null_means=null_means,
    )
    return [name_pos[0] for name_pos in selected]


def _is_stub_selector(x: Any) -> bool:
    """Whether `x` selects stub columns: the `stub` / `stub(n)` sentinels, or `"stub()"`."""
    from ._helpers import _StubSentinel

    return isinstance(x, _StubSentinel) or (isinstance(x, str) and x == "stub()")


def _resolve_stub_selector(x: Any, data: GTData) -> list[str]:
    """Get the stub column names (outermost level first) selected by a stub selector."""
    from ._helpers import _StubSentinel

    stub_cols = [col.var for col in data._boxhead._get_stub_columns()]

    if isinstance(x, _StubSentinel) and x._level is not None:
        if x._level > len(stub_cols):
            raise ValueError(
                f"`{x!r}` refers to stub level {x._level} (counting from the right), but the "
                f"stub has {len(stub_cols)} column(s)."
            )
        return [stub_cols[-x._level]]

    return stub_cols


def resolve_cols_i(
    data: GTData | TblData,
    expr: SelectExpr,
    strict: bool = True,
    excl_stub: bool = True,
    excl_group: bool = True,
    null_means: Literal["everything", "nothing"] = "everything",
) -> list[tuple[str, int]]:
    """Return a tuple of (column name, position) pairs, selected by expr.

    As in R gt, the stub and row group columns are excluded from the selection unless
    `excl_stub=False` / `excl_group=False` (e.g., formatters and `cols_align()` can target the
    stub). Within `expr`, `stub` selects every stub column and `stub(n)` a single stub level
    (counting from the right); these are subject to the same exclusion. With `expr=None` (all
    columns), the stub and row group columns are always excluded: they're only included when
    selected explicitly.
    """

    if not isinstance(data, GTData):
        # I am not sure if this gets used in the R program, but it's
        # convenient for testing
        return eval_select(data, expr, strict)

    stub_var = data._boxhead.vars_from_type(ColInfoTypeEnum.stub)
    group_var = data._boxhead.vars_from_type(ColInfoTypeEnum.row_group)
    cols_excl = [*(stub_var if excl_stub else []), *(group_var if excl_group else [])]

    column_names = get_column_names(data._tbl_data)

    # If expr is None, we want to select everything or nothing depending on
    # the value of `null_means`; "everything" never includes the stub or row group columns (e.g.,
    # `fmt_integer()` with no `columns=` formats the body columns only)
    if expr is None:
        if null_means == "nothing":
            return []

        return [
            (col, ii)
            for ii, col in enumerate(column_names)
            if col not in stub_var and col not in group_var
        ]

    # Stub selectors (`stub`, `stub(n)`) are resolved to the stub column names; the rest of the
    # expression is evaluated as usual
    items = expr if is_list(expr) else [expr]
    if any(_is_stub_selector(x) for x in items):
        stub_names = [
            name for x in items if _is_stub_selector(x) for name in _resolve_stub_selector(x, data)
        ]
        rest: list[Any] = [x for x in items if not _is_stub_selector(x)]

        selected = [(name, column_names.index(name)) for name in dict.fromkeys(stub_names)]
        if rest:
            selected += [
                name_pos
                for name_pos in eval_select(data._tbl_data, rest, strict)
                if name_pos[0] not in stub_names
            ]
    else:
        selected = eval_select(data._tbl_data, expr, strict)

    return [name_pos for name_pos in selected if name_pos[0] not in cols_excl]


# resolving rows ----


_CALLABLE_ROWS_ERROR = (
    "If you select rows using a callable, it must take a DataFrame, and return a boolean "
    "Series (or a list or NumPy array of booleans)."
)
_NW_EXPR_ROWS_ERROR = (
    "A Narwhals expression in `rows=` must give one boolean value for each row (`True`, `False`, "
    "or a missing value to leave the row unselected)."
)


def _numpy_to_python(value: Any) -> Any:
    """Convert a NumPy array, scalar, or the NumPy scalars of a list, to Python values."""
    from narwhals.stable.v2.dependencies import get_numpy

    numpy = get_numpy()  # None unless the user already imported NumPy
    if numpy is None:
        return value
    if isinstance(value, numpy.ndarray):
        return value.tolist()
    if isinstance(value, numpy.generic):
        return value.item()
    if is_list(value):
        return [x.item() if isinstance(x, numpy.generic) else x for x in value]
    return value


def _select_rows_by_computed_mask(
    tbl_data: TblData, mask: list[Any], row_names: list[Any], lazy: bool, error: str
) -> list[tuple[str, int]]:
    # a missing value leaves its row unselected, as polars' `filter` does
    if not all(isinstance(val, bool) or is_na(tbl_data, val) for val in mask):
        raise ValueError(error)
    if lazy and len(mask) != len(row_names):
        raise ValueError(
            "On a table of a lazy frame, a function in `rows=` runs on each page of rows, so "
            "it must compute its mask from the rows it's given (it was given "
            f"{len(row_names)} rows, and returned {len(mask)} values)."
        )
    return _select_rows_by_mask([val is True for val in mask], row_names)


def _select_rows_by_mask(mask: list[bool], row_names: list[Any]) -> list[tuple[str, int]]:
    if len(mask) != len(row_names):
        raise ValueError(
            f"A mask of rows needs a `True` or `False` for each of the table's "
            f"{len(row_names)} rows, not {len(mask)}."
        )
    return [(name, ii) for ii, name in enumerate(row_names) if mask[ii]]


def resolve_rows_i(
    data: GTData | list[str],
    expr: RowSelectExpr = None,
    null_means: Literal["everything", "nothing"] = "everything",
    row_name_attr: Literal["rowname", "group_id"] = "rowname",
) -> list[tuple[str, int]]:
    """Return matching row numbers, based on expr

    Note that this function needs to handle 2 important cases:
      * tidyselect: everything()
      * filter-like: _.cyl == 4

    Unlike tidyselect::eval_select, this function returns names in
    the order they appear in the data (rather than ordered by selectors).
    """

    expr = _numpy_to_python(expr)

    # bool is a subclass of int; handle it before the int check to avoid True/False
    # being interpreted as row indices 1/0.
    if expr is True:
        expr = None  # Treated as "select everything"
    elif expr is False:
        return []

    if isinstance(expr, (str, int)):
        expr = [expr]

    is_gt = isinstance(data, GTData)
    n_total = len(data._stub) if is_gt else len(data)

    def _get_row_names() -> list[Any]:
        if is_gt:
            return [getattr(row, row_name_attr) for row in data._stub.rows]
        return data

    # (A lazy frame's table is made again for each page of its rows: see `_gti/_lazy.py`)
    lazy = is_gt and data.__dict__.get("_lazy") is not None

    if expr is None:
        if null_means == "everything":
            return [(name, ii) for ii, name in enumerate(_get_row_names())]
        else:
            return []

    elif is_list(expr):
        if lazy and any(isinstance(x, int) for x in expr):
            raise ValueError(
                "The rows of a table of a lazy frame can't be chosen by their positions or a mask "
                f"of `True` and `False` (as {expr!r}), only by an expression (or a function of the "
                "data) or their names in the stub."
            )
        # (A list of bools is a mask, not the positions 0 and 1)
        if any(isinstance(x, bool) for x in expr):
            # (`None` leaves its row unselected, as in a function's mask)
            invalid = [x for x in expr if not isinstance(x, bool) and x is not None]
            if invalid:
                raise ValueError(
                    "A mask of rows can only have `True`, `False` or `None` (to leave a row "
                    f"unselected), not {invalid[0]!r} (as in {expr!r})."
                )
            return _select_rows_by_mask([x is True for x in expr], _get_row_names())
        if not all(isinstance(x, (str, int)) for x in expr):
            raise ValueError(
                "A list of rows can be of their names and positions, or a mask of `True` and "
                f"`False` for every row, not {expr!r}."
            )

        # TODO: manually doing row selection here for now
        target_names = {x for x in expr if isinstance(x, str)}
        target_pos = {
            indx if indx >= 0 else n_total + indx for indx in expr if isinstance(indx, int)
        }

        # (Without names to match, there's no need to look at every row. An `IntEnum` becomes an int)
        if not target_names:
            positions = sorted({operator.index(ii) for ii in target_pos})
            if is_gt:
                rows = data._stub.rows
                return [
                    (getattr(rows[ii], row_name_attr), ii) for ii in positions if 0 <= ii < n_total
                ]
            return [(data[ii], ii) for ii in positions if 0 <= ii < n_total]

        if is_gt and row_name_attr == "rowname" and all(type(t) is str for t in target_names):
            exact = data._stub._rowname_exact_index()
            if exact is not None:
                matched_pos = {
                    pos for ii in target_pos if 0 <= (pos := operator.index(ii)) < n_total
                }
                by_text: dict[str, list[int]] | None = None
                use_index = True
                for name in target_names:
                    if name in exact:
                        matched_pos.update(exact[name])
                    else:
                        if by_text is None:
                            by_text = data._stub._rowname_text_index()
                            if by_text is None:
                                use_index = False
                                break
                        if name in by_text:
                            matched_pos.update(by_text[name])
                if use_index:
                    rows = data._stub.rows
                    return [(rows[ii].rowname, ii) for ii in sorted(matched_pos)]

        row_names = _get_row_names()
        if is_gt and row_name_attr == "group_id":
            # (Unlike a repeated row name, the text of more than one group matches none of them)
            target_names = set(data._stub.group_rows.match_ids(target_names))
            value_names: set[str] = set()
        else:
            # (A number or date, like a year, matches its text only when no name is exactly that text)
            value_names = target_names.difference(row_names)

        selected: list[tuple[str, int]] = [
            (name, ii)
            for ii, name in enumerate(row_names)
            if name in target_names
            or ii in target_pos
            or (
                value_names
                and isinstance(name, (Number, NpBool, date))
                and str(name) in value_names
                # (NaN and NaT aren't equal to themselves, and have no text to match)
                and name == name
            )
        ]
        return selected

    elif not is_gt:
        raise ValueError(
            "Summary rows can only be chosen by their names, positions or a mask of `True` and "
            f"`False`, not by an expression or a function (as {expr!r})."
        )

    elif isinstance(expr, NwExpr):
        mask = eval_transform(data._tbl_data, expr)
        return _select_rows_by_computed_mask(
            data._tbl_data, mask, _get_row_names(), lazy, _NW_EXPR_ROWS_ERROR
        )

    elif isinstance(expr, PlExpr):
        rows = data._stub.rows
        return [(getattr(rows[ii], row_name_attr), ii) for ii in eval_filter(data._tbl_data, expr)]

    elif callable(expr):
        tbl_data = data._tbl_data
        result = _numpy_to_python(expr(tbl_data))
        if isinstance(result, PlExpr) and isinstance(tbl_data, PlDataFrame):
            mask = eval_transform(tbl_data, result)
        elif is_series(result):
            mask = to_list(result)
        elif is_list(result):
            mask = result
        else:
            raise ValueError(_CALLABLE_ROWS_ERROR)
        return _select_rows_by_computed_mask(
            tbl_data, mask, _get_row_names(), lazy, _CALLABLE_ROWS_ERROR
        )

    # TODO: identify filter-like selectors using some backend check
    # e.g. if it's a siuba expression vs tidyselect expression, etc..
    # TODO: how would this be handled with something like polars? May need a predicate
    # function, similar in spirit to where()?
    raise NotImplementedError(
        "Currently, rows can only be selected using these approaches:\n\n"
        "  * an integer or a string, or a list of integers and strings (row positions and names)\n"
        "  * a list or NumPy array of booleans, one for each row\n"
        "  * a polars expression\n"
        "  * a Narwhals expression\n"
        "  * a callable that takes a DataFrame and returns a boolean Series (or a list or NumPy "
        "array of booleans)"
    )


def resolve_mask(
    data: GTData,
    expr: PlExpr | NwExpr,
    excl_stub: bool = True,
    excl_group: bool = True,
) -> list[tuple[int, int, str]]:
    """Return data for creating `CellPos`, based on expr"""
    if not isinstance(expr, (PlExpr, NwExpr)):
        raise ValueError(
            "Only Polars or Narwhals expressions can be passed to the `mask` argument."
        )

    stub_var = data._boxhead.vars_from_type(ColInfoTypeEnum.stub)
    group_var = data._boxhead.vars_from_type(ColInfoTypeEnum.row_group)
    cols_excl = {*(stub_var if excl_stub else []), *(group_var if excl_group else [])}

    mask_columns = eval_mask(data._tbl_data, expr)
    masked = {name: values for name, values in mask_columns.items() if name not in cols_excl}
    frame_cols = get_column_names(data._tbl_data)
    frame_height = n_rows(data._tbl_data)

    extra = set(masked) - set(frame_cols)
    if extra:
        raise ValueError(
            "The `mask` expression produces extra columns, with names not in the original DataFrame."
            f"\n\nExtra columns: {extra}"
        )

    # Excluded columns count too: a stub-only mask of the wrong length still raises
    for values in mask_columns.values():
        if len(values) != frame_height:
            raise ValueError(
                "The DataFrame length after applying `mask` differs from the original."
                f"\n\n* Original length: {frame_height}"
                f"\n* Mask length: {len(values)}"
            )

    # (column, row, colname) of each truthy cell, row by row; `is_na` goes first, since pandas'
    # `pd.NA` has no truth value
    col_idx_map = {colname: col_idx for col_idx, colname in enumerate(frame_cols)}
    tbl_data = data._tbl_data
    return [
        (col_idx_map[colname], row_idx, colname)
        for row_idx in range(frame_height)
        for colname, values in masked.items()
        if not is_na(tbl_data, values[row_idx]) and values[row_idx]
    ]


# Resolve generic ======================================================================


@singledispatch
def resolve(loc: Loc, *args: Any, **kwargs: Any) -> Any:
    """Return what a location targets, with lookups resolved (e.g. tidyselect on columns).

    The type of the result depends on the location's class. Where the class is known, call its
    function (e.g. `_resolve_body()`), so that type checkers know the result too.
    """
    raise NotImplementedError(f"Unsupported location type: {type(loc)}")


def _resolve_spanner_labels(loc: LocSpannerLabels, spanners: Spanners) -> LocSpannerLabels:
    spanner_ids = [span.spanner_id for span in spanners]
    expr = _numpy_to_python(loc.ids)

    if expr is None:
        return LocSpannerLabels(ids=spanner_ids)

    items = expr if is_list(expr) else [expr]

    if missing := {x for x in items if isinstance(x, str)} - set(spanner_ids):
        raise ValueError(f"Cannot find these entries: {missing}")

    selected = {ii for x in items for ii in _resolve_spanner_item(x, spanner_ids)}

    # The spanners are given in the table's order, however they were selected
    return LocSpannerLabels(ids=[sid for ii, sid in enumerate(spanner_ids) if ii in selected])


def _resolve_spanner_item(x: Any, spanner_ids: list[str]) -> list[int]:
    """The positions of the spanners that one item of `loc.spanner_labels(ids=)` selects."""
    n_spanners = len(spanner_ids)

    # (a bool is an int, but `True` isn't the spanner at position 1)
    if isinstance(x, bool):
        raise TypeError(f"Spanners can't be selected with a boolean ({x!r}).")
    if isinstance(x, str):
        return [spanner_ids.index(x)]
    if isinstance(x, int):
        if not -n_spanners <= x < n_spanners:
            raise IndexError(f"Spanner index {x} is out of range for {n_spanners} spanners.")
        return [x % n_spanners]
    if isinstance(x, (PlSelectExpr, PlExpr)):
        import polars as pl
        import polars.selectors as cs

        try:
            names = cs.expand_selector(pl.DataFrame(schema=spanner_ids), x, strict=False)
        except pl.exceptions.ColumnNotFoundError as e:
            raise ValueError(f"The Polars selector {x} names a spanner that doesn't exist.") from e
        return [spanner_ids.index(name) for name in names]
    if callable(x):
        return [ii for ii, sid in enumerate(spanner_ids) if x(sid)]

    raise NotImplementedError(
        "Spanners can be selected with their IDs, positions, a function of the ID, or Polars "
        f"selectors (or a list of these), not {x!r}."
    )


def _resolve_column_labels(loc: LocColumnLabels, data: GTData) -> list[tuple[str, int]]:
    name_pos = resolve_cols_i(data=data, expr=loc.columns)
    return name_pos


def _resolve_row_groups(loc: LocRowGroups, data: GTData) -> set[str]:
    # TODO: what are the rules for matching row groups?
    # TODO: resolve_rows_i will match a list expr to row names (not group names)
    expr = _numpy_to_python(loc.rows)
    if (expr is None or expr is True) and data._stub.group_rows._d:
        return {grp.group_id for grp in data._stub.group_rows}
    if type(expr) is str:
        return data._stub.group_rows._resolve_id_names([expr])
    if is_list(expr) and all(type(x) is str for x in expr):
        return data._stub.group_rows._resolve_id_names(expr)
    group_pos = {name for name, _ in resolve_rows_i(data, loc.rows, row_name_attr="group_id")}
    return group_pos


def _resolve_grand_summary_stub(loc: LocGrandSummaryStub, data: GTData) -> set[int]:
    # Select just grand summary rows
    grand_summary_rows = data._summary_rows_grand.get_summary_rows()
    grand_summary_rows_ids = [row.id for row in grand_summary_rows]

    rows = resolve_rows_i(data=grand_summary_rows_ids, expr=loc.rows)

    cell_pos = {row[1] for row in rows}
    return cell_pos


def _resolve_summary_stub(loc: LocSummaryStub, data: GTData) -> list[tuple[str, int]]:
    """Resolve summary stub positions. Returns (group_id, row_index) pairs."""
    # Determine target groups
    groups = loc.groups
    if groups is None:
        target_groups = list(data._summary_rows._d.keys())
    else:
        target_groups = data._stub.group_rows.match_ids(groups)

    result: list[tuple[str, int]] = []
    for group_id in target_groups:
        summary_rows = data._summary_rows.get_summary_rows(group_id=group_id)
        summary_rows_ids = [row.id for row in summary_rows]
        rows = resolve_rows_i(data=summary_rows_ids, expr=loc.rows)
        for _name, row_pos in rows:
            result.append((group_id, row_pos))

    return result


def _resolve_stub(loc: LocStub, data: GTData) -> set[int]:
    # TODO: what are the rules for matching row groups?
    rows = resolve_rows_i(data=data, expr=loc.rows)
    cell_pos = {row[1] for row in rows}
    return cell_pos


def _is_row_names(rows: RowSelectExpr) -> TypeGuard[str | list[str] | NDArray[Any]]:
    """Whether a `rows=` expression is a row name or a list of row names."""
    values = _numpy_to_python(rows)
    if is_list(values):
        return all(isinstance(x, str) for x in values)
    return isinstance(values, str)


def resolve_stub_cells(loc: LocStub, data: GTData) -> list[tuple[int, str | None]]:
    """Return the (row position, stub column) pairs targeted by `loc.stub()`.

    The column is `None` when `columns=` isn't used, meaning the row's whole stub. Otherwise there
    is a pair for each targeted stub column, with row names matched against that column's values.
    Without `columns=`, row names are matched against the values of every stub column (as in R
    gt), so in a hierarchical stub `rows="A"` also targets the rows under an outer value `"A"`.
    """

    stub_columns = [col.var for col in data._boxhead._get_stub_columns()]

    if loc.columns is None:
        if stub_columns and _is_row_names(loc.rows):
            # (All at once, so that an exact match in any column comes before a number's text)
            values = [x for col in stub_columns for x in to_list(data._tbl_data[col])]
            n_rows = len(values) // len(stub_columns)
            positions = {pos % n_rows for _, pos in resolve_rows_i(data=values, expr=loc.rows)}
            return [(row, None) for row in sorted(positions)]

        return [(row, None) for row in sorted(_resolve_stub(loc, data))]

    columns = [loc.columns] if isinstance(loc.columns, str) else list(loc.columns)

    not_in_stub = [col for col in columns if col not in stub_columns]
    if not_in_stub:
        raise ValueError(
            f"`loc.stub(columns=)` must refer to stub columns ({stub_columns}), but got "
            f"{not_in_stub}."
        )

    cells: list[tuple[int, str | None]] = []
    for col in stub_columns:
        if col not in columns:
            continue

        if _is_row_names(loc.rows):
            # Row names are matched against the values in this stub column
            column_values = to_list(data._tbl_data[col])
            rows = resolve_rows_i(data=column_values, expr=loc.rows)
        else:
            rows = resolve_rows_i(data=data, expr=loc.rows)

        cells.extend((row_pos, col) for _, row_pos in rows)

    return cells


def _resolve_grand_summary(loc: LocGrandSummary, data: GTData) -> list[CellPos]:
    if (loc.columns is not None or loc.rows is not None) and loc.mask is not None:
        raise ValueError(
            "Cannot specify the `mask` argument along with `columns` or `rows` in `loc.body()`."
        )

    grand_summary_rows = data._summary_rows_grand.get_summary_rows()
    grand_summary_rows_ids = [row.id for row in grand_summary_rows]

    if loc.mask is None:
        rows = resolve_rows_i(data=grand_summary_rows_ids, expr=loc.rows)
        cols = resolve_cols_i(data=data, expr=loc.columns)
        # TODO: dplyr arranges by `Var1`, and does distinct (since you can tidyselect the same
        # thing multiple times
        cell_pos = [
            CellPos(col[1], row[1], colname=col[0]) for col, row in itertools.product(cols, rows)
        ]
    else:
        # I am not sure how to approach this, since GTData._summary_rows is not a frame
        # We could convert to a frame, but I don't think that's a simple step
        raise NotImplementedError("Masked selection is not yet implemented for Grand Summary Rows")
    return cell_pos


def _resolve_summary(loc: LocSummary, data: GTData) -> list[tuple[str, CellPos]]:
    """Resolve summary cell positions. Returns (group_id, CellPos) pairs."""
    # Determine target groups
    groups = loc.groups
    if groups is None:
        target_groups = list(data._summary_rows._d.keys())
    else:
        target_groups = data._stub.group_rows.match_ids(groups)

    cols = resolve_cols_i(data=data, expr=loc.columns)

    result: list[tuple[str, CellPos]] = []
    for group_id in target_groups:
        summary_rows = data._summary_rows.get_summary_rows(group_id=group_id)
        summary_rows_ids = [row.id for row in summary_rows]
        rows = resolve_rows_i(data=summary_rows_ids, expr=loc.rows)

        for col, row in itertools.product(cols, rows):
            result.append((group_id, CellPos(col[1], row[1], colname=col[0])))

    return result


def _check_body_columns_not_stub(columns: SelectExpr, data: GTData) -> None:
    """Raise if `loc.body(columns=)` names a stub or row group column.

    Body locations don't include the stub or row group columns (selectors such as
    `cs.numeric()` silently skip them, as in R gt); naming one explicitly is an error that points
    to the location that does target it.
    """

    if is_list(columns):
        named = columns
    elif isinstance(columns, str) or _is_stub_selector(columns):
        named = [columns]
    else:
        return

    stub_var = data._boxhead.vars_from_type(ColInfoTypeEnum.stub)
    group_var = data._boxhead.vars_from_type(ColInfoTypeEnum.row_group)

    named_stub = [
        x for x in named if _is_stub_selector(x) or (isinstance(x, str) and x in stub_var)
    ]
    if named_stub:
        names = ", ".join(repr(x) if isinstance(x, str) else f"`{x!r}`" for x in named_stub)
        raise ValueError(
            f"`loc.body(columns=)` can't target stub columns, but got {names}. "
            "Use `loc.stub(columns=...)` to target the stub."
        )

    named_group = [x for x in named if isinstance(x, str) and x in group_var]
    if named_group:
        names = ", ".join(repr(x) for x in named_group)
        raise ValueError(
            f"`loc.body(columns=)` can't target the row group column, but got {names}. "
            "Use `loc.row_groups()` to target the row group labels."
        )


def _resolve_body(loc: LocBody, data: GTData) -> list[CellPos]:
    if (loc.columns is not None or loc.rows is not None) and loc.mask is not None:
        raise ValueError(
            "Cannot specify the `mask` argument along with `columns` or `rows` in `loc.body()`."
        )

    if loc.mask is None:
        _check_body_columns_not_stub(loc.columns, data=data)

        rows = resolve_rows_i(data=data, expr=loc.rows)
        cols = resolve_cols_i(data=data, expr=loc.columns)
        # TODO: dplyr arranges by `Var1`, and does distinct (since you can tidyselect the same
        # thing multiple times
        cell_pos = [
            CellPos(col[1], row[1], colname=col[0]) for col, row in itertools.product(cols, rows)
        ]
    else:
        cellpos_data = resolve_mask(data=data, expr=loc.mask)
        cell_pos = [CellPos(*cellpos) for cellpos in cellpos_data]
    return cell_pos


resolve.register(LocSpannerLabels, _resolve_spanner_labels)
resolve.register(LocColumnLabels, _resolve_column_labels)
resolve.register(LocRowGroups, _resolve_row_groups)
resolve.register(LocGrandSummaryStub, _resolve_grand_summary_stub)
resolve.register(LocSummaryStub, _resolve_summary_stub)
resolve.register(LocStub, _resolve_stub)
resolve.register(LocGrandSummary, _resolve_grand_summary)
resolve.register(LocSummary, _resolve_summary)
resolve.register(LocBody, _resolve_body)


# Style generic ========================================================================


# LocHeader
# LocTitle
# LocSubTitle
# LocStubhead
# LocStubheadLabel
# LocColumnLabels
# LocColumnLabel
# LocSpannerLabel
# LocStub
# LocRowGroupLabel
# LocRowLabel
# LocSummaryStub
# LocGrandSummaryStub
# LocBody
# LocSummary
# LocGrandSummary
# LocFooter
# LocFootnotes
# LocSourceNotes


@singledispatch
def set_style(loc: Loc, data: GTData, style: Sequence[CellStyle | FootnoteEntry]) -> GTData:
    """Set style and footnotes for location."""
    raise NotImplementedError(f"Unsupported location type: {type(loc)}")


@set_style.register(LocHeader)
@set_style.register(LocTitle)
@set_style.register(LocSubTitle)
@set_style.register(LocStubhead)
@set_style.register(LocStubheadLabel)
@set_style.register(LocColumnHeader)
@set_style.register(LocFooter)
@set_style.register(LocFootnotes)
@set_style.register(LocSourceNotes)
def _(
    loc: (
        LocHeader
        | LocTitle
        | LocSubTitle
        | LocStubhead
        | LocStubheadLabel
        | LocColumnHeader
        | LocFooter
        | LocFootnotes
        | LocSourceNotes
    ),
    data: GTData,
    style: Sequence[CellStyle | FootnoteEntry],
) -> GTData:
    styles, new_footnotes = footnotes_split_style_list(style)

    # validate ----
    for entry in styles:
        entry._raise_if_requires_data(loc)

    # Update footnote infos with location information
    updated_footnotes: list[FootnoteInfo] = []
    for footnote_info in new_footnotes:
        updated_footnote = replace(footnote_info, locname=loc)
        updated_footnotes.append(updated_footnote)

    return data._replace(
        _styles=[*data._styles, StyleInfo(locname=loc, styles=styles)],
        _footnotes=data._footnotes + updated_footnotes,
    )


@set_style.register
def _(loc: LocColumnLabels, data: GTData, style: Sequence[CellStyle | FootnoteEntry]) -> GTData:
    styles, new_footnotes = footnotes_split_style_list(style)

    # validate ----
    for entry in styles:
        entry._raise_if_requires_data(loc)

    selected = _resolve_column_labels(loc, data)

    all_info: list[StyleInfo] = []
    updated_footnotes: list[FootnoteInfo] = []

    for name, _ in selected:
        # Add style info
        crnt_info = StyleInfo(
            locname=loc,
            colname=name,
            styles=styles,
        )
        all_info.append(crnt_info)

        # Add footnote info for this column
        for footnote_info in new_footnotes:
            updated_footnote = replace(footnote_info, locname=loc, colname=name)
            updated_footnotes.append(updated_footnote)

    return data._replace(
        _styles=data._styles + all_info, _footnotes=data._footnotes + updated_footnotes
    )


@set_style.register
def _(loc: LocSpannerLabels, data: GTData, style: Sequence[CellStyle | FootnoteEntry]) -> GTData:
    styles, new_footnotes = footnotes_split_style_list(style)

    # validate ----
    for entry in styles:
        entry._raise_if_requires_data(loc)
    # TODO resolve

    new_loc = _resolve_spanner_labels(loc, data._spanners)
    # (Once resolved, they are always a list of IDs)
    spanner_ids = cast("list[str]", new_loc.ids)

    # Update footnotes with location info
    updated_footnotes: list[FootnoteInfo] = []
    for spanner_id in spanner_ids:
        for footnote_info in new_footnotes:
            updated_footnote = replace(footnote_info, locname=loc, grpname=spanner_id)
            updated_footnotes.append(updated_footnote)

    return data._replace(
        _styles=[*data._styles, StyleInfo(locname=new_loc, grpname=spanner_ids, styles=styles)],
        _footnotes=data._footnotes + updated_footnotes,
    )


@set_style.register
def _(loc: LocRowGroups, data: GTData, style: Sequence[CellStyle | FootnoteEntry]) -> GTData:
    styles, new_footnotes = footnotes_split_style_list(style)

    # validate ----
    for entry in styles:
        entry._raise_if_requires_data(loc)

    row_groups = _resolve_row_groups(loc, data)

    # Update footnotes with location info
    updated_footnotes: list[FootnoteInfo] = []
    for group_name in row_groups:
        for footnote_info in new_footnotes:
            updated_footnote = replace(footnote_info, locname=loc, grpname=group_name)
            updated_footnotes.append(updated_footnote)

    return data._replace(
        _styles=[*data._styles, StyleInfo(locname=loc, grpname=row_groups, styles=styles)],
        _footnotes=data._footnotes + updated_footnotes,
    )


# @set_style.register(LocSummaryStub)
@set_style.register(LocStub)
@set_style.register(LocGrandSummaryStub)
def _(
    loc: (LocStub | LocGrandSummaryStub), data: GTData, style: Sequence[CellStyle | FootnoteEntry]
) -> GTData:
    styles, new_footnotes = footnotes_split_style_list(style)

    # validate ----
    for entry in styles:
        entry._raise_if_requires_data(loc)
    # TODO resolve
    # Each cell is a row position and, for `loc.stub(columns=)`, the targeted stub column
    if isinstance(loc, LocStub):
        cells = resolve_stub_cells(loc, data)
    else:
        cells = [(row_pos, None) for row_pos in _resolve_grand_summary_stub(loc, data)]

    new_styles = [
        StyleInfo(locname=loc, rownum=rownum, colname=colname, styles=styles)
        for rownum, colname in cells
    ]

    # Handle footnotes
    updated_footnotes: list[FootnoteInfo] = []
    for row_pos, colname in cells:
        for footnote_info in new_footnotes:
            updated_footnote = replace(footnote_info, locname=loc, rownum=row_pos, colname=colname)
            updated_footnotes.append(updated_footnote)

    return data._replace(
        _styles=data._styles + new_styles, _footnotes=data._footnotes + updated_footnotes
    )


@set_style.register(LocSummaryStub)
def _(loc: LocSummaryStub, data: GTData, style: Sequence[CellStyle | FootnoteEntry]) -> GTData:
    styles, new_footnotes = footnotes_split_style_list(style)

    # validate ----
    for entry in styles:
        entry._raise_if_requires_data(loc)

    cells = _resolve_summary_stub(loc, data)  # list of (group_id, row_pos)

    new_styles = [
        StyleInfo(locname=loc, rownum=row_pos, grpname=group_id, styles=styles)
        for group_id, row_pos in cells
    ]

    # Handle footnotes
    updated_footnotes: list[FootnoteInfo] = []
    for group_id, row_pos in cells:
        for footnote_info in new_footnotes:
            updated_footnote = replace(footnote_info, locname=loc, rownum=row_pos, grpname=group_id)
            updated_footnotes.append(updated_footnote)

    return data._replace(
        _styles=data._styles + new_styles, _footnotes=data._footnotes + updated_footnotes
    )


@set_style.register(LocSummary)
def _(loc: LocSummary, data: GTData, style: Sequence[CellStyle | FootnoteEntry]) -> GTData:
    positions = _resolve_summary(loc, data)  # list of (group_id, CellPos)

    styles, new_footnotes = footnotes_split_style_list(style)

    # evaluate any column expressions in styles
    style_ready = [entry._evaluate_expressions(data._tbl_data) for entry in styles]

    all_info: list[StyleInfo] = []
    updated_footnotes: list[FootnoteInfo] = []

    for group_id, col_pos in positions:
        # Handle styles
        row_styles = [entry._from_row(data._tbl_data, col_pos.row) for entry in style_ready]
        crnt_info = StyleInfo(
            locname=loc,
            colname=col_pos.colname,
            rownum=col_pos.row,
            grpname=group_id,
            styles=row_styles,
        )
        all_info.append(crnt_info)

        # Handle footnotes for this position
        for footnote_info in new_footnotes:
            updated_footnote = replace(
                footnote_info,
                locname=loc,
                colname=col_pos.colname,
                rownum=col_pos.row,
                grpname=group_id,
            )
            updated_footnotes.append(updated_footnote)

    return data._replace(
        _styles=data._styles + all_info, _footnotes=data._footnotes + updated_footnotes
    )


@set_style.register(LocBody)
@set_style.register(LocGrandSummary)
def _(
    loc: (LocBody | LocGrandSummary), data: GTData, style: Sequence[CellStyle | FootnoteEntry]
) -> GTData:
    if isinstance(loc, LocBody):
        positions = _resolve_body(loc, data)
    else:
        positions = _resolve_grand_summary(loc, data)

    styles, new_footnotes = footnotes_split_style_list(style)

    # evaluate any column expressions in styles
    style_ready = [entry._evaluate_expressions(data._tbl_data) for entry in styles]

    all_info: list[StyleInfo] = []
    updated_footnotes: list[FootnoteInfo] = []

    # The cells of a row all get the same styles, so these are made once for each row (unless a
    # `from_column(fn=)` function makes them, which is called for each cell)
    has_fn = any(
        isinstance(value := getattr(entry, f.name), FromColumn) and value.fn is not None
        for entry in style_ready
        for f in fields(entry)
    )
    styles_by_row: dict[int, list[CellStyle]] = {}

    for col_pos in positions:
        # Handle styles
        row_styles = None if has_fn else styles_by_row.get(col_pos.row)
        if row_styles is None:
            row_styles = [entry._from_row(data._tbl_data, col_pos.row) for entry in style_ready]
            if not has_fn:
                styles_by_row[col_pos.row] = row_styles
        crnt_info = StyleInfo(
            locname=loc, colname=col_pos.colname, rownum=col_pos.row, styles=[*row_styles]
        )
        all_info.append(crnt_info)

        # Handle footnotes for this position
        for footnote_info in new_footnotes:
            updated_footnote = replace(
                footnote_info, locname=loc, colname=col_pos.colname, rownum=col_pos.row
            )
            updated_footnotes.append(updated_footnote)

    return data._replace(
        _styles=data._styles + all_info, _footnotes=data._footnotes + updated_footnotes
    )
