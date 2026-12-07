# GT.tab_header()

Add a table header.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_heading.py#L12-L102)

``` python
GT.tab_header(
    title,
    subtitle=None,
    preheader=None,
)
```

A title tells the reader what a table is about before they look at a single value, and a subtitle can add the details that don't fit in the title, like the time period, the units, or the population covered. The [tab_header()](../reference/GT.tab_header.md#great_tables.GT.tab_header) method adds both as the table's header, the part that sits above the column labels.

The `title=` is required and `subtitle=` is optional. Plain strings are shown as they are, so any characters that would be markup are escaped (`"A<b"` shows as "A\<b"). To use Markdown or HTML, wrap the text in [`md()`](../reference/md.md#great_tables.md) or [`html()`](../reference/html.md#great_tables.md), as in `md("Data from **gtcars**")`. A table has one header, so a later call to [tab_header()](../reference/GT.tab_header.md#great_tables.GT.tab_header) replaces the title and subtitle set before. In HTML output, the header is part of the table itself; in LaTeX output from [`as_latex()`](../reference/GT.as_latex.md#great_tables.GT.as_latex), it becomes the table's caption.

The header can be styled with [`tab_style()`](../reference/GT.tab_style.md#great_tables.GT.tab_style) and the [`loc.header()`](../reference/loc.header.md#great_tables.loc.header), [`loc.title()`](../reference/loc.title.md#great_tables.loc.title) and [`loc.subtitle()`](../reference/loc.subtitle.md#great_tables.loc.subtitle) locations, and its alignment (centered by default) is set with [`opt_align_table_header()`](../reference/GT.opt_align_table_header.md#great_tables.GT.opt_align_table_header). To remove the header again, use [`rm_header()`](../reference/GT.rm_header.md#great_tables.GT.rm_header). The User Guide has more on this in [Adding a Table Header](../user-guide/header-footer-stub.md#adding-a-table-header).

## Parameters

`title: str | Text`  
Text to be used in the table title. We can elect to use the [`md()`](../reference/md.md#great_tables.md) and [`html()`](../reference/html.md#great_tables.md) helper functions to style the text as Markdown or to retain HTML elements in the text.

`subtitle: str | Text | None = None`  
Text to be used in the table subtitle. We can elect to use the [`md()`](../reference/md.md#great_tables.md) and [`html()`](../reference/html.md#great_tables.md) helper functions to style the text as Markdown or to retain HTML elements in the text.

`preheader: str | list[str] | None = None`  
Optional preheader content, supplied as a string or a list of strings. It's stored with the header, but no output renders it yet.

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Examples

Let's use a small portion of the [gtcars](../reference/data.gtcars.md#great_tables.data.gtcars) dataset to create a table. A header part can be added to the table with the [tab_header()](../reference/GT.tab_header.md#great_tables.GT.tab_header) method. We'll add a title and the optional subtitle as well. With the [`md()`](../reference/md.md#great_tables.md) helper function, we can make sure the Markdown formatting is interpreted and transformed.

``` python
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

| Data listing from **gtcars** |              |          |
|------------------------------|--------------|----------|
| `gtcars` is an R dataset     |              |          |
| mfr                          | model        | msrp     |
| Ford                         | GT           | 447000.0 |
| Ferrari                      | 458 Speciale | 291744.0 |
| Ferrari                      | 458 Spider   | 263553.0 |
| Ferrari                      | 458 Italia   | 233509.0 |
| Ferrari                      | 488 GTB      | 245400.0 |

We can alternatively use the [`html()`](../reference/html.md#great_tables.md) helper function to retain HTML elements in the text.

``` python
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

| Data listing **gtcars** |              |          |
|-------------------------|--------------|----------|
| From gtcars             |              |          |
| mfr                     | model        | msrp     |
| Ford                    | GT           | 447000.0 |
| Ferrari                 | 458 Speciale | 291744.0 |
| Ferrari                 | 458 Spider   | 263553.0 |
| Ferrari                 | 458 Italia   | 233509.0 |
| Ferrari                 | 488 GTB      | 245400.0 |
