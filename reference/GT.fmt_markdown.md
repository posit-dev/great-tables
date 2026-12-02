# GT.fmt_markdown()

Format Markdown text.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_formats.py#L6274-L6365)

``` python
GT.fmt_markdown(
    columns=None,
    rows=None,
)
```

Any Markdown-formatted text in the incoming cells will be transformed during render when using the `fmt_markdown()` method. The text is read as CommonMark (with GitHub-style tables), so cells can have emphasis, links, code, lists and headings, and any HTML in them is kept as it is. Text in *units notation*, inside `{ }`, is formatted as units (see [`fmt_units()`](../reference/GT.fmt_units.md#great_tables.GT.fmt_units) for that notation). Missing values aren't formatted, so [`sub_missing()`](../reference/GT.sub_missing.md#great_tables.GT.sub_missing) can still replace them. When the table is rendered as LaTeX (with [`as_latex()`](../reference/GT.as_latex.md#great_tables.GT.as_latex)), the Markdown is converted to LaTeX.

## Parameters

`columns: SelectExpr = None`  
The columns to target. Can either be a single column name or a series of column names provided in a list.

`rows: RowSelectExpr = None`  
In conjunction with `columns=`, we can specify which of their rows should undergo formatting. The default is all rows, resulting in all rows in targeted columns being formatted. Alternatively, we can supply a row index, a list of row indices, or (for Polars DataFrames) a Polars expression such as `pl.col("x") > 0`.

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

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
