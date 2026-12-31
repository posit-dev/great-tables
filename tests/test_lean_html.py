"""`as_raw_html(css="lean")`: a table's HTML with only the CSS that it uses, and strict CSPs."""

from __future__ import annotations

import re
import warnings
from pathlib import Path

import polars as pl
import pytest

import great_tables
from great_tables import GT, GTI, google_font, loc, style
from great_tables._gt_data import StyleInfo
from great_tables._scss import _RULE, compile_scss, html_classes, lean_rules

EXIBBLE = pl.read_csv(Path(great_tables.__file__).parent / "data" / "06-exibble.csv")
IMAGES = Path(great_tables.__file__).parent / "data" / "metro_images"

# The Content Security Policy that MCP Apps hosts give an app's sandboxed frame by default
STRICT_CSP = (
    "default-src 'none'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; "
    "img-src 'self' data:; media-src 'self' data:; connect-src 'none'"
)


def style_block(html: str) -> str:
    found = re.search(r"<style>\n(.*?)\n</style>", html, re.DOTALL)
    assert found is not None
    return found[1]


def full_table() -> GT:
    return (
        GT(EXIBBLE, rowname_col="row", groupname_col="group", id="abc")
        .tab_header("Title", "Subtitle")
        .tab_spanner("Spanner", ["num", "char"])
        .summary_rows(fns={"Min": pl.col("num").min()})
        .tab_footnote("A note.", loc.body("num", [0]))
        .tab_source_note("Source")
        .opt_row_striping()
        .tab_style(style.fill("LightCyan"), loc.body(columns="char"))
        .data_color(columns="currency", palette="Blues")
    )


def test_lean_css_is_resolved_and_small():
    tbl = GT(EXIBBLE)
    lean = tbl.as_raw_html(css="lean")
    css = style_block(lean)
    assert "var(" not in css and "--" not in css
    assert len(lean) < len(tbl.as_raw_html()) / 3


def test_lean_css_has_the_rules_for_what_the_table_has():
    plain = style_block(GT(EXIBBLE, id="abc").as_raw_html(css="lean"))
    assert "#abc .gt_table{" in plain and "#abc .gt_col_heading{" in plain
    assert ".gt_title" not in plain and ".gt_footnote" not in plain

    full = style_block(full_table().as_raw_html(css="lean"))
    for name in ["gt_title", "gt_subtitle", "gt_group_heading", "gt_footnote", "gt_sourcenote"]:
        assert f"#abc .{name}{{" in full
    assert ".gt_striped{" in full

    # (Only the rules of classes that the HTML has are kept)
    used = html_classes(full_table().as_raw_html(css="lean"))
    for selector_list, _ in _RULE.findall(full):
        for selector in selector_list.split(","):
            assert set(re.findall(r"\.([\w-]+)", selector)) <= used


def test_lean_rules():
    css = "#x .a,\n#x .b .c {\n  color: red;\n  font-family: 'A B',  serif;\n}\n\n#x .c { x: y; }"
    assert lean_rules(css, {"a"}) == "#x .a{color:red;font-family:'A B',serif}"
    assert lean_rules(css, {"b", "c"}) == "#x .b .c{color:red;font-family:'A B',serif}\n#x .c{x:y}"
    assert lean_rules(css, set()) == ""


def test_html_classes():
    assert html_classes('<p class="a  b"><i class=\'c\'></i><b class="">') == {"a", "b", "c"}


@pytest.mark.parametrize(
    "tbl",
    [
        GT(EXIBBLE),
        full_table(),
        GT(EXIBBLE).opt_stylize(style=3).opt_theme(mode="dark"),
        GT(EXIBBLE).tab_options(table_font_names=["Georgia", "serif"]),
    ],
)
def test_generated_css_is_only_plain_rules(tbl: GT):
    # (`lean_rules()` counts on GT's own CSS having no at-rules, comments or nesting)
    css = compile_scss(tbl, id="abc", compress=False, variables=False)
    assert _RULE.sub("", css).strip() == ""


def test_lean_css_is_for_the_tables_mode():
    def background(tbl: GT) -> str:
        css = style_block(tbl.as_raw_html(css="lean"))
        found = re.search(r"#abc \.gt_table\{[^}]*background-color:([^;}]+)", css)
        assert found is not None
        return found[1]

    assert background(GT(EXIBBLE, id="abc")) == "#FFFFFF"
    assert background(GT(EXIBBLE, id="abc").opt_theme(mode="dark")) != "#FFFFFF"


def test_lean_keeps_the_font_imports_and_added_css():
    tbl = (
        GT(EXIBBLE, id="abc")
        .opt_table_font(font=google_font("IBM Plex Sans"))
        .opt_css("#abc .unused { color: red; }")
    )
    with pytest.warns(UserWarning, match="fonts.googleapis.com"):
        css = style_block(tbl.as_raw_html(css="lean"))
    assert css.startswith("@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans")
    assert css.endswith("\n#abc .unused { color: red; }\n")
    assert "font-family:'IBM Plex Sans'," in css


def test_lean_warns_about_remote_images():
    tbl = GT(pl.DataFrame({"logo": ["a"]})).fmt_image(
        "logo", path="https://example.org", file_pattern="{}.png"
    )
    with pytest.warns(UserWarning, match=r"https://example.org/a.png\).*Content Security Policy"):
        tbl.as_raw_html(css="lean")


def test_lean_doesnt_warn_without_remote_resources():
    local = GT(pl.DataFrame({"m": ["1"]})).fmt_image("m", path=IMAGES, file_pattern="metro_{}.svg")
    font = GT(EXIBBLE).opt_table_font(font=google_font("Lato"))
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        full_table().as_raw_html(css="lean")
        local.as_raw_html(css="lean")
        # (Full CSS doesn't warn, as it's for pages of one's own)
        font.as_raw_html()


def test_lean_with_the_other_options():
    page = full_table().as_raw_html(css="lean", make_page=True)
    assert page.startswith("<!DOCTYPE html>") and "var(" not in style_block(page)

    important = style_block(full_table().as_raw_html(css="lean", all_important=True))
    assert "#abc .gt_title{color:#333333 !important;" in important

    # (A table on a page with shared CSS has lean CSS of its own)
    shared = GT(EXIBBLE, id="abc").opt_shared_css().as_raw_html(css="lean")
    assert "gt_shared" not in shared and "#abc .gt_table{" in style_block(shared)


def test_write_raw_html_lean(tmp_path: Path):
    path = tmp_path / "table.html"
    full_table().write_raw_html(path, css="lean")
    assert path.read_text() == full_table().as_raw_html(css="lean")


def test_css_is_checked():
    with pytest.raises(ValueError, match='`css=` must be "full" or "lean", not \'small\''):
        GT(EXIBBLE).as_raw_html(css="small")  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="can't be used with `inline_css=True`"):
        GT(EXIBBLE).as_raw_html(css="lean", inline_css=True)


def test_interactive_tables_have_all_their_css():
    tbl = GT(EXIBBLE, id="abc").opt_interactive()
    with pytest.warns(UserWarning, match='`css="lean"` is ignored'):
        lean = tbl.as_raw_html(css="lean")
    assert lean == tbl.as_raw_html()

    with pytest.raises(ValueError, match="A GTI table has all of its CSS"):
        GTI(EXIBBLE).as_raw_html(css="lean")
    assert GTI(EXIBBLE, id="abc").as_raw_html(css="full") == GTI(EXIBBLE, id="abc").as_raw_html()


# -----
# In a browser (these need Chrome)

# (Reports each violation of the page's CSP as a console error, which nokap reports)
_REPORT_VIOLATIONS = (
    '<script>document.addEventListener("securitypolicyviolation", (e) => '
    'console.error("CSP violation:", e.effectiveDirective, e.blockedURI));</script>'
)


def test_body_cells_only_look_through_their_own_styles(monkeypatch):
    """Rendering time shouldn't grow with the square of the number of columns."""
    n_reads = 0

    def count_reads(self, name):
        nonlocal n_reads
        n_reads += name == "colname"
        return object.__getattribute__(self, name)

    df = pl.DataFrame({f"c{i}": [1, 2] for i in range(30)})
    gt = GT(df).tab_style(style.fill("red"), loc.body()).tab_style(style.borders(), loc.body())
    monkeypatch.setattr(StyleInfo, "__getattribute__", count_reads)
    gt.as_raw_html(css="lean")

    # Each of the styles is read about once, not once for each column
    assert 0 < n_reads <= 4 * len(gt._styles)


def browser_page(fragment: str, csp: str | None = None) -> str:
    policy = (
        f'<meta http-equiv="Content-Security-Policy" content="{csp}">{_REPORT_VIOLATIONS}'
        if csp
        else ""
    )
    head = f'<meta charset="utf-8">{policy}'
    return f"<!DOCTYPE html>\n<html><head>{head}</head>\n<body>\n{fragment}\n</body></html>"


def browser_tables() -> dict[str, GT]:
    plots = pl.DataFrame({"x": ["a", "b"], "plot": ["1 2 3 2 5", "4 1 3"]})
    marks = pl.DataFrame({"i": ["star"], "f": ["FR"]})
    return {
        "full": full_table(),
        "stylized": GT(EXIBBLE.head(4)).opt_stylize(style=3).tab_header("Stylized"),
        "dark": GT(EXIBBLE.head(4)).tab_header("Dark").opt_theme(mode="dark"),
        "nanoplots": GT(plots).fmt_nanoplot("plot"),
        "icons_and_flags": GT(marks).fmt_icon("i").fmt_flag("f"),
        "images": GT(pl.DataFrame({"m": ["1", "2"]})).fmt_image(
            "m", path=IMAGES, file_pattern="metro_{}.svg"
        ),
    }


@pytest.mark.integration
@pytest.mark.parametrize("name", list(browser_tables()))
def test_lean_html_looks_the_same(name: str):
    import nokap

    tbl = browser_tables()[name]
    full, lean = (
        nokap.capture(html=browser_page(html), format="png", vheight=900)
        for html in (tbl.as_raw_html(), tbl.as_raw_html(css="lean"))
    )
    assert full.data == lean.data


@pytest.mark.integration
@pytest.mark.parametrize("name", list(browser_tables()))
@pytest.mark.parametrize("css", ["full", "lean"])
def test_html_under_a_strict_csp(name: str, css: str):
    import nokap

    html = browser_tables()[name].as_raw_html(css=css)  # type: ignore[arg-type]
    capture = nokap.capture(html=browser_page(html, STRICT_CSP), format="png")
    assert capture.diagnostics == ()


@pytest.mark.integration
def test_interactive_html_under_a_strict_csp():
    import nokap

    html = GTI(EXIBBLE).as_raw_html()
    capture = nokap.capture(html=browser_page(html, STRICT_CSP), format="png", delay=0.5)
    assert capture.diagnostics == ()


@pytest.mark.integration
def test_strict_csp_blocks_what_is_outside_the_html():
    import nokap

    tbl = GT(EXIBBLE.head(2)).opt_table_font(font=google_font("Lato"))
    with pytest.warns(UserWarning, match="Content Security Policy"):
        html = tbl.as_raw_html(css="lean")
    capture = nokap.capture(html=browser_page(html, STRICT_CSP), format="png")
    assert any("blocked: csp" in d.message for d in capture.diagnostics)
