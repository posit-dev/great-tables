from __future__ import annotations

import copy
import re
import warnings
from collections import defaultdict
from dataclasses import dataclass, replace
from itertools import chain
from typing import TYPE_CHECKING, Any, Literal, TypeAlias, TypedDict, cast, overload

from ._boxhead import cols_label
from ._gt_data import ColInfoTypeEnum, ColMergeInfo, SpannerInfo, Spanners
from ._locations import RowSelectExpr, resolve_cols_c, resolve_rows_i
from ._text import BaseText, Text
from ._utils import OrderedSet, _assert_list_is_subset, is_list

if TYPE_CHECKING:
    from collections.abc import Callable

    from ._gt_data import Boxhead, GTData
    from ._helpers import UnitStr
    from ._tbl_data import SelectExpr
    from ._types import GTSelf


SpannerMatrix: TypeAlias = list[dict[str, "str | None"]]
SpannerLabelMatrix: TypeAlias = list[dict[str, "str | BaseText | None"]]


def tab_spanner(
    self: GTSelf,
    label: str | BaseText,
    columns: SelectExpr = None,
    spanners: str | list[str] | None = None,
    level: int | None = None,
    id: str | None = None,
    gather: bool = True,
    replace: bool = False,
) -> GTSelf:
    """
    Insert a spanner above a selection of column headings.

    Tables with many columns are easier to read when related columns are grouped under a shared
    heading, like `"Performance"` over horsepower and torque or `"2024"` over the four quarters of
    that year. Such a heading is called a spanner, since it spans the column labels below it. The
    `tab_spanner()` method adds one, and spanners can be stacked in levels to show groups within
    groups.

    The spanner covers the columns given in `columns=`, the spanners given (by ID) in `spanners=`,
    or both. Its label can be plain text, Markdown or HTML (through [`md()`](`great_tables.md`) and
    [`html()`](`great_tables.html`)), or units notation (`"Area ({{m^2}})"` gives "Area (m²)"). The
    spanner's ID is the label, unless one is given with `id=`, and every ID must be unique. Columns
    under a spanner need to be next to each other, so with `gather=True` (the default), the given
    columns are moved together, after the first of them, in the order given (this applies to a
    spanner on the lowest level that's made from `columns=` alone). With `gather=False`,
    the columns stay where they are, and a spanner over columns that aren't adjacent is drawn in
    pieces. Stub columns can't be under a spanner and are left out.

    Each call places its spanner on the lowest level where it fits, so a spanner over columns that
    already have one goes above it. A spanner that covers other spanners (with `spanners=`) is
    placed above them. To choose the level yourself, use `level=`, where `0` is the level right
    above the column labels. For spanners made from the column names, see
    [`tab_spanner_delim()`](`great_tables.GT.tab_spanner_delim`), and to change spanner labels
    after the fact, see [`tab_spanner_label_with()`](`great_tables.GT.tab_spanner_label_with`).
    Spanners can be styled with [`tab_style()`](`great_tables.GT.tab_style`) and
    [`loc.spanner_labels()`](`great_tables.loc.spanner_labels`), and removed with
    [`rm_spanners()`](`great_tables.GT.rm_spanners`). The User Guide has more on this in [Adding
    Column Spanners](../user-guide/column-labels.qmd#adding-column-spanners).

    Parameters
    ----------
    label
        The text to use for the spanner label. We can optionally use the [`md()`](`great_tables.md`)
        and [`html()`](`great_tables.html`) helper functions to style the text as Markdown or to
        retain HTML elements in the text. Alternatively, units notation can be used (see
        [`define_units()`](`great_tables.define_units`) for details).
    columns
        The columns to target. Can either be a single column name, a list of column names, or a
        column selector.
    spanners
        The spanners that should be spanned over, should they already be defined. One or more
        spanner ID values (in quotes) can be supplied here. This argument works in tandem with the
        `columns` argument.
    level
        An explicit level to which the spanner should be placed. If not provided, **Great Tables**
        will choose the level based on the inputs provided within `columns` and `spanners`, placing
        the spanner label where it will fit. The first spanner level (right above the column labels)
        is `0`.
    id
        The ID for the spanner. When accessing a spanner through the `spanners` argument of
        `tab_spanner()` the `id` value is used as the reference (and not the `label`). If an `id`
        is not explicitly provided here, it will be taken from the `label` value. It is advisable to
        set an explicit `id` value if you plan to access this cell in a later call and the label
        text is complicated (e.g., contains markup, is lengthy, or both). Finally, when providing
        an `id` value you must ensure that it is unique across all ID values set for spanner labels
        (the method will throw an error if `id` isn't unique).
    gather
        An option to move the specified `columns` such that they are unified under the spanner.
        Ordering of the moved-into-place columns will be preserved in all cases. By default, this
        is set to `True`.
    replace
        Should new spanners be allowed to partially or fully replace existing spanners? (This is a
        possibility if setting spanners at an already populated `level`.) This option isn't used
        yet: whatever its value, a spanner given a `level=` that's already in use takes over the
        columns it shares with the spanners already there. By default, this is set to `False`.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Examples
    --------
    Let's create a table using a small portion of the `gtcars` dataset. Over several columns (`hp`,
    `hp_rpm`, `trq`, `trq_rpm`, `mpg_c`, `mpg_h`) we'll use `tab_spanner()` to add a spanner with
    the label `"performance"`. This effectively groups together several columns related to car
    performance under a unifying label.

    ```{python}
    from great_tables import GT, md
    from great_tables.data import gtcars

    colnames = ["model", "hp", "hp_rpm", "trq", "trq_rpm", "mpg_c", "mpg_h"]
    gtcars_mini = gtcars[colnames].head(10)

    (
        GT(gtcars_mini)
        .tab_spanner(
            label="performance",
            columns=["hp", "hp_rpm", "trq", "trq_rpm", "mpg_c", "mpg_h"]
        )
    )
    ```

    One cool feature of `tab_spanner()` is its support for multiple levels, allowing you to group
    columns in various ways. For example, you can create three bottom spanners and a top spanner:

    ```{python}
    (
        GT(gtcars_mini)
        .tab_spanner(
            label="hp",
            columns=["hp", "hp_rpm"],
        )
        .tab_spanner(
            label="trq",
            columns=["trq", "trq_rpm"],
        )
        .tab_spanner(
            label="mpg",
            columns=["mpg_c", "mpg_h"],
        )
        .tab_spanner(
            label="performance",
            columns=["hp", "hp_rpm", "trq", "trq_rpm", "mpg_c", "mpg_h"],
        )
    )
    ```

    Did you notice that the spanners stacked automatically? What if you want granular control to
    specify a spanner in a specific hierarchy? **Great Tables** has you covered. By using the `level=`
    parameter, you can easily adjust the hierarchy of spanners. For example, by specifying `level=0`
    for the last call of `tab_spanner()`, you can place that spanner at the bottom level (level `0`)
    instead of the top level (level `2`).

    ```{python}
    (
        GT(gtcars_mini)
        .tab_spanner(
            label="hp",
            columns=["hp", "hp_rpm"],
        )
        .tab_spanner(
            label="performance",
            columns=["hp", "hp_rpm", "trq", "trq_rpm"],
        )
        .tab_spanner(
            label="trq",
            columns=["trq", "trq_rpm"],
            level=0,
        )
    )
    ```

    We can also use Markdown formatting for the spanner label. In this example, we'll use
    `md("*Performance*")` to make the label italicized.

    ```{python}
    (
        GT(gtcars_mini)
        .tab_spanner(
            label=md("*Performance*"),
            columns=["hp", "hp_rpm", "trq", "trq_rpm", "mpg_c", "mpg_h"]
        )
    )
    ```
    """
    crnt_spanner_ids = {span.spanner_id for span in self._spanners}

    if id is None:
        # The label may contain HTML or Markdown, so we need to extract
        # it from the Text object. A `UnitStr` has no such text, so the label itself becomes the id,
        # although ids are strings everywhere else.
        id = label.text if isinstance(label, Text) else cast("str", label)

    if columns is None:
        columns = []

    if spanners is None:
        spanner_ids: list[str] = []
    else:
        spanner_ids = [spanners] if isinstance(spanners, (str, int)) else spanners

    # validations ----
    if level is not None and level < 0:
        raise ValueError(f"Level may not be negative. Received {level}.")
    if id in crnt_spanner_ids:
        raise ValueError(f"Spanner id {id} already exists.")

    # select columns ----

    selected_column_names = resolve_cols_c(data=self, expr=columns, null_means="nothing") or []

    # select spanner ids ----
    # TODO: this supports tidyselect
    # TODO: could we use something like resolve_vector_l
    assert set(spanner_ids).issubset(crnt_spanner_ids)

    # If no columns or spanners were selected, return the table unchanged (as in R's gt)
    if not len(selected_column_names) and not spanner_ids:
        return self

    # get column names associated with selected spanners ----
    _vars = (span.vars for span in self._spanners if span.spanner_id in spanner_ids)
    spanner_column_names = OrderedSet(chain.from_iterable(_vars)).as_list()

    column_names = OrderedSet([*selected_column_names, *spanner_column_names]).as_list()
    # combine columns names and those from spanners ----

    # get spanner level ----
    if level is None:
        level = self._spanners.next_level(list(column_names))

    # get spanner units and labels ----
    # TODO: grep units from {{.*}}, may need to switch delimiters
    spanner_units = None
    spanner_pattern = None

    new_span = SpannerInfo(
        spanner_id=id,
        spanner_level=level,
        vars=column_names,
        spanner_units=spanner_units,
        spanner_pattern=spanner_pattern,
        spanner_label=_new_spanner_label(label),
    )

    new_data = self._replace(_spanners=self._spanners.append_entry(new_span))

    if gather and not spanner_ids and level == 0 and column_names:
        return cols_move(new_data, columns=column_names, after=column_names[0])

    return new_data


class _SpannerArgs(TypedDict):
    label: str
    columns: list[str]


@dataclass
class SpannerTransformer:
    """
    https://github.com/posit-dev/great-tables/pull/604
    """

    delim: str = "."
    split: Literal["first", "last"] = "last"
    limit: int = -1
    reverse: bool = False

    @staticmethod
    def split_string(
        s: str,
        delim: str = ".",
        split: Literal["first", "last"] = "last",
        limit: int = -1,
        reverse: bool = False,
    ) -> list[str]:
        # TODO: better guard
        f_split = str.split if split == "first" else str.rsplit

        res = f_split(s, delim, limit)
        if reverse:
            return list(reversed(res))

        return res

    def split_columns(self, columns: list[str]) -> dict[str, list[str]]:
        d: dict[str, list[str]] = {}
        for col in columns:
            col_names = self.split_string(col, self.delim, self.split, self.limit, self.reverse)
            d[col] = col_names
        return d

    @staticmethod
    def get_rectangle(splits: dict[str, list[str]]) -> list[dict[str, str | None]]:
        """Return a dictionary mapping col name to label for each spanner level.

        Note that columns without a spanner at a given level are marked with None.

        Examples
        --------
        >>> src = {"a.b": ["a", "b"], "c": ["c", None]}
        >>> SpannerTransformer().get_rectangle(src)
        [{"a.b": "a", "c": "c"}, {"a.b": "b", "c": None}]


        """
        n_max = max(map(len, splits.values()))
        framed = {k: [*v, *[None] * (n_max - len(v))] for k, v in splits.items()}

        return [{k: v[ii] for k, v in framed.items()} for ii in range(n_max)]

    @staticmethod
    def spanner_groups(cols: dict[str, str | None]) -> list[_SpannerArgs]:
        labels_to_cols: dict[str, list[str]] = defaultdict(list)
        for k, v in cols.items():
            if v is None:
                continue

            labels_to_cols[v].append(k)

        return [_SpannerArgs(label=k, columns=v) for k, v in labels_to_cols.items()]


def tab_spanner_delim(
    self: GTSelf,
    delim: str = ".",
    columns: SelectExpr = None,
    split: Literal["first", "last"] = "last",
    limit: int = -1,
    reverse: bool = False,
) -> GTSelf:
    """Insert spanners by splitting column names with a delimiter.

    Wide data often comes with column names that already describe a hierarchy, like
    `population_2016` and `population_2021`, or `sales.north.q1` and `sales.north.q2`. Rather than
    setting up every spanner and column label by hand, `tab_spanner_delim()` reads that structure
    from the names: it splits each column name at a delimiter, uses the last piece as the column
    label, and turns the pieces before it into spanners, from the most specific level up.

    With the default `delim="."`, the columns `rating.1` and `rating.2` get the column labels `"1"`
    and `"2"` under a spanner labeled `"rating"`, and a column named `a.b.c` gets the label `"c"`
    under a spanner `"b"`, which sits under a spanner `"a"`. Names without the delimiter are left
    as they are, as are columns not chosen in `columns=`. The `limit=` argument caps the number of
    splits, `split=` says whether they're taken from the end of the name (the default, `"last"`) or
    from the start (`"first"`), and `reverse=True` flips the order of the pieces, so that the first
    piece becomes the column label. With `limit=1` and `split="first"`, for example, `a.b.c` is
    split once, into a spanner `"a"` above the column label `"b.c"`.

    A column that was already given a label (with [`cols_label()`](`great_tables.GT.cols_label`),
    for example) keeps that label, and only its spanners are taken from its name.

    Columns aren't moved here, so a group of columns is best kept side by side beforehand (a
    spanner over columns that aren't adjacent is drawn in pieces). Each spanner gets its label as
    its ID, with a numeric suffix (`"sales-1"`) when that ID is already taken, so it can be targeted
    later with [`tab_spanner_label_with()`](`great_tables.GT.tab_spanner_label_with`) or
    [`loc.spanner_labels()`](`great_tables.loc.spanner_labels`). To make spanners one at a time,
    use [`tab_spanner()`](`great_tables.GT.tab_spanner`). The User Guide has more on this in
    [Making Spanners from Column
    Names](../user-guide/column-labels.qmd#making-spanners-from-column-names).

    Parameters
    ----------
    delim
        Delimiter for splitting, default to `"."`.

    columns
        The columns to target. Can either be a single column name, a list of column names, or a
        column selector. By default, all columns are used.

    split
        Should the delimiter splitting occur from the "last" instance of the delim character or
        from the "first"? The default here uses the "last" keyword, and splitting begins at the
        last instance of the delimiter in the column name. This option only has some consequence
        when there is a limit value applied that is lesser than the number of delimiter characters
        for a given column name (i.e., number of splits is not the maximum possible number).

    limit
        Limit for splitting. An optional limit to place on the splitting procedure. The default -1
        means that a column name will be split as many times are there are delimiter characters.
        In other words, the default means there is no limit. If an integer value is given to limit
        then splitting will cease at the iteration given by limit. This works in tandem with split
        since we can adjust the number of splits from either the right side (split = "last") or
        left side (split = "first") of the column name.

    reverse
        Should the order of split names be reversed? By default, this is `False`.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Examples
    --------
    Let's create a table that includes the column names `province.NL_ZH.pop`, `province.NL_ZH.gdp`,
    `province.NL_NH.pop`, and `province.NL_NH.gdp`. We can see that we have a naming system that has
    a well-defined structure. We start with the more general to the left (`"province"`) and move to
    the more specific on the right (`"pop"`). If the columns are in the table in this exact order,
    then things are in an ideal state as the eventual spanner labels will form from this
    neighboring. When using `tab_spanner_delim()` here with `delim="."` (the default) we get the
    following table:

    ```{python}
    import polars as pl
    import polars.selectors as cs
    from great_tables import GT

    data = {
        "province.NL_ZH.pop": [1, 2, 3],
        "province.NL_ZH.gdp": [4, 5, 6],
        "province.NL_NH.pop": [7, 8, 9],
        "province.NL_NH.gdp": [10, 11, 12],
    }

    gt_tbl = GT(pl.DataFrame(data))
    gt_tbl.tab_spanner_delim()
    ```

    With `limit=1`, each column name is split only once. Splitting starts from the last delimiter
    (the default `split="last"`), so the column labels are `"pop"` and `"gdp"` and a single level of
    spanners keeps the rest of the name (e.g., `"province.NL_ZH"`).

    ```{python}
    gt_tbl.tab_spanner_delim(limit=1)
    ```

    With `reverse=True`, the order of the fragments is reversed, so that the first fragment
    (`"province"`) becomes the column label of every column, and `"pop"` and `"gdp"` are the
    top-level spanners.

    ```{python}
    gt_tbl.tab_spanner_delim(reverse=True)
    ```

    Here's another example, with the `population_*` columns of the `towny` dataset split at the
    underscore.

    ```{python}
    from great_tables.data import towny

    lil_towny = (
        pl.DataFrame(towny)
        .select("name", cs.starts_with("population"))
        .head()
    )

    GT(lil_towny).tab_spanner_delim(delim="_")
    ```
    """

    sel_cols = resolve_cols_c(data=self, expr=columns)

    # TODO: replace the not reverse
    spter = SpannerTransformer(delim=delim, split=split, limit=limit, reverse=not reverse)

    # TODO: validate, and wrap rect in dataclass
    # since there are constraints, like level 0 (labels) can't be None
    rect = spter.get_rectangle(spter.split_columns(sel_cols))

    new_obj = copy.copy(self)

    # for `first_col`, call `.cols_label()`; a column that already has a label of its own (one
    # that isn't the column name) keeps it, as in R gt
    names_as_labels = {col.var for col in self._boxhead if col.column_label == col.var}
    new_obj = cols_label(
        new_obj, {k: v for k, v in rect[0].items() if v is not None and k in names_as_labels}
    )

    # for `other_cols`, call `.tab_spanner()`

    for col_labels in rect[1:]:
        spanner_cfgs = spter.spanner_groups(col_labels)
        for cfg in spanner_cfgs:
            spanner_id = _unique_spanner_id(new_obj._spanners, cfg["label"])
            new_obj = tab_spanner(
                new_obj, id=spanner_id, gather=False, label=cfg["label"], columns=cfg["columns"]
            )
    return new_obj


def tab_spanner_label_with(
    self: GTSelf,
    fn: Callable[[str], str | BaseText],
    spanners: str | list[str] | None = None,
    levels: int | list[int] | None = None,
) -> GTSelf:
    """
    Relabel column spanners using a function.

    Spanner labels sometimes need the same small fix across the board. This is especially so with
    spanners made by [`tab_spanner_delim()`](`great_tables.GT.tab_spanner_delim`), whose labels are
    pieces of the column names, like `"population"` or `"north_east"`. Rather than relabeling each
    spanner by hand, `tab_spanner_label_with()` passes every label through a function that you
    provide.

    The function gets the current label and returns the new one: `fn=str.title` turns
    `"population"` into `"Population"`, and `fn=lambda x: x.replace("_", " ")` turns `"north_east"`
    into `"north east"`. It can also return a label made with [`md()`](`great_tables.md`) or
    [`html()`](`great_tables.html`), or a string with units notation. By default, every spanner is
    relabeled, but this can be limited by spanner ID (with `spanners=`), by spanner level (with
    `levels=`), or both. Only plain-text labels are passed to the function: labels made with `md()`
    or `html()`, or that use units notation, are left as they are.

    Spanner IDs aren't changed, so methods that target spanners by ID, like
    [`loc.spanner_labels()`](`great_tables.loc.spanner_labels`), still work after relabeling. The
    same approach for column labels is available in
    [`cols_label_with()`](`great_tables.GT.cols_label_with`). The User Guide has more on spanners
    in [Adding Column Spanners](../user-guide/column-labels.qmd#adding-column-spanners).

    Parameters
    ----------
    fn
        A function that accepts a spanner label as input and returns a new label. It can return a
        string (which may use units notation, see [`define_units()`](`great_tables.define_units`))
        or a label made with the [`md()`](`great_tables.md`) or [`html()`](`great_tables.html`)
        helper functions.
    spanners
        The spanners to relabel. Supplied as a single spanner ID or a list of spanner ID values. If
        `None` (the default), then all spanners will be relabeled (subject to any constraint imposed
        by `levels=`).
    levels
        The spanner levels to relabel, supplied as a single level or a list of levels. Spanners are
        placed on levels starting from `0` (the level closest to the column labels). If `None` (the
        default), then no levels-based constraint is applied.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Examples
    --------
    Let's use a subset of the `towny` dataset, where the `population_*` and `density_*` columns can
    be split at the underscore with `tab_spanner_delim()`. That gives us two spanners, labeled
    `"population"` and `"density"`.

    ```{python}
    from great_tables import GT
    from great_tables.data import towny

    towny_mini = towny[
        ["name", "population_2016", "population_2021", "density_2016", "density_2021"]
    ].head(5)

    gt_tbl = GT(towny_mini, rowname_col="name").tab_spanner_delim(delim="_")
    gt_tbl
    ```

    We can pass `str.title` to the `fn` parameter to capitalize the spanner labels.

    ```{python}
    gt_tbl.tab_spanner_label_with(fn=str.title)
    ```

    The function can return a string that uses units notation. Here, only the spanner with the ID
    `"density"` is relabeled, with the units of population density added to its label.

    ```{python}
    gt_tbl.tab_spanner_label_with(
        fn=lambda x: x.title() + " ({{ppl / km^2}})",
        spanners="density",
    )
    ```

    See Also
    --------
    [`cols_label_with()`](`great_tables.GT.cols_label_with`) : Relabel columns using a function.
    """
    sel_ids = _resolve_spanner_ids(self._spanners, spanners=spanners, levels=levels)

    new_spans: list[SpannerInfo] = []
    for span in self._spanners:
        if span.spanner_id in sel_ids and isinstance(span.spanner_label, str):
            span = replace(span, spanner_label=_new_spanner_label(fn(span.spanner_label)))
        new_spans.append(span)

    return self._replace(_spanners=Spanners(new_spans))


def _new_spanner_label(label: Any) -> str | BaseText | UnitStr:
    """Check a new spanner label, turning a string that uses units notation into a `UnitStr`."""
    from great_tables._helpers import UnitStr

    # Handle units syntax in the label (e.g., "Density ({{ppl / mi^2}})")
    if isinstance(label, str):
        unitstr = UnitStr.from_str(label)

        if len(unitstr.units_str) == 1 and isinstance(unitstr.units_str[0], str):
            return unitstr.units_str[0]
        return unitstr

    if isinstance(label, BaseText):
        return label

    raise ValueError(
        "Spanner labels must be strings or Text objects. Use `md()` or `html()` for formatting."
    )


def _resolve_spanner_ids(
    crnt_spanners: Spanners,
    spanners: str | list[str] | None = None,
    levels: int | list[int] | None = None,
) -> set[str]:
    """Return the IDs of the spanners selected by ID (`None` means all) and by level."""
    crnt_ids = [span.spanner_id for span in crnt_spanners]

    if spanners is None:
        sel_ids = list(crnt_ids)
    else:
        sel_ids = [spanners] if isinstance(spanners, str) else list(spanners)
        missing = [id for id in sel_ids if id not in crnt_ids]
        if missing:
            raise ValueError(f"These spanner ID values do not exist in the table: {missing}.")

    if levels is not None:
        sel_levels = [levels] if isinstance(levels, int) else list(levels)
        crnt_levels = {span.spanner_level for span in crnt_spanners}
        missing_levels = [lvl for lvl in sel_levels if lvl not in crnt_levels]
        if missing_levels:
            raise ValueError(f"These spanner levels do not exist in the table: {missing_levels}.")

        ids_at_levels = {
            span.spanner_id for span in crnt_spanners if span.spanner_level in sel_levels
        }
        sel_ids = [id for id in sel_ids if id in ids_at_levels]

    return set(sel_ids)


def _unique_spanner_id(spanners: Spanners, label: str) -> str:
    """Use the label as the spanner id, adding a numeric suffix if a spanner already has it.

    The same label can occur at more than one spanner level (e.g., `sales.2020.q1` and
    `sales.total`), or it can match the id of a spanner that was added before.
    """
    crnt_spanner_ids = {span.spanner_id for span in spanners}

    spanner_id = label
    n = 1
    while spanner_id in crnt_spanner_ids:
        spanner_id = f"{label}-{n}"
        n += 1

    return spanner_id


def _validate_sel_cols(columns: SelectExpr, sel_cols: list[str], col_vars: list[str]) -> None:
    if not sel_cols:
        raise ValueError("No columns selected.")

    # `resolve_cols_c()` silently drops any string entries in `columns` that don't match a
    # column in the data, so `sel_cols` can never catch that case on its own; validate the
    # originally-requested string names directly against the table's columns as well.
    if is_list(columns):
        requested_cols = [col for col in columns if isinstance(col, str)]
        if not all(col in col_vars for col in requested_cols):
            raise ValueError("All `columns` must exist and be visible in the input `data` table.")

    if not all(col in col_vars for col in sel_cols):
        raise ValueError("All `columns` must exist and be visible in the input `data` table.")


def _check_movable(data: GTData, columns: SelectExpr, arg: str = "columns") -> None:
    """Raise if stub or row group columns are named in a `cols_move*()` method.

    Their position is set by `rowname_col=` / `groupname_col=` in `GT()`, so (as in R gt) they
    can't be selected for moving or as the `after=` column.
    """

    named = [columns] if isinstance(columns, str) else columns
    if not is_list(named):
        return

    stub_or_group = [
        *data._boxhead.vars_from_type(ColInfoTypeEnum.stub),
        *data._boxhead.vars_from_type(ColInfoTypeEnum.row_group),
    ]
    named_stub = [x for x in named if isinstance(x, str) and x in stub_or_group]

    if named_stub:
        raise ValueError(
            f"`{arg}=` can't include stub or row group columns ({', '.join(map(repr, named_stub))}); "
            "their position is set by `rowname_col=` and `groupname_col=` in `GT()`."
        )


def cols_move(self: GTSelf, columns: SelectExpr, after: str) -> GTSelf:
    """Move one or more columns.

    The order of columns in the input DataFrame is often set by how the data was produced, not by
    how a reader should take it in. A name column might end up after the measurements, or two
    columns that belong side by side might be far apart. You could reorder the DataFrame before
    making the table, but `cols_move()` lets you do it as one more step in the table-building chain.
    It works on the table's column series only and leaves the underlying data as it is.

    The method takes the columns given in `columns=` and places them directly after the column named
    in `after=`. All other columns keep their order. When `columns=` is a list of names, the moved
    columns appear in the order of that list: in a table with columns `a`, `b`, `c`, `d` and `e`,
    `cols_move(["d", "b"], after="a")` gives the order `a`, `d`, `b`, `c`, `e`. When `columns=` is
    a selector (like `cs.numeric()` from Polars), the selected columns are moved in their table
    order. If the `after=` column is itself among `columns=`, that column stays where it is and the
    others are moved after it.

    Every column named in `columns=` and `after=` must exist in the table, otherwise a `ValueError`
    is raised. The same goes for a selector that matches no columns. Columns used as the stub or as
    row groups (set with `rowname_col=` and `groupname_col=` in `GT()`) can't be moved, since their
    placement is fixed by the table structure. Hidden columns can be moved, and they keep their
    hidden state.

    To move columns to the very beginning or end of the column series, use
    [`cols_move_to_start()`](`great_tables.GT.cols_move_to_start`) or
    [`cols_move_to_end()`](`great_tables.GT.cols_move_to_end`). To set the complete order in one
    step, use [`cols_reorder()`](`great_tables.GT.cols_reorder`). The User Guide has more on this in
    [Moving and Relabeling
    Columns](../user-guide/column-labels.qmd#moving-and-relabeling-columns).

    Parameters
    ----------
    columns
        The columns to move. Can either be a single column name, a list of column names, or a
        column selector. A column that's listed more than once is moved once.
    after
        The name of the column after which the `columns` should be placed. Only a single column
        name can be given here.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Examples
    --------
    Let's use the `countrypops` dataset to create a table. We'll choose to position the `population`
    column after the `country_name` column by using the `cols_move()` method.

    ```{python}
    from great_tables import GT
    from great_tables.data import countrypops

    countrypops_mini = countrypops.loc[countrypops["country_name"] == "Japan"][
        ["country_name", "year", "population"]
    ].tail(5)

    (
        GT(countrypops_mini)
        .cols_move(
            columns="population",
            after="country_name"
        )
    )
    ```
    """

    # If `columns` is a string, convert it to a list
    if isinstance(columns, str):
        columns = [columns]

    _check_movable(self, columns)
    _check_movable(self, after, arg="after")

    sel_cols = resolve_cols_c(data=self, expr=columns)

    sel_after = resolve_cols_c(data=self, expr=[after])

    col_vars = [col.var for col in self._boxhead]

    if not sel_after:
        raise ValueError(f"Column {after} not found in table.")
    elif len(sel_after) > 1:  # pragma: no cover
        raise ValueError(
            f"Only 1 value should be supplied to `after`, received argument: {sel_after}"
        )

    _validate_sel_cols(columns, sel_cols, col_vars)

    # (A column can be selected more than once, by its name and its position or in a longer list)
    moving_columns = [col for col in dict.fromkeys(sel_cols) if col not in sel_after]
    other_columns = [col for col in col_vars if col not in moving_columns]

    indx = other_columns.index(after)
    final_vars = [
        *other_columns[: indx + 1],
        *moving_columns,
        *other_columns[indx + 1 :],
    ]

    new_boxhead = self._boxhead.reorder(final_vars)
    return self._replace(_boxhead=new_boxhead)


def _resolve_spanner_move_columns(
    self: GTData,
    by_spanners_id: str | list[str],
) -> list[str]:
    ids = [by_spanners_id] if isinstance(by_spanners_id, str) else by_spanners_id

    if not ids:
        raise ValueError("At least one spanner ID must be provided.")

    if len(ids) != len(set(ids)):
        raise ValueError("Each spanner ID can appear only once.")

    spanners = {spanner.spanner_id: spanner for spanner in self._spanners}
    col_vars = [col.var for col in self._boxhead]

    selected: set[str] = set()
    moving: list[str] = []

    for spanner_id in ids:
        if spanner_id not in spanners:
            raise ValueError(f"Unknown spanner ID: {spanner_id!r}.")

        spanner = spanners[spanner_id]
        group = set(spanner.vars)

        # (A spanner above it, or one below that it only partly covers, would lose some columns)
        for other in self._spanners:
            other_cols = set(other.vars)
            if group & other_cols and not other_cols <= group:
                raise ValueError(
                    f"Moving spanner {spanner_id!r} could split spanner {other.spanner_id!r}, "
                    "which also spans other columns."
                )

        if selected & group:
            raise ValueError("Selected spanners must not overlap.")

        moving.extend(col for col in col_vars if col in group)
        selected.update(group)

    return moving


def cols_move_to_start(
    self: GTSelf,
    columns: SelectExpr = None,
    *,
    by_spanners_id: str | list[str] | None = None,
) -> GTSelf:
    """Move one or more columns to the start.

    The leftmost columns of a table are the ones a reader sees first, so they usually hold whatever
    identifies a row: a name, a date, or a code. When those columns aren't at the front of the
    input DataFrame, `cols_move_to_start()` brings them there without having to spell out the order
    of every other column.

    The columns given in `columns=` are placed at the start of the column series and all other
    columns follow in their existing order. A list of names sets the order of the moved columns:
    in a table with columns `a`, `b`, `c`, `d` and `e`, `cols_move_to_start(["d", "b"])` gives the
    order `d`, `b`, `a`, `c`, `e`. A selector moves the matching columns in their table order
    instead.

    Every named column must exist in the table, otherwise a `ValueError` is raised. The same goes
    for a selector that matches no columns. Stub and row group columns (set with `rowname_col=` and
    `groupname_col=` in `GT()`) can't be moved, but there's no need to: the stub is always drawn at
    the left of the table, before the first column.

    The counterpart for the other side of the table is
    [`cols_move_to_end()`](`great_tables.GT.cols_move_to_end`). To place columns after a specific
    column, use [`cols_move()`](`great_tables.GT.cols_move`), and to set the complete order in one
    step, use [`cols_reorder()`](`great_tables.GT.cols_reorder`). The User Guide has more on this in
    [Moving and Relabeling
    Columns](../user-guide/column-labels.qmd#moving-and-relabeling-columns).

    Parameters
    ----------
    columns
        The columns to move to the start. Can either be a single column name, a list of column
        names, or a column selector. A column that's listed more than once is moved once.

    by_spanners_id
        A spanner ID or a list of spanner IDs to move to the start.
        Spanners are selected by ID, not by label. The current column order
        within each spanner is preserved, and multiple spanners are moved
        in the order given. Cannot be combined with `columns=`.
        Selections that overlap or would split an enclosing spanner are
        not supported; move the enclosing spanner instead.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Examples
    --------
    For this example, we'll use a portion of the `countrypops` dataset to create a simple table.
    Let's move the `year` column, which is the middle column, to the start of the column series with
    the `cols_move_to_start()` method.

    ```{python}
    from great_tables import GT
    from great_tables.data import countrypops

    countrypops_mini = countrypops.loc[countrypops["country_name"] == "Fiji"][
        ["country_name", "year", "population"]
    ].tail(5)

    GT(countrypops_mini).cols_move_to_start(columns="year")
    ```

    We can also move multiple columns at a time. With the same `countrypops`-based table
    (`countrypops_mini`), let's move both the `year` and `population` columns to the start of the
    column series.

    ```{python}
    GT(countrypops_mini).cols_move_to_start(columns=["year", "population"])
    ```
    """

    if by_spanners_id is not None:
        if columns is not None:
            raise ValueError("Specify either columns or by_spanners_id, not both.")

        columns = _resolve_spanner_move_columns(self, by_spanners_id)
    elif columns is None:
        raise ValueError("Specify either columns or by_spanners_id.")

    # If `columns` is a string, convert it to a list
    if isinstance(columns, str):
        columns = [columns]

    _check_movable(self, columns)

    sel_cols = resolve_cols_c(data=self, expr=columns)

    col_vars = [col.var for col in self._boxhead]

    _validate_sel_cols(columns, sel_cols, col_vars)

    moving_columns = list(dict.fromkeys(sel_cols))
    other_columns = [col for col in col_vars if col not in moving_columns]

    final_vars = [*moving_columns, *other_columns]

    new_boxhead = self._boxhead.reorder(final_vars)
    return self._replace(_boxhead=new_boxhead)


def cols_move_to_end(
    self: GTSelf,
    columns: SelectExpr = None,
    *,
    by_spanners_id: str | list[str] | None = None,
) -> GTSelf:
    """Move one or more columns to the end.

    Some columns are best read last: totals, notes, or supporting values that only make sense once
    the main figures have been seen. When such columns sit early in the input DataFrame,
    `cols_move_to_end()` sends them to the right side of the table without having to spell out the
    order of every other column.

    The columns given in `columns=` are placed at the end of the column series, after all other
    columns, which keep their existing order. A list of names sets the order of the moved columns:
    in a table with columns `a`, `b`, `c`, `d` and `e`, `cols_move_to_end(["b", "a"])` gives the
    order `c`, `d`, `e`, `b`, `a`. A selector moves the matching columns in their table order
    instead.

    Every named column must exist in the table, otherwise a `ValueError` is raised. The same goes
    for a selector that matches no columns. Stub and row group columns (set with `rowname_col=` and
    `groupname_col=` in `GT()`) can't be moved, since their placement is fixed by the table
    structure.

    The counterpart for the other side of the table is
    [`cols_move_to_start()`](`great_tables.GT.cols_move_to_start`). To place columns after a
    specific column, use [`cols_move()`](`great_tables.GT.cols_move`), and to set the complete order
    in one step, use [`cols_reorder()`](`great_tables.GT.cols_reorder`). The User Guide has more on
    this in [Moving and Relabeling
    Columns](../user-guide/column-labels.qmd#moving-and-relabeling-columns).

    Parameters
    ----------
    columns
        The columns to move to the end. Can either be a single column name, a list of column names,
        or a column selector. A column that's listed more than once is moved once.

    by_spanners_id
        A spanner ID or a list of spanner IDs to move to the end.
        Spanners are selected by ID, not by label. The current column order
        within each spanner is preserved, and multiple spanners are moved
        in the order given. Cannot be combined with `columns=`.
        Selections that overlap or would split an enclosing spanner are
        not supported; move the enclosing spanner instead.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Examples
    --------
    For this example, we'll use a portion of the `countrypops` dataset to create a simple table.
    Let's move the `year` column, which is the middle column, to the end of the column series with
    the `cols_move_to_end()` method.

    ```{python}
    from great_tables import GT
    from great_tables.data import countrypops

    countrypops_mini = countrypops.loc[countrypops["country_name"] == "Benin"][
        ["country_name", "year", "population"]
    ].tail(5)

    GT(countrypops_mini).cols_move_to_end(columns="year")
    ```

    We can also move multiple columns at a time. With the same `countrypops`-based table
    (`countrypops_mini`), let's move both the `year` and `country_name` columns to the end of the
    column series.

    ```{python}
    GT(countrypops_mini).cols_move_to_end(columns=["year", "country_name"])
    ```
    """

    if by_spanners_id is not None:
        if columns is not None:
            raise ValueError("Specify either columns or by_spanners_id, not both.")

        columns = _resolve_spanner_move_columns(self, by_spanners_id)
    elif columns is None:
        raise ValueError("Specify either columns or by_spanners_id.")

    # If `columns` is a string, convert it to a list
    if isinstance(columns, str):
        columns = [columns]

    _check_movable(self, columns)

    sel_cols = resolve_cols_c(data=self, expr=columns)

    col_vars = [col.var for col in self._boxhead]

    _validate_sel_cols(columns, sel_cols, col_vars)

    moving_columns = list(dict.fromkeys(sel_cols))
    other_columns = [col for col in col_vars if col not in moving_columns]

    final_vars = [*other_columns, *moving_columns]

    new_boxhead = self._boxhead.reorder(final_vars)
    return self._replace(_boxhead=new_boxhead)


def cols_hide(self: GTSelf, columns: SelectExpr) -> GTSelf:
    """Hide one or more columns.

    A DataFrame often carries columns that a table needs but a reader doesn't: an ID used for
    lookups, a flag that drives conditional styling, or a raw value that's merged into another
    column. Dropping such columns before calling `GT()` would make them unavailable to the table,
    so `cols_hide()` keeps them in the data and leaves them out of the rendered output instead.

    Hiding is a rendering directive. A hidden column doesn't appear in the HTML, LaTeX, or any other
    output, but it's still part of the table and can be used everywhere else: in a `rows=`
    expression (like `rows=pl.col("flag") == 1` in a formatting method, with `flag` hidden), in
    [`tab_style()`](`great_tables.GT.tab_style`) with
    [`from_column()`](`great_tables.from_column`), or in a
    [`cols_merge()`](`great_tables.GT.cols_merge`) pattern. Hidden columns can also be moved and
    formatted, and those settings take effect if the column is shown again. A spanner whose
    columns are all hidden isn't shown either. The call can go anywhere in a method chain, and
    hiding a column that's already hidden does nothing.

    Stub columns (set with `rowname_col=` in `GT()`) can be hidden as well. With a hierarchical
    stub, hiding one level leaves the others, and hiding every stub column removes the stub. The row
    group column (`groupname_col=`) can't be hidden, since its values are the row group labels;
    trying to hide it raises a `ValueError`.

    To show hidden columns again, use [`cols_unhide()`](`great_tables.GT.cols_unhide`). The User
    Guide has more on this in [Hiding Columns](../user-guide/column-labels.qmd#hiding-columns).

    Parameters
    ----------
    columns
        The columns to hide in the output display table. Can either be a single column name, a list
        of column names, or a column selector. Stub columns can be hidden too, but the row group
        column can't.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Examples
    --------
    For this example, we'll use a portion of the `countrypops` dataset to create a simple table.
    Let's hide the `year` column with the `cols_hide()` method.

    ```{python}
    from great_tables import GT
    from great_tables.data import countrypops

    countrypops_mini = countrypops.loc[countrypops["country_name"] == "Benin"][
        ["country_name", "year", "population"]
    ].tail(5)

    GT(countrypops_mini).cols_hide(columns="year")
    ```
    """

    # If `columns` is a string, convert it to a list
    if isinstance(columns, str):
        columns = [columns]

    # The row group column is never drawn as a column, so it can't be hidden
    group_cols = self._boxhead.vars_from_type(ColInfoTypeEnum.row_group)
    if is_list(columns):
        named_group = [col for col in columns if isinstance(col, str) and col in group_cols]
        if named_group:
            raise ValueError(
                f"The row group column ({', '.join(map(repr, named_group))}) can't be hidden: its "
                "values are the row group labels. To leave the row groups out, don't set "
                "`groupname_col=` in `GT()`."
            )

    sel_cols = resolve_cols_c(data=self, expr=columns, excl_stub=False)

    col_vars = [col.var for col in self._boxhead]

    _validate_sel_cols(columns, sel_cols, col_vars)

    # New boxhead with hidden columns
    new_boxhead = self._boxhead.set_cols_hidden(sel_cols)

    return self._replace(_boxhead=new_boxhead)


def cols_unhide(self: GTSelf, columns: SelectExpr) -> GTSelf:
    """Unhide one or more columns.

    Tables are sometimes built in stages: a shared function may set up a `GT` object with some
    columns hidden, and a particular report may need one of those columns after all. Since hiding
    only affects rendering, the column is still there, and `cols_unhide()` makes it visible again.

    The columns given in `columns=` are shown in the output again, in their current position in the
    column series. Anything set on them while they were hidden, like a format from
    [`fmt_number()`](`great_tables.GT.fmt_number`) or a move with
    [`cols_move()`](`great_tables.GT.cols_move`), takes effect once they're shown. Unhiding a column
    that isn't hidden does nothing. Stub columns hidden with
    [`cols_hide()`](`great_tables.GT.cols_hide`) can be unhidden too.

    The User Guide has more on this in [Hiding
    Columns](../user-guide/column-labels.qmd#hiding-columns).

    Parameters
    ----------
    columns
        The columns to unhide in the output display table. Can either be a single column name, a
        list of column names, or a column selector.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Examples
    --------
    For this example, we'll use a portion of the `countrypops` dataset to create a simple table.
    We'll hide the `year` column using `cols_hide()` and then unhide it with `cols_unhide()`,
    ensuring that the `year` column remains visible in the table.

    ```{python}
    from great_tables import GT
    from great_tables.data import countrypops

    countrypops_mini = countrypops.loc[countrypops["country_name"] == "Benin"][
        ["country_name", "year", "population"]
    ].tail(5)

    GT(countrypops_mini).cols_hide(columns="year").cols_unhide(columns="year")
    ```
    """

    # If `columns` is a string, convert it to a list
    if isinstance(columns, str):
        columns = [columns]

    # Stub columns can be hidden with `cols_hide()`, so they can be unhidden too
    sel_cols = resolve_cols_c(data=self, expr=columns, excl_stub=False)

    col_vars = [col.var for col in self._boxhead]

    _validate_sel_cols(columns, sel_cols, col_vars)

    # New boxhead with hidden columns
    new_boxhead = self._boxhead.set_cols_unhidden(sel_cols)

    return self._replace(_boxhead=new_boxhead)


@overload
def spanners_print_matrix(
    spanners: Spanners,
    boxhead: Boxhead,
    include_hidden: bool = False,
    *,
    ids: Literal[True],
    omit_columns_row: bool = False,
) -> tuple[SpannerMatrix, list[str]]: ...


@overload
def spanners_print_matrix(
    spanners: Spanners,
    boxhead: Boxhead,
    include_hidden: bool = False,
    ids: Literal[False] = False,
    omit_columns_row: bool = False,
) -> tuple[SpannerLabelMatrix, list[str]]: ...


def spanners_print_matrix(
    spanners: Spanners,
    boxhead: Boxhead,
    include_hidden: bool = False,
    ids: bool = False,
    omit_columns_row: bool = False,
) -> tuple[SpannerMatrix | SpannerLabelMatrix, list[str]]:
    if include_hidden:
        vars = [row.var for row in boxhead if not row.is_stub]
    else:
        vars = [row.var for row in boxhead if not row.is_stub and row.visible]

    if not spanners:
        return empty_spanner_matrix(vars=vars, omit_columns_row=omit_columns_row)

    # Modify `spanners_tbl` such that:
    # (1) only visible vars are included in the `vars` column
    # (2) entries with no vars (after step 1) are removed, and
    # (3) `spanner_level` values have all gaps removed, being compressed
    #     down to start at 1 (e.g., 7, 5, 3, 1 -> 4, 3, 2, 1)
    _vars = [set(span.vars) & set(vars) for span in spanners]
    non_empty_spans = [span for crnt_vars, span in zip(_vars, spanners) if len(crnt_vars)]

    if not non_empty_spans:
        return empty_spanner_matrix(vars=vars, omit_columns_row=omit_columns_row)

    _lvls = sorted({span.spanner_level for span in non_empty_spans})
    new_levels = [_lvls.index(span.spanner_level) for span in non_empty_spans]
    crnt_spans = Spanners(non_empty_spans).relevel(new_levels)

    spanner_height = len(_lvls)
    # TODO: span.built can be None. When does it get set?
    spanner_reprs = [span.spanner_id if ids else span.built_label() for span in crnt_spans]

    # Create a matrix with dimension spanner_height x vars (e.g. presented columns)
    label_matrix: SpannerLabelMatrix = [dict.fromkeys(vars) for _ in range(spanner_height)]

    for span_ii, span in enumerate(crnt_spans):
        label_matrix_spanner_level = label_matrix[span.spanner_level]
        for var in span.vars:
            # This if clause skips spanned columns that are not in the
            # boxhead vars we are planning to use (e.g. not in the visible ones
            # or in the stub).
            if var in label_matrix_spanner_level:
                label_matrix_spanner_level[var] = spanner_reprs[span_ii]

    # reverse order , so if you were to print it out, level 0 would appear on the bottom
    label_matrix.reverse()

    # add column names to matrix
    if not omit_columns_row:
        label_matrix.append({var: var for var in vars})

    return label_matrix, vars


def empty_spanner_matrix(
    vars: list[str], omit_columns_row: bool
) -> tuple[SpannerMatrix, list[str]]:
    if omit_columns_row:
        return [], vars

    return [{var: var for var in vars}], vars


def cols_width(
    self: GTSelf, cases: dict[str, str | float] | str | float | None = None, **kwargs: str | float
) -> GTSelf:
    """Set the widths of columns.

    By default, each column of a table is as wide as its content needs. That works well most of the
    time, but there are cases where you'll want more control: a column of long text that should
    wrap at a readable width, a set of numeric columns that should all be equally wide, or a table
    whose layout should stay the same as its data changes. The `cols_width()` method sets the width
    of any column you choose.

    Widths are given as keyword arguments (`cols_width(num="150px")`) or as a dictionary in
    `cases=`, with column names as keys. A width can be in pixels (`"150px"`), a percentage
    (`"20%"`), or any other CSS length (`"10em"`), and a plain number is taken as pixels (`150`
    gives `"150px"`). Each call adds to the widths set before, and setting a column's width again
    replaces its earlier value. To set the width of the stub, use the
    [`stub`](`great_tables.stub`) sentinel as a key (see the parameter description below).

    How strictly the widths are kept depends on whether every column has one. When every column has
    a width in pixels, the table is as wide as their sum and the widths are fixed: content that's
    too wide for its column wraps, or overflows if it can't. When every column has a width as a
    percentage, the table fills the width of its container, and the percentages are shares of it.
    When only some columns have a width (or the units are mixed), the widths act as a guide, and a
    column can still grow to fit content that can't wrap. Column widths are used in HTML output
    only: [`as_latex()`](`great_tables.GT.as_latex`) leaves them out.

    To set the width of the whole table instead, use the `table_width=` option of
    [`tab_options()`](`great_tables.GT.tab_options`). Column alignment is set with
    [`cols_align()`](`great_tables.GT.cols_align`). The User Guide has more on both in [Column
    Widths and Alignment](../user-guide/column-labels.qmd#column-widths-and-alignment).

    Parameters
    ----------
    cases
        A dictionary where the keys are column names and the values are the widths. Widths can be
        specified in pixels (e.g., `"50px"`) or as percentages (e.g., `"20%"`), or as any other CSS
        length (like `"10em"`). A number, or a string holding only a number, is taken as a number
        of pixels (so `50` and `"50"` both give `"50px"`). Anything else raises an error. Use the
        [`stub`](`great_tables.stub`) sentinel as a key to set the width of the stub column without
        risk of collision with a data column named `"stub"`, or `stub(n)` to set one level of a
        hierarchical stub (counting from the right).
        A single width, as in `cases="100px"`, applies to the column named `cases`.

    **kwargs
        Keyword arguments to specify column widths. Each keyword corresponds to a column name, with
        its value indicating the width (given as in `cases=`).

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Examples
    --------
    Let's use select columns from the `exibble` dataset to create a new table. We can specify the
    widths of columns with `cols_width()`. This is done by specifying the exact widths for table
    columns in a dictionary. In this example, we'll set the width of the `num` column to `"150px"`,
    the `char` column to `"100px"`, the `date` column to `"300px"`. All other columns won't be
    affected (their widths will be automatically set by their content).

    ```{python}
    import warnings
    from great_tables import GT, exibble

    warnings.filterwarnings("ignore")
    exibble_mini = exibble[["num", "char", "date", "datetime", "row"]].head(5)

    (
        GT(exibble_mini)
        .cols_width(
            cases={
                "num": "150px",
                "char": "100px",
                "date": "300px"
            }
        )
    )
    ```

    We can also specify the widths of columns as percentages. In this example, we'll set the width
    of the `num` column to `"20%"`, the `char` column to `"10%"`, and the `date` column to `"30%"`.
    Note that the percentages are relative and don't need to sum to 100%.

    ```{python}
    (
        GT(exibble_mini)
        .cols_width(
            cases={
                "num": "20%",
                "char": "10%",
                "date": "30%"
            }
        )
    )
    ```

    We can also mix and match pixel and percentage widths. In this example, we'll set the width of
    the `num` column to `"150px"`, the `char` column to `"10%"`, and the `date` column to `"30%"`.

    ```{python}
    (
        GT(exibble_mini)
        .cols_width(
            cases={
                "num": "150px",
                "char": "10%",
                "date": "30%"
            }
        )
    )
    ```

    If we set the width of all columns, the table will be forced to use the specified widths (i.e.,
    a column width less than the content width will be honored). In this next example, we'll set
    widths for all columns. This is a good way to ensure that the widths you specify are fully
    respected (and not overridden by automatic width calculations).

    ```{python}
    (
        GT(exibble_mini)
        .cols_width(
            cases={
                "num": "30px",
                "char": "100px",
                "date": "100px",
                "datetime": "200px",
                "row": "50px"
            }
        )
    )
    ```

    Notice that in the above example, the `num` column is very small (only `30px`) and the content
    overflows. When not specifying the width of all columns, the table will automatically adjust the
    column widths based on the content (and you wouldn't get the overflowing behavior seen in the
    previous example).

    When a table has a stub (row labels), use the [`stub`](`great_tables.stub`) sentinel to set its
    width. This avoids any ambiguity with a data column that happens to be named `"stub"`. With a
    hierarchical stub, [`stub`](`great_tables.stub`) sets the width of every stub column, and
    `stub(n)` sets the width of a single level, counting from the right (`stub(1)` is the column
    holding the row labels).

    ```{python}
    from great_tables import GT, stub
    from great_tables.data import gtcars

    gtcars_mini = gtcars[["model", "year", "hp", "msrp"]].head(6)

    (
        GT(gtcars_mini, rowname_col="model")
        .cols_width(
            cases={
                stub: "200px",
                "year": "60px",
                "hp": "60px",
                "msrp": "120px",
            }
        )
    )
    ```

    Here's a hierarchical stub with a different width for each level.

    ```{python}
    (
        GT(gtcars[["mfr", "model", "year", "hp"]].head(6), rowname_col=["mfr", "model"])
        .cols_width(cases={stub(2): "120px", stub(1): "200px", "year": "60px", "hp": "60px"})
    )
    ```
    """
    # (A width that isn't in a dictionary is for a column named `cases`, and is checked as any is)
    if cases is not None and not isinstance(cases, dict):
        cases = {"cases": cases}
    cases = cases if cases is not None else {}
    new_cases = cases | kwargs

    # If nothing is provided, return `data` unchanged
    if not new_cases:
        return self

    curr_boxhead = self._boxhead

    # Resolve stub sentinel keys to the actual stub column variable names: `stub` sets every stub
    # column, `stub(n)` sets one level (counting from the right), and widths given for named columns
    # take precedence over both
    from ._helpers import _StubSentinel

    stub_keys = [k for k in new_cases if isinstance(k, _StubSentinel)]
    if stub_keys:
        stub_cols = [col.var for col in curr_boxhead._get_stub_columns()]
        stub_widths: dict[str, str | float] = {}

        for key in sorted(stub_keys, key=lambda k: k._level is not None):
            width = new_cases.pop(key)
            if key._level is None:
                # No stub column present: the plain `stub` key is dropped silently
                stub_widths |= dict.fromkeys(stub_cols, width)
            elif key._level > len(stub_cols):
                raise ValueError(
                    f"`{key!r}` refers to stub level {key._level} (counting from the right), but "
                    f"the stub has {len(stub_cols)} column(s)."
                )
            else:
                stub_widths[stub_cols[-key._level]] = width

        new_cases = stub_widths | new_cases

    # Get the full list of column names for the data
    column_names = curr_boxhead._get_columns()
    mod_columns = list(new_cases.keys())

    # Stop function if any of the column names specified are not in `cols_width`
    # msg: "All column names provided must exist in the input `.data` table."
    _assert_list_is_subset(mod_columns, set_list=column_names)

    for col, width in new_cases.items():
        curr_boxhead = curr_boxhead._set_column_width(col, _normalize_col_width(col, width))

    return self._replace(_boxhead=curr_boxhead)


_CSS_LENGTH = re.compile(r"(\d+\.?\d*|\.\d+)([a-z]+|%)", re.IGNORECASE)
_BARE_NUMBER = re.compile(r"\d+\.?\d*|\.\d+")
_CSS_LENGTH_FUNCTIONS = ("calc(", "min(", "max(", "clamp(", "var(")


def _normalize_col_width(col: str, width: float | str) -> str:
    """Check a `cols_width()` value, turning a number (or a number in a string) into pixels."""

    from ._fontawesome import CSS_LENGTH_UNITS

    if isinstance(width, (int, float)) and not isinstance(width, bool):
        if width < 0:
            raise ValueError(f"The width of column `{col}` can't be negative (got {width}).")
        return f"{width}px"

    if not isinstance(width, str):
        raise TypeError(
            f"The width of column `{col}` must be a string (like `'100px'` or `'20%'`) or a number "
            f"of pixels, not a `{type(width).__name__}`."
        )

    value = width.strip()

    if _BARE_NUMBER.fullmatch(value):
        return f"{value}px"

    m = _CSS_LENGTH.fullmatch(value)
    if (
        (m is not None and m.group(2).lower() in CSS_LENGTH_UNITS)
        or value.lower() == "auto"
        or value.lower().startswith(_CSS_LENGTH_FUNCTIONS)
    ):
        return value

    raise ValueError(
        f"The width of column `{col}` must be a CSS length (like `'100px'` or `'20%'`) or a number "
        f"of pixels, but got {width!r}."
    )


def cols_merge(
    self: GTSelf,
    columns: SelectExpr,
    hide_columns: SelectExpr | Literal[False] = None,
    rows: RowSelectExpr = None,
    pattern: str | None = None,
) -> GTSelf:
    """Merge data from two or more columns into a single column.

    Values that belong together are often stored in separate columns: the low and high of a range,
    a measurement and its unit, or a first and last name. Showing them side by side in one column
    reads better than spreading them across several, and it saves width too. The `cols_merge()`
    method combines the values of two or more columns into one, following a pattern that you
    provide.

    The first column in `columns=` is the target, the one whose cells get the merged text, and the
    others supply values to it. In `pattern=`, `{0}` stands for the value of the first column,
    `{1}` for the second, and so on, in the order of `columns=`. So with the columns `["v", "lo",
    "hi"]`, the pattern `"{0} ({1}-{2})"` turns the values `38.2`, `3` and `8` into
    `"38.2 (3-8)"`. Without a pattern, the values are joined with spaces (`"38.2 3 8"`). Merging
    happens after formatting, so each value appears as its own column's formatting made it (with
    [`fmt_number()`](`great_tables.GT.fmt_number`) and `decimals=2` on `v`, the result starts with
    `"38.20"`). Since the order of columns matters, a list of names is preferred over a selector
    here.

    By default, every column other than the target is hidden once its values are merged in; use
    `hide_columns=` to hide only some of them, or `False` to keep all of them in view. The `rows=`
    argument limits the merge to some rows, and the target cells of the other rows keep their own
    value. A missing value appears as `NA` in the merged text, so the pattern can wrap any part
    that should disappear with a missing value in `<<` and `>>`, as described in the section on
    patterns below. The pattern's own text goes into HTML output as is, so an HTML entity like
    `&mdash;` only works there; typing the character itself (`—`) works everywhere. In LaTeX
    output, the special characters in the pattern's text (like `&`, `%` or `_`) are escaped, while
    the `{n}` placeholders and the `<<`/`>>` markers are left as is, so a pattern can't hold raw
    LaTeX commands.

    For common pairings, there are methods that take care of the pattern and of missing values for
    you: [`cols_merge_uncert()`](`great_tables.GT.cols_merge_uncert`) for a value and its
    uncertainty, [`cols_merge_range()`](`great_tables.GT.cols_merge_range`) for a range, and
    [`cols_merge_n_pct()`](`great_tables.GT.cols_merge_n_pct`) for a count and a percentage. The
    User Guide has more on all of them in [Merging
    Columns](../user-guide/merging-columns.qmd#merging-with-a-pattern).

    Parameters
    ----------
    columns
        The columns for which the merging operations should be applied. The first column name
        resolved will be the target column (i.e., undergo mutation) and the other columns will serve
        to provide input. Can be a list of column names or a selection expression, though a list is
        preferred here to ensure the order of columns is exactly as intended (since order matters
        for the `pattern=` parameter). At least two columns are needed.
    hide_columns
        The columns to hide once the merge is set up (through
        [`cols_hide()`](`great_tables.GT.cols_hide`)). This is convenient if the only purpose of
        these columns is to provide values to the target column. Only columns that are part of
        `columns=` are hidden here (others raise a warning, and need a separate `cols_hide()`
        call). To suppress any hiding of columns, `False` can be used here. By default, all columns
        other than the first one specified in `columns=` will be hidden.
    rows
        In conjunction with `columns=`, we can specify which of their rows should participate in the
        merging process. The default is all rows. Alternatively, we can supply a row index, a list
        of row indices, a Narwhals expression such as `nw.col("x") > 0`, or (for Polars DataFrames)
        a Polars expression such as `pl.col("x") > 0`.
    pattern
        A formatting pattern that specifies the arrangement of the column values and any string
        literals. The pattern uses numbers (within `{}`) that correspond to the indices of columns
        provided in `columns=`, counting from `0`. If two columns are provided in `columns=` and we
        would like to combine the cell data onto the first column, `"{0} {1}"` could be used. If a
        pattern isn't provided then a space-separated pattern that includes all columns will be
        generated automatically. The pattern can also use `<<`/`>>` to surround spans of text that
        will be removed if any of the contained `{}` yields a missing value. Further details are
        provided in the *How the pattern works* section.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    How the pattern works
    ---------------------
    There are two types of templating for the `pattern` string:

    - `{` `}` for arranging single column values in a row-wise fashion
    - `<<` `>>` to surround spans of text that will be removed if any of the contained `{` `}`
    yields a missing value

    Integer values are placed in `{}` and those values correspond to the columns involved in the
    merge, in the order they are provided in the `columns=` argument. So the pattern
    `"{0} ({1}-{2})"` corresponds to the target column value listed first in `columns` and the
    second and third columns cited (formatted as a range in parentheses). With hypothetical values,
    this might result as the merged string `"38.2 (3-8)"`.

    Because some values involved in merging may be missing, it is likely that something like
    `"38.2 (3-NA)"` would be undesirable. For such cases, placing sections of text in `<<>>`
    results in the entire span being eliminated if there were to be a missing value (arising from
    `{}` values). We could instead opt for a pattern like `"{0}<< ({1}-{2})>>"`, which results in
    `"38.2"` if either columns `{1}` or `{2}` have a missing value. We can even use a more complex
    nesting pattern like `"{0}<< ({1}-<<{2}>>)>>"` to retain a lower limit in parentheses (where
    `{2}` is missing) but remove the range altogether if `{1}` is missing.

    One more thing to note here is that if [`sub_missing()`](`great_tables.GT.sub_missing`) is used
    on values in a column, those specific values affected won't be considered truly missing by
    `cols_merge()` (since they have been explicitly handled with substitute text).

    Examples
    --------
    Let's use a subset of the `sp500` dataset to create a table. We'll merge the `open` & `close`
    columns together, and the `low` & `high` columns (putting an em dash between both).

    ```{python}
    from great_tables import GT, data
    import polars as pl

    sp500_mini = (
        data.pl.sp500
        .slice(49, 6)
        .select("open", "close", "low", "high")
    )

    (
        GT(sp500_mini)
        .fmt_number(
            columns=["open", "close", "low", "high"],
            decimals=2,
            use_seps=False
        )
        .cols_merge(columns=["open", "close"], pattern="{0}—{1}")
        .cols_merge(columns=["low", "high"], pattern="{0}—{1}")
        .cols_label(open="open/close", low="low/high")
    )
    ```

    Now we'll use a portion of the `gtcars` for the next example that accounts for missing values in
    the `pattern=` parameter. Use the `.cols_merge()` method twice to merge together the: (1) `trq`
    and `trq_rpm` columns, and (2) `mpg_c` & `mpg_h` columns. Given the presence of missing values,
    we can use patterns with `<<`/`>>` to create conditional text spans, avoiding results where
    any of the merged columns have missing values.

    ```{python}
    from great_tables import data
    import polars.selectors as cs

    gtcars_pl = (
        data.pl.gtcars
        .filter(pl.col("year") == 2017)
        .select(["mfr", "model", "trq", "trq_rpm", "mpg_c", "mpg_h"])
    )

    (
        GT(gtcars_pl)
        .fmt_integer(columns=[cs.starts_with("trq"), cs.starts_with("mpg")])
        .cols_merge(columns=["trq", "trq_rpm"], pattern="{0}<< ({1} rpm)>>")
        .cols_merge(columns=["mpg_c", "mpg_h"], pattern="<<{0} city<</{1} hwy>>>>")
        .cols_label(mfr="Manufacturer", model="Car Model", trq="Torque", mpg_c="MPG")
    )
    ```
    """
    # Get the columns supplied in `columns` as a list of column names
    columns_resolved = resolve_cols_c(data=self, expr=columns, excl_stub=False)

    if len(columns_resolved) < 2:
        raise ValueError("At least two columns must be specified for merging.")

    # Generate default pattern if not provided
    if pattern is None:
        pattern = " ".join(f"{{{i}}}" for i in range(len(columns_resolved)))

    # Resolve the rows supplied in the `rows` argument
    row_res = resolve_rows_i(self, rows)
    row_pos = [name_pos[1] for name_pos in row_res]

    # Determine which columns to hide
    # Default behavior: hide all columns except the first (target) column
    if hide_columns is None:
        hidden: list[str] = columns_resolved[1:]
    elif hide_columns is False:
        hidden = []
    else:
        # Resolve hide_columns expression
        hidden = resolve_cols_c(data=self, expr=hide_columns)

    # Filter hide_columns to only include those in columns_resolved
    hide_columns_filtered = [col for col in hidden if col in columns_resolved]

    # Warn if some hide_columns are not in columns_resolved
    if len(hide_columns_filtered) < len(hidden):
        warnings.warn(
            "Only columns supplied in `columns` will be hidden. "
            "Use an additional `cols_hide()` call to hide any out-of-scope columns.",
            UserWarning,
        )

    # Hide the specified columns
    result = self
    if hide_columns_filtered:
        result = cols_hide(result, columns=hide_columns_filtered)

    # Create column merge entry
    col_merge_entry = ColMergeInfo(
        vars=columns_resolved,
        rows=row_pos,
        type="merge",
        pattern=pattern,
    )

    # Add to _col_merge list
    return result._replace(_col_merge=[*result._col_merge, col_merge_entry])


def cols_merge_uncert(
    self: GTSelf,
    col_val: SelectExpr,
    col_uncert: SelectExpr,
    rows: RowSelectExpr = None,
    sep: str = " +/- ",
    autohide: bool = True,
) -> GTSelf:
    """Merge columns to a value-with-uncertainty column.

    Measurements are often reported along with their uncertainty, like a standard error or a
    margin of error, and readers expect to see the two together as `12.0 ± 0.2`. When the values and
    the uncertainties are in separate columns, `cols_merge_uncert()` puts them into a single column
    in that form, so you don't need to write a pattern for
    [`cols_merge()`](`great_tables.GT.cols_merge`) or handle its missing values yourself.

    The merged text goes into the `col_val=` column. With a single column in `col_uncert=`, each
    value is followed by the separator and its uncertainty (`"12.0 ± 0.2"`). The default `sep=` of
    `" +/- "` gives a plus-minus sign (`±`) with a space on each side, and any other text is used
    as is (so `sep=" ~ "` gives `"12.0 ~ 0.2"`). When the uncertainty isn't symmetric, give two
    columns as a list, with the lower uncertainty first: the values `12.0`, `0.2` and `0.1` then
    become `"12.0 (+0.1/−0.2)"`, and `sep=` isn't used. Formatting is kept, so use
    [`fmt_number()`](`great_tables.GT.fmt_number`) or another formatting method on the columns
    first to control their decimals.

    Missing values are handled for you: a missing uncertainty leaves just the value, and a missing
    value leaves the cell empty (see the section on missing values below). The uncertainty columns
    are hidden once merged, unless `autohide=False` is set. For a range of values or a count with a
    percentage, see [`cols_merge_range()`](`great_tables.GT.cols_merge_range`) and
    [`cols_merge_n_pct()`](`great_tables.GT.cols_merge_n_pct`). The User Guide has more on this in
    [Merging Value and
    Uncertainty](../user-guide/merging-columns.qmd#merging-value-and-uncertainty).

    Parameters
    ----------
    col_val
        The column that contains values for the base measurement. While column selection
        expressions can be used, it's recommended that a single column name be used to ensure that
        exactly one column is provided here.
    col_uncert
        The column or columns that contain uncertainty values. The most common case involves
        supplying a single column with uncertainties; these values will be combined with those in
        `col_val`. Less commonly, the lower and upper uncertainty bounds may be different. For that
        case, two columns representing the lower and upper uncertainty values away from `col_val`,
        respectively, should be provided as a list.
    rows
        In conjunction with `col_val`, we can specify which rows should participate in the merging
        process. The default is all rows. Alternatively, we can supply a row index, a list of row
        indices, a Narwhals expression such as `nw.col("x") > 0`, or (for Polars DataFrames) a
        Polars expression such as `pl.col("x") > 0`.
    sep
        The separator text that contains the uncertainty mark for a single uncertainty value. The
        default value of `" +/- "` indicates that an appropriate plus/minus mark will be used
        depending on the output context. The plus/minus symbol (±) is used in HTML output.
    autohide
        An option to automatically hide any columns specified in `col_uncert`. Any columns with
        their state changed to hidden will behave the same as before, they just won't be displayed
        in the finalized table. Defaults to `True`.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    How missing values are handled
    ------------------------------
    This method handles missing values differently from the generic `cols_merge()`:

    1. Missing values in `col_val` result in missing values for the merged column (e.g.,
       `NA` + `0.1` = `NA`)
    2. Missing values in `col_uncert` (but not `col_val`) result in base values only for the
       merged column (e.g., `12.0` + `NA` = `12.0`)
    3. Missing values in both `col_val` and `col_uncert` result in missing values for the merged
       column (e.g., `NA` + `NA` = `NA`)

    With two uncertainty columns, a missing lower or upper value leaves out that side only, so
    `5.0` with a missing lower and an upper of `0.2` gives `"5.0 (+0.2)"`.

    Examples
    --------
    Use the `exibble` dataset to create a simple, two-column table. Merge the `currency` and `num`
    columns together as a value with uncertainty.

    ```{python}
    from great_tables import GT, data
    import polars as pl

    exibble_mini = (
        data.pl.exibble
        .select("num", "currency")
        .slice(0, 7)
    )

    (
        GT(exibble_mini)
        .fmt_number(columns="num", decimals=3, use_seps=False)
        .cols_merge_uncert(col_val="currency", col_uncert="num")
        .cols_label(currency="value + uncert.")
    )
    ```

    When there are missing values in the uncertainty column, the merged result shows only the base
    value. When the base value itself is missing, the entire merged cell is empty.

    ```{python}
    df = pl.DataFrame({
        "measurement": [12.5, 8.3, 15.0, 9.7],
        "error": [0.2, None, 0.5, None],
    })

    (
        GT(df)
        .fmt_number(columns="error", decimals=2)
        .cols_merge_uncert(col_val="measurement", col_uncert="error")
        .cols_label(measurement="Measurement")
    )
    ```
    """
    # Resolve the col_val column
    col_val_resolved = resolve_cols_c(data=self, expr=col_val, excl_stub=False)
    if len(col_val_resolved) != 1:
        raise ValueError(
            f"Column `col_val` must resolve to exactly one column, got {len(col_val_resolved)}."
        )

    # Resolve the col_uncert column(s)
    col_uncert_resolved = resolve_cols_c(data=self, expr=col_uncert, excl_stub=False)
    if len(col_uncert_resolved) < 1 or len(col_uncert_resolved) > 2:
        raise ValueError(
            f"Column `col_uncert` must resolve to one or two columns, "
            f"got {len(col_uncert_resolved)}."
        )

    # Build the full column list: [col_val, col_uncert_1, (col_uncert_2)]
    columns_resolved = col_val_resolved + col_uncert_resolved

    # Resolve rows
    row_res = resolve_rows_i(self, rows)
    row_pos = [name_pos[1] for name_pos in row_res]

    # Process the separator: convert " +/- " to the ± symbol for display
    display_sep = " ± " if sep == " +/- " else sep

    # Hide the uncertainty column(s) if autohide is True
    result = self
    if autohide:
        result = cols_hide(result, columns=col_uncert_resolved)

    # Create column merge entry
    col_merge_entry = ColMergeInfo(
        vars=columns_resolved,
        rows=row_pos,
        type="merge_uncert",
        pattern="",
        sep=display_sep,
    )

    return result._replace(_col_merge=[*result._col_merge, col_merge_entry])


def cols_merge_range(
    self: GTSelf,
    col_begin: SelectExpr,
    col_end: SelectExpr,
    rows: RowSelectExpr = None,
    sep: str | None = None,
    autohide: bool = True,
    locale: str | None = None,
) -> GTSelf:
    """Merge two columns to a value range column.

    A range is often stored as two columns, like the low and high temperatures of a day or the city
    and highway fuel economy of a car, but it reads best as a single value such as `28–35`. The
    `cols_merge_range()` method merges the two columns into one, so you don't need to write a
    pattern for [`cols_merge()`](`great_tables.GT.cols_merge`) or handle its missing values
    yourself.

    The merged text goes into the `col_begin=` column, with the `col_end=` value after it and the
    range separator of the locale between them, so `28` and `35` become `"28–35"` with the en dash
    of the default `"en"` locale and `"28～35"` with `locale="ja"`. Use `sep="---"` for an em dash
    (`"28—35"`), or any other text, like `sep=" to "` (`"28 to 35"`). Formatting is kept, so format
    both columns first to control how the values look. When one side of the range is missing, the
    other value is shown on its own, without a separator; when both are missing, the cell is empty.

    The `col_end=` column is hidden once merged, unless `autohide=False` is set. For a value with
    its uncertainty or a count with a percentage, see
    [`cols_merge_uncert()`](`great_tables.GT.cols_merge_uncert`) and
    [`cols_merge_n_pct()`](`great_tables.GT.cols_merge_n_pct`). The User Guide has more on this in
    [Merging a Range](../user-guide/merging-columns.qmd#merging-a-range).

    Parameters
    ----------
    col_begin
        The column that contains values for the start of the range. While column selection
        expressions can be used, it's recommended that a single column name be used to ensure that
        exactly one column is provided here.
    col_end
        The column that contains values for the end of the range. While column selection
        expressions can be used, it's recommended that a single column name be used to ensure that
        exactly one column is provided here.
    rows
        In conjunction with `col_begin`, we can specify which rows should participate in the merging
        process. The default is all rows. Alternatively, we can supply a row index, a list of row
        indices, a Narwhals expression such as `nw.col("x") > 0`, or (for Polars DataFrames) a
        Polars expression such as `pl.col("x") > 0`.
    sep
        The separator text that indicates the values are ranged. If not provided, the separator
        of the locale's range pattern is used, which is an en dash (`"–"`) for the default `"en"`
        locale. You can use `"--"` for an en dash or `"---"` for an em dash.
    autohide
        An option to automatically hide the column specified as `col_end`. Any columns with their
        state changed to hidden will behave the same as before, they just won't be displayed in
        the finalized table. Defaults to `True`.
    locale
        An optional locale identifier that can be used for applying a separator pattern specific to
        a locale's rules (e.g., `"～"` for the `"ja"` locale). It's used only when `sep=` isn't
        provided, and if not set, the locale set in `GT(locale=...)` is used.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    How missing values are handled
    ------------------------------
    This method handles missing values differently from the generic `cols_merge()`:

    1. Missing values in `col_begin` (but not `col_end`) result in a display of only the
       `col_end` value
    2. Missing values in `col_end` (but not `col_begin`) result in a display of only the
       `col_begin` value
    3. Missing values in both `col_begin` and `col_end` result in missing values for the merged
       column

    Examples
    --------
    Use a subset of the `gtcars` dataset to create a table. Merge the `mpg_c` and `mpg_h` columns
    together as a range.

    ```{python}
    from great_tables import GT, data
    import polars as pl

    gtcars_mini = (
        data.pl.gtcars
        .select("model", "mpg_c", "mpg_h")
        .slice(0, 8)
    )

    (
        GT(gtcars_mini)
        .cols_merge_range(col_begin="mpg_c", col_end="mpg_h")
        .cols_label(mpg_c="MPG")
    )
    ```

    When there are missing values, the merged result gracefully degrades: if only one side is
    missing, the other value is shown alone (without a separator). A custom separator can be
    provided via the `sep=` argument.

    ```{python}
    df = pl.DataFrame({
        "city": ["NYC", "LA", "CHI", "HOU"],
        "temp_low": [28, 55, None, 45],
        "temp_high": [35, None, 50, 60],
    })

    (
        GT(df)
        .cols_merge_range(col_begin="temp_low", col_end="temp_high", sep=" to ")
        .cols_label(temp_low="Temp. Range (°F)")
    )
    ```
    """
    from ._formats import _get_locale_range_sep, _resolve_locale

    # Resolve the col_begin column
    col_begin_resolved = resolve_cols_c(data=self, expr=col_begin, excl_stub=False)
    if len(col_begin_resolved) != 1:
        raise ValueError(
            f"Column `col_begin` must resolve to exactly one column, got {len(col_begin_resolved)}."
        )

    # Resolve the col_end column
    col_end_resolved = resolve_cols_c(data=self, expr=col_end, excl_stub=False)
    if len(col_end_resolved) != 1:
        raise ValueError(
            f"Column `col_end` must resolve to exactly one column, got {len(col_end_resolved)}."
        )

    # Build the full column list
    columns_resolved = col_begin_resolved + col_end_resolved

    # Resolve rows
    row_res = resolve_rows_i(self, rows)
    row_pos = [name_pos[1] for name_pos in row_res]

    # Process separator; without one, the locale's range pattern gives it (as in R gt)
    if sep is None:
        display_sep = _get_locale_range_sep(locale=_resolve_locale(self, locale=locale))
    elif sep == "--":
        display_sep = "\u2013"
    elif sep == "---":
        display_sep = "\u2014"
    else:
        display_sep = sep

    # Hide the end column if autohide is True
    result = self
    if autohide:
        result = cols_hide(result, columns=col_end_resolved)

    # Create column merge entry
    col_merge_entry = ColMergeInfo(
        vars=columns_resolved,
        rows=row_pos,
        type="merge_range",
        pattern="",
        sep=display_sep,
    )

    return result._replace(_col_merge=[*result._col_merge, col_merge_entry])


def cols_merge_n_pct(
    self: GTSelf,
    col_n: SelectExpr,
    col_pct: SelectExpr,
    rows: RowSelectExpr = None,
    autohide: bool = True,
) -> GTSelf:
    """Merge two columns to combine counts and percentages.

    Summary tables often report a count together with the share of the total that it represents,
    as in `15 (37.5%)`. When the counts and the fractions are in separate columns,
    `cols_merge_n_pct()` merges them into one in that form, so you don't need to write a pattern for
    [`cols_merge()`](`great_tables.GT.cols_merge`) or handle its special cases yourself.

    The merged text goes into the `col_n=` column, with the `col_pct=` value after it in
    parentheses. This method doesn't format the percentages itself: format `col_pct=` with
    [`fmt_percent()`](`great_tables.GT.fmt_percent`) first, which turns a fraction of `0.375` into
    `"37.5%"` (without it, the result is `"15 (0.375)"`). A count of zero is shown as `"0"`, without
    a percentage, a missing percentage leaves just the count, and a missing count leaves the cell
    empty. The values themselves aren't checked, so it's up to you that they agree.

    The `col_pct=` column is hidden once merged, unless `autohide=False` is set. For a value with
    its uncertainty or a range of values, see
    [`cols_merge_uncert()`](`great_tables.GT.cols_merge_uncert`) and
    [`cols_merge_range()`](`great_tables.GT.cols_merge_range`). The User Guide has more on this in
    [Merging Count and
    Percentage](../user-guide/merging-columns.qmd#merging-count-and-percentage).

    Parameters
    ----------
    col_n
        The column that contains values for the count component. While column selection expressions
        can be used, it's recommended that a single column name be used to ensure that exactly one
        column is provided here.
    col_pct
        The column that contains values for the percentage component. While column selection
        expressions can be used, it's recommended that a single column name be used to ensure that
        exactly one column is provided here. This column should be formatted such that percentages
        are displayed (e.g., with [`fmt_percent()`](`great_tables.GT.fmt_percent`)).
    rows
        In conjunction with `col_n`, we can specify which rows should participate in the merging
        process. The default is all rows. Alternatively, we can supply a row index, a list of row
        indices, a Narwhals expression such as `nw.col("x") > 0`, or (for Polars DataFrames) a
        Polars expression such as `pl.col("x") > 0`.
    autohide
        An option to automatically hide the column specified as `col_pct`. Any columns with their
        state changed to hidden will behave the same as before, they just won't be displayed in
        the finalized table. Defaults to `True`.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    How missing values and zeros are handled
    ----------------------------------------
    This method handles missing values and zero counts in a special way:

    1. Missing values in `col_n` result in missing values for the merged column (e.g.,
       `NA` + `10.2%` = `NA`)
    2. Missing values in `col_pct` (but not `col_n`) result in base values only for the merged
       column (e.g., `13` + `NA` = `13`)
    3. Missing values in both `col_n` and `col_pct` result in missing values for the merged
       column (e.g., `NA` + `NA` = `NA`)
    4. If a zero (`0`) value is in `col_n` then the formatted output will be `"0"` (i.e., no
       percentage will be shown)

    It is the responsibility of the user to ensure that values are correct in both the `col_n` and
    `col_pct` columns (this function neither generates nor recalculates values in either).
    Formatting of each column can be done independently in separate
    [`fmt_number()`](`great_tables.GT.fmt_number`) and
    [`fmt_percent()`](`great_tables.GT.fmt_percent`) calls.

    Examples
    --------
    Create a simple table with counts and percentages, then merge them.

    ```{python}
    from great_tables import GT
    import polars as pl

    df = pl.DataFrame({
        "category": ["A", "B", "C"],
        "n": [10, 20, 30],
        "pct": [0.167, 0.333, 0.500],
    })

    (
        GT(df)
        .fmt_percent(columns="pct")
        .cols_merge_n_pct(col_n="n", col_pct="pct")
        .cols_label(n="Count (%)")
    )
    ```

    Zero values in the count column suppress the percentage display. Missing values in the
    percentage column result in just the count being shown, and missing counts produce empty cells.

    ```{python}
    df = pl.DataFrame({
        "item": ["Alpha", "Beta", "Gamma", "Delta"],
        "count": [15, 0, 8, None],
        "frac": [0.375, 0.0, None, 0.125],
    })

    (
        GT(df)
        .fmt_percent(columns="frac", decimals=1)
        .cols_merge_n_pct(col_n="count", col_pct="frac")
        .cols_label(count="N (%)")
    )
    ```
    """
    # Resolve the col_n column
    col_n_resolved = resolve_cols_c(data=self, expr=col_n, excl_stub=False)
    if len(col_n_resolved) != 1:
        raise ValueError(
            f"Column `col_n` must resolve to exactly one column, got {len(col_n_resolved)}."
        )

    # Resolve the col_pct column
    col_pct_resolved = resolve_cols_c(data=self, expr=col_pct, excl_stub=False)
    if len(col_pct_resolved) != 1:
        raise ValueError(
            f"Column `col_pct` must resolve to exactly one column, got {len(col_pct_resolved)}."
        )

    # Build the full column list
    columns_resolved = col_n_resolved + col_pct_resolved

    # Resolve rows
    row_res = resolve_rows_i(self, rows)
    row_pos = [name_pos[1] for name_pos in row_res]

    # Hide the percentage column if autohide is True
    result = self
    if autohide:
        result = cols_hide(result, columns=col_pct_resolved)

    # Create column merge entry
    col_merge_entry = ColMergeInfo(
        vars=columns_resolved,
        rows=row_pos,
        type="merge_n_pct",
        pattern="",
        sep="",
    )

    return result._replace(_col_merge=[*result._col_merge, col_merge_entry])


def cols_reorder(self: GTSelf, columns: SelectExpr) -> GTSelf:
    """Reorder all columns in a specified order.

    Moving columns one or two at a time works well for small changes, but when a table's columns
    need a whole new arrangement, a chain of moves gets hard to follow. The `cols_reorder()` method
    takes the complete column order in a single call, so the code reads like the table it
    produces.

    The `columns=` list gives every column in the order it should appear, so
    `cols_reorder(["e", "d", "c", "b", "a"])` reverses a table with columns `a` to `e`. Every
    column must appear exactly once, hidden columns included: a missing, unknown, or repeated name
    raises a `ValueError` that names the problem (like "Missing: 'c'."). The one exception is the
    stub and row group columns (set with `rowname_col=` and `groupname_col=` in `GT()`), which keep
    their place and must be left out of the list.

    Since the whole order has to be spelled out, iterable unpacking is a handy way to build the list
    for a wide table, as the last example below shows. To change the position of just a few
    columns, use [`cols_move()`](`great_tables.GT.cols_move`),
    [`cols_move_to_start()`](`great_tables.GT.cols_move_to_start`), or
    [`cols_move_to_end()`](`great_tables.GT.cols_move_to_end`). The User Guide has more on this in
    [Moving and Relabeling
    Columns](../user-guide/column-labels.qmd#moving-and-relabeling-columns).

    Parameters
    ----------
    columns
        A list of all column names in the desired display order. This can be a list of column name
        strings or a column selection expression (e.g., Narwhals or Polars selectors). All columns
        in the table, apart from any stub and row group columns, must be included exactly once.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Raises
    ------
    ValueError
        If the provided columns do not match all columns in the table (e.g., missing columns,
        extra columns, or duplicates), or if they include a stub or row group column.

    Examples
    --------
    Let's use a subset of columns from the `exibble` dataset to create a table.

    ```{python}
    from great_tables import GT
    from great_tables.data import exibble

    exibble_mini = exibble[["num", "char", "fctr", "date", "time"]]

    GT(exibble_mini)
    ```

    Now, let's reorder the columns so that `fctr` and `date` come first, followed by the remaining
    columns in a custom order:

    ```{python}
    (
        GT(exibble_mini)
        .cols_reorder(["fctr", "date", "time", "char", "num"])
    )
    ```

    For tables with many columns, you can use Python's iterable unpacking to build the column list
    programmatically. Here we use the full `exibble` dataset (9 columns) and move `fctr` to the
    front while pushing `num` and `char` to the end—without typing every column name in between:

    ```{python}
    # Unpack the first three column names and capture all remaining ones in `rest`
    # exibble.columns is: ["num", "char", "fctr", "date", "time", "datetime", "currency", "row", "group"]
    num, char, fctr, *rest = exibble.columns

    # Build the new order: fctr first, then all middle columns in their
    # original order, and finally char and num moved to the end
    (
        GT(exibble)
        .cols_reorder([fctr, *rest, char, num])
    )
    ```

    This unpacking technique is especially handy for wide tables where you want to pin a few columns
    to the start or end without manually listing every column in between. The `*rest` variable
    automatically adapts if columns are added to or removed from the dataset, making your table code
    more resilient to upstream schema changes.
    """

    if isinstance(columns, str):
        columns = [columns]

    _check_movable(self, columns)

    sel_cols = resolve_cols_c(data=self, expr=columns)

    col_vars = [col.var for col in self._boxhead]

    _validate_sel_cols(columns, sel_cols, col_vars)

    if is_list(columns):
        named = [col for col in columns if isinstance(col, str)]
        dupes = list(dict.fromkeys(col for col in named if named.count(col) > 1))
        if dupes:
            raise ValueError(
                f"Each column can appear only once in `columns=` ({', '.join(map(repr, dupes))} "
                "appeared more than once)."
            )

    # Stub and row group columns (including hidden stub columns) keep their place; every other
    # column has to be given
    fixed = [
        col.var
        for col in self._boxhead
        if col.type in (ColInfoTypeEnum.stub, ColInfoTypeEnum.row_group)
        or col.stub_level is not None
    ]
    sel_cols = [col for col in sel_cols if col not in fixed]
    movable = [var for var in col_vars if var not in fixed]

    if set(sel_cols) != set(movable):
        missing = [var for var in movable if var not in sel_cols]
        scope = " (other than stub and row group columns)" if fixed else ""
        raise ValueError(
            f"Column reordering must include all columns in the table{scope}. "
            f"Missing: {', '.join(map(repr, missing))}."
        )

    moved = iter(sel_cols)
    new_order = [var if var in fixed else next(moved) for var in col_vars]

    new_boxhead = self._boxhead.reorder(new_order)
    return self._replace(_boxhead=new_boxhead)
