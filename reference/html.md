# html()

Interpret input text as HTML-formatted text.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_helpers.py#L412-L459)

```python
html(text)
```

Some text needs more than Markdown can give: a colored word, a subscript, an image, or an
element with attributes of its own. Text given as a plain string is shown as it is, with any
`<` in it escaped. Wrapping it in [html()](html.md#great_tables.md) marks it as HTML, so that it goes into the table's
HTML as it is, tags and all.

HTML text can be given wherever a method takes text for the table's parts: the title and
subtitle ([`tab_header()`](GT.tab_header.md#great_tables.GT.tab_header)), column labels
([`cols_label()`](GT.cols_label.md#great_tables.GT.cols_label)), spanners, the stubhead, footnotes and source
notes. It isn't checked, so an unclosed tag can spill into the rest of the table. In LaTeX
output the tags are dropped and the text that's left is escaped.

For bold, italics, code and links, [`md()`](md.md#great_tables.md) is simpler and also works in
LaTeX output. In the cells of the table body, HTML in the values is escaped, but
[`fmt_markdown()`](GT.fmt_markdown.md#great_tables.GT.fmt_markdown) keeps it (along with rendering any
Markdown), as does a [`fmt()`](GT.fmt.md#great_tables.GT.fmt) function that returns [html()](html.md#great_tables.md) text.

## Parameters

::: {.definition-list}

* `text: str`
  - The text that is understood to contain HTML formatting.

:::

## Returns

::: {.definition-list}

* `Html`
  - The text, marked as HTML. It can be given wherever a method takes text that may be
    formatted (a title, a column label, a source note, and so on).

:::

## Examples

Here, [html()](html.md#great_tables.md) gives the table's title some colored text, and one of its column labels a
subscript.

```{.python .cell-code}
from great_tables import GT, exibble, html

(
    GT(exibble[["num", "char"]].head(3))
    .tab_header(title=html("A <span style='color: steelblue;'>small</span> table"))
    .cols_label(num=html("num<sub>1</sub>"))
)
```

*\[Rich HTML output --- view on the documentation site\]*

See [`tab_header()`](GT.tab_header.md#great_tables.GT.tab_header) for more examples.
