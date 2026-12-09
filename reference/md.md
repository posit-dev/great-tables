# md()

Interpret input text as Markdown-formatted text.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_helpers.py#L356-L406)

```python
md(text)
```

Text in a table often needs a little formatting: a word in bold in the title, a link in a
source note, a column label in italics. Text given as a plain string is shown as it is, with
any `*` or `<` in it shown as such. Wrapping it in [md()](md.md#great_tables.md) marks it as Markdown, so that
`md("A **small** table")` has "small" in bold.

Markdown text can be given wherever a method takes text for the table's parts: the title and
subtitle ([`tab_header()`](GT.tab_header.md#great_tables.GT.tab_header)), column labels
([`cols_label()`](GT.cols_label.md#great_tables.GT.cols_label)), spanners, the stubhead, footnotes and source
notes. In HTML output it becomes HTML (with any HTML in it kept), and in LaTeX output it becomes
the matching LaTeX, so that bold text is `\textbf{}` and code is `\texttt{}`.

For text with HTML of your own, use [`html()`](html.md#great_tables.md) instead. For Markdown in
the cells of the table body, use [`fmt_markdown()`](GT.fmt_markdown.md#great_tables.GT.fmt_markdown) on the
columns that have it.

## Parameters

::: {.definition-list}

* `text: str`
  - The text that is understood to contain Markdown formatting.

:::

## Returns

::: {.definition-list}

* `Md`
  - The text, marked as Markdown. It can be given wherever a method takes text that may be
    formatted (a title, a column label, a source note, and so on).

:::

## Examples

Here, [md()](md.md#great_tables.md) gives the table's title some bold text, its subtitle a link, and one of its
column labels some italic text.

```{.python .cell-code}
from great_tables import GT, exibble, md

(
    GT(exibble[["num", "char"]].head(3))
    .tab_header(
        title=md("A **small** table"),
        subtitle=md("From [Great Tables](https://posit-dev.github.io/great-tables/)"),
    )
    .cols_label(char=md("*char*"))
)
```

*\[Rich HTML output --- view on the documentation site\]*

See [`tab_header()`](GT.tab_header.md#great_tables.GT.tab_header) and
[`tab_source_note()`](GT.tab_source_note.md#great_tables.GT.tab_source_note) for more examples.
