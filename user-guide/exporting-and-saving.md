# Exporting and Saving Tables

Once you have built a table, you need to get it into its final destination. That might be a notebook
cell, a standalone HTML file, a LaTeX document, a Markdown file, a terminal, an image file, or a
Word document, Excel workbook, or PowerPoint slide for a report or presentation. **Great Tables**
provides several export methods to cover these use cases, each with options to control the output
format.

The general principle is: build your table once, export it many ways. The same [GT](../reference/GT.md#great_tables.GT) object can be
displayed interactively, saved as HTML, rendered as LaTeX, captured as an image, or saved as a
document, a spreadsheet, or a slide. This means you don't need to maintain separate table-building
code for different output formats. Your single chain of formatting, styling, and structural methods
produces the canonical table, and the export step simply serializes it for the target medium.

Each route out of a table is a method, and the image and document files are both written by
[gtsave()](../reference/GT.gtsave.md#great_tables.GT.gtsave) (the file's extension picks the format, and with it the route). An image can also
be had as bytes, without a file, from [as\_image()](../reference/GT.as_image.md#great_tables.GT.as_image):

![](d2-1ec167cb6832-light.svg){.light-mode-only .img-fluid fig-alt="D2 diagram"}

![](d2-1ec167cb6832-dark.svg){.dark-mode-only .img-fluid fig-alt="D2 diagram"}

# Displaying Tables

In most notebook environments (Jupyter, Quarto, marimo), simply placing a [GT](../reference/GT.md#great_tables.GT) object as the last
expression in a cell will render the table automatically. However, you can also use the
[show()](../reference/GT.show.md#great_tables.GT.show) method for explicit control over where the table is displayed.

```{.python .cell-code}
from great_tables import GT, data

gt_tbl = (
    GT(data.pl.exibble.head(3).select("num", "char", "currency"))
    .tab_header(title="Example Table", subtitle="A small demonstration")
    .fmt_currency(columns="currency")
    .fmt_number(columns="num", decimals=2)
)

gt_tbl.show()
```

*\[Rich HTML output --- view on the documentation site\]*

The `target=` argument controls the display destination. The available options are:

* `"auto"` (the default): displays inline in a notebook if possible, otherwise opens a browser
  window. When there's no one to look at a browser, the table is printed as text instead: when the
  output isn't a terminal (as when it's written to a log, or read by another program), and when a
  coding agent (Claude Code or Codex) runs the code.
* `"notebook"`: forces inline notebook display.
* `"browser"`: opens the table in your default web browser. This is particularly useful when working
  in the console or when you want to see the full styled output that some IDEs may suppress.
* `"text"`: prints the table as text, with [as\_text()](../reference/GT.as_text.md#great_tables.GT.as_text) (see [Text Output](#text-output)).

The `GT_SHOW_TARGET` environment variable sets where `"auto"` shows tables, to `notebook`,
`browser`, or [text](../reference/style.text.md#great_tables.style.text), which is handy for a machine (or an agent) that should always get the same
one.

```python
# Open in a browser window (useful when running from a script or console)
gt_tbl.show(target="browser")
```

# Saving as Word, Excel, PowerPoint, Typst, and SVG

The [gtsave()](../reference/GT.gtsave.md#great_tables.GT.gtsave) method saves a table as a Word document, an Excel workbook, a PowerPoint
presentation, Typst, RTF, or SVG. These files are written by
[gridwell](https://github.com/rich-iannone/gridwell), which draws the same table, with its
formatting and styles, in each format's own terms (as far as each format allows), with no browser
involved. So each file has a real table of its format in it: a table that can be edited in Word or
PowerPoint, cells of numbers in Excel, and a `#table()` in Typst. Install gridwell with the
`gridwell` extra:

```bash
pip install "great_tables[gridwell]"
```

Here's a table of the pizza sales of 2015, from the [pizzaplace](../reference/data.pizzaplace.md#great_tables.data.pizzaplace) dataset, by type of pizza and
quarter. It has a header, a spanner over the quarters, a column colored by its values, a grand
summary row, and a source note:

```{.python .cell-code}
from functools import partial

import polars as pl
from great_tables import loc, style, vals

sales = (
    data.pl.pizzaplace.with_columns(
        quarter=pl.format("Q{}", pl.col("date").str.to_date().dt.quarter())
    )
    .pivot(on="quarter", index="type", values="price", aggregate_function="sum", sort_columns=True)
    .with_columns(type=pl.col("type").str.to_titlecase(), total=pl.sum_horizontal("^Q.$"))
    .sort("total", descending=True)
)

pizza_tbl = (
    GT(sales, rowname_col="type")
    .tab_header(title="Pizza sales in 2015", subtitle="Revenue by type of pizza and quarter")
    .tab_stubhead(label="Type")
    .tab_spanner(label="Quarter", columns=["Q1", "Q2", "Q3", "Q4"])
    .cols_label(Q1="Jan-Mar", Q2="Apr-Jun", Q3="Jul-Sep", Q4="Oct-Dec", total="Total")
    .cols_width(type="20%", Q1="15%", Q2="15%", Q3="15%", Q4="15%", total="20%")
    .fmt_currency(decimals=0)
    .data_color(columns="total", palette=["#FFF5EB", "#FD8D3C"])
    .grand_summary_rows(
        fns={"All types": pl.col("Q1", "Q2", "Q3", "Q4", "total").sum()},
        fmt=partial(vals.fmt_currency, decimals=0),
    )
    .tab_style(style=style.text(weight="bold"), locations=loc.column_labels(columns="total"))
    .tab_source_note("Source: the pizzaplace dataset of Great Tables.")
)

pizza_tbl
```

*\[Rich HTML output --- view on the documentation site\]*

The file's extension picks the format:

```python
pizza_tbl.gtsave("pizza_sales.docx")  # Word
pizza_tbl.gtsave("pizza_sales.xlsx")  # Excel
pizza_tbl.gtsave("pizza_sales.pptx")  # PowerPoint
pizza_tbl.gtsave("pizza_sales.typ")   # Typst
pizza_tbl.gtsave("pizza_sales.svg")   # SVG
pizza_tbl.gtsave("pizza_sales.rtf")   # RTF
```

Each of those files is shown below as it opens, with a link to download it so that you can open it
yourself. (The pictures of the Word, Excel, and PowerPoint files were made with LibreOffice, and
the one of the Typst file with the Typst compiler.)

## Word

![](../assets/formats/pizza_sales_word.webp){.border .img-fluid fig-alt="The pizza sales table on a page of a Word document: the title and subtitle above a Word table with a full grid of borders, the colored Total column, the All types row, and the source note below it."}

The table is a Word table, which can be edited like any other. The title, subtitle, footnotes, and
source notes are paragraphs with styles of their own (*Title*, *Subtitle*, *footnote text*, and
*Source Note*), so changing one of those styles in Word changes how each of the paragraphs with it
looks. When a table runs over more than one page, its column labels are repeated at the top of each
page.

[Download `pizza_sales.docx`](../assets/formats/pizza_sales.docx)

## Excel

![](../assets/formats/pizza_sales_excel.webp){.border .img-fluid fig-alt="The pizza sales table on an Excel sheet, shown with the sheet's row and column headings: the title and subtitle in rows 1 and 2, the spanner and column labels in rows 3 and 4, the four types of pizza in rows 5 to 8, the All types row in row 9, and the source note below."}

The table is laid out on a sheet, from the title in the first row to the source note in the last,
and the sheet's gridlines are turned off. Each cell of the body holds a number, with a number
format that shows it the way the table does (the cell showing `$54,072` holds `54072`, with the
format `"$"#,##0`), so the values can still be summed, sorted, and charted. Dates and booleans are
kept as dates and booleans in the same way. (The picture shows the sheet's row and column headings,
as Excel does.)

[Download `pizza_sales.xlsx`](../assets/formats/pizza_sales.xlsx)

## PowerPoint

![](../assets/formats/pizza_sales_powerpoint.webp){.border .img-fluid fig-alt="The pizza sales table on a PowerPoint slide: the title and subtitle above a PowerPoint table with the colored Total column and the All types row in bold, and the source note below it."}

The presentation has a slide with the table on it as a PowerPoint table, which can be edited (or
copied onto a slide of your own). The title and subtitle are above the table, and the notes below
it.

[Download `pizza_sales.pptx`](../assets/formats/pizza_sales.pptx)

## Typst

![](../assets/formats/pizza_sales_typst.webp){.border .img-fluid fig-alt="The pizza sales table on a page of a Typst document, set in Typst's default serif font, with rules under the column labels and above the All types row."}

The `.typ` file is a fragment of [Typst](https://typst.app/) markup, built with Typst's `#table()`
function, that's meant to be included in a Typst document:

```typst
#set page(width: 21cm, height: auto, margin: 2.5cm)
#include "pizza_sales.typ"
```

That's the document the picture was made from. A Quarto document rendered to PDF with Typst
(`format: typst`) can include the table the same way, in a raw `{=typst}` block.

[Download `pizza_sales.typ`](../assets/formats/pizza_sales.typ)

## SVG

![](../assets/formats/pizza_sales.svg){.border .img-fluid style="background: #fff; padding: 0.75rem" fig-alt="The pizza sales table as an SVG image, drawn the way the HTML table looks."}

This is the SVG file itself, not a picture of it. An SVG table is a vector image, so it stays sharp
at any size, and its text is kept as text. SVG output is experimental in gridwell for now: it is
valid and has every cell, but its styling may change between gridwell releases. (For now, Safari
draws a line of text that mixes styles, like a label with a footnote mark or a note with a word in
bold, with its letters spread apart.)

[Download `pizza_sales.svg`](../assets/formats/pizza_sales.svg)

## RTF

An RTF (Rich Text Format) file opens in Word and in most other word processors, and RTF is common
in clinical reporting. The table in it looks like the one in the Word document.

[Download `pizza_sales.rtf`](../assets/formats/pizza_sales.rtf)

## Fitting the Page

A Word or RTF page has no room to grow, so it helps to give the table's columns widths. A column
without a width is 1.5 inches wide in Word and RTF, and a table with many such columns can run off
the side of the page (PowerPoint sizes those columns to fit their contents). Percentages in
[cols\_width()](../reference/GT.cols_width.md#great_tables.GT.cols_width) are taken from the width of the text on the page in Word and RTF (6 inches,
which fits both Letter and A4 paper) and from the width of the slide in PowerPoint (9 inches), so
percentages that add up to 100% make the table fill the page or the slide. (In Typst, they're taken
from the width of the text on the page, so the page needs a width, as Typst's pages have unless one
is set to `auto`.) That's why the table above has them:

```python
pizza_tbl.cols_width(type="20%", Q1="15%", Q2="15%", Q3="15%", Q4="15%", total="20%")
```

The image options of [gtsave()](../reference/GT.gtsave.md#great_tables.GT.gtsave) (`zoom=`, `expand=`, and the rest) don't apply to these formats.

# Getting HTML as a String

The [as\_raw\_html()](../reference/GT.as_raw_html.md#great_tables.GT.as_raw_html) method returns the table as an HTML string. This is useful for embedding
tables in web applications, email templates, or custom HTML documents. Body cells that have not been
processed by a `fmt_*()` method are automatically HTML-escaped to prevent cross-site scripting (XSS)
when rendering untrusted data. See the [Formatting Values](formatting-values.md) page for
details on how to include raw HTML in cells using [html()](../reference/html.md#great_tables.md) and [fmt()](../reference/GT.fmt.md#great_tables.GT.fmt).

```{.python .cell-code}
html_str = gt_tbl.as_raw_html()

# Show the first 200 characters to see the structure
print(html_str[:200])
```

```
<div id="yinddimpls" style="padding-left:0px;padding-right:0px;padding-top:10px;padding-bottom:10px;overflow-x:auto;overflow-y:auto;width:auto;height:auto;">
<style>
#yinddimpls table {
          font
```

The method accepts several arguments that control the output format.

## Inline CSS for Email

Email clients typically strip `<style>` blocks, so you need inline CSS for the table to render
correctly. Set `inline_css=True` to move all styles into `style` attributes.

```python
email_html = gt_tbl.as_raw_html(inline_css=True)
```

With inline CSS, your table will render correctly in Gmail, Outlook, and other email clients that
strip external stylesheets.

This matters because most email clients aggressively strip `<style>` blocks and external CSS
references for security reasons. Without inline CSS, your carefully styled table will appear as
plain, unstyled HTML in the recipient's inbox. If you are sharing tables via email (whether through
automated reports or one-off sends), `inline_css=True` is almost always what you want.

## Complete HTML Page

If you need a self-contained HTML document (with `<html>`, `<head>`, and `<body>` tags), set
`make_page=True`.

```python
full_page = gt_tbl.as_raw_html(make_page=True)
```

This wraps the table in a complete HTML document that can be opened directly in any browser without
additional scaffolding. The page's language (its `lang`, which screen readers and translation tools
go by) is the table's locale, so a table made with `GT(df, locale="fr")` gives `<html lang="fr">`.
A table without a locale gives `"en"`.

## Lean HTML for Chat Apps and Models

The `<style>` block that a table has by default holds the rules for every part a table can have,
written with CSS custom properties so that the table follows the page into dark mode. That's about
20 KB, whatever the table. When the HTML is sent somewhere that it has to be small (to a chat app
that shows it in a frame, or to a model that reads it), set `css="lean"`.

```{.python .cell-code}
lean_html = gt_tbl.as_raw_html(css="lean")

len(html_str), len(lean_html)
```

```
(23216, 4863)
```

Lean CSS has only the rules for the parts that this table has, with the values for the table's
mode filled in (a table in the `"auto"` mode is drawn light), and it's minified. It looks the same,
and it still has the CSS that [opt\_css()](../reference/GT.opt_css.md#great_tables.GT.opt_css) adds.

Chat apps show HTML in a sandboxed frame with a strict Content Security Policy, which blocks
anything the HTML would load from elsewhere: a Google Font from [opt\_table\_font()](../reference/GT.opt_table_font.md#great_tables.GT.opt_table_font) falls back
to the next font in the stack, and an image from a URL doesn't show. With `css="lean"`, the method
warns about those. Images from local files are fine, since [fmt\_image()](../reference/GT.fmt_image.md#great_tables.GT.fmt_image) embeds them in the
HTML, as are nanoplots, icons and flags, which are SVG in the HTML.

An interactive table needs all of its CSS, so `css="lean"` doesn't apply to it.

## Writing HTML to a File

The [write\_raw\_html()](../reference/GT.write_raw_html.md#great_tables.GT.write_raw_html) method is a convenience wrapper that writes the HTML output directly to
a file (with UTF-8 encoding by default).

```python
gt_tbl.write_raw_html("my_table.html")
```

It takes the same options as [as\_raw\_html()](../reference/GT.as_raw_html.md#great_tables.GT.as_raw_html) (`inline_css=`, `make_page=`, `all_important=`,
`css=`, and for an interactive table, `runtime=`), so the file can hold an email-ready fragment, a
lean one, or a complete page.

# LaTeX Output

For inclusion in LaTeX documents, the [as\_latex()](../reference/GT.as_latex.md#great_tables.GT.as_latex) method generates a LaTeX fragment containing
the table.

```{.python .cell-code}
latex_str = gt_tbl.as_latex()
print(latex_str)
```

```
\begin{table}
\caption*{
{\large Example Table} \\
{\small A small demonstration}
} 

\fontsize{12.0pt}{14.4pt}\selectfont

\begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}rlr}
\toprule
num & char & currency \\ 
\midrule\addlinespace[2.5pt]
0.11 & apricot & \$49.95 \\
2.22 & banana & \$17.95 \\
33.33 & coconut & \$1.39 \\
\bottomrule
\end{tabular*}

\end{table}
```

The output uses a `tabular` environment by default. For tables that span multiple pages, you can
switch to the `longtable` environment.

```python
long_latex = gt_tbl.as_latex(use_longtable=True)
```

The `tbl_pos=` argument controls the float placement when not using `longtable`. Valid options
include `"!t"` (top), `"!b"` (bottom), `"!h"` (here), and `"!H"` (exactly here, requires the
`float` package).

```python
positioned_latex = gt_tbl.as_latex(tbl_pos="!h")
```

The title and subtitle go in an unnumbered caption. To refer to the table from the text of the
document, give it a `label=`: the caption is then numbered (as in "Table 1: ..."), and
`\ref{tab:results}` in the document gives the table's number.

```python
labeled_latex = gt_tbl.as_latex(label="tab:results")
```

`<i class="callout-icon"></i>`{=html}

Note

LaTeX output is still experimental. Not all table features (such as certain styling options) are
fully supported in the LaTeX renderer; the *Limitations* section of [as\_latex()](../reference/GT.as_latex.md#great_tables.GT.as_latex) lists them.

The LaTeX fragment relies on a few LaTeX packages, so load them in your document's preamble:
`booktabs` is always needed, `caption` is needed for a table with a title, `longtable` is needed
with `use_longtable=True`, and `hyperref` is needed for links from [fmt\_url()](../reference/GT.fmt_url.md#great_tables.GT.fmt_url) or
[fmt\_email()](../reference/GT.fmt_email.md#great_tables.GT.fmt_email). Adding `anyfontsize` lets a font size set with [tab\_options()](../reference/GT.tab_options.md#great_tables.GT.tab_options) be used
exactly:

```latex
\usepackage{booktabs}
\usepackage{caption}
\usepackage{longtable}
\usepackage{hyperref}
\usepackage{anyfontsize}
```

A table shown in a notebook comes with this LaTeX too (as a `longtable`), next to its HTML.
Notebook frontends show the HTML, but a notebook exported to PDF with nbconvert (`jupyter nbconvert --to pdf`) and a Quarto document rendered to PDF use the LaTeX, so the table looks as
[as\_latex()](../reference/GT.as_latex.md#great_tables.GT.as_latex) makes it. A table that [as\_latex()](../reference/GT.as_latex.md#great_tables.GT.as_latex) can't make yet (one with footnotes, for
instance) has only its HTML.

LaTeX output is the bridge between **Great Tables** and the world of academic publishing and
typesetting. If you are writing papers in LaTeX or producing PDF reports via Quarto, this method
lets you bring your Python-built tables into that workflow without manual conversion. You get the
convenience of building tables programmatically in Python with the typographic quality of LaTeX's
table rendering.

# Markdown Output

The [as\_markdown()](../reference/GT.as_markdown.md#great_tables.GT.as_markdown) method writes the table as a GitHub Flavored Markdown table, for a README
or a GitHub issue, a chat with a model, or anywhere else that text is read as Markdown. The values
are written as they're formatted, and the parts of the table that a Markdown table has no place for
go around it: the title and subtitle above it, and the footnotes and source notes after it.

```{.python .cell-code}
print(gt_tbl.as_markdown())
```

```
**Example Table**

*A small demonstration*

|   num | char    | currency |
| ----: | :------ | -------: |
|  0.11 | apricot |   $49.95 |
|  2.22 | banana  |   $17.95 |
| 33.33 | coconut |    $1.39 |
```

Spanners are joined into the column labels beneath them, and row groups are bold rows that start
each group. Summary rows are in bold too. Bold, italic, strikethrough, and code text are kept, and
so are links, but other styles (colors, fills, and borders) aren't.

```{.python .cell-code}
grouped_tbl = (
    GT(
        data.pl.exibble.head(5).select("group", "row", "num", "currency"),
        rowname_col="row",
        groupname_col="group",
    )
    .tab_spanner(label="Values", columns=["num", "currency"])
    .fmt_number(columns="num", decimals=2)
    .fmt_currency(columns="currency")
)

print(grouped_tbl.as_markdown())
```

```
|           | Values: num | Values: currency |
| :-------- | ----------: | ---------------: |
| **grp_a** |             |                  |
| row_1     |        0.11 |           $49.95 |
| row_2     |        2.22 |           $17.95 |
| row_3     |       33.33 |            $1.39 |
| row_4     |      444.40 |       $65,100.00 |
| **grp_b** |             |                  |
| row_5     |    5,550.00 |        $1,325.81 |
```

With `group_style="heading"`, each row group gets a table of its own, under a heading with its
label. `spanners="break"` puts each spanner on a line of its own in the column labels (with `<br>`),
and `notes="footnotes"` writes the footnotes as GFM footnotes (`[^1]`), which GitHub shows as links.
For a long table, `max_rows=` writes only the first rows, followed by a line that says how many
were left out:

```{.python .cell-code}
towny_tbl = GT(data.pl.towny.select("name", "population_2021")).fmt_integer()

print(towny_tbl.as_markdown(max_rows=5))
```

```
| name                | population_2021 |
| :------------------ | --------------: |
| Addington Highlands |           2,534 |
| Adelaide Metcalfe   |           3,011 |
| Adjala-Tosorontio   |          10,989 |
| Admaston/Bromley    |           2,995 |
| Ajax                |         126,666 |

… and 409 more rows.
```

Text in the table is escaped, so a `|`, a `*`, or an HTML tag in a cell is shown as it's written
rather than read as Markdown.

## Reading the Markdown Back

A Markdown table can't hold everything a GT table has (its column ids, its stub, or which of its
labels are spanners), but with `directives=True` the table is written with a directive: a
`<!-- gt: ... -->` comment right before it, which isn't shown when the Markdown is rendered. The
directive holds the rest as JSON, so that [from\_markdown()](../reference/GT.from_markdown.md#great_tables.GT.from_markdown) can make the same table from the
Markdown:

```{.python .cell-code}
grouped_md = grouped_tbl.tab_header(title="A Few Rows of exibble").as_markdown(directives=True)

print(grouped_md)
```

```
**A Few Rows of exibble**

<!-- gt: {"spec": "great_tables/1", "columns": ["row", "num", "currency"], "gt": {"rowname_col": "row", "groupname_col": "group"}, "groups": [0, 5], "calls": [["tab_header", {"title": "A Few Rows of exibble"}], ["tab_spanner", {"label": "Values", "columns": ["num", "currency"]}]]} -->
|           | Values: num | Values: currency |
| :-------- | ----------: | ---------------: |
| **grp_a** |             |                  |
| row_1     |        0.11 |           $49.95 |
| row_2     |        2.22 |           $17.95 |
| row_3     |       33.33 |            $1.39 |
| row_4     |      444.40 |       $65,100.00 |
| **grp_b** |             |                  |
| row_5     |    5,550.00 |        $1,325.81 |
```

```{.python .cell-code}
GT.from_markdown(grouped_md)
```

*\[Rich HTML output --- view on the documentation site\]*

The values are read as they're written, so the table has its formatted values (and its columns can
still be formatted further). [GT.from\_markdown()](../reference/GT.from_markdown.md#great_tables.GT.from_markdown) reads any Markdown table, with or without a
directive. A model can write the directive too, which is a short way for it to give a table a title,
spanners, row groups, and footnotes; the [from\_markdown()](../reference/GT.from_markdown.md#great_tables.GT.from_markdown) reference page lists what a
directive can have.

# Text Output

The [as\_text()](../reference/GT.as_text.md#great_tables.GT.as_text) method draws the table as text, as a grid of its cells with the title above it
and the notes below it. It's what `print()` shows for a table, so printing a table is the quickest
way to look at it in a terminal, and it's what [show()](../reference/GT.show.md#great_tables.GT.show) prints when no one is there to see a
browser:

```{.python .cell-code}
print(gt_tbl)
```

```
Example Table
A small demonstration
┌────────────┬────────────┬────────────┐
│        num │ char       │   currency │
├────────────┼────────────┼────────────┤
│       0.11 │ apricot    │     $49.95 │
│       2.22 │ banana     │     $17.95 │
│      33.33 │ coconut    │      $1.39 │
└────────────┴────────────┴────────────┘
```

Columns are narrowed to fit the terminal's width (or 100 characters, when the output isn't a
terminal), and `width=` sets the width instead. In a terminal, the column labels are in bold and
styled text has its colors; `color=False` leaves the escape codes that do that out (as `print()`
does), and `box=False` draws the lines with ASCII characters only:

```{.python .cell-code}
print(gt_tbl.as_text(box=False))
```

```
Example Table
A small demonstration
+------------+------------+------------+
|        num | char       |   currency |
+------------+------------+------------+
|       0.11 | apricot    |     $49.95 |
|       2.22 | banana     |     $17.95 |
|      33.33 | coconut    |      $1.39 |
+------------+------------+------------+
```

The text is drawn by gridwell, so [as\_text()](../reference/GT.as_text.md#great_tables.GT.as_text) needs it (`pip install "great_tables[gridwell]"`).
Without it, the table is written as Markdown instead, with [as\_markdown()](../reference/GT.as_markdown.md#great_tables.GT.as_markdown).

# Saving as an Image

The [gtsave()](../reference/GT.gtsave.md#great_tables.GT.gtsave) method also renders your table as a high-quality image file. It supports PNG,
JPEG, WebP, AVIF, and PDF formats. Under the hood, it uses the `nokap` package to drive a headless
Chrome browser for pixel-perfect rendering.

```python
gt_tbl.gtsave("my_table.png")
```

The output format is determined by the file extension (a file name without one is saved as PNG).
The supported formats are:

* `.png` for lossless raster images (great for reports and presentations)
* `.pdf` for vector output (ideal for print and LaTeX inclusion)
* `.jpeg` or `.jpg` for compressed raster images
* `.webp` for efficient web-optimized images
* `.avif` for web images that are often smaller still than WebP

Chrome can't make AVIF images itself, so for `.avif` the table is captured as a PNG and converted
with [Pillow](https://python-pillow.github.io), which needs version 11.3 or later
(`pip install "Pillow>=11.3"`).

## Controlling Image Quality

The `zoom=` argument controls the resolution of raster outputs. The default value of `2.0` produces
retina-quality images. Increase it for even higher resolution, or decrease it for smaller file
sizes.

```python
# High-resolution image for print
gt_tbl.gtsave("high_res.png", zoom=4.0)

# Standard resolution for web
gt_tbl.gtsave("standard.png", zoom=1.0)
```

A `zoom=4.0` value produces an image with twice the resolution of the default, which is ideal for
print materials where crisp text is essential. The `zoom=` setting doesn't apply to PDF output,
which is already vector-based.

## Padding Around the Table

The `expand=` argument adds padding (in pixels) around the captured table element (the default is
`5`). You can provide a single integer for uniform padding or a tuple of four values for
`(top, right, bottom, left)`.

```python
# Uniform padding
gt_tbl.gtsave("padded.png", expand=20)

# Asymmetric padding
gt_tbl.gtsave("asymmetric.png", expand=(10, 20, 10, 20))
```

Adding padding is especially useful when the saved image will be placed on a colored background or
inside a slide layout where the table edge needs breathing room.

## Viewport Dimensions

The `vwidth=` and `vheight=` arguments set the virtual viewport size. This can affect how responsive
table layouts are rendered (the defaults are `992` and `744` pixels).

```python
gt_tbl.gtsave("wide_viewport.png", vwidth=1200)
```

A wider viewport can prevent the table from wrapping or truncating columns, while a narrower one can
test how the table responds to constrained width.

## Rendering Delay

Some tables with custom fonts or dynamic content may need a short delay after page load before the
screenshot is taken. The `delay=` argument (in seconds, defaulting to `0.2`) controls this wait
time.

```python
gt_tbl.gtsave("with_delay.png", delay=0.5)
```

## Limiting the Image Size

The `max_size=` argument sets the largest width or height of the image, in pixels. A table that
would be bigger is drawn smaller, keeping its proportions, rather than shrunk afterward, so its text
stays sharp. This is handy for a long table, whose image at `zoom=2.0` can be thousands of pixels
tall.

```python
gt_tbl.gtsave("at_most_1200px.png", max_size=1200)
```

## Using Your Own Browser

Each call of [gtsave()](../reference/GT.gtsave.md#great_tables.GT.gtsave) uses a browser that `nokap` starts the first time it's needed and
keeps running. To control the browser yourself (to choose which Chrome is used, say, or to close it
when you're done), start one with `nokap.Renderer()` and pass it as `renderer=`:

```python
import nokap

with nokap.Renderer() as renderer:
    for name, table in tables.items():
        table.gtsave(f"{name}.png", renderer=renderer)
```

The browser is closed at the end of the `with` block.

## Without a Browser

Where no browser can run (in some sandboxes, say, or on a server without Chrome), a PNG image can
still be made. [gridwell](https://github.com/rich-iannone/gridwell) draws it from the table's
gridwell IR (see [as\_gridwell()](../reference/GT.as_gridwell.md#great_tables.GT.as_gridwell)) once it's installed (`pip install "great_tables[gridwell]"`,
with a gridwell that writes PNG images). By default (`engine="auto"`), [gtsave()](../reference/GT.gtsave.md#great_tables.GT.gtsave) (and
[as\_image()](../reference/GT.as_image.md#great_tables.GT.as_image), below) uses the browser, and gridwell only when no browser is found or one
doesn't start. gridwell lays out and draws the table itself, so its image can differ from the
browser's in its layout and fonts. When it's used this way, [gtsave()](../reference/GT.gtsave.md#great_tables.GT.gtsave) warns, and [as\_image()](../reference/GT.as_image.md#great_tables.GT.as_image)
says so in the image's `diagnostics`.

To draw with gridwell from the start, and without the warning, pass `engine="gridwell"`. With
`engine="browser"`, only the browser is used, and an error is raised without one.

```python
gt_tbl.gtsave("no_browser.png", engine="gridwell")
```

gridwell draws PNG images only (and AVIF images, from a PNG), and of the image options it uses
`expand=`, `zoom=` and `max_size=`. A JPEG, WebP or PDF file still needs the browser.

## Getting the Image Without a File

To use the image in Python rather than save it, call [as\_image()](../reference/GT.as_image.md#great_tables.GT.as_image). It takes the same
arguments as [gtsave()](../reference/GT.gtsave.md#great_tables.GT.gtsave) (with `format=` in place of a file name) and returns a [TableImage](../reference/TableImage.md#great_tables.TableImage)
(a `nokap` `Capture`), which holds the image's bytes and describes them:

```python
cap = gt_tbl.as_image()

cap.data  # the PNG's bytes
cap.width, cap.height  # its size, in pixels
cap.mime_type  # "image/png"
cap.alt_text  # the table in words, for the image's alternative text
```

The alternative text is the table's description from [describe()](../reference/GT.describe.md#great_tables.GT.describe), which says what the table
is, how big it is, and what its columns and rows are, so that someone who can't see the image knows
what it shows. For this table, it's:

```{.python .cell-code}
gt_tbl.describe()
```

```
'Example Table. A small demonstration. A table with 3 rows and 3 columns: num, char, and currency.'
```

Pass `alt_text=` to [as\_image()](../reference/GT.as_image.md#great_tables.GT.as_image) to give the image a description of your own.

The image is what a web app returns as a response, or what goes in an email or a web page as a data
URL, with the alternative text in `alt=` (escaped, as it's plain text):

```python
import html

img = f'<img src="{cap.data_url()}" alt="{html.escape(cap.alt_text)}">'
```

It's also how a table is shown to a vision model, such as Claude or GPT, in a chat message. For
that, `zoom=1` is usually enough (the text is still legible, and the image costs about a quarter of
the tokens), and `max_size=1568` keeps a long table within the size that models scale images down
to:

```python
cap = gt_tbl.as_image(zoom=1, max_size=1568)

image_block = {
    "type": "image",
    "source": {"type": "base64", "media_type": cap.mime_type, "data": cap.base64()},
}
```

The `format=` argument can be `"png"` (the default), `"jpeg"`, `"webp"`, or `"pdf"`. For an AVIF
image, save it with [gtsave()](../reference/GT.gtsave.md#great_tables.GT.gtsave).

`<i class="callout-icon"></i>`{=html}

Note

For images and PDF, the [gtsave()](../reference/GT.gtsave.md#great_tables.GT.gtsave) and [as\_image()](../reference/GT.as_image.md#great_tables.GT.as_image) methods require the `nokap` package and a
Chrome or Chromium browser to be installed on your system. Without a browser, a PNG image can be
drawn by gridwell instead (see [Without a Browser](#without-a-browser)).

# Choosing the Right Export Method

The following table summarizes when to use each export approach:

*\[Rich HTML output --- view on the documentation site\]*

Each export method preserves the styling, formatting, and structural components you have built into
your table. Choose the method that matches your final output medium, and your carefully crafted
table will look great wherever it lands. The next page,
[Extending Great Tables](extensions.md), shows how to write functions of your own that add to
what a table can do.
