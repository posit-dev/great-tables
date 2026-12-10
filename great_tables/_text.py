from __future__ import annotations

import html
import re
from dataclasses import dataclass
from typing import TYPE_CHECKING

from latex2mathml.converter import convert as _tex_to_mathml
from multimark import markdown_to_html, markdown_to_latex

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


class Html(Text):
    """HTML text"""

    def to_html(self) -> str:
        if "{{" in self.text and "}}" in self.text:
            from great_tables._helpers import UnitStr

            unit_str = UnitStr.from_str(self.text)
            return unit_str.to_html()
        return self.text

    def to_latex(self) -> str:
        # html() is an HTML-only construct; for LaTeX, strip tags, decode entities and escape
        stripped = re.sub(r"<[^>]+>", "", self.text)
        return _latex_escape(html.unescape(stripped))


def _md_html(x: str) -> str:
    if "{{" in x and "}}" in x:
        from great_tables._helpers import UnitStr

        unit_str = UnitStr.from_str(x)
        processed_text = unit_str.to_html()
    else:
        processed_text = x

    str_result = markdown_to_html(
        _encode_space_link_dests(processed_text),
        unsafe=True,
        extensions=["table", "math"],
        math_renderer=_math_html,
    )
    if str_result is None:  # pragma: no cover
        return processed_text
    return re.sub(r"^<p>|</p>\n$", "", str_result)


def _math_html(tex: str, display: bool) -> str:
    """TeX math (`$...$` or `$$...$$` in Markdown) as MathML, which browsers draw themselves.

    The TeX is kept in the `alttext` attribute, for outputs that can't draw MathML. TeX that
    latex2mathml can't read is shown as it was written.
    """
    try:
        mathml = _tex_to_mathml(tex, display="block" if display else "inline")
    except Exception:  # noqa: BLE001 (latex2mathml's errors have no common base class)
        dollars = "$$" if display else "$"
        return html.escape(f"{dollars}{tex}{dollars}")
    return mathml.replace("<math ", f'<math alttext="{html.escape(tex)}" ', 1)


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

    edits = []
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
        dest = _MD_DEST_AND_TITLE.fullmatch(inner, lead).group("dest")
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


def _md_latex(x: str) -> str:
    result = markdown_to_latex(_encode_space_link_dests(x), extensions=["strikethrough", "math"])
    # Display math is set inline, in display style, as `\[...\]` can't be in a table cell
    result = _LATEX_DISPLAY_MATH.sub(lambda m: f"\\(\\displaystyle {m.group(1)}\\)", result)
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
# line break, and a prefixed tilde or circumflex is an accent that takes the next character. `<` and
# `>` print as `¡` and `¿` under pdflatex's default (OT1) font encoding, so they're written as
# macros too.
_LATEX_MACRO_CHARS = {
    "\\": "\\textbackslash{}",
    "~": "\\textasciitilde{}",
    "^": "\\textasciicircum{}",
    "<": "\\textless{}",
    ">": "\\textgreater{}",
}


def _latex_escape(text: str) -> str:
    latex_escape_regex = "[\\\\&%$#_{}~^<>]"
    text = re.sub(
        latex_escape_regex,
        lambda match: _LATEX_MACRO_CHARS.get(match.group(), "\\" + match.group()),
        text,
    )

    return text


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
