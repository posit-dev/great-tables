# GT.opt\_table\_font()

Options to define font choices for the entire table.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_options.py#L1707-L1931)

```python
GT.opt_table_font(
    font=None,
    stack=None,
    weight=None,
    style=None,
    add=True,
)
```

A table's font does much to set its tone: a serif face suits a formal report, a rounded one a
friendly dashboard, and a monospaced one a table of code or identifiers. A table can also
match the fonts of the page or slide it sits in. The [opt\_table\_font()](GT.opt_table_font.md#great_tables.GT.opt_table_font) method sets the font
for the whole table, along with its weight and style if you like.

A table's font is a list of names (a font stack), and the browser uses the first one that's
available. The names given in `font=` go at the front of the current stack, so the table's
default fonts (starting with `-apple-system`) remain as fallbacks; with `add=False`, the given
names replace the stack instead. A font from Google Fonts can be given with
[`google_font()`](google_font.md#great_tables.google_font), which also adds the import that loads it. The
`stack=` argument replaces the stack with one of the themed stacks of
[`system_fonts()`](system_fonts.md#great_tables.system_fonts), listed below, made of fonts commonly
installed on different systems (any `font=` names go in front of it). One of `font=` or
`stack=` must be given, or a `ValueError` is raised.

The `weight=` argument applies to the body and the column labels, and `style=` (like
`"italic"`) to the whole table. These settings are options of the HTML table
(`table_font_names=`, `table_font_weight=` and `table_font_style=` in
[`tab_options()`](GT.tab_options.md#great_tables.GT.tab_options)), so they don't change LaTeX output. To give
particular parts of the table a different font, use
[`tab_style()`](GT.tab_style.md#great_tables.GT.tab_style) with
[`style.text(font=)`](style.text.md#great_tables.style.text). The User Guide has more on this in [Set the
Table Font](../user-guide/table-options.md#set-the-table-font).

## Parameters

::: {.definition-list}

* `font: str | list[str] | dict[str, str] | GoogleFont | None = None`
  - One or more font names available on the user's system. This can be provided as a string or
    a list of strings. Alternatively, you can specify font names using the [google\_font()](google_font.md#great_tables.google_font)
    helper function. The default value is `None` since you could instead opt to use `stack` to
    define a list of fonts.
* `stack: FontStackName | None = None`
  - A name that is representative of a font stack (obtained internally via the
    [system\_fonts()](system_fonts.md#great_tables.system_fonts) helper function). If provided, this new stack will replace any defined
    fonts and any `font=` values will be prepended.
* `style: str | None = None`
  - An option to modify the text style. Can be one of either `"normal"`, `"italic"`, or
    `"oblique"`.
* `weight: str | float | None = None`
  - Option to set the weight of the font. Can be a text-based keyword such as `"normal"`,
    `"bold"`, `"lighter"`, `"bolder"`, or, a numeric value between `1` and `1000`. Please note
    that typefaces have varying support for the numeric mapping of weight.
* `add: bool = True`
  - Should fonts be added to the beginning of any already-defined fonts for the table? By
    default, this is `True` and is recommended since those fonts already present can serve as
    fallbacks when everything specified in `font` is not available. If a `stack=` value is
    provided, then `add` will automatically set to `False`.

:::

## Returns

::: {.definition-list}

* `GT`
  - The GT object is returned. This is the same object that the method is called on so that we
    can facilitate method chaining.

:::

## Possibilities For The `stack` Argument

There are several themed font stacks available via the
[`system_fonts()`](system_fonts.md#great_tables.system_fonts) helper function. That function can be used to
generate all or a segment of a list supplied to the `font=` argument. However, using the
`stack=` argument with one of the 15 keywords for the font stacks available in
[`system_fonts()`](system_fonts.md#great_tables.system_fonts), we could be sure that the typeface class will
work across multiple computer systems. Any of the following keywords can be used with
`stack=`:

* `"system-ui"`
* `"transitional"`
* `"old-style"`
* `"humanist"`
* `"geometric-humanist"`
* `"classical-humanist"`
* `"neo-grotesque"`
* `"monospace-slab-serif"`
* `"monospace-code"`
* `"industrial"`
* `"rounded-sans"`
* `"slab-serif"`
* `"antique"`
* `"didone"`
* `"handwritten"`

To see how each of these stacks looks, on your own device and in an example table, see the
[*Themed Font Stacks*](../user-guide/table-options.md#themed-font-stacks) section of the
**User Guide**.

## Examples

Let's use a subset of the [sp500](data.sp500.md#great_tables.data.sp500) dataset to create a small table. With [opt\_table\_font()](GT.opt_table_font.md#great_tables.GT.opt_table_font) we
can add some preferred font choices for modifying the text of the entire table. Here we'll use
the `"Superclarendon"` and `"Georgia"` fonts (the second font serves as a fallback).

```{.python .cell-code}
import polars as pl
from great_tables import GT, data

sp500_mini = data.pl.sp500.slice(0, 10).drop(["volume", "adj_close"])

(
    GT(sp500_mini, rowname_col="date")
    .fmt_currency(use_seps=False)
    .opt_table_font(font=["Superclarendon", "Georgia"])
)
```

*\[Rich HTML output --- view on the documentation site\]*

In practice, both of these fonts are not likely to be available on all systems. The
[opt\_table\_font()](GT.opt_table_font.md#great_tables.GT.opt_table_font) method safeguards against this by prepending the fonts in the `font=` list to
the existing font stack. This way, if both fonts are not available, the table will fall back to
using the list of default table fonts. This behavior is controlled by the `add=` argument, which
is `True` by default.

With the [sza](data.sza.md#great_tables.data.sza) dataset we'll create a two-column, eleven-row table. Within [opt\_table\_font()](GT.opt_table_font.md#great_tables.GT.opt_table_font),
the `stack=` argument will be supplied with the "rounded-sans" font stack. This sets up a family
of fonts with rounded, curved letterforms that should be locally available in different
computing environments.

```{.python .cell-code}
from great_tables import data

sza_mini = (
    data.pl.sza
    .filter((pl.col("latitude") == "20") & (pl.col("month") == "jan"))
    .drop_nulls()
    .drop(["latitude", "month"])
)

(
    GT(sza_mini)
    .opt_table_font(stack="rounded-sans")
    .opt_all_caps()
)
```

*\[Rich HTML output --- view on the documentation site\]*
