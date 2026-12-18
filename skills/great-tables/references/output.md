# Where the table goes, in detail

SKILL.md's "Where the table goes" gives one call for each venue. This file has the options of
those calls, what each form keeps and drops, and how to check a table before you hand it over.

## A chat reply, a Markdown file, a GitHub issue

`gt_tbl.as_markdown()` writes a GitHub Flavored Markdown table: the title in bold and the
subtitle in italics above it, spanners joined into the labels beneath them
(`Population: 2021`), the stub as the first column, row groups as bold rows, summary rows in
bold, each column's alignment, and the footnotes and source notes after it. Bold, italics,
strikethrough, code and links are kept; colors, fills, borders and fonts are dropped. Images are
given as their alternative text.

- `max_rows=20` writes the first 20 rows and a line saying how many were left out. A reply rarely
  needs more.
- `group_style="heading"` writes a table for each row group, under a heading with its label.
- `spanners="break"` puts a spanner on a line of its own in each label (with `<br>`), for a
  renderer that shows HTML line breaks.
- `notes="footnotes"` writes GFM footnotes (`[^1]`), which GitHub shows as links; the default
  marks are superscripts (`¹`) with the notes as paragraphs.
- `directives=True` writes a `<!-- gt: -->` comment before the table so that
  `GT.from_markdown()` reads it back as the same table (the great-tables-markdown skill has
  more on this). Leave it out of a reply that nothing will read.

Give the Markdown as it is: don't retype the values (that's how a number goes wrong). A
highlight that was a color is gone in Markdown, so say in a note what it marked, or bold the
cells with `tab_style(style.text(weight="bold"), ...)`, which Markdown keeps.

## A terminal, a log, a script's output

`print(gt_tbl)` draws the table as a grid of box-drawing lines, with the title above and the
notes below; `gt_tbl.as_text()` gives the same as a string. The text is drawn by gridwell
(`pip install "great_tables[gridwell]"`); without it, it's the Markdown.

- `as_text(width=80)` sets the widest line (by default the terminal's width, or 100). Columns
  that don't fit are narrowed and long values cut with an ellipsis, so for a wide table drop
  columns instead.
- `as_text(box=False)` uses ASCII lines (`+-|`), for a log or a file that may not show
  box-drawing characters; `color=False` leaves out the ANSI codes, which by default are used only
  in a terminal.

`gt_tbl.show()` shows the table wherever the code runs: in a notebook's output, else in a web
browser, and as text when no one is looking at a browser (the output isn't a terminal, or a
coding agent such as Claude Code or Codex is running the code). `show("text")` always prints it;
the `GT_SHOW_TARGET` environment variable (`notebook`, `browser` or `text`) sets where
`show()` goes.

## A notebook

A table that's the last value of a cell is drawn as HTML (in Jupyter, VS Code, Quarto, marimo
and others). A cell shows only its last value, so call `gt_tbl.show()` for each table when a
cell (or a loop) makes several.

## An image

`gt_tbl.gtsave("table.png")` writes an image; `gt_tbl.as_image()` gives it in memory. Both draw
the table's HTML with a headless Chrome (through nokap), so they need Chrome or Chromium on the
machine, and the image has every style the HTML has.

```python
img = gt_tbl.as_image(zoom=1, max_size=1568)
img.data  # the PNG's bytes (also .format, .mime_type, .width, .height)
img.alt_text  # the table in words, from gt_tbl.describe()
img.diagnostics  # what went wrong in the browser (an image or a font that didn't load)
img.save("table.png")
block = {
    "type": "image",
    "source": {"type": "base64", "media_type": img.mime_type, "data": img.base64()},
}
```

- **`zoom=`**: 2 (the default) is sharp on a high-density screen, for people. For a vision
  model, `zoom=1` is enough and costs about as many tokens as the Markdown; `zoom=2` costs
  about four times as many.
- **`max_size=1568`**: the longest side in pixels. Vision models scale down an image longer than
  about 1568 pixels, so a bigger one only costs bytes.
- **Formats**: `as_image(format=)` takes `"png"`, `"jpeg"`, `"webp"` or `"pdf"`; `gtsave()` also
  writes `.avif` (with Pillow 11.3 or later).
- **Alternative text**: wherever the image goes, give it `img.alt_text` (in HTML, escaped, in
  `alt=`; in Markdown, `![...](table.png)`).
- **Check `img.diagnostics`**: an image in a cell or a Google Font that couldn't be loaded is
  drawn without it.
- **Many images**: start one browser for all of them, with `with nokap.Renderer() as r:` and
  `renderer=r` in each call.
- **No browser**: where Chrome can't run, a PNG is drawn by gridwell instead (with
  `great_tables[gridwell]`), and `img.diagnostics` has an `"engine"` entry that says so (its
  layout and fonts can differ). `engine="gridwell"` draws with gridwell from the start.

## A file to share

`gtsave()` picks the format from the file's extension:

| Extension | Format | Made with |
|---|---|---|
| `.png`, `.jpg`, `.jpeg`, `.webp`, `.avif` | an image | Chrome |
| `.pdf` | a PDF | Chrome |
| `.docx`, `.xlsx`, `.pptx`, `.rtf` | Word, Excel, PowerPoint, RTF | gridwell |
| `.typ`, `.svg` | Typst, SVG | gridwell |

The gridwell formats need `pip install "great_tables[gridwell]"` and no browser: their tables
are real tables in the document (cells that can be edited, values in Excel's cells), not images.
For other formats:

- **HTML**: `gt_tbl.write_raw_html("table.html", make_page=True)`, a page of its own (not
  `gtsave()`).
- **LaTeX**: `gt_tbl.as_latex()` gives a `table` float to put in a document
  (`use_longtable=True` for a table that runs over pages, `label="tab:towns"` for `\ref{}`).
  Styles and most options are left out, and a few methods raise an error.

## A web page or an email

`gt_tbl.as_raw_html()` gives the table with its CSS in a `<style>` block, to put in a page.

- **A page of its own**: `make_page=True` (or `write_raw_html()` for a file).
- **An email**: `inline_css=True`. The `<style>` block uses CSS custom properties, which Gmail
  and Outlook don't support, so without inlining the table arrives unstyled.
- **A page whose CSS restyles tables**: `all_important=True`.
- **HTML that a model reads, or a chat app's sandboxed frame**: `css="lean"`, which has only the
  rules this table needs (about 19 KB smaller). A strict Content Security Policy blocks what the
  HTML loads from elsewhere (a Google Font, an image at a URL), and `css="lean"` warns about it.
- **Many tables on one page**: `opt_shared_css()` leaves the CSS they all share to the page.

Don't put HTML in a chat reply: it costs 16 to 120 times the tokens of the same table in
Markdown (most of it CSS), and a chat shows it as code.

## A long table on a web page

A table of hundreds of rows is for browsing, not reading: `gt_tbl.opt_interactive()` (or
`GTI.from_gt(gt_tbl)`) makes it searchable, sortable and paged in a web page or a notebook. A
`GTI` table is HTML only (it can't be an image, a PDF or LaTeX), and an interactive table's CSS
can't be inlined (for an email, use `opt_interactive(active=False)`). Anywhere else, cut the
table instead: the top rows, a summary, or `as_markdown(max_rows=...)`.

## Checking the table

Look at the table as its reader will see it before you say it's done:

- If you can read images, save a PNG (`gtsave("check.png")`, or `as_image(zoom=1)`) and look at
  it: widths, wrapping, colors and fonts only show there.
- Otherwise, `print(gt_tbl)` shows the layout, the values and the labels as text, and
  `gt_tbl.describe()` says in words what the table has (its title, how many rows and columns,
  its stub and its groups).
- Look for: raw numbers or `None`, `snake_case` labels, labels or stub entries that wrap, wide
  empty columns, a highlight with no note saying what it means, and anything the request asked
  for that isn't there.
- In Markdown and text, the colors are gone: check that the table still says what it means
  without them.
