"""Make the thumbnail of each page in the Examples gallery.

    python scripts/make_example_thumbnails.py                     # every example
    python scripts/make_example_thumbnails.py physics/half-lives  # only the ones named

Each example's `table.py` is run in its own directory (as its page runs it), and the table its last
line names is rendered with `GT.gtsave()`, through headless Chrome (an interactive `GTI` table is
shown as its page first shows it). The top of that image, in the 16:10 shape of the gallery's
cards, is saved as `thumbnail.webp` beside the page: the top-left of a wide table, or a narrow one
centered on white. A table that's only a little taller than that is shown whole, made smaller.
Chrome or Chromium must be installed.

Rerun this for an example whenever its table changes, and commit the thumbnail with it. Pages with
no `table.py` (like the one on the app demos) name an image of their own instead.
"""

from __future__ import annotations

import argparse
import ast
import os
import tempfile
from pathlib import Path

import nokap
from PIL import Image

from great_tables import GT, GTI

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"

# The rendering's scale, and the narrowest and the widest window (in CSS pixels) that's kept
ZOOM = 2
MIN_WIDTH, MAX_WIDTH = 640, 720

# A table no more than this many times as tall as its window is shown whole
FIT_HEIGHT = 1.3

# The thumbnail's size in pixels: the 16:10 shape of a card's image, at more than twice its size
SIZE = (800, 500)


def render_table(code: Path) -> GT:
    """Run an example's code in its directory and give the table its last line names."""
    source = code.read_text()
    last = ast.parse(source).body[-1]
    if not (isinstance(last, ast.Expr) and isinstance(last.value, ast.Name)):
        raise ValueError(f"{code} doesn't end with the name of its table")

    namespace: dict = {}
    cwd = Path.cwd()
    os.chdir(code.parent)
    try:
        exec(compile(source, str(code), "exec"), namespace)  # noqa: S102 (the example's own code)
    finally:
        os.chdir(cwd)
    return namespace[last.value.id]


def make_thumbnail(code: Path) -> Path:
    table = render_table(code)
    with tempfile.TemporaryDirectory() as tmp:
        png = Path(tmp) / "table.png"
        if isinstance(table, GTI):
            # An interactive table can't be saved as an image, so its HTML (with the runtime that
            # sets it up) is shown in the browser, and its `<gt-table>` captured once it's set up
            nokap.from_html(
                html=table.as_raw_html(), file=png, selector="gt-table", zoom=ZOOM, delay=1.0
            )
        else:
            table.gtsave(png, zoom=ZOOM)
        image = Image.open(png).convert("RGB")

    # The window kept is between the narrowest and the widest, and a narrow table is centered in it
    width = min(max(image.width, MIN_WIDTH * ZOOM), MAX_WIDTH * ZOOM)
    height = width * SIZE[1] // SIZE[0]
    if image.height <= height * FIT_HEIGHT:
        # A table that's only a little taller than the window is shown whole, so it's made smaller
        height = image.height
        width = max(height * SIZE[0] // SIZE[1], image.width)
    thumbnail = Image.new("RGB", (width, height), "white")
    left = max((width - image.width) // 2, 0)
    thumbnail.paste(
        image.crop((0, 0, min(width, image.width), min(height, image.height))), (left, 0)
    )

    out = code.parent / "thumbnail.webp"
    thumbnail.resize(SIZE, Image.Resampling.LANCZOS).save(out, quality=90, method=6)
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Make the thumbnails of the examples.")
    parser.add_argument(
        "examples", nargs="*", help="examples to make, like `physics/half-lives` (default: all)"
    )
    args = parser.parse_args()

    if args.examples:
        codes = [EXAMPLES / name / "table.py" for name in args.examples]
    else:
        codes = sorted(EXAMPLES.glob("*/*/table.py"))

    for code in codes:
        out = make_thumbnail(code)
        print(f"{out.relative_to(EXAMPLES)}: {out.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
