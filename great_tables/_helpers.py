from __future__ import annotations

import random
import re
import string
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, ClassVar, Literal, TypeAlias, TypeVar

from ._text import (
    BaseText,
    Html,
    Md,
    _html_escape,
    _latex_escape,
    _md_html_inline,
    _md_latex_inline,
)

if TYPE_CHECKING:
    from collections.abc import Callable

    from typing_extensions import Self

_OptionT = TypeVar("_OptionT", int, str)

FontStackName: TypeAlias = Literal[
    "system-ui",
    "transitional",
    "old-style",
    "humanist",
    "geometric-humanist",
    "classical-humanist",
    "neo-grotesque",
    "monospace-slab-serif",
    "monospace-code",
    "industrial",
    "rounded-sans",
    "slab-serif",
    "antique",
    "didone",
    "handwritten",
]
"""A font stack's name.

The `stack=` argument of [`opt_table_font()`](`great_tables.GT.opt_table_font`) takes one, as does
[`system_fonts()`](`great_tables.system_fonts`).
"""


FONT_STACKS = {
    "system-ui": [
        "system-ui",
        "sans-serif",
    ],
    "transitional": [
        "Charter",
        "Bitstream Charter",
        "Sitka Text",
        "Cambria",
        "serif",
    ],
    "old-style": [
        "Iowan Old Style",
        "Palatino Linotype",
        "URW Palladio L",
        "P052",
        "serif",
    ],
    "humanist": [
        "Seravek",
        "Gill Sans Nova",
        "Ubuntu",
        "Calibri",
        "DejaVu Sans",
        "source-sans-pro",
        "sans-serif",
    ],
    "geometric-humanist": [
        "Avenir",
        "Montserrat",
        "Corbel",
        "URW Gothic",
        "source-sans-pro",
        "sans-serif",
    ],
    "classical-humanist": [
        "Optima",
        "Candara",
        "Noto Sans",
        "source-sans-pro",
        "sans-serif",
    ],
    "neo-grotesque": [
        "Inter",
        "Roboto",
        "Helvetica Neue",
        "Arial Nova",
        "Nimbus Sans",
        "Arial",
        "sans-serif",
    ],
    "monospace-slab-serif": [
        "Nimbus Mono PS",
        "Courier New",
        "monospace",
    ],
    "monospace-code": [
        "ui-monospace",
        "Cascadia Code",
        "Source Code Pro",
        "Menlo",
        "Consolas",
        "DejaVu Sans Mono",
        "monospace",
    ],
    "industrial": [
        "Bahnschrift",
        "DIN Alternate",
        "Franklin Gothic Medium",
        "Nimbus Sans Narrow",
        "sans-serif-condensed",
        "sans-serif",
    ],
    "rounded-sans": [
        "ui-rounded",
        "Hiragino Maru Gothic ProN",
        "Quicksand",
        "Comfortaa",
        "Manjari",
        "Arial Rounded MT",
        "Arial Rounded MT Bold",
        "Calibri",
        "source-sans-pro",
        "sans-serif",
    ],
    "slab-serif": [
        "Rockwell",
        "Rockwell Nova",
        "Roboto Slab",
        "DejaVu Serif",
        "Sitka Small",
        "serif",
    ],
    "antique": [
        "Superclarendon",
        "Bookman Old Style",
        "URW Bookman",
        "URW Bookman L",
        "Georgia Pro",
        "Georgia",
        "serif",
    ],
    "didone": [
        "Didot",
        "Bodoni MT",
        "Noto Serif Display",
        "URW Palladio L",
        "P052",
        "Sylfaen",
        "serif",
    ],
    "handwritten": [
        "Segoe Print",
        "Bradley Hand",
        "Chilanka",
        "TSCu_Comic",
        "casual",
        "cursive",
    ],
}

# The fonts that end every stack from `system_fonts()`, for drawing emoji
_EMOJI_FONTS = ["Apple Color Emoji", "Segoe UI Emoji", "Segoe UI Symbol", "Noto Color Emoji"]


class _StubSentinel:
    """Sentinel that refers to the stub column(s) in column-selection helpers.

    Use the module-level `stub` instance (importable from `great_tables`) rather than instantiating
    this class directly. The sentinel is hashable and can therefore be used as a dictionary key,
    (e.g., `cols_width(cases={stub: "250px"})`). Calling it, as in `stub(1)`, gives a sentinel for a
    single level of a hierarchical stub, counted from the right.
    """

    _instance: ClassVar[_StubSentinel | None] = None
    _level: int | None = None

    # (Not `Self`: the shared instance is a `_StubSentinel`, whatever `cls` is)
    def __new__(cls, level: int | None = None) -> _StubSentinel:  # noqa: PYI034
        if level is not None:
            obj = super().__new__(cls)
            obj._level = level
            return obj

        # Singleton so that `stub is stub` holds everywhere.
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __call__(self, n: int | None = None) -> _StubSentinel:
        if self._level is not None:
            raise TypeError(f"`{self!r}` refers to a single stub column and can't be called.")
        if n is None:
            return self
        if isinstance(n, bool) or not isinstance(n, int) or n < 1:
            raise ValueError(f"`stub(n)` needs a positive integer for `n`, but got {n!r}.")
        return _StubSentinel(n)

    def __repr__(self) -> str:
        return "stub" if self._level is None else f"stub({self._level})"

    def __hash__(self) -> int:
        if self._level is None:
            return hash("__great_tables_stub__")
        return hash(("__great_tables_stub__", self._level))

    def __eq__(self, other: object) -> bool:
        return isinstance(other, _StubSentinel) and other._level == self._level


stub = _StubSentinel()
"""Sentinel for selecting the stub column(s).

Use it in [`cols_width()`](`great_tables.GT.cols_width`), or in the `columns=` of methods that can
target the stub (e.g., the `fmt_*()` methods, or [`cols_hide()`](`great_tables.GT.cols_hide`)), as
in `fmt_number(columns=stub)`. It refers to the stub whatever its column is named, so the same code
works for tables with different stubs. Methods that don't apply to the stub (e.g., spanners) skip
it, just as they skip a stub column given by name.

With a hierarchical stub (where `rowname_col=` is a list of columns), `stub` refers to every stub
column. Call it with a number to refer to a single level, counting from the right: `stub(1)` is the
last (row label) column, `stub(2)` the one to its left, and so on.

Examples
--------
Pass `stub` as a dictionary key to set the width of the stub column without risking a collision
with a data column named `"stub"`.

```{python}
from great_tables import GT, exibble, stub

GT(exibble[["row", "num", "char"]], rowname_col="row").cols_width(
    cases={stub: "150px", "num": "100px"}
)
```

With a hierarchical stub, `stub(1)` and `stub(2)` set the widths of its two columns separately.

```{python}
GT(exibble[["group", "row", "num"]].head(4), rowname_col=["group", "row"]).cols_width(
    cases={stub(2): "120px", stub(1): "80px"}
)
```

The stub's values can be formatted like any column's. Here the stub holds doses, which
[`fmt_number()`](`great_tables.GT.fmt_number`) gives one decimal place and a unit.

```{python}
import polars as pl

df = pl.DataFrame({"dose": [0.5, 1, 2.5], "response": [12.1, 25.4, 47.9]})

GT(df, rowname_col="dose").fmt_number(columns=stub, decimals=1, pattern="{x} mg")
```
"""


def px(x: float) -> str:
    """
    Helper for providing a CSS length value in pixels.

    Many arguments take a CSS length as a string, like font sizes (in
    [`style.text()`](`great_tables.style.text`)), line widths (in
    [`style.borders()`](`great_tables.style.borders`)), or the many sizes of
    [`tab_options()`](`great_tables.GT.tab_options`). The `px()` helper writes a number as a length
    in pixels, so that `px(12)` is `"12px"` and `px(1.5)` is `"1.5px"`, which reads better than
    the string when the number is worked out in code.

    A length in pixels is a fixed size, whatever the size around it. For a size relative to
    something else (like a width relative to the table's container), use the analogous
    [`pct()`](`great_tables.pct`) helper.

    Parameters
    ----------
    x
        The integer or float value to format as a string (e.g., `"12px"`) for some arguments that
        can take values as units of pixels.

    Returns
    -------
    str
        The value as a CSS length in pixels (e.g., `"12px"`).

    Examples
    --------
    The `px()` helper turns a number into a CSS length in pixels.

    ```{python}
    from great_tables import px

    px(12)
    ```

    Here, `px()` gives the font size of the `num` column's values and the thickness of the line
    under the `char` column's values.

    ```{python}
    from great_tables import GT, exibble, loc, style

    (
        GT(exibble[["num", "char"]].head(3))
        .tab_style(style=style.text(size=px(18)), locations=loc.body(columns="num"))
        .tab_style(
            style=style.borders(sides="bottom", color="steelblue", weight=px(3)),
            locations=loc.body(columns="char"),
        )
    )
    ```
    """
    return f"{x}px"


def pct(x: float) -> str:
    """
    Helper for providing a CSS length value as a percentage.

    Some sizes are best given relative to something else: a table as wide as 60% of the page, or
    text at 80% of the size it would otherwise have. The `pct()` helper writes a number as a CSS
    percentage, so that `pct(80)` is `"80%"` and `pct(12.5)` is `"12.5%"`, for arguments that take
    a CSS length as a string.

    What a percentage is relative to depends on the property: for a font size (as in
    [`style.text()`](`great_tables.style.text`)) it's the size of the surrounding text, and for a
    width (as in `table_width=` of [`tab_options()`](`great_tables.GT.tab_options`)) it's the
    width of the container. For a fixed size, use the analogous [`px()`](`great_tables.px`)
    helper.

    Parameters
    ----------
    x
        The integer or float value to format as a string-based percentage value for some arguments
        that can take percentage values.

    Returns
    -------
    str
        The value as a CSS percentage (e.g., `"80%"`).

    Examples
    --------
    The `pct()` helper turns a number into a CSS percentage.

    ```{python}
    from great_tables import pct

    pct(80)
    ```

    Here, `pct()` sets the table's width to 60% of the width of its container, and the font size of
    the `char` column's values to 80% of the size they'd otherwise have.

    ```{python}
    from great_tables import GT, exibble, loc, style

    (
        GT(exibble[["num", "char"]].head(3))
        .tab_options(table_width=pct(60))
        .tab_style(style=style.text(size=pct(80)), locations=loc.body(columns="char"))
    )
    ```
    """
    return f"{x}%"


def md(text: str) -> Md:
    """Interpret input text as Markdown-formatted text.

    Text in a table often needs a little formatting: a word in bold in the title, a link in a
    source note, a column label in italics. Text given as a plain string is shown as it is, with
    any `*` or `<` in it shown as such. Wrapping it in `md()` marks it as Markdown, so that
    `md("A **small** table")` has "small" in bold.

    Markdown text can be given wherever a method takes text for the table's parts: the title and
    subtitle ([`tab_header()`](`great_tables.GT.tab_header`)), column labels
    ([`cols_label()`](`great_tables.GT.cols_label`)), spanners, the stubhead, footnotes and source
    notes. In HTML output it becomes HTML (with any HTML in it kept), and in LaTeX output it becomes
    the matching LaTeX, so that bold text is `\\textbf{}` and code is `\\texttt{}`.

    TeX math can be written between dollar signs: `$...$` for inline math and `$$...$$` for display
    math. In HTML output it's typeset as MathML, which browsers draw without any script, and in
    LaTeX output it becomes `\\(...\\)`. Dollar amounts like `"$5 or $10"` aren't read as math (an
    opening `$` must be followed by a non-space character, and a closing `$` can't be followed by a
    digit), and a dollar sign can be escaped as `\\$`. Text in units notation, inside `{{ }}`, is
    formatted as units (see [`define_units()`](`great_tables.define_units`)).

    For text with HTML of your own, use [`html()`](`great_tables.html`) instead. For Markdown in
    the cells of the table body, use [`fmt_markdown()`](`great_tables.GT.fmt_markdown`) on the
    columns that have it.

    Parameters
    ----------
    text
        The text that is understood to contain Markdown formatting.

    Returns
    -------
    Md
        The text, marked as Markdown. It can be given wherever a method takes text that may be
        formatted (a title, a column label, a source note, and so on).

    Examples
    --------
    Here, `md()` gives the table's title some bold text, its subtitle a link, and one of its
    column labels some italic text.

    ```{python}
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

    Math in the title and a source note, and units in a column label:

    ```{python}
    from great_tables import GT, md
    import polars as pl

    (
        GT(pl.DataFrame({"t": [0.5, 1.0, 1.5], "d": [1.23, 4.91, 11.04]}))
        .tab_header(title=md("Free fall: $d = \\tfrac{1}{2} g t^2$"))
        .cols_label(t=md("Time ({{s}})"), d=md("Distance ({{m}})"))
        .tab_source_note(md("With $g \\approx 9.81$ {{m s^-2}}."))
    )
    ```

    See [`tab_header()`](`great_tables.GT.tab_header`) and
    [`tab_source_note()`](`great_tables.GT.tab_source_note`) for more examples.
    """
    return Md(text=text)


def html(text: str) -> Html:
    """Interpret input text as HTML-formatted text.

    Some text needs more than Markdown can give: a colored word, a subscript, an image, or an
    element with attributes of its own. Text given as a plain string is shown as it is, with any
    `<` in it escaped. Wrapping it in `html()` marks it as HTML, so that it goes into the table's
    HTML as it is, tags and all.

    HTML text can be given wherever a method takes text for the table's parts: the title and
    subtitle ([`tab_header()`](`great_tables.GT.tab_header`)), column labels
    ([`cols_label()`](`great_tables.GT.cols_label`)), spanners, the stubhead, footnotes and source
    notes. It isn't checked, so an unclosed tag can spill into the rest of the table. In LaTeX
    output the tags are dropped and the text that's left is escaped.

    For bold, italics, code and links, [`md()`](`great_tables.md`) is simpler and also works in
    LaTeX output. In the cells of the table body, HTML in the values is escaped, but
    [`fmt_markdown()`](`great_tables.GT.fmt_markdown`) keeps it (along with rendering any
    Markdown), as does a [`fmt()`](`great_tables.GT.fmt`) function that returns `html()` text.

    Parameters
    ----------
    text
        The text that is understood to contain HTML formatting.

    Returns
    -------
    Html
        The text, marked as HTML. It can be given wherever a method takes text that may be
        formatted (a title, a column label, a source note, and so on).

    Examples
    --------
    Here, `html()` gives the table's title some colored text, and one of its column labels a
    subscript.

    ```{python}
    from great_tables import GT, exibble, html

    (
        GT(exibble[["num", "char"]].head(3))
        .tab_header(title=html("A <span style='color: steelblue;'>small</span> table"))
        .cols_label(num=html("num<sub>1</sub>"))
    )
    ```

    See [`tab_header()`](`great_tables.GT.tab_header`) for more examples.
    """
    return Html(text=text)


def random_id(n: int = 10) -> str:
    """Helper for creating a random `id` for an output table.

    A table's `id` is the `id=` attribute of the HTML element that holds it, which CSS (as in
    [`opt_css()`](`great_tables.GT.opt_css`)) can use to target that table alone. Give one with
    `GT(id=)` or [`with_id()`](`great_tables.GT.with_id`).

    Parameters
    ----------
    n
        The number of lowercase letters to use in the random ID string. Defaults to 10.

    Returns
    -------
    str
        A string that constitutes a random ID value.

    Examples
    --------
    Each call gives a new string of random lowercase letters.

    ```{python}
    from great_tables import random_id

    random_id(), random_id(n=5)
    ```

    Here, the table gets a random ID, which its CSS is then scoped to.

    ```{python}
    from great_tables import GT, exibble

    GT(exibble[["num", "char"]].head(3)).with_id(random_id())
    ```
    """
    return "".join(random.choices(letters(), k=n))


def css_escape_id(ident: str) -> str:
    """Escape `ident` for use as a CSS identifier, as `CSS.escape()` does.

    `<` is escaped too, since it can't appear as-is in a `<style>` element's text.
    """
    out: list[str] = []
    for i, char in enumerate(ident):
        code = ord(char)
        if code == 0:
            out.append("\ufffd")
        elif (
            0x01 <= code <= 0x1F
            or code == 0x7F
            or (i == 0 and char.isdigit() and char.isascii())
            or (i == 1 and char.isdigit() and char.isascii() and ident[0] == "-")
            or char == "<"
        ):
            out.append(f"\\{code:x} ")
        elif i == 0 and char == "-" and len(ident) == 1:
            out.append("\\-")
        elif code >= 0x80 or char in "-_" or (char.isascii() and char.isalnum()):
            out.append(char)
        else:
            out.append(f"\\{char}")
    return "".join(out)


def css_escape_value(value: str) -> str:
    """Escape a CSS declaration value so it can't end the declaration, the rule, or a `<style>` tag.

    Ordinary values such as `100px` and `rgba(128,128,128,0.05)` are unchanged. Quotes are left
    as they are, since a font stack writes them on purpose, and so is an escape that's already
    there (like the `\\'` in `'O\\'Reilly Sans'`), so escaping a value twice changes nothing.
    """
    out: list[str] = []
    chars = iter(value)
    for char in chars:
        code = ord(char)
        if char == "\\":
            escaped = next(chars, None)
            if escaped is None:
                out.append("\\\\")
            elif escaped == "<" or ord(escaped) < 0x20 or ord(escaped) == 0x7F:
                out.append(f"\\\\\\{ord(escaped):x} ")
            else:
                out.append(f"\\{escaped}")
        elif char in ";{}":
            out.append(f"\\{char}")
        elif char == "<" or code < 0x20 or code == 0x7F:
            out.append(f"\\{code:x} ")
        else:
            out.append(char)
    return "".join(out)


def letters() -> list[str]:
    """
    Lowercase letters of the Roman alphabet.

    Returns
    -------
    list[str]
        The 26 lowercase letters of the Roman alphabet.
    """
    return list(string.ascii_lowercase)


def LETTERS() -> list[str]:
    """
    Uppercase letters of the Roman alphabet.

    Returns
    -------
    list[str]
        The 26 uppercase letters of the Roman alphabet.
    """
    return list(string.ascii_uppercase)


@dataclass
class GoogleFont:
    font: str

    def __repr__(self) -> str:
        return f"{type(self).__name__}({self.font})"

    def make_import_stmt(self) -> str:
        return f"@import url('https://fonts.googleapis.com/css2?family={self.font.replace(' ', '+')}&display=swap');"

    def get_font_name(self) -> str:
        return self.font


def google_font(name: str) -> GoogleFont:
    """Specify a font from the *Google Fonts* service.

    The fonts that a table can count on are those of the reader's system, which vary from one
    system to the next. Google Fonts serves many free fonts over the web, so that a table can have
    the same distinctive font wherever it's shown. The `google_font()` helper names one of these
    fonts, as in `google_font("IBM Plex Mono")`, for use where a font is given.

    There are two such places: `font=` in [`opt_table_font()`](`great_tables.GT.opt_table_font`),
    for the font of the whole table, and `font=` in [`style.text()`](`great_tables.style.text`)
    (used with [`tab_style()`](`great_tables.GT.tab_style`)), for the font of some cells. Either
    way, the table's CSS gets an `@import` rule that loads the font from Google Fonts, so the font
    is shown only where the reader is online. Give fallback fonts after it (as a list in
    `opt_table_font()`) for when it isn't. The name must be that of a font on Google Fonts, as it
    isn't checked.

    Fonts only reach HTML output (and images made from it), so a Google Font has no effect in
    LaTeX output. For fonts that need no download, see the stacks of
    [`system_fonts()`](`great_tables.system_fonts`).

    Parameters
    ----------
    name
        The name of the Google Font to use.

    Returns
    -------
    GoogleFont
        A GoogleFont object, which contains the name of the font and methods for incorporating the
        font in HTML output tables.

    Examples
    --------
    Let's use the `exibble` dataset to create a table of two columns and eight rows. We'll replace
    missing values with em dashes using [`sub_missing()`](`great_tables.GT.sub_missing`). For text
    in the time column, we will use the font called `"IBM Plex Mono"` which is available from Google
    Fonts. This is defined inside the `google_font()` call, itself within the
    [`style.text()`](`great_tables.style.text`) method that's applied to the `style=` parameter of
    [`tab_style()`](`great_tables.GT.tab_style`).

    ```{python}
    from great_tables import GT, exibble, style, loc, google_font

    (
        GT(exibble[["char", "time"]])
        .sub_missing()
        .tab_style(
            style=style.text(font=google_font(name="IBM Plex Mono")),
            locations=loc.body(columns="time")
        )
    )
    ```

    We can use a subset of the `sp500` dataset to create a small table. With
    [`fmt_currency()`](`great_tables.GT.fmt_currency`), we can display values as monetary values.
    Then, we'll set a larger font size for the table and opt to use the `"Merriweather"` font by
    calling `google_font()` within [`opt_table_font()`](`great_tables.GT.opt_table_font`). In cases
    where that font may not materialize, we include two font fallbacks: `"Cochin"` and the catchall
    `"Serif"` group.

    ```{python}
    from great_tables import GT, google_font
    from great_tables.data import sp500

    (
        GT(sp500.drop(columns=["volume", "adj_close"]).head(10))
        .fmt_currency(columns=["open", "high", "low", "close"])
        .tab_options(table_font_size="20px")
        .opt_table_font(font=[google_font(name="Merriweather"), "Cochin", "Serif"])
    )
    ```
    """

    return GoogleFont(font=name)


@dataclass(frozen=True)
class GoogleFontImports:
    imports: frozenset[str] = field(default_factory=frozenset[str])

    def add(self, import_stmt: str) -> GoogleFontImports:
        return GoogleFontImports(self.imports | frozenset([import_stmt]))

    def to_css(self) -> str:
        return "\n".join(sorted(self.imports))


def system_fonts(name: FontStackName = "system-ui") -> list[str]:
    """Get a themed font stack that works well across systems.

    A font named in CSS is used only if the reader's system has it, so a table's font is given as
    a stack: a list of fonts, of which the first one the system has is used. Choosing fonts that
    look alike across Windows, macOS, Linux, Android and iOS takes some research, which
    `system_fonts()` has done. It gives a stack by name, as a list of font names, so that
    `system_fonts("old-style")` starts with `'Iowan Old Style'` and `'Palatino Linotype'`.

    There are 15 stacks, each with a theme (described below): `"system-ui"` (the default),
    `"transitional"`, `"old-style"` and so on. Each ends with a generic family (like `serif` or
    `monospace`) and emoji fonts, so that some font is always found, and the fonts are ones that
    systems come with, with nothing to download. Any other name raises a `ValueError`.

    A stack's name goes to `stack=` in [`opt_table_font()`](`great_tables.GT.opt_table_font`),
    where the stack becomes the table's fonts (and `font=` there can put another font in front of
    it). The list itself can be given to `font=` in [`style.text()`](`great_tables.style.text`),
    to set the font of only some cells, or to `table_font_names=` in
    [`tab_options()`](`great_tables.GT.tab_options`). Each call gives a new list, so changing it
    doesn't change the stack. To see every stack drawn with the fonts on your own device, along
    with an example table in each one, see the [*Themed Font
    Stacks*](../user-guide/table-options.qmd#themed-font-stacks) section of the **User Guide**.

    Parameters
    ----------
    name
        The name of a font stack. Must be drawn from the set of `"system-ui"` (the default),
        `"transitional"`, `"old-style"`, `"humanist"`, `"geometric-humanist"`,
        `"classical-humanist"`, `"neo-grotesque"`, `"monospace-slab-serif"`, `"monospace-code"`,
        `"industrial"`, `"rounded-sans"`, `"slab-serif"`, `"antique"`, `"didone"`, and
        `"handwritten"`.

    Returns
    -------
    list[str]
        A list of font names that make up the font stack.

    The font stacks and the individual fonts used by platform
    ---------------------------------------------------------
    ### System UI (`"system-ui"`)

    ```css
    font-family: system-ui, sans-serif;
    ```

    The operating system interface's default typefaces are known as system UI fonts. They contain a
    variety of font weights, are quite readable at small sizes, and are perfect for UI elements.
    These typefaces serve as a great starting point for text in data tables and so this font stack
    is the default for **Great Tables**.

    ### Transitional (`"transitional"`)

    ```css
    font-family: Charter, 'Bitstream Charter', 'Sitka Text', Cambria, serif;
    ```

    The Enlightenment saw the development of transitional typefaces, which combine Old Style and
    Modern typefaces. *Times New Roman*, a transitional typeface created for the Times of London
    newspaper, is among the most well-known instances of this style.

    ### Old Style (`"old-style"`)

    ```css
    font-family: 'Iowan Old Style', 'Palatino Linotype', 'URW Palladio L', P052, serif;
    ```

    Old style typefaces were created during the Renaissance and are distinguished by diagonal
    stress, a lack of contrast between thick and thin strokes, and rounded serifs. *Garamond* is
    among the most well-known instances of an antique typeface.

    ### Humanist (`"humanist"`)

    ```css
    font-family: Seravek, 'Gill Sans Nova', Ubuntu, Calibri, 'DejaVu Sans', source-sans-pro, sans-serif;
    ```

    Low contrast between thick and thin strokes and organic, calligraphic forms are traits of
    humanist typefaces. These typefaces, which draw their inspiration from Renaissance calligraphy,
    are frequently regarded as being more readable and easier to read than other sans serif
    typefaces.

    ### Geometric Humanist (`"geometric-humanist"`)

    ```css
    font-family: Avenir, Montserrat, Corbel, 'URW Gothic', source-sans-pro, sans-serif;
    ```

    Clean, geometric forms and consistent stroke widths are characteristics of geometric humanist
    typefaces. These typefaces, which are frequently used for headlines and other display purposes,
    are frequently thought to be contemporary and slick in appearance. A well-known example of this
    classification is *Futura*.

    ### Classical Humanist (`"classical-humanist"`)

    ```css
    font-family: Optima, Candara, 'Noto Sans', source-sans-pro, sans-serif;
    ```

    The way the strokes gradually widen as they approach the stroke terminals without ending in a
    serif is what distinguishes classical humanist typefaces. The stone carving on Renaissance-era
    tombstones and classical Roman capitals served as inspiration for these typefaces.

    ### Neo-Grotesque (`"neo-grotesque"`)

    ```css
    font-family: Inter, Roboto, 'Helvetica Neue', 'Arial Nova', 'Nimbus Sans', Arial, sans-serif;
    ```

    Neo-grotesque typefaces are a form of sans serif that originated in the late 19th and early 20th
    centuries. They are distinguished by their crisp, geometric shapes and regular stroke widths.
    *Helvetica* is among the most well-known examples of a Neo-grotesque typeface.

    ### Monospace Slab Serif (`"monospace-slab-serif"`)

    ```css
    font-family: 'Nimbus Mono PS', 'Courier New', monospace;
    ```

    Monospace slab serif typefaces are distinguished by their fixed-width letters, which are the
    same width irrespective of their shape, and their straightforward, geometric forms. For reports,
    tabular work, and technical documentation, this technique is used to simulate typewriter output.

    ### Monospace Code (`"monospace-code"`)

    ```css
    font-family: ui-monospace, 'Cascadia Code', 'Source Code Pro', Menlo, Consolas, 'DejaVu Sans Mono', monospace;
    ```

    Specifically created for use in programming and other technical applications, monospace code
    typefaces are used in these fields. These typefaces are distinguished by their clear, readable
    forms and monospaced design, which ensures that all letters and characters are the same width.

    ### Industrial (`"industrial"`)

    ```css
    font-family: Bahnschrift, 'DIN Alternate', 'Franklin Gothic Medium', 'Nimbus Sans Narrow', sans-serif-condensed, sans-serif;
    ```

    The development of industrial typefaces began in the late 19th century and was greatly
    influenced by the industrial and technological advancements of the time. Industrial typefaces
    are distinguished by their strong sans serif letterforms, straightforward appearance, and use of
    geometric shapes and straight lines.

    ### Rounded Sans (`"rounded-sans"`)

    ```css
    font-family: ui-rounded, 'Hiragino Maru Gothic ProN', Quicksand, Comfortaa, Manjari, 'Arial Rounded MT', 'Arial Rounded MT Bold', Calibri, source-sans-pro, sans-serif;
    ```

    The rounded, curved letterforms that define rounded typefaces give them a softer, friendlier
    appearance. The typeface's rounded edges give it a more natural and playful feel, making it
    appropriate for use in casual or kid-friendly designs. Since the 1950s, the rounded sans-serif
    design has gained popularity and is still frequently used in branding, graphic design, and other
    fields.

    ### Slab Serif (`"slab-serif"`)

    ```css
    font-family: Rockwell, 'Rockwell Nova', 'Roboto Slab', 'DejaVu Serif', 'Sitka Small', serif;
    ```

    Slab Serif typefaces are distinguished by the thick, block-like serifs that appear at the ends
    of each letterform. Typically, these serifs are unbracketed, which means that they do not have
    any curved or tapered transitions to the letter's main stroke.

    ### Antique (`"antique"`)

    ```css
    font-family: Superclarendon, 'Bookman Old Style', 'URW Bookman', 'URW Bookman L', 'Georgia Pro', Georgia, serif;
    ```

    Serif typefaces that were popular in the 19th century include antique typefaces, also referred
    to as Egyptians. They are distinguished by their thick, uniform stroke weight and block-like
    serifs. The typeface *Clarendon* is a highly regarded example of this style and *Superclarendon*
    is a modern take on that revered typeface.

    ### Didone (`"didone"`)

    ```css
    font-family: Didot, 'Bodoni MT', 'Noto Serif Display', 'URW Palladio L', P052, Sylfaen, serif;
    ```

    Didone typefaces, also referred to as Modern typefaces, are distinguished by their vertical
    stress, sharp contrast between thick and thin strokes, and hairline serifs without bracketing.
    The Didone style first appeared in the late 18th century and became well-known in the early
    19th century. *Bodoni* and *Didot* are two of the most well-known typefaces in this category.

    ### Handwritten (`"handwritten"`)

    ```css
    font-family: 'Segoe Print', 'Bradley Hand', Chilanka, TSCu_Comic, casual, cursive;
    ```

    The appearance and feel of handwriting are replicated by handwritten typefaces. Although there
    are a wide variety of handwriting styles, this font stack tends to use a more casual and
    commonplace style. In regards to these types of fonts in tables, one can say that any table
    having a handwritten font will evoke a feeling of gleefulness.

    Examples
    --------
    Using select columns from the `exibble` dataset, let's create a table with a number of
    components added. Following that, we'll set a font for the entire table using the
    `tab_options()` method with the `table_font_names` parameter. Instead of passing a list of font
    names, we'll use the `system_fonts()` helper function to get a font stack. In this case, we'll
    use the `"industrial"` font stack.

    ```{python}
    from great_tables import GT, exibble, md, system_fonts

    (
      GT(
        exibble[["num", "char", "currency", "row", "group"]],
        rowname_col="row",
        groupname_col="group"
      )
      .tab_header(
        title=md("Data listing from **exibble**"),
        subtitle=md("`exibble` is a **Great Tables** dataset.")
      )
      .fmt_number(columns="num")
      .fmt_currency(columns="currency")
      .tab_source_note(source_note="This is only a subset of the dataset.")
      .opt_align_table_header(align="left")
      .tab_options(table_font_names=system_fonts("industrial"))
    )
    ```

    Invoking the `system_fonts()` helper function with the `"industrial"` argument will return a
    list of font names that make up the font stack. This is exactly the type of input that the
    `table_font_names` parameter requires.
    """
    return _get_font_stack(name)


def _get_font_stack(name: FontStackName = "system-ui", add_emoji: bool = True) -> list[str]:
    font_stack = FONT_STACKS.get(name)

    if font_stack is None:
        valid = ", ".join(f'"{x}"' for x in FONT_STACKS)
        raise ValueError(f"Invalid font stack name: {name} (it must be one of {valid}).")

    # The stack is copied, so that neither the emoji fonts nor any change the caller makes to the
    # list alter the stack in `FONT_STACKS`
    return [*font_stack, *_EMOJI_FONTS] if add_emoji else list(font_stack)


def _generate_tokens_list(units_notation: str) -> list[str]:
    # Remove any surrounding double braces before splitting the string into a list of tokens
    tokens_list = re.sub(r"^\{\{\s*|\s*\}\}$", "", units_notation).split()

    # Replace any instances of `/<text>` with `<text>^-1`, and split inline slashes
    # (e.g., `x10^9/L` -> `["x10^9", "/", "L"]`) so a slash after an exponent or subscript
    # starts a new unit rather than becoming part of the exponent or subscript
    expanded_tokens: list[str] = []
    for token in tokens_list:
        if re.match(r"^/", token) and len(token) > 1:
            expanded_tokens.append(_invert_slashed_unit(token))
        else:
            expanded_tokens.extend(_split_inline_slashes(token))

    return expanded_tokens


def _split_inline_slashes(token: str) -> list[str]:
    # URLs, chemical formulas, and units in italics with underscores (`_m/s_`) are kept whole
    if (
        "/" not in token
        or "://" in token
        or len(token) < 3
        or (re.match(r"^%.*%$", token) and len(token) > 2)
        or re.fullmatch(r"_[^_].*_", token)
    ):
        return [token]

    parts: list[str] = []
    start = 0
    bracket_depth = 0
    angle_depth = 0
    paren_depth = 0
    in_double_star = False
    in_single_star = False
    # Start of the exponent or subscript that the current part ends with, if any
    script_start: int | None = None
    i = 0
    n = len(token)

    while i < n:
        ch = token[i]
        if ch == "*" and i + 1 < n and token[i + 1] == "*":
            in_double_star = not in_double_star
            i += 2
            continue
        at_top_level = (
            bracket_depth == 0
            and angle_depth == 0
            and paren_depth == 0
            and not in_double_star
            and not in_single_star
        )
        if ch in "^_" and at_top_level:
            script_start = i + 1
        elif ch == "*":
            in_single_star = not in_single_star
        elif ch == "[":
            bracket_depth += 1
        elif ch == "]" and bracket_depth > 0:
            bracket_depth -= 1
        elif ch == "<":
            angle_depth += 1
        elif ch == ">" and angle_depth > 0:
            angle_depth -= 1
        elif ch == "(" and (i > 0 or paren_depth > 0):
            paren_depth += 1
        elif ch == ")" and paren_depth > 0:
            paren_depth -= 1
        elif (
            ch == "/"
            and i > start
            and i + 1 < n
            and token[i - 1] != "/"
            and token[i + 1] != "/"
            and at_top_level
            and _slash_ends_script(token, script_start, i)
        ):
            parts.append(token[start:i])
            parts.append("/")
            start = i + 1
            script_start = None
        i += 1

    if not parts:
        return [token]

    parts.append(token[start:])
    return parts


def _slash_ends_script(token: str, script_start: int | None, slash_pos: int) -> bool:
    # A slash after a numeric exponent or subscript starts a new unit (`x10^9/L`) unless a number
    # follows it, since then it's a fraction (`m^1/2`, `t_1/2`). A slash after any other exponent
    # or subscript (`e^x/y`) is part of it, and one after a parenthesized group always ends it
    if script_start is None:
        return True

    script = token[script_start:slash_pos]

    if re.fullmatch(r"\(.*\)", script):
        return True

    if re.fullmatch(r"[+-]?\d+(?:\.\d+)?(?:/\d+)?", script):
        return not re.match(r"\d", token[slash_pos + 1])

    return False


def _invert_slashed_unit(token: str) -> str:
    # `/<unit>` is `<unit>^-1`, so an exponent already on the unit is negated rather than
    # followed by a second one (`/m^3` is `m^-3`, not `m^3^-1`)
    unit = token[1:]

    if "^" not in unit:
        return unit + "^-1"

    base, exponent = unit.rsplit("^", 1)

    # Keep the closing bracket of an overstruck subscript and exponent (e.g., `/h[_0^3]`)
    closing = "]" if exponent.endswith("]") and "[" in base else ""
    exponent = exponent.removesuffix(closing)
    exponent = exponent[1:] if exponent.startswith("-") else "-" + exponent

    # A negated `-1` leaves a first power, which is written without an exponent (`/s^-1` is `s`,
    # and `/h[_0^-1]` is `h_0`)
    if exponent == "1":
        if closing:
            unit_part, subscript = base.rsplit("[", 1)
            return unit_part + subscript

        return base

    return f"{base}^{exponent}{closing}"


# Sub-pixel lengths are valid CSS, so a scaled padding keeps its fractional part.
# Rounding is only there to keep binary floating point out of the stylesheet:
# 5px scaled by 0.07 is 0.35000000000000003 without it.
_SCALED_PX_DIGITS = 4


def _scaled_px(v: str, scale: float) -> int | float:
    """Scale a pixel length, keeping a fractional result.

    A result that lands on a whole number is returned as an `int` so that it renders
    as `"2px"` rather than `"2.0px"`, matching what the R **gt** package emits.
    """
    scaled = float(round(float(v.removesuffix("px")) * scale, _SCALED_PX_DIGITS))

    return int(scaled) if scaled.is_integer() else scaled


@dataclass
class UnitDefinition:
    token: str
    unit: str
    unit_subscript: str | None = None
    exponent: str | None = None
    sub_super_overstrike: bool = False
    chemical_formula: bool = False
    built: str | None = None

    @classmethod
    def from_token(cls, token: str) -> UnitDefinition:
        unit_subscript = None
        sub_super_overstrike = False
        chemical_formula = False
        exponent = None

        # Case: Chemical formula
        #   * e.g. "%C6H12O6%", where the '%' characters are used to denote a chemical formula
        if re.match(r"^%.*%$", token) and len(token) > 2:
            chemical_formula = True

            # Extract the formula w/o the surrounding `%` signs
            unit = re.sub(r"^%|%$", "", token)

        # Case: Subscript and exponent present inside square brackets, so overstriking required
        #   * e.g., 'm_[0^3]'
        elif re.search(r".+?\[_.+?\^.+?\]", token):
            sub_super_overstrike = True

            # Extract the unit w/o subscript from the string
            unit = re.sub(r"(.+?)\[_.+?\^.+?\]", r"\1", token)

            # Obtain only the subscript/exponent of the string
            sub_exponent = re.sub(r".+?\[(_.+?\^.+?)\]", r"\1", token)

            # Extract the content after the underscore
            unit_subscript = re.sub(r"^_(.+?)(\^.+?)$", r"\1", sub_exponent)

            # Extract the content after the caret
            exponent = re.sub(r"_.+?\^(.+?)", r"\1", sub_exponent)

        # Case: Subscript and exponent present (overstriking is *not* required here)
        #   * e.g., 'm_2^3'
        elif re.search(r".+?_.+?\^.+?", token):
            # Extract the unit w/o subscript from the string
            unit = re.sub(r"^(.+?)_.+?\^.+?$", r"\1", token)

            # Obtain only the subscript/exponent portion of the string
            sub_exponent = re.sub(r".+?(_.+?\^.+?)$", r"\1", token)

            # Extract the content after the underscore
            unit_subscript = re.sub(r"^_(.+?)\^.+?$", r"\1", sub_exponent)

            # Extract the content after the caret
            exponent = re.sub(r"^_.+?\^(.+?)$", r"\1", sub_exponent)

        # Case: Only an exponent is present
        #   * the previous cases handled the presence of a subscript and exponent, but this case
        #     only handles the presence of an exponent (indicated by a '^' character with text on
        #     both sides of it; a '^' at the start or the end of the string is kept as it is)
        #   * e.g., 'm^2'
        elif re.search(r"^.+?\^.+?$", token):
            # Extract the unit w/o exponent from the string
            unit = re.sub(r"^(.+?)\^.+?$", r"\1", token)

            # Obtain only the exponent portion of the string
            exponent = re.sub(r"^.+?\^(.+?)$", r"\1", token)

        # Case: Only a subscript is present
        #   * this case handles the presence of a single subscript (indicated by a '_' character
        #     with text on both sides of it, as for the exponent)
        #   * e.g., 'm_2'
        elif re.search(r"^.+?_.+?$", token):
            # Extract the unit w/o subscript from the string
            unit = re.sub(r"^(.+?)_.+?$", r"\1", token)

            # Obtain only the subscript portion of the string
            unit_subscript = re.sub(r"^.+?_(.+?)$", r"\1", token)
        else:
            unit = token

        return cls(token, unit, unit_subscript, exponent, sub_super_overstrike, chemical_formula)

    def to_html(self) -> str:
        units_str = ""

        units_object = self

        # A chemical formula is written in the notation of `fmt_chem()`
        if units_object.chemical_formula:
            from ._formats import _chem_to_html

            return _chem_to_html(units_object.unit)

        # Perform formatting of of the unit:
        #   * The `unit` attribute is the main part of the unit (e.g., 'm' in 'm^2')
        #   * The `unit` component should never be `None`
        #   * We take a simpler approach to formatting the unit when it only contains
        #     a single character (no use of `_units_symbol_replacements()` here)
        if len(units_object.unit) > 1:
            unit = _md_html_inline(
                _escape_html_tags(
                    _units_symbol_replacements(text=units_object.unit.replace("-", "&minus;"))
                ),
                safe=True,
            )

        else:
            unit = _md_html_inline(
                _escape_html_tags(units_object.unit.replace("-", "&minus;")), safe=True
            )

        # In the special case where the unit is 'x10', we replace the 'x' with a
        # multiplication symbol:
        #   * This is practical for having scalar multipliers mixed in with units and typically
        #     this is raised to a power (e.g., 'x10^6') and often placed before the inline units
        if "x10" in unit:
            unit = unit.replace("x", "&times;")

        # Perform formatting of the exponent:
        #   * The `exponent` attribute is the exponent part of the unit (e.g., '2' in 'm^2')
        #   * The `exponent` component can be `None` if the unit does not have an exponent
        #   * When the `exponent` component is a string of length greater than 2, we also use
        #     `_units_symbol_replacements()` function to format the exponent)
        if units_object.exponent is None:
            exponent = None

        elif len(units_object.exponent) > 2:
            exponent = _units_to_superscript(
                _md_html_inline(
                    _escape_html_tags(
                        _units_symbol_replacements(
                            text=units_object.exponent.replace("-", "&minus;")
                        )
                    ),
                    safe=True,
                )
            )

        else:
            exponent = _units_to_superscript(
                content=_escape_html_tags(units_object.exponent.replace("-", "&minus;"))
            )

        # Perform formatting of the unit subscript:
        #   * The `unit_subscript` attribute is the subscript part of the unit (e.g., '2' in
        #     'm_2')
        #   * The `unit_subscript` component can be `None` if the unit does not have a subscript
        #   * When the `unit_subscript` component is a string of length greater than 2, we also
        #     use `_units_symbol_replacements()` function to format the subscript)
        if units_object.unit_subscript is None:
            unit_subscript = None

        elif len(units_object.unit_subscript) > 2:
            unit_subscript = _units_to_subscript(
                _md_html_inline(
                    _escape_html_tags(
                        _units_symbol_replacements(
                            text=units_object.unit_subscript.replace("-", "&minus;")
                        )
                    ),
                    safe=True,
                )
            )

        else:
            unit_subscript = _units_to_subscript(
                content=_escape_html_tags(units_object.unit_subscript.replace("-", "&minus;"))
            )

        units_str += unit

        # In the special case where the subscript and exponents are present and overstriking
        # is required, we use the `_units_html_sub_super()` function to format the subscript
        # and exponent:
        #   * The subscript and exponent are placed on top of each other, with left alignment
        #   * This bypasses the earlier formatting of the subscript and exponent
        #   * The result is placed to the right of the unit
        if (
            units_object.sub_super_overstrike
            and units_object.unit_subscript is not None
            and units_object.exponent is not None
        ):
            units_str += _units_html_sub_super(
                content_sub=_md_html_inline(
                    _escape_html_tags(
                        _units_symbol_replacements(
                            text=units_object.unit_subscript.replace("-", "&minus;")
                        )
                    ),
                    safe=True,
                ),
                content_sup=_md_html_inline(
                    _escape_html_tags(
                        _units_symbol_replacements(
                            text=units_object.exponent.replace("-", "&minus;")
                        )
                    ),
                    safe=True,
                ),
            )

        else:
            if unit_subscript is not None:
                units_str += unit_subscript

            if exponent is not None:
                units_str += exponent

        return units_str

    def to_latex(self) -> str:
        units_object = self

        if units_object.chemical_formula:
            from ._formats import _chem_to_latex

            return _chem_to_latex(units_object.unit)

        unit = units_object.unit

        # As in HTML, 'x10' is a scalar multiplier written with a multiplication sign (this is
        # done before conversion since LaTeX macros such as `\textdegree` contain an 'x')
        if "x10" in unit:
            unit = unit.replace("x", ":times:")

        unit = _units_text_latex(unit)

        unit_subscript = (
            None
            if units_object.unit_subscript is None
            else _units_text_latex(units_object.unit_subscript)
        )

        exponent = (
            None if units_object.exponent is None else _units_text_latex(units_object.exponent)
        )

        # Overstriking a subscript and an exponent is only done in HTML; here the two are
        # written one after the other
        units_str = unit

        if unit_subscript is not None:
            units_str += f"\\textsubscript{{{unit_subscript}}}"

        if exponent is not None:
            units_str += f"\\textsuperscript{{{exponent}}}"

        return units_str


class UnitStr(BaseText):
    def __init__(self, units_str: list[str | UnitDefinitionList]):
        self.units_str = units_str

    def __repr__(self) -> str:
        return f"{type(self).__name__}({self.units_str})"

    def to_html(self) -> str:
        # Text around the units is escaped, as it would be in a plain string label
        return self._to_html(_html_escape)

    def _to_html(self, text: Callable[[str], str]) -> str:
        """The units as HTML, with `text()` applied to the text around them."""
        built_units = "".join(
            [
                unit_def.to_html() if isinstance(unit_def, UnitDefinitionList) else text(unit_def)
                for unit_def in self.units_str
            ]
        )

        return built_units

    def to_latex(self) -> str:
        # Text around the units is escaped, as it would be in a plain string label
        built_units = "".join(
            [
                unit_def.to_latex()
                if isinstance(unit_def, UnitDefinitionList)
                else _latex_escape(unit_def)
                for unit_def in self.units_str
            ]
        )

        return built_units

    def _repr_html_(self) -> str:
        return self.to_html()

    def __len__(self) -> int:
        return len(self.units_str)

    @classmethod
    def from_str(cls, string: str) -> Self:
        # "energy ({{J m^-1}})"
        # UnitStr(["energy (", define_units("J m^-1"), ")"])

        # "speed {{m s^-1}} and acceleration {{m s^-2}}"
        # UnitStr(["speed ", define_units("m s^-1"), " and acceleration ", define_units("m s^-2")])

        # "speed {{ s^-1"
        # UnitStr(["speed {{m s^-1"])

        # "speed m s^-1}}"
        # UnitStr(["speed m s^-1}}"])

        token_parts: list[str | UnitDefinitionList] = []

        for part in re.split(r"(\{\{.*?\}\})", string):
            m = re.match(r"\{\{(.*?)\}\}", part)

            if m:
                token_parts.append(define_units(m.group(1)))
            else:
                token_parts.append(part)

        return cls(token_parts)


@dataclass
class UnitDefinitionList:
    units_list: list[UnitDefinition]

    def __repr__(self) -> str:
        return f"{type(self).__name__}({self.units_list})"

    def __len__(self) -> int:
        return len(self.units_list)

    def __getitem__(self, index: int) -> UnitDefinition:
        return self.units_list[index]

    def to_html(self) -> str:
        return self._join_built_units([unit_def.to_html() for unit_def in self.units_list])

    def to_latex(self) -> str:
        return self._join_built_units([unit_def.to_latex() for unit_def in self.units_list])

    def _join_built_units(self, built_units: list[str]) -> str:
        units_str = ""

        for i, unit_add in enumerate(built_units):
            if (
                self[i].unit == "/"
                or (i > 0 and self[i - 1].unit == "/")
                or re.search("\\($|\\[$", units_str)
                or re.search("^\\)|^\\]", unit_add)
            ):
                spacer = ""
            else:
                spacer = " "

            units_str += f"{spacer}{unit_add}"

        units_str = re.sub("^\\s+|\\s+$", "", units_str)

        return units_str

    def _repr_html_(self) -> str:
        return self.to_html()


def _units_to_subscript(content: str) -> str:
    return (
        '<span style="white-space:nowrap;"><sub style="line-height:0;">' + content + "</sub></span>"
    )


def _units_to_superscript(content: str) -> str:
    return (
        '<span style="white-space:nowrap;"><sup style="line-height:0;">' + content + "</sup></span>"
    )


# The tag of a superscript stacked over a subscript (`_gridwell.py` finds the two by it)
_SUB_SUPER_SPAN = '<span style="display:inline-block;line-height:1em;text-align:left;font-size:60%;vertical-align:-0.25em;margin-left:0.1em;">'


def _units_html_sub_super(content_sub: str, content_sup: str) -> str:
    return _SUB_SUPER_SPAN + content_sup + "<br>" + content_sub + "</span>"


def _replace_units_symbol(text: str, detect: str, pattern: str, replace: str) -> str:
    if re.search(detect, text):
        text = re.sub(pattern, replace, text)

    return text


def _units_symbol_replacements(text: str) -> str:
    # Replace certain units symbols with HTML entities; these are cases where the parsed
    # text should be at the beginning of a string (or should be the entire string)
    text = _replace_units_symbol(text, "^-", "^-", "&minus;")
    text = _replace_units_symbol(text, "^um$", "um", "&micro;m")
    text = _replace_units_symbol(text, "^uL$", "uL", "&micro;L")
    text = _replace_units_symbol(text, "^umol", "^umol", "&micro;mol")
    text = _replace_units_symbol(text, "^ug$", "ug", "&micro;g")
    text = _replace_units_symbol(text, "^ohm$", "ohm", "&#8486;")

    # Loop through the dictionary of units symbols and replace them with their HTML entities
    for key, value in UNITS_SYMBOLS_HTML.items():
        text = _replace_units_symbol(text, key, key, value)

    return text


def _escape_html_tags(text: str) -> str:
    # Replace the '<' and '>' characters with their HTML entity equivalents
    text = text.replace("<", "&lt;")
    text = text.replace(">", "&gt;")

    return text


def _units_text_latex(text: str) -> str:
    # Markdown (e.g., '*m*') is converted as in HTML, which also escapes LaTeX's special characters
    text = _md_latex_inline(text) if len(text) > 1 else _latex_escape(text)

    # A hyphen is a minus sign
    text = text.replace("-", "\\ensuremath{-}")

    # These are the whole string (or its start); a function as the replacement keeps `re.sub()`
    # from reading the backslashes as escapes
    for pattern, value in [
        (r"^um$", "\\ensuremath{\\mu}m"),
        (r"^uL$", "\\ensuremath{\\mu}L"),
        (r"^umol", "\\ensuremath{\\mu}mol"),
        (r"^ug$", "\\ensuremath{\\mu}g"),
        (r"^ohm$", "\\ensuremath{\\Omega}"),
    ]:

        def replacement(_: re.Match[str], value: str = value) -> str:
            return value

        text = re.sub(pattern, replacement, text)

    for key, value in UNITS_SYMBOLS_LATEX.items():
        text = text.replace(key, value)

    return text


UNITS_SYMBOLS_HTML = {
    "degC": "&deg;C",
    "degF": "&deg;F",
    ":pm:": "&plusmn;",
    ":mp:": "&mnplus;",
    ":lt:": "&lt;",
    ":gt:": "&gt;",
    ":le:": "&le;",
    ":ge:": "&ge;",
    ":cdot:": "&sdot;",
    ":times:": "&times;",
    ":div:": "&divide;",
    ":ne:": "&ne;",
    ":prime:": "&prime;",
    ":rightarrow:": "&rarr;",
    ":leftarrow:": "&larr;",
    ":micro:": "&micro;",
    ":ohm:": "&#8486;",
    ":angstrom:": "&#8491;",
    ":plusminus:": "&plusmn;",
    ":permil:": "&permil;",
    ":permille:": "&permil;",
    ":degree:": "&deg;",
    ":degrees:": "&deg;",
    ":space:": "&nbsp;",
    ":Alpha:": "&Alpha;",
    ":alpha:": "&alpha;",
    ":Beta:": "&Beta;",
    ":beta:": "&beta;",
    ":Gamma:": "&Gamma;",
    ":gamma:": "&gamma;",
    ":Delta:": "&Delta;",
    ":delta:": "&delta;",
    ":Epsilon:": "&Epsilon;",
    ":epsilon:": "&epsilon;",
    ":varepsilon:": "&varepsilon;",
    ":Zeta:": "&Zeta;",
    ":zeta:": "&zeta;",
    ":Eta:": "&Eta;",
    ":eta:": "&eta;",
    ":Theta:": "&Theta;",
    ":theta:": "&theta;",
    ":vartheta:": "&vartheta;",
    ":Iota:": "&Iota;",
    ":iota:": "&iota;",
    ":Kappa:": "&Kappa;",
    ":kappa:": "&kappa;",
    ":Lambda:": "&Lambda;",
    ":lambda:": "&lambda;",
    ":Mu:": "&Mu;",
    ":mu:": "&mu;",
    ":Nu:": "&Nu;",
    ":nu:": "&nu;",
    ":Xi:": "&Xi;",
    ":xi:": "&xi;",
    ":Omicron:": "&Omicron;",
    ":omicron:": "&omicron;",
    ":Pi:": "&Pi;",
    ":pi:": "&pi;",
    ":Rho:": "&Rho;",
    ":rho:": "&rho;",
    ":Sigma:": "&Sigma;",
    ":sigma:": "&sigma;",
    ":sigmaf:": "&sigmaf;",
    ":varsigma:": "&varsigma;",
    ":Tau:": "&Tau;",
    ":tau:": "&tau;",
    ":Upsilon:": "&Upsilon;",
    ":upsilon:": "&upsilon;",
    ":Phi:": "&Phi;",
    ":phi:": "&phi;",
    ":Chi:": "&Chi;",
    ":chi:": "&chi;",
    ":Psi:": "&Psi;",
    ":psi:": "&psi;",
    ":Omega:": "&Omega;",
    ":omega:": "&omega;",
}


# LaTeX forms of the symbols in `UNITS_SYMBOLS_HTML`; uppercase Greek letters that look like
# Latin letters have no macro of their own
UNITS_SYMBOLS_LATEX = {
    "degC": "\\textdegree{}C",
    "degF": "\\textdegree{}F",
    ":pm:": "\\ensuremath{\\pm}",
    ":mp:": "\\ensuremath{\\mp}",
    ":lt:": "\\textless{}",
    ":gt:": "\\textgreater{}",
    ":le:": "\\ensuremath{\\le}",
    ":ge:": "\\ensuremath{\\ge}",
    ":cdot:": "\\ensuremath{\\cdot}",
    ":times:": "\\ensuremath{\\times}",
    ":div:": "\\ensuremath{\\div}",
    ":ne:": "\\ensuremath{\\ne}",
    ":prime:": "\\ensuremath{\\prime}",
    ":rightarrow:": "\\ensuremath{\\rightarrow}",
    ":leftarrow:": "\\ensuremath{\\leftarrow}",
    ":micro:": "\\ensuremath{\\mu}",
    ":ohm:": "\\ensuremath{\\Omega}",
    ":angstrom:": "\\AA{}",
    ":plusminus:": "\\ensuremath{\\pm}",
    ":permil:": "\\textperthousand{}",
    ":permille:": "\\textperthousand{}",
    ":degree:": "\\textdegree{}",
    ":degrees:": "\\textdegree{}",
    ":space:": "~",
    ":Alpha:": "A",
    ":alpha:": "\\ensuremath{\\alpha}",
    ":Beta:": "B",
    ":beta:": "\\ensuremath{\\beta}",
    ":Gamma:": "\\ensuremath{\\Gamma}",
    ":gamma:": "\\ensuremath{\\gamma}",
    ":Delta:": "\\ensuremath{\\Delta}",
    ":delta:": "\\ensuremath{\\delta}",
    ":Epsilon:": "E",
    ":epsilon:": "\\ensuremath{\\epsilon}",
    ":varepsilon:": "\\ensuremath{\\varepsilon}",
    ":Zeta:": "Z",
    ":zeta:": "\\ensuremath{\\zeta}",
    ":Eta:": "H",
    ":eta:": "\\ensuremath{\\eta}",
    ":Theta:": "\\ensuremath{\\Theta}",
    ":theta:": "\\ensuremath{\\theta}",
    ":vartheta:": "\\ensuremath{\\vartheta}",
    ":Iota:": "I",
    ":iota:": "\\ensuremath{\\iota}",
    ":Kappa:": "K",
    ":kappa:": "\\ensuremath{\\kappa}",
    ":Lambda:": "\\ensuremath{\\Lambda}",
    ":lambda:": "\\ensuremath{\\lambda}",
    ":Mu:": "M",
    ":mu:": "\\ensuremath{\\mu}",
    ":Nu:": "N",
    ":nu:": "\\ensuremath{\\nu}",
    ":Xi:": "\\ensuremath{\\Xi}",
    ":xi:": "\\ensuremath{\\xi}",
    ":Omicron:": "O",
    ":omicron:": "o",
    ":Pi:": "\\ensuremath{\\Pi}",
    ":pi:": "\\ensuremath{\\pi}",
    ":Rho:": "P",
    ":rho:": "\\ensuremath{\\rho}",
    ":Sigma:": "\\ensuremath{\\Sigma}",
    ":sigma:": "\\ensuremath{\\sigma}",
    ":sigmaf:": "\\ensuremath{\\varsigma}",
    ":varsigma:": "\\ensuremath{\\varsigma}",
    ":Tau:": "T",
    ":tau:": "\\ensuremath{\\tau}",
    ":Upsilon:": "\\ensuremath{\\Upsilon}",
    ":upsilon:": "\\ensuremath{\\upsilon}",
    ":Phi:": "\\ensuremath{\\Phi}",
    ":phi:": "\\ensuremath{\\phi}",
    ":Chi:": "X",
    ":chi:": "\\ensuremath{\\chi}",
    ":Psi:": "\\ensuremath{\\Psi}",
    ":psi:": "\\ensuremath{\\psi}",
    ":Omega:": "\\ensuremath{\\Omega}",
    ":omega:": "\\ensuremath{\\omega}",
}


def define_units(units_notation: str) -> UnitDefinitionList:
    """
    Turn a string of units notation into units for HTML or LaTeX.

    Units of measure need typesetting of their own: the 2 in m² is a superscript, the minus sign in
    s⁻¹ isn't a hyphen, and µg has a Greek letter. Great Tables has a short notation for units, in
    which `"m s^-1"` is meters per second and `"x10^3 kg"` is a thousand kilograms (see the table
    below). The `define_units()` function reads that notation and gives the units, which its
    `.to_html()` and `.to_latex()` methods write out for HTML and LaTeX output.

    The notation is used in several places without `define_units()`:
    [`fmt_units()`](`great_tables.GT.fmt_units`) for units in the cells of a column, and the
    labels of [`cols_label()`](`great_tables.GT.cols_label`) and
    [`tab_spanner()`](`great_tables.GT.tab_spanner`) for units between double braces (as in
    `"Speed ({{m s^-1}})"`). The `define_units()` function is for units anywhere else, like a
    title or a source note, where its HTML can be given with [`html()`](`great_tables.html`).

    The units are separated by spaces, and each can have a subscript, an exponent, a Greek letter
    or a symbol (as `:mu:` or `:permille:`), or a chemical formula (between `%` signs). An empty
    string gives no units. The User Guide has more on this in [Scientific
    Units](../user-guide/more-formatting.qmd#scientific-units).

    Parameters
    ----------
    units_notation : str
        A string of units notation.

    Returns
    -------
    UnitDefinitionList
        A list of unit definitions.

    Specification of units notation
    -------------------------------

    The following table demonstrates the various ways in which units can be specified in the
    `units_notation` string and how the input is processed by the `define_units()` function. The
    concluding step for display of the units in HTML is to use the `to_html()` method.

    ```{python}
    #| echo: false

    from great_tables import GT, style, loc
    import polars as pl

    units_tbl = pl.DataFrame(
        {
            "rule": [
                "'^' creates a superscript",
                "'_' creates a subscript",
                "subscripts and superscripts can be combined",
                "use '[_subscript^superscript]' to create an overstrike",
                "a '/' at the beginning adds the superscript '-1'",
                "hyphen is transformed to minus sign when preceding a unit",
                "'x' at the beginning is transformed to '×'",
                "ASCII terms from biology/chemistry turned into terminology forms",
                "can create italics with '*' or '_'; create bold text with '**' or '__'",
                "special symbol set surrounded by colons",
                "chemistry notation: '%C6H6%'",
            ],
            "input": [
                "m^2",
                "h_0",
                "h_0^3",
                "h[_0^3]",
                "/s",
                "-h^2",
                "x10^3 kg^2 m^-1",
                "ug",
                "*m*^**2**",
                ":permille:C",
                "g/L %C6H12O6%",
            ],
        }
    ).with_columns(output=pl.col("input"))

    (
        GT(units_tbl)
        .fmt_units(columns="output")
        .tab_style(
            style=style.text(font="courier"),
            locations=loc.body(columns="input")
        )
    )
    ```

    Examples
    --------

    Let’s demonstrate a use case where we utilize `define_units()` to render an equation as
    the subtitle in the table header, which currently doesn’t accept unit notation as input.

    We'll start by creating a Polars DataFrame representing the calculations of the equation
    $y= a_2x^2 + a_1x + a_0$.

    ```{python}
    #| code-fold: true

    import polars as pl
    from great_tables import GT, html, define_units

    df = pl.DataFrame(
        {"x": [1, 2, 3], "a2": [2, 3, 4], "a1": [3, 4, 5], "a0": [4, 5, 6]}
    ).with_columns(
        y=(
            pl.col("a2").mul(pl.col("x").pow(2))
            + pl.col("a1").mul(pl.col("x"))
            + pl.col("a0")
        )
    )

    df
    ```

    If we try to use unit annotations to format the equation as the subtitle in the header, it
    won’t work as expected:

    ```{python}
    (
        GT(df)
        .cols_label(a2="{{a_2}}", a1="{{a_1}}", a0="{{a_0}}")
        .tab_header(title="Linear Algebra", subtitle="y={{a_2}}{{x^2}}+{{a_1}}x+{{a_0}}")
    )
    ```

    To address this, we can create a small helper function, `u2html()`, which wraps a given string
    in `define_units()` and emits the units to HTML. Next, we can build the subtitle by applying
    `u2html()` to the string with unit annotations. Finally, we pass the assembled subtitle string
    through `html()` to ensure it renders correctly.

    ```{python}
    def u2html(x: str) -> str:
        return define_units(x).to_html()


    subtitle = (
        "y"
        + "="
        + u2html("{{a_2}}")
        + u2html("{{x^2}}")
        + "+"
        + u2html("{{a_1}}")
        + "x"
        + "+"
        + u2html("{{a_0}}")
    )

    (
        GT(df)
        .cols_label(a2="{{a_2}}", a1="{{a_1}}", a0="{{a_0}}")
        .tab_header(title="Linear Algebra", subtitle=html(subtitle))
    )
    ```

    """

    # Get a list of raw tokens
    tokens_list = _generate_tokens_list(units_notation=units_notation)

    if not tokens_list:
        return UnitDefinitionList(units_list=[])

    units_list = [UnitDefinition.from_token(token) for token in tokens_list]
    return UnitDefinitionList(units_list=units_list)


# This could probably be removed and nanoplot_options made into a dataclass
# the built-in dataclass decorator doesn't do any validation / coercion, but
# we could do that in the a __post_init__ hook. (I would switch it over to a
# dataclass and then pair on a post_init hook).
# Check that certain values are either a list or a single value
def _normalize_listable_nanoplot_options(
    nano_opt: _OptionT | list[_OptionT] | None, option_type: type[_OptionT]
) -> list[_OptionT] | None:
    if nano_opt is None:
        return None

    if not isinstance(nano_opt, (option_type, list)):
        raise ValueError(f"Nanoplot option must be a {option_type} or a list of {option_type}s")

    # If it is a list, check that the values are same as `option_type`
    if isinstance(nano_opt, list) and not all(isinstance(x, option_type) for x in nano_opt):
        raise ValueError(f"Nanoplot option must be a list of {option_type}s")

    # If it is a single value, convert it to a list
    return nano_opt if isinstance(nano_opt, list) else [nano_opt]


def nanoplot_options(
    data_point_radius: int | list[int] | None = None,
    data_point_stroke_color: str | list[str] | None = None,
    data_point_stroke_width: int | list[int] | None = None,
    data_point_fill_color: str | list[str] | None = None,
    data_line_type: str | None = None,
    data_line_stroke_color: str | None = None,
    data_line_stroke_width: int | None = None,
    data_area_fill_color: str | None = None,
    data_bar_stroke_color: str | list[str] | None = None,
    data_bar_stroke_width: int | list[int] | None = None,
    data_bar_fill_color: str | list[str] | None = None,
    data_bar_negative_stroke_color: str | None = None,
    data_bar_negative_stroke_width: int | None = None,
    data_bar_negative_fill_color: str | None = None,
    reference_line_color: str | None = None,
    reference_area_fill_color: str | None = None,
    vertical_guide_stroke_color: str | None = None,
    vertical_guide_stroke_width: int | None = None,
    show_data_points: bool | None = None,
    show_data_line: bool | None = None,
    show_data_area: bool | None = None,
    show_reference_line: bool | None = None,
    show_reference_area: bool | None = None,
    show_vertical_guides: bool | None = None,
    show_y_axis_guide: bool | None = None,
    interactive_data_values: bool | None = None,
    y_val_fmt_fn: Callable[..., str] | None = None,
    y_axis_fmt_fn: Callable[..., str] | None = None,
    y_ref_line_fmt_fn: Callable[..., str] | None = None,
    currency: str | None = None,
) -> dict[str, Any]:
    """
    Helper for setting the options for a nanoplot.

    The nanoplots of [`fmt_nanoplot()`](`great_tables.GT.fmt_nanoplot`) come with a look of their
    own: a thick, curved, steel blue line, red data points with a white outline, a shaded area
    under the line, and blue bars. That look may not suit every table, as when the plots should
    take the colors of the rest of the page, or when many small plots need thinner lines. The
    `nanoplot_options()` helper sets the look, for the `options=` argument of `fmt_nanoplot()`.

    Its options are of a few kinds: the colors and widths of each layer (the data points, the data
    line, the area, the bars, the reference line and area, and the vertical guides), whether each
    layer is shown at all (`show_*=`), whether hovering over a plot shows its values
    (`interactive_data_values=`), and how values are formatted (`y_val_fmt_fn=`, `y_axis_fmt_fn=`,
    `y_ref_line_fmt_fn=` and `currency=`). The options for data points and bars can take a list,
    with a value for each point or bar, in order from left to right. Only the options given are
    changed, and the others keep their defaults.

    The widths and radii are in the plot's own units, in which a plot is 130 units high (and a
    line plot about 300 wide) before it's scaled to a height of `2em`, twice the size of the text.
    The User Guide has more on this in [Using the
    nanoplot_options() Helper
    Function](../user-guide/nanoplots.qmd#using-the-nanoplot_options-helper-function).

    Parameters
    ----------
    data_point_radius
        The `data_point_radius=` option lets you set the radius for each of the data points. By
        default this is set to `10`. Individual radius values can be set by using a list of numeric
        values; however, the list provided must match the number of data points.
    data_point_stroke_color
        The default stroke color of the data points is `"#FFFFFF"` (`"white"`). This works well when
        there is a visible data line combined with data points with a darker fill color. The stroke
        color can be modified with `data_point_stroke_color=` for all data points by supplying a
        single color value. With a list of colors, each data point's stroke color can be changed
        (ensure that the list length matches the number of data points).
    data_point_stroke_width
        The width of the outside stroke for the data points can be modified with the
        `data_point_stroke_width=` option. By default, a value of `4` (as in '4px') is used.
    data_point_fill_color
        By default, all data points have a fill color of `"#FF0000"` (`"red"`). This can be changed
        for all data points by providing a different color to `data_point_fill_color=`. And, a list
        of different colors can be supplied so long as the length is equal to the number of data
        points; the fill color values will be applied in order of left to right.
    data_line_type
        This can accept either `"curved"` or `"straight"`. Curved lines are recommended when the
        nanoplot has less than 30 points and data points are evenly spaced. In most other cases,
        straight lines might present better.
    data_line_stroke_color
        The color of the data line can be modified from its default `"#4682B4"` (`"steelblue"`)
        color by supplying a color to the `data_line_stroke_color=` option.
    data_line_stroke_width
        The width of the connecting data line can be modified with `data_line_stroke_width=`. By
        default, a value of `8` (as in '8px') is used.
    data_area_fill_color
        The fill color for the area that bounds the data points in line plot. The default is
        `"#FF0000"` (`"red"`) but can be changed by providing a color value to
        `data_area_fill_color=`.
    data_bar_stroke_color
        The color of the stroke used for the data bars can be modified from its default `"#3290CC"`
        color by supplying a color to `data_bar_stroke_color=`.
    data_bar_stroke_width
        The width of the stroke used for the data bars can be modified with the
        `data_bar_stroke_width=` option. By default, a value of `4` (as in '4px') is used.
    data_bar_fill_color
        By default, all data bars have a fill color of `"#3FB5FF"`. This can be changed for all data
        bars by providing a different color to `data_bar_fill_color=`. And, a list of different
        colors can be supplied so long as the length is equal to the number of data bars; the fill
        color values will be applied in order of left to right.
    data_bar_negative_stroke_color
        The color of the stroke used for the data bars that have negative values. The default color
        is `"#CC3243"` but this can be changed by supplying a color value to the
        `data_bar_negative_stroke_color=` option.
    data_bar_negative_stroke_width
        The width of the stroke used for negative value data bars. This has the same default as
        `data_bar_stroke_width=` with a value of `4` (as in '4px'). This can be changed by giving a
        numeric value to the `data_bar_negative_stroke_width=` option.
    data_bar_negative_fill_color
        By default, all negative data bars have a fill color of `"#D75A68"`. This can however be
        changed by providing a color value to `data_bar_negative_fill_color=`.
    reference_line_color
        The reference line will have a color of `"#75A8B0"` if it is set to appear. This color can
        be changed by providing a single color value to `reference_line_color=`.
    reference_area_fill_color
        If a reference area has been defined and is visible it has by default a fill color of
        `"#A6E6F2"`. This can be modified by declaring a color value in the
        `reference_area_fill_color=` option.
    vertical_guide_stroke_color
        Vertical guides appear when hovering in the vicinity of data points. Their default color is
        `"#911EB4"` (a strong magenta color) and a fill opacity value of `0.4` is automatically
        applied to this. However, the base color can be changed with the
        `vertical_guide_stroke_color=` option.
    vertical_guide_stroke_width
        The vertical guide's stroke width, by default, is relatively large at `12` (this is '12px').
        This is modifiable by setting a different value with `vertical_guide_stroke_width=`. This
        width applies to the hover highlight, so it has no effect when
        `interactive_data_values=False`.
    show_data_points
        By default, all data points in a nanoplot are shown but this layer can be hidden by setting
        `show_data_points=` to `False`.
    show_data_line
        The data line connects data points together and it is shown by default. This data line layer
        can be hidden by setting `show_data_line=` to `False`.
    show_data_area
        The data area layer is adjacent to the data points and the data line. It is shown by default
        but can be hidden with `show_data_area=False`.
    show_reference_line
        The layer with a horizontal reference line appears underneath that of the data points and
        the data line. Like vertical guides, hovering over a reference will show its value. The
        reference line (if available) is shown by default but can be hidden by setting
        `show_reference_line=` to `False`.
    show_reference_area
        The reference area appears at the very bottom of the layer stack, if it is available (i.e.,
        defined in `fmt_nanoplot()`). It will be shown in the default case but can be hidden by
        using `show_reference_area=False`.
    show_vertical_guides
        Vertical guides appear when hovering over data points. This hidden layer is active by
        default but can be deactivated by using `show_vertical_guides=False`.
    show_y_axis_guide
        The *y*-axis guide will appear when hovering over the far left side of a nanoplot. This
        hidden layer is active by default but can be deactivated by using `show_y_axis_guide=False`.
    interactive_data_values
        By default, numeric data values will be shown only when the user interacts with certain
        regions of a nanoplot. This is because the values may be numerous (i.e., clutter the display
        when all are visible) and it can be argued that the values themselves are secondary to the
        presentation. However, for some types of plots (like horizontal bar plots), a persistent
        display of values alongside the plot marks may be desirable. By setting
        `interactive_data_values=False` we can opt for always displaying the data values alongside
        the plot components. In this static view, the hover highlights are left out: vertical
        guides are drawn as thin, faint lines (in the `vertical_guide_stroke_color=` color) and
        any reference line keeps its regular color.
    y_val_fmt_fn
        If providing a function to `y_val_fmt_fn=`, customized formatting of the *y* values
        associated with the data points/bars is possible.
    y_axis_fmt_fn
        A function supplied to `y_axis_fmt_fn=` will result in customized formatting of the *y*-axis
        label values.
    y_ref_line_fmt_fn
        Providing a function for `y_ref_line_fmt_fn=` yields customized formatting of the reference
        line (if present).
    currency
        If the values are to be displayed as currency values, supply either: (1) a 3-letter currency
        code (e.g., `"USD"` for U.S. Dollars, `"EUR"` for the Euro currency), or (2) a common
        currency name (e.g., `"dollar"`, `"pound"`, `"yen"`, etc.).

    Returns
    -------
    dict[str, Any]
        The nanoplot options, as a dictionary for the `options=` argument of
        [`fmt_nanoplot()`](`great_tables.GT.fmt_nanoplot`). The options not set keep their
        defaults.

    Examples
    --------
    Here, `nanoplot_options()` gives the line plots straight lines, in a different color, and
    smaller, white data points with a dark outline.

    ```{python}
    import polars as pl
    from great_tables import GT, nanoplot_options

    df = pl.DataFrame(
        {
            "series": ["a", "b", "c"],
            "values": ["20 23 6 7 37 23 21 4 7 16", "2 6 9 2 3 12 5 3 7 3", "-12 -5 6 3 0 8 -7"],
        }
    )

    (
        GT(df, rowname_col="series")
        .fmt_nanoplot(
            columns="values",
            options=nanoplot_options(
                data_line_type="straight",
                data_line_stroke_color="darkslategray",
                data_point_radius=6,
                data_point_fill_color="white",
                data_point_stroke_color="black",
                data_point_stroke_width=2,
                show_data_area=False,
            ),
        )
    )
    ```

    See [`fmt_nanoplot()`](`great_tables.GT.fmt_nanoplot`) for more examples, with bar plots.
    """

    data_point_radius = _normalize_listable_nanoplot_options(
        nano_opt=data_point_radius, option_type=int
    )
    data_point_stroke_color = _normalize_listable_nanoplot_options(
        nano_opt=data_point_stroke_color, option_type=str
    )
    data_point_stroke_width = _normalize_listable_nanoplot_options(
        nano_opt=data_point_stroke_width, option_type=int
    )
    data_point_fill_color = _normalize_listable_nanoplot_options(
        nano_opt=data_point_fill_color, option_type=str
    )
    data_bar_stroke_color = _normalize_listable_nanoplot_options(
        nano_opt=data_bar_stroke_color, option_type=str
    )
    data_bar_stroke_width = _normalize_listable_nanoplot_options(
        nano_opt=data_bar_stroke_width, option_type=int
    )
    data_bar_fill_color = _normalize_listable_nanoplot_options(
        nano_opt=data_bar_fill_color, option_type=str
    )

    data_point_radius = data_point_radius or 10
    data_point_stroke_color = data_point_stroke_color or "#FFFFFF"
    data_point_stroke_width = data_point_stroke_width or 4
    data_point_fill_color = data_point_fill_color or "#FF0000"

    data_line_type = data_line_type or "curved"
    data_line_stroke_color = data_line_stroke_color or "#4682B4"
    data_line_stroke_width = 8 if data_line_stroke_width is None else data_line_stroke_width

    data_area_fill_color = data_area_fill_color or "#FF0000"

    data_bar_stroke_color = data_bar_stroke_color or "#3290CC"
    data_bar_stroke_width = data_bar_stroke_width or 4
    data_bar_fill_color = data_bar_fill_color or "#3FB5FF"

    data_bar_negative_stroke_color = data_bar_negative_stroke_color or "#CC3243"
    data_bar_negative_stroke_width = (
        4 if data_bar_negative_stroke_width is None else data_bar_negative_stroke_width
    )
    data_bar_negative_fill_color = data_bar_negative_fill_color or "#D75A68"

    reference_line_color = reference_line_color or "#75A8B0"
    reference_area_fill_color = reference_area_fill_color or "#A6E6F2"

    vertical_guide_stroke_color = vertical_guide_stroke_color or "#911EB4"
    vertical_guide_stroke_width = (
        12 if vertical_guide_stroke_width is None else vertical_guide_stroke_width
    )

    show_data_points = True if show_data_points is None else show_data_points
    show_data_line = True if show_data_line is None else show_data_line
    show_data_area = True if show_data_area is None else show_data_area
    show_reference_line = True if show_reference_line is None else show_reference_line
    show_reference_area = True if show_reference_area is None else show_reference_area
    show_vertical_guides = True if show_vertical_guides is None else show_vertical_guides
    show_y_axis_guide = True if show_y_axis_guide is None else show_y_axis_guide

    interactive_data_values = True if interactive_data_values is None else interactive_data_values

    # y_val_fmt_fn, y_axis_fmt_fn, and y_ref_line_fmt_fn
    # are not assigned to a default value

    # currency is also not assigned a default value.

    nanoplot_options_dict = {
        "data_point_radius": data_point_radius,
        "data_point_stroke_color": data_point_stroke_color,
        "data_point_stroke_width": data_point_stroke_width,
        "data_point_fill_color": data_point_fill_color,
        "data_line_type": data_line_type,
        "data_line_stroke_color": data_line_stroke_color,
        "data_line_stroke_width": data_line_stroke_width,
        "data_area_fill_color": data_area_fill_color,
        "data_bar_stroke_color": data_bar_stroke_color,
        "data_bar_stroke_width": data_bar_stroke_width,
        "data_bar_fill_color": data_bar_fill_color,
        "data_bar_negative_stroke_color": data_bar_negative_stroke_color,
        "data_bar_negative_stroke_width": data_bar_negative_stroke_width,
        "data_bar_negative_fill_color": data_bar_negative_fill_color,
        "reference_line_color": reference_line_color,
        "reference_area_fill_color": reference_area_fill_color,
        "vertical_guide_stroke_color": vertical_guide_stroke_color,
        "vertical_guide_stroke_width": vertical_guide_stroke_width,
        "show_data_points": show_data_points,
        "show_data_line": show_data_line,
        "show_data_area": show_data_area,
        "show_reference_line": show_reference_line,
        "show_reference_area": show_reference_area,
        "show_vertical_guides": show_vertical_guides,
        "show_y_axis_guide": show_y_axis_guide,
        "interactive_data_values": interactive_data_values,
        "y_val_fmt_fn": y_val_fmt_fn,
        "y_axis_fmt_fn": y_axis_fmt_fn,
        "y_ref_line_fmt_fn": y_ref_line_fmt_fn,
        "currency": currency,
    }

    return nanoplot_options_dict
