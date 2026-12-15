# GT.write\_raw\_html()

Write the table to an HTML file.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_export.py#L852-L971)

```python
GT.write_raw_html(
    gt,
    filename,
    encoding="utf-8",
    inline_css=False,
    newline=None,
    make_page=False,
    all_important=False,
    runtime="inline",
    css="full",
)
```

A table often has to leave Python as a file: a page to open in a browser or send to someone, a
fragment for a static site to include, or the body of an email. The [write\_raw\_html()](GT.write_raw_html.md#great_tables.GT.write_raw_html) method
writes the table's HTML, as [`as_raw_html()`](GT.as_raw_html.md#great_tables.GT.as_raw_html) gives it, to a
file, so that `write_raw_html("table.html", make_page=True)` makes a page that opens on its own.

Its `inline_css=`, `make_page=`, `all_important=`, `runtime=` and `css=` arguments are those
of [as\_raw\_html()](GT.as_raw_html.md#great_tables.GT.as_raw_html), which describes them in more detail. By default the file is a fragment (the
table and its `<style>` block), written as UTF-8 with the system's line endings; `encoding=`
and `newline=` change those. A file that's already there is replaced.

For an image, a PDF or a document (Word, Excel and others) instead, use
[`gtsave()`](GT.gtsave.md#great_tables.GT.gtsave). The User Guide has more on this in [Writing HTML to a
File](../user-guide/exporting-and-saving.md#writing-html-to-a-file).

## Parameters

::: {.definition-list}

* `gt: GT`
  - A GT object.
* `filename: str | Path`
  - The name of the file to save the HTML. Can be a string or a `pathlib.Path` object.
* `encoding: str = "utf-8"`
  - The encoding used when writing the file. Defaults to 'utf-8'.
* `inline_css: bool = False`
  - An option to supply styles to table elements as inlined CSS styles. This is useful when
    including the table HTML as part of an HTML email message body, since inlined styles are
    largely supported in email clients over using CSS in a `<style>` block.
* `newline: str | None = None`
  - The newline character to use when writing the file. Defaults to `os.linesep`.
* `make_page: bool = False`
  - If `True`, the table is wrapped in a complete HTML page, with `<html>`, `<head>` and
    `<body>` tags. The page's `lang` is the table's locale, or `"en"` for a table without one.
* `all_important: bool = False`
  - If `True`, all CSS declarations are marked with `!important`.
* `runtime: Literal["inline", "none"] = "inline"`
  - Whether an interactive table's HTML is followed by the runtime that makes it interactive,
    its JavaScript and CSS: `"inline"` (the default) or `"none"`, for a page that has the
    runtime once, however many tables it shows (see
    [`runtime_tags()`](web.runtime_tags.md#great_tables.web.runtime_tags)). A static table has no runtime, so
    this doesn't change it.
* `css: Literal["full", "lean"] = "full"`
  - The table's CSS: `"full"` (the default), all of it, or `"lean"`, only the rules for what
    the table has, with the values for its mode, for HTML that has to be small or that's shown
    under a strict Content Security Policy.

:::

## Returns

::: {.definition-list}

* `None`
  - An HTML file is written to the specified path and the method returns `None`. (A [GTI](GTI.md#great_tables.GTI)
    table with its rows as an asset, as [`i_scale()`](GTI.i_scale.md#great_tables.GTI.i_scale) sets it,
    has the rows past its first page written beside it, to a file named as the HTML file is,
    with `.gti.json` for its extension.)

:::

## Examples

Let's make a small table and write it, as a complete HTML page, to a file (here, in a temporary
directory).

```{.python .cell-code}
import tempfile
from pathlib import Path
from great_tables import GT, exibble

gt_tbl = GT(exibble[["num", "char", "currency"]].head(3)).tab_header(title="A small table")

path = Path(tempfile.mkdtemp()) / "table.html"
gt_tbl.write_raw_html(path, make_page=True)
```

The file has the page, which starts like this.

```{.python .cell-code}
print(path.read_text()[:120])
```

```
<!DOCTYPE html>
<html lang="en" style="color-scheme: light dark">
<head>
<meta charset="utf-8"/>
</head>
<body>
<div id=
```

Without `make_page=True`, the file has the HTML fragment that [as\_raw\_html()](GT.as_raw_html.md#great_tables.GT.as_raw_html) gives: the table
and its `<style>` block, ready to be put in a page of your own.
