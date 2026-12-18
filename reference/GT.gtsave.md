# GT.gtsave()

Save a GT table to a file (PNG, JPEG, WebP, AVIF, PDF, SVG, Word, Excel, PowerPoint, RTF, or Typst).

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_export.py#L1163-L1408)

```python
GT.gtsave(
    file,
    selector="table",
    expand=5,
    zoom=2.0,
    delay=0.2,
    vwidth=992,
    vheight=744,
    max_size=None,
    renderer=None,
    engine="auto",
)
```

A table is made in Python but is often needed elsewhere: as an image in a slide deck or a
social media post, as a PDF to print, or as a table in a Word document or an Excel workbook
that others edit. The [gtsave()](GT.gtsave.md#great_tables.GT.gtsave) method saves the table as a file in any of these formats,
chosen by the file's extension, so that `gtsave("table.png")` makes an image and
`gtsave("table.docx")` a Word document.

For images and PDF, the method renders the table to an image or PDF using a headless Chrome
browser via the `nokap` package. This provides a reliable way to produce high-resolution image
files of tables without requiring Selenium or Playwright. Chrome or Chromium must be installed
on the system for these formats (though PNG and AVIF have a fallback, below). The image is of
the table as its HTML draws it, with all of its styles, and the `selector=`, `expand=`,
`zoom=`, `delay=`, `vwidth=`, `vheight=` and `max_size=` arguments set what's captured and
how. Chrome can't make an AVIF image, so for one
the table is captured as a PNG and converted with Pillow, which needs version 11.3 or later
(`pip install "Pillow>=11.3"`). To get the image as bytes instead of a file, use
[`as_image()`](GT.as_image.md#great_tables.GT.as_image).

Where no browser can run (in some sandboxes, say), a PNG or AVIF image can be drawn by
[gridwell](https://github.com/rich-iannone/gridwell) instead, from the table's gridwell IR.
By default (`engine="auto"`), that's done when no browser is found or one doesn't start, with
a warning, as the image's layout and fonts can differ from the HTML's. Use `engine="gridwell"`
to draw with gridwell (without the warning), or `engine="browser"` to use only the browser.

The other formats (SVG, Word, Excel, PowerPoint, RTF, and Typst) are written by
[gridwell](https://github.com/rich-iannone/gridwell) from the table's gridwell IR (see
[`as_gridwell()`](GT.as_gridwell.md#great_tables.GT.as_gridwell)), with no browser needed. Install gridwell with
`pip install "great_tables[gridwell]"`. SVG output is experimental in gridwell, and its
styling may change between gridwell releases.

For an HTML file, use [`write_raw_html()`](GT.write_raw_html.md#great_tables.GT.write_raw_html), and for LaTeX,
[`as_latex()`](GT.as_latex.md#great_tables.GT.as_latex). The User Guide has more on this in [Saving as an
Image](../user-guide/exporting-and-saving.md#saving-as-an-image) and [Saving as Word, Excel,
PowerPoint, Typst, and SVG](../user-guide/exporting-and-saving.md#saving-documents).

## Parameters

::: {.definition-list}

* `file: Path | str`
  - The file path to write the output to. The format is determined by the file extension:
    `.png`, `.jpg`/`.jpeg`, `.webp`, `.avif` for images; `.pdf` for PDF; and, with gridwell,
    `.svg` for SVG, `.docx` for Word, `.xlsx` for Excel, `.pptx` for PowerPoint, `.rtf` for
    RTF, and `.typ` for Typst. If no extension is provided, `.png` is assumed. The other
    arguments apply to images and PDF only.
* `selector: str = "table"`
  - A CSS selector targeting the element to capture. Defaults to `"table"`, which captures just
    the table element with tight bounds.
* `expand: int | tuple[int, int, int, int] = 5`
  - Padding (in pixels) to add around the captured element. A single integer applies equal
    padding on all sides. A 4-tuple specifies `(top, right, bottom, left)` padding individually.
    Defaults to `5`.
* `zoom: float = 2.0`
  - The scale factor for raster image output. Higher values produce higher resolution images.
    For example, `zoom=2` produces a retina-quality (2x) image. Defaults to `2.0`. Ignored for
    PDF output.
* `delay: float = 0.2`
  - Seconds to wait after page load before capturing. This is useful for ensuring that any
    web fonts or dynamic content have fully rendered. Defaults to `0.2`.
* `vwidth: int = 992`
  - Viewport width in pixels. This controls the layout width of the page and may affect how the
    table is rendered (e.g., responsive layouts). Defaults to `992`.
* `vheight: int = 744`
  - Viewport height in pixels. Defaults to `744`.
* `max_size: int | None = None`
  - The largest width or height of the image, in pixels. A bigger image is drawn smaller,
    keeping its proportions, so that its text stays sharp. Defaults to `None` (no limit).
    Ignored for PDF output.
* `renderer: Renderer | None = None`
  - A `nokap.Renderer` (a running browser) to capture with, which sets which Chrome is used
    and when it's closed (the capture doesn't close it). If `None` (the default), nokap's
    shared browser is used, which is started the first time it's needed and kept running.
* `engine: Engine = "auto"`
  - What draws a PNG or AVIF image: `"auto"` (the default) for the browser, or gridwell if no
    browser is found or one doesn't start; `"browser"` for the browser only; or `"gridwell"`
    for gridwell only. gridwell needs installing (`pip install "great_tables[gridwell]"`), and
    uses only `expand=` (its largest side, for four), `zoom=` and `max_size=`. The other
    formats ignore this.

:::

## Returns

::: {.definition-list}

* `GT`
  - The GT object is returned (the same object the method is called on), facilitating method
    chaining.

:::

## Examples

Using a small subset of the [gtcars](data.gtcars.md#great_tables.data.gtcars) dataset, let's create a table and save it to a PNG file.

```python
from great_tables import GT, data
from great_tables.data import gtcars
import polars as pl

gtcars_mini = (
    data.pl.gtcars
    .select(["mfr", "model", "msrp"])
    .head(5)
)

(
    GT(gtcars_mini)
    .tab_header(title="Some Cars from gtcars")
    .fmt_currency(columns="msrp")
    .gtsave("my_table.png")
)
```

Save a table as a high-resolution retina image with extra padding.

```python
(
    GT(gtcars_mini)
    .fmt_currency(columns="msrp")
    .gtsave("my_table.png", zoom=3, expand=20)
)
```

Save a table as an AVIF image, a format that's often smaller than WebP for the same quality.

```python
(
    GT(gtcars_mini)
    .fmt_currency(columns="msrp")
    .gtsave("my_table.avif")
)
```

Save a table as a PDF.

```python
(
    GT(gtcars_mini)
    .fmt_currency(columns="msrp")
    .gtsave("my_table.pdf")
)
```

Save several tables with a browser of your own, which is closed at the end of the `with` block.

```python
import nokap

with nokap.Renderer() as renderer:
    for mfr in ["Ferrari", "Lamborghini", "Maserati"]:
        (
            GT(data.pl.gtcars.filter(pl.col("mfr") == mfr).select(["model", "msrp"]))
            .tab_header(title=mfr)
            .fmt_currency(columns="msrp")
            .gtsave(f"{mfr}.png", renderer=renderer)
        )
```

With gridwell installed, save the same table as SVG, or as a Word document.

```python
GT(gtcars_mini).fmt_currency(columns="msrp").gtsave("my_table.svg")
GT(gtcars_mini).fmt_currency(columns="msrp").gtsave("my_table.docx")
```
