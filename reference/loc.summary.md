# loc.summary

Target the data cells in group summary rows.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_locations.py#L931-L1006)

```python
loc.summary(
    groups=None,
    columns=None,
    rows=None,
)
```

Group summary rows, added with [`summary_rows()`](GT.summary_rows.md#great_tables.GT.summary_rows), show values
computed from each group's rows (like a group's minimum or total). The [loc.summary()](loc.summary.md#great_tables.loc.summary) location
targets the cells with these values, for use in the `locations=` argument of
[`tab_style()`](GT.tab_style.md#great_tables.GT.tab_style) or of
[`tab_footnote()`](GT.tab_footnote.md#great_tables.GT.tab_footnote).

By default, every cell of every group's summary rows is targeted. The `groups=` argument picks
the groups by name, `columns=` picks columns as in [`loc.body()`](loc.body.md#great_tables.loc.body),
and `rows=` picks summary rows by label (like `"Max"`) or by position within each group's
summary rows (from `0`). A group or a label that doesn't match matches nothing, and on a table
without group summary rows, a style here has no effect.

The labels of the summary rows are targeted with
[`loc.summary_stub()`](loc.summary_stub.md#great_tables.loc.summary_stub), and the grand summary rows with
[`loc.grand_summary()`](loc.grand_summary.md#great_tables.loc.grand_summary). The User Guide has more on this in
[Styling the Whole Table](../user-guide/styling-the-whole-table.md#group-summary-rows).

## Parameters

::: {.definition-list}

* `groups: list[str] | str | None = None`
  - The groups to target. Can be a list of group IDs or a single group ID string. A group of
    numbers, booleans or dates can also be given by its text, as in its heading (`"2022"` for
    `2022`). If `None`, all groups with summary rows are targeted.
* `columns: SelectExpr = None`
  - The columns to target. Can either be a single column name or a series of column names
    provided in a list. If no columns are specified, all columns are targeted.
* `rows: RowLiteralSelectExpr = None`
  - The rows to target, by the labels of the summary rows or by their positions (from `0`)
    within each group's summary rows. If no rows are specified, all summary rows are targeted.

:::

## Returns

::: {.definition-list}

* `LocSummary`
  - A LocSummary object, which is used for a `locations=` argument if specifying the
    table's group summary rows.

:::

## Examples

Let's use a subset of the [gtcars](data.gtcars.md#great_tables.data.gtcars) dataset in a new table. We will style all of the group
summary cells by using `locations=loc.summary()` within
[`tab_style()`](GT.tab_style.md#great_tables.GT.tab_style).

```{.python .cell-code}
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

*\[Rich HTML output --- view on the documentation site\]*
