# GT.as\_text()

Output a table as text, for a terminal.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_terminal.py#L22-L118)

```python
GT.as_text(
    *,
    width=None,
    color=None,
    box=True,
)
```

The [as\_text()](GT.as_text.md#great_tables.GT.as_text) method draws the table as text: a grid of the table's cells, with the title
and subtitle above it and the footnotes and source notes below it, as it would be printed in a
terminal. It's what `print()` shows for a table, and what [`show()`](GT.show.md#great_tables.GT.show)
prints when there's no notebook or browser to show it in (as when an agent runs the code).

The table is drawn by [gridwell](https://github.com/rich-iannone/gridwell), which is an
optional dependency (`pip install "great_tables[gridwell]"`). Without it, the table is written
as Markdown, with [`as_markdown()`](GT.as_markdown.md#great_tables.GT.as_markdown), which reads well as text
too (and then `width=`, `color=` and `box=` aren't used).

The table has its formatted values, its column labels and spanners, its stub and row groups,
and its summary rows. Images are given as their alternative text, and nanoplots as their
description. Columns that don't fit in the width are narrowed, and values that don't fit in a
column are cut short, with an ellipsis.

`<i class="callout-icon"></i>`{=html}

Warning

[as\_text()](GT.as_text.md#great_tables.GT.as_text) is still experimental, as gridwell's text output is: how a table is drawn may change
in a later release.

## Parameters

::: {.definition-list}

* `width: int | None = None`
  - The most characters that a line of the table can have. Defaults to `None`, which is the
    width of the terminal (or 100 characters when there's no terminal).
* `color: bool | None = None`
  - Whether to use color and bold text, with ANSI escape codes, for the table's column labels,
    its styled text and its links. Defaults to `None`, which uses them only when writing to a
    terminal and the `NO_COLOR` environment variable isn't set.
* `box: bool = True`
  - Whether to draw the table's lines with box-drawing characters (`┌─┬┐`), the default, or
    with ASCII characters only (`+-|`).

:::

## Returns

::: {.definition-list}

* `str`
  - The table as text.

:::

## Examples

Let's make a table of a few countries\' populations, with a title and the countries in the
stub, and draw it as text.

```{.python .cell-code}
import polars as pl
from great_tables import GT, data

countrypops_mini = data.pl.countrypops.filter(
    pl.col("country_code_3").is_in(["CAN", "MEX", "USA"]), pl.col("year") == 2022
).select("country_name", "population")

gt_tbl = (
    GT(countrypops_mini, rowname_col="country_name")
    .tab_header(title="Populations of North America", subtitle="In 2022")
    .cols_label(population="Population")
    .fmt_integer(columns="population")
    .tab_source_note(source_note="Source: the World Bank")
)

print(gt_tbl.as_text())
```

```
Populations of North America
In 2022
┌───────────────┬─────────────┐
│               │  Population │
├───────────────┼─────────────┤
│ Canada        │  38,950,132 │
│ Mexico        │ 128,613,117 │
│ United States │ 333,996,304 │
└───────────────┴─────────────┘
  Source: the World Bank
```

Printing the table itself gives the same text (without color), so `print(gt_tbl)` is the
quickest way to look at a table in a terminal. With `box=False`, the lines are drawn with ASCII
characters only.

```{.python .cell-code}
print(gt_tbl.as_text(box=False))
```

```
Populations of North America
In 2022
+---------------+-------------+
|               |  Population |
+---------------+-------------+
| Canada        |  38,950,132 |
| Mexico        | 128,613,117 |
| United States | 333,996,304 |
+---------------+-------------+
  Source: the World Bank
```
