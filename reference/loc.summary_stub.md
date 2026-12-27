# loc.summary\_stub

Target the group summary stub.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_locations.py#L672-L745)

```python
loc.summary_stub(
    groups=None,
    rows=None,
)
```

Group summary rows, added with [`summary_rows()`](GT.summary_rows.md#great_tables.GT.summary_rows), each have a
label in the stub (like `"Min"` or `"Max"`). The [loc.summary\_stub()](loc.summary_stub.md#great_tables.loc.summary_stub) location targets these
labels, for use in the `locations=` argument of
[`tab_style()`](GT.tab_style.md#great_tables.GT.tab_style) or of
[`tab_footnote()`](GT.tab_footnote.md#great_tables.GT.tab_footnote).

By default, the labels of every group's summary rows are targeted. The `groups=` argument
picks the groups by name, and `rows=` picks summary rows by label or by position within each
group's summary rows (from `0`), so `rows="Max"` targets the `"Max"` label of every group. A
group or a label that doesn't match matches nothing, and on a table without group summary rows,
a style here has no effect.

The values in the summary rows are targeted with [`loc.summary()`](loc.summary.md#great_tables.loc.summary),
and the labels of the grand summary rows with
[`loc.grand_summary_stub()`](loc.grand_summary_stub.md#great_tables.loc.grand_summary_stub). The User Guide has more on
this in [Styling the Whole
Table](../user-guide/styling-the-whole-table.md#group-summary-rows).

## Parameters

::: {.definition-list}

* `groups: list[str] | str | None = None`
  - The groups to target. Can be a list of group IDs or a single group ID string. A group of
    numbers, booleans or dates can also be given by its text, as in its heading (`"2022"` for
    `2022`). If `None`, all groups with summary rows are targeted.
* `rows: RowLiteralSelectExpr = None`
  - The rows to target within the summary stub. Can either be a single row name or a
    series of row names provided in a list. If no rows are specified, all summary rows
    are targeted.

:::

## Returns

::: {.definition-list}

* `LocSummaryStub`
  - A LocSummaryStub object, which is used for a `locations=` argument if specifying the
    table's group summary rows\' labels.

:::

## Examples

Let's use a subset of the [gtcars](data.gtcars.md#great_tables.data.gtcars) dataset in a new table. We will style the entire group
summary stub (the row labels) by using `locations=loc.summary_stub()` within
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
        style=[style.text(color="crimson", weight="bold"), style.fill(color="lightgray")],
        locations=loc.summary_stub(),
    )
)
```

*\[Rich HTML output --- view on the documentation site\]*
