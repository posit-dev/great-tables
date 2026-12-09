# GTI.from\_gt()

Make an interactive table from a [GT](GT.md#great_tables.GT) table.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/gti.py#L274-L363)

```python
GTI.from_gt(
    gt,
    preset="report",
)
```

A table is often made with [GT()](GT.md#great_tables.GT) first: in code shared with a static report, in a function
that returns one, or from a Polars DataFrame's `.style` property. Rather than making it
again as a [GTI](GTI.md#great_tables.GTI) table, [GTI.from\_gt()](GTI.from_gt.md#great_tables.GTI.from_gt) turns the finished table into one, which the `i_`
methods can then set up.

The new [GTI](GTI.md#great_tables.GTI) table has everything the [GT](GT.md#great_tables.GT) table has (its data, formats, styles, and
options). Readers can do with it what they can with any new [GTI](GTI.md#great_tables.GTI) table, unless
[`opt_interactive()`](GT.opt_interactive.md#great_tables.GT.opt_interactive) was used on the [GT](GT.md#great_tables.GT) table: then
they can do what it set (sorting, searching, filtering, and so on), with [GTI](GTI.md#great_tables.GTI)\'s control
bar, page controls and way of fitting a narrow container.

A [GTI](GTI.md#great_tables.GTI) table given to it is returned as it is (or, with `preset="explorer"`, with the
explorer's settings over its own), and anything other than a [GT](GT.md#great_tables.GT) table raises a
`TypeError`. The opening of the [*GTI Tables*](../user-guide/gti-tables.md) page of the
**User Guide** shows a table made this way, and [*Which One Do I
Want?*](../user-guide/interactive-tables.md#which-one-do-i-want) says when a table is
better as a [GTI](GTI.md#great_tables.GTI) table than with [opt\_interactive()](GT.opt_interactive.md#great_tables.GT.opt_interactive).

## Parameters

::: {.definition-list}

* `gt: GT`
  - A [GT](GT.md#great_tables.GT) table.
* `preset: Preset = "report"`
  - The settings the table starts with: `"report"` (the default) for those above; or
    `"explorer"` for those of [`GTI(preset="explorer")`](GTI.md#great_tables.GTI), set over
    them by the `i_` methods it's made with (each of which sets all of its feature's
    settings, so that its [i\_display()](GTI.i_display.md#great_tables.GTI.i_display) sets how the rows look, whatever
    [opt\_interactive()](GT.opt_interactive.md#great_tables.GT.opt_interactive) set, but the page controls and selection are kept).

:::

## Returns

::: {.definition-list}

* `GTI`
  - A new GTI object.

:::

## Examples

A table made with [GT()](GT.md#great_tables.GT) can become interactive at the end.

```{.python .cell-code}
from great_tables import GT, GTI, data

towny_mini = data.pl.towny.select("name", "population_2021")

gt_tbl = GT(towny_mini).fmt_integer(columns="population_2021")

GTI.from_gt(gt_tbl)
```

*\[Rich HTML output --- view on the documentation site\]*

A Polars DataFrame's `.style` property makes a [GT](GT.md#great_tables.GT) table too, so a table started from it
can become interactive in the same way.

```{.python .cell-code}
GTI.from_gt(towny_mini.style.fmt_integer(columns="population_2021")).i_cols_profile()
```

*\[Rich HTML output --- view on the documentation site\]*

With `preset="explorer"`, it's set up for looking through its data, as a
`GTI(preset="explorer")` table is.

```{.python .cell-code}
GTI.from_gt(gt_tbl, preset="explorer")
```

*\[Rich HTML output --- view on the documentation site\]*
