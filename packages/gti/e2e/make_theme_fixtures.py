"""Write the table fragments the theme tests (theme.spec.ts) render (into e2e/.fixtures/theme/).

Each table is written as `<table>.<variant>.html`. The variants are the table as `as_raw_html()`
gives it (`auto`), with its mode fixed (`light`, `dark`), and as literal CSS, without variables
(`light-literal`, `dark-literal`), which the variable CSS must render the same as. The `auto`,
`light` and `dark` variants are also written as tables that leave the shared CSS to the page
(`auto-shared`, ...), and that CSS as `shared.css`; and, for a page whose shared CSS has a theme
(`shared-themed.css`), as the table is with that theme (`auto-themed`) and as it leaves the theme
to the page too (`auto-themed-shared`). A table with CSS added by `opt_css()` (`custom`), and an
interactive table with a table in a row's details (`gti`), are written as `auto` and `auto-shared`
only, and a table with links (`links`) as `auto`, `auto-shared` and `light-literal`. Run by e2e/global-setup.ts; needs great_tables importable (e.g. `pip install -e .` at the
repo root).
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from great_tables import GT, GTI, Theme, exibble, loc, md, shared_css, style

OUT = Path(__file__).parent / ".fixtures" / "theme"


def base(name: str) -> GT:
    return (
        GT(exibble, rowname_col="row", groupname_col="group", id=f"t-{name}")
        .tab_header(title="exibble", subtitle="A small table")
        .tab_spanner(label="Numbers", columns=["num", "currency"])
        .fmt_number(columns="num", decimals=2)
        .fmt_currency(columns="currency")
        .tab_source_note("Source: great_tables.exibble")
        .opt_row_striping()
    )


def cells() -> GT:
    """A table with colors written on its cells, which are literal and were chosen for a light table."""
    by_row = [
        style.fill(color="lightcyan"),
        style.fill(color="navy"),
        style.text(color="navy"),
        style.text(color="black"),
        style.text(color="#CC0000"),
    ]
    gt = base("cells")
    for i, cell_style in enumerate(by_row):
        gt = gt.tab_style(style=cell_style, locations=loc.body(columns="char", rows=[i]))
    # (A black border, as `style.borders()` draws by default: blended in dark)
    gt = gt.tab_style(
        style=style.borders(sides="bottom", weight="2px"),
        locations=loc.body(columns="char", rows=[5]),
    )
    # (A light palette: the default one has mid-gray fills, where its own text choice is under 4.5:1)
    gt = gt.data_color(
        columns="currency", palette=["lightyellow", "lightgreen"], na_color="lightgray"
    )
    # (Fills with no contrast text: the inherited text in light, the dark text on them in dark)
    return gt.data_color(
        columns="num", palette=["white", "lightyellow"], na_color="white", autocolor_text=False
    )


# (The theme of a page's shared CSS: its tables have it, unless they have their own)
PAGE_THEME = Theme(
    background="#FDF6E3",
    foreground="#073642",
    border="#B58900",
    data_row_padding="4px",
    dark=Theme(background="#002B36", foreground="#EEE8D5", border="#586E75"),
)


def tables() -> dict[str, GT]:
    return {
        "plain": base("plain"),
        "stylized": base("stylized").opt_stylize(style=6, color="blue"),
        "themed": base("themed").opt_theme(
            Theme(
                border="#CC3333",
                data_row_padding="2px",
                dark=Theme(background="#101418", table_body_hlines_color="#3A4A5A"),
            )
        ),
        "padded": base("padded").tab_options(data_row_padding="6px"),
        # (A dark background with no foreground: the text is chosen for contrast with it)
        "navy": base("navy").opt_theme(Theme(background="#0B1E33")),
        "cells": cells(),
    }


def custom() -> GT:
    """A table with CSS added by `opt_css()`, whose rules are as specific as the shared ones."""
    return base("custom").opt_css(
        "#t-custom .gt_title { color: #CC0000; } #t-custom .gt_row { padding: 2px 12px; }"
    )


def links() -> GT:
    """A table with links from `fmt_url()` and `fmt_email()` (with a color of their own, or as a
    button, in the second row), from `fmt_markdown()` (in bold in the second row), and in its title
    and source note."""
    data = pd.DataFrame(
        {
            "url": ["https://posit.co"] * 2,
            "email": ["info@posit.co"] * 2,
            "markdown": ["[Posit](https://posit.co)", "**[Posit](https://posit.co)**"],
        }
    )
    return (
        GT(data, id="t-links")
        .tab_header(title=md("Links to [Posit](https://posit.co)"))
        .fmt_url("url", rows=[0])
        .fmt_url("url", rows=[1], color="#CC0000")
        .fmt_email("email", rows=[0])
        .fmt_email("email", rows=[1], as_button=True)
        .fmt_markdown("markdown")
        .tab_source_note(md("Source: [Posit](https://posit.co)"))
    )


def interactive(shared: bool) -> GTI:
    """An interactive table with a table in its first row's details, both made for the shared CSS
    (`shared`) or not."""
    inner = GT(exibble[["num", "char"]].head(2), id="t-inner").tab_header(title="Details")
    inner = inner.opt_row_striping().opt_shared_css(shared)
    gti = (
        GTI(exibble[["num", "char", "fctr", "row"]], rowname_col="row", id="t-gti")
        .tab_header(title="Interactive")
        .i_pagination(page_size=4, page_sizes=None)
        .i_row_details(lambda row: inner if row["row"] == "row_1" else None)
    )
    return gti.opt_shared_css(shared)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, gt in tables().items():
        variants = {"auto": gt.as_raw_html(), "auto-shared": gt.opt_shared_css().as_raw_html()}
        on_page = gt.opt_shared_css(theme=PAGE_THEME)
        # (The table with the page's theme, unless it has its own)
        alone = gt if gt._theme is not None else gt.opt_theme(PAGE_THEME)
        variants["auto-themed"] = alone.as_raw_html()
        variants["auto-themed-shared"] = on_page.as_raw_html()
        for mode in ("light", "dark"):
            themed = gt.opt_theme(mode=mode)
            variants[mode] = themed.as_raw_html()
            variants[f"{mode}-shared"] = themed.opt_shared_css().as_raw_html()
            variants[f"{mode}-literal"] = themed._build_data("html")._render_as_html(
                variables=False
            )
        for variant, html in variants.items():
            (OUT / f"{name}.{variant}.html").write_text(html, encoding="utf-8")
    (OUT / "custom.auto.html").write_text(custom().as_raw_html(), encoding="utf-8")
    (OUT / "custom.auto-shared.html").write_text(
        custom().opt_shared_css().as_raw_html(), encoding="utf-8"
    )
    (OUT / "links.auto.html").write_text(links().as_raw_html(), encoding="utf-8")
    (OUT / "links.auto-shared.html").write_text(
        links().opt_shared_css().as_raw_html(), encoding="utf-8"
    )
    (OUT / "links.light-literal.html").write_text(
        links()._build_data("html")._render_as_html(variables=False), encoding="utf-8"
    )
    (OUT / "gti.auto.html").write_text(interactive(False).as_raw_html(), encoding="utf-8")
    (OUT / "gti.auto-shared.html").write_text(interactive(True).as_raw_html(), encoding="utf-8")
    (OUT / "shared.css").write_text(shared_css(), encoding="utf-8")
    (OUT / "shared-themed.css").write_text(shared_css(PAGE_THEME), encoding="utf-8")


if __name__ == "__main__":
    main()
