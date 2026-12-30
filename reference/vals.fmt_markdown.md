# vals.fmt\_markdown()

Format Markdown text.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_formats_vals.py#L2516-L2576)

```python
vals.fmt_markdown(x)
```

Text in Markdown has to become HTML before a page can show it. The [vals.fmt\_markdown()](vals.fmt_markdown.md#great_tables.vals.fmt_markdown)
function turns Markdown into HTML, as a table's cells are turned, and gives it back as strings,
so that `vals.fmt_markdown("*a*")` is `["<em>a</em>"]`. It's the standalone version of
[`GT.fmt_markdown()`](GT.fmt_markdown.md#great_tables.GT.fmt_markdown), which describes the Markdown it reads.

Like the other `vals.fmt_*()` functions, [vals.fmt\_markdown()](vals.fmt_markdown.md#great_tables.vals.fmt_markdown) takes a single value, a list of
values, or a Pandas or Polars Series, and returns a list of strings, one for each value. Given a
Polars expression, it returns an expression that formats the values (as in
`df.with_columns(vals.fmt_markdown(pl.col("x")))`). The strings are HTML (for the elements that
the Markdown becomes), so they go into a table's title or notes as
[`html()`](html.md#great_tables.md) text.

The User Guide has more on this in [Formatting Values Outside a
Table](../user-guide/formatting-values.md#formatting-values-outside-a-table).

## Parameters

::: {.definition-list}

* `x: X`
  - A list of values to be formatted.

:::

## Returns

::: {.definition-list}

* `list[str]`
  - A list of formatted values is returned.

:::

## Examples

```{.python .cell-code}
from great_tables import vals

text_1 = """
### This is Markdown.

Markdown's syntax is comprised entirely of
punctuation characters, which punctuation
characters have been carefully chosen so as
to look like what they mean... assuming
you've ever used email.
"""

text_2 = """
Info on Markdown syntax can be found
[here](https://daringfireball.net/projects/markdown/).
"""

vals.fmt_markdown([text_1, text_2])
```

```
['<h3>This is Markdown.</h3>\n<p>Markdown's syntax is comprised entirely of\npunctuation characters, which punctuation\ncharacters have been carefully chosen so as\nto look like what they mean... assuming\nyou've ever used email.</p>\n',
 'Info on Markdown syntax can be found\n<a href="https://daringfireball.net/projects/markdown/">here</a>.']
```
