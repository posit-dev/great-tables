from __future__ import annotations

from typing import TYPE_CHECKING, cast

from ._gt_data import FootnoteInfo, FootnotePlacement
from ._locations import FootnoteEntry, Loc, PlacementOptions, set_style
from ._text import Text, _process_text

if TYPE_CHECKING:
    from ._types import GTSelf


def tab_footnote(
    self: GTSelf,
    footnote: str | Text,
    locations: Loc | list[Loc | None] | None = None,
    placement: PlacementOptions = "auto",
) -> GTSelf:
    """
    Add a table footnote.

    Some values need a word of explanation (an estimate, a changed definition, a unit spelled out)
    that would clutter the cell it belongs to. A footnote keeps the cell short: a small mark goes
    next to the value, and the explanation goes in the table's footer with the same mark. The
    `tab_footnote()` method adds the footnote text and places its mark on the parts of the table
    given in `locations=`.

    The locations come from the `loc` module: [`loc.title()`](`great_tables.loc.title`) and
    [`loc.subtitle()`](`great_tables.loc.subtitle`),
    [`loc.column_labels()`](`great_tables.loc.column_labels`),
    [`loc.spanner_labels()`](`great_tables.loc.spanner_labels`),
    [`loc.stubhead()`](`great_tables.loc.stubhead`),
    [`loc.row_groups()`](`great_tables.loc.row_groups`), [`loc.stub()`](`great_tables.loc.stub`),
    [`loc.body()`](`great_tables.loc.body`), and the
    summary row locations. A location can cover several cells, as in `loc.body(columns="s",
    rows=[0, 2])`, and a list of locations puts the same note on different parts of the table;
    each gets the same mark. The marks are numbers by default, and they're assigned in reading
    order (the title first, then the column labels, then the body from top to bottom and left to
    right), so the order of the `tab_footnote()` calls doesn't matter. The same footnote text given
    twice reuses its mark and is listed once, and a cell with two notes shows both marks (`1,2`).
    Without `locations=`, the note goes in the footer with no mark, before the marked notes.

    The `placement=` argument chooses the side of the text the mark goes on. With `"auto"` (the
    default), a mark goes to the left of a value that looks like a number (so the numbers in a
    column stay aligned) and to the right of anything else, while `"left"` and `"right"` set the
    side directly. The footnote text can use [`md()`](`great_tables.md`) or
    [`html()`](`great_tables.html`). The mark needs a specific title, label or cell to go on, so
    `loc.header()`, `loc.column_header()` and the footer locations don't place one. LaTeX output
    doesn't support footnotes yet, so [`as_latex()`](`great_tables.GT.as_latex`) raises a
    `NotImplementedError` for a table that has them.

    The marks can be changed to letters or symbols with
    [`opt_footnote_marks()`](`great_tables.GT.opt_footnote_marks`), their look with
    [`opt_footnote_spec()`](`great_tables.GT.opt_footnote_spec`), and the place of the unmarked
    notes with [`opt_footnote_order()`](`great_tables.GT.opt_footnote_order`). For a note about the
    whole table, like the source of the data, use
    [`tab_source_note()`](`great_tables.GT.tab_source_note`), and to remove the footnotes, use
    [`rm_footnotes()`](`great_tables.GT.rm_footnotes`). The User Guide has more on this in
    [Footnotes](../user-guide/footnotes.qmd).

    Parameters
    ----------
    footnote
        The text to be used in the footnote. We can optionally use [`md()`](`great_tables.md`) or
        [`html()`](`great_tables.html`) to style the text as Markdown or to retain HTML elements in
        the footnote text.
    locations
        The cell or set of cells to be associated with the footnote, given as a location from the
        `loc` module (e.g., `loc.title()`, `loc.column_labels()`, `loc.body()`) or a list of them,
        to link the footnote text to several parts of the table. With `None` (the default), the
        footnote is added to the footer without a mark.
    placement
        Where to affix footnote marks to the table content. Two options for this are `"left"` or
        `"right"`, where the placement is either to the absolute left or right of the cell content.
        By default, however, this option is set to `"auto"`, which places the mark to the left of
        a value that looks like a number and to the right of anything else.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Examples
    --------
    This example table will be based on the `towny` dataset. We have a header part, with a title and
    a subtitle. We can choose which of these could be associated with a footnote and in this case it
    is the `"subtitle"`. This table has a stub with row labels and some of those labels are
    associated with a footnote. So long as row labels are unique, they can be easily used as row
    identifiers in `loc.stub()`. The third footnote is placed on the `"Density"` column label. Here,
    changing the order of the `tab_footnote()` calls has no effect on the final table rendering.

    ```{python}
    import polars as pl
    from great_tables import GT, data, loc, md
    from great_tables.data import towny

    towny_mini = (
        data.pl.towny
        .filter(pl.col("csd_type") == "city")
        .select(["name", "density_2021", "population_2021"])
        .top_k(10, by="population_2021")
        .sort("population_2021", descending=True)
    )

    (
        GT(towny_mini, rowname_col="name")
        .tab_header(
            title=md("The 10 Largest Municipalities in `towny`"),
            subtitle="Population values taken from the 2021 census."
        )
        .fmt_integer()
        .cols_label(
            density_2021="Density",
            population_2021="Population"
        )
        .tab_footnote(
            footnote="Part of the Greater Toronto Area.",
            locations=loc.stub(rows=[
                "Toronto", "Mississauga", "Brampton", "Markham", "Vaughan"
            ])
        )
        .tab_footnote(
            footnote=md("Density is in terms of persons per {{km^2}}."),
            locations=loc.column_labels(columns="density_2021")
        )
        .tab_footnote(
            footnote="Census results made public on February 9, 2022.",
            locations=loc.subtitle()
        )
        .tab_source_note(
            source_note=md("Data taken from the `towny` dataset.")
        )
        .opt_footnote_marks(marks="letters")
    )
    ```
    """

    # Store footnote as-is to preserve Text objects for later processing
    footnote_str = footnote

    # Handle None locations (footnote without mark)
    if locations is None:
        # For None location, directly add to footnotes
        place = FootnotePlacement[placement]
        processed_footnote = _process_text(footnote_str)
        info = FootnoteInfo(locname=None, footnotes=[processed_footnote], placement=place)
        return self._replace(_footnotes=[*self._footnotes, info])

    # Ensure locations is a list
    if not isinstance(locations, list):
        locations = [locations]

    # Apply footnote to each location
    result = self
    for loc in locations:
        if loc is None:
            # Handle None in the list
            place = FootnotePlacement[placement]
            processed_footnote = _process_text(footnote_str)
            info = FootnoteInfo(locname=None, footnotes=[processed_footnote], placement=place)
            result = result._replace(_footnotes=[*result._footnotes, info])
        else:
            # Use the new consolidated approach - FootnoteEntry will handle Text conversion internally
            footnote_entry = FootnoteEntry(footnote=footnote_str, placement=placement)
            # (`set_style()` returns a copy of the table it gets, of the same class)
            result = cast("GTSelf", set_style(loc, result, [footnote_entry]))

    return result
