# GT.tab\_spanner\_label\_with()

Relabel column spanners using a function.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_spanners.py#L492-L589)

```python
GT.tab_spanner_label_with(
    fn,
    spanners=None,
    levels=None,
)
```

Spanner labels sometimes need the same small fix across the board. This is especially so with
spanners made by [`tab_spanner_delim()`](GT.tab_spanner_delim.md#great_tables.GT.tab_spanner_delim), whose labels are
pieces of the column names, like `"population"` or `"north_east"`. Rather than relabeling each
spanner by hand, [tab\_spanner\_label\_with()](GT.tab_spanner_label_with.md#great_tables.GT.tab_spanner_label_with) passes every label through a function that you
provide.

The function gets the current label and returns the new one: `fn=str.title` turns
`"population"` into `"Population"`, and `fn=lambda x: x.replace("_", " ")` turns `"north_east"`
into `"north east"`. It can also return a label made with [`md()`](md.md#great_tables.md) or
[`html()`](html.md#great_tables.md), or a string with units notation. By default, every spanner is
relabeled, but this can be limited by spanner ID (with `spanners=`), by spanner level (with
`levels=`), or both. Only plain-text labels are passed to the function: labels made with [md()](md.md#great_tables.md)
or [html()](html.md#great_tables.md), or that use units notation, are left as they are.

Spanner IDs aren't changed, so methods that target spanners by ID, like
[`loc.spanner_labels()`](loc.spanner_labels.md#great_tables.loc.spanner_labels), still work after relabeling. The
same approach for column labels is available in
[`cols_label_with()`](GT.cols_label_with.md#great_tables.GT.cols_label_with). The User Guide has more on spanners
in [Adding Column Spanners](../user-guide/column-labels.md#adding-column-spanners).

## Parameters

::: {.definition-list}

* `fn: Callable[[str], str | BaseText]`
  - A function that accepts a spanner label as input and returns a new label. It can return a
    string (which may use units notation, see [`define_units()`](define_units.md#great_tables.define_units))
    or a label made with the [`md()`](md.md#great_tables.md) or [`html()`](html.md#great_tables.md)
    helper functions.
* `spanners: str | list[str] | None = None`
  - The spanners to relabel. Supplied as a single spanner ID or a list of spanner ID values. If
    `None` (the default), then all spanners will be relabeled (subject to any constraint imposed
    by `levels=`).
* `levels: int | list[int] | None = None`
  - The spanner levels to relabel, supplied as a single level or a list of levels. Spanners are
    placed on levels starting from `0` (the level closest to the column labels). If `None` (the
    default), then no levels-based constraint is applied.

:::

## Returns

::: {.definition-list}

* `GT`
  - The GT object is returned. This is the same object that the method is called on so that we
    can facilitate method chaining.

:::

## Examples

Let's use a subset of the [towny](data.towny.md#great_tables.data.towny) dataset, where the `population_*` and `density_*` columns can
be split at the underscore with [tab\_spanner\_delim()](GT.tab_spanner_delim.md#great_tables.GT.tab_spanner_delim). That gives us two spanners, labeled
`"population"` and `"density"`.

```{.python .cell-code}
from great_tables import GT
from great_tables.data import towny

towny_mini = towny[
    ["name", "population_2016", "population_2021", "density_2016", "density_2021"]
].head(5)

gt_tbl = GT(towny_mini, rowname_col="name").tab_spanner_delim(delim="_")
gt_tbl
```

*\[Rich HTML output --- view on the documentation site\]*

We can pass `str.title` to the `fn` parameter to capitalize the spanner labels.

```{.python .cell-code}
gt_tbl.tab_spanner_label_with(fn=str.title)
```

*\[Rich HTML output --- view on the documentation site\]*

The function can return a string that uses units notation. Here, only the spanner with the ID
`"density"` is relabeled, with the units of population density added to its label.

```{.python .cell-code}
gt_tbl.tab_spanner_label_with(
    fn=lambda x: x.title() + " ({{ppl / km^2}})",
    spanners="density",
)
```

*\[Rich HTML output --- view on the documentation site\]*

## See Also

::: {.definition-list}

* [`cols_label_with()`](GT.cols_label_with.md#great_tables.GT.cols_label_with)
  - Relabel columns using a function.

:::
