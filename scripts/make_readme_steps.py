"""Make the README's step-by-step animations: code on the left, the table it makes on the right.

    python scripts/make_readme_steps.py                 # write all of them
    python scripts/make_readme_steps.py structure       # or only some
    python scripts/make_readme_steps.py --frames DIR    # also keep each frame as a PNG in DIR

Writes, each in a light and a dark version (`*.dark.webp`):

    assets/readme_structure.webp    a table built up part by part (gtcars, with Polars)
    assets/readme_formatting.webp   raw values formatted, then shown in other locales (exibble,
                                    with Pandas)
    assets/readme_styling.webp      a plain table styled to draw the eye (sp500, with Polars)

Each step's code is run as it's shown (the code of a step is the whole program so far, apart
from a hidden prelude that makes the data), and the lines it added are marked. A step can also
outline the parts of the table that it added; that frame is shown first, then the same table
without the outline. The dark version is the same code on a dark page: a table's color mode is
"auto" by default, so it turns dark there. Frames are rendered with headless Chrome through
`nokap` (as `GT.gtsave()` does) and put together with Pillow into a lossless WebP.
"""

from __future__ import annotations

import argparse
import ast
import difflib
import html as html_lib
import json
import re
import tempfile
import textwrap
from dataclasses import dataclass, field
from pathlib import Path

import nokap
from PIL import Image
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import PythonLexer

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

FRAME_W, FRAME_H = 1000, 640
ZOOM = 2

# How long a step is shown with its new parts outlined, then without; the last step is held
FLASH_MS, STEP_MS, LAST_MS = 1300, 1500, 4500


@dataclass
class Step:
    title: str
    code: str
    # CSS selectors for the parts of the table that this step adds: each is outlined with one
    # box around all it matches, or ("each:" first) a box around each element it matches
    parts: list[str] = field(default_factory=list)


@dataclass
class Story:
    name: str
    label: str
    prelude: str
    steps: list[Step]


def chain(*lines: str) -> str:
    """A method chain in parentheses, from the lines inside it."""
    body = "\n".join(textwrap.indent(textwrap.dedent(x).strip("\n"), "    ") for x in lines)
    return f"(\n{body}\n)"


def _col(c: int) -> str:
    """The cells of a body column (from 1, the stub's included)."""
    return f".gt_table_body tr > :nth-child({c})"


# --- structure --------------------------------------------------------------------------------

STRUCTURE_PRELUDE = """
import polars as pl
from great_tables import GT, data, loc

cars = (
    data.pl.gtcars.filter(pl.col("mfr").is_in(["Ferrari", "Lamborghini"]))
    .sort("hp", descending=True)
    .group_by("mfr", maintain_order=True)
    .head(3)
    .select("mfr", "model", "hp", "trq", "mpg_c", "mpg_h", "msrp")
    .with_columns(pl.col("hp", "trq", "mpg_c", "mpg_h", "msrp").cast(pl.Int64))
)
"""

_S_GT = 'GT(cars, rowname_col="model", groupname_col="mfr")'
_S_HEADER = """
    .tab_header(
        title="Italian Supercars",
        subtitle="Each maker's three most powerful cars",
    )"""
_S_SPANNERS = """
    .tab_spanner("Performance", columns=["hp", "trq"])
    .tab_spanner("MPG", columns=["mpg_c", "mpg_h"])"""
_S_LABELS = """
    .tab_stubhead(label="Car")
    .cols_label(
        hp="Power ({{hp}})",
        trq="Torque ({{lb ft}})",
        mpg_c="City",
        mpg_h="Highway",
        msrp="Price",
    )"""
_S_NOTES = """
    .tab_footnote(
        footnote="Miles per US gallon.",
        locations=loc.spanner_labels(ids="MPG"),
    )
    .tab_source_note("Source: the gtcars dataset.")"""
_S_FMT = """
    .fmt_currency(columns="msrp", decimals=0)"""

_S_ALL = (_S_GT, _S_HEADER, _S_SPANNERS, _S_LABELS, _S_NOTES)

STRUCTURE = Story(
    name="structure",
    label="Structure",
    prelude=STRUCTURE_PRELUDE,
    steps=[
        Step("Start with a DataFrame", "GT(cars)"),
        Step(
            "Name the rows, and group them",
            chain(_S_GT),
            ["each:.gt_stub", "each:.gt_group_heading"],
        ),
        Step("Say what the table is about", chain(*_S_ALL[:2]), [".gt_heading"]),
        Step(
            "Gather related columns under spanners",
            chain(*_S_ALL[:3]),
            ["each:.gt_column_spanner"],
        ),
        Step(
            "Label the columns, with their units",
            chain(*_S_ALL[:4]),
            ["each:.gt_col_heading"],
        ),
        Step(
            "Note what needs explaining, and where it's from",
            chain(*_S_ALL),
            [".gt_footnotes, .gt_sourcenotes", '[id="MPG"] .gt_column_spanner'],
        ),
        Step("Then format the values", chain(*_S_ALL, _S_FMT), [_col(6)]),
    ],
)


# --- formatting -------------------------------------------------------------------------------

FORMATTING_PRELUDE = ""

_F_DATA = """from great_tables import GT, exibble

df = exibble[["char", "num", "currency", "date"]]
"""

_F_NUM = '.fmt_number(columns="num", n_sigfig=3)'
_F_CUR = '.fmt_currency(columns="currency", currency="EUR")'
_F_DATE = '.fmt_date(columns="date", date_style="yMMMEd")'
_F_MISS = '.sub_missing(missing_text="–")'
_F_ALL = (_F_NUM, _F_CUR, _F_DATE, _F_MISS)


def _formatting(locale: str | None, *lines: str) -> str:
    gt = f'GT(df, locale="{locale}")' if locale else "GT(df)"
    return _F_DATA + "\n" + (chain(gt, *lines) if lines else gt)


# exibble's missing values: (row, column) from 1
_MISSING = [(5, 1), (6, 2), (7, 3), (7, 4)]

# The columns that a locale changes
_LOCALIZED = ".gt_table_body tr > :not(:first-child)"

FORMATTING = Story(
    name="formatting",
    label="Formatting",
    prelude=FORMATTING_PRELUDE,
    steps=[
        Step("Raw values, just as they are in the DataFrame", _formatting(None)),
        Step("Numbers, to three significant figures", _formatting(None, *_F_ALL[:1]), [_col(2)]),
        Step("Currencies", _formatting(None, *_F_ALL[:2]), [_col(3)]),
        Step("Dates", _formatting(None, *_F_ALL[:3]), [_col(4)]),
        Step(
            "Missing values",
            _formatting(None, *_F_ALL),
            [f".gt_table_body tr:nth-child({r}) > :nth-child({c})" for r, c in _MISSING],
        ),
        Step("The same table, in German", _formatting("de", *_F_ALL), [_LOCALIZED]),
        Step("In French", _formatting("fr", *_F_ALL), [_LOCALIZED]),
        Step("In Japanese, or any of over 500 locales", _formatting("ja", *_F_ALL), [_LOCALIZED]),
    ],
)


# --- styling ----------------------------------------------------------------------------------

STYLING_PRELUDE = """
import polars as pl
from great_tables import GT, data, loc, nanoplot_options, style

months = (
    data.pl.sp500.with_columns(pl.col("date").str.to_date())
    .filter(pl.col("date").dt.year() == 2008)
    .sort("date")
    .group_by(pl.col("date").dt.truncate("1mo").alias("month"), maintain_order=True)
    .agg(
        pl.col("open").first(),
        pl.col("close").last(),
        pl.col("close").alias("trend"),
        (pl.col("volume").sum() / 1e9).alias("volume"),
    )
    .with_columns(change=pl.col("close") / pl.col("open") - 1)
    .select("month", "open", "close", "change", "trend", "volume")
)
"""

_Y_GT = 'GT(months, rowname_col="month")'
_Y_HEADER = """
    .tab_header(
        title="The S&P 500 in 2008",
        subtitle="Month by month, through the crisis",
    )"""
_Y_FMT = """
    .fmt_date("month", date_style="month")
    .fmt_currency(["open", "close"])
    .fmt_percent("change", decimals=1, force_sign=True)"""
_Y_FMT_VOLUME = """
    .fmt_number("volume", decimals=0)"""
_Y_HIDE = """
    .cols_hide("trend")"""
_Y_LABELS = """
    .cols_label(
        open="Open", close="Close", change="Change",
        trend="Daily Close", volume="Volume (billions)",
    )"""
_Y_COLOR = """
    .data_color(
        "change",
        palette=["#C0392B", "#F7F7F7", "#1E8449"],
        domain=[-0.17, 0.17],
    )"""
_Y_PLOT = """
    .fmt_nanoplot(
        "trend",
        options=nanoplot_options(
            data_line_stroke_color="#2C5282",
            data_area_fill_color="#90CDF4",
            show_data_points=False,
        ),
    )"""
_Y_VOLUME = """
    .fmt_nanoplot(
        "volume",
        plot_type="bar",
        options=nanoplot_options(
            data_bar_fill_color="#B39DDB",
            data_bar_stroke_color="#9575CD",
        ),
    )"""
_Y_TONE = """
    .opt_table_font(stack="humanist")
    .opt_align_table_header(align="left")
    .tab_options(heading_title_font_weight="bold")"""
_Y_POINT = """
    .tab_style(
        style=[
            style.text(weight="bold"),
            style.borders(
                sides=["top", "bottom"],
                color="#F900C3",
            ),
        ],
        locations=[
            loc.stub(rows=worst),
            loc.body(rows=worst),
        ],
    )"""


def _styling(*lines: str, worst: bool = False) -> str:
    pre = 'worst = pl.col("change") == pl.col("change").min()\n\n' if worst else ""
    return pre + chain(_Y_GT, *lines)


_Y_BASE = (_Y_HEADER, _Y_FMT)

STYLING = Story(
    name="styling",
    label="Styling",
    prelude=STYLING_PRELUDE,
    steps=[
        Step(
            "Correct, but every value looks the same",
            _styling(*_Y_BASE, _Y_FMT_VOLUME, _Y_HIDE, _Y_LABELS),
        ),
        Step(
            "Color the cells by their values",
            _styling(*_Y_BASE, _Y_FMT_VOLUME, _Y_HIDE, _Y_LABELS, _Y_COLOR),
            [_col(4)],
        ),
        Step(
            "Plot each month's days in its row",
            _styling(*_Y_BASE, _Y_FMT_VOLUME, _Y_LABELS, _Y_COLOR, _Y_PLOT),
            [_col(5)],
        ),
        Step(
            "Turn the volumes into bars",
            _styling(*_Y_BASE, _Y_LABELS, _Y_COLOR, _Y_PLOT, _Y_VOLUME),
            [_col(6)],
        ),
        Step(
            "Give it a voice of its own",
            _styling(*_Y_BASE, _Y_LABELS, _Y_COLOR, _Y_PLOT, _Y_VOLUME, _Y_TONE),
            [".gt_heading"],
        ),
        Step(
            "Point to the month that matters",
            _styling(
                *_Y_BASE, _Y_LABELS, _Y_COLOR, _Y_PLOT, _Y_VOLUME, _Y_TONE, _Y_POINT, worst=True
            ),
            [".gt_table_body tr:nth-child(10) > *"],
        ),
    ],
)

STORIES = {s.name: s for s in (STRUCTURE, FORMATTING, STYLING)}

# --- running the code -------------------------------------------------------------------------


def run(prelude: str, code: str):
    """Run a step's code after the prelude, and return the value of its last expression."""
    ns: dict = {}
    exec(textwrap.dedent(prelude), ns)  # noqa: S102
    tree = ast.parse(code)
    last = tree.body.pop()
    exec(compile(tree, "<step>", "exec"), ns)  # noqa: S102
    return eval(compile(ast.Expression(last.value), "<step>", "eval"), ns)


def new_lines(before: str, after: str) -> set[int]:
    """The lines of `after` (from 0) that weren't in `before`."""
    a, b = before.splitlines(), after.splitlines()
    out = set()
    for op, _, _, j1, j2 in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes():
        if op in ("insert", "replace"):
            out.update(range(j1, j2))
    return out


# --- the page ---------------------------------------------------------------------------------

THEMES = {
    "light": {
        "bg": "#FFFFFF",
        "fg": "#1F2328",
        "muted": "#59636E",
        "code_bg": "#F6F8FA",
        "code_border": "#D1D9E0",
        "new_bg": "#FFE3F6",
        "new_bar": "#F900C3",
        "pill_bg": "#FFF0FB",
        "pill_fg": "#A1007E",
        "dot": "#D1D9E0",
        "pygments": "default",
    },
    "dark": {
        "bg": "#0D1117",
        "fg": "#F0F6FC",
        "muted": "#9198A1",
        "code_bg": "#151B23",
        "code_border": "#3D444D",
        "new_bg": "#3A1533",
        "new_bar": "#F900C3",
        "pill_bg": "#2A1326",
        "pill_fg": "#FF8AE2",
        "dot": "#3D444D",
        "pygments": "github-dark",
    },
}

PAGE = """<!doctype html>
<html><head><meta charset="utf-8"><style>
  :root {{ color-scheme: {mode}; }}
  html, body {{ margin: 0; background: {bg}; }}
  #frame {{
    width: {w}px; height: {h}px; box-sizing: border-box; padding: 16px 20px 18px;
    display: flex; flex-direction: column; gap: 12px; background: {bg}; color: {fg};
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial,
      sans-serif;
    --gt-color-background: {bg};
  }}
  #caption {{ display: flex; align-items: center; gap: 12px; }}
  #caption .label {{
    font-size: 11.5px; font-weight: 700; letter-spacing: .08em; text-transform: uppercase;
    color: {pill_fg}; background: {pill_bg}; border-radius: 999px; padding: 3px 10px;
  }}
  #caption .title {{ font-size: 17px; font-weight: 600; }}
  #caption .dots {{ margin-left: auto; display: flex; gap: 6px; }}
  #caption .dots i {{ width: 8px; height: 8px; border-radius: 50%; background: {dot}; }}
  #caption .dots i.on {{ background: #F900C3; }}
  #main {{ flex: 1; display: flex; gap: 18px; min-height: 0; }}
  #code {{
    width: 446px; flex: none; box-sizing: border-box; padding: 12px 0;
    background: {code_bg}; border: 1px solid {code_border}; border-radius: 10px;
    font: 11.5px/1.55 ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, monospace;
    overflow: hidden; white-space: pre;
  }}
  #code .ln {{ padding: 0 12px; border-left: 3px solid transparent; min-height: 1.55em; }}
  #code .ln.new {{ background: {new_bg}; border-left-color: {new_bar}; }}
  #code .fold {{ color: {muted}; }}
  #stage {{ flex: 1; display: flex; align-items: center; justify-content: center;
    overflow: hidden; min-height: 0; min-width: 0; position: relative; padding: 4px; }}
  /* The table is laid out at its own width, then shrunk (not wrapped) to fit */
  #fit {{ width: max-content; flex: none; }}
  .box {{
    position: absolute; pointer-events: none; box-sizing: border-box; border-radius: 4px;
    border: 2px solid #F900C3; background: rgba(249, 0, 195, .10);
  }}
</style></head><body>
<div id="frame">
  <div id="caption"><span class="label">{label}</span><span class="title">{title}</span>
    <span class="dots">{dots}</span></div>
  <div id="main">
    <div id="code">{code}</div>
    <div id="stage"><div id="fit">{table}</div></div>
  </div>
</div>
<script>
  // Shrink the table to fit the stage, if it has to, inside its padding (so that an outline at
  // the table's edge isn't cut off)
  const stage = document.getElementById("stage");
  const fit = document.getElementById("fit");
  fit.style.zoom = Math.min(1, (stage.clientWidth - 8) / fit.scrollWidth, (stage.clientHeight - 8) / fit.scrollHeight);

  // Outline the parts this step added
  const origin = stage.getBoundingClientRect();
  const box = (rects) => {{
    const r = {{
      left: Math.min(...rects.map((x) => x.left)), top: Math.min(...rects.map((x) => x.top)),
      right: Math.max(...rects.map((x) => x.right)), bottom: Math.max(...rects.map((x) => x.bottom)),
    }};
    const el = document.createElement("div");
    el.className = "box";
    Object.assign(el.style, {{
      left: `${{r.left - origin.left - 2}}px`, top: `${{r.top - origin.top - 2}}px`,
      width: `${{r.right - r.left + 4}}px`, height: `${{r.bottom - r.top + 4}}px`,
    }});
    stage.appendChild(el);
  }};
  for (const sel of {parts}) {{
    const each = sel.startsWith("each:");
    const els = [...fit.querySelectorAll(each ? sel.slice(5) : sel)];
    const rects = els.map((e) => e.getBoundingClientRect()).filter((r) => r.width && r.height);
    if (!rects.length) throw new Error(`nothing matches ${{sel}}`);
    if (each) rects.forEach((r) => box([r])); else box(rects);
  }}
</script>
</body></html>
"""


def fold(code: str, new: set[int]) -> list[tuple[str, bool]]:
    """A step's lines, with those of each call in the chain that it didn't change folded into
    one line, as (line, is new) pairs. This is only how the code is shown; it's run in full."""
    lines = code.splitlines()
    out = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if re.fullmatch(r"    \.\w+\(", line):
            end = lines.index("    )", i)
            if not new & set(range(i, end + 1)):
                # Keep a first argument that's a column's name, to tell the calls apart
                first = re.fullmatch(r'        ("\w+"),', lines[i + 1])
                out.append(
                    (line + (f"{first[1]}, " if first else "") + "\N{HORIZONTAL ELLIPSIS})", False)
                )
                i = end + 1
                continue
        out.append((line, i in new))
        i += 1
    return out


def code_html(code: str, new: set[int] | None, style: str) -> str:
    """The code as HTML, with its new lines marked; with no `new` (the first step), it's shown
    in full and nothing is marked."""
    formatter = HtmlFormatter(nowrap=True, noclasses=True, style=style)
    out = []
    lines = fold(code, new) if new is not None else [(x, False) for x in code.splitlines()]
    for line, is_new in lines:
        folded = line.endswith("\N{HORIZONTAL ELLIPSIS})")
        html = highlight(
            line.replace("\N{HORIZONTAL ELLIPSIS}", "") if folded else line,
            PythonLexer(),
            formatter,
        )
        html = html.rstrip("\n")
        if folded:
            # Put the ellipsis back, before the closing parenthesis
            k = html.rindex(")")
            html = f'{html[:k]}<span class="fold">\N{HORIZONTAL ELLIPSIS}</span>{html[k:]}'
        out.append(f'<div class="ln{" new" if is_new else ""}">{html or " "}</div>')
    return "".join(out)


def page_html(story: Story, i: int, mode: str, flash: bool) -> str:
    step = story.steps[i]
    before = story.steps[i - 1].code if i else ""
    t = THEMES[mode]
    table = run(story.prelude, step.code)
    dots = "".join(f'<i class="{"on" if j <= i else ""}"></i>' for j in range(len(story.steps)))
    return PAGE.format(
        mode=mode,
        w=FRAME_W,
        h=FRAME_H,
        label=html_lib.escape(story.label),
        title=html_lib.escape(step.title),
        dots=dots,
        code=code_html(step.code, new_lines(before, step.code) if i else None, t["pygments"]),
        table=table.as_raw_html(),
        parts=json.dumps(step.parts if flash else []),
        **{k: v for k, v in t.items() if k != "pygments"},
    )


def render(story: Story, mode: str, out_dir: Path) -> list[tuple[Path, int]]:
    frames = []
    last = len(story.steps) - 1
    for i, step in enumerate(story.steps):
        shots = (
            [(True, FLASH_MS), (False, LAST_MS if i == last else STEP_MS)]
            if step.parts
            else [(False, LAST_MS if i == last else STEP_MS + FLASH_MS)]
        )
        for k, (flash, ms) in enumerate(shots):
            path = out_dir / f"{story.name}_{mode}_{i:02d}_{k}.png"
            nokap.from_html(
                html=page_html(story, i, mode, flash),
                file=path,
                selector="#frame",
                expand=0,
                zoom=ZOOM,
                delay=1.0,
                vwidth=FRAME_W + 40,
                vheight=FRAME_H + 40,
            )
            frames.append((path, ms))
    return frames


def assemble(frames: list[tuple[Path, int]], out: Path) -> None:
    images = [Image.open(p).convert("RGB") for p, _ in frames]
    size = images[0].size
    images = [im if im.size == size else im.resize(size) for im in images]
    images[0].save(
        out,
        save_all=True,
        append_images=images[1:],
        duration=[ms for _, ms in frames],
        loop=0,
        lossless=True,
        quality=100,
        method=6,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "stories", nargs="*", choices=[*STORIES, []], help="which to make (all by default)"
    )
    parser.add_argument("--frames", type=Path, help="a directory to keep the frames in, as PNGs")
    parser.add_argument("--mode", choices=["light", "dark"], help="make only this version")
    args = parser.parse_args()

    with tempfile.TemporaryDirectory() as tmp:
        frames_dir = args.frames or Path(tmp)
        frames_dir.mkdir(parents=True, exist_ok=True)
        for name in args.stories or STORIES:
            for mode in [args.mode] if args.mode else ["light", "dark"]:
                out = ASSETS / f"readme_{name}{'' if mode == 'light' else '.dark'}.webp"
                assemble(render(STORIES[name], mode, frames_dir), out)
                print(f"Wrote {out.relative_to(ROOT)} ({out.stat().st_size / 1024:.0f} kB)")


if __name__ == "__main__":
    main()
