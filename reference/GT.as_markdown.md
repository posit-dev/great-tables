# GT.as\_markdown()

Output a table as Markdown.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_markdown.py#L32-L263)

```python
GT.as_markdown(
    *,
    group_style="row",
    spanners="join",
    notes=None,
    max_rows=None,
    directives=False,
)
```

The [as\_markdown()](GT.as_markdown.md#great_tables.GT.as_markdown) method writes the table as a GitHub Flavored Markdown (GFM) table, which
reads well both as text and as rendered Markdown: in a terminal, in a chat with a model, and on
GitHub. It's the table as it's shown, with the formatted values and the column labels, and it
keeps as much of the table's structure as Markdown can show:

* the title and subtitle are lines above the table, in bold and in italics
* spanners are joined into the column labels beneath them (`Limits: Storage`)
* the stub is the first column, labeled with the stubhead (if there is one)
* row groups are bold rows that start each group (or headings, with `group_style="heading"`)
* summary rows are bold rows, with the summary's name in the stub
* column alignment is given in the table's delimiter row
* footnote marks are in the cells, with the footnotes after the table, and then the source
  notes

Bold, italic, strikethrough and code text are kept (from [md()](md.md#great_tables.md) text, or from [tab\_style()](GT.tab_style.md#great_tables.GT.tab_style)
text styles), and so are links. Other styles, colors and borders are dropped. Images are given
as their alternative text, and nanoplots as their description. Text in the table is escaped,
so that it's shown as written rather than read as Markdown or HTML.

## Parameters

::: {.definition-list}

* `group_style: Literal["row", "heading"] = "row"`
  - How row groups are shown: `"row"` (the default) gives each group a bold row with its label
    before its rows; `"heading"` writes a table for each group, under a heading with its label.
* `spanners: Literal["join", "break"] = "join"`
  - How spanners are shown with the column labels beneath them: `"join"` (the default) joins
    them with colons (`Limits: Storage`); `"break"` puts each one on a line of its own in the
    label (with `<br>`), for Markdown renderers that show HTML line breaks.
* `notes: Literal["text", "footnotes"] | None = None`
  - How footnotes are written: `"text"` gives the marks as superscript characters, with each
    footnote as a paragraph after the table; `"footnotes"` writes GFM footnotes (`[^1]`),
    which renderers that support them show as links to the notes. The default is `"text"`,
    or `"footnotes"` with `directives=True`.
* `max_rows: int | None = None`
  - The most body rows to write. When there are more, a line after the table says how many
    were left out. Defaults to `None` (all of the rows).
* `directives: bool = False`
  - Whether to write a `<!-- gt: ... -->` comment (a directive) right before the table, which
    isn't shown when the Markdown is rendered. It holds what the Markdown can't show (the
    column ids, the stub and row groups, and the GT methods that give the table its header,
    spanners, column labels and notes), so that
    [`GT.from_markdown()`](GT.from_markdown.md#great_tables.GT.from_markdown) can read the Markdown back as
    the same table. It needs `group_style="row"` and `notes="footnotes"`. By default, this is
    `False`.

:::

## Returns

::: {.definition-list}

* `str`
  - The table as Markdown.

:::

## Examples

Let's make a table of a few countries\' populations, with a title and the countries in the
stub, and write it as Markdown.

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

print(gt_tbl.as_markdown())
```

```
**Populations of North America**

*In 2022*

|               |  Population |
| :------------ | ----------: |
| Canada        |  38,950,132 |
| Mexico        | 128,613,117 |
| United States | 333,996,304 |

Source: the World Bank
```

Row groups are bold rows by default. With `group_style="heading"`, each group gets a table of
its own, under a heading.

```{.python .cell-code}
towny_mini = (
    data.pl.towny.filter(pl.col("csd_type").is_in(["city", "town"]))
    .group_by("csd_type", maintain_order=True)
    .head(2)
    .select("name", "csd_type", "population_2021")
)

gt_grouped = GT(towny_mini, rowname_col="name", groupname_col="csd_type").fmt_integer()

print(gt_grouped.as_markdown(group_style="heading"))
```

```
### town

|             | population_2021 |
| :---------- | --------------: |
| Ajax        |         126,666 |
| Amherstburg |          23,524 |

### city

|            | population_2021 |
| :--------- | --------------: |
| Barrie     |         147,829 |
| Belleville |          55,071 |
```

With `directives=True`, the table has a directive before it, so that
[`GT.from_markdown()`](GT.from_markdown.md#great_tables.GT.from_markdown) can make the same table from the
Markdown (formatted values and all). Markdown like this can be given to a model, and a model
can write it too.

```{.python .cell-code}
gt_md = gt_grouped.tab_header(title="Cities and Towns").as_markdown(directives=True)

print(gt_md)
```

```
**Cities and Towns**

<!-- gt: {"spec": "great_tables/1", "columns": ["name", "population_2021"], "gt": {"rowname_col": "name", "groupname_col": "csd_type"}, "groups": [0, 3], "calls": [["tab_header", {"title": "Cities and Towns"}]]} -->
|             | population_2021 |
| :---------- | --------------: |
| **town**    |                 |
| Ajax        |         126,666 |
| Amherstburg |          23,524 |
| **city**    |                 |
| Barrie      |         147,829 |
| Belleville  |          55,071 |
```

```{.python .cell-code}
GT.from_markdown(gt_md)
```

*\[Rich HTML output --- view on the documentation site\]*
