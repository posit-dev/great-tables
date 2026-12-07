# GT.opt_footnote_spec()

Option to modify the formatting of footnote marks.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_options.py#L877-L990)

``` python
GT.opt_footnote_spec(
    spec_ref=None,
    spec_ftr=None,
)
```

By default, footnote marks are small italic superscripts, both next to the cell content and in front of the notes in the footer. Some style guides want something else: bold marks, marks in parentheses at the size of the text, or a period after the mark in the footer. The [opt_footnote_spec()](../reference/GT.opt_footnote_spec.md#great_tables.GT.opt_footnote_spec) method sets the look of the marks in the table (`spec_ref=`) and in the footer (`spec_ftr=`) separately.

Each spec is a short string of codes: `^` for superscript, `b` for bold, `i` for italic, `()` or `[]` for parentheses or square brackets around the mark, and `.` for a period after it. An `x` can stand for the mark to make a spec easier to read, so `"(x)"` is the same as `"()"`. The default for both is `"^i"`. With `"(x)"`, the mark `1` shows as `(1)` at the baseline; with `"[x]."`, it shows as `[1].`; and with `"^b"`, as a bold superscript. Without `^`, the mark is at the full size of the text. Any other character raises a `ValueError`, and a spec given as `None` is left as it is.

This method is a shortcut for the `footnotes_spec_ref` and `footnotes_spec_ftr` options of [`tab_options()`](../reference/GT.tab_options.md#great_tables.GT.tab_options). The marks themselves (numbers, letters or symbols) are chosen with [`opt_footnote_marks()`](../reference/GT.opt_footnote_marks.md#great_tables.GT.opt_footnote_marks), and footnotes are added with [`tab_footnote()`](../reference/GT.tab_footnote.md#great_tables.GT.tab_footnote).

## Parameters

`spec_ref: str | None = None`  
A spec string controlling the formatting of inline reference marks (marks that appear next to cell content). If `None`, the current setting is unchanged. The default value in the options system is `"^i"` (superscript + italic).

`spec_ftr: str | None = None`  
A spec string controlling the formatting of footer marks (marks that appear in the footnote listing at the bottom of the table). If `None`, the current setting is unchanged. The default value in the options system is `"^i"` (superscript + italic).

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Examples

Let's create a table with footnotes to demonstrate the spec DSL. We'll use superscript bold marks for inline references and superscript italic marks in the footer (the default).

``` python
from great_tables import GT, loc
import pandas as pd

df = pd.DataFrame({"city": ["Paris", "London", "Tokyo"], "pop_m": [2.1, 8.8, 13.9]})

(
    GT(df)
    .tab_header(title="Major Cities")
    .tab_footnote("2023 estimate", locations=loc.body(columns="pop_m", rows=[0, 1, 2]))
    .tab_footnote("Metropolitan area", locations=loc.column_labels(columns="pop_m"))
    .opt_footnote_spec(spec_ref="^b", spec_ftr="^i")
)
```

| Major Cities        |        |
|---------------------|--------|
| city                | pop_m1 |
| Paris               | 2 2.1  |
| London              | 2 8.8  |
| Tokyo               | 2 13.9 |
| 1 Metropolitan area |        |
| 2 2023 estimate     |        |

Use parenthesized marks at baseline (no superscript) in both the inline references and the footer listing.

``` python
(
    GT(df)
    .tab_header(title="Major Cities")
    .tab_footnote("2023 estimate", locations=loc.body(columns="pop_m", rows=[0, 1, 2]))
    .tab_footnote("Metropolitan area", locations=loc.column_labels(columns="pop_m"))
    .opt_footnote_spec(spec_ref="(x)", spec_ftr="(x)")
)
```

| Major Cities            |            |
|-------------------------|------------|
| city                    | pop_m(1)   |
| Paris                   | \(2\) 2.1  |
| London                  | \(2\) 8.8  |
| Tokyo                   | \(2\) 13.9 |
| \(1\) Metropolitan area |            |
| \(2\) 2023 estimate     |            |

Use superscript bold marks inline with bracketed marks and a trailing period in the footer.

``` python
(
    GT(df)
    .tab_header(title="Major Cities")
    .tab_footnote("2023 estimate", locations=loc.body(columns="pop_m", rows=[0, 1, 2]))
    .tab_footnote("Metropolitan area", locations=loc.column_labels(columns="pop_m"))
    .opt_footnote_spec(spec_ref="^b", spec_ftr="[x].")
)
```

| Major Cities             |        |
|--------------------------|--------|
| city                     | pop_m1 |
| Paris                    | 2 2.1  |
| London                   | 2 8.8  |
| Tokyo                    | 2 13.9 |
| \[1\]. Metropolitan area |        |
| \[2\]. 2023 estimate     |        |
