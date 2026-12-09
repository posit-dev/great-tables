# GT.tab\_footnote()

Add a table footnote.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_footnotes.py#L13-L168)

```python
GT.tab_footnote(
    footnote,
    locations=None,
    placement="auto",
)
```

Some values need a word of explanation (an estimate, a changed definition, a unit spelled out)
that would clutter the cell it belongs to. A footnote keeps the cell short: a small mark goes
next to the value, and the explanation goes in the table's footer with the same mark. The
[tab\_footnote()](GT.tab_footnote.md#great_tables.GT.tab_footnote) method adds the footnote text and places its mark on the parts of the table
given in `locations=`.

The locations come from the `loc` module: [`loc.title()`](loc.title.md#great_tables.loc.title) and
[`loc.subtitle()`](loc.subtitle.md#great_tables.loc.subtitle),
[`loc.column_labels()`](loc.column_labels.md#great_tables.loc.column_labels),
[`loc.spanner_labels()`](loc.spanner_labels.md#great_tables.loc.spanner_labels),
[`loc.stubhead()`](loc.stubhead.md#great_tables.loc.stubhead),
[`loc.row_groups()`](loc.row_groups.md#great_tables.loc.row_groups), [`loc.stub()`](loc.stub.md#great_tables.loc.stub),
[`loc.body()`](loc.body.md#great_tables.loc.body), and the
summary row locations. A location can cover several cells, as in `loc.body(columns="s", rows=[0, 2])`, and a list of locations puts the same note on different parts of the table;
each gets the same mark. The marks are numbers by default, and they're assigned in reading
order (the title first, then the column labels, then the body from top to bottom and left to
right), so the order of the [tab\_footnote()](GT.tab_footnote.md#great_tables.GT.tab_footnote) calls doesn't matter. The same footnote text given
twice reuses its mark and is listed once, and a cell with two notes shows both marks (`1,2`).
Without `locations=`, the note goes in the footer with no mark, before the marked notes.

The `placement=` argument chooses the side of the text the mark goes on. With `"auto"` (the
default), a mark goes to the left of a value that looks like a number (so the numbers in a
column stay aligned) and to the right of anything else, while `"left"` and `"right"` set the
side directly. The footnote text can use [`md()`](md.md#great_tables.md) or
[`html()`](html.md#great_tables.md). The mark needs a specific title, label or cell to go on, so
[loc.header()](loc.header.md#great_tables.loc.header), [loc.column\_header()](loc.column_header.md#great_tables.loc.column_header) and the footer locations don't place one. LaTeX output
doesn't support footnotes yet, so [`as_latex()`](GT.as_latex.md#great_tables.GT.as_latex) raises a
`NotImplementedError` for a table that has them.

The marks can be changed to letters or symbols with
[`opt_footnote_marks()`](GT.opt_footnote_marks.md#great_tables.GT.opt_footnote_marks), their look with
[`opt_footnote_spec()`](GT.opt_footnote_spec.md#great_tables.GT.opt_footnote_spec), and the place of the unmarked
notes with [`opt_footnote_order()`](GT.opt_footnote_order.md#great_tables.GT.opt_footnote_order). For a note about the
whole table, like the source of the data, use
[`tab_source_note()`](GT.tab_source_note.md#great_tables.GT.tab_source_note), and to remove the footnotes, use
[`rm_footnotes()`](GT.rm_footnotes.md#great_tables.GT.rm_footnotes). The User Guide has more on this in
[Footnotes](../user-guide/footnotes.md).

## Parameters

::: {.definition-list}

* `footnote: str | Text`
  - The text to be used in the footnote. We can optionally use [`md()`](md.md#great_tables.md) or
    [`html()`](html.md#great_tables.md) to style the text as Markdown or to retain HTML elements in
    the footnote text.
* `locations: Loc | list[Loc | None] | None = None`
  - The cell or set of cells to be associated with the footnote, given as a location from the
    `loc` module (e.g., [loc.title()](loc.title.md#great_tables.loc.title), [loc.column\_labels()](loc.column_labels.md#great_tables.loc.column_labels), [loc.body()](loc.body.md#great_tables.loc.body)) or a list of them,
    to link the footnote text to several parts of the table. With `None` (the default), the
    footnote is added to the footer without a mark.
* `placement: PlacementOptions = "auto"`
  - Where to affix footnote marks to the table content. Two options for this are `"left"` or
    `"right"`, where the placement is either to the absolute left or right of the cell content.
    By default, however, this option is set to `"auto"`, which places the mark to the left of
    a value that looks like a number and to the right of anything else.

:::

## Returns

::: {.definition-list}

* `GT`
  - The GT object is returned. This is the same object that the method is called on so that we
    can facilitate method chaining.

:::

## Examples

This example table will be based on the [towny](data.towny.md#great_tables.data.towny) dataset. We have a header part, with a title and
a subtitle. We can choose which of these could be associated with a footnote and in this case it
is the `"subtitle"`. This table has a stub with row labels and some of those labels are
associated with a footnote. So long as row labels are unique, they can be easily used as row
identifiers in [loc.stub()](loc.stub.md#great_tables.loc.stub). The third footnote is placed on the `"Density"` column label. Here,
changing the order of the [tab\_footnote()](GT.tab_footnote.md#great_tables.GT.tab_footnote) calls has no effect on the final table rendering.

```{.python .cell-code}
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

*\[Rich HTML output --- view on the documentation site\]*
