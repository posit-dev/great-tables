import re

import pandas as pd
import pytest

from great_tables import GT, Theme, google_font, shared_css
from great_tables._scss import (
    SHARED_SCOPE,
    compile_scss,
    shared_declarations,
    shared_stylesheet,
    var_blocks,
)

from .test_theme_css import CONFIGS, DECLARATION, pick_scheme, resolve_vars, resolved_css


@pytest.fixture
def gt() -> GT:
    return GT(pd.DataFrame({"x": [1, 2]}), id="abc")


def shared_resolved_css(data: GT, dark: bool, theme: "Theme | None" = None) -> str:
    """The shared rules with the custom properties that the shared stylesheet (made with `theme`)
    and then the table's own CSS declare (the table's win, as its selector is the more specific
    one) filled in."""
    blocks = var_blocks(SHARED_SCOPE, *shared_declarations(theme))
    rules = shared_stylesheet(theme, compress=False).replace(blocks, "")
    own = compile_scss(data, id="abc", compress=False, shared=True)

    # (A table that declares its own scheme doesn't follow the page's, nor does one that takes a
    # scheme that the shared stylesheet declares)
    scheme = re.search(r"color-scheme: (light|dark|inherit);", own) or re.search(
        r"color-scheme: (light|dark);", blocks.split("@supports")[0]
    )
    scheme = None if scheme and scheme[1] == "inherit" else scheme
    dark = scheme[1] == "dark" if scheme else dark

    env = {name: pick_scheme(value, dark) for name, value in DECLARATION.findall(blocks + own)}
    return resolve_vars(rules, env).replace(SHARED_SCOPE, "#abc")


@pytest.mark.parametrize("dark", [False, True])
@pytest.mark.parametrize("mode", ["auto", "light", "dark"])
@pytest.mark.parametrize("config", CONFIGS)
def test_shared_css_resolves_to_the_tables_own_css(gt: GT, config: str, mode: str, dark: bool):
    data = CONFIGS[config](gt).opt_theme(mode=mode)
    assert shared_resolved_css(data, dark) == resolved_css(data, dark)


def test_plain_table_emits_no_css(gt: GT):
    html = gt.opt_shared_css().as_raw_html()
    assert "<style>" not in html
    assert '<div id="abc" class="gt_shared" style=' in html
    assert len(html) < len(gt.as_raw_html()) / 10


def test_unshared_table_is_unchanged(gt: GT):
    assert gt.opt_shared_css(False).as_raw_html() == gt.as_raw_html()
    assert "gt_shared" not in gt.as_raw_html()


def test_themed_table_emits_only_its_own_declarations(gt: GT):
    themed = gt.opt_theme(Theme(border="#CCCCCC", data_row_padding="2px")).opt_shared_css()
    css = compile_scss(themed, id="abc", shared=True)
    assert "#abc.gt_shared {" in css
    assert "--gt-color-border: #CCCCCC;" in css
    assert "--gt-data-row-padding: 2px;" in css
    assert ".gt_row" not in css
    assert "--_gt-background" not in css
    assert len(css) < 500


def test_fixed_modes_declare_their_scheme(gt: GT):
    light = compile_scss(gt.opt_theme(mode="light"), id="abc", shared=True)
    assert "color-scheme: light;" in light and "--_gt-" not in light

    dark = compile_scss(gt.opt_theme(mode="dark"), id="abc", shared=True)
    assert "color-scheme: dark;" in dark
    assert "var(--gt-color-background, #1E1E1E)" in dark


def test_additional_css_and_font_imports_stay_with_the_table(gt: GT):
    styled = (
        gt.opt_css(".zzz { color: red; }")
        .opt_table_font(font=google_font("Inter"))
        .opt_shared_css()
    )
    html = styled.as_raw_html()
    assert ".zzz { color: red; }" in html
    assert "@import url" in html and "Inter" in html
    assert "--gt-font-family: Inter" in html
    assert ".gt_row" not in html


def test_shared_css_text():
    css = str(shared_css())
    assert f"{SHARED_SCOPE} .gt_row" in css
    assert f"{SHARED_SCOPE} table" in css
    assert "var(--gt-color-background, #FFFFFF)" in css
    assert "light-dark(" in css
    assert "body.vscode-dark" in css
    assert "!important" not in css
    assert "<style>" not in css


def test_shared_css_displays_as_a_style_element(monkeypatch):
    monkeypatch.delenv("VSCODE_PID", raising=False)
    monkeypatch.delenv("POSITRON_VERSION", raising=False)
    sheet = shared_css()
    assert sheet._repr_html_() == f"<style>\n{sheet}\n</style>"
    assert sheet.__html__() == sheet._repr_html_()


def test_shared_css_important(monkeypatch):
    assert "padding-top: var(--gt-data-row-padding, 8px) !important;" in str(
        shared_css(all_important=True)
    )
    # (In VS Code, where a table's own CSS is marked important, so is the shared CSS it displays)
    monkeypatch.setenv("VSCODE_PID", "1")
    monkeypatch.delenv("POSITRON_VERSION", raising=False)
    assert "!important" in shared_css()._repr_html_()
    assert "!important" not in shared_css(all_important=False)._repr_html_()


def test_standalone_outputs_ignore_the_flag(gt: GT):
    shared = gt.opt_shared_css()
    assert shared.as_raw_html(make_page=True) == gt.as_raw_html(make_page=True)

    pytest.importorskip("css_inline")
    assert shared.as_raw_html(inline_css=True) == gt.as_raw_html(inline_css=True)


def test_screenshots_ignore_the_flag(gt: GT, monkeypatch, tmp_path):
    import nokap

    seen = {}

    def capture(html: str, **kwargs: object):
        seen.update(image_html=html)
        return nokap.Capture(data=b"", format="png", width=1, height=1, timing={})

    monkeypatch.setattr(nokap, "from_html", lambda html, **kwargs: seen.update(html=html))
    monkeypatch.setattr(nokap, "capture", capture)
    gt.opt_shared_css().gtsave(str(tmp_path / "table.png"))
    gt.opt_shared_css().as_image()
    for key in ["html", "image_html"]:
        assert "gt_shared" not in seen[key]
        assert "#abc .gt_row" in seen[key]


def test_interactive_table_shares_its_table_css(gt: GT):
    shared = gt.opt_interactive().opt_shared_css()
    html = shared.as_raw_html(runtime="none")
    assert 'class="gt_shared"' in html
    assert "#abc .gt_row" not in html

    page = shared.as_raw_html(make_page=True)
    assert "gt_shared" not in page
    assert "#abc .gt_row" in page


PAGE_THEMES = {
    "tokens": Theme(background="#FDF6E3", foreground="#073642", border="#CCCCCC", font="Inter"),
    "dark": Theme(
        border="#CC3333",
        table_body_hlines_color="#ABCDEF",
        dark=Theme(background="#101418", table_body_hlines_color="#3A4A5A"),
    ),
    "navy": Theme(background="#0B1E33"),
    # (A background for light mode only: tables with this theme stay light)
    "pinned": Theme(heading_background_color="#EEEEEE", data_row_padding="2px"),
}


@pytest.mark.parametrize("dark", [False, True])
@pytest.mark.parametrize("mode", ["auto", "light", "dark"])
@pytest.mark.parametrize("config", CONFIGS)
@pytest.mark.parametrize("page", PAGE_THEMES)
def test_themed_shared_css_resolves_to_the_tables_own_css(
    gt: GT, page: str, config: str, mode: str, dark: bool
):
    theme = PAGE_THEMES[page]
    data = CONFIGS[config](gt).opt_theme(mode=mode).opt_shared_css(theme=theme)
    # (The table as it is without sharing: with the page's theme, unless it has its own)
    alone = data._replace(_shared_css=False, _shared_theme=None)
    assert shared_resolved_css(data, dark, theme) == resolved_css(alone, dark)


def test_table_takes_the_pages_theme_and_emits_nothing(gt: GT):
    theme = PAGE_THEMES["dark"]
    shared = gt.opt_shared_css(theme=theme)
    assert shared._theme is theme
    assert "<style>" not in shared.as_raw_html()
    assert "--gt-color-border: #CC3333;" in str(shared_css(theme))
    assert "--gt-color-border: " not in str(shared_css())


def test_table_keeps_its_own_theme_on_a_themed_page(gt: GT):
    own = Theme(border="#00AA00")
    shared = gt.opt_theme(own).opt_shared_css(theme=PAGE_THEMES["dark"])
    assert shared._theme is own
    css = compile_scss(shared, id="abc", shared=True)
    assert "--gt-color-border: #00AA00;" in css
    # (What the page's theme sets and this table's doesn't is unset for it)
    assert "--gt-table-body-hlines-color: initial;" in css


def test_switching_table_on_a_page_that_stays_light_follows_hosts_itself(gt: GT):
    # (The page's shared CSS has no rules for a host's theme, as its own tables stay light)
    shared = gt.opt_theme(Theme(border="#00AA00")).opt_shared_css(theme=PAGE_THEMES["pinned"])
    css = compile_scss(shared, id="abc", shared=True)
    assert "color-scheme: inherit;" in css
    assert "body.vscode-dark #abc.gt_shared" in css
    assert "light-dark(" in css


def test_shared_css_rejects_what_is_not_a_theme():
    with pytest.raises(TypeError, match="Theme"):
        shared_css("dark")
    with pytest.raises(TypeError, match="Theme"):
        GT(pd.DataFrame({"x": [1]})).opt_shared_css(theme="dark")


def test_shared_css_is_a_string():
    import copy
    import pickle

    theme = PAGE_THEMES["dark"]
    css = shared_css(theme)
    assert isinstance(css, str)
    assert css == shared_stylesheet(theme)
    assert len(css) == len(shared_stylesheet(theme))
    assert css + "a" == "".join([css, "a"]) == f"{css}a" == shared_stylesheet(theme) + "a"
    assert repr(css) == f"SharedCSS(theme={theme!r}, all_important=None)"
    # (A copy, or a pickle, is made from the same arguments)
    for again in (copy.copy(css), copy.deepcopy(css), pickle.loads(pickle.dumps(css))):
        assert type(again) is type(css) and again == css
        assert again.theme == theme and again.all_important is None
        assert again._repr_html_() == css._repr_html_()


def test_added_css_outweighs_the_shared_rules(gt: GT):
    rule = "#abc .gt_title { color: red; }"
    shared = gt.opt_css(rule).opt_shared_css().as_raw_html()
    # (Nested in `:root` too, which adds a class's specificity: the browser tests check that it
    # wins over shared rules that come after it)
    assert f"\n{rule}\n:root {{\n{rule}\n}}\n" in shared
    assert ":root {" not in gt.opt_css(rule).as_raw_html()


def test_a_later_call_replaces_the_pages_theme(gt: GT):
    first, second = PAGE_THEMES["dark"], PAGE_THEMES["navy"]
    again = gt.opt_shared_css(theme=first).opt_shared_css(theme=second)
    assert again._theme is second and again._shared_theme is second
    assert again.as_raw_html() == gt.opt_shared_css(theme=second).as_raw_html()

    without = gt.opt_shared_css(theme=first).opt_shared_css()
    assert without._theme is None and without._shared_theme is None

    # (`False` gives the table all of its CSS again, without the page's theme)
    off = gt.opt_shared_css(theme=first).opt_shared_css(False)
    assert off._theme is None and off._shared_theme is None
    assert off.as_raw_html() == gt.as_raw_html()


def test_a_later_call_keeps_the_tables_own_theme(gt: GT):
    own = Theme(border="#00AA00")
    for data in (
        gt.opt_theme(own).opt_shared_css(theme=PAGE_THEMES["dark"]),
        gt.opt_shared_css(theme=PAGE_THEMES["dark"]).opt_theme(own),
    ):
        assert data.opt_shared_css(theme=PAGE_THEMES["navy"])._theme is own
        assert data.opt_shared_css(False)._theme is own
        assert data.opt_shared_css(False).as_raw_html() == gt.opt_theme(own).as_raw_html()


@pytest.mark.parametrize("value", ["yes", 1, None])
def test_shared_css_must_be_a_bool(gt: GT, value: object):
    with pytest.raises(TypeError, match="`shared_css=` must be `True` or `False`"):
        gt.opt_shared_css(value)  # type: ignore[arg-type]


def test_show_in_a_notebook_ignores_the_flag(gt: GT):
    from unittest.mock import MagicMock, patch

    # (Shown in an iframe, where the notebook's shared CSS doesn't reach)
    with patch("IPython.core.display.display_html") as display:
        gt.opt_shared_css().show(target="notebook")
    assert display.call_args.args[0] == gt._repr_html_()
    assert display.call_args.kwargs["metadata"] == {"text/html": {"isolated": True}}

    marimo = MagicMock()
    marimo.running_in_notebook.return_value = True
    with patch.dict("sys.modules", {"marimo": marimo}):
        gt.opt_shared_css().show(target="notebook")
    shown = marimo.output.append.call_args.args[0]
    assert shown._repr_html_() == gt._repr_html_()


@pytest.mark.parametrize("frame", ["pandas", "polars"])
def test_row_details_tables_have_all_their_css(frame: str):
    from great_tables import GTI
    from great_tables._gti import render_gti_html

    inner = GT(pd.DataFrame({"a": [1]}), id="inner").tab_header(title="Inner")
    data = pd.DataFrame({"x": [1, 2]})
    if frame == "polars":
        import polars as pl

        data = pl.from_pandas(data)

    def details(shared: GT) -> str:
        html = render_gti_html(GTI(data).i_row_details(lambda row: shared), runtime="none")
        return re.findall(r'<template data-gti-details="0">(.*?)</template>', html, re.DOTALL)[0]

    # (The details are in a shadow root, where the page's shared CSS doesn't reach)
    found = details(inner.opt_shared_css())
    assert "gt_shared" not in found
    assert "#inner .gt_table" in found
    assert found == details(inner)


def test_panel_pane_has_all_of_the_tables_css(gt: GT):
    pytest.importorskip("panel")
    from great_tables import GTI
    from great_tables.panel import GTIPane

    # (The pane is in a shadow root, where the page's shared CSS doesn't reach)
    for table in (GTI(pd.DataFrame({"x": [1, 2]}), id="abc"), gt.opt_interactive()):
        pane = GTIPane(table.opt_shared_css())
        assert "gt_shared" not in pane._html
        assert "#abc .gt_row" in pane._html
        assert pane._html == GTIPane(table)._html
        assert pane._table._shared_css is False


def test_shared_css_styles_links(gt: GT):
    css = str(shared_css(all_important=True))
    rule = re.search(rf"{re.escape(SHARED_SCOPE)} \.gt_table a \{{(.*?)\}}", css)[1]
    assert "color: inherit;" in rule and "!important" not in rule
    assert ".gt_table a" not in gt.opt_shared_css().as_raw_html()
