# GT.fmt_markdown()

Format Markdown text.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_formats.py#L7034-L7152)

``` python
GT.fmt_markdown(
    columns=None,
    rows=None,
)
```

Text in a table often needs a little formatting of its own, like a word in bold, a name in italics, a link to a source, or a bit of code, and Markdown is a compact and readable way of writing that formatting into the cells of a DataFrame. The [`fmt_markdown()`](../reference/GT.fmt_markdown.md#great_tables.GT.fmt_markdown) method renders the Markdown text in the targeted cells when the table is rendered. The text is read as CommonMark (with GitHub-style tables), so `"**bold** and *italic*"` gives **bold** and *italic* text, a backtick-quoted `` "`code`" `` gives code in a monospace font, and `"[docs](https://posit.co)"` gives a link with the text "docs".

The block elements of Markdown are rendered too, so a cell can hold headings, paragraphs, bulleted and numbered lists, and even a small table, which makes the method useful for cells with longer passages of text. Any HTML in the text is kept as it is, and a character with a meaning in Markdown can be kept as a literal character by escaping it with a backslash (`"\*not emphasized\*"`).

Text in *units notation*, inside `{ }`, is formatted as units, so `"Speed in {{m s^-1}}"` gives the units with a superscript exponent (see [`fmt_units()`](../reference/GT.fmt_units.md#great_tables.GT.fmt_units) for that notation). When the table is rendered as LaTeX (with [`as_latex()`](../reference/GT.as_latex.md#great_tables.GT.as_latex)), the Markdown is converted to LaTeX, so `"**bold**"` gives `\textbf{bold}` and a link gives an `\href{}{}` command.

The [*Markdown in Cells*](../user-guide/more-formatting.md#markdown-in-cells) section of the **User Guide** has more on this method. Markdown can also be used in the other parts of a table (like the header, the column labels, and the footnotes) by wrapping their text in the [`md()`](../reference/md.md#great_tables.md) helper function.

## Parameters

`columns: SelectExpr = None`  
The columns to target. Can either be a single column name or a series of column names provided in a list.

`rows: RowSelectExpr = None`  
In conjunction with `columns=`, we can specify which of their rows should undergo formatting. The default is all rows, resulting in all rows in targeted columns being formatted. Alternatively, we can supply a row index, a list of row indices, or (for Polars DataFrames) a Polars expression such as `pl.col("x") > 0`.

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Compatibility Of Formatting Function With Data Values

[`fmt_markdown()`](../reference/GT.fmt_markdown.md#great_tables.GT.fmt_markdown) is compatible with body cells of any type. Strings (as found in the string columns of Pandas and Polars DataFrames) are read as Markdown, and any other value is converted to a string first, so a number like `3.5` gives `"3.5"` and the boolean `True` gives `"True"`. Missing values are left unformatted, and they can be replaced with [`sub_missing()`](../reference/GT.sub_missing.md#great_tables.GT.sub_missing). Since every cell is formatted, this method replaces the output of any formatter applied to the same cells earlier, so it is best used on columns of text.

## Examples

Let's first create a DataFrame containing some text that is Markdown-formatted and then introduce that to [`GT()`](../reference/GT.md#great_tables.GT). We'll then transform the [md](../reference/md.md#great_tables.md) column with the `fmt_markdown()` method.

``` python
import pandas as pd
from great_tables import GT

text_1 = """
### This is Markdown.

Markdown's syntax is comprised entirely of
punctuation characters, which punctuation
characters have been carefully chosen so as
to look like what they mean... assuming
you've ever used email.
"""

text_2 = """
Info on Markdown syntax can be found
[here](https://daringfireball.net/projects/markdown/).
"""

df = pd.DataFrame({"md": [text_1, text_2]})

GT(df).fmt_markdown("md")
```

| md |
|----|
| This is Markdown. Markdown's syntax is comprised entirely of punctuation characters, which punctuation characters have been carefully chosen so as to look like what they mean... assuming you've ever used email. |
| Info on Markdown syntax can be found [here](https://daringfireball.net/projects/markdown/). |

Markdown is just as useful for short bits of text. Here a Polars DataFrame has a column of quantities, with emphasis, a link and code spans, and a column of their units in *units notation*. Using `columns=` with a list formats both columns.

``` python
import polars as pl

df = pl.DataFrame(
    {
        "quantity": [
            "*Speed* (`v`)",
            "**Acceleration** (`a`)",
            "[Density](https://en.wikipedia.org/wiki/Density) (`ρ`)",
        ],
        "units": ["{{m s^-1}}", "{{m s^-2}}", "{{kg m^-3}}"],
    }
)

GT(df).fmt_markdown(columns=["quantity", "units"])
```

| quantity                                               | units  |
|--------------------------------------------------------|--------|
| *Speed* (`v`)                                          | m s⁻¹  |
| **Acceleration** (`a`)                                 | m s⁻²  |
| [Density](https://en.wikipedia.org/wiki/Density) (`ρ`) | kg m⁻³ |
