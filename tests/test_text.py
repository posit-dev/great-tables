import polars as pl
import pytest

from great_tables import GT, md
from great_tables._text import (
    BaseText,
    Text,
    Md,
    Html,
    _latex_escape,
    escape_pattern_str_latex,
    _process_text,
    _md_html,
    _md_latex,
)


def test_base_text_class():
    with pytest.raises(NotImplementedError):
        BaseText().to_html()

    with pytest.raises(NotImplementedError):
        BaseText().to_latex()


def test_text_class():
    assert Text("<p>Some Text</p>").to_html() == "<p>Some Text</p>"
    assert Text("__Some Text__").to_latex() == "__Some Text__"


def test_md_class():
    assert Md("**text**").to_html() == "<strong>text</strong>"


def test_html_class():
    assert Html("<strong>text</strong>").to_html() == "<strong>text</strong>"
    assert Html("<strong>text</strong>").to_latex() == "text"


def test_latex_escape():
    assert _latex_escape("a & b") == "a \\& b"
    assert _latex_escape("a & b & c") == "a \\& b \\& c"
    assert _latex_escape("\\a_\\d") == "\\textbackslash{}a\\_\\textbackslash{}d"


def test_latex_escape_backslash_tilde_and_circumflex():
    # these three cannot simply be prefixed: "\\\\" is a line break, and "\\~" / "\\^" are accents
    assert _latex_escape("a\\b") == "a\\textbackslash{}b"
    assert _latex_escape("a~b") == "a\\textasciitilde{}b"
    assert _latex_escape("a^b") == "a\\textasciicircum{}b"


def test_latex_escape_vertical_bar():
    # Prints as an em dash under the OT1 font encoding if it isn't escaped
    assert _latex_escape("a|b") == "a\\textbar{}b"
    # The same as in Markdown text
    assert _md_latex("a|b") == "a\\textbar{}b"


def test_latex_escape_prefixed_characters_are_unchanged():
    assert _latex_escape("&%$#_{}") == "\\&\\%\\$\\#\\_\\{\\}"


def test_escape_pattern_str_latex():
    assert escape_pattern_str_latex("{x}") == "{x}"
    assert escape_pattern_str_latex("a $_{1} %ab {2}") == "a \\$\\_{1} \\%ab {2}"
    assert escape_pattern_str_latex("a{b}c") == "a\\{b\\}c"


def test_process_text_html():
    assert _process_text("a & <b>", context="html") == "a &amp; &lt;b&gt;"
    assert _process_text(Text("a & <b>"), context="html") == "a & <b>"
    assert _process_text(Md("**a** & <b>"), context="html") == "<strong>a</strong> &amp; <b>"
    assert _process_text(Html("**a** & <b>"), context="html") == "**a** & <b>"
    assert _process_text(None, context="html") == ""


def test_process_text_latex():
    assert _process_text("a & _b_", context="latex") == "a \\& \\_b\\_"
    assert _process_text(Text("\\_\\$"), context="latex") == "\\_\\$"
    assert _process_text(Html("**a** & <b>bold</b>"), context="latex") == "**a** \\& bold"
    assert _process_text(Md("**a**"), context="latex") == "\\textbf{a}"
    assert _process_text(None, context="latex") == ""


def test_process_text_raises():
    with pytest.raises(TypeError) as exc_info:
        _process_text(1, context="html")  # type: ignore

    assert "Invalid type: <class 'int'>" in exc_info.value.args[0]


def test_md_latex():
    assert _md_latex("Testing **bold** text") == "Testing \\textbf{bold} text"
    assert _md_latex("Testing *italic* text") == "Testing \\emph{italic} text"
    assert _md_latex("Testing `code` text") == "Testing \\texttt{code} text"
    assert _md_latex("A [link](https://example.com)") == "A \\href{https://example.com}{link}"
    assert _md_latex("~~struck~~") == "\\sout{struck}"
    assert _md_latex("**bold** and *italic*") == "\\textbf{bold} and \\emph{italic}"


@pytest.mark.parametrize(
    "src,dst",
    [
        ("a  \nb", "a\\\\\nb"),
        ("a<br>b", "a\\\\\nb"),
        ("a <BR /> b", "a\\\\\nb"),
        ("a<br>\nb", "a\\\\\nb"),
        # Markdown next to a `<br>` is still read
        ("**a.**<br>*b*", "\\textbf{a.}\\\\\n\\emph{b}"),
        # A break isn't left in a group
        ("***a<br>b*** c", "\\emph{\\textbf{a}}\\\\\n\\emph{\\textbf{b}} c"),
        (
            "[a<br>b](http://x.y/%20)",
            "\\href{http://x.y/\\%20}{a}\\\\\n\\href{http://x.y/\\%20}{b}",
        ),
        # There's no line to end at the start or the end
        ("<br>a<br>", "a"),
        # `\\*` would take the asterisk
        ("a<br>\\*b", "a\\\\\n{}*b"),
        # Not a break in Markdown
        ("`<br>`", "\\texttt{\\textless{}br\\textgreater{}}"),
        ("\\<br>", "\\textless{}br\\textgreater{}"),
        # Math has its own
        ("$a \\\\\nb$<br>c", "\\(a \\\\\nb\\)\\\\\nc"),
    ],
)
def test_md_latex_line_breaks(src: str, dst: str):
    assert _md_latex(src) == dst


def test_md_latex_math():
    assert _md_latex("Area: $x^2$, at $5") == "Area: \\(x^2\\), at \\$5"
    # Display math is set inline (`\\[...\\]` can't be in a table cell), in display style
    assert _md_latex("$$\\frac{a}{b}$$ and $c$") == "\\(\\displaystyle \\frac{a}{b}\\) and \\(c\\)"
    assert _md_latex("$$a\nb$$") == "\\(\\displaystyle a\nb\\)"
    # An escaped bracket isn't display math
    assert _md_latex("\\[x\\]") == "{[}x{]}"
    assert _md_latex("`\\[x\\]`") == "\\texttt{\\textbackslash{}{[}x\\textbackslash{}{]}}"


def test_md_html():
    assert Md("*italic*").to_html() == "<em>italic</em>"
    assert Md("`code`").to_html() == "<code>code</code>"
    assert Md("[link](http://x.com)").to_html() == '<a href="http://x.com">link</a>'
    assert Md("**bold** and *italic*").to_html() == "<strong>bold</strong> and <em>italic</em>"
    # unsafe=True: raw HTML passes through
    assert Md("<b>raw</b>").to_html() == "<b>raw</b>"


def test_md_strikethrough():
    assert _md_html("~~old~~ new") == "<del>old</del> new"
    assert _md_html("~~old~~ new", safe=True) == "<del>old</del> new"
    assert _md_latex("~~old~~ new") == "\\sout{old} new"


@pytest.mark.parametrize("text", ["5~10 and 6~12", "~5", "H~2~O"])
def test_md_single_tildes_left_as_written(text: str):
    assert _md_html(text) == text
    assert _md_latex(text) == text.replace("~", "\\textasciitilde{}")


def test_md_html_table():
    # a Markdown table becomes an HTML table
    res = Md("| A | B |\n|---|---|\n| 1 | 2 |").to_html()

    assert res.startswith("<table>")
    assert "<th>A</th>" in res
    assert "<td>1</td>" in res

    # text with pipes that isn't a table is left alone
    assert Md("a | b").to_html() == "a | b"


MATHML = 'xmlns="http://www.w3.org/1998/Math/MathML"'


def test_md_html_math():
    # TeX math becomes MathML, with the TeX in `alttext`
    assert Md("Area: $x^2$").to_html() == (
        f'Area: <math alttext="x^2" {MATHML} display="inline">'
        "<mrow><msup><mi>x</mi><mn>2</mn></msup></mrow></math>"
    )
    assert Md("$$\\frac{a}{b}$$").to_html() == (
        f'<math alttext="\\frac{{a}}{{b}}" {MATHML} display="block">'
        "<mrow><mfrac><mrow><mi>a</mi></mrow><mrow><mi>b</mi></mrow></mfrac></mrow></math>"
    )
    # The TeX is escaped in `alttext`
    assert Md("$a<b$").to_html().startswith('<math alttext="a&lt;b" ')


def test_md_html_math_in_other_markdown():
    res = Md("**$x$** and [$y$](http://x.com)").to_html()
    assert res.startswith('<strong><math alttext="x" ')
    assert '<a href="http://x.com"><math alttext="y" ' in res
    assert '<th><math alttext="z" ' in Md("| $z$ |\n|---|").to_html()


@pytest.mark.parametrize(
    "text",
    [
        "It costs $5 or $10",
        "$ 5 and $10",
        "\\$x\\$",
        "`$x$`",
    ],
)
def test_md_html_dollars_that_are_not_math(text: str):
    # Pandoc's rules: dollar amounts, escaped dollars and code aren't math
    assert "<math" not in Md(text).to_html()


def test_md_html_math_latex2mathml_cannot_read_is_shown_as_written():
    assert Md("bad $x^$ and $$\\begin{matrix} a$$").to_html() == (
        "bad $x^$ and $$\\begin{matrix} a$$"
    )
    assert Md("$\\left< x^$").to_html() == "$\\left&lt; x^$"


def test_md_html_math_with_units():
    res = Md("$v^2$ in {{m^2 s^-2}}").to_html()
    assert res.startswith('<math alttext="v^2" ')
    assert '<sup style="line-height:0;">−2</sup>' in res


def test_md_latex_with_units():
    assert Md("**Area**, {{m^2}}").to_latex() == "\\textbf{Area}, m\\textsuperscript{2}"

    latex = GT(pl.DataFrame({"u": ["*Speed* {{m s^-1}}"]})).fmt_markdown("u").as_latex()
    assert "\\emph{Speed} m s\\textsuperscript{\\ensuremath{-}1} \\\\" in latex


def test_html_latex_with_units():
    assert Html("<b>Area</b> &amp; {{m^2}}").to_latex() == "Area \\& m\\textsuperscript{2}"


def test_math_in_a_table():
    gt = (
        GT(pl.DataFrame({"f": ["$e^{i\\pi}$"]}))
        .fmt_markdown("f")
        .tab_header(title=md("Euler: $e^{i\\pi} + 1 = 0$"))
        .tab_source_note(md("Costs $5 or $10"))
    )
    html = gt.as_raw_html()
    assert '<math alttext="e^{i\\pi} + 1 = 0" ' in html
    assert '<math alttext="e^{i\\pi}" ' in html
    assert "Costs $5 or $10" in html

    latex = gt.as_latex()
    assert "Euler: \\(e^{i\\pi} + 1 = 0\\)" in latex
    assert "\\(e^{i\\pi}\\)" in latex
    assert "Costs \\$5 or \\$10" in latex


def test_md_html_link_with_space_in_url():
    # A bare link destination containing spaces is percent-encoded so it still parses as a link
    assert Md("[a](http://x.com/a b)").to_html() == '<a href="http://x.com/a%20b">a</a>'
    assert (
        Md("[map](http://x.com/?q=1&spaced attr=True)").to_html()
        == '<a href="http://x.com/?q=1&amp;spaced%20attr=True">map</a>'
    )
    # Image destinations get the same treatment
    assert (
        Md("![i](http://x.com/i p.png)").to_html() == '<img src="http://x.com/i%20p.png" alt="i" />'
    )


def test_md_html_valid_link_forms_unchanged():
    # A bare destination followed by a title is already valid and is left alone
    assert (
        Md('[a](http://x.com/u "a title")').to_html()
        == '<a href="http://x.com/u" title="a title">a</a>'
    )
    # Angle-bracket destinations may already contain spaces
    assert Md("[a](<http://x.com/u v>)").to_html() == '<a href="http://x.com/u%20v">a</a>'
    # Link syntax inside code spans stays literal
    assert Md("`[a](b c)`").to_html() == "<code>[a](b c)</code>"
    # Link syntax inside fenced code blocks stays literal too
    assert Md("```\n[a](b c)\n```").to_html() == "<pre><code>[a](b c)\n</code></pre>\n"


def test_md_html_link_with_escaped_char_in_url():
    # An escaped closing parenthesis does not end the destination scan, so the
    # space after it is still encoded and the escape itself is left to the parser
    assert Md("[a](http://x.com/a\\)b c)").to_html() == '<a href="http://x.com/a)b%20c">a</a>'


def test_md_html_unterminated_link_left_as_text():
    # Without a closing parenthesis there is no destination to encode
    assert Md("[a](b c").to_html() == "[a](b c"
    assert Md("before [a](b c").to_html() == "before [a](b c"
    # A link after an unterminated one is still encoded
    assert (
        Md("[a](b c [d](http://x.com/d e)").to_html()
        == '[a](b c <a href="http://x.com/d%20e">d</a>'
    )


@pytest.mark.parametrize(
    "text, expected",
    [
        # The title is kept
        ('[a](http://x.com/a b "t")', '<a href="http://x.com/a%20b" title="t">a</a>'),
        ("[a](http://x.com/a\tb)", '<a href="http://x.com/a%09b">a</a>'),
        ("[a](mailto:a b@x.com)", '<a href="mailto:a%20b@x.com">a</a>'),
        ("[a](/docs/a b.html)", '<a href="/docs/a%20b.html">a</a>'),
        ("[a](#a b)", '<a href="#a%20b">a</a>'),
        ("[a](www.x.com/a b)", '<a href="www.x.com/a%20b">a</a>'),
        (
            "[a](http://x.com/a b) and [c](http://x.com/c d)",
            '<a href="http://x.com/a%20b">a</a> and <a href="http://x.com/c%20d">c</a>',
        ),
        ("`code` [a](http://x.com/a b)", '<code>code</code> <a href="http://x.com/a%20b">a</a>'),
        # An escaped backslash doesn't escape the bracket
        ("\\\\[a](http://x.com/a b)", '\\<a href="http://x.com/a%20b">a</a>'),
    ],
)
def test_md_html_link_dest_with_space_encoded(text: str, expected: str):
    assert Md(text).to_html() == expected


@pytest.mark.parametrize(
    "text, expected",
    [
        ("``[a](http://x.com/a b)``", "<code>[a](http://x.com/a b)</code>"),
        ("~~~\n[a](http://x.com/a b)\n~~~", "<pre><code>[a](http://x.com/a b)\n</code></pre>\n"),
        ("    [a](http://x.com/a b)", "<pre><code>[a](http://x.com/a b)\n</code></pre>\n"),
        ("\\[a](http://x.com/a b)", "[a](http://x.com/a b)"),
        (
            '<span title="[a](http://x.com/a b)">s</span>',
            '<span title="[a](http://x.com/a b)">s</span>',
        ),
        # Prose in brackets and parentheses isn't a URL
        ("see [the docs](and more)", "see [the docs](and more)"),
        # Nor is a destination running over lines
        ("[a](http://x.com/a\nb)", "[a](http://x.com/a\nb)"),
    ],
)
def test_md_html_link_syntax_left_literal(text: str, expected: str):
    assert Md(text).to_html() == expected


def test_md_latex_link_with_space_in_url():
    assert (
        _md_latex("[map](http://x.com/?q=1&spaced attr=True)")
        == "\\href{http://x.com/?q=1\\&spaced\\%20attr=True}{map}"
    )
    assert _md_latex("`[a](http://x.com/a b)`") == "\\texttt{{[}a{]}(http://x.com/a b)}"


@pytest.mark.parametrize(
    "src,dst",
    [
        ("2020--2021", "2020-{}-2021"),
        ("---", "-{}-{}-"),
        ("--flag", "-{}-flag"),
        ("``q''", "`{}`q'{}'"),
        ("?` !`", "?{}` !{}`"),
        ("a,,b,,,", "a,{},b,{},{},"),
        # These don't join with anything
        ("a-b - 'c' `d` - -1 ?! a, b,c", "a-b - 'c' `d` - -1 ?! a, b,c"),
    ],
)
def test_latex_escape_keeps_characters_apart(src: str, dst: str):
    assert _latex_escape(src) == dst


def test_latex_escape_dashes_as_in_markdown():
    assert _latex_escape("a--b---c") == Md("a--b---c").to_latex()


def test_html_to_latex_strips_tags():
    # Tags are stripped, remaining text is LaTeX-escaped
    assert Html("<b>bold</b>").to_latex() == "bold"
    assert Html("<em>italic</em>").to_latex() == "italic"
    assert Html('<a href="http://x.com">link</a>').to_latex() == "link"
    assert Html("<br/>").to_latex() == ""
    assert Html("<span class='x'>text</span>").to_latex() == "text"
    # Nested tags
    assert Html("<b><em>nested</em></b>").to_latex() == "nested"


@pytest.mark.parametrize(
    "src,dst",
    [
        # Only a `<` that starts a tag does in HTML
        (
            "<i>Note:</i> p < 0.05 and n > 30",
            "Note: p \\textless{} 0.05 and n \\textgreater{} 30",
        ),
        ("a < b<br>c > d", "a \\textless{} b\\\\\nc \\textgreater{} d"),
        ("x < {{m^2}} &amp; <b>y</b>", "x \\textless{} m\\textsuperscript{2} \\& y"),
        # A `>` in a comment or an attribute doesn't end it
        ("a<!-- x > <br> -->b", "ab"),
        ('<span title="a > b">x</span> &lt; &#123;&#123;y}}', "x \\textless{} \\{\\{y\\}\\}"),
        ("<style>a &lt; b</style> &amp; c", "a \\textless{} b \\& c"),
        # Any character is kept as it is
        ("\ufdd0 &amp; &amp;lt;", "\ufdd0 \\& \\&lt;"),
        # A tag or comment that isn't finished at the end is text, whatever the Python version
        ("x<y &amp; z", "x\\textless{}y \\& z"),
        ("<b>a</b> <!-- b", "a \\textless{}!-{}- b"),
        ("a </ b", "a \\textless{}/ b"),
    ],
)
def test_html_to_latex_keeps_all_of_the_text(src: str, dst: str):
    assert Html(src).to_latex() == dst


def test_html_to_latex_escapes_special_chars():
    # Special LaTeX chars in content are escaped after tag stripping
    assert Html("<b>a & b</b>").to_latex() == "a \\& b"
    assert Html("<em>100%</em>").to_latex() == "100\\%"
    assert Html("<b>$10</b>").to_latex() == "\\$10"
    assert Html("a & <b>b</b> & c").to_latex() == "a \\& b \\& c"


def test_html_to_latex_decodes_entities():
    assert Html("&mdash;").to_latex() == "\u2014"
    assert Html("a &amp; b").to_latex() == "a \\& b"
    assert Html("&lt;b&gt;").to_latex() == "\\textless{}b\\textgreater{}"


@pytest.mark.parametrize(
    "src,dst",
    [
        ("Price<br>(USD)", "Price\\\\\n(USD)"),
        ("a <BR /> b", "a\\\\\nb"),
        ('a<br class="x">b', "a\\\\\nb"),
        # HTML doesn't show the whitespace around a break
        ("a\n<br>\n\nb", "a\\\\\nb"),
        # (but it shows a no-break space)
        ("a<br><b>\u202fb</b>", "a\\\\\n\\,b"),
        ("<b>a<br>b</b> &amp; c", "a\\\\\nb \\& c"),
        ("{{m^2}}<br>b", "m\\textsuperscript{2}\\\\\nb"),
        # There's no line to end at the start or the end
        ("<br>a<br>", "a"),
        # `\\*` and `\\[` would take what follows
        ("a<br>*b", "a\\\\\n{}*b"),
        ("a<br>[b]", "a\\\\\n{}[b]"),
        # Not breaks
        ("a &lt;br&gt; b", "a \\textless{}br\\textgreater{} b"),
        ("<!-- <br> -->a", "a"),
    ],
)
def test_html_to_latex_line_breaks(src: str, dst: str):
    assert Html(src).to_latex() == dst


@pytest.mark.parametrize(
    "text, expected",
    [
        ("One.\n\nTwo.", "<p>One.</p>\n<p>Two.</p>\n"),
        ("Intro\n\n- a\n- b", "<p>Intro</p>\n<ul>\n<li>a</li>\n<li>b</li>\n</ul>\n"),
        ("- a\n\nEnd", "<ul>\n<li>a</li>\n</ul>\n<p>End</p>\n"),
        ("Just *one*.", "Just <em>one</em>."),
        ("One <p>x</p>", "One <p>x</p>"),
        ("Line<br>break", "Line<br>break"),
    ],
)
def test_md_html_multiple_blocks_keep_balanced_paragraph_tags(text, expected):
    assert _md_html(text) == expected
