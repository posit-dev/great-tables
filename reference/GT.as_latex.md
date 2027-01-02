# GT.as\_latex()

Output a GT object as LaTeX

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_export.py#L464-L615)

```python
GT.as_latex(
    use_longtable=False,
    tbl_pos=None,
    label=None,
)
```

A table for a paper, a thesis or a PDF report is often typeset with LaTeX, and making it by
hand means escaping every `&` and `%` and lining up every column again whenever the data
changes. The [as\_latex()](GT.as_latex.md#great_tables.GT.as_latex) method gives the table as LaTeX code, in a string, to put in a LaTeX
document (with `\input{}`, or by writing it into the document's source).

The code is a fragment, not a whole document: a `table` float holding a `booktabs` tabular
(with `\toprule`, `\midrule` and `\bottomrule`), with the title and subtitle in a
`\caption*{}` and the source notes below. With `use_longtable=True`, it's a `longtable`
instead, which can break across pages. With a `label=`, the caption is numbered (as in "Table
1: ...") and the document can refer to the table with `\ref{}`. The cell values are formatted
as they are for HTML, and the characters that LaTeX treats specially are escaped, while
Markdown text from [`md()`](md.md#great_tables.md) becomes the matching LaTeX.

Not everything in an HTML table reaches LaTeX: styles and most options are left out, and a few
methods raise an error (see *Limitations* below). For other formats, see
[`as_raw_html()`](GT.as_raw_html.md#great_tables.GT.as_raw_html) and
[`as_gridwell()`](GT.as_gridwell.md#great_tables.GT.as_gridwell), and the User Guide has more on this in
[LaTeX Output](../user-guide/exporting-and-saving.md#latex-output).

`<i class="callout-icon"></i>`{=html}

Warning

[as\_latex()](GT.as_latex.md#great_tables.GT.as_latex) is still experimental.

## Parameters

::: {.definition-list}

* `use_longtable: bool = False`
  - An option to use the `longtable` environment in LaTeX output. This is useful for tables that
    span multiple pages and don't require precise positioning.
* `tbl_pos: str | None = None`
  - The position of the table in the LaTeX output when `use_longtable=False`. Valid values for
    positioning include `"!t"` (top of page), `"!b"` (bottom of the page), `"!h"` (here),
    `"!p"` (on a separate page), and `"!H"` (exactly here). If a value is not provided then the
    table will be placed at the top of the page; if in the Quarto render then the table
    positioning option will be ignored in favor of any setting within the Quarto rendering
    environment.
* `label: str | None = None`
  - A label for the table, such as `"tab:cars"`, so that the document can refer to it with
    `\ref{tab:cars}`. The title then goes in a numbered `\caption{}` (followed by
    `\label{tab:cars}`) instead of the unnumbered `\caption*{}`. It's set at the size of the
    caption's "Table 1:" rather than larger, and the list of tables shows the title without the
    subtitle. The table needs a title (from [`tab_header()`](GT.tab_header.md#great_tables.GT.tab_header)) to
    be numbered, and the label can't contain the characters `\`, `{`, `}`, `%` or `#`.

:::

## Returns

::: {.definition-list}

* `str`
  - A LaTeX fragment that contains the table.

:::

## Latex Packages

The LaTeX fragment uses commands from these packages, which need to be loaded in the
document's preamble:

* `booktabs` (always)
* `caption`, if the table has a title (without it, a `table` float's `\caption*{}` is set as
  "Table 1: \*" above the title, and with `label=`, a subtitle runs onto the title's line)
* `longtable`, with `use_longtable=True`
* `array`, if a column has a width set with [`cols_width()`](GT.cols_width.md#great_tables.GT.cols_width)
* `hyperref`, if the table has links from [`fmt_url()`](GT.fmt_url.md#great_tables.GT.fmt_url) or
  [`fmt_email()`](GT.fmt_email.md#great_tables.GT.fmt_email)
* `anyfontsize` (optional), so that a `table_font_size=` set with [tab\_options()](GT.tab_options.md#great_tables.GT.tab_options) is used at
  exactly that size rather than the nearest available one

For example, `\usepackage{booktabs}` and `\usepackage{longtable}`. Some currency symbols
(e.g., `"₹"` for `"INR"`) need XeLaTeX or LuaLaTeX rather than pdfLaTeX (see
[`fmt_currency()`](GT.fmt_currency.md#great_tables.GT.fmt_currency)).

## Limitations

The [as\_latex()](GT.as_latex.md#great_tables.GT.as_latex) method is still experimental and has some limitations. The following
functionality that is supported in HTML output tables is not currently supported in LaTeX
output tables:

* footnotes (via the [tab\_footnote()](GT.tab_footnote.md#great_tables.GT.tab_footnote) method), which raise an error
* the [fmt\_nanoplot()](GT.fmt_nanoplot.md#great_tables.GT.fmt_nanoplot) method, which raises an error
* the [`fmt_image()`](GT.fmt_image.md#great_tables.GT.fmt_image), [fmt\_flag()](GT.fmt_flag.md#great_tables.GT.fmt_flag), and [fmt\_icon()](GT.fmt_icon.md#great_tables.GT.fmt_icon) methods,
  which issue a warning and leave the cell values unformatted
* styles, whether set with the [tab\_style()](GT.tab_style.md#great_tables.GT.tab_style) or [data\_color()](GT.data_color.md#great_tables.GT.data_color) methods (a warning is issued
  and the table is rendered without them)
* most options in the [tab\_options()](GT.tab_options.md#great_tables.GT.tab_options) method, particularly those that are specific to styling
  text, borders, or adding fill colors to cells (the ones that are used are `table_width=`,
  `table_font_size=`, `stub_indent_length=`, and `row_group_as_column=`), and so also the
  `opt_*()` methods that set them, such as [opt\_stylize()](GT.opt_stylize.md#great_tables.GT.opt_stylize)
* interactive tables (via the [opt\_interactive()](GT.opt_interactive.md#great_tables.GT.opt_interactive) method), which are rendered as static
  tables

As development continues, we will work to expand the capabilities of the [as\_latex()](GT.as_latex.md#great_tables.GT.as_latex) method to
reduce these limitations and more clearly document what is and is not supported.

## Examples

Let's use a subset of the [gtcars](data.gtcars.md#great_tables.data.gtcars) dataset to create a new table.

```{.python .cell-code}
from great_tables import GT, data
from great_tables.data import gtcars
import polars as pl

gtcars_mini = (
    data.pl.gtcars
    .select(["mfr", "model", "msrp"])
    .head(5)
)

gt_tbl = (
    GT(gtcars_mini)
    .tab_header(
        title="Data Listing from the gtcars Dataset",
        subtitle="Only five rows from the dataset are shown here."
    )
    .fmt_currency(columns="msrp")
)

gt_tbl
```

*\[Rich HTML output --- view on the documentation site\]*

Now we can return the table as string of LaTeX code using the [as\_latex()](GT.as_latex.md#great_tables.GT.as_latex) method.

```{.python .cell-code}
gt_tbl.as_latex()
```

```
'\\begin{table}\n\\caption*{\n{\\large Data Listing from the gtcars Dataset} \\\\\n{\\small Only five rows from the dataset are shown here.}\n} \n\n\\fontsize{12.0pt}{14.4pt}\\selectfont\n\n\\begin{tabular*}{\\linewidth}{@{\\extracolsep{\\fill}}llr}\n\\toprule\nmfr & model & msrp \\\\ \n\\midrule\\addlinespace[2.5pt]\nFord & GT & \\$447,000.00 \\\\\nFerrari & 458 Speciale & \\$291,744.00 \\\\\nFerrari & 458 Spider & \\$263,553.00 \\\\\nFerrari & 458 Italia & \\$233,509.00 \\\\\nFerrari & 488 GTB & \\$245,400.00 \\\\\n\\bottomrule\n\\end{tabular*}\n\n\\end{table}\n'
```

The LaTeX string contains the code just for the table (it's not a complete LaTeX document).
This output can be useful for embedding a GT table in an existing LaTeX document.

To refer to the table from the document's text, give it a label. The caption is then numbered,
and `\ref{tab:cars}` in the document gives the table's number.

```{.python .cell-code}
print(gt_tbl.as_latex(label="tab:cars"))
```

```
\begin{table}
\caption[{Data Listing from the gtcars Dataset}]{Data Listing from the gtcars Dataset \\ {\small Only five rows from the dataset are shown here.}}\label{tab:cars} 

\fontsize{12.0pt}{14.4pt}\selectfont

\begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}llr}
\toprule
mfr & model & msrp \\ 
\midrule\addlinespace[2.5pt]
Ford & GT & \$447,000.00 \\
Ferrari & 458 Speciale & \$291,744.00 \\
Ferrari & 458 Spider & \$263,553.00 \\
Ferrari & 458 Italia & \$233,509.00 \\
Ferrari & 488 GTB & \$245,400.00 \\
\bottomrule
\end{tabular*}

\end{table}
```
