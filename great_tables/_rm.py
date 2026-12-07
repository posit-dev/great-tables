from __future__ import annotations

from typing import TYPE_CHECKING

from ._gt_data import Heading, Spanners
from ._spanners import _resolve_spanner_ids

if TYPE_CHECKING:
    from ._types import GTSelf


def rm_header(self: GTSelf) -> GTSelf:
    """
    Remove the table header.

    A table often comes from code you don't control (a function that builds a standard table, or
    a template shared by a team), and its header may not suit the place you're putting it: a
    report page might have its own heading, or the title might belong in a caption. The
    `rm_header()` method removes the header, the part above the column labels that holds the
    title and the subtitle.

    Both the title and the subtitle are removed, and a table without a header is left unchanged.
    Footnotes placed on the title or subtitle are no longer shown, since their marks have nowhere
    to go. Styles set on the header with [`tab_style()`](`great_tables.GT.tab_style`) are kept,
    so they apply to a header added later with [`tab_header()`](`great_tables.GT.tab_header`),
    which also replaces an existing header directly.

    The other parts of a table can be removed in the same way, with
    [`rm_stubhead()`](`great_tables.GT.rm_stubhead`),
    [`rm_spanners()`](`great_tables.GT.rm_spanners`),
    [`rm_footnotes()`](`great_tables.GT.rm_footnotes`) and
    [`rm_source_notes()`](`great_tables.GT.rm_source_notes`).

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Examples
    --------
    Let's use a subset of the `gtcars` dataset to create a table with a header. We can then remove
    that header with the `rm_header()` method.

    ```{python}
    from great_tables import GT, md
    from great_tables.data import gtcars

    gtcars_mini = gtcars[["mfr", "model", "msrp"]].head(5)

    (
        GT(gtcars_mini)
        .tab_header(title=md("Data listing from **gtcars**"), subtitle="Just five cars")
        .rm_header()
    )
    ```

    See Also
    --------
    [`tab_header()`](`great_tables.GT.tab_header`) : Add a header to a table.
    """

    return self._replace(_heading=Heading())


def rm_stubhead(self: GTSelf) -> GTSelf:
    """
    Remove the stubhead label.

    The stubhead label sits above the stub, naming the row labels below it. When a table comes
    with one you don't want (say, because the row labels speak for themselves, or because the
    column labels already say what they are), the `rm_stubhead()` method removes it.

    The stubhead cell stays in the table, empty, since the stub is still there; a table without
    a stubhead label is left unchanged. With a hierarchical stub, every stub column's label is
    removed. To change the label instead, call
    [`tab_stubhead()`](`great_tables.GT.tab_stubhead`) again, which replaces it. The other parts
    of a table can be removed with [`rm_header()`](`great_tables.GT.rm_header`),
    [`rm_spanners()`](`great_tables.GT.rm_spanners`),
    [`rm_footnotes()`](`great_tables.GT.rm_footnotes`) and
    [`rm_source_notes()`](`great_tables.GT.rm_source_notes`).

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Examples
    --------
    Using a subset of the `gtcars` dataset, we create a table with a stub and a stubhead label. The
    label is then removed with the `rm_stubhead()` method.

    ```{python}
    from great_tables import GT
    from great_tables.data import gtcars

    gtcars_mini = gtcars[["model", "mfr", "msrp"]].head(5)

    (
        GT(gtcars_mini, rowname_col="model")
        .tab_stubhead(label="car")
        .rm_stubhead()
    )
    ```

    See Also
    --------
    [`tab_stubhead()`](`great_tables.GT.tab_stubhead`) : Add a stubhead label to a table.
    """

    return self._replace(_stubhead=None)


def rm_source_notes(self: GTSelf, source_notes: int | list[int] | None = None) -> GTSelf:
    """
    Remove table source notes.

    Source notes, added to the table's footer with
    [`tab_source_note()`](`great_tables.GT.tab_source_note`), sometimes need to go: a table built
    by shared code may cite a source that doesn't apply to your data, or carry a note meant for a
    different audience. The `rm_source_notes()` method removes all of the source notes at once or,
    with the `source_notes=` argument, only some of them.

    The notes are numbered from `0` in the order they were added, so with two notes,
    `rm_source_notes(0)` keeps only the second. An index that doesn't match a note (including a
    negative one) raises a `ValueError`, and an empty list removes nothing. Since the notes are
    shown in the order they were added, a note can't be replaced in place: remove the notes and
    add them back in the order you want.

    The other parts of a table can be removed with [`rm_header()`](`great_tables.GT.rm_header`),
    [`rm_stubhead()`](`great_tables.GT.rm_stubhead`),
    [`rm_spanners()`](`great_tables.GT.rm_spanners`) and
    [`rm_footnotes()`](`great_tables.GT.rm_footnotes`).

    Parameters
    ----------
    source_notes
        The source notes to remove. Supplied as a single index or a list of indices (`0`-based, in
        the order the source notes were added). If `None` (the default), then all source notes will
        be removed.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Examples
    --------
    Using a subset of the `gtcars` dataset, let's create a table with two source notes. We then
    remove the first of the two with the `source_notes=` argument.

    ```{python}
    from great_tables import GT
    from great_tables.data import gtcars

    gtcars_mini = gtcars[["mfr", "model", "msrp"]].head(5)

    (
        GT(gtcars_mini)
        .tab_source_note(source_note="From edmunds.com")
        .tab_source_note(source_note="Prices in USD.")
        .rm_source_notes(source_notes=0)
    )
    ```

    See Also
    --------
    [`tab_source_note()`](`great_tables.GT.tab_source_note`) : Add a source note to a table.
    """

    idx_to_remove = _resolve_footer_idx(source_notes, len(self._source_notes), "source_notes")

    new_source_notes = [
        note for ii, note in enumerate(self._source_notes) if ii not in idx_to_remove
    ]

    return self._replace(_source_notes=new_source_notes)


def rm_footnotes(self: GTSelf, footnotes: int | list[int] | None = None) -> GTSelf:
    """
    Remove table footnotes.

    Footnotes, added with [`tab_footnote()`](`great_tables.GT.tab_footnote`), explain particular
    values in a table, and a table reused for a new purpose may carry explanations that no longer
    apply. The `rm_footnotes()` method removes all of the footnotes at once (both the marks in the
    table and the notes in the footer) or, with the `footnotes=` argument, only some of them.

    The footnotes are numbered from `0` in the order they were added, and each place a footnote
    was put counts on its own: a `tab_footnote()` call with `loc.body(columns="a", rows=[0, 1])`,
    or with a list of two locations, adds two footnotes, and removing one of them leaves the note
    and its mark on the other. Footnotes without a mark count too. An index that doesn't match a
    footnote (including a negative one) raises a `ValueError`. Once footnotes are removed, the
    marks of the ones that remain are renumbered in reading order.

    The other parts of a table can be removed with [`rm_header()`](`great_tables.GT.rm_header`),
    [`rm_stubhead()`](`great_tables.GT.rm_stubhead`),
    [`rm_spanners()`](`great_tables.GT.rm_spanners`) and
    [`rm_source_notes()`](`great_tables.GT.rm_source_notes`).

    Parameters
    ----------
    footnotes
        The footnotes to remove. Supplied as a single index or a list of indices (`0`-based, in the
        order the footnotes were added, with one footnote for each place a footnote was put). If
        `None` (the default), then all footnotes will be removed.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Examples
    --------
    Using a subset of the `gtcars` dataset, let's create a table with two footnotes. We then remove
    all footnotes by calling `rm_footnotes()` without any arguments.

    ```{python}
    from great_tables import GT
    from great_tables.loc import body
    from great_tables.data import gtcars

    gtcars_mini = gtcars[["mfr", "model", "msrp"]].head(5)

    (
        GT(gtcars_mini)
        .tab_footnote(footnote="Manufacturer.", locations=body(columns="mfr", rows=[0]))
        .tab_footnote(footnote="Price.", locations=body(columns="msrp", rows=[0]))
        .rm_footnotes()
    )
    ```

    See Also
    --------
    [`tab_footnote()`](`great_tables.GT.tab_footnote`) : Add a footnote to a table.
    """

    idx_to_remove = _resolve_footer_idx(footnotes, len(self._footnotes), "footnotes")

    new_footnotes = [note for ii, note in enumerate(self._footnotes) if ii not in idx_to_remove]

    return self._replace(_footnotes=new_footnotes)


def rm_spanners(
    self: GTSelf,
    spanners: str | list[str] | None = None,
    levels: int | list[int] | None = None,
) -> GTSelf:
    """
    Remove column spanners.

    Spanners group columns under shared labels, and a table built by other code may group them in
    a way that doesn't fit your use: a spanner might repeat what the title says, or one level of
    a hierarchy might be more detail than a reader needs. The `rm_spanners()` method removes
    spanners, made with [`tab_spanner()`](`great_tables.GT.tab_spanner`) or
    [`tab_spanner_delim()`](`great_tables.GT.tab_spanner_delim`), and leaves the columns
    themselves in place.

    With no arguments, every spanner is removed. The `spanners=` argument picks spanners by their
    IDs (a spanner's ID is its label unless `id=` was given), and `levels=` picks every spanner on
    the given levels, counting from `0` for the level closest to the column labels. With both,
    only spanners matching both are removed. An ID or a level that isn't in the table raises a
    `ValueError`, while a table without spanners is left unchanged. Only the levels still in use
    are drawn, so removing the only level-`0` spanner leaves no empty row: the spanner above it
    then sits right over the column labels.

    To relabel spanners instead, use
    [`tab_spanner_label_with()`](`great_tables.GT.tab_spanner_label_with`). The other parts of a
    table can be removed with [`rm_header()`](`great_tables.GT.rm_header`),
    [`rm_stubhead()`](`great_tables.GT.rm_stubhead`),
    [`rm_footnotes()`](`great_tables.GT.rm_footnotes`) and
    [`rm_source_notes()`](`great_tables.GT.rm_source_notes`).

    Parameters
    ----------
    spanners
        The spanners to remove. Supplied as a single spanner ID or a list of spanner ID values. If
        `None` (the default), then all spanners will be considered for removal (subject to any
        constraint imposed by `levels=`).
    levels
        The spanner levels to remove, supplied as a single level or a list of levels. Spanners are
        placed on levels starting from `0` (the level closest to the column labels). If `None` (the
        default), then no levels-based constraint is applied. When supplied, only spanners residing
        on the specified levels (and also matching `spanners=`) are removed.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Examples
    --------
    Using a subset of the `gtcars` dataset, let's create a table with two spanners. We then remove
    the spanner with the ID `"performance"` while leaving the other spanner in place.

    ```{python}
    from great_tables import GT
    from great_tables.data import gtcars

    gtcars_mini = gtcars[["mfr", "model", "hp", "trq", "mpg_c"]].head(5)

    (
        GT(gtcars_mini)
        .tab_spanner(label="performance", columns=["hp", "trq"])
        .tab_spanner(label="economy", columns=["mpg_c"])
        .rm_spanners(spanners="performance")
    )
    ```

    See Also
    --------
    [`tab_spanner()`](`great_tables.GT.tab_spanner`) : Add a spanner to a table.
    """

    crnt_spanners = self._spanners

    if not len(crnt_spanners):
        return self

    ids_to_remove = _resolve_spanner_ids(crnt_spanners, spanners=spanners, levels=levels)

    new_spanners = Spanners(
        [span for span in crnt_spanners if span.spanner_id not in ids_to_remove]
    )

    return self._replace(_spanners=new_spanners)


def _resolve_footer_idx(selection: int | list[int] | None, n: int, arg_name: str) -> set[int]:
    """Resolve a footer selection to a set of valid `0`-based indices to remove."""

    if selection is None:
        return set(range(n))

    idx = [selection] if isinstance(selection, int) else list(selection)

    out_of_range = [i for i in idx if not (0 <= i < n)]
    if out_of_range:
        raise ValueError(
            f"These `{arg_name}=` indices are out of range (table has {n}): {out_of_range}."
        )

    return set(idx)
