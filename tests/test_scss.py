import re

import pytest
import pandas as pd

from great_tables import GT
from great_tables._scss import font_color, css_add, compile_scss


@pytest.mark.parametrize(
    "src,dst",
    [
        ("#FFFFFF", "#000000"),
        ("#000000", "#FFFFFF"),
        ("white", "#000000"),
        ("black", "#FFFFFF"),
        ("silver", "#000000"),
        ("transparent", "#000000"),
        ("currentcolor", "currentcolor"),
        ("currentColor", "currentcolor"),
    ],
)
def test_font_color(src, dst):
    res = font_color(src, "#000000", "#FFFFFF")
    assert res == dst


@pytest.mark.parametrize(
    "src, dst",
    [
        ("transparent", "#000000"),
        ("currentColor", "currentcolor"),
        ("black", "#FFFFFF"),
    ],
)
def test_font_color_normalizes_table_color_names(src, dst):
    assert font_color(src, "black", "white") == dst


@pytest.mark.parametrize(
    "src,dst",
    [
        ("1px", "2px"),
        ("1%", "2%"),
        (1, 2),
    ],
)
def test_css_add(src: "str | int", dst: "str | int"):
    res = css_add(src, 1)
    assert res == dst


def test_scss_default_generated(snapshot):
    # we're using this just to generate the css
    gt = GT(pd.DataFrame({"x": [1, 2, 3]}))

    assert snapshot == compile_scss(gt, id="abc", compress=False, variables=False)


def test_compile_scss_escapes_table_id():
    gt = GT(pd.DataFrame({"x": [1]}))
    css = compile_scss(gt, id="my table", compress=False, variables=False)
    assert r"#my\ table" in css
    assert "#my table" not in css


def test_compile_scss_no_font_names():
    """compile_scss works when table_font_names is None (font_family_attr becomes empty string)."""
    gt = GT(pd.DataFrame({"x": [1, 2]})).tab_options(table_font_names=None)
    css = compile_scss(gt, id="abc", compress=False, variables=False)
    # Should produce CSS without a font-family rule
    assert isinstance(css, str)
    assert len(css) > 0


def _css_rule(css: str, selector: str) -> str:
    return re.search(rf"{re.escape(selector)} \{{(.*?)\}}", css, re.DOTALL).group(1)


@pytest.mark.parametrize(
    "options, padding_bottom",
    [
        ({}, "6px"),
        ({"column_labels_padding": "20px"}, "21px"),
        ({"heading_padding": "20px"}, "6px"),
    ],
)
def test_column_labels_padding_bottom(options: dict, padding_bottom: str):
    # As in gt, the column labels' bottom padding is `column_labels_padding` plus 1px
    gt = GT(pd.DataFrame({"x": [1, 2]})).tab_options(**options)
    rule = _css_rule(
        compile_scss(gt, id="abc", compress=False, variables=False), "#abc .gt_col_heading"
    )

    assert f"padding-bottom: {padding_bottom};" in rule


@pytest.mark.parametrize("background, color", [("#FFFFFF", "#333333"), ("#000000", "#FFFFFF")])
def test_footnotes_font_color(background: str, color: str):
    gt = GT(pd.DataFrame({"x": [1, 2]})).tab_options(table_background_color=background)
    css = compile_scss(gt, id="abc", compress=False, variables=False)

    assert "font-color(" not in css
    assert f"color: {color};" in _css_rule(css, "#abc .gt_footnotes")


@pytest.mark.parametrize("compress", [True, False])
@pytest.mark.parametrize("id, scope", [("abc", "#abc"), (None, ".gt_table")])
def test_element_rules_scoped_to_table(compress: bool, id: "str | None", scope: str):
    # Rules for bare elements mustn't reach other tables on the page
    gt = GT(pd.DataFrame({"x": [1, 2]}))
    css = compile_scss(gt, id=id, compress=compress, variables=False)
    selectors = [
        s.strip()
        for rule in re.findall(r"(?:^|\})\s*([^{}@]+?)\s*\{", css, flags=re.MULTILINE)
        for s in rule.split(",")
    ]
    elements = ["thead", "tbody", "tfoot", "tr", "td", "th", "p"]

    assert {f"{scope} {e}" for e in elements} <= set(selectors)
    assert not [s for s in selectors if s.split(" ")[0] in elements]


@pytest.mark.parametrize("variables", [True, False])
@pytest.mark.parametrize("compress", [True, False])
@pytest.mark.parametrize("id, scope", [("abc", "#abc .gt_table"), (None, ".gt_table")])
def test_links_take_the_text_color(variables: bool, compress: bool, id: "str | None", scope: str):
    # (A page's link color, underline offset and font weight don't reach into the table)
    gt = GT(pd.DataFrame({"x": [1, 2]}))
    css = compile_scss(gt, id=id, compress=compress, variables=variables)
    rule = _css_rule(css, f"{scope} a")

    assert "color: inherit;" in rule
    assert "font-weight: inherit;" in rule
    assert "text-decoration: underline;" in rule
    assert "text-underline-offset: auto;" in rule


def test_link_rule_is_never_important():
    # (So that what `fmt_url()` writes on a link, like a color of its own, wins over it)
    gt = GT(pd.DataFrame({"x": [1, 2]}))
    css = compile_scss(gt, id="abc", all_important=True)

    assert "padding-top: var(--gt-data-row-padding, 8px) !important;" in css
    assert "!important" not in _css_rule(css, "#abc .gt_table a")


def test_inlined_link_rule_keeps_what_fmt_url_writes():
    pytest.importorskip("css_inline")
    df = pd.DataFrame({"u": ["https://a.com"], "m": ["[x](https://x.com)"]})
    gt = GT(df, id="abc").fmt_url("u", color="red", show_underline=False).fmt_markdown("m")
    url, md = re.findall(r'<a [^>]*style="([^"]*)"', gt.as_raw_html(inline_css=True))

    assert "color: #FF0000;" in url and "text-decoration: none;" in url
    assert "color: inherit;" in md and "text-decoration: underline;" in md
