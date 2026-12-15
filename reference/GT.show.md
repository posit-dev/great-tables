# GT.show()

Display the table in a notebook, a web browser, or as text.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_export.py#L118-L210)

```python
GT.show(target="auto")
```

In a notebook, a table is shown when it's the last value of a cell, so a cell shows one table
at most, and a table made in a loop or a function isn't shown at all. In a Python console or a
script, there's nowhere to draw a table. The [show()](GT.show.md#great_tables.GT.show) method shows the table wherever it's
called: in the cell's output in a notebook (so one cell can show several tables), in a web
browser, or printed as text.

With `target="auto"` (the default), the table goes to the notebook when there is one (Jupyter,
VS Code, Quarto, marimo and others) and to the browser when there isn't (as in a plain Python
console, or IPython in a terminal). In a browser, the table is a page of its own, served once
from a local address. Either way the table has all of its CSS, even when made with
[`opt_shared_css()`](GT.opt_shared_css.md#great_tables.GT.opt_shared_css).

When no one is there to look at a browser, the table is printed as text instead, with
[`as_text()`](GT.as_text.md#great_tables.GT.as_text): that's when the output isn't a terminal (as when it's
written to a file, or read by another program) and when a coding agent is running the code
(Claude Code and Codex are detected from their environment variables). The
`GT_SHOW_TARGET` environment variable sets where `target="auto"` shows tables, as `notebook`,
`browser` or [text](style.text.md#great_tables.style.text). An interactive table ([`GTI`](GTI.md#great_tables.GTI)) has no text, so it's
never printed.

To get the table's HTML instead of showing it, use
[`as_raw_html()`](GT.as_raw_html.md#great_tables.GT.as_raw_html), and to save it as a file, use
[`write_raw_html()`](GT.write_raw_html.md#great_tables.GT.write_raw_html) or (for an image or a PDF)
[`gtsave()`](GT.gtsave.md#great_tables.GT.gtsave).

## Parameters

::: {.definition-list}

* `target: Literal["auto", "notebook", "browser", "text"] = "auto"`
  - Where to show the table: `"auto"` (the default) to choose one of the others, `"notebook"`
    for the output of the cell, `"browser"` for a web browser, or `"text"` to print it as text
    (with [`as_text()`](GT.as_text.md#great_tables.GT.as_text)). Another value raises a `ValueError`.

:::

## Returns

::: {.definition-list}

* `None`
  - The table is displayed, and nothing is returned.

:::

## Examples

In a notebook (or in the Great Tables documentation), each table shown with [show()](GT.show.md#great_tables.GT.show) appears
in the output of the cell, so one cell can show more than one table.

```{.python .cell-code}
from great_tables import GT, exibble

GT(exibble.head(2)).show()
GT(exibble.tail(2)).show()
```

*\[Rich HTML output --- view on the documentation site\]*

*\[Rich HTML output --- view on the documentation site\]*
