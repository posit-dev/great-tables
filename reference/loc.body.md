# loc.body

Target data cells in the table body.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_locations.py#L797-L882)

```python
loc.body(
    columns=None,
    rows=None,
    mask=None,
)
```

The body holds the table's data cells, the values of each row and column. The [loc.body()](loc.body.md#great_tables.loc.body)
location targets them, for use in the `locations=` argument of
[`tab_style()`](GT.tab_style.md#great_tables.GT.tab_style) (to highlight a column, the rows that meet a
condition, or particular cells) or of [`tab_footnote()`](GT.tab_footnote.md#great_tables.GT.tab_footnote) (to
explain a particular value).

By default, every body cell is targeted. The `columns=` argument picks columns by name, by
position, or with a Polars selector, and a name that isn't a column raises a `ValueError`. The
`rows=` argument picks rows by index (from `0`, in the order of the data, with `-1` for the
last row), by stub label, with a Polars expression (like `pl.col("n") > 3`), or with a
function that takes the Pandas DataFrame and returns a boolean Series; a label that doesn't
match matches nothing. The cells targeted are those in both the chosen columns and the chosen
rows. With a Polars table, `mask=` targets cells by a condition on each cell instead (like
`mask=cs.numeric() > 25`, for every numeric cell over 25), and it can't be combined with
`columns=` or `rows=` (doing so raises a `ValueError`).

Styles on hidden columns aren't shown, and to style cells by their values without writing the
condition as a location, use [`tab_style_body()`](GT.tab_style_body.md#great_tables.GT.tab_style_body). The row
labels are targeted with [`loc.stub()`](loc.stub.md#great_tables.loc.stub), and the summary rows with
[`loc.summary()`](loc.summary.md#great_tables.loc.summary) and
[`loc.grand_summary()`](loc.grand_summary.md#great_tables.loc.grand_summary). The User Guide has more on this in
[Styling the Table Body](../user-guide/styling-the-table-body.md).

`<i class="callout-icon"></i>`{=html}

Warning

`mask=` is still experimental.

## Parameters

::: {.definition-list}

* `columns: SelectExpr = None`
  - The columns to target. Can either be a single column name or a series of column names
    provided in a list. The stub and row group columns aren't part of the body: naming one
    raises an error (use [`loc.stub()`](loc.stub.md#great_tables.loc.stub) or
    [`loc.row_groups()`](loc.row_groups.md#great_tables.loc.row_groups) instead), and column selectors skip
    them.
* `rows: RowSelectExpr = None`
  - The rows to target. Can either be a single row name or a series of row names provided in a
    list, as well as row indices, a Polars expression, or a function that takes the Pandas
    DataFrame and returns a boolean Series. If no rows are specified, all rows are targeted.
* `mask: PlExpr | None = None`
  - The cells to target. If the underlying wrapped DataFrame is a Polars DataFrame,
    you can pass a Polars expression for cell-based selection. This argument must be used
    exclusively and cannot be combined with the `columns=` or `rows=` arguments.

:::

## Returns

::: {.definition-list}

* `LocBody`
  - A LocBody object, which is used for a `locations=` argument if specifying the table body.

:::

## Examples

Let's use a subset of the [gtcars](data.gtcars.md#great_tables.data.gtcars) dataset in a new table. We will style all of the body cells
by using `locations=loc.body()` within [`tab_style()`](GT.tab_style.md#great_tables.GT.tab_style).

```{.python .cell-code}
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

*\[Rich HTML output --- view on the documentation site\]*
