# GT.tab_style_body()

Apply styles to body cells based on their data values.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_tab_create_modify.py#L177-L453)

``` python
GT.tab_style_body(
    style,
    columns=None,
    rows=None,
    values=None,
    pattern=None,
    fn=None,
    targets="cell",
    extents="body",
)
```

Sometimes the cells worth highlighting are defined by what they hold, not where they are: every zero, every value over a threshold, every name containing a word. Finding their positions to give to [`tab_style()`](../reference/GT.tab_style.md#great_tables.GT.tab_style) is tedious, and the positions change when the data does. The [tab_style_body()](../reference/GT.tab_style_body.md#great_tables.GT.tab_style_body) method finds the matching body cells itself and styles them.

There are three ways to match a cell. With `values=`, a cell matches if its value equals one of those given (`values=[0]`, or `values=[None]` for missing cells). With `pattern=`, it matches if the regular expression is found in the value converted to a string. With `fn=`, it matches if the function returns `True` for its value, and a function that raises an error (like `lambda x: x > 10` on a text cell) counts as no match. Only one is used, in the order `fn=`, then `pattern=`, then `values=`, and giving none of them raises a `ValueError`. Matching uses the values in the data, not the formatted text: after `fmt_currency()`, the pattern `"^20$"` matches the cell shown as `$20.00`, while `"[$]"` matches nothing. The `columns=` and `rows=` arguments limit the cells that are checked; by default, every body column and row is.

The `targets=` argument widens the styling from each matched cell: `"row"` styles its whole row and `"column"` its whole column, within the columns and rows that were checked, and a list like `["cell", "row"]` combines them. With `extents=["body", "stub"]`, the row label of each styled row is styled too, and `extents="stub"` styles only the row labels. Stub columns are checked only when `columns=` names them, and their matches are styled through the `"stub"` extent. When nothing matches, the table is returned unchanged. To style cells by position instead, use [`tab_style()`](../reference/GT.tab_style.md#great_tables.GT.tab_style), and to color cells on a scale, use [`data_color()`](../reference/GT.data_color.md#great_tables.GT.data_color). The User Guide has more on this in [Value-Driven Styling](../user-guide/styling-the-table-body.md#value-driven-styling-with-tab_style_body).

## Parameters

`style: CellStyle | list[CellStyle]`  
The styles to apply to matched cells. Use the [style.text()](../reference/style.text.md#great_tables.style.text), [style.fill()](../reference/style.fill.md#great_tables.style.fill), [style.borders()](../reference/style.borders.md#great_tables.style.borders), and [style.css()](../reference/style.css.md#great_tables.style.css) classes to define styles.

`columns: SelectExpr = None`  
The columns to consider for matching. Can be a single column name, a list of column names, or a column selection expression. By default, all columns in the body are considered.

`rows: RowSelectExpr = None`  
The rows to consider for matching. Can be a single row index or name, a list of row indices or names, or a row selection expression. By default, all rows are considered.

`values: list[Any] | None = None`  
A list of specific values to match against. A body cell whose value equals any element in this list will be styled. Include `None` in the list to match missing cells. Ignored when `pattern` or `fn` is supplied.

`pattern: str | None = None`  
A regex pattern string. Body cells whose *string representation* matches this pattern will be styled. Missing cells are never matched. Takes precedence over `values`; ignored when `fn` is supplied.

`fn: Callable[[Any], bool] | None = None`  
A function that receives a cell's value and returns `True` (style the cell) or `False` (skip). A missing value arrives as `None` (`NaN`, `NaT`, and `pd.NA` are converted). This is the most flexible matching option and takes the highest precedence.

`targets: Literal["cell", "row", "column"] | list[Literal["cell", "row", "column"]] = "cell"`  
How to expand matched cells. `"cell"` (the default) styles only matched cells; `"row"` styles the entire row of each match; `"column"` styles the entire column. A list can combine these (e.g., `["cell", "row"]`).

`extents: Literal["body", "stub"] | list[Literal["body", "stub"]] = "body"`  
Where styling is applied. `"body"` (the default) styles only body cells; `"stub"` also projects the styling into the stub (row labels). A list can combine these (e.g., `["body", "stub"]`).

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Examples

Use [tab_style_body()](../reference/GT.tab_style_body.md#great_tables.GT.tab_style_body) to highlight specific values in a table. Here we color the background of cells that contain the values `49.95` or `33.33`.

``` python
from great_tables import GT, style, exibble

(
    GT(exibble, rowname_col="row", groupname_col="group")
    .tab_style_body(
        style=style.fill(color="orange"),
        values=[49.95, 33.33],
    )
)
```

|       | num       | char       | fctr  | date       | time  | datetime         | currency |
|-------|-----------|------------|-------|------------|-------|------------------|----------|
| grp_a |           |            |       |            |       |                  |          |
| row_1 | 0.1111    | apricot    | one   | 2015-01-15 | 13:35 | 2018-01-01 02:22 | 49.95    |
| row_2 | 2.222     | banana     | two   | 2015-02-15 | 14:40 | 2018-02-02 14:33 | 17.95    |
| row_3 | 33.33     | coconut    | three | 2015-03-15 | 15:45 | 2018-03-03 03:44 | 1.39     |
| row_4 | 444.4     | durian     | four  | 2015-04-15 | 16:50 | 2018-04-04 15:55 | 65100.0  |
| grp_b |           |            |       |            |       |                  |          |
| row_5 | 5550.0    | None       | five  | 2015-05-15 | 17:55 | 2018-05-05 04:00 | 1325.81  |
| row_6 | None      | fig        | six   | 2015-06-15 | None  | 2018-06-06 16:11 | 13.255   |
| row_7 | 777000.0  | grapefruit | seven | None       | 19:10 | 2018-07-07 05:22 | None     |
| row_8 | 8880000.0 | honeydew   | eight | 2015-08-15 | 20:20 | None             | 0.44     |

Apply multiple styles to matched cells using a list of style objects.

``` python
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

|       | num       | char       | fctr  | date       | time  | datetime         | currency |
|-------|-----------|------------|-------|------------|-------|------------------|----------|
| grp_a |           |            |       |            |       |                  |          |
| row_1 | 0.1111    | apricot    | one   | 2015-01-15 | 13:35 | 2018-01-01 02:22 | 49.95    |
| row_2 | 2.222     | banana     | two   | 2015-02-15 | 14:40 | 2018-02-02 14:33 | 17.95    |
| row_3 | 33.33     | coconut    | three | 2015-03-15 | 15:45 | 2018-03-03 03:44 | 1.39     |
| row_4 | 444.4     | durian     | four  | 2015-04-15 | 16:50 | 2018-04-04 15:55 | 65100.0  |
| grp_b |           |            |       |            |       |                  |          |
| row_5 | 5550.0    | None       | five  | 2015-05-15 | 17:55 | 2018-05-05 04:00 | 1325.81  |
| row_6 | None      | fig        | six   | 2015-06-15 | None  | 2018-06-06 16:11 | 13.255   |
| row_7 | 777000.0  | grapefruit | seven | None       | 19:10 | 2018-07-07 05:22 | None     |
| row_8 | 8880000.0 | honeydew   | eight | 2015-08-15 | 20:20 | None             | 0.44     |

A predicate function (`fn=`) provides the most flexible matching. Below we style all numeric cells with a value between 0 and 50.

``` python
from great_tables import GT, style, exibble

(
    GT(exibble, rowname_col="row", groupname_col="group")
    .tab_style_body(
        style=style.fill(color="pink"),
        fn=lambda x: isinstance(x, (int, float)) and 0 <= x < 50,
    )
)
```

|       | num       | char       | fctr  | date       | time  | datetime         | currency |
|-------|-----------|------------|-------|------------|-------|------------------|----------|
| grp_a |           |            |       |            |       |                  |          |
| row_1 | 0.1111    | apricot    | one   | 2015-01-15 | 13:35 | 2018-01-01 02:22 | 49.95    |
| row_2 | 2.222     | banana     | two   | 2015-02-15 | 14:40 | 2018-02-02 14:33 | 17.95    |
| row_3 | 33.33     | coconut    | three | 2015-03-15 | 15:45 | 2018-03-03 03:44 | 1.39     |
| row_4 | 444.4     | durian     | four  | 2015-04-15 | 16:50 | 2018-04-04 15:55 | 65100.0  |
| grp_b |           |            |       |            |       |                  |          |
| row_5 | 5550.0    | None       | five  | 2015-05-15 | 17:55 | 2018-05-05 04:00 | 1325.81  |
| row_6 | None      | fig        | six   | 2015-06-15 | None  | 2018-06-06 16:11 | 13.255   |
| row_7 | 777000.0  | grapefruit | seven | None       | 19:10 | 2018-07-07 05:22 | None     |
| row_8 | 8880000.0 | honeydew   | eight | 2015-08-15 | 20:20 | None             | 0.44     |

Use `pattern=` to target cells by regex. This matches any cell whose string value contains "ne" or "na".

``` python
from great_tables import GT, style, exibble

(
    GT(exibble, rowname_col="row", groupname_col="group")
    .tab_style_body(
        style=style.fill(color="green"),
        pattern="ne|na",
    )
)
```

|       | num       | char       | fctr  | date       | time  | datetime         | currency |
|-------|-----------|------------|-------|------------|-------|------------------|----------|
| grp_a |           |            |       |            |       |                  |          |
| row_1 | 0.1111    | apricot    | one   | 2015-01-15 | 13:35 | 2018-01-01 02:22 | 49.95    |
| row_2 | 2.222     | banana     | two   | 2015-02-15 | 14:40 | 2018-02-02 14:33 | 17.95    |
| row_3 | 33.33     | coconut    | three | 2015-03-15 | 15:45 | 2018-03-03 03:44 | 1.39     |
| row_4 | 444.4     | durian     | four  | 2015-04-15 | 16:50 | 2018-04-04 15:55 | 65100.0  |
| grp_b |           |            |       |            |       |                  |          |
| row_5 | 5550.0    | None       | five  | 2015-05-15 | 17:55 | 2018-05-05 04:00 | 1325.81  |
| row_6 | None      | fig        | six   | 2015-06-15 | None  | 2018-06-06 16:11 | 13.255   |
| row_7 | 777000.0  | grapefruit | seven | None       | 19:10 | 2018-07-07 05:22 | None     |
| row_8 | 8880000.0 | honeydew   | eight | 2015-08-15 | 20:20 | None             | 0.44     |

Expand the styling to entire rows using `targets="row"`, and project into the stub with `extents=["body", "stub"]`.

``` python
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

|       | num       | char       | fctr  | date       | time  | datetime         | currency |
|-------|-----------|------------|-------|------------|-------|------------------|----------|
| grp_a |           |            |       |            |       |                  |          |
| row_1 | 0.1111    | apricot    | one   | 2015-01-15 | 13:35 | 2018-01-01 02:22 | 49.95    |
| row_2 | 2.222     | banana     | two   | 2015-02-15 | 14:40 | 2018-02-02 14:33 | 17.95    |
| row_3 | 33.33     | coconut    | three | 2015-03-15 | 15:45 | 2018-03-03 03:44 | 1.39     |
| row_4 | 444.4     | durian     | four  | 2015-04-15 | 16:50 | 2018-04-04 15:55 | 65100.0  |
| grp_b |           |            |       |            |       |                  |          |
| row_5 | 5550.0    | None       | five  | 2015-05-15 | 17:55 | 2018-05-05 04:00 | 1325.81  |
| row_6 | None      | fig        | six   | 2015-06-15 | None  | 2018-06-06 16:11 | 13.255   |
| row_7 | 777000.0  | grapefruit | seven | None       | 19:10 | 2018-07-07 05:22 | None     |
| row_8 | 8880000.0 | honeydew   | eight | 2015-08-15 | 20:20 | None             | 0.44     |
