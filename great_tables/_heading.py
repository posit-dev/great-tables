from __future__ import annotations

from typing import TYPE_CHECKING

from ._gt_data import Heading

if TYPE_CHECKING:
    from ._text import Text
    from ._types import GTSelf


def tab_header(
    self: GTSelf,
    title: str | Text,
    subtitle: str | Text | None = None,
    preheader: str | list[str] | None = None,
) -> GTSelf:
    """
    Add a table header.

    A title tells the reader what a table is about before they look at a single value, and a
    subtitle can add the details that don't fit in the title, like the time period, the units, or
    the population covered. The `tab_header()` method adds both as the table's header, the part
    that sits above the column labels.

    The `title=` is required and `subtitle=` is optional. Plain strings are shown as they are, so
    any characters that would be markup are escaped (`"A<b"` shows as "A<b"). To use Markdown or
    HTML, wrap the text in [`md()`](`great_tables.md`) or [`html()`](`great_tables.html`), as in
    `md("Data from **gtcars**")`. A table has one header, so a later call to `tab_header()`
    replaces the title and subtitle set before. In HTML output, the header is part of the table
    itself; in LaTeX output from [`as_latex()`](`great_tables.GT.as_latex`), it becomes the
    table's caption.

    The header can be styled with [`tab_style()`](`great_tables.GT.tab_style`) and the
    [`loc.header()`](`great_tables.loc.header`), [`loc.title()`](`great_tables.loc.title`) and
    [`loc.subtitle()`](`great_tables.loc.subtitle`) locations, and its alignment (centered by
    default) is set with [`opt_align_table_header()`](`great_tables.GT.opt_align_table_header`).
    To remove the header again, use [`rm_header()`](`great_tables.GT.rm_header`). The User Guide
    has more on this in [Adding a Table
    Header](../user-guide/header-footer-stub.qmd#adding-a-table-header).

    Parameters
    ----------
    title
        Text to be used in the table title. We can elect to use the [`md()`](`great_tables.md`) and
        [`html()`](`great_tables.html`) helper functions to style the text as Markdown or to retain
        HTML elements in the text.
    subtitle
        Text to be used in the table subtitle. We can elect to use the [`md()`](`great_tables.md`)
        and [`html()`](`great_tables.html`) helper functions to style the text as Markdown or to
        retain HTML elements in the text.
    preheader
        Optional preheader content, supplied as a string or a list of strings. It's stored with
        the header, but no output renders it yet.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Examples
    --------
    Let's use a small portion of the `gtcars` dataset to create a table. A header part can be added
    to the table with the `tab_header()` method. We'll add a title and the optional subtitle as
    well. With the [`md()`](`great_tables.md`) helper function, we can make sure the Markdown
    formatting is interpreted and transformed.

    ```{python}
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

    We can alternatively use the [`html()`](`great_tables.html`) helper function to retain HTML
    elements in the text.

    ```{python}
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
    """
    return self._replace(_heading=Heading(title=title, subtitle=subtitle, preheader=preheader))
