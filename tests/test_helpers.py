from typing import get_args

from great_tables import GT, exibble, vals
from great_tables._helpers import (
    LETTERS,
    letters,
    pct,
    px,
    random_id,
    google_font,
    _get_font_stack,
    _EMOJI_FONTS,
    FontStackName,
    system_fonts,
    define_units,
    FONT_STACKS,
    _scaled_px,
    _generate_tokens_list,
    _units_to_subscript,
    _units_to_superscript,
    _units_html_sub_super,
    _replace_units_symbol,
    _units_symbol_replacements,
    GoogleFont,
    UnitStr,
    UnitDefinition,
    UnitDefinitionList,
)
import pytest


@pytest.fixture
def font_stack_names():
    yield {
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
    }


def test_px():
    assert str(px(12)) == "12px"


def test_pct():
    assert str(pct(80)) == "80%"


def test_random_id():
    rid = random_id()
    assert len(rid) == 10
    assert not set(rid).difference(letters())
    assert len(random_id(5)) == 5


def test_css_escape_value():
    from great_tables._helpers import css_escape_value

    assert css_escape_value("100px") == "100px"
    assert css_escape_value("rgba(128,128,128,0.05)") == "rgba(128,128,128,0.05)"
    assert css_escape_value('100px"') == '100px"'
    assert css_escape_value("16px}") == r"16px\}"
    assert css_escape_value("8px; color: red") == r"8px\; color: red"
    assert css_escape_value("100px</style>") == r"100px\3c /style>"

    # An escape that's already there is kept, so a value can be escaped twice
    assert css_escape_value(r"'O\'Reilly Sans', serif") == r"'O\'Reilly Sans', serif"
    assert css_escape_value("a\\") == "a\\\\"
    for value in ["16px}", "8px; color: red", "100px</style>", "a\\", "a\\<b", "a\\\n"]:
        once = css_escape_value(value)
        assert css_escape_value(once) == once


def test_css_escape_id():
    from great_tables._helpers import css_escape_id

    assert css_escape_id("my-table") == "my-table"
    assert css_escape_id("my table") == r"my\ table"
    assert css_escape_id('a"b') == r"a\"b"
    assert css_escape_id("1abc") == r"\31 abc"


def test_lowercases():
    lowercases = letters()
    assert isinstance(lowercases, list)
    assert len(lowercases) == 26

    good_letters = "greattables"
    assert not set(good_letters).difference(lowercases)

    bad_letters = "#$!^%#TABLES"
    assert set(bad_letters).difference(lowercases)


def test_uppercases():
    uppercases = LETTERS()
    assert isinstance(uppercases, list)
    assert len(uppercases) == 26

    good_letters = "GREATTABLES"
    assert not set(good_letters).difference(uppercases)

    bad_letters = "#$!^%#tables"
    assert set(bad_letters).difference(uppercases)


def test_google_font():
    font_name = "Roboto"
    font = google_font(font_name)
    assert isinstance(font, GoogleFont)
    assert font.get_font_name() == font_name
    assert (
        font.make_import_stmt()
        == "@import url('https://fonts.googleapis.com/css2?family=Roboto&display=swap');"
    )
    assert str(font) == repr(font) == f"GoogleFont({font_name})"


def test_google_font_class():
    font_name = "Roboto"
    font = GoogleFont(font_name)
    assert font.get_font_name() == font_name
    assert (
        font.make_import_stmt()
        == "@import url('https://fonts.googleapis.com/css2?family=Roboto&display=swap');"
    )


def test_google_font_make_import_stmt_with_spaces():
    # Font names with spaces should have those spaces replaced with a '+'
    font = GoogleFont("Open Sans")
    expected = "@import url('https://fonts.googleapis.com/css2?family=Open+Sans&display=swap');"
    assert font.make_import_stmt() == expected


def test_google_font_repr():
    # Font name without spaces
    font = GoogleFont("Helvetica")
    assert repr(font) == "GoogleFont(Helvetica)"
    assert str(font) == "GoogleFont(Helvetica)"

    # Font name with spaces
    font_spaces = GoogleFont("IBM Plex Sans")
    assert repr(font_spaces) == "GoogleFont(IBM Plex Sans)"
    assert str(font_spaces) == "GoogleFont(IBM Plex Sans)"


def test_get_font_stack_raises():
    name = "fake_name"
    with pytest.raises(ValueError) as exc_info:
        _get_font_stack(name)

    assert f"Invalid font stack name: {name}" in exc_info.value.args[0]


def test_get_font_stack_add_emoji_false(font_stack_names):
    assert all(
        _get_font_stack(name, add_emoji=False) == FONT_STACKS[name] for name in font_stack_names
    )


def test_get_font_stack_add_emoji_true(font_stack_names):
    extended_emoji = {"Apple Color Emoji", "Segoe UI Emoji", "Segoe UI Symbol", "Noto Color Emoji"}
    assert all(
        extended_emoji.issubset(_get_font_stack(name, add_emoji=True)) for name in font_stack_names
    )


def test_font_stack_names_match_font_stacks(font_stack_names):
    assert set(get_args(FontStackName)) == set(FONT_STACKS) == font_stack_names


def test_system_fonts_leaves_stacks_unchanged():
    # Getting a stack (with its emoji fonts) again gives the same list, and changing the list that
    # was given changes neither the stack nor the next list
    stack = list(FONT_STACKS["didone"])
    first = system_fonts("didone")
    first.append("Comic Sans MS")

    assert system_fonts("didone") == [*stack, *_EMOJI_FONTS]
    assert FONT_STACKS["didone"] == stack
    assert _get_font_stack("didone", add_emoji=False) is not FONT_STACKS["didone"]


def test_opt_table_font_stack_has_emoji_fonts_once():
    for _ in range(3):
        fonts = GT(exibble).opt_table_font(stack="humanist")._options.table_font_names.value

    assert fonts == [*FONT_STACKS["humanist"], *_EMOJI_FONTS]


@pytest.mark.parametrize(
    "units, x_out",
    [
        ("m^2", ["m^2"]),
        ("m s^-1", ["m", "s^-1"]),
    ],
)
def assert_generate_tokens_list(units: str, x_out: str):
    x = _generate_tokens_list(units_notation=units)
    assert x == x_out


@pytest.mark.parametrize(
    "units, x_out",
    [
        ("/s", ["s^-1"]),
        ("kg /m^3", ["kg", "m^-3"]),
        ("m /s^2", ["m", "s^-2"]),
        ("mol /m^-2", ["mol", "m^2"]),
        ("/t_0^2", ["t_0^-2"]),
        ("/h[_0^3]", ["h[_0^-3]"]),
        ("t_0 / t_n", ["t_0", "/", "t_n"]),
        # inverting a `-1` exponent leaves a first power, which has no exponent
        ("/s^-1", ["s"]),
        ("kg /m^-1", ["kg", "m"]),
        ("/t_0^-1", ["t_0"]),
        ("/h[_0^-1]", ["h_0"]),
    ],
)
def test_generate_tokens_list_slashed_unit(units: str, x_out: list[str]):
    assert _generate_tokens_list(units_notation=units) == x_out


def test_define_units_slashed_unit_with_exponent():
    x = define_units(units_notation="kg /m^3").to_html()
    assert x == define_units(units_notation="kg m^-3").to_html()
    assert x == (
        'kg m<span style="white-space:nowrap;"><sup style="line-height:0;">&minus;3</sup></span>'
    )


@pytest.mark.parametrize(
    "units, spaced",
    [
        ("x10^9/L", "x10^9 / L"),
        ("10^3/uL", "10^3 / uL"),
        ("m^2/s", "m^2 / s"),
        ("W/m^2/K", "W / m^2 / K"),
        ("kg m^-2/s", "kg m^-2 / s"),
        ("h_0/s", "h_0 / s"),
        ("h[_0^3]/s", "h[_0^3] / s"),
        ("m^(1/2)/s", "m^(1/2) / s"),
        ("m^1/2/s", "m^1/2 / s"),
        ("m^0.5/s", "m^0.5 / s"),
        ("t_1/2/d", "t_1/2 / d"),
    ],
)
def test_define_units_inline_slash_matches_spaced_slash(units: str, spaced: str):
    assert define_units(units).to_html() == define_units(spaced).to_html()
    assert define_units(units).to_latex() == define_units(spaced).to_latex()


@pytest.mark.parametrize(
    "units, html, latex",
    [
        (
            "x10^9/L",
            '&times;10<span style="white-space:nowrap;"><sup style="line-height:0;">9</sup></span>/L',
            "\\ensuremath{\\times}10\\textsuperscript{9}/L",
        ),
        (
            "10^3/uL",
            '10<span style="white-space:nowrap;"><sup style="line-height:0;">3</sup></span>/µL',
            "10\\textsuperscript{3}/\\ensuremath{\\mu}L",
        ),
        (
            "W/m^2/K",
            'W/m<span style="white-space:nowrap;"><sup style="line-height:0;">2</sup></span>/K',
            "W/m\\textsuperscript{2}/K",
        ),
        (
            "m^(1/2)",
            'm<span style="white-space:nowrap;"><sup style="line-height:0;">(1/2)</sup></span>',
            "m\\textsuperscript{(1/2)}",
        ),
        (
            "t_1/2",
            't<span style="white-space:nowrap;"><sub style="line-height:0;">1/2</sub></span>',
            "t\\textsubscript{1/2}",
        ),
        (
            "*m/s*",
            "<em>m/s</em>",
            "\\emph{m/s}",
        ),
        (
            "**m/s**",
            "<strong>m/s</strong>",
            "\\textbf{m/s}",
        ),
        (
            "**m**^2/s",
            '<strong>m</strong><span style="white-space:nowrap;"><sup style="line-height:0;">2</sup></span>/s',
            "\\textbf{m}\\textsuperscript{2}/s",
        ),
        (
            "<a/b>",
            "&lt;a/b&gt;",
            "\\textless{}a/b\\textgreater{}",
        ),
        (
            "_m/s_",
            "<em>m/s</em>",
            "\\emph{m/s}",
        ),
        (
            "kg m / s^2",
            'kg m/s<span style="white-space:nowrap;"><sup style="line-height:0;">2</sup></span>',
            "kg m/s\\textsuperscript{2}",
        ),
        (
            "g/L %C6H12O6%",
            'g/L C<span style="white-space:nowrap;"><sub style="line-height:0;">6</sub></span>H<span style="white-space:nowrap;"><sub style="line-height:0;">12</sub></span>O<span style="white-space:nowrap;"><sub style="line-height:0;">6</sub></span>',
            "g/L C\\textsubscript{6}H\\textsubscript{12}O\\textsubscript{6}",
        ),
    ],
)
def test_define_units_inline_slash_rendering(units: str, html: str, latex: str):
    assert define_units(units).to_html() == html
    assert define_units(units).to_latex() == latex


@pytest.mark.parametrize(
    "units, script",
    [
        ("m^1/2", "1/2"),
        ("V Hz^-1/2", "-1/2"),
        ("t_1/2", "1/2"),
        ("m^2/2", "2/2"),
        ("e^x/y", "x/y"),
        ("m^x/s", "x/s"),
    ],
)
def test_generate_tokens_list_keeps_fraction_in_script(units: str, script: str):
    # A slash between two numbers, or after an exponent or subscript that isn't a number, is part
    # of the exponent or subscript
    tokens = _generate_tokens_list(units_notation=units)
    assert "/" not in tokens
    assert tokens[-1].endswith(script)


@pytest.mark.parametrize(
    "content, x_out",
    [
        ("2"),
        (""),
    ],
)
def assert_units_to_subscript(content: str):
    x = _units_to_subscript(content=content)
    assert (
        x == f'<span style="white-space:nowrap;"><sub style="line-height:0;>{content}</sub></span>'
    )


@pytest.mark.parametrize(
    "content",
    [
        ("2"),
        (""),
    ],
)
def assert_units_to_superscript(content: str):
    x = _units_to_superscript(content=content)
    assert (
        x == f'<span style="white-space:nowrap;"><sup style="line-height:0;>{content}</sup></span>'
    )


@pytest.mark.parametrize(
    "content_sub, content_sup",
    [
        (
            "*2i*",
            "3.23517",
        ),
        (
            "0",
            "e2.7",
        ),
    ],
)
def assert_units_html_sub_super(content_sub: str, content_sup: str):
    x = _units_html_sub_super(content_sub=content_sub, content_sup=content_sup)
    assert (
        x
        == f'<span style="display:inline-block;line-height:1em;text-align:left;font-size:60%;vertical-align:-0.25em;margin-left:0.1em;">{content_sup}<br>{content_sub}</span>'
    )


@pytest.mark.parametrize(
    "text, detect, pattern, replace, x_out",
    [
        ("-10^-5", "^-", "^-", "&minus;", "&minus10^-5"),
        ("uL", "^uL$", "uL", "&micro;L", "&micro;L"),
        ("umol_0", "^umol", "^umol", "&micro;mol", "&micro;mol_0"),
    ],
)
def assert_replace_units_symbol(text: str, detect: str, pattern: str, replace: str, x_out: str):
    x = _replace_units_symbol(text=text, detect=detect, pattern=pattern, replace=replace)
    assert x == x_out


@pytest.mark.parametrize(
    "text, x_out",
    [
        ("um", "&micro;m"),
        (":Omicron:", "&Omicron;"),
    ],
)
def assert_units_symbol_replacements(text: str, x_out: str):
    x = _units_symbol_replacements(text=text)
    assert x == x_out


@pytest.mark.parametrize(
    "units_notation, x_out",
    [
        # unit with superscript
        (
            "m^2",
            'm<span style="white-space:nowrap;"><sup style="line-height:0;">2</sup></span>',
        ),
        # unit with subscript
        (
            "h_0",
            'h<span style="white-space:nowrap;"><sub style="line-height:0;">0</sub></span>',
        ),
        # unit with superscript and subscript
        (
            "h_0^3",
            'h<span style="white-space:nowrap;"><sub style="line-height:0;">0</sub></span><span style="white-space:nowrap;"><sup style="line-height:0;">3</sup></span>',
        ),
        # unit with superscript and subscript (using overstriking)
        (
            "h[_0^3]",
            'h<span style="display:inline-block;line-height:1em;text-align:left;font-size:60%;vertical-align:-0.25em;margin-left:0.1em;">3<br>0</span>',
        ),
        # slashed-unit shorthand for a '-1' exponent
        (
            "/s",
            's<span style="white-space:nowrap;"><sup style="line-height:0;">&minus;1</sup></span>',
        ),
        # slashes between units normalized
        (
            "t_0 / t_n",
            't<span style="white-space:nowrap;"><sub style="line-height:0;">0</sub></span>/t<span style="white-space:nowrap;"><sub style="line-height:0;">n</sub></span>',
        ),
        # multiple inline units, separating by a space
        (
            "kg^2 m^-1",
            'kg<span style="white-space:nowrap;"><sup style="line-height:0;">2</sup></span> m<span style="white-space:nowrap;"><sup style="line-height:0;">&minus;1</sup></span>',
        ),
        # use of a number allowed with previous rules
        (
            "10^3 kg^2 m^-1",
            '10<span style="white-space:nowrap;"><sup style="line-height:0;">3</sup></span> kg<span style="white-space:nowrap;"><sup style="line-height:0;">2</sup></span> m<span style="white-space:nowrap;"><sup style="line-height:0;">&minus;1</sup></span>',
        ),
        # "use of 'x' preceding number to form scalar multiplier
        (
            "x10^3 kg^2 m^-1",
            '&times;10<span style="white-space:nowrap;"><sup style="line-height:0;">3</sup></span> kg<span style="white-space:nowrap;"><sup style="line-height:0;">2</sup></span> m<span style="white-space:nowrap;"><sup style="line-height:0;">&minus;1</sup></span>',
        ),
        # hyphen is transformed to minus sign when preceding a unit
        (
            "-h^2",
            '&minus;h<span style="white-space:nowrap;"><sup style="line-height:0;">2</sup></span>',
        ),
        # italicization of base unit
        (
            "*m*^2",
            '<em>m</em><span style="white-space:nowrap;"><sup style="line-height:0;">2</sup></span>',
        ),
        # emboldening of base unit
        (
            "**m**^2",
            '<strong>m</strong><span style="white-space:nowrap;"><sup style="line-height:0;">2</sup></span>',
        ),
        # italicizing and emboldening of base unit
        (
            "_**m**_^2",
            '<em><strong>m</strong></em><span style="white-space:nowrap;"><sup style="line-height:0;">2</sup></span>',
        ),
        # styling of subscripts and superscripts
        (
            "h_*0*^**3**",
            'h<span style="white-space:nowrap;"><sub style="line-height:0;"><em>0</em></sub></span><span style="white-space:nowrap;"><sup style="line-height:0;"><strong>3</strong></sup></span>',
        ),
        # transformation of common units from ASCII to preferred form
        (
            "ug",
            "&micro;g",
        ),
        # insertion of common symbols and Greek letters via `:[symbol name]:`
        (
            ":angstrom:",
            "&#8491;",
        ),
        # use of chemical formulas via `%[chemical formula]%`
        (
            "%C6H12O6%",
            'C<span style="white-space:nowrap;"><sub>6</sub></span>H<span style="white-space:nowrap;"><sub>12</sub></span>O<span style="white-space:nowrap;"><sub>6</sub></span>',
        ),
    ],
)
def assert_define_units_html_superscript():
    x = define_units(units_notation="m^2").to_html()
    assert x == 'm<span style="white-space:nowrap;"><sup style="line-height:0;">2</sup></span>'


def test_unit_definition_class_construction():
    unit_def = UnitDefinition(token="m^2", unit="m", exponent="2")
    assert unit_def.token == "m^2"
    assert unit_def.unit == "m"
    assert unit_def.exponent == "2"
    assert unit_def.unit_subscript is None
    assert unit_def.sub_super_overstrike is False
    assert unit_def.chemical_formula is False


def test_unit_definition_list_class_construction():
    unit_def_list = UnitDefinitionList([UnitDefinition(token="m^2", unit="m", exponent="2")])
    assert unit_def_list.units_list == [UnitDefinition(token="m^2", unit="m", exponent="2")]
    assert (
        str(unit_def_list)
        == repr(unit_def_list)
        == "UnitDefinitionList([UnitDefinition("
        + "token='m^2', unit='m', unit_subscript=None, exponent='2', sub_super_overstrike=False, "
        + "chemical_formula=False, built=None)])"
    )


def test_unit_str_class_construction():
    unit_str = UnitStr(["a b"])
    assert unit_str.units_str == ["a b"]
    assert str(unit_str) == repr(unit_str) == "UnitStr(['a b'])"
    assert len(unit_str) == 1


def test_unit_str_from_str_single_unit():
    res = UnitStr.from_str("speed {{m s^-1}}").units_str

    assert len(res) == 3
    assert res[0] == "speed "
    assert isinstance(res[1], UnitDefinitionList)
    assert res[1] == define_units(units_notation="m s^-1")
    assert res[2] == ""


def test_unit_str_from_str_two_units():
    res = UnitStr.from_str("speed {{m s^-1}} and acceleration {{m s^-2}}").units_str

    assert len(res) == 5
    assert res[0] == "speed "
    assert isinstance(res[1], UnitDefinitionList)
    assert res[1] == define_units(units_notation="m s^-1")
    assert res[2] == " and acceleration "
    assert isinstance(res[3], UnitDefinitionList)
    assert res[3] == define_units(units_notation="m s^-2")
    assert res[4] == ""


def test_unit_str_from_without_units():
    res = UnitStr.from_str("a b").units_str

    assert len(res) == 1
    assert res[0] == "a b"


def test_unit_str_unmatched_brackets():
    res = UnitStr.from_str("speed {{m s^-1 and acceleration {{m s^-2}}").units_str

    assert len(res) == 3
    assert res[0] == "speed "
    assert isinstance(res[1], UnitDefinitionList)
    assert res[1] == define_units(units_notation="m s^-1 and acceleration {{m s^-2")
    assert res[2] == ""


def test_define_units_inverted_first_power_html():
    assert define_units(units_notation="/s^-1").to_html() == "s"


@pytest.mark.parametrize(
    "units, html, latex",
    [
        # a "_" or "^" with nothing on one side of it marks no subscript or exponent, so the unit
        # is written once, as it is
        ("m_", "m_", "m\\_"),
        ("m^", "m^", "m\\^{}"),
        ("_e", "_e", "\\_e"),
        ("^14", "^14", "\\^{}14"),
        ("_m_", "<em>m</em>", "\\emph{m}"),
    ],
)
def test_define_units_mark_at_either_end(units: str, html: str, latex: str):
    assert define_units(units_notation=units).to_html() == html
    assert define_units(units_notation=units).to_latex() == latex


@pytest.mark.parametrize(
    "units, x_out",
    [
        ("kg m^-3", "kg m\\textsuperscript{\\ensuremath{-}3}"),
        ("kg /m^3", "kg m\\textsuperscript{\\ensuremath{-}3}"),
        ("m / s", "m/s"),
        ("t_0", "t\\textsubscript{0}"),
        ("t_0^2", "t\\textsubscript{0}\\textsuperscript{2}"),
        # overstriking is HTML-only, so the subscript and exponent are written in sequence
        ("h[_0^3]", "h\\textsubscript{0}\\textsuperscript{3}"),
        ("%C6H12O6%", "C\\textsubscript{6}H\\textsubscript{12}O\\textsubscript{6}"),
        # chemistry notation works as it does in `fmt_chem()`
        ("%SO4^2-%", "SO\\textsubscript{4}\\textsuperscript{2\\ensuremath{-}}"),
        ("%Cl-%", "Cl\\textsuperscript{\\ensuremath{-}}"),
        ("%2H2O%", "2\\,H\\textsubscript{2}O"),
        ("%^14C%", "\\ensuremath{{}^{14}}C"),
        ("%PM2.5%", "PM\\textsubscript{2.5}"),
        ("x10^6 degC", "\\ensuremath{\\times}10\\textsuperscript{6} \\textdegree{}C"),
        ("-3 ohm", "\\ensuremath{-}3 \\ensuremath{\\Omega}"),
        (
            "um :alpha: :Omega: :Alpha:",
            "\\ensuremath{\\mu}m \\ensuremath{\\alpha} \\ensuremath{\\Omega} A",
        ),
        (":permil: :angstrom: :space:", "\\textperthousand{} \\AA{} ~"),
        ("*m*^2 **N**", "\\emph{m}\\textsuperscript{2} \\textbf{N}"),
        ("% & # $", "\\% \\& \\# \\$"),
        ("( m s^-1 )", "(m s\\textsuperscript{\\ensuremath{-}1})"),
    ],
)
def test_define_units_to_latex(units: str, x_out: str):
    assert define_units(units_notation=units).to_latex() == x_out


def test_units_symbols_latex_covers_html_symbols():
    from great_tables._helpers import UNITS_SYMBOLS_HTML, UNITS_SYMBOLS_LATEX

    assert UNITS_SYMBOLS_LATEX.keys() == UNITS_SYMBOLS_HTML.keys()


@pytest.mark.parametrize(
    "units, html, latex",
    [
        ("a * b", "a * b", "a * b"),
        ("a + b", "a + b", "a + b"),
        ("a # b", "a # b", "a \\# b"),
        ("a ## b", "a ## b", "a \\#\\# b"),
        ("1. a", "1. a", "1. a"),
        ("1) a", "1) a", "1) a"),
        ("a *** b", "a *** b", "a *** b"),
        ("a --- b", "a −−− b", "a \\ensuremath{-}{}\\ensuremath{-}{}\\ensuremath{-} b"),
        ("a ~~~ b", "a ~~~ b", "a \\textasciitilde{}\\textasciitilde{}\\textasciitilde{} b"),
        ("a >> b", "a &gt;&gt; b", "a \\textgreater{}\\textgreater{} b"),
        (
            "m^***",
            'm<span style="white-space:nowrap;"><sup style="line-height:0;">***</sup></span>',
            "m\\textsuperscript{***}",
        ),
        (
            "m_1.",
            'm<span style="white-space:nowrap;"><sub style="line-height:0;">1.</sub></span>',
            "m\\textsubscript{1.}",
        ),
        (
            "m[_1.^##]",
            (
                '<span style="display:inline-block;line-height:1em;text-align:left;'
                'font-size:60%;vertical-align:-0.25em;margin-left:0.1em;">'
                "##<br>1.</span>"
            ),
            "m\\textsubscript{1.}\\textsuperscript{\\#\\#}",
        ),
        (
            "m[_•^#]",
            (
                '<span style="display:inline-block;line-height:1em;text-align:left;'
                'font-size:60%;vertical-align:-0.25em;margin-left:0.1em;">'
                "#<br>•</span>"
            ),
            "m\\textsubscript{•}\\textsuperscript{\\#}",
        ),
        ("*m*", "<em>m</em>", "\\emph{m}"),
        ("**m**", "<strong>m</strong>", "\\textbf{m}"),
        ("_m_", "<em>m</em>", "\\emph{m}"),
        (
            "m_*e*",
            'm<span style="white-space:nowrap;"><sub style="line-height:0;"><em>e</em></sub></span>',
            "m\\textsubscript{\\emph{e}}",
        ),
        ("degC", "°C", "\\textdegree{}C"),
        ("ug", "µg", "\\ensuremath{\\mu}g"),
        (
            "x10^9/L",
            '&times;10<span style="white-space:nowrap;"><sup style="line-height:0;">9</sup></span>/L',
            "\\ensuremath{\\times}10\\textsuperscript{9}/L",
        ),
    ],
)
def test_define_units_no_block_markdown(units: str, html: str, latex: str):
    got_html = define_units(units_notation=units).to_html()
    got_latex = define_units(units_notation=units).to_latex()
    if units.startswith("m[_"):
        assert got_html == "m" + html
    else:
        assert got_html == html
    assert got_latex == latex


def test_md_inline_blank_strings():
    from great_tables._text import _md_html_inline, _md_latex_inline

    assert _md_html_inline("") == ""
    assert _md_html_inline("   ") == "   "
    assert _md_html_inline("", safe=True) == ""
    assert _md_latex_inline("") == ""
    assert _md_latex_inline("   ") == "   "


@pytest.mark.parametrize(
    "value, scale, expected",
    [
        ("1px", 1, 1),
        ("10px", 2.0, 20),
        # a whole-number result comes back as an int, so it renders as "20px"
        ("8px", 1.5, 12),
        # a fractional result is kept, since CSS accepts sub-pixel lengths
        ("0.5px", 0.5, 0.25),
        ("5px", 1.5, 7.5),
        ("5px", 0.5, 2.5),
        ("2.1px", 2.1, 4.41),
        # small scales stay visible instead of collapsing to 0px
        ("4px", 0.1, 0.4),
        # binary floating point is rounded away: 5 * 0.07 is 0.35000000000000003
        ("5px", 0.07, 0.35),
        ("5px", 2.9, 14.5),
    ],
)
def test_scaled_px(value: str, scale: float, expected: int | float):
    assert _scaled_px(value, scale) == expected


@pytest.mark.parametrize(
    "value, scale, expected", [("8px", 1.5, "12px"), ("5px", 0.5, "2.5px"), ("4px", 0.1, "0.4px")]
)
def test_scaled_px_renders_without_a_trailing_zero(value: str, scale: float, expected: str):
    assert px(_scaled_px(value, scale)) == expected


def test_define_units_empty_string():
    result = define_units("")
    assert isinstance(result, UnitDefinitionList)
    assert len(result) == 0


def test_google_font_make_import_stmt():
    font = GoogleFont("Roboto")
    stmt = font.make_import_stmt()
    assert "fonts.googleapis.com" in stmt
    assert "Roboto" in stmt


def test_google_font_make_import_stmt_spaces():
    font = GoogleFont("IBM Plex Sans")
    stmt = font.make_import_stmt()
    assert "IBM+Plex+Sans" in stmt


def test_google_font_get_font_name():
    font = GoogleFont("Open Sans")
    assert font.get_font_name() == "Open Sans"


def test_stub_sentinel_repr():
    from great_tables._helpers import _StubSentinel

    s = _StubSentinel()
    assert repr(s) == "stub"


def test_stub_sentinel_eq_same_type():
    from great_tables._helpers import _StubSentinel, stub

    assert stub == _StubSentinel()
    assert not (stub == "other")
    assert not (stub == 23)


def test_normalize_listable_nanoplot_options_wrong_type_raises():
    from great_tables._helpers import _normalize_listable_nanoplot_options

    with pytest.raises(ValueError, match="must be a"):
        _normalize_listable_nanoplot_options("not_an_int", int)


def test_normalize_listable_nanoplot_options_wrong_list_element_raises():
    from great_tables._helpers import _normalize_listable_nanoplot_options

    with pytest.raises(ValueError, match="must be a list of"):
        _normalize_listable_nanoplot_options(["a", "b"], int)


def test_unit_str_to_latex():
    # The text around the units is escaped as in any other label
    unit_str = UnitStr.from_str("Density & mass ({{kg m^-2}})")

    assert unit_str.to_latex() == ("Density \\& mass (kg m\\textsuperscript{\\ensuremath{-}2})")


def test_unit_str_repr():
    from great_tables._helpers import UnitStr

    unit_str = UnitStr.from_str("{{kg}}")
    r = repr(unit_str)
    assert "UnitStr" in r


def test_unit_str_len():
    from great_tables._helpers import UnitStr

    unit_str = UnitStr.from_str("{{kg m^-2}}")
    assert len(unit_str) >= 1


def test_as_css_font_family_attr_value_only():
    from great_tables._utils import _as_css_font_family_attr

    result = _as_css_font_family_attr(["Arial", "Helvetica"], value_only=True)
    assert result == "Arial, Helvetica"
    assert "font-family:" not in result


def test_as_css_font_family_attr_with_spaces_value_only():
    from great_tables._utils import _as_css_font_family_attr

    result = _as_css_font_family_attr(["Times New Roman", "Georgia"], value_only=True)
    assert result == "'Times New Roman', Georgia"


@pytest.mark.parametrize(
    "font, css",
    [
        ("O'Reilly Sans", "'O\\'Reilly Sans'"),
        ("O'Reilly", "'O\\'Reilly'"),
        ("Back\\slash", "'Back\\\\slash'"),
        ("'Segoe UI'", "'Segoe UI'"),
        ('"Segoe UI"', '"Segoe UI"'),
    ],
)
def test_as_css_font_family_attr_escapes_quotes(font: str, css: str):
    from great_tables._utils import _as_css_font_family_attr

    assert _as_css_font_family_attr([font, "serif"], value_only=True) == f"{css}, serif"


def test_try_import_with_pip_install_line():
    # ImportError with pip_install_line message
    from great_tables._utils import _try_import

    with pytest.raises(ImportError, match="Run the following to install"):
        _try_import("nonexistent_module_xyz", pip_install_line="pip install xyz")


def test_try_import_without_pip_install_line():
    # ImportError without pip_install_line
    from great_tables._utils import _try_import

    with pytest.raises(ImportError, match="Module nonexistent_module_xyz not found"):
        _try_import("nonexistent_module_xyz", pip_install_line=None)


def test_unit_str_repr_html():
    # _repr_html_ calls to_html()
    from great_tables._helpers import UnitStr

    unit = UnitStr.from_str("{{m^2}}")
    html = unit._repr_html_()
    assert isinstance(html, str)
    assert len(html) > 0


def test_unit_definition_list_repr_html():
    # UnitDefinitionList._repr_html_ calls to_html()
    from great_tables._helpers import UnitDefinitionList, define_units

    unit_def = define_units("m^2")
    udl = UnitDefinitionList(units_list=list(unit_def))
    html = udl._repr_html_()
    assert isinstance(html, str)
    assert len(html) > 0


def test_stub_sentinel_singleton_first_call():
    # _StubSentinel.__new__ creates instance when _instance is None
    from great_tables._helpers import _StubSentinel

    original = _StubSentinel._instance

    try:
        _StubSentinel._instance = None
        s = _StubSentinel()

        assert isinstance(s, _StubSentinel)
        assert _StubSentinel._instance is s

        s2 = _StubSentinel()

        assert s is s2
    finally:
        _StubSentinel._instance = original


@pytest.mark.parametrize("formula", ["SO4^2-", "2H2O", "^{227}_{90}Th", "NO_x", "H2<b>"])
def test_define_units_chemical_formula_matches_fmt_chem(formula: str):
    assert [define_units(units_notation=f"%{formula}%").to_html()] == vals.fmt_chem(formula)
