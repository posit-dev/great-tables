# GT.fmt\_passthrough()

Format values by passing them through, optionally escaping and decorating.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_formats.py#L11579-L11696)

```python
GT.fmt_passthrough(
    columns=None,
    rows=None,
    escape=True,
    pattern="{x}",
)
```

Not every value in a table needs to be transformed, as codes, identifiers, and labels often read
best as they are, yet it can still be useful to decorate them or to control how their special
characters are treated. The [`fmt_passthrough()`](GT.fmt_passthrough.md#great_tables.GT.fmt_passthrough) method
formats the values in the targeted cells by passing them through as text, without any change to
the values themselves.

With the default `escape=True`, the special characters of the output are escaped, so in HTML
output `"x & y"` gives `"x &amp; y"` and `"<b>bold</b>"` is shown with its tags as text rather
than in bold, and in LaTeX output `"50% & $5"` gives `"50\% \& \$5"`. This escaping protects
a table from markup that is hidden in untrusted data (like text entered by users), which could
otherwise change the table or, in HTML output, run scripts through cross-site scripting (XSS).
With `escape=False`, the values are passed through without escaping, which is the way to include
trusted HTML or LaTeX markup in body cells (so `"<b>bold</b>"` gives bold text in HTML output)
without wrapping each value in the [`html()`](html.md#great_tables.md) helper function.

The `pattern=` argument decorates the values with other text, so `pattern="[{x}]"` gives
`"[ABC]"` for the value `"ABC"`, and the literal text of a pattern is escaped for LaTeX output
as well. Values that aren't strings are converted to strings, so a number like `1234.5` gives
`"1234.5"` with no number formatting applied.

How the cells of a table are escaped is explained in the [*HTML Escaping of
Cell Values*](../user-guide/formatting-values.md#html-escaping-of-cell-values) section of
the **User Guide**. For text with Markdown formatting, there is
[`fmt_markdown()`](GT.fmt_markdown.md#great_tables.GT.fmt_markdown), and numbers can be formatted with
[`fmt_number()`](GT.fmt_number.md#great_tables.GT.fmt_number) and the other numeric formatters.

## Parameters

::: {.definition-list}

* `columns: SelectExpr = None`
  - The columns to target. Can either be a single column name or a series of column names
    provided in a list.
* `rows: RowSelectExpr = None`
  - In conjunction with `columns=`, we can specify which of their rows should undergo
    formatting. The default is all rows, resulting in all rows in targeted columns being
    formatted. Alternatively, we can supply a row index, a list of row indices, a Narwhals
    expression such as `nw.col("x") > 0`, or (for Polars DataFrames) a Polars expression such as
    `pl.col("x") > 0`.
* `escape: bool = True`
  - Should the cell values be escaped for the output context? When `True` (the default),
    HTML special characters like `<`, `>`, and `&` are escaped in HTML output, and LaTeX special
    characters are escaped in LaTeX output. Set to `False` to pass values through without
    escaping, which is useful when cell values already contain trusted HTML or LaTeX markup.
* `pattern: str = "{x}"`
  - A formatting pattern that allows for decoration of the formatted value. The formatted value
    is represented by `{x}` (which can be used multiple times, if needed) and all other
    characters will be interpreted as string literals.

:::

## Returns

::: {.definition-list}

* `GT`
  - The GT object is returned. This is the same object that the method is called on so that we
    can facilitate method chaining.

:::

## Compatibility Of Formatting Function With Data Values

[`fmt_passthrough()`](GT.fmt_passthrough.md#great_tables.GT.fmt_passthrough) is compatible with body cells of any
type. Strings (as found in the string columns of Pandas and Polars DataFrames) are passed
through as they are, and any other value is converted to a string first, so the boolean `True`
gives `"True"`. Missing values are left as they are (without the text of a `pattern=`), and can
be replaced with [`sub_missing()`](GT.sub_missing.md#great_tables.GT.sub_missing). Since every other cell is
formatted, this method replaces the output of any formatter applied to the same cells earlier,
so a column that was formatted with [`fmt_number()`](GT.fmt_number.md#great_tables.GT.fmt_number) and then with
this method shows its values unformatted.

## Examples

Using [fmt\_passthrough()](GT.fmt_passthrough.md#great_tables.GT.fmt_passthrough) with `escape=True` (the default) to safely render user-supplied data:

```{.python .cell-code}
from great_tables import GT
import pandas as pd

df = pd.DataFrame({"input": ["<b>bold</b>", "x & y", "normal text"]})

GT(df).fmt_passthrough(columns="input")
```

*\[Rich HTML output --- view on the documentation site\]*

Using `pattern=` to decorate values without otherwise changing them:

```{.python .cell-code}
from great_tables import GT
import pandas as pd

df = pd.DataFrame({"code": ["ABC", "DEF", "GHI"]})

GT(df).fmt_passthrough(columns="code", pattern="[{x}]")
```

*\[Rich HTML output --- view on the documentation site\]*

Using `escape=False` to pass through trusted HTML:

```{.python .cell-code}
from great_tables import GT
import pandas as pd

df = pd.DataFrame({"content": ["<b>bold</b>", "<em>italic</em>"]})

GT(df).fmt_passthrough(columns="content", escape=False)
```

*\[Rich HTML output --- view on the documentation site\]*
