# GT.tab\_header()

Add a table header.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_heading.py#L12-L102)

```python
GT.tab_header(
    title,
    subtitle=None,
    preheader=None,
)
```

A title tells the reader what a table is about before they look at a single value, and a
subtitle can add the details that don't fit in the title, like the time period, the units, or
the population covered. The [tab\_header()](GT.tab_header.md#great_tables.GT.tab_header) method adds both as the table's header, the part
that sits above the column labels.

The `title=` is required and `subtitle=` is optional. Plain strings are shown as they are, so
any characters that would be markup are escaped (`"A<b"` shows as "A\<b"). To use Markdown or
HTML, wrap the text in [`md()`](md.md#great_tables.md) or [`html()`](html.md#great_tables.md), as in
`md("Data from **gtcars**")`. A table has one header, so a later call to [tab\_header()](GT.tab_header.md#great_tables.GT.tab_header)
replaces the title and subtitle set before. In HTML output, the header is part of the table
itself; in LaTeX output from [`as_latex()`](GT.as_latex.md#great_tables.GT.as_latex), it becomes the
table's caption.

The header can be styled with [`tab_style()`](GT.tab_style.md#great_tables.GT.tab_style) and the
[`loc.header()`](loc.header.md#great_tables.loc.header), [`loc.title()`](loc.title.md#great_tables.loc.title) and
[`loc.subtitle()`](loc.subtitle.md#great_tables.loc.subtitle) locations, and its alignment (centered by
default) is set with [`opt_align_table_header()`](GT.opt_align_table_header.md#great_tables.GT.opt_align_table_header).
To remove the header again, use [`rm_header()`](GT.rm_header.md#great_tables.GT.rm_header). The User Guide
has more on this in [Adding a Table
Header](../user-guide/header-footer-stub.md#adding-a-table-header).

## Parameters

::: {.definition-list}

* `title: str | Text`
  - Text to be used in the table title. We can elect to use the [`md()`](md.md#great_tables.md) and
    [`html()`](html.md#great_tables.md) helper functions to style the text as Markdown or to retain
    HTML elements in the text.
* `subtitle: str | Text | None = None`
  - Text to be used in the table subtitle. We can elect to use the [`md()`](md.md#great_tables.md)
    and [`html()`](html.md#great_tables.md) helper functions to style the text as Markdown or to
    retain HTML elements in the text.
* `preheader: str | list[str] | None = None`
  - Optional preheader content, supplied as a string or a list of strings. It's stored with
    the header, but no output renders it yet.

:::

## Returns

::: {.definition-list}

* `GT`
  - The GT object is returned. This is the same object that the method is called on so that we
    can facilitate method chaining.

:::

## Examples

Let's use a small portion of the [gtcars](data.gtcars.md#great_tables.data.gtcars) dataset to create a table. A header part can be added
to the table with the [tab\_header()](GT.tab_header.md#great_tables.GT.tab_header) method. We'll add a title and the optional subtitle as
well. With the [`md()`](md.md#great_tables.md) helper function, we can make sure the Markdown
formatting is interpreted and transformed.

```{.python .cell-code}
from great_tables import GT, md
from great_tables.data import gtcars

gtcars_mini = gtcars[["mfr", "model", "msrp"]].head(5)

(
    GT(gtcars_mini)
    .tab_header(
        title=md("Data listing from **gtcars**"),
        subtitle=md("`gtcars` is an R dataset")
    )
)
```

*\[Rich HTML output --- view on the documentation site\]*

We can alternatively use the [`html()`](html.md#great_tables.md) helper function to retain HTML
elements in the text.

```{.python .cell-code}
from great_tables import GT, md, html
from great_tables.data import gtcars

gtcars_mini = gtcars[["mfr", "model", "msrp"]].head(5)

(
    GT(gtcars_mini)
    .tab_header(
        title=html("Data listing <strong>gtcars</strong>"),
        subtitle=html("From <span style='color:red;'>gtcars</span>")
    )
)
```

*\[Rich HTML output --- view on the documentation site\]*
