# GT.as\_image()

Get a GT table as an image or PDF, in memory.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_export.py#L1411-L1569)

```python
GT.as_image(
    format="png",
    selector="table",
    expand=5,
    zoom=2.0,
    delay=0.2,
    vwidth=992,
    vheight=744,
    max_size=None,
    renderer=None,
    alt_text=None,
    engine="auto",
)
```

Where [`gtsave()`](GT.gtsave.md#great_tables.GT.gtsave) writes an image to a file, [as\_image()](GT.as_image.md#great_tables.GT.as_image) returns
it, so that it can be sent somewhere without a file in between: embedded in a web page or an
email as a data URL, returned from a web app, or passed to a vision model in a chat message.
The image is captured in the same way as by [gtsave()](GT.gtsave.md#great_tables.GT.gtsave), with a headless Chrome browser via the
`nokap` package, so Chrome or Chromium must be installed on the system. Where no browser can
run, a PNG image is drawn by [gridwell](https://github.com/rich-iannone/gridwell) instead (if
it's installed), from the table's gridwell IR; see `engine=`.

The result is a [`TableImage`](TableImage.md#great_tables.TableImage), which is a nokap `Capture`. Its
[data](panel.GTIPane.md#great_tables.panel.GTIPane.data) attribute holds the encoded bytes, and `format`, `mime_type`, `width` and `height`
describe them. Its `data_url()` and `base64()` methods give the bytes as text, and its `save()`
method writes them to a file. It also has `diagnostics`, the problems the browser noticed (such
as an image that failed to load), and `timing`, the seconds spent in each step of the capture.
Its `alt_text` is the table in words, from [`describe()`](GT.describe.md#great_tables.GT.describe), for the
image's alternative text.

## Parameters

::: {.definition-list}

* `format: Literal["png", "jpeg", "jpg", "webp", "pdf"] = "png"`
  - The format of the output: `"png"` (the default), `"jpeg"` (or `"jpg"`), `"webp"` or
    `"pdf"`. For an AVIF image, use [gtsave()](GT.gtsave.md#great_tables.GT.gtsave).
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
    keeping its proportions, so that its text stays sharp. Vision models scale down images
    whose long edge is larger than about 1568 pixels, so that's a good size for an image meant
    for one. Defaults to `None` (no limit). Ignored for PDF output.
* `renderer: Renderer | None = None`
  - A `nokap.Renderer` (a running browser) to capture with, which sets which Chrome is used
    and when it's closed (the capture doesn't close it). If `None` (the default), nokap's
    shared browser is used, which is started the first time it's needed and kept running.
* `alt_text: str | None = None`
  - The image's alternative text, if not the description from [describe()](GT.describe.md#great_tables.GT.describe). Defaults to `None`
    (the description).
* `engine: Engine = "auto"`
  - What draws a PNG image: `"auto"` (the default) for the browser, or gridwell if no browser
    is found or one doesn't start; `"browser"` for the browser only; or `"gridwell"` for
    gridwell only. gridwell needs installing (`pip install "great_tables[gridwell]"`), and uses
    only `expand=` (its largest side, for four), `zoom=` and `max_size=`. When gridwell draws
    the image because no browser could, the `diagnostics` say so, as its layout and fonts can
    differ from the HTML's. The other formats need the browser.

:::

## Returns

::: {.definition-list}

* `TableImage`
  - The image or PDF, with its format, size, timing, diagnostics and alternative text.

:::

## Examples

Let's make a table from a small subset of the [gtcars](data.gtcars.md#great_tables.data.gtcars) dataset and get it as a PNG image.

```python
from great_tables import GT, data
import polars as pl

gtcars_mini = (
    data.pl.gtcars
    .select(["mfr", "model", "msrp"])
    .head(5)
)

cap = (
    GT(gtcars_mini)
    .tab_header(title="Some Cars from gtcars")
    .fmt_currency(columns="msrp")
    .as_image()
)

cap.width, cap.height
```

The image's bytes are in `cap.data`. As a data URL, the image can go straight into the `src=`
of an HTML `<img>` tag, with its alternative text (escaped, as it's plain text) in `alt=`.

```python
import html

img = f'<img src="{cap.data_url()}" alt="{html.escape(cap.alt_text)}">'
```

For a vision model, get the image at its natural size (`zoom=1`) and no larger than 1568 pixels
on its long edge. Here's the image as a block of a message for the Claude API.

```python
cap = GT(gtcars_mini).fmt_currency(columns="msrp").as_image(zoom=1, max_size=1568)

image_block = {
    "type": "image",
    "source": {"type": "base64", "media_type": cap.mime_type, "data": cap.base64()},
}
```

To capture tables with a browser of your own, start one with `nokap.Renderer()` and pass it to
each capture. It's closed at the end of the `with` block.

```python
import nokap

with nokap.Renderer() as renderer:
    images = [
        GT(gtcars_mini.filter(pl.col("mfr") == mfr)).as_image(renderer=renderer)
        for mfr in ["Ford", "Ferrari"]
    ]
```
