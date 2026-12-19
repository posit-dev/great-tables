"""Make the animated SVGs at the top of the README: the logo, and the parts of a table.

    python scripts/make_readme_svgs.py

Writes, each in a light and a dark version (`*.dark.svg`):

    assets/readme_logo.svg    the wordmark, set letter by letter between two table rules, with a
                              band of light that passes over it every few seconds
    assets/readme_parts.svg   the parts of a table, built up one at a time, each with the method
                              (or argument) that makes it

They're animated with CSS, which GitHub (and browsers generally) runs in an SVG shown through an
`<img>` tag. Readers who've asked for less motion get the finished image with no animation. The
wordmark's letter shapes are read from `assets/GT_logo.svg`.
"""

from __future__ import annotations

import itertools
import re
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

MAGENTA = "#F900C3"
SANS = (
    "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"
)
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"

REDUCED_MOTION = """
  @media (prefers-reduced-motion: reduce) {
    * { animation: none !important; }
  }"""


@dataclass
class Mode:
    name: str
    rule: str
    label: str
    pill_fill: str
    pill_stroke: str
    pill_text: str
    letter_stroke: str | None


LIGHT = Mode(
    name="light",
    rule="#B9C1CB",
    label="#3D4652",
    pill_fill="#FFF0FB",
    pill_stroke="#F7B5E8",
    pill_text="#A1007E",
    letter_stroke=None,
)
DARK = Mode(
    name="dark",
    rule="#4A535E",
    label="#D1D7E0",
    pill_fill="#2A1326",
    pill_stroke="#7A2B68",
    pill_text="#FF8AE2",
    # As in GT_logo.dark.svg: a white edge keeps the letters crisp on a dark page
    letter_stroke="#FFFFFF",
)


# --- the logo ---------------------------------------------------------------------------------


def logo_letters() -> list[tuple[str, str]]:
    """The wordmark's letters, in order, as (element, geometry attribute) pairs."""
    svg = (ASSETS / "GT_logo.svg").read_text()
    shapes = re.findall(r'<(polygon|path)[^>]*?\b(points|d)="([^"]+)"', svg)
    return [(tag, f'{attr}="{geom}"') for tag, attr, geom in shapes]


def logo_svg(mode: Mode) -> str:
    letters = logo_letters()
    # The letters' own coordinates run from about (0, 0) to (413, 116)
    ox, oy = 34, 42
    width, height = 480, 200
    rule_top, rule_bottom = 18, 180

    stroke = (
        f' stroke="{mode.letter_stroke}" stroke-width="5" stroke-linejoin="round"'
        ' paint-order="stroke"'
        if mode.letter_stroke
        else ""
    )

    drop = []
    lift = []
    # The light band takes `SWEEP` seconds to cross, once every `CYCLE` seconds, starting at
    # `FIRST`; each letter lifts a little as it passes
    first, cycle, sweep = 2.4, 9.0, 1.3
    for i, (tag, geom) in enumerate(letters):
        x = _first_x(geom)
        delay = 0.35 + i * 0.075
        lift_at = (sweep * x / 413) / cycle * 100
        drop.append(
            f"  .d{i} {{ animation: drop .75s cubic-bezier(.2,.9,.25,1.25) {delay:.3f}s both; }}"
        )
        lift.append(
            f"  @keyframes lift{i} {{ 0%, {lift_at:.2f}% {{ transform: none; }}"
            f" {lift_at + 3:.2f}% {{ transform: translateY(-3.5px); }}"
            f" {lift_at + 9:.2f}%, 100% {{ transform: none; }} }}\n"
            f"  .l{i} {{ animation: lift{i} {cycle}s ease-in-out {first}s infinite; }}"
        )

    style = f"""
  @keyframes drop {{
    0% {{ opacity: 0; transform: translateY(-46px); }}
    55% {{ opacity: 1; }}
    100% {{ opacity: 1; transform: none; }}
  }}
  @keyframes rule {{
    0% {{ transform: scaleX(0); }}
    100% {{ transform: scaleX(1); }}
  }}
  @keyframes sweep {{
    0% {{ transform: translateX(0); }}
    {sweep / cycle * 100:.2f}%, 100% {{ transform: translateX(640px); }}
  }}
  .rule {{ transform-box: fill-box; transform-origin: center;
    animation: rule .9s cubic-bezier(.65,0,.35,1) both; }}
  .rule.bottom {{ animation-delay: .12s; }}
  .sheen {{ animation: sweep {cycle}s cubic-bezier(.45,0,.55,1) {first}s infinite; }}
{chr(10).join(drop)}
{chr(10).join(lift)}
{REDUCED_MOTION}
"""

    shapes = "\n".join(
        f'      <g class="d{i}"><{tag} class="l{i}" {geom}/></g>'
        for i, (tag, geom) in enumerate(letters)
    )
    clip = "\n".join(f"      <{tag} {geom}/>" for tag, geom in letters)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="Great Tables">
  <title>Great Tables</title>
  <style>{style}</style>
  <defs>
    <linearGradient id="band" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#FFFFFF" stop-opacity="0"/>
      <stop offset=".5" stop-color="#FFFFFF" stop-opacity=".75"/>
      <stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="letters">
{clip}
    </clipPath>
  </defs>
  <rect class="rule" x="8" y="{rule_top}" width="{width - 16}" height="3" rx="1.5" fill="{mode.rule}"/>
  <rect class="rule bottom" x="8" y="{rule_bottom}" width="{width - 16}" height="3" rx="1.5" fill="{mode.rule}"/>
  <g transform="translate({ox} {oy})">
    <g fill="{MAGENTA}" fill-rule="nonzero"{stroke}>
{shapes}
    </g>
    <g clip-path="url(#letters)">
      <rect class="sheen" x="-200" y="-10" width="110" height="140" fill="url(#band)" transform-origin="0 0"/>
    </g>
  </g>
</svg>
"""


def _first_x(geom: str) -> float:
    return min(float(n) for n in re.findall(r"-?\d+\.?\d*", geom)[::2])


# --- the parts of a table ---------------------------------------------------------------------

# The cycle: each part comes in at its time (in seconds), they're all held, then they fade out
CYCLE = 15.0
FADE_OUT = 13.4

W, H = 920, 500
TX0, TX1 = 190, 730  # the table
SX1 = 390  # the stub's right edge
COLS = [402, 507, 612, 718]  # the column edges, inside the column-label and body bands
LEFT_CX, RIGHT_CX = 94, 826

# Bands: (y0, y1)
HEADER = (12, 118)
COLHEAD = (118, 238)
BODY = (238, 386)
FOOTER = (386, 488)

BAND_COLORS = {
    "header": "#EFCB5A",
    "stubhead": "#B8DC2E",
    "colhead": "#FDD9C4",
    "stub": "#DDF0A6",
    "body": "#C8E5FA",
    "footer": "#E6E6E6",
}
BOX = {
    "title": "#E3B6EC",
    "subtitle": "#B1B7EE",
    "stubhead": "#F7E93C",
    "collabel": "#8FE6D7",
    "stublabel": "#FFFFCE",
    "cell": "#E4F2FC",
    "footnotes": "#DCEBCC",
    "source": "#F5E3A9",
}
INK = "#33363B"


@dataclass
class Part:
    key: str
    at: float  # when it comes in, in seconds
    dx: float  # where it comes in from, as an offset
    dy: float
    body: str  # its SVG


def _box(x0, y0, x1, y1, fill, text="", size=13, weight=600, rx=3, stroke="#00000022"):
    out = f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" rx="{rx}" fill="{fill}" stroke="{stroke}"/>'
    if text:
        lines = text.split("\n")
        cy = (y0 + y1) / 2 - (len(lines) - 1) * size * 0.6
        for j, line in enumerate(lines):
            out += (
                f'<text x="{(x0 + x1) / 2}" y="{cy + j * size * 1.2:.1f}" dominant-baseline="central"'
                f' text-anchor="middle" font-size="{size}" font-weight="{weight}" fill="{INK}"'
                f' letter-spacing=".4">{line}</text>'
            )
    return out


def _band(x0, y0, x1, y1, fill):
    return f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="{fill}"/>'


def parts() -> list[Part]:
    c = COLS
    rows = [(250, 282), (282, 314), (314, 346), (346, 378)]
    group, row1, row2, summary = rows

    body_cells = ""
    for r, label in [(row1, "Cell"), (row2, "Cell"), (summary, "Summary Cell")]:
        for x0, x1 in itertools.pairwise(c):
            size = 12 if label == "Cell" else 11.5
            body_cells += _box(x0, r[0], x1, r[1], BOX["cell"], label, size=size, weight=500, rx=0)
    # The row group's row runs across the body, hatched
    hatch = f'<rect x="{c[0]}" y="{group[0]}" width="{c[-1] - c[0]}" height="{group[1] - group[0]}" fill="url(#hatch)" stroke="#00000022"/>'

    return [
        Part(
            "body",
            0.4,
            0,
            18,
            _band(SX1, BODY[0], TX1, BODY[1], BAND_COLORS["body"]) + body_cells + hatch,
        ),
        Part(
            "collabels",
            1.5,
            0,
            -18,
            _band(SX1, COLHEAD[0], TX1, COLHEAD[1], BAND_COLORS["colhead"])
            + _box(c[0], 176, c[1], 226, BOX["collabel"], "COLUMN\nLABEL", rx=0)
            + _box(c[1], 176, c[2], 226, BOX["collabel"], "COLUMN\nLABEL", rx=0)
            + _box(c[2], 130, c[3], 226, BOX["collabel"], "COLUMN\nLABEL", rx=0),
        ),
        Part(
            "spanner",
            2.5,
            0,
            -14,
            _box(c[0], 130, c[2], 176, BOX["collabel"], "SPANNER LABEL", rx=0),
        ),
        Part(
            "stub",
            3.5,
            -18,
            0,
            _band(TX0, BODY[0], SX1, BODY[1], BAND_COLORS["stub"])
            + _box(202, row1[0], 378, row1[1], BOX["stublabel"], "ROW LABEL", rx=0)
            + _box(202, row2[0], 378, row2[1], BOX["stublabel"], "ROW LABEL", rx=0),
        ),
        Part(
            "group",
            4.4,
            -18,
            0,
            _box(202, group[0], 378, group[1], BOX["stublabel"], "ROW GROUP LABEL", rx=0),
        ),
        Part(
            "summary",
            5.3,
            -18,
            0,
            _box(202, summary[0], 378, summary[1], BOX["stublabel"], "SUMMARY LABEL", rx=0),
        ),
        Part(
            "stubhead",
            6.2,
            -14,
            -14,
            _band(TX0, COLHEAD[0], SX1, COLHEAD[1], BAND_COLORS["stubhead"])
            + _box(202, 160, 378, 196, BOX["stubhead"], "STUBHEAD LABEL"),
        ),
        Part(
            "title",
            7.2,
            0,
            -18,
            _band(TX0, HEADER[0], TX1, HEADER[1], BAND_COLORS["header"])
            + _box(202, 24, 718, 60, BOX["title"], "TITLE", size=14),
        ),
        Part(
            "subtitle", 7.9, 0, -12, _box(202, 70, 718, 106, BOX["subtitle"], "SUBTITLE", size=14)
        ),
        Part(
            "footnotes",
            8.9,
            0,
            18,
            _band(TX0, FOOTER[0], TX1, FOOTER[1], BAND_COLORS["footer"])
            + _box(202, 398, 718, 432, BOX["footnotes"], "FOOTNOTES"),
        ),
        Part("source", 9.6, 0, 12, _box(202, 442, 718, 476, BOX["source"], "SOURCE NOTES")),
    ]


# The labels at the sides: (text, center y, side, [(method, part key)], part key)
SIDE_LABELS = [
    ("TABLE\nHEADER", 65, "left", [("tab_header()", "title")], "title"),
    ("STUB\nHEAD", 178, "left", [("tab_stubhead()", "stubhead")], "stubhead"),
    (
        "STUB",
        312,
        "left",
        [("rowname_col=", "stub"), ("groupname_col=", "group"), ("summary_rows()", "summary")],
        "stub",
    ),
    (
        "COLUMN\nLABELS",
        178,
        "right",
        [("cols_label()", "collabels"), ("tab_spanner()", "spanner")],
        "collabels",
    ),
    ("TABLE\nBODY", 312, "right", [("GT(data)", "body"), ("fmt_*()", "body")], "body"),
    (
        "TABLE\nFOOTER",
        437,
        "right",
        [("tab_footnote()", "footnotes"), ("tab_source_note()", "source")],
        "footnotes",
    ),
]


def parts_svg(mode: Mode) -> str:
    items = parts()
    at = {p.key: p.at for p in items}
    pct = lambda t: f"{t / CYCLE * 100:.2f}%"
    fade = pct(FADE_OUT)
    gone = pct(FADE_OUT + 0.7)

    css = []
    svg_parts = []
    for i, p in enumerate(items):
        css.append(
            f"  @keyframes p{i} {{ 0%, {pct(p.at)} {{ opacity: 0; transform: translate({p.dx}px, {p.dy}px); }}"
            f" {pct(p.at + 0.55)}, {fade} {{ opacity: 1; transform: none; }}"
            f" {gone}, 100% {{ opacity: 0; transform: none; }} }}\n"
            f"  .p{i} {{ animation: p{i} {CYCLE}s cubic-bezier(.2,.8,.3,1) infinite; }}"
        )
        # A flash of the brand color around each part as it lands
        css.append(
            f"  @keyframes f{i} {{ 0%, {pct(p.at + 0.25)} {{ opacity: 0; }} {pct(p.at + 0.55)} {{ opacity: 1; }}"
            f" {pct(p.at + 1.4)}, 100% {{ opacity: 0; }} }}\n"
            f"  .f{i} {{ animation: f{i} {CYCLE}s ease-out infinite; }}"
        )
        x0, y0, x1, y1 = _extent(p.body)
        # Each part is clipped to the table's rounded outline (the flash isn't)
        svg_parts.append(
            f'  <g clip-path="url(#table)"><g class="p{i}">{p.body}</g></g>\n'
            f'  <rect class="f{i}" x="{x0 - 2}" y="{y0 - 2}" width="{x1 - x0 + 4}" height="{y1 - y0 + 4}"'
            f' rx="4" fill="none" stroke="{MAGENTA}" stroke-width="2.5" opacity="0"/>'
        )

    labels = []
    n = len(items)
    for j, (text, cy, side, methods, key) in enumerate(SIDE_LABELS):
        cx = LEFT_CX if side == "left" else RIGHT_CX
        lines = text.split("\n")
        y = cy - (len(lines) - 1) * 9 - len(methods) * 11
        k = n + j
        css.append(_fade_in(f"s{k}", at[key], pct, fade, gone))
        tspans = "".join(
            f'<tspan x="{cx}" dy="{0 if m == 0 else 19}">{line}</tspan>'
            for m, line in enumerate(lines)
        )
        labels.append(
            f'  <text class="s{k}" x="{cx}" y="{y}" text-anchor="middle" font-size="16"'
            f' font-weight="700" letter-spacing=".6" fill="{mode.label}">{tspans}</text>'
        )
        py = y + (len(lines) - 1) * 19 + 14
        for m, (method, mkey) in enumerate(methods):
            k2 = f"m{j}_{m}"
            css.append(_fade_in(k2, at[mkey] + 0.2, pct, fade, gone))
            w = len(method) * 7.3 + 16
            labels.append(
                f'  <g class="{k2}"><rect x="{cx - w / 2:.1f}" y="{py + m * 25}" width="{w:.1f}" height="20"'
                f' rx="5" fill="{mode.pill_fill}" stroke="{mode.pill_stroke}"/>'
                f'<text x="{cx}" y="{py + m * 25 + 10.5}" dominant-baseline="central" text-anchor="middle"'
                f' font-family="{MONO}" font-size="12" fill="{mode.pill_text}">{method}</text></g>'
            )

    style = "\n".join(css) + "\n" + REDUCED_MOTION + "\n"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="The parts of a table: a header with a title and subtitle; a stubhead, column labels, and spanner labels; a stub of row labels, row group labels, and summary labels beside the body cells; and a footer of footnotes and source notes. Each part is shown with the Great Tables method that adds it.">
  <title>The Parts of a Table</title>
  <style>
{style}  </style>
  <defs>
    <clipPath id="table">
      <rect x="{TX0}" y="{HEADER[0]}" width="{TX1 - TX0}" height="{FOOTER[1] - HEADER[0]}" rx="10"/>
    </clipPath>
    <pattern id="hatch" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
      <rect width="7" height="7" fill="{BOX["cell"]}"/>
      <line x1="0" y1="0" x2="0" y2="7" stroke="#8FB8D6" stroke-width="2"/>
    </pattern>
  </defs>
  <g font-family="{SANS}">
{chr(10).join(svg_parts)}
{chr(10).join(labels)}
  </g>
</svg>
"""


def _fade_in(cls, t, pct, fade, gone):
    return (
        f"  @keyframes {cls} {{ 0%, {pct(t)} {{ opacity: 0; transform: translateY(4px); }}"
        f" {pct(t + 0.5)}, {fade} {{ opacity: 1; transform: none; }} {gone}, 100% {{ opacity: 0; }} }}\n"
        f"  .{cls} {{ animation: {cls} {CYCLE}s ease-out infinite; }}"
    )


def _extent(body: str) -> tuple[float, float, float, float]:
    """The bounding box of a part's rectangles."""
    xs, ys = [], []
    for x, y, w, h in re.findall(
        r'<rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)"', body
    ):
        xs += [float(x), float(x) + float(w)]
        ys += [float(y), float(y) + float(h)]
    return min(xs), min(ys), max(xs), max(ys)


def main() -> None:
    for mode in (LIGHT, DARK):
        suffix = "" if mode is LIGHT else ".dark"
        for name, make in (("readme_logo", logo_svg), ("readme_parts", parts_svg)):
            out = ASSETS / f"{name}{suffix}.svg"
            out.write_text(make(mode))
            print(f"Wrote {out.relative_to(ROOT)} ({out.stat().st_size / 1024:.1f} kB)")


if __name__ == "__main__":
    main()
