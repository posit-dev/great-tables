# GT.from\_markdown()

Make a table from a Markdown table.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_from_markdown.py#L29-L169)

```python
GT.from_markdown(
    markdown,
    *,
    index=0,
    unsafe=False,
    **kwargs,
)
```

The [GT.from\_markdown()](GT.from_markdown.md#great_tables.GT.from_markdown) constructor reads a GitHub Flavored Markdown (GFM) table, such as one
in a model's reply or one written by [`as_markdown()`](GT.as_markdown.md#great_tables.GT.as_markdown), and
makes it a GT table. The cells become the table's data (a column of numbers holds numbers), and
the table keeps what the Markdown shows: each column's alignment and the formatting of the
cells and column labels (bold, italic, code, links and the rest).

A Markdown table can't say much more than that, so a `<!-- gt: ... -->` comment right before
the table (or right after it) can say the rest. This directive holds JSON, which is never shown
when the Markdown is rendered:

```
<!-- gt: {"spec": "great_tables/1", "columns": ["plan", "price"], "calls": [
  ["tab_header", {"title": "Plans"}], ["cols_label", {"cases": {"plan": "Plan"}}]]} -->
```

It has these parts, all but `"spec"` optional:

* `"spec"`: the version of the directive's format, `"great_tables/1"`
* `"columns"`: an id for each of the Markdown table's columns, used as the column names (by
  default, the names are the column labels in the header row)
* `"gt"`: the arguments for [GT()](GT.md#great_tables.GT), like `"rowname_col"` and `"groupname_col"`
* `"groups"`: the rows that start row groups, given as their positions among the Markdown
  table's rows (from `0`), or `"bold-rows"` for each row with only a bold first cell. A group's
  rows are the ones after it, and its label is the text of its row. If `"gt"` gives a
  `"groupname_col"` that's one of the columns, its empty cells take the label above them, and
  so do those of the outer columns of a hierarchical stub (a `"rowname_col"` that's a list).
* `"calls"`: the GT methods to call, in order, each one as `[method, arguments]`

The calls are those of a spec (see [`GT.from_spec()`](GT.from_spec.md#great_tables.GT.from_spec)): any of
the GT methods that build a table, with their arguments named as they are in Python. In their
arguments, `{"md": "..."}` is Markdown text (as with [`md()`](md.md#great_tables.md)) and
`{"html": "..."}` is HTML (read only with `unsafe=True`). A location is given by its name
and arguments (`{"body": {"columns": ["price"], "rows": [0]}}` is `loc.body(columns=["price"], rows=[0])`), and so is a style (`{"text": {"weight": "bold"}}`), and rows can be chosen by
their values (`{"where": ["price", ">", 10]}`). A directive that can't be followed raises an
error that says which part of it is wrong.

## Parameters

::: {.definition-list}

* `markdown: str | Table`
  - The Markdown with the table, or a table found by multimark's `extract_tables()`.
* `index: int = 0`
  - Which of the Markdown's tables to read, from `0` (the first, which is the default).
    Negative numbers count from the end.
* `unsafe: bool = False`
  - Whether to let raw HTML and dangerous URLs in the cells through, along with the
    directive's `{"html": "..."}` text and the rest of what a spec can only do with
    `unsafe=True` (see [`GT.from_spec()`](GT.from_spec.md#great_tables.GT.from_spec)). By default, this is
    `False`.
* `**kwargs: Any`
  - Arguments for [GT()](GT.md#great_tables.GT), such as `rowname_col=` or `id=`. They take the place of the
    directive's `"gt"` arguments.

:::

## Returns

::: {.definition-list}

* `GT`
  - A GT object.

:::

## Examples

A model's reply often has a table in it. Here, the model was asked to add a directive to it,
so its table gets a title and a footnote, as well as its cells.

```{.python .cell-code}
from great_tables import GT

reply = '''\
The two plans compare like this:

<!-- gt: {"spec": "great_tables/1", "calls": [
  ["tab_header", {"title": "Our Plans", "subtitle": "Prices are monthly"}],
  ["tab_footnote", {"footnote": "For a year's plan.",
    "locations": {"body": {"columns": ["Price"], "rows": [1]}}}]]} -->
| Plan    | Price | Storage |
|:--------|------:|--------:|
| Free    |     0 |    5 GB |
| **Pro** |    12 |  100 GB |
'''

GT.from_markdown(reply).fmt_currency(columns="Price")
```

*\[Rich HTML output --- view on the documentation site\]*

With `as_markdown(directives=True)`, a table is written with a directive that lets it be
read back as the same table.

```{.python .cell-code}
from great_tables import exibble

gt_tbl = (
    GT(exibble[["num", "char", "fctr"]].head(4), rowname_col="char")
    .tab_header(title="A Few Rows of exibble")
    .tab_spanner(label="Values", columns=["num", "fctr"])
    .fmt_number(columns="num", decimals=1)
)

GT.from_markdown(gt_tbl.as_markdown(directives=True))
```

*\[Rich HTML output --- view on the documentation site\]*
