# Supported Environments

A table made with **Great Tables** is HTML, so it can be shown anywhere that HTML is: notebooks,
editors, Quarto documents, web pages, and apps. Each of these shows HTML in its own way, though, and
a few of them change how a table looks or what it can do. This page goes through the places you're
likely to use Great Tables and shows what a table looks like in each.

You don't need to tell Great Tables where it is: it finds out when it writes the table's HTML, and
adjusts it where that's needed. What differs from one place to the next is mostly whether the
table's styles reach it, whether it can be light or dark, and whether an interactive table's script
can run.

Every picture on this page shows the same table, made with this code:

```{.python .cell-code}
from great_tables import GT, data

cars = data.pl.gtcars.select("mfr", "model", "year", "hp", "msrp").head(5)

gt_cars = (
    GT(cars, rowname_col="model")
    .tab_header(title="Five Supercars", subtitle="From the gtcars dataset")
    .cols_label(mfr="Make", year="Year", hp="Horsepower", msrp="Price")
    .fmt_integer("hp")
    .fmt_currency("msrp", decimals=0)
    .data_color("msrp", palette="Blues")
)

gt_cars
```

*\[Rich HTML output --- view on the documentation site\]*

In a notebook, a table is shown when it's the last value of a cell, as it is here.

# At a Glance

| Environment                                                    | Light and dark                             | Good to know                                                                             |
| -------------------------------------------------------------- | ------------------------------------------ | ---------------------------------------------------------------------------------------- |
| [JupyterLab and Notebook 7](#jupyterlab-and-notebook-7)        | Follows the JupyterLab theme               | Saved outputs show without their CSS until they're run again, or the notebook is trusted |
| [VS Code](#vs-code)                                            | Follows the VS Code theme                  | The table's CSS is made `!important`, so the editor's CSS doesn't restyle it             |
| [Positron](#positron)                                          | Follows the color scheme of its frame      | The table is written as a page of its own                                                |
| [Google Colab](#google-colab)                                  | Light                                      | Each cell's output is in a frame of its own                                              |
| [Databricks](#databricks)                                      | Light                                      |                                                                                          |
| [marimo](#marimo)                                              | Follows the marimo theme                   | Interactive tables are in frames of their own                                            |
| [Quarto](#quarto)                                              | Follows the page's light/dark toggle       | Formats other than HTML get the light table, with literal colors                         |
| [GitHub's notebook preview](#github-and-other-static-previews) | Light                                      | The table's CSS and scripts are removed                                                  |
| [A Python console or script](#a-python-console-or-a-script)    | Follows the system setting, in the browser | [show()](../reference/GT.show.md#great_tables.GT.show) opens the table in a browser      |

Light and dark mode is covered in full in
[Dark Mode and Web Pages](dark-mode-and-web-pages.md).

# JupyterLab and Notebook 7

In JupyterLab and in Notebook 7 (which is built on JupyterLab), a table is shown in the cell's
output, with all of its styles. It follows the JupyterLab theme, so the table is dark when you
switch to JupyterLab Dark (in the *Settings* menu, under *Theme*).

![A notebook in JupyterLab with the code for the five supercars table in a cell, and the table under it: a title and subtitle, the column labels Make, Year, Horsepower and Price, five rows of cars, and the Price column filled in shades of blue.](../assets/environments/jupyterlab.webp){.border .light-content .img-fluid}
![A notebook in JupyterLab, in its dark theme, with the code for the five supercars table in a cell, and the table under it, also dark, with the Price column filled in shades of blue.](../assets/environments/jupyterlab-dark.webp){.border .dark-content .img-fluid}

Notebook 7 shows the table the same way:

![](../assets/environments/notebook.webp){.border .img-fluid fig-alt="A notebook in Jupyter Notebook 7 with the code for the five supercars table in a cell, and the table under it."}

Interactive tables (from [opt\_interactive()](../reference/GT.opt_interactive.md#great_tables.GT.opt_interactive) or [GTI()](../reference/GTI.md#great_tables.GTI)) work here too, and tables in different
cells can be linked, since all the outputs of a notebook share one page. A notebook exported to HTML
with `jupyter nbconvert` keeps its tables as they were shown, and they follow the theme of the
exported page.

## Notebooks You Didn't Run

Jupyter doesn't trust HTML that it didn't make itself. When you open a notebook whose outputs were
saved by someone else (or on another computer) without running it, Jupyter removes the `<style>`
and `<script>` elements from those outputs. The table is still there, but it looks like a plain
HTML table, styled by JupyterLab, and an interactive table shows only its first page. Colors set on
cells, like those from [data\_color()](../reference/GT.data_color.md#great_tables.GT.data_color), are kept, as they're written on the cells themselves.

![](../assets/environments/jupyterlab-untrusted.webp){.border .img-fluid fig-alt="The five supercars table in a notebook that was opened without running it: the title, subtitle, and column labels are plain text, the row labels are bold and right-aligned, the rows are striped gray, and only the blue fills of the Price column remain."}

Running the cell again shows the table as it should be. You can also trust the notebook, with
*Trust Notebook* in the command palette (or `jupyter trust notebook.ipynb` in a terminal), which
shows its saved outputs in full.

# VS Code

In a notebook in VS Code, a table is shown in the cell's output. VS Code's notebook CSS styles
tables of its own accord, so Great Tables marks the table's CSS as `!important` there, which keeps
the table looking as it should. The table follows the VS Code theme, light or dark, and interactive
tables work.

If you're using a script in VS Code rather than a notebook, use [show()](../reference/GT.show.md#great_tables.GT.show) (see
[A Python Console or a Script](#a-python-console-or-a-script)).

# Positron

In Positron, the table's HTML is written as a page of its own, with `!important` CSS (as in VS
Code). The pages that Great Tables makes declare the `light dark` color scheme, so the table is
light or dark as the frame that Positron shows it in is.

# Google Colab

Colab shows a table in the cell's output, and interactive tables work. Colab doesn't tell a page
which theme it has, so a table there is light, even when Colab is in its dark theme. To have dark
tables in Colab, use [opt\_theme()](../reference/GT.opt_theme.md#great_tables.GT.opt_theme) with `mode="dark"` (see
[Dark Mode and Web Pages](dark-mode-and-web-pages.md)).

Colab shows each cell's output in a frame of its own. Something in one cell's output can't reach
into another's, so CSS shared from another cell (with [shared\_css()](../reference/shared_css.md#great_tables.shared_css)) doesn't style the tables,
and [GTI](../reference/GTI.md#great_tables.GTI) tables in different cells can't be linked (see [GTI Tables](gti-tables.md)).

# Databricks

In a Databricks notebook, a table is shown in the cell's output. As in Colab, the notebook gives no
sign of its theme, so the table is light. Use [opt\_theme()](../reference/GT.opt_theme.md#great_tables.GT.opt_theme) with `mode="dark"` for dark tables.

# marimo

In marimo, a table is shown in the cell's output, as in a Jupyter notebook. It follows the marimo
theme, light or dark.

![A marimo notebook with the code for the five supercars table in a cell, and the table under it.](../assets/environments/marimo.webp){.border .light-content .img-fluid}
![A marimo notebook in its dark theme, with the code for the five supercars table in a cell, and the table under it, also dark.](../assets/environments/marimo-dark.webp){.border .dark-content .img-fluid}

marimo shows an interactive table in a frame of its own, as it has a script. To use what a reader
does with an interactive table (its rows, its selection) in other cells, show it as a marimo UI
element, with `mo_gti()` (see [GTI in Python and
Apps](./29-gti-in-python-and-apps.md#using-the-table-in-a-marimo-notebook-or-app)).

# Quarto

In a Quarto document rendered to HTML, a table is placed directly in the page. It follows the page's
light/dark toggle, when the document has a dark theme. The table below is in a document with
`theme: {light: flatly, dark: darkly}` and `echo: false`:

![A Quarto document titled A Quarto Report, with a sentence of text and the five supercars table under it.](../assets/environments/quarto.webp){.border .light-content .img-fluid}
![The same Quarto document, switched to its dark theme with its toggle, and the five supercars table, also dark.](../assets/environments/quarto-dark.webp){.border .dark-content .img-fluid}

Quarto processes the HTML tables in a document, which can change how a table looks. Set
`html-table-processing: none` in a document's front matter to turn this off (as this User Guide
does), or [tab\_options()](../reference/GT.tab_options.md#great_tables.GT.tab_options) with `quarto_disable_processing=True` for one table. Great Tables
warns you when a table's column widths, set with [cols\_width()](../reference/GT.cols_width.md#great_tables.GT.cols_width), could be changed by it.

In a format other than HTML (such as PDF or Word), a table is written with literal colors, so it's
always light. For Typst output, a table saved with [gtsave()](../reference/GT.gtsave.md#great_tables.GT.gtsave) can be included in a raw
`{=typst}` block (see [Exporting and Saving Tables](exporting-and-saving.md)).

# GitHub and Other Static Previews

GitHub shows a notebook's saved outputs when you view the notebook on its site, but it removes their
`<style>` and `<script>` elements. As in a notebook you didn't run, the table looks like a plain
HTML table, with GitHub's own table styles, and an interactive table shows only its first page.
Colors set on cells are kept.

If you want a table to look right in a preview like this, show it with its CSS written on its
elements, with `as_raw_html(inline_css=True)`:

```python
from IPython.display import HTML

HTML(gt_cars.as_raw_html(inline_css=True))
```

This works in a notebook you didn't run, too. It's the HTML that email takes, so the table is
always light, and it can't be interactive (see
[Dark Mode and Web Pages](dark-mode-and-web-pages.md)).

# A Python Console or a Script

A Python console, IPython in a terminal, or a script has nowhere to draw a table. Use
[show()](../reference/GT.show.md#great_tables.GT.show) there to open the table in your web browser, as a page of its own. The page follows
your system's light or dark setting.

```python
gt_cars.show()
```

In a notebook, [show()](../reference/GT.show.md#great_tables.GT.show) shows the table in the cell's output, so one cell can show more than
one table. To save a table instead, use [write\_raw\_html()](../reference/GT.write_raw_html.md#great_tables.GT.write_raw_html) for an HTML file, or
[gtsave()](../reference/GT.gtsave.md#great_tables.GT.gtsave) for an image, a PDF, or a document (see
[Exporting and Saving Tables](exporting-and-saving.md)).

# Apps

A table can also be shown in an app made with Shiny, Streamlit, Panel, or Solara, or in a page
that a web framework (such as Flask, Django, or FastHTML) makes. Each of these is covered in
[GTI in Python and Apps](gti-in-python-and-apps.md).

The next page, [Header, Footer, and Stub](header-footer-stub.md), starts building tables with
the parts that a table is made of.
