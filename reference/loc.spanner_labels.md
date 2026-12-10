# loc.spanner\_labels

Target spanner labels.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_locations.py#L423-L490)

```python
loc.spanner_labels(ids=None)
```

Spanner labels sit above the column labels, each spanning the group of columns it names (made
with [`tab_spanner()`](GT.tab_spanner.md#great_tables.GT.tab_spanner) or
[`tab_spanner_delim()`](GT.tab_spanner_delim.md#great_tables.GT.tab_spanner_delim)). The [loc.spanner\_labels()](loc.spanner_labels.md#great_tables.loc.spanner_labels)
location targets some of them by their IDs, for use in the `locations=` argument of
[`tab_style()`](GT.tab_style.md#great_tables.GT.tab_style) or of
[`tab_footnote()`](GT.tab_footnote.md#great_tables.GT.tab_footnote).

The `ids=` argument selects spanners by their IDs, where a spanner's ID is its label unless
another was given with `id=` in [tab\_spanner()](GT.tab_spanner.md#great_tables.GT.tab_spanner). It also takes index positions, a function of
the ID, or a Polars selector (or a list mixing these), and leaving it as `None` targets every
spanner. However they're selected, the spanners come back in the table's order. An ID that
isn't in the table raises a `ValueError` and a position past the last spanner raises an
`IndexError`. To style every spanner along with the column labels, use
[`loc.column_header()`](loc.column_header.md#great_tables.loc.column_header), and to target column labels, use
[`loc.column_labels()`](loc.column_labels.md#great_tables.loc.column_labels). The User Guide has more on this in
[Location Selection](../user-guide/location-selection.md#column-labels).

## Parameters

::: {.definition-list}

* `ids: SelectExpr = None`
  - The spanner labels to target. Can either be a single ID value or index position, a list of
    these, a function that takes a spanner ID and returns `True` or `False`, or a Polars
    selector. Providing `None` (the default) targets all spanner labels.

:::

## Returns

::: {.definition-list}

* `LocSpannerLabels`
  - A LocSpannerLabels object, which is used for a `locations=` argument if specifying the
    table's spanner labels.

:::

## Examples

Let's use a subset of the [gtcars](data.gtcars.md#great_tables.data.gtcars) dataset in a new table. We create two spanner labels through
two separate calls of the [`tab_spanner()`](GT.tab_spanner.md#great_tables.GT.tab_spanner) method. In each of
those, the text supplied to `label=` argument is used as the ID value (since no `id=` is
given). We will style only the spanner label having the text
`"performance"` by using `locations=loc.spanner_labels(ids=["performance"])` within
[`tab_style()`](GT.tab_style.md#great_tables.GT.tab_style).

```{.python .cell-code}
from great_tables import GT, style, loc
from great_tables.data import gtcars

(
    GT(gtcars[["mfr", "model", "hp", "trq", "msrp"]].head(5))
    .tab_spanner(
        label="performance",
        columns=["hp", "trq"]
    )
    .tab_spanner(
        label="make and model",
        columns=["mfr", "model"]
    )
    .tab_style(
        style=style.text(color="blue", weight="bold"),
        locations=loc.spanner_labels(ids=["performance"])
    )
    .fmt_integer(columns=["hp", "trq"])
    .fmt_currency(columns="msrp", decimals=0)
)
```

*\[Rich HTML output --- view on the documentation site\]*
