# loc.row\_groups

Target row groups.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_locations.py#L614-L683)

```python
loc.row_groups(rows=None)
```

In a table with row groups (made with `groupname_col=` in [GT()](GT.md#great_tables.GT) or with
[`tab_stub()`](GT.tab_stub.md#great_tables.GT.tab_stub)), each group's rows are introduced by a label that
spans the table. The [loc.row\_groups()](loc.row_groups.md#great_tables.loc.row_groups) location targets these group labels, for use in the
`locations=` argument of [`tab_style()`](GT.tab_style.md#great_tables.GT.tab_style) or of
[`tab_footnote()`](GT.tab_footnote.md#great_tables.GT.tab_footnote).

By default, every group label is targeted, and `rows=` picks some of them: by group name, or by
the rows of the data, in which case the groups that those rows belong to are targeted. So
`rows=1` targets the group of the data's second row, and `rows=pl.col("group") == "b"` targets
group `"b"`. A name that isn't a group matches nothing, and on a table without row groups, a
style here has no effect.

The rows within the groups are targeted with [`loc.stub()`](loc.stub.md#great_tables.loc.stub) and
[`loc.body()`](loc.body.md#great_tables.loc.body), and a group's summary rows with
[`loc.summary()`](loc.summary.md#great_tables.loc.summary). The User Guide has more on this in [Groups by
Name and Position](../user-guide/location-selection.md#groups-by-name-and-position).

## Parameters

::: {.definition-list}

* `rows: RowSelectExpr = None`
  - The row groups to target. Can either be a single group name or a series of group names
    provided in a list, as well as row indices or a Narwhals or Polars expression (the groups
    that the selected rows belong to are targeted). If no groups are specified, all are
    targeted. A group of numbers, booleans or dates can also be given by its text, as in its
    heading before any formatting (`"2022"` for `2022`, `"1.50"` for `Decimal("1.50")`,
    `"2024-01-01"` for a date). If a group name is exactly that text, only that group is
    matched. Otherwise, a text that more than one group has (`"0.1"` for both `0.1` and
    `Decimal("0.1")`) matches none of them.

:::

## Returns

::: {.definition-list}

* `LocRowGroups`
  - A LocRowGroups object, which is used for a `locations=` argument if specifying the table's
    row groups.

:::

## Examples

Let's use a subset of the [gtcars](data.gtcars.md#great_tables.data.gtcars) dataset in a new table. We will style all of the cells
comprising the row group labels by using `locations=loc.row_groups()` within
[`tab_style()`](GT.tab_style.md#great_tables.GT.tab_style).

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
            style.text(color="crimson", weight="bold"),
            style.fill(color="lightgray")
        ],
        locations=loc.row_groups()
    )
    .fmt_integer(columns=["hp", "trq"])
    .fmt_currency(columns="msrp", decimals=0)
)
```

*\[Rich HTML output --- view on the documentation site\]*
