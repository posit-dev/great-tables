# GT.tab_style()

Add custom style to one or more cells

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_tab_create_modify.py#L19-L174)

``` python
GT.tab_style(
    style,
    locations,
)
```

Styling a few cells differently from the rest draws the reader's eye to them: a highlighted row for the item under discussion, bold text for a total, a border above the last row. The [tab_style()](../reference/GT.tab_style.md#great_tables.GT.tab_style) method applies styles to the parts of the table you choose, from single body cells to the title or the column labels.

The `style=` argument takes one style or a list of them, made with [`style.fill()`](../reference/style.fill.md#great_tables.style.fill) (the background color), [`style.text()`](../reference/style.text.md#great_tables.style.text) (the text's color, font, size, weight, style, alignment and more), [`style.borders()`](../reference/style.borders.md#great_tables.style.borders) (cell borders), or [`style.css()`](../reference/style.css.md#great_tables.style.css) (any CSS declarations). The `locations=` argument takes one location or a list of them, from the `loc` module: body cells with [`loc.body()`](../reference/loc.body.md#great_tables.loc.body), as in `loc.body(columns="num", rows=[0, 1])`, and every other part of the table through locations like [`loc.title()`](../reference/loc.title.md#great_tables.loc.title), [`loc.column_labels()`](../reference/loc.column_labels.md#great_tables.loc.column_labels), [`loc.stub()`](../reference/loc.stub.md#great_tables.loc.stub) or [`loc.summary()`](../reference/loc.summary.md#great_tables.loc.summary). Rows can be chosen by index, by row label, or (for Polars DataFrames) with an expression like `pl.col("num") > 10`.

Styles from several calls on the same cell add up, and where two of them set the same property, the later call wins: a red fill and then a blue one give a blue cell. A style property can also get a value for each row from the data: from a column with [`from_column()`](../reference/from_column.md#great_tables.from_column), as in `style.fill(color=from_column("color"))` (the column can be hidden with [`cols_hide()`](../reference/GT.cols_hide.md#great_tables.GT.cols_hide)), from a Polars expression, or from a function that takes a Pandas DataFrame and returns a Series. Formatting and styling can be called in either order. Styles on hidden columns aren't shown, and styles apply to HTML output only: [`as_latex()`](../reference/GT.as_latex.md#great_tables.GT.as_latex) warns that they aren't supported yet and leaves them out.

To style body cells by the values they hold rather than by position, use [`tab_style_body()`](../reference/GT.tab_style_body.md#great_tables.GT.tab_style_body), and to color cells on a scale, use [`data_color()`](../reference/GT.data_color.md#great_tables.GT.data_color). Table-wide settings, like the font of the whole table or the color of every border, are set with [`tab_options()`](../reference/GT.tab_options.md#great_tables.GT.tab_options) or the `opt_*()` methods. The User Guide has more on this in [Styling the Table Body](../user-guide/styling-the-table-body.md).

## Parameters

`style: CellStyle | list[CellStyle]`  
The styles to use for the cells at the targeted `locations`: one of [style.fill()](../reference/style.fill.md#great_tables.style.fill), [style.text()](../reference/style.text.md#great_tables.style.text), [style.borders()](../reference/style.borders.md#great_tables.style.borders) and [style.css()](../reference/style.css.md#great_tables.style.css), or a list of them.

`locations: Loc | list[Loc]`  
The cell or set of cells to be associated with the style, given as a location from the `loc` module (e.g., [loc.body()](../reference/loc.body.md#great_tables.loc.body), [loc.column_labels()](../reference/loc.column_labels.md#great_tables.loc.column_labels), [loc.title()](../reference/loc.title.md#great_tables.loc.title)) or a list of them.

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Examples

Let's use a small subset of the [exibble](../reference/data.exibble.md#great_tables.data.exibble) dataset to demonstrate how to use [tab_style()](../reference/GT.tab_style.md#great_tables.GT.tab_style) to target specific cells and apply styles to them. We'll start by creating the `exibble_sm` table (a subset of the [exibble](../reference/data.exibble.md#great_tables.data.exibble) table) and then use [tab_style()](../reference/GT.tab_style.md#great_tables.GT.tab_style) to apply a light cyan background color to the cells in the `num` column for the first two rows of the table. We'll then apply a larger font size to the cells in the `fctr` column for the last four rows of the table.

``` python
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

|       | num       | fctr  |
|-------|-----------|-------|
| grp_a |           |       |
| row_1 | 0.1111    | one   |
| row_2 | 2.222     | two   |
| row_3 | 33.33     | three |
| row_4 | 444.4     | four  |
| grp_b |           |       |
| row_5 | 5550.0    | five  |
| row_6 | None      | six   |
| row_7 | 777000.0  | seven |
| row_8 | 8880000.0 | eight |

Let's use [exibble](../reference/data.exibble.md#great_tables.data.exibble) once again to create a simple, two-column output table (keeping only the `num` and `currency` columns). With the [tab_style()](../reference/GT.tab_style.md#great_tables.GT.tab_style) method (called thrice), we'll add style to the values already formatted by [`fmt_number()`](../reference/GT.fmt_number.md#great_tables.GT.fmt_number) and [`fmt_currency()`](../reference/GT.fmt_currency.md#great_tables.GT.fmt_currency). In the `style` argument of the first two [tab_style()](../reference/GT.tab_style.md#great_tables.GT.tab_style) call, we can define multiple types of styling with the [style.fill()](../reference/style.fill.md#great_tables.style.fill) and [style.text()](../reference/style.text.md#great_tables.style.text) classes (enclosing these in a list). The cells to be targeted for styling require the use of [loc.body()](../reference/loc.body.md#great_tables.loc.body), which is used here with different columns being targeted. For the final [tab_style()](../reference/GT.tab_style.md#great_tables.GT.tab_style) call, we demonstrate the use of [style.borders()](../reference/style.borders.md#great_tables.style.borders) class as the `style` argument, which is employed in conjunction with [loc.body()](../reference/loc.body.md#great_tables.loc.body) to locate the row to be styled.

``` python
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

| num         | currency    |
|-------------|-------------|
| 0.1         | \$49.95     |
| 2.2         | \$17.95     |
| 33.3        | \$1.39      |
| 444.4       | \$65,100.00 |
| 5,550.0     | \$1,325.81  |
| None        | \$13.26     |
| 777,000.0   | None        |
| 8,880,000.0 | \$0.44      |
