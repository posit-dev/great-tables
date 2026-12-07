# GTI.i_display()

Set how the table's rows look, and whether its parts are named.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/gti.py#L775-L874)

``` python
GTI.i_display(
    *,
    highlight=True,
    compact=False,
    wrap="auto",
    monospace=False,
    parts=False,
)
```

The defaults suit a table that's read: rows with the table's own padding and font, text wrapped to as many lines as the data needs (and, in a table with pages, every page as tall as the others), and the row under the pointer highlighted, which keeps the reader's place across a wide table. A table for looking through data fits more of it in view with compact rows, each one line high, in a monospaced font, as [`GTI(preset="explorer")`](../reference/GTI.md#great_tables.GTI) has them.

With `parts=True`, the table is for a page that shows readers what a [GTI](../reference/GTI.md#great_tables.GTI) table's parts are, as a tutorial or a docs page does. Like the other `i_` methods (but for the `i_cols_` ones), a call sets all of these, so those not given go back to their defaults: `i_display(compact=True)` also puts back the highlight, if an earlier call took it away.

The [*How the Rows Look*](../user-guide/gti-tables.md#how-the-rows-look) section of the **User Guide** has more examples, and [*The Parts of a `GTI` Table*](../user-guide/gti-tables.md#the-parts-of-a-gti-table) names the parts.

## Parameters

`highlight: bool = True`  
Whether the row under the pointer (or the row tapped, on a touch screen) is highlighted.

`compact: bool = False`  
Whether the rows are compact, with half of their usual padding above and below (where it hasn't been set, as with `tab_options(data_row_padding=)`).

`wrap: bool | int | Literal["auto"] = "auto"`  
How the text in cells wraps. With `"auto"` (the default), in a table with pages, every data row is as many lines tall as the data needs (up to 4): the fewest that leave no more than one row in 20 with text cut short, at the end of its last line (with an ellipsis). Every page is then as tall as the others, so the table doesn't change height as readers page through it. The lines are chosen again as the table's width changes; a table without pages wraps its text freely. With a number of lines (such as `2`), every data row is that many lines tall, with or without pages. With `True`, text wraps freely and rows are as tall as their text. With `False`, the text is on one line, cut short if it doesn't fit, and a column of text is then only as wide as all but the longest tenth of its cells' text needs (and its label), and no wider than 20 times the font size. Wherever text is cut short, a tooltip shows it (its first 150 characters) as the pointer rests on the cell, or as it's tapped. Only text is cut: a cell with an image or a plot keeps its height.

`monospace: bool = False`  
Whether the column labels and the cells are in a monospaced font, for a table that's a look at data more than a presentation of it (as in `GTI(preset="explorer")`). The title, the notes and the controls keep the table's font.

`parts: bool = False`  
Whether the parts GTI adds to the table (its status line, column controls, row numbers, control bar, and so on) are outlined and named over it, from the start and for good, for a page that shows readers what they are, as a docs page does. The table works as ever under the names, which follow its parts as they move. Without it, readers can name the parts themselves, with `?` or the button in the table's info panel.

## Returns

`GTI`  
The GTI object is returned.

## Examples

Here's a compact table, without highlighting.

``` python
from great_tables import GTI, exibble

GTI(exibble[["num", "char", "fctr"]]).i_display(highlight=False, compact=True)
```

| num       | char       | fctr  |
|-----------|------------|-------|
| 0.1111    | apricot    | one   |
| 2.222     | banana     | two   |
| 33.33     | coconut    | three |
| 444.4     | durian     | four  |
| 5550.0    | None       | five  |
| None      | fig        | six   |
| 777000.0  | grapefruit | seven |
| 8880000.0 | honeydew   | eight |

And one for looking through data: compact, on one line to a row, and monospaced.

``` python
GTI(exibble[["num", "char", "fctr"]]).i_display(compact=True, wrap=False, monospace=True)
```

| num       | char       | fctr  |
|-----------|------------|-------|
| 0.1111    | apricot    | one   |
| 2.222     | banana     | two   |
| 33.33     | coconut    | three |
| 444.4     | durian     | four  |
| 5550.0    | None       | five  |
| None      | fig        | six   |
| 777000.0  | grapefruit | seven |
| 8880000.0 | honeydew   | eight |

And one with its parts named, as on a page that shows them: its status line and row numbers (from [i_inspect()](../reference/GTI.i_inspect.md#great_tables.GTI.i_inspect)), its column controls, and its control bar.

``` python
(
    GTI(exibble[["num", "char", "fctr"]])
    .i_inspect()
    .i_pagination(page_size=4)
    .i_display(parts=True)
)
```

| num       | char       | fctr  |
|-----------|------------|-------|
| 0.1111    | apricot    | one   |
| 2.222     | banana     | two   |
| 33.33     | coconut    | three |
| 444.4     | durian     | four  |
| 5550.0    | None       | five  |
| None      | fig        | six   |
| 777000.0  | grapefruit | seven |
| 8880000.0 | honeydew   | eight |
