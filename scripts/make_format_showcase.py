"""Make the files and pictures of one table saved in the formats that gridwell writes.

    python scripts/make_format_showcase.py

A table of pizza sales is saved with `GT.gtsave()` as a Word document, an Excel workbook, a
PowerPoint presentation, RTF, Typst and SVG, into `assets/formats/`, where the docs offer them for
download. Then each of the Word, Excel, PowerPoint and Typst files is pictured as its reader would
see it (the SVG needs no picture; a page shows it as it is):

- the Office files are converted to PDF by LibreOffice and their first page is drawn by `pdftoppm`,
  as gridwell's own gallery does. The slide is kept whole, the Word page is cropped to the table
  (and some of the page around it), and the workbook is printed with its row and column headings,
  as a spreadsheet shows it.
- the Typst file is included in a document of its own, on an A4-wide page, and compiled to a PNG by
  the `typst` CLI (and cropped as the Word page is).

The pictures go in `assets/formats/` as lossless WebPs, and they're put together (with the SVG)
into `assets/readme_formats.webp` for the README, by headless Chrome (through `nokap`, as in
`make_readme_showcase.py`).

This needs gridwell (`pip install "great_tables[gridwell]"`), LibreOffice (`soffice`), Poppler
(`pdftoppm`), the `typst` CLI, and Chrome or Chromium.
"""

from __future__ import annotations

import base64
import shutil
import subprocess
import tempfile
import zipfile
from functools import partial
from pathlib import Path

import nokap
import polars as pl
from PIL import Image, ImageChops

from great_tables import GT, data, loc, style, vals

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "assets" / "formats"
README_OUT = ROOT / "assets" / "readme_formats.webp"
NAME = "pizza_sales"

# The resolution of the pictures of PDF pages: twice the 72 points of an inch
DPI = 144


def sales_table() -> GT:
    """The table (its code is also on the homepage and in the User Guide, so keep them the same).

    It has no footnotes, and no Markdown in its source note: in gridwell 0.1.0's SVG, a line of
    text that mixes styles (a footnote mark after a label, a bold word in a note) is drawn with its
    letters spread apart and overlapping in Safari and macOS's Quick Look.
    """
    sales = (
        data.pl.pizzaplace.with_columns(
            quarter=pl.format("Q{}", pl.col("date").str.to_date().dt.quarter())
        )
        .pivot(
            on="quarter", index="type", values="price", aggregate_function="sum", sort_columns=True
        )
        .with_columns(type=pl.col("type").str.to_titlecase(), total=pl.sum_horizontal("^Q.$"))
        .sort("total", descending=True)
    )

    return (
        GT(sales, rowname_col="type")
        .tab_header(title="Pizza sales in 2015", subtitle="Revenue by type of pizza and quarter")
        .tab_stubhead(label="Type")
        .tab_spanner(label="Quarter", columns=["Q1", "Q2", "Q3", "Q4"])
        .cols_label(Q1="Jan–Mar", Q2="Apr–Jun", Q3="Jul–Sep", Q4="Oct–Dec", total="Total")
        .cols_width(type="20%", Q1="15%", Q2="15%", Q3="15%", Q4="15%", total="20%")
        .fmt_currency(decimals=0)
        .data_color(columns="total", palette=["#FFF5EB", "#FD8D3C"])
        .grand_summary_rows(
            fns={"All types": pl.col("Q1", "Q2", "Q3", "Q4", "total").sum()},
            fmt=partial(vals.fmt_currency, decimals=0),
        )
        .tab_style(style=style.text(weight="bold"), locations=loc.column_labels(columns="total"))
        .tab_source_note("Source: the pizzaplace dataset of Great Tables.")
    )


# --- the pictures -------------------------------------------------------------------------------


def content_box(im: Image.Image) -> tuple[int, int, int, int]:
    """The box around what isn't the background (the color of the top-left pixel)."""
    bg = Image.new("RGB", im.size, im.getpixel((0, 0)))
    box = ImageChops.difference(im, bg).convert("L").point(lambda v: 255 if v > 10 else 0)
    return box.getbbox() or (0, 0, *im.size)


def pdf_page(pdf: Path, work: Path) -> Image.Image:
    """The first page of a PDF, drawn by `pdftoppm`."""
    prefix = work / pdf.stem
    subprocess.run(
        ["pdftoppm", "-png", "-r", str(DPI), "-singlefile", "-f", "1", "-l", "1", pdf, prefix],
        check=True,
    )
    return Image.open(prefix.with_suffix(".png")).convert("RGB")


def with_headings(xlsx: Path, out: Path) -> Path:
    """A copy of a workbook that prints its row and column headings."""
    with zipfile.ZipFile(xlsx) as src, zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as dst:
        for item in src.infolist():
            content = src.read(item.filename)
            if item.filename.startswith("xl/worksheets/sheet"):
                content = content.replace(
                    b"<pageMargins", b'<printOptions headings="1"/><pageMargins', 1
                )
            dst.writestr(item, content)
    return out


def office_page(path: Path, work: Path) -> Image.Image:
    """The first page of an Office file, as LibreOffice prints it."""
    sub = work / path.suffix[1:]
    sub.mkdir()
    # (A profile of its own, so that a LibreOffice that's open doesn't take the job)
    subprocess.run(
        [
            "soffice",
            f"-env:UserInstallation={(work / 'profile').as_uri()}",
            "--headless",
            "--convert-to",
            "pdf",
            "--outdir",
            sub,
            path,
        ],
        check=True,
        capture_output=True,
    )
    return pdf_page(sub / f"{path.stem}.pdf", sub)


def typst_page(typ: Path, work: Path) -> Image.Image:
    """The Typst table, included in a document with an A4-wide page."""
    doc = work / "document.typ"
    shutil.copy(typ, work / typ.name)
    doc.write_text(f'#set page(width: 21cm, height: auto, margin: 2.5cm)\n#include "{typ.name}"\n')
    png = work / "typst.png"
    subprocess.run(["typst", "compile", "--ppi", str(DPI), doc, png], check=True)
    return Image.open(png).convert("RGB")


def trimmed(im: Image.Image, pad: int = 24) -> Image.Image:
    """A picture cropped to its content, with `pad` pixels of the background kept around it."""
    left, top, right, bottom = content_box(im)
    box = (left - pad, top - pad, right + pad, bottom + pad)
    return im.crop((max(box[0], 0), max(box[1], 0), min(box[2], im.width), min(box[3], im.height)))


def save_webp(im: Image.Image, path: Path) -> None:
    im.save(path, lossless=True, quality=100, method=6)


# --- the README's picture -----------------------------------------------------------------------

README_PAGE = """<!doctype html>
<html><head><meta charset="utf-8"><style>
  html, body {{ margin: 0; background: #ffffff; }}
  #frame {{
    width: 880px; box-sizing: border-box; padding: 18px; background: #F3F4F6;
    display: grid; grid-template-columns: 1fr 1fr; gap: 18px 16px;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial,
      sans-serif;
  }}
  figure {{ margin: 0; display: flex; flex-direction: column; gap: 7px; }}
  figcaption {{ display: flex; align-items: baseline; gap: 8px; color: #333;
    font-size: 15px; font-weight: 600; }}
  code {{ font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
  figcaption code {{
    font-size: 12px; font-weight: 400; background: #E4E7EC; color: #3A4A64;
    border-radius: 4px; padding: 1px 6px;
  }}
  .shot {{ flex: 1; display: flex; align-items: center; justify-content: center;
    background: #ffffff; border: 1px solid #D0D5DD; border-radius: 6px; overflow: hidden;
    box-shadow: 0 1px 3px rgba(16, 24, 40, 0.10); }}
  .shot img {{ display: block; width: 100%; }}
  .shot.svg {{ padding: 14px 44px; }}
  pre {{ flex: 1; margin: 0; padding: 14px 16px; border-radius: 6px; background: #1F2937;
    color: #E5E7EB; font-size: 13.5px; line-height: 1.75; }}
  pre .s {{ color: #FDBA74; }}
  pre .c {{ color: #9CA3AF; }}
</style></head><body>
<div id="frame">{figures}</div>
</body></html>
"""

FILES = [
    ("Word", "docx", f"{NAME}_word.webp"),
    ("Excel", "xlsx", f"{NAME}_excel.webp"),
    ("PowerPoint", "pptx", f"{NAME}_powerpoint.webp"),
    ("Typst", "typ", f"{NAME}_typst.webp"),
    ("SVG", "svg", f"{NAME}.svg"),
]


def readme_figure(label: str, ext: str, src: Path) -> str:
    mime = "image/svg+xml" if src.suffix == ".svg" else "image/webp"
    uri = f"data:{mime};base64,{base64.b64encode(src.read_bytes()).decode()}"
    return (
        f"<figure><figcaption>{label}<code>.{ext}</code></figcaption>"
        f'<div class="shot {src.suffix[1:]}"><img src="{uri}" alt=""></div></figure>'
    )


def make_readme_picture(work: Path) -> None:
    calls = "\n".join(
        [
            '<span class="c"># pip install "great_tables[gridwell]"</span>',
            "",
            *(f'table.gtsave(<span class="s">"{NAME}.{ext}"</span>)' for _, ext, _ in FILES),
            f'table.gtsave(<span class="s">"{NAME}.rtf"</span>)  <span class="c"># and RTF</span>',
        ]
    )
    code = (
        "<figure><figcaption>One table, six file formats</figcaption>"
        f"<pre><code>{calls}</code></pre></figure>"
    )
    figures = code + "".join(readme_figure(label, ext, OUT_DIR / f) for label, ext, f in FILES)
    png = work / "readme.png"
    nokap.from_html(
        html=README_PAGE.format(figures=figures),
        file=png,
        selector="#frame",
        expand=0,
        zoom=2,
        delay=0.5,
        vwidth=920,
        vheight=1200,
    )
    save_webp(Image.open(png).convert("RGB"), README_OUT)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    table = sales_table()
    for ext in ["docx", "xlsx", "pptx", "rtf", "typ", "svg"]:
        table.gtsave(OUT_DIR / f"{NAME}.{ext}")

    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        xlsx = with_headings(OUT_DIR / f"{NAME}.xlsx", work / f"{NAME}.xlsx")
        pictures = {
            "word": trimmed(office_page(OUT_DIR / f"{NAME}.docx", work), pad=48),
            "excel": trimmed(office_page(xlsx, work)),
            "powerpoint": office_page(OUT_DIR / f"{NAME}.pptx", work),
            "typst": trimmed(typst_page(OUT_DIR / f"{NAME}.typ", work), pad=48),
        }
        for kind, im in pictures.items():
            save_webp(im, OUT_DIR / f"{NAME}_{kind}.webp")
        make_readme_picture(work)

    for path in sorted([*OUT_DIR.iterdir(), README_OUT]):
        print(f"Wrote {path.relative_to(ROOT)} ({path.stat().st_size / 1024:.0f} kB)")


if __name__ == "__main__":
    main()
