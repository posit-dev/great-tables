from __future__ import annotations

import json
import os
import re
import sys
import tempfile
import time
import warnings
import webbrowser
from functools import partial
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal, TypeAlias, TypeVar

from ._gridwell import as_gridwell, build_ir
from ._helpers import random_id
from ._scss import compile_scss
from ._terminal import _stdout_is_terminal
from ._theme import pin_mode
from ._utils import _try_import
from ._utils_render_latex import _render_as_latex

if TYPE_CHECKING:
    from collections.abc import Callable

    # Note that as_raw_html uses methods on the GT class, not just data
    from IPython.core.interactiveshell import InteractiveShell
    from nokap import Capture, Renderer
    from selenium import webdriver

    from ._image import TableImage
    from ._types import GTSelf
    from .gt import GT


class PatchedHTTPRequestHandler(SimpleHTTPRequestHandler):
    """Patched handler, which does not log requests to stderr"""


class MISSING:
    """Represent a missing argument (where None has a special meaning)."""


def _create_temp_file_server(fname: Path) -> HTTPServer:
    """Return a HTTPServer, so we can serve a single request (to show the table)."""

    Handler = partial(PatchedHTTPRequestHandler, directory=str(fname.parent))
    server = HTTPServer(("127.0.0.1", 0), Handler)

    return server


def _running_in_marimo() -> bool:
    # A marimo kernel has always imported marimo, so there's no need to import it to check
    marimo = sys.modules.get("marimo")
    return marimo is not None and marimo.running_in_notebook()


def _infer_render_target(
    ipy: InteractiveShell | type | None = MISSING,
) -> Literal["auto", "notebook", "browser"]:
    # adapted from py-htmltools
    # Note that `ipy` arguments are possible return values of IPython.get_ipython()
    # They are manually passed in from unit tests to validate this function.
    target: Literal["auto", "notebook", "browser"]

    # marimo doesn't run an IPython shell, so get_ipython() returns None in it
    if _running_in_marimo():
        return "notebook"

    try:
        import IPython  # pyright: ignore[reportUnknownVariableType]
        from IPython.terminal.interactiveshell import TerminalInteractiveShell

        if ipy is MISSING:
            # Note that get_ipython may be None, to indicate no shell in use
            # e.g. if you're in the normal python repl
            ipy = IPython.get_ipython()

        if isinstance(ipy, TerminalInteractiveShell) or ipy is None:
            target = "browser"
        else:
            target = "notebook"

    except ImportError:
        target = "browser"

    return target


def _choose_target(interactive: bool = False) -> Literal["notebook", "browser", "text"]:
    """Where `show(target="auto")` shows a table: the target set in `GT_SHOW_TARGET`, or else the
    notebook if there is one, or else the browser, unless the table is better printed as text."""
    value = os.environ.get("GT_SHOW_TARGET", "")
    chosen = value.strip().lower()
    if not chosen:
        target = "notebook" if _infer_render_target() == "notebook" else "browser"
        # (With no one to look at a browser, the table is printed)
        unseen = _agent_is_running() or not _stdout_is_terminal()
        if target == "browser" and unseen and not interactive:
            return "text"
        return target
    if chosen not in ("notebook", "browser", "text"):
        raise ValueError(
            "The `GT_SHOW_TARGET` environment variable must be `notebook`, `browser` or `text`, "
            f"not {value!r}."
        )
    # (An interactive table has no text to print)
    if chosen == "text" and interactive:
        return "browser"
    return chosen


def _agent_is_running() -> bool:
    # (Claude Code sets `CLAUDECODE`, and Codex sets variables that start with `CODEX_`)
    return bool(os.environ.get("CLAUDECODE")) or any(
        name.startswith("CODEX_") for name in os.environ
    )


def show(
    self: GTSelf,
    target: Literal["auto", "notebook", "browser", "text"] = "auto",
):
    """Display the table in a notebook, a web browser, or as text.

    In a notebook, a table is shown when it's the last value of a cell, so a cell shows one table
    at most, and a table made in a loop or a function isn't shown at all. In a Python console or a
    script, there's nowhere to draw a table. The `show()` method shows the table wherever it's
    called: in the cell's output in a notebook (so one cell can show several tables), in a web
    browser, or printed as text.

    With `target="auto"` (the default), the table goes to the notebook when there is one (Jupyter,
    VS Code, Quarto, marimo and others) and to the browser when there isn't (as in a plain Python
    console, or IPython in a terminal). In a browser, the table is a page of its own, served once
    from a local address. Either way the table has all of its CSS, even when made with
    [`opt_shared_css()`](`great_tables.GT.opt_shared_css`).

    When no one is there to look at a browser, the table is printed as text instead, with
    [`as_text()`](`great_tables.GT.as_text`): that's when the output isn't a terminal (as when it's
    written to a file, or read by another program) and when a coding agent is running the code
    (Claude Code and Codex are detected from their environment variables). The
    `GT_SHOW_TARGET` environment variable sets where `target="auto"` shows tables, as `notebook`,
    `browser` or `text`. An interactive table ([`GTI`](`great_tables.GTI`)) has no text, so it's
    never printed.

    To get the table's HTML instead of showing it, use
    [`as_raw_html()`](`great_tables.GT.as_raw_html`), and to save it as a file, use
    [`write_raw_html()`](`great_tables.GT.write_raw_html`) or (for an image or a PDF)
    [`gtsave()`](`great_tables.GT.gtsave`).

    Parameters
    ----------
    target
        Where to show the table: `"auto"` (the default) to choose one of the others, `"notebook"`
        for the output of the cell, `"browser"` for a web browser, or `"text"` to print it as text
        (with [`as_text()`](`great_tables.GT.as_text`)). Another value raises a `ValueError`.

    Returns
    -------
    None
        The table is displayed, and nothing is returned.

    Examples
    --------
    In a notebook (or in the Great Tables documentation), each table shown with `show()` appears
    in the output of the cell, so one cell can show more than one table.

    ```{python}
    from great_tables import GT, exibble

    GT(exibble.head(2)).show()
    GT(exibble.tail(2)).show()
    ```

    """

    if target == "auto":
        from .gti import GTI

        target = _choose_target(interactive=isinstance(self, GTI))

    # (The table is shown apart from the page: in an iframe in a notebook, or on a page of its own,
    # where no shared CSS can reach it)
    table = self._replace(_shared_css=False) if self._shared_css else self

    if target == "notebook" and _running_in_marimo():
        import marimo

        marimo.output.append(table)
    elif target == "notebook":
        from IPython.core.display import display_html

        html = table._repr_html_()

        # https://github.com/ipython/ipython/pull/10962
        display_html(  # pyright: ignore[reportUnknownVariableType]
            html, raw=True, metadata={"text/html": {"isolated": True}}
        )
    elif target == "browser":
        html = table.as_raw_html(make_page=True)
        with tempfile.TemporaryDirectory() as tmp_dir:
            f_path = Path(tmp_dir) / "index.html"
            f_path.write_text(html, encoding="utf-8")

            # create a server that closes after 1 request ----
            server = _create_temp_file_server(f_path)
            webbrowser.open(f"http://127.0.0.1:{server.server_port}/{f_path.name}")
            server.handle_request()
    elif target == "text":
        print(table.as_text())
    else:
        raise ValueError(f"Unknown target display: {target}")


def as_raw_html(
    self: GT,
    inline_css: bool = False,
    make_page: bool = False,
    all_important: bool = False,
    runtime: Literal["inline", "none"] = "inline",
    css: Literal["full", "lean"] = "full",
) -> str:
    """
    Get the HTML content of a GT object.

    The `as_raw_html()` method extracts the HTML representation of a GT table and returns it as a
    string. This is useful when you need to embed a table in existing HTML content, email templates,
    web applications, or other contexts where you need direct access to the HTML markup rather than
    displaying the table directly.

    By default, the method returns an HTML fragment containing just the table and its associated
    CSS styles in a `<style>` block. However, the method provides several parameters for customizing
    the output format: `inline_css=` for email, `make_page=` for a page of its own,
    `all_important=` for a page whose CSS would otherwise restyle the table, and `css="lean"` for
    small HTML that shows the table anywhere, as in a chat app's sandboxed frame.

    Body cells that have not been processed by a `fmt_*()` method are automatically HTML-escaped to
    prevent cross-site scripting (XSS). Cells that have been formatted (e.g., with
    [`fmt_number()`](`great_tables.GT.fmt_number`),
    [`fmt_markdown()`](`great_tables.GT.fmt_markdown`), etc.) are trusted as safe HTML. To include
    raw HTML in unformatted cells, use the `html()` helper (e.g., `html("<b>bold</b>")`) via a
    `fmt_*()` method or `text_transform()`.

    To save the HTML as a file, use [`write_raw_html()`](`great_tables.GT.write_raw_html`), and for
    a page with many tables, see [`opt_shared_css()`](`great_tables.GT.opt_shared_css`), which
    leaves the CSS that every table has to the page.

    Parameters
    ----------
    inline_css
        If `True`, all CSS styles are inlined into the HTML elements as `style` attributes, with
        literal values for the table's mode (`"auto"` gives the light table). Use it for email and
        for older renderers: the default `<style>` block is written with CSS custom properties,
        which email clients such as Gmail and Outlook and old engines such as wkhtmltopdf don't
        support, so they draw the table unstyled. It doesn't apply to an interactive table (one
        made with [`opt_interactive()`](`great_tables.GT.opt_interactive`)), which needs its
        `<style>` block
        and its script: it's ignored, with a warning (for a table in an email, use
        `opt_interactive(active=False)`).
    make_page
        If `True`, the table will be wrapped in a complete HTML page with proper `<html>`, `<head>`,
        and `<body>` tags. This is useful when you want to display the table in a web browser or
        save it as a standalone HTML file. The page's `lang` is the table's locale (see
        [`with_locale()`](`great_tables.GT.with_locale`)), or `"en"` for a table without one.
    all_important
        If `True`, all CSS declarations are marked with `!important` to ensure they take precedence
        over other styles that might be present in the document.
    runtime
        Whether an interactive table's HTML (a table made with
        [`opt_interactive()`](`great_tables.GT.opt_interactive`)) is followed by the runtime that
        makes it interactive, its JavaScript and CSS: `"inline"` (the default) or `"none"`, for a
        page that has the runtime once, however many tables it shows (see
        [`runtime_tags()`](`great_tables.web.runtime_tags`)). A static table has no runtime, so
        this doesn't change it.
    css
        The table's CSS in its `<style>` block: `"full"` (the default) or `"lean"`. Full CSS has
        the rules for every part that a table can have, written with CSS custom properties, so that
        the table follows the page's light or dark mode and a theme can restyle it. Lean CSS has
        only the rules for the parts that this table has, with literal values for its mode (as
        with `inline_css=`, `"auto"` gives the light table), minified: the HTML is about 19 KB
        smaller (a small table's is a quarter of the size), for HTML that a model reads or that's
        sent to a chat app. It still has the
        Google Fonts it imports and the CSS from [`opt_css()`](`great_tables.GT.opt_css`). A
        strict Content Security Policy (as in a chat app's sandboxed frame) blocks what the HTML
        loads from elsewhere, such as a Google Font or an image at a URL, so `css="lean"` warns
        about those. It doesn't apply to an interactive table, which needs all of its CSS: it's
        ignored, with a warning. It can't be used with `inline_css=True`, which has no `<style>`
        block.

    Returns
    -------
    str
        An HTML string containing the table. The format depends on the parameters passed to the
        method.

    Examples
    --------
    Let's use a subset of the `gtcars` dataset to create a new table.

    ```{python}
    from great_tables import GT, data, md, style, loc

    gtcars_mini = (
        data.pl.gtcars
        .select(["mfr", "model", "msrp"])
        .head(5)
    )

    gt_tbl = (
        GT(gtcars_mini)
        .tab_header(
            title=md("Data listing from **gtcars**"),
            subtitle=md("gtcars is an R dataset")
        )
        .tab_style(
            style=style.fill(color="LightCyan"),
            locations=loc.body(columns="mfr")
        )
        .fmt_currency(columns="msrp")
        .tab_options(
            heading_background_color="Azure",
            table_body_hlines_color="Lavender",
            table_body_hlines_width="2px"
        )
        .opt_horizontal_padding(scale=2)
    )

    gt_tbl
    ```

    Now we can return the table as an HTML string using the `as_raw_html()` method.

    ```{python}
    gt_tbl.as_raw_html()
    ```

    The HTML string contains the HTML for the table. It has only the table so it's not a complete
    HTML document but rather an HTML fragment. While this is useful for embedding a table in an
    existing HTML document, you could also use the `make_page=True` argument to get a complete HTML
    page with the table contained within.

    ```{python}
    gt_tbl.as_raw_html(make_page=True)
    ```

    Should you want to include all of the CSS styles as inline styles, you can use `inline_css=True`
    to get an HTML string with all CSS inlined into the HTML tags.

    ```{python}
    gt_tbl.as_raw_html(inline_css=True)
    ```

    For HTML that's small, as for a table that a model reads or that's sent to a chat app, use
    `css="lean"`: its `<style>` block has only the rules for what the table has. Here are the
    lengths of the full and the lean HTML.

    ```{python}
    len(gt_tbl.as_raw_html()), len(gt_tbl.as_raw_html(css="lean"))
    ```
    """

    if runtime not in ("inline", "none"):
        raise ValueError(f'`runtime=` must be "inline" or "none", not {runtime!r}.')
    if css not in ("full", "lean"):
        raise ValueError(f'`css=` must be "full" or "lean", not {css!r}.')

    # An interactive table (from `opt_interactive()`) is a `<gt-table>` element, whose CSS can't be
    # inlined or made lean: `inline_css=` and `css=` don't apply to it
    if self._options.ihtml_active.value:
        from ._gti import page_html, render_gti_html

        if inline_css:
            warnings.warn(
                "An interactive table (from `opt_interactive()`) can't have its CSS inlined, so "
                "`inline_css=True` is ignored: its HTML needs a <style> block and a script, which "
                "email clients don't run. For a table in an email, use "
                "`opt_interactive(active=False)`.",
                stacklevel=2,
            )
        if css == "lean":
            warnings.warn(
                "An interactive table (from `opt_interactive()`) has all of its CSS, so "
                '`css="lean"` is ignored: the runtime styles the table as it changes. For lean '
                "HTML, use `opt_interactive(active=False)`.",
                stacklevel=2,
            )

        # (A page that the table makes has no shared stylesheet)
        source = self._replace(_shared_css=False) if make_page else self
        fragment = render_gti_html(source, runtime=runtime, all_important=all_important)
        return page_html(fragment, self) if make_page else fragment

    if inline_css and css == "lean":
        raise ValueError(
            '`css="lean"` can\'t be used with `inline_css=True`: inlined CSS is in the `style` '
            "attributes, with no <style> block to make lean."
        )

    built_table = self._build_data(context="html")

    table_html = built_table._render_as_html(
        make_page=make_page,
        all_important=all_important,
        variables=not inline_css,
        lean=css == "lean",
    )

    if css == "lean":
        _warn_external_resources(table_html)

    if inline_css:
        _try_import(name="css_inline", pip_install_line="pip install css-inline")
        from css_inline import inline, inline_fragment

        if make_page:
            return inline(html=table_html)

        else:
            # Obtain the `table_id` value from the Options (might be set, might be None)
            table_id = self._options.table_id.value

            id = random_id() if table_id is None else table_id

            # Compile the SCSS as CSS
            table_css = compile_scss(
                self, id=id, compress=False, all_important=all_important, variables=False
            )

            return inline_fragment(html=table_html, css=table_css)

    return table_html


# What a table's HTML can load from elsewhere: a stylesheet (`@import` or `<link>`), anything in a
# CSS `url()`, and the `src=` of an image (or any other element)
_EXTERNAL_RESOURCES = re.compile(
    r"""@import\s+(?:url\(\s*)?["']?(?P<imported>[^"')\s;]+)"""
    r"""|url\(\s*["']?(?P<url>(?:https?:)?//[^"')\s]+)"""
    r"""|\b(?:src|srcset)=["']\s*(?P<src>(?:https?:)?//[^"'\s,]+)"""
    r"""|<link\b[^>]*?\bhref=["'](?P<link>[^"']+)""",
    re.IGNORECASE,
)


def _warn_external_resources(html: str) -> None:
    """Warn when lean HTML loads anything from outside it, which a strict CSP blocks."""
    found = (next(url for url in m.groups() if url) for m in _EXTERNAL_RESOURCES.finditer(html))
    urls = list(dict.fromkeys(found))
    if not urls:
        return
    listed = ", ".join(urls[:3]) + (f" and {len(urls) - 3} more" if len(urls) > 3 else "")
    warnings.warn(
        f"The table's HTML loads files from elsewhere ({listed}), which a strict Content Security "
        "Policy blocks, as the sandboxed frames of chat hosts do: a font that doesn't load falls "
        "back to the next one in the font stack, and an image that doesn't load is missing. For "
        "HTML that stands alone, use system fonts and images from local files, which "
        "`fmt_image()` embeds.",
        stacklevel=3,
    )


def as_latex(
    self: GT, use_longtable: bool = False, tbl_pos: str | None = None, label: str | None = None
) -> str:
    """
    Output a GT object as LaTeX

    A table for a paper, a thesis or a PDF report is often typeset with LaTeX, and making it by
    hand means escaping every `&` and `%` and lining up every column again whenever the data
    changes. The `as_latex()` method gives the table as LaTeX code, in a string, to put in a LaTeX
    document (with `\\input{}`, or by writing it into the document's source).

    The code is a fragment, not a whole document: a `table` float holding a `booktabs` tabular
    (with `\\toprule`, `\\midrule` and `\\bottomrule`), with the title and subtitle in a
    `\\caption*{}` and the source notes below. With `use_longtable=True`, it's a `longtable`
    instead, which can break across pages. With a `label=`, the caption is numbered (as in "Table
    1: ...") and the document can refer to the table with `\\ref{}`. The cell values are formatted
    as they are for HTML, and the characters that LaTeX treats specially are escaped, while
    Markdown text from [`md()`](`great_tables.md`) becomes the matching LaTeX.

    Not everything in an HTML table reaches LaTeX: styles and most options are left out, and a few
    methods raise an error (see *Limitations* below). For other formats, see
    [`as_raw_html()`](`great_tables.GT.as_raw_html`) and
    [`as_gridwell()`](`great_tables.GT.as_gridwell`), and the User Guide has more on this in
    [LaTeX Output](../user-guide/exporting-and-saving.qmd#latex-output).

    :::{.callout-warning}
    `as_latex()` is still experimental.
    :::

    Parameters
    ----------

    use_longtable
        An option to use the `longtable` environment in LaTeX output. This is useful for tables that
        span multiple pages and don't require precise positioning.
    tbl_pos
        The position of the table in the LaTeX output when `use_longtable=False`. Valid values for
        positioning include `"!t"` (top of page), `"!b"` (bottom of the page), `"!h"` (here),
        `"!p"` (on a separate page), and `"!H"` (exactly here). If a value is not provided then the
        table will be placed at the top of the page; if in the Quarto render then the table
        positioning option will be ignored in favor of any setting within the Quarto rendering
        environment.
    label
        A label for the table, such as `"tab:cars"`, so that the document can refer to it with
        `\\ref{tab:cars}`. The title then goes in a numbered `\\caption{}` (followed by
        `\\label{tab:cars}`) instead of the unnumbered `\\caption*{}`. It's set at the size of the
        caption's "Table 1:" rather than larger, and the list of tables shows the title without the
        subtitle. The table needs a title (from [`tab_header()`](`great_tables.GT.tab_header`)) to
        be numbered, and the label can't contain the characters `\\`, `{`, `}`, `%` or `#`.

    Returns
    -------
    str
        A LaTeX fragment that contains the table.

    LaTeX packages
    --------------
    The LaTeX fragment uses commands from these packages, which need to be loaded in the
    document's preamble:

    - `booktabs` (always)
    - `caption`, if the table has a title (without it, a `table` float's `\\caption*{}` is set as
      "Table 1: *" above the title, and with `label=`, a subtitle runs onto the title's line)
    - `longtable`, with `use_longtable=True`
    - `array`, if a column has a width set with [`cols_width()`](`great_tables.GT.cols_width`)
    - `hyperref`, if the table has links from [`fmt_url()`](`great_tables.GT.fmt_url`) or
      [`fmt_email()`](`great_tables.GT.fmt_email`)
    - `anyfontsize` (optional), so that a `table_font_size=` set with `tab_options()` is used at
      exactly that size rather than the nearest available one

    For example, `\\usepackage{booktabs}` and `\\usepackage{longtable}`. Some currency symbols
    (e.g., `"₹"` for `"INR"`) need XeLaTeX or LuaLaTeX rather than pdfLaTeX (see
    [`fmt_currency()`](`great_tables.GT.fmt_currency`)).

    Limitations
    -----------
    The `as_latex()` method is still experimental and has some limitations. The following
    functionality that is supported in HTML output tables is not currently supported in LaTeX
    output tables:

    - footnotes (via the `tab_footnote()` method), which raise an error
    - the `fmt_nanoplot()` method, which raises an error
    - the [`fmt_image()`](`great_tables.GT.fmt_image`), `fmt_flag()`, and `fmt_icon()` methods,
      which issue a warning and leave the cell values unformatted
    - styles, whether set with the `tab_style()` or `data_color()` methods (a warning is issued
      and the table is rendered without them)
    - most options in the `tab_options()` method, particularly those that are specific to styling
      text, borders, or adding fill colors to cells (the ones that are used are `table_width=`,
      `table_font_size=`, `stub_indent_length=`, and `row_group_as_column=`), and so also the
      `opt_*()` methods that set them, such as `opt_stylize()`
    - interactive tables (via the `opt_interactive()` method), which are rendered as static
      tables

    As development continues, we will work to expand the capabilities of the `as_latex()` method to
    reduce these limitations and more clearly document what is and is not supported.

    Examples
    --------
    Let's use a subset of the `gtcars` dataset to create a new table.

    ```{python}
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

    Now we can return the table as string of LaTeX code using the `as_latex()` method.

    ```{python}
    gt_tbl.as_latex()
    ```

    The LaTeX string contains the code just for the table (it's not a complete LaTeX document).
    This output can be useful for embedding a GT table in an existing LaTeX document.

    To refer to the table from the document's text, give it a label. The caption is then numbered,
    and `\\ref{tab:cars}` in the document gives the table's number.

    ```{python}
    print(gt_tbl.as_latex(label="tab:cars"))
    ```
    """
    if label is not None and (not label or any(char in label for char in "\\{}%#")):
        raise ValueError(
            "The `label=` must be a non-empty string without any of the characters "
            f"`\\`, `{{`, `}}`, `%` or `#` (got {label!r})."
        )

    built_table = self._build_data(context="latex")

    latex_table = _render_as_latex(
        data=built_table, use_longtable=use_longtable, tbl_pos=tbl_pos, label=label
    )

    return latex_table


# Create a list of all selenium webdrivers
WebDrivers: TypeAlias = Literal[
    "chrome",
    "firefox",
    "safari",
    "edge",
]

DebugDumpOptions: TypeAlias = Literal["zoom", "width_resize", "final_resize"]


def save(  # pragma: no cover
    self: GT,
    file: Path | str,
    selector: str = "table",
    scale: float = 1.0,
    expand: int = 5,
    web_driver: WebDrivers | webdriver.Remote = "chrome",
    window_size: tuple[int, int] = (6000, 6000),
    debug_port: int | None = None,
    encoding: str = "utf-8",
    _debug_dump: DebugDumpOptions | None = None,
) -> GTSelf:
    """
    Produce a high-resolution image file or PDF of the table.

    The output file is created by taking a screenshot of the table using a headless browser.

    Parameters
    ----------
    file
        The name of the file to save the image to. Accepts names ending with .png, .bmp, and other
        image extensions. Also accepts the extension .pdf.
    selector
        (NOT IMPLEMENTED) The HTML element name used to select table. Defaults to the whole table.
    scale
        The scaling factor that will be used when generating the image.  Lower values decrease
        resolution. A scale of 2 is equivalent to doubling the width of the table in pixels. Note
        that higher resolution results in larger file sizes.
    expand
        (NOT IMPLEMENTED) The number of pixels to expand the screenshot by.  This can be
        increased to capture more of the surrounding area, or decreased to capture less.
    web_driver
        The webdriver to use when taking the screenshot. Either a driver name, or webdriver
        instance. By default, uses Google Chrome. Supports `"firefox"` (Mozilla Firefox), `"safari"`
        (Apple Safari), and `"edge"` (Microsoft Edge).

        Specified browser must be installed. Note that if a webdriver instance is passed, options
        that require setting up a webdriver, like debug_port, will not be used.

        Chrome and Edge run with their sandbox turned off only when Python runs as root on Linux
        (e.g., in Google Colab or a Docker container), where these browsers won't start otherwise.
        To use other browser options, pass a configured webdriver instance (e.g.,
        `webdriver.Chrome(options=...)`).
    window_size
        The size of the browser window to use when laying out the table. This shouldn't be necessary
        to capture a table, but may affect the tables appearance.
    debug_port
        Port number to use for debugging. By default no debugging port is opened.
    encoding
        The character encoding used for the HTML content.
    _debug_dump
        Whether the saved image should be a big browser window, with key elements outlined. This is
        helpful for debugging this function's resizing, cropping heuristics. This is an internal
        parameter and subject to change.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Details
    -------
    We create the output file based on the HTML version of the table.

    This process is facilitated by two libraries:

    - `selenium`, which is used to control the Chrome browser and take a screenshot of the table.
    - `PIL`, which is used to crop the screenshot to only include the table element of the page.

    Both of these packages needs to be installed before attempting to save any table as an image
    file. The `selenium` package also requires the Chrome browser to be installed on the system.

    A pip-based reinstallation of **Great Tables** through the following command will install these
    required packages:

    ```bash
    pip install great_tables[extra]
    ```

    """
    warnings.warn(
        "GT.save() is deprecated and will be removed in a future release (mid-2027). "
        "Use GT.gtsave() instead, which uses the lightweight `nokap` package and does not "
        "require Selenium or Pillow.",
        FutureWarning,
        stacklevel=2,
    )

    # Import the required packages
    _try_import(name="selenium", pip_install_line="pip install selenium")

    from ._utils_selenium import _get_web_driver

    if selector != "table":
        raise NotImplementedError("Currently, only selector='table' is supported.")

    # If there is no file extension, add the .png extension
    if Path(file).suffix == "":
        file = str(Path(file).with_suffix(".png"))

    # Get the HTML content from the displayed output
    # Prepend utf-8 charset so the Chrome webdriver renders unicode correctly
    html_content = "<meta charset='utf-8'>" + as_raw_html(
        pin_mode(self)._replace(_shared_css=False)
    )

    wdriver = _get_web_driver(web_driver)

    # run browser ----
    with (
        tempfile.TemporaryDirectory() as tmp_dir,
        wdriver(debug_port=debug_port) as headless_browser,
    ):
        # Write the HTML content to the temp file
        with open(f"{tmp_dir}/table.html", "w", encoding=encoding) as temp_file:
            temp_file.write(html_content)

        # Open the HTML file in the headless browser
        headless_browser.set_window_size(*window_size)
        headless_browser.get("file://" + temp_file.name)

        _save_screenshot(headless_browser, scale, file, debug=_debug_dump)

    if debug_port and web_driver not in {"chrome", "firefox"}:
        warnings.warn("debug_port argument only supported on chrome and firefox")
        debug_port = None

    if debug_port:
        input(
            f"Currently debugging on port {debug_port}.\n\n"
            "If you are using Chrome, enter chrome://inspect to preview the headless browser."
            "Other browsers may have different ways to preview headless browser sessions.\n\n"
            "Press enter to continue."
        )

    return self


def _save_screenshot(  # pragma: no cover
    driver: webdriver.Remote, scale: float, path: str, debug: DebugDumpOptions | None
) -> None:
    from io import BytesIO

    from selenium.webdriver.common.by import By
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.support.ui import WebDriverWait

    # Based on: https://stackoverflow.com/a/52572919/
    # In some headless browsers, element position and width do not always reflect
    # css transforms like zoom.
    #
    # This approach works on the following assumptions:
    #   * Zoomed table width cannot always be obtained directly, but is its clientWidth * scale
    #   * Zoomed table height is obtained by the height of the div wrapping it
    #   * A sleep may be necessary before the final screen capture
    #
    # I can't say for sure whether the final sleep is needed. Only that it seems like
    # on CI with firefox sometimes the final screencapture is wider than necessary.
    original_size = driver.get_window_size()

    # set table zoom ----
    driver.execute_script(
        "var el = document.getElementsByTagName('table')[0]; "
        f"el.style.zoom = '{scale}'; "
        "el.parentNode.style.display='none'; "
        "el.parentNode.style.display='';"
    )

    if debug == "zoom":
        return _dump_debug_screenshot(driver, path)

    # get table width and height, resizing window as we go ----

    # the window can be bigger than the table, but smaller risks pushing text
    # onto new lines. this pads width and height for a little slack.
    # note that this is mostly to account for body, div padding, and table borders.
    crud_factor = 20
    outer_width, outer_height = driver.execute_script(
        "var w = window; return [w.outerWidth - w.innerWidth, w.outerHeight - w.innerHeight]"
    )
    offset_left, offset_top = driver.execute_script(
        "var div = document.body.childNodes[0]; return [div.offsetLeft, div.offsetTop];"
    )
    reported_width = driver.execute_script(
        "var el = document.getElementsByTagName('table')[0]; return el.clientWidth;"
    )
    required_width = (reported_width + offset_left * 2) * scale + crud_factor + outer_width

    # set to our required_width first, in case it changes the height of the table
    driver.set_window_size(required_width, original_size["height"])

    time.sleep(0.05)

    if debug == "width_resize":
        return _dump_debug_screenshot(driver, path)

    # height accounts for top-padding supplied by the browser (doubled to pad top and bottom)
    div_height = driver.execute_script(
        "var div = document.body.childNodes[0]; return div.scrollHeight;"
    )
    required_height = div_height + offset_top * 2 + outer_height

    # final resize window and capture image ----
    driver.set_window_size(required_width, required_height)

    if debug == "final_resize":
        return _dump_debug_screenshot(driver, path)

    el = WebDriverWait(driver, 1).until(EC.visibility_of_element_located((By.TAG_NAME, "body")))

    _try_import(name="PIL", pip_install_line="pip install pillow")

    from PIL import Image

    # convert to other formats (e.g. pdf, bmp) using PIL
    Image.open(fp=BytesIO(el.screenshot_as_png)).save(fp=path)


def _dump_debug_screenshot(driver, path):  # pragma: no cover
    driver.execute_script(
        "document.body.style.border = '3px solid blue'; "
        "document.body.childNodes[0].style.border = '3px solid orange'; "
        "document.getElementsByTagName('table')[0].style.border = '3px solid green'; "
    )
    driver.save_screenshot(path)


def write_raw_html(
    gt: GT,
    filename: str | Path,
    encoding: str = "utf-8",
    inline_css: bool = False,
    newline: str | None = None,
    make_page: bool = False,
    all_important: bool = False,
    runtime: Literal["inline", "none"] = "inline",
    css: Literal["full", "lean"] = "full",
) -> None:
    """
    Write the table to an HTML file.

    A table often has to leave Python as a file: a page to open in a browser or send to someone, a
    fragment for a static site to include, or the body of an email. The `write_raw_html()` method
    writes the table's HTML, as [`as_raw_html()`](`great_tables.GT.as_raw_html`) gives it, to a
    file, so that `write_raw_html("table.html", make_page=True)` makes a page that opens on its own.

    Its `inline_css=`, `make_page=`, `all_important=`, `runtime=` and `css=` arguments are those
    of `as_raw_html()`, which describes them in more detail. By default the file is a fragment (the
    table and its `<style>` block), written as UTF-8 with the system's line endings; `encoding=`
    and `newline=` change those. A file that's already there is replaced.

    For an image, a PDF or a document (Word, Excel and others) instead, use
    [`gtsave()`](`great_tables.GT.gtsave`). The User Guide has more on this in [Writing HTML to a
    File](../user-guide/exporting-and-saving.qmd#writing-html-to-a-file).

    Parameters
    ----------
    gt
        A GT object.
    filename
        The name of the file to save the HTML. Can be a string or a `pathlib.Path` object.
    encoding
        The encoding used when writing the file. Defaults to 'utf-8'.
    inline_css
        An option to supply styles to table elements as inlined CSS styles. This is useful when
        including the table HTML as part of an HTML email message body, since inlined styles are
        largely supported in email clients over using CSS in a `<style>` block.
    newline
        The newline character to use when writing the file. Defaults to `os.linesep`.
    make_page
        If `True`, the table is wrapped in a complete HTML page, with `<html>`, `<head>` and
        `<body>` tags. The page's `lang` is the table's locale, or `"en"` for a table without one.
    all_important
        If `True`, all CSS declarations are marked with `!important`.
    runtime
        Whether an interactive table's HTML is followed by the runtime that makes it interactive,
        its JavaScript and CSS: `"inline"` (the default) or `"none"`, for a page that has the
        runtime once, however many tables it shows (see
        [`runtime_tags()`](`great_tables.web.runtime_tags`)). A static table has no runtime, so
        this doesn't change it.
    css
        The table's CSS: `"full"` (the default), all of it, or `"lean"`, only the rules for what
        the table has, with the values for its mode, for HTML that has to be small or that's shown
        under a strict Content Security Policy.

    Returns
    -------
    None
        An HTML file is written to the specified path and the method returns `None`. (A `GTI`
        table with its rows as an asset, as [`i_scale()`](`great_tables.GTI.i_scale`) sets it,
        has the rows past its first page written beside it, to a file named as the HTML file is,
        with `.gti.json` for its extension.)

    Examples
    --------
    Let's make a small table and write it, as a complete HTML page, to a file (here, in a temporary
    directory).

    ```{python}
    import tempfile
    from pathlib import Path
    from great_tables import GT, exibble

    gt_tbl = GT(exibble[["num", "char", "currency"]].head(3)).tab_header(title="A small table")

    path = Path(tempfile.mkdtemp()) / "table.html"
    gt_tbl.write_raw_html(path, make_page=True)
    ```

    The file has the page, which starts like this.

    ```{python}
    print(path.read_text()[:120])
    ```

    Without `make_page=True`, the file has the HTML fragment that `as_raw_html()` gives: the table
    and its `<style>` block, ready to be put in a page of your own.
    """
    import os
    from urllib.parse import quote

    from ._gti._settings import settings_of
    from .gti import GTI

    rows = asset = None
    if isinstance(gt, GTI) and settings_of(gt).rows == "asset":
        # (Beside the page, as the table fetches it, by its name)
        asset = Path(filename).with_suffix(".gti.json")
        html_content, rows = gt._raw_html(
            inline_css, make_page, all_important, runtime, css, rows_src=quote(asset.name)
        )
    else:
        # (As the table renders itself: a `GTI` table renders as interactive HTML)
        html_content = gt.as_raw_html(
            inline_css=inline_css,
            make_page=make_page,
            all_important=all_important,
            runtime=runtime,
            css=css,
        )

    newline = newline if newline is not None else os.linesep

    with open(filename, "w", encoding=encoding, newline=newline) as f:
        f.write(html_content)
    if asset is not None and rows is not None:
        asset.write_text(rows, encoding="utf-8")


# The formats gridwell writes from the table's gridwell IR (`as_gridwell()`): the ones Great Tables
# can't make itself, by file extension, with gridwell's name for each
_GRIDWELL_FORMATS = {
    ".svg": "svg",
    ".docx": "docx",
    ".xlsx": "xlsx",
    ".pptx": "pptx",
    ".rtf": "rtf",
    ".typ": "typst",
}

# The formats a headless browser makes from the table's HTML (with `nokap`); Chrome can't capture
# AVIF, so an AVIF image is captured as a PNG, which Pillow converts
_BROWSER_FORMATS = {".png", ".jpg", ".jpeg", ".webp", ".avif", ".pdf"}

# The AVIF encoder's settings: full-resolution color (4:4:4), as text on a colored fill gets
# colored fringes with the default 4:2:0, and a quality at which text stays crisp
_AVIF_OPTIONS = {"quality": 90, "subsampling": "4:4:4"}


def _check_avif_support() -> None:
    _try_import(name="PIL", pip_install_line='pip install "Pillow>=11.3"')

    from PIL import features

    # Pillow's wheels have had an AVIF encoder since 11.3
    if not features.check("avif"):
        raise ImportError(
            "Saving an AVIF image needs a Pillow with AVIF support (11.3 or later). Run the "
            'following to install.\n\n`pip install --upgrade "Pillow>=11.3"`'
        )


# What draws an image: a headless browser (with `nokap`), gridwell (a PNG only, from the table's
# gridwell IR, with no browser), or the browser unless none starts, and then gridwell ("auto")
Engine: TypeAlias = Literal["auto", "browser", "gridwell"]

# The names of the formats that gridwell can't draw, for messages
_FORMAT_NAMES = {"jpeg": "JPEG", "jpg": "JPEG", "webp": "WebP", "pdf": "PDF"}

_T = TypeVar("_T")


def _gridwell_png_problem() -> str | None:
    """Why gridwell can't draw a PNG image here, or `None` if it can."""
    try:
        import gridwell
    except ImportError:
        return 'gridwell isn\'t installed (`pip install "great_tables[gridwell]"`)'
    # (gridwell's PNG writer is newer than its first release)
    if not any(found.get("name") == "png" for found in gridwell.formats()):
        return "the installed gridwell can't write PNG images (`pip install --upgrade gridwell`)"
    return None


def _no_browser(error: Exception) -> str:
    import nokap

    if isinstance(error, nokap.ChromeNotFoundError):
        return "Chrome or Chromium wasn't found"
    return "Chrome didn't start"


def _draw(
    engine: Engine,
    format: str,
    browser: Callable[[], _T],
    gridwell: Callable[[str | None], _T],
) -> _T:
    """The image drawn by `browser()`, or by `gridwell(reason)`: with `engine="gridwell"` (and no
    reason), or with `engine="auto"` when no browser starts (and the reason it didn't)."""
    import nokap

    if engine not in ("auto", "browser", "gridwell"):
        raise ValueError(f"`engine` must be 'auto', 'browser' or 'gridwell', not {engine!r}.")
    if engine == "gridwell":
        if format != "png":
            raise ValueError(
                f"gridwell draws only PNG images, not a {_FORMAT_NAMES.get(format, format)}. "
                'Use `engine="browser"` (or `"auto"`) for one.'
            )
        problem = _gridwell_png_problem()
        if problem is not None:
            raise ImportError(
                f'`engine="gridwell"` needs a gridwell that draws PNG images, but {problem}.'
            )
        return gridwell(None)
    try:
        return browser()
    except (nokap.ChromeNotFoundError, nokap.ChromeStartError) as e:
        if engine == "browser":
            raise
        if format != "png":
            note = (
                "Without a browser, Great Tables can draw only a PNG image (with gridwell), not a "
                f"{_FORMAT_NAMES.get(format, format)}."
            )
        else:
            problem = _gridwell_png_problem()
            if problem is None:
                return gridwell(_no_browser(e))
            note = (
                f"Without a browser, Great Tables draws a PNG image with gridwell, but {problem}."
            )
        # (Notes are new in Python 3.11)
        if hasattr(e, "add_note"):
            e.add_note(note)
        raise


def _ir_json(self: GT) -> str:
    """The table's gridwell IR for gridwell to read: compact JSON, which is much quicker to write
    than the indented JSON of `as_gridwell()`, unless that method is overridden."""
    if type(self).as_gridwell is as_gridwell and "as_gridwell" not in vars(self):
        return json.dumps(build_ir(self))
    return self.as_gridwell()


def _gridwell_capture(
    self: GT,
    reason: str | None = None,
    *,
    expand: int | tuple[int, int, int, int] = 5,
    zoom: float = 2.0,
    max_size: int | None = None,
    color_scheme: str | None = None,
    **browser_only: Any,
) -> Capture:
    """The table as a PNG image drawn by gridwell, as a capture with what gridwell couldn't draw
    in its diagnostics (and that no browser could draw it, if `reason` is why).

    The options that only a browser has (like `selector=` and `delay=`) are ignored, and an
    `expand=` of four sides is its largest side all round.
    """
    import gridwell
    from nokap import Capture, Diagnostic

    started = time.perf_counter()
    # (Typed loosely, as `render_png()` is newer than gridwell's first release)
    table: Any = gridwell.Table(_ir_json(self))
    margin = max(expand) if isinstance(expand, tuple) else expand
    if max_size is not None:
        # The table's size at a zoom of 1, from its SVG (much quicker to make than a PNG)
        svg = re.search(
            r'<svg\b[^>]*?\bwidth="([\d.]+)"[^>]*?\bheight="([\d.]+)"', table.render("svg")
        )
        if svg is not None:
            long_edge = max(float(svg[1]), float(svg[2])) + 2 * margin
            # (A little under, as each side is rounded up to a whole pixel)
            zoom = min(zoom, max_size / long_edge * (1 - 1e-9))
    data = table.render_png(zoom=zoom, margin=margin)
    timing = {"capture": time.perf_counter() - started}

    diagnostics: list[Diagnostic] = []
    if reason is not None:
        diagnostics.append(
            Diagnostic(
                kind="engine",
                severity="warning",
                message=(
                    f"No browser could draw the image ({reason}), so gridwell drew it from the "
                    "table's gridwell IR. Its layout and fonts can differ from the table's HTML."
                ),
                hint=(
                    "For the image as the HTML draws it, install Chrome or Chromium, or run "
                    "`nokap install-chrome`."
                ),
            )
        )
    if color_scheme == "dark":
        diagnostics.append(
            Diagnostic(
                kind="color_scheme",
                severity="warning",
                message="gridwell draws only a table's light look, so the image isn't dark.",
            )
        )
    for warning in table.warnings("png"):
        # Each is like "[UNSUPPORTED_FEATURE] png can't express ..."
        found = re.match(r"\[([A-Z_]+)\] (.*)", warning, re.DOTALL)
        kind, message = (found[1].lower(), found[2]) if found else ("gridwell", warning)
        diagnostics.append(Diagnostic(kind=kind, severity="warning", message=message))

    # A PNG's width and height are in its header (IHDR) chunk, after its signature
    width, height = int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")
    return Capture(
        data=data,
        format="png",
        width=width,
        height=height,
        timing=timing,
        diagnostics=tuple(diagnostics),
    )


def gtsave(
    self: GT,
    file: Path | str,
    selector: str = "table",
    expand: int | tuple[int, int, int, int] = 5,
    zoom: float = 2.0,
    delay: float = 0.2,
    vwidth: int = 992,
    vheight: int = 744,
    max_size: int | None = None,
    renderer: Renderer | None = None,
    engine: Engine = "auto",
) -> GT:
    """
    Save a GT table to a file (PNG, JPEG, WebP, AVIF, PDF, SVG, Word, Excel, PowerPoint, RTF, or
    Typst).

    A table is made in Python but is often needed elsewhere: as an image in a slide deck or a
    social media post, as a PDF to print, or as a table in a Word document or an Excel workbook
    that others edit. The `gtsave()` method saves the table as a file in any of these formats,
    chosen by the file's extension, so that `gtsave("table.png")` makes an image and
    `gtsave("table.docx")` a Word document.

    For images and PDF, the method renders the table to an image or PDF using a headless Chrome
    browser via the `nokap` package. This provides a reliable way to produce high-resolution image
    files of tables without requiring Selenium or Playwright. Chrome or Chromium must be installed
    on the system for these formats (though PNG and AVIF have a fallback, below). The image is of
    the table as its HTML draws it, with all of its styles, and the `selector=`, `expand=`,
    `zoom=`, `delay=`, `vwidth=`, `vheight=` and `max_size=` arguments set what's captured and
    how. Chrome can't make an AVIF image, so for one
    the table is captured as a PNG and converted with Pillow, which needs version 11.3 or later
    (`pip install "Pillow>=11.3"`). To get the image as bytes instead of a file, use
    [`as_image()`](`great_tables.GT.as_image`).

    Where no browser can run (in some sandboxes, say), a PNG or AVIF image can be drawn by
    [gridwell](https://github.com/rich-iannone/gridwell) instead, from the table's gridwell IR.
    By default (`engine="auto"`), that's done when no browser is found or one doesn't start, with
    a warning, as the image's layout and fonts can differ from the HTML's. Use `engine="gridwell"`
    to draw with gridwell (without the warning), or `engine="browser"` to use only the browser.

    The other formats (SVG, Word, Excel, PowerPoint, RTF, and Typst) are written by
    [gridwell](https://github.com/rich-iannone/gridwell) from the table's gridwell IR (see
    [`as_gridwell()`](`great_tables.GT.as_gridwell`)), with no browser needed. Install gridwell with
    `pip install "great_tables[gridwell]"`. SVG output is experimental in gridwell, and its
    styling may change between gridwell releases.

    For an HTML file, use [`write_raw_html()`](`great_tables.GT.write_raw_html`), and for LaTeX,
    [`as_latex()`](`great_tables.GT.as_latex`). The User Guide has more on this in [Saving as an
    Image](../user-guide/exporting-and-saving.qmd#saving-as-an-image) and [Saving as Word, Excel,
    PowerPoint, Typst, and SVG](../user-guide/exporting-and-saving.qmd#saving-documents).

    Parameters
    ----------
    file
        The file path to write the output to. The format is determined by the file extension:
        `.png`, `.jpg`/`.jpeg`, `.webp`, `.avif` for images; `.pdf` for PDF; and, with gridwell,
        `.svg` for SVG, `.docx` for Word, `.xlsx` for Excel, `.pptx` for PowerPoint, `.rtf` for
        RTF, and `.typ` for Typst. If no extension is provided, `.png` is assumed. The other
        arguments apply to images and PDF only.
    selector
        A CSS selector targeting the element to capture. Defaults to `"table"`, which captures just
        the table element with tight bounds.
    expand
        Padding (in pixels) to add around the captured element. A single integer applies equal
        padding on all sides. A 4-tuple specifies `(top, right, bottom, left)` padding individually.
        Defaults to `5`.
    zoom
        The scale factor for raster image output. Higher values produce higher resolution images.
        For example, `zoom=2` produces a retina-quality (2x) image. Defaults to `2.0`. Ignored for
        PDF output.
    delay
        Seconds to wait after page load before capturing. This is useful for ensuring that any
        web fonts or dynamic content have fully rendered. Defaults to `0.2`.
    vwidth
        Viewport width in pixels. This controls the layout width of the page and may affect how the
        table is rendered (e.g., responsive layouts). Defaults to `992`.
    vheight
        Viewport height in pixels. Defaults to `744`.
    max_size
        The largest width or height of the image, in pixels. A bigger image is drawn smaller,
        keeping its proportions, so that its text stays sharp. Defaults to `None` (no limit).
        Ignored for PDF output.
    renderer
        A `nokap.Renderer` (a running browser) to capture with, which sets which Chrome is used
        and when it's closed (the capture doesn't close it). If `None` (the default), nokap's
        shared browser is used, which is started the first time it's needed and kept running.
    engine
        What draws a PNG or AVIF image: `"auto"` (the default) for the browser, or gridwell if no
        browser is found or one doesn't start; `"browser"` for the browser only; or `"gridwell"`
        for gridwell only. gridwell needs installing (`pip install "great_tables[gridwell]"`), and
        uses only `expand=` (its largest side, for four), `zoom=` and `max_size=`. The other
        formats ignore this.

    Returns
    -------
    GT
        The GT object is returned (the same object the method is called on), facilitating method
        chaining.

    Examples
    --------
    Using a small subset of the `gtcars` dataset, let's create a table and save it to a PNG file.

    ```python
    from great_tables import GT, data
    from great_tables.data import gtcars
    import polars as pl

    gtcars_mini = (
        data.pl.gtcars
        .select(["mfr", "model", "msrp"])
        .head(5)
    )

    (
        GT(gtcars_mini)
        .tab_header(title="Some Cars from gtcars")
        .fmt_currency(columns="msrp")
        .gtsave("my_table.png")
    )
    ```

    Save a table as a high-resolution retina image with extra padding.

    ```python
    (
        GT(gtcars_mini)
        .fmt_currency(columns="msrp")
        .gtsave("my_table.png", zoom=3, expand=20)
    )
    ```

    Save a table as an AVIF image, a format that's often smaller than WebP for the same quality.

    ```python
    (
        GT(gtcars_mini)
        .fmt_currency(columns="msrp")
        .gtsave("my_table.avif")
    )
    ```

    Save a table as a PDF.

    ```python
    (
        GT(gtcars_mini)
        .fmt_currency(columns="msrp")
        .gtsave("my_table.pdf")
    )
    ```

    Save several tables with a browser of your own, which is closed at the end of the `with` block.

    ```python
    import nokap

    with nokap.Renderer() as renderer:
        for mfr in ["Ferrari", "Lamborghini", "Maserati"]:
            (
                GT(data.pl.gtcars.filter(pl.col("mfr") == mfr).select(["model", "msrp"]))
                .tab_header(title=mfr)
                .fmt_currency(columns="msrp")
                .gtsave(f"{mfr}.png", renderer=renderer)
            )
    ```

    With gridwell installed, save the same table as SVG, or as a Word document.

    ```python
    GT(gtcars_mini).fmt_currency(columns="msrp").gtsave("my_table.svg")
    GT(gtcars_mini).fmt_currency(columns="msrp").gtsave("my_table.docx")
    ```
    """
    # If there is no file extension, default to .png
    out_path = Path(file)
    if out_path.suffix == "":
        out_path = out_path.with_suffix(".png")
    suffix = out_path.suffix.lower()

    if suffix in _GRIDWELL_FORMATS:
        gridwell = _try_import(
            name="gridwell", pip_install_line='pip install "great_tables[gridwell]"'
        )
        gridwell.Table(_ir_json(self)).save(out_path, format=_GRIDWELL_FORMATS[suffix])
        return self

    # Validate file extension
    if suffix not in _BROWSER_FORMATS:
        supported = sorted(_BROWSER_FORMATS | set(_GRIDWELL_FORMATS))
        raise ValueError(
            f"Unsupported file extension: '{out_path.suffix}'. "
            f"Supported formats: {', '.join(supported)}"
        )

    # Check for AVIF support before starting the browser
    if suffix == ".avif":
        _check_avif_support()

    import nokap

    with tempfile.TemporaryDirectory() as tmp_dir:
        # An AVIF image is captured as a PNG first, which is then converted
        capture_path = Path(tmp_dir) / "table.png" if suffix == ".avif" else out_path

        def with_browser() -> str | None:
            # Use nokap.from_html() to render the table to an image or PDF
            nokap.from_html(
                html=as_raw_html(pin_mode(self)._replace(_shared_css=False)),
                file=capture_path,
                selector=selector,
                expand=expand,
                zoom=zoom,
                delay=delay,
                vwidth=vwidth,
                vheight=vheight,
                max_size=max_size,
                renderer=renderer,
            )
            return None

        def with_gridwell(reason: str | None) -> str | None:
            found = _gridwell_capture(self, expand=expand, zoom=zoom, max_size=max_size)
            capture_path.write_bytes(found.data)
            return reason

        format = "png" if suffix in (".png", ".avif") else suffix[1:]
        reason = _draw(engine, format, with_browser, with_gridwell)
        if reason is not None:
            warnings.warn(
                f"No browser could draw `{out_path.name}` ({reason}), so gridwell drew it from "
                "the table's gridwell IR: its layout and fonts can differ from the table's HTML. "
                "For the image as the HTML draws it, install Chrome or Chromium, or run "
                "`nokap install-chrome`; to use gridwell without this warning, pass "
                '`engine="gridwell"`.',
                UserWarning,
                stacklevel=2,
            )

        if suffix == ".avif":
            from PIL import Image

            with Image.open(capture_path) as image:
                image.save(out_path, format="AVIF", **_AVIF_OPTIONS)

    return self


def as_image(
    self: GT,
    format: Literal["png", "jpeg", "jpg", "webp", "pdf"] = "png",
    selector: str = "table",
    expand: int | tuple[int, int, int, int] = 5,
    zoom: float = 2.0,
    delay: float = 0.2,
    vwidth: int = 992,
    vheight: int = 744,
    max_size: int | None = None,
    renderer: Renderer | None = None,
    alt_text: str | None = None,
    engine: Engine = "auto",
) -> TableImage:
    """
    Get a GT table as an image or PDF, in memory.

    Where [`gtsave()`](`great_tables.GT.gtsave`) writes an image to a file, `as_image()` returns
    it, so that it can be sent somewhere without a file in between: embedded in a web page or an
    email as a data URL, returned from a web app, or passed to a vision model in a chat message.
    The image is captured in the same way as by `gtsave()`, with a headless Chrome browser via the
    `nokap` package, so Chrome or Chromium must be installed on the system. Where no browser can
    run, a PNG image is drawn by [gridwell](https://github.com/rich-iannone/gridwell) instead (if
    it's installed), from the table's gridwell IR; see `engine=`.

    The result is a [`TableImage`](`great_tables.TableImage`), which is a nokap `Capture`. Its
    `data` attribute holds the encoded bytes, and `format`, `mime_type`, `width` and `height`
    describe them. Its `data_url()` and `base64()` methods give the bytes as text, and its `save()`
    method writes them to a file. It also has `diagnostics`, the problems the browser noticed (such
    as an image that failed to load), and `timing`, the seconds spent in each step of the capture.
    Its `alt_text` is the table in words, from [`describe()`](`great_tables.GT.describe`), for the
    image's alternative text.

    Parameters
    ----------
    format
        The format of the output: `"png"` (the default), `"jpeg"` (or `"jpg"`), `"webp"` or
        `"pdf"`. For an AVIF image, use `gtsave()`.
    selector
        A CSS selector targeting the element to capture. Defaults to `"table"`, which captures just
        the table element with tight bounds.
    expand
        Padding (in pixels) to add around the captured element. A single integer applies equal
        padding on all sides. A 4-tuple specifies `(top, right, bottom, left)` padding individually.
        Defaults to `5`.
    zoom
        The scale factor for raster image output. Higher values produce higher resolution images.
        For example, `zoom=2` produces a retina-quality (2x) image. Defaults to `2.0`. Ignored for
        PDF output.
    delay
        Seconds to wait after page load before capturing. This is useful for ensuring that any
        web fonts or dynamic content have fully rendered. Defaults to `0.2`.
    vwidth
        Viewport width in pixels. This controls the layout width of the page and may affect how the
        table is rendered (e.g., responsive layouts). Defaults to `992`.
    vheight
        Viewport height in pixels. Defaults to `744`.
    max_size
        The largest width or height of the image, in pixels. A bigger image is drawn smaller,
        keeping its proportions, so that its text stays sharp. Vision models scale down images
        whose long edge is larger than about 1568 pixels, so that's a good size for an image meant
        for one. Defaults to `None` (no limit). Ignored for PDF output.
    renderer
        A `nokap.Renderer` (a running browser) to capture with, which sets which Chrome is used
        and when it's closed (the capture doesn't close it). If `None` (the default), nokap's
        shared browser is used, which is started the first time it's needed and kept running.
    alt_text
        The image's alternative text, if not the description from `describe()`. Defaults to `None`
        (the description).
    engine
        What draws a PNG image: `"auto"` (the default) for the browser, or gridwell if no browser
        is found or one doesn't start; `"browser"` for the browser only; or `"gridwell"` for
        gridwell only. gridwell needs installing (`pip install "great_tables[gridwell]"`), and uses
        only `expand=` (its largest side, for four), `zoom=` and `max_size=`. When gridwell draws
        the image because no browser could, the `diagnostics` say so, as its layout and fonts can
        differ from the HTML's. The other formats need the browser.

    Returns
    -------
    TableImage
        The image or PDF, with its format, size, timing, diagnostics and alternative text.

    Examples
    --------
    Let's make a table from a small subset of the `gtcars` dataset and get it as a PNG image.

    ```python
    from great_tables import GT, data
    import polars as pl

    gtcars_mini = (
        data.pl.gtcars
        .select(["mfr", "model", "msrp"])
        .head(5)
    )

    cap = (
        GT(gtcars_mini)
        .tab_header(title="Some Cars from gtcars")
        .fmt_currency(columns="msrp")
        .as_image()
    )

    cap.width, cap.height
    ```

    The image's bytes are in `cap.data`. As a data URL, the image can go straight into the `src=`
    of an HTML `<img>` tag, with its alternative text (escaped, as it's plain text) in `alt=`.

    ```python
    import html

    img = f'<img src="{cap.data_url()}" alt="{html.escape(cap.alt_text)}">'
    ```

    For a vision model, get the image at its natural size (`zoom=1`) and no larger than 1568 pixels
    on its long edge. Here's the image as a block of a message for the Claude API.

    ```python
    cap = GT(gtcars_mini).fmt_currency(columns="msrp").as_image(zoom=1, max_size=1568)

    image_block = {
        "type": "image",
        "source": {"type": "base64", "media_type": cap.mime_type, "data": cap.base64()},
    }
    ```

    To capture tables with a browser of your own, start one with `nokap.Renderer()` and pass it to
    each capture. It's closed at the end of the `with` block.

    ```python
    import nokap

    with nokap.Renderer() as renderer:
        images = [
            GT(gtcars_mini.filter(pl.col("mfr") == mfr)).as_image(renderer=renderer)
            for mfr in ["Ford", "Ferrari"]
        ]
    ```
    """
    from ._image import TableImage

    capture = _capture(
        self,
        format=format,
        selector=selector,
        expand=expand,
        zoom=zoom,
        delay=delay,
        vwidth=vwidth,
        vheight=vheight,
        max_size=max_size,
        renderer=renderer,
        engine=engine,
    )
    if alt_text is None:
        alt_text = self.describe()

    return TableImage._from_capture(capture, alt_text=alt_text)


def _capture(
    self: GT,
    *,
    engine: Engine = "browser",
    renderer: Renderer | None = None,
    start_renderer: Callable[[], Renderer] | None = None,
    **options: Any,
) -> Capture:
    """The table captured with a headless browser, as by `as_image()`, with the options of
    `nokap.capture()` (like `block_network=`, which `as_image()` doesn't have), or drawn by
    gridwell (as `engine=` says).

    `start_renderer` gives the browser (in place of `renderer`) when it's needed, so that a browser
    that doesn't start is drawn without, as one that isn't found is.
    """
    import nokap

    def with_browser() -> Capture:
        html = as_raw_html(pin_mode(self)._replace(_shared_css=False))
        found = start_renderer() if start_renderer is not None else renderer
        return nokap.capture(html=html, renderer=found, **options)

    def with_gridwell(reason: str | None) -> Capture:
        return _gridwell_capture(self, reason, **options)

    return _draw(engine, options.get("format", "png"), with_browser, with_gridwell)
