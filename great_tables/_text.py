from __future__ import annotations

import html
import re
from contextvars import ContextVar
from dataclasses import dataclass
from html.parser import HTMLParser
from typing import TYPE_CHECKING

from latex2mathml.converter import convert as _tex_to_mathml
from multimark import Options, markdown_to_html, markdown_to_latex

if TYPE_CHECKING:
    from collections.abc import Callable


class BaseText:
    """Abstract base class for text elements"""

    def to_html(self) -> str:
        raise NotImplementedError("Method not implemented")

    def to_latex(self) -> str:
        raise NotImplementedError("Method not implemented")


@dataclass
class Text(BaseText):
    """As-is text"""

    text: str

    def to_html(self) -> str:
        return self.text

    def to_latex(self) -> str:
        return self.text


class Md(Text):
    """Markdown text"""

    def to_html(self) -> str:
        return _md_html(self.text)

    def to_latex(self) -> str:
        return _md_latex(self.text)


class SandboxedMd(Md):
    """Markdown text from a spec read without `unsafe=True`, which can't put HTML in the table"""

    def to_html(self) -> str:
        return _md_html(self.text, safe=True)


# Whether a GT method is being called by a spec read without `unsafe=True` (so that the formatters
# it sets up know to keep HTML and scripts out of the table)
_sandboxed: ContextVar[bool] = ContextVar("_sandboxed", default=False)


class Html(Text):
    """HTML text"""

    def to_html(self) -> str:
        if "{{" in self.text and "}}" in self.text:
            from great_tables._helpers import UnitStr

            unit_str = UnitStr.from_str(self.text)
            return unit_str._to_html(lambda text: text)
        return self.text

    def to_latex(self) -> str:
        # html() is an HTML-only construct; for LaTeX, strip tags, decode entities and escape
        # (and write units notation, in `{{ }}`, as LaTeX, as `to_html()` writes it as HTML). A `<br>`
        # is a line break in LaTeX too, as it is in `md()`
        stripped = _html_text(self.text)
        if "{{" in stripped and "}}" in stripped:
            from great_tables._helpers import UnitStr

            result = "".join(
                _latex_escape(html.unescape(part)) if isinstance(part, str) else part.to_latex()
                for part in UnitStr.from_str(stripped).units_str
            )
        else:
            result = _latex_escape(html.unescape(stripped))
        return _split_latex_breaks(result).rstrip("\n") if _BR_PLACEHOLDER in result else result


# Only `~~text~~` is struck through: single tildes are left as they are, as in "5~10 and 6~12"
_STRIKETHROUGH = Options.STRIKETHROUGH_DOUBLE_TILDE


def _md_html(x: str, safe: bool = False) -> str:
    """Markdown text as HTML.

    With `safe=True`, raw HTML is left out and links can't run scripts (as with `javascript:`), and
    math is drawn only if its MathML has no links or tags that aren't MathML.
    """
    units: list[str] = []
    if "{{" in x and "}}" in x:
        from great_tables._helpers import UnitStr

        if safe:
            # (The units' HTML is put in after the Markdown is read, in the place of a placeholder)
            processed_text, units = _units_as_placeholders(x, "html")
        else:
            processed_text = UnitStr.from_str(x)._to_html(lambda text: text)
    else:
        processed_text = x

    str_result = markdown_to_html(
        _encode_space_link_dests(processed_text),
        unsafe=not safe,
        extensions=["table", "strikethrough", "math"],
        options=_STRIKETHROUGH,
        math_renderer=_safe_math_html if safe else _math_html,
    )
    if safe:
        str_result = _with_units(str_result.replace("<!-- raw HTML omitted -->", ""), units)
    # Only a single paragraph is unwrapped; with several blocks the tags would be left unbalanced.
    # (A lone `</p>` must close the paragraph that starts the text, so the HTML is parsed only when
    # there's more than one)
    if (
        str_result.startswith("<p>")
        and str_result.endswith("</p>\n")
        and (str_result.count("</p>") == 1 or _one_top_level_element(str_result))
    ):
        return str_result[3:-5]
    return str_result


_VOID_ELEMENTS = frozenset(
    {
        "area",
        "base",
        "br",
        "col",
        "embed",
        "hr",
        "img",
        "input",
        "link",
        "meta",
        "param",
        "source",
        "track",
        "wbr",
    }
)


class _TopLevelCounter(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.depth = 0
        self.top_level = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if self.depth == 0:
            self.top_level += 1
        if tag not in _VOID_ELEMENTS:
            self.depth += 1

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if self.depth == 0:
            self.top_level += 1

    def handle_endtag(self, tag: str) -> None:
        if tag not in _VOID_ELEMENTS:
            self.depth = max(self.depth - 1, 0)

    def handle_data(self, data: str) -> None:
        if self.depth == 0 and data.strip():
            self.top_level += 1


def _one_top_level_element(html_text: str) -> bool:
    """Whether the HTML is a single element (a paragraph may hold raw HTML such as `<p>x</p>`)."""
    counter = _TopLevelCounter()
    counter.feed(html_text)
    counter.close()
    return counter.top_level == 1


# The placeholder for a unit in safe Markdown (characters from Unicode's private use area)
_UNIT_OPEN = "\ue000"
_UNIT_CLOSE = "\ue001"
_INLINE_MD_GUARD = "\ue002 "
_UNIT_OR_TAG = re.compile(r"<[^>]*>|\ue000(\d+)\ue001")
_UNIT_PLACEHOLDER = re.compile(r"\ue000\d*\ue001?|\ue001")


def _md_html_inline(x: str, safe: bool = False) -> str:
    """Inline Markdown text as HTML without triggering block-level syntax (lists, headings, etc.)."""
    if not x.strip():
        return x
    return _md_html(_INLINE_MD_GUARD + x, safe=safe).removeprefix(_INLINE_MD_GUARD)


def _md_latex_inline(x: str) -> str:
    """Inline Markdown text as LaTeX without triggering block-level syntax (lists, headings, etc.)."""
    if not x.strip():
        return _latex_escape(x)
    return _md_latex(_INLINE_MD_GUARD + x).removeprefix(_INLINE_MD_GUARD)


def _units_as_placeholders(x: str, context: str) -> tuple[str, list[str]]:
    """The text with each of its units (in `{{ }}`) in the place of a placeholder, and the units
    written for the context (`"html"` or `"latex"`), so that they can be put in after the Markdown
    is read."""
    from great_tables._helpers import UnitStr

    units: list[str] = []
    parts: list[str] = []
    for part in UnitStr.from_str(x).units_str:
        if isinstance(part, str):
            parts.append(part.replace(_UNIT_OPEN, "").replace(_UNIT_CLOSE, ""))
        else:
            parts.append(f"{_UNIT_OPEN}{len(units)}{_UNIT_CLOSE}")
            units.append(part.to_html() if context == "html" else part.to_latex())
    return "".join(parts), units


def _with_units(text: str, units: list[str]) -> str:
    """The HTML of safe Markdown, with its units in the place of their placeholders.

    A placeholder that ended up in a tag (as in an image's `alt` text) is dropped, as HTML can't go
    there.
    """

    def unit(m: re.Match[str]) -> str:
        if m[1] is None:
            return _UNIT_PLACEHOLDER.sub("", m[0])
        return units[int(m[1])]

    return _UNIT_OR_TAG.sub(unit, text)


def _math_html(tex: str, display: bool) -> str:
    """TeX math (`$...$` or `$$...$$` in Markdown) as MathML, which browsers draw themselves.

    The TeX is kept in the `alttext` attribute, for outputs that can't draw MathML. TeX that
    latex2mathml can't read is shown as it was written.
    """
    try:
        mathml = _tex_to_mathml(tex, display="block" if display else "inline")
    except Exception:  # noqa: BLE001 (latex2mathml's errors have no common base class)
        return _tex_as_text(tex, display)
    return mathml.replace("<math ", f'<math alttext="{html.escape(tex)}" ', 1)


def _tex_as_text(tex: str, display: bool) -> str:
    dollars = "$$" if display else "$"
    return html.escape(f"{dollars}{tex}{dollars}")


def _safe_math_html(tex: str, display: bool) -> str:
    """TeX math as MathML (as with `_math_html()`), or as its TeX if the MathML has a link or a
    tag that isn't MathML.

    latex2mathml writes `\\href` as a link, and the text of `\\text` as it is (so that a `<` in it
    starts a tag).
    """
    mathml = _math_html(tex, display)
    checker = _MathChecker()
    checker.feed(mathml)
    checker.close()
    return _tex_as_text(tex, display) if checker.unsafe else mathml


# The tags of presentation MathML
_MATHML_TAGS = frozenset(
    {
        "math", "maction", "menclose", "merror", "mfenced", "mfrac", "mi", "mlabeledtr",
        "mmultiscripts", "mn", "mo", "mover", "mpadded", "mphantom", "mprescripts", "mroot",
        "mrow", "ms", "mspace", "msqrt", "mstyle", "msub", "msubsup", "msup", "mtable", "mtd",
        "mtext", "mtr", "munder", "munderover", "none", "semantics", "annotation",
    }
)  # fmt: skip

# Attributes that can load something or run a script
_MATHML_UNSAFE_ATTRS = ("href", "xlink:href", "src", "action", "formaction")


class _MathChecker(HTMLParser):
    """Whether MathML has a tag that isn't MathML, or an attribute that loads or runs something."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.unsafe = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag not in _MATHML_TAGS or any(
            key.startswith("on") or key in _MATHML_UNSAFE_ATTRS for key, _ in attrs
        ):
            self.unsafe = True

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag: str) -> None:
        if tag not in _MATHML_TAGS:
            self.unsafe = True

    def handle_comment(self, data: str) -> None:
        self.unsafe = True

    def handle_decl(self, decl: str) -> None:
        self.unsafe = True

    def handle_pi(self, data: str) -> None:
        self.unsafe = True

    def unknown_decl(self, data: str) -> None:
        self.unsafe = True


# Text where link syntax is literal: fenced code blocks (to their closing fence, or the end), code
# spans (a run of backticks to the next run as long) and raw HTML tags
_MD_LITERAL = re.compile(
    r"^ {0,3}(?P<fence>[`~])(?P=fence){2,}.*?(?:\n {0,3}(?P=fence){3,}[ \t]*(?=\n|\Z)|\Z)"
    r"|(?<!`)(?P<ticks>`+)(?!`).*?(?<!`)(?P=ticks)(?!`)"
    r"|<[A-Za-z/!?][^<>]*>",
    re.MULTILINE | re.DOTALL,
)

# An indented code block's line (one after a blank line, the start, or another such line)
_MD_INDENTED = re.compile(r"^(?: {4}|\t)")

# The `[label](` or `![label](` that opens an inline link (labels with nested brackets are
# left to the parser)
_MD_INLINE_LINK_OPEN = re.compile(r"!?\[[^\[\]]*\]\(")

# A link's destination, and the "title", 'title' or (title) that may follow it
_MD_DEST_AND_TITLE = re.compile(
    r"(?P<dest>.*?)(?:[ \t]+(?:\"[^\"]*\"|'[^']*'|\([^()]*\)))?[ \t]*", re.DOTALL
)

# A destination that's a URL: a scheme with `//` (or `mailto:`, `tel:`), a path, a fragment, or
# `www.` (so prose in brackets and parentheses, as in `f[x](a + b)`, is left alone)
_MD_URL_START = re.compile(r"[A-Za-z][A-Za-z0-9+.-]*://|(?:mailto|tel):|[/#]|www\.", re.IGNORECASE)


def _encode_space_link_dests(text: str) -> str:
    """Percent-encode spaces and tabs in the URL destinations of inline links and images.

    A bare destination cannot contain spaces, so `[a](http://x.com/b c)` parses as plain text;
    encoding them lets such links render. Only a destination that starts like a URL and is on one
    line is changed, and not in code, raw HTML or after a backslash, as Markdown shows those as
    they are.
    """
    if "](" not in text:
        return text

    literal = [(m.start(), m.end()) for m in _MD_LITERAL.finditer(text)]
    offset = 0
    after_blank = True
    for line in text.splitlines(keepends=True):
        if not line.strip():
            after_blank = True
        elif after_blank and _MD_INDENTED.match(line):
            literal.append((offset, offset + len(line)))
        else:
            after_blank = False
        offset += len(line)

    edits: list[tuple[int, int, str]] = []
    done = 0
    for m in _MD_INLINE_LINK_OPEN.finditer(text):
        bracket = m.start() + (text[m.start()] == "!")
        k = bracket
        while k > 0 and text[k - 1] == "\\":
            k -= 1
        if (
            m.start() < done
            or (bracket - k) % 2 == 1
            or any(start <= m.start() < end for start, end in literal)
        ):
            continue

        # Find the parenthesis that closes the destination, on the same line
        depth = 1
        j = m.end()
        while j < len(text) and text[j] != "\n":
            if text[j] == "\\":
                j += 1
            elif text[j] == "(":
                depth += 1
            elif text[j] == ")":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        if depth > 0 or j >= len(text) or text[j] != ")":
            continue

        inner = text[m.end() : j]
        lead = len(inner) - len(inner.lstrip())
        dest_and_title = _MD_DEST_AND_TITLE.fullmatch(inner, lead)
        if dest_and_title is None:  # pragma: no cover (the pattern matches any text)
            continue
        dest = dest_and_title.group("dest")
        if not _MD_URL_START.match(dest) or not re.search(r"[ \t]", dest):
            continue

        encoded = dest.replace(" ", "%20").replace("\t", "%09")
        edits.append((m.end() + lead, m.end() + lead + len(dest), encoded))
        done = j

    for start, end, replacement in reversed(edits):
        text = text[:start] + replacement + text[end:]
    return text


# Display math in multimark's LaTeX (a `\[` is only written for it: a backslash in text is
# `\textbackslash{}`)
_LATEX_DISPLAY_MATH = re.compile(r"\\\[(.*?)\\\]", re.DOTALL)
_UNIT_PLACEHOLDER_LATEX = re.compile(r"\ue000(\d+)\ue001")


# A line break in multimark's LaTeX (a backslash in text is `\textbackslash{}`)
_LATEX_BREAK = "\\\\\n"

# A `<br>` in Markdown, as a placeholder: multimark leaves raw HTML out of LaTeX. (It's between
# two punctuation characters, so that Markdown next to it is read as it is next to a tag.)
_BR_TAG = re.compile(r"<br\s*/?>", re.IGNORECASE)
_BR_PLACEHOLDER = "\u2038\ue002\u2038"

# A `<br>` in HTML text (as a placeholder), with the whitespace around it that HTML doesn't show
# (only ASCII whitespace: others, such as a no-break space, are shown)
_HTML_BR = re.compile(rf"[ \t\r\n\f]*{_BR_PLACEHOLDER}[ \t\r\n\f]*")


class _HtmlText(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self.text = ""

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "br":
            self.text += _BR_PLACEHOLDER

    def handle_data(self, data: str) -> None:
        # (An entity isn't read as one in some elements, as `<style>`)
        self.text += data.replace("&amp;", "&")

    def handle_entityref(self, name: str) -> None:
        # (`_html_text()` writes each `&` as `&amp;`, so there's no other entity)
        self.text += "&"


def _html_text(x: str) -> str:
    """The text of some HTML, without its tags and comments, and with each `<br>` in the place of a
    placeholder (its entities aren't decoded)."""
    parser = _HtmlText()
    # (Each `&` is read as text, so that the entities are kept as they're written)
    parser.feed(x.replace("&", "&amp;"))
    # (A tag or comment that isn't finished at the end, as in `x<y`, is kept as text: newer Python
    # versions would drop it, and older ones keep it)
    rest, parser.rawdata = parser.rawdata, ""
    parser.close()
    return _HTML_BR.sub(_BR_PLACEHOLDER, parser.text + rest.replace("&amp;", "&"))


# The parts of multimark's LaTeX that matter for a line break: math and verbatim text (kept as they
# are), a break, an escaped character, and the start and end of a group (with its command)
_LATEX_BREAK_TOKEN = re.compile(
    r"(?P<keep>\\\(.*?\\\)|\\begin\{verbatim\}.*?\\end\{verbatim\})"
    rf"|(?P<break>\\\\\n|[ \t]*{_BR_PLACEHOLDER}[ \t]*\n?)"
    r"|(?P<open>\\href\{(?:\\.|[^\\{}])*\}\{|\\[A-Za-z]+\{|\{)"
    r"|(?P<close>\})"
    r"|\\.",
    re.DOTALL,
)


def _br_as_placeholders(x: str) -> str:
    """The Markdown text with each `<br>` in the place of a placeholder (but not in code, or after a
    backslash, as Markdown shows those as they are)."""

    def br(m: re.Match[str]) -> str:
        before = x[: m.start()]
        escaped = (len(before) - len(before.rstrip("\\"))) % 2 == 1
        return _BR_PLACEHOLDER if _BR_TAG.fullmatch(m[0]) and not escaped else m[0]

    return _MD_LITERAL.sub(br, x) if _BR_TAG.search(x) else x


def _split_latex_breaks(text: str) -> str:
    """Write the line breaks in multimark's LaTeX so that each is outside of any group.

    `\\textbf{a\\\\b}` becomes `\\textbf{a}\\\\ \\textbf{b}`, as a break in a group is an error in a table
    cell. A break that starts or ends a paragraph is dropped, as there's no line there to end.
    """
    if _LATEX_BREAK not in text and _BR_PLACEHOLDER not in text:
        return text

    parts: list[str] = []
    groups: list[str] = []
    done = 0
    for m in _LATEX_BREAK_TOKEN.finditer(text):
        parts.append(text[done : m.start()])
        done = m.end()
        if m["break"] is not None:
            parts.append("}" * len(groups) + _LATEX_BREAK + "".join(groups))
            continue
        if m["open"] is not None:
            groups.append(m["open"])
        elif m["close"] is not None and groups:
            groups.pop()
        parts.append(m[0])
    result = "".join(parts) + text[done:]

    result = re.sub(r"(\A|\n\n)(?:\\\\\n)+", r"\1", result)
    result = re.sub(r"(?:\\\\\n)+(?=\n|\Z)", "\n", result)
    # `\\` takes an optional `*` or `[...]`, so one that starts a line is kept from it by an empty
    # group
    return re.sub(r"(\\\\\n)(?=[*\[])", r"\1{}", result)


def _has_latex_break(text: str) -> bool:
    """Whether LaTeX has a line break outside of math and groups (one that'd end a table's row)."""
    depth = 0
    for m in _LATEX_BREAK_TOKEN.finditer(text) if _LATEX_BREAK in text else ():
        if m["break"] is not None and depth == 0:
            return True
        depth += (m["open"] is not None) - (m["close"] is not None)
    return False


def _md_latex(x: str) -> str:
    # Units notation (in `{{ }}`) is written as LaTeX after the Markdown is read, as in HTML
    units: list[str] = []
    if "{{" in x and "}}" in x:
        x, units = _units_as_placeholders(x, "latex")
    result = markdown_to_latex(
        _br_as_placeholders(_encode_space_link_dests(x)),
        extensions=["strikethrough", "math"],
        options=_STRIKETHROUGH,
    )
    # Display math is set inline, in display style, as `\[...\]` can't be in a table cell
    result = _LATEX_DISPLAY_MATH.sub(lambda m: f"\\(\\displaystyle {m.group(1)}\\)", result)
    result = _split_latex_breaks(result)
    if units:
        result = _UNIT_PLACEHOLDER_LATEX.sub(lambda m: units[int(m[1])], result)
    # Strip trailing newline that cmark adds
    return result.rstrip("\n")


def _process_text(x: str | BaseText | None, context: str = "html") -> str:
    if x is None:
        return ""

    escape_fn = _html_escape if context == "html" else _latex_escape

    if isinstance(x, str):
        return escape_fn(x)

    elif isinstance(x, BaseText):
        return x.to_html() if context == "html" else x.to_latex()

    raise TypeError(f"Invalid type: {type(x)}")


def _process_text_id(x: str | BaseText | None) -> str:
    return _process_text(x).replace(" ", "-")


def _html_escape(x: str) -> str:
    return html.escape(x)


# A backslash, a tilde and a circumflex have no prefixed form in LaTeX: a doubled backslash is a
# line break, and a prefixed tilde or circumflex is an accent that takes the next character. `<`,
# `>` and `|` print as `¡`, `¿` and `—` under pdflatex's default (OT1) font encoding, so they're
# written as macros too. pdflatex stops at a narrow no-break space (U+202F), and the default fonts of
# xelatex and lualatex don't have it.
_LATEX_MACRO_CHARS = {
    "\\": "\\textbackslash{}",
    "~": "\\textasciitilde{}",
    "^": "\\textasciicircum{}",
    "<": "\\textless{}",
    ">": "\\textgreater{}",
    "|": "\\textbar{}",
    "\u202f": "\\,",
}

# LaTeX's fonts join some characters into others: `--` prints as an en dash, `---` as an em dash,
# two backquotes or apostrophes as a curly quote, two commas as `„` (with T1 fonts, as in Quarto's
# PDFs), and a backquote after `?` or `!` as `¿` or `¡`. An empty group between them keeps them as
# they are (as multimark does for dashes in Markdown).
_LATEX_LIGATURE = re.compile(r"(?<=-)(?=-)|(?<=')(?=')|(?<=,)(?=,)|(?<=[`?!])(?=`)")


def _latex_escape(text: str) -> str:
    latex_escape_regex = "[\\\\&%$#_{}~^<>|\u202f]"
    text = re.sub(
        latex_escape_regex,
        lambda match: _LATEX_MACRO_CHARS.get(match.group(), "\\" + match.group()),
        text,
    )

    return _LATEX_LIGATURE.sub("{}", text)


def escape_pattern_str_latex(pattern_str: str) -> str:
    pattern = r"(\{[x0-9]+\})"

    return process_string(pattern_str, pattern, _latex_escape)


def process_string(string: str, pattern: str, func: Callable[[str], str]) -> str:
    """
    Apply a function to segments of a string that are unmatched by a regex pattern.

    This function splits a string based on a regex pattern to a list of strings, and invokes the
    supplied function (in `func=`) to those list elements that *do not* match the pattern (i.e.,
    the matched components are untouched). Finally, the processed list of text fragments is then
    joined back into a single .

    Parameters
    ----------
    string
        The string to process.
    pattern
        The regex pattern used for splitting the input string.
    func
        The function applied to elements that do not match the pattern.

    Returns
    -------
    str
        A processed string.
    """

    # Split the string by the pattern
    split_result = re.split(pattern, string)

    # Apply the function to elements that do not match the pattern
    processed_list = (func(part) if not re.match(pattern, part) else part for part in split_result)

    # Recombine the list elements to obtain a selectively processed string
    combined_str = "".join(processed_list)

    return combined_str
