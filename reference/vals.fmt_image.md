# vals.fmt\_image()

Format image paths to generate images in cells.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_formats_vals.py#L2520-L2624)

```python
vals.fmt_image(
    x,
    height=None,
    width=None,
    sep=" ",
    path=None,
    file_pattern="{}",
    encode=True,
)
```

An image in a table's title or notes, like a logo, has to be written as HTML. The
[vals.fmt\_image()](vals.fmt_image.md#great_tables.vals.fmt_image) function makes `<img>` elements from references to image files, sized and
aligned as the images of a table's cells, and gives them back as strings.

It's the standalone version of [`GT.fmt_image()`](GT.fmt_image.md#great_tables.GT.fmt_image), which inserts
graphics into body cells. Each value can make one or more images. The values need to contain
some reference to an image file, either:
(1) complete http/https or local paths to the files; (2) the file names, where a common path can
be provided via `path=`; or (3) a fragment of the file name, where the `file_pattern=` argument
helps to compose the entire file name and `path=` provides the path information. This should be
expressly used on values that are *only* references to image files (i.e., no image references
as part of a larger block of text). Multiple images can be made from one value by separating
image references by commas. The `sep=` argument allows for a common separator to be applied
between images.

Like the other `vals.fmt_*()` functions, [vals.fmt\_image()](vals.fmt_image.md#great_tables.vals.fmt_image) takes a single value, a list of
values, or a Pandas or Polars Series, and returns a list of strings, one for each value. Given a
Polars expression, it returns an expression that formats the values (as in
`df.with_columns(vals.fmt_image(pl.col("x")))`). The strings are HTML (for the `<img>`
elements), so they go into a table's title or notes as [`html()`](html.md#great_tables.md) text.

The User Guide has more on this in [Formatting Values Outside a
Table](../user-guide/formatting-values.md#formatting-values-outside-a-table).

## Parameters

::: {.definition-list}

* `x: X`
  - A list of values to be formatted.
* `height: str | int | None = None`
  - The height of the rendered images, as a CSS length string (e.g., `"30px"`) or a number of
    pixels.
* `width: str | int | None = None`
  - The width of the rendered images, as a CSS length string or a number of pixels.
* `sep: str = " "`
  - In the output of images within a body cell, `sep=` provides the separator between each
    image.
* `path: str | Path | None = None`
  - An optional path to local image files or an HTTP/HTTPS URL.
    This is combined with the filenames to form the complete image paths.
* `file_pattern: str = "{}"`
  - The pattern to use for mapping input values in the body cells to the names of the graphics
    files. The string supplied should use `"{}"` in the pattern to map filename fragments to
    input strings.
* `encode: bool = True`
  - The option to always use Base64 encoding for image paths that are determined to be local. By
    default, this is `True`.

:::

## Returns

::: {.definition-list}

* `list[str]`
  - A list of formatted values is returned.

:::

## Examples

A complete URL to an image makes an `<img>` tag that refers to it, at the height given.

```{.python .cell-code}
from great_tables import vals

vals.fmt_image("https://posit-dev.github.io/great-tables/assets/GT_logo.svg", height=30)
```

```
['<span style="white-space:nowrap;"><img src="https://posit-dev.github.io/great-tables/assets/GT_logo.svg" alt="" style="height: 30px;vertical-align: middle;"></span>']
```

With `path=` and `file_pattern=`, the values can be fragments of the file names. Here, the
values `"1"` and `"2,3"` refer to SVG files of Paris Metro line logos that come with Great
Tables, and the second value makes two images. These are local files, so they're embedded in the
HTML (with Base64 encoding).

```{.python .cell-code}
from importlib.resources import files

metro_images = files("great_tables") / "data/metro_images"

imgs = vals.fmt_image(
    ["1", "2,3"], height=20, path=metro_images, file_pattern="metro_{}.svg"
)

[img[:80] for img in imgs]
```

```
['<span style="white-space:nowrap;"><img src="data:image/svg+xml;base64,PHN2ZyB4bW',
 '<span style="white-space:nowrap;"><img src="data:image/svg+xml;base64,PHN2ZyB4bW']
```
