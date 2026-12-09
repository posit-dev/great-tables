# GT.opt\_theme()

Apply a theme to the table and choose its color mode.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_theme.py#L462-L552)

```python
GT.opt_theme(
    theme=None,
    mode=None,
)
```

Tables that appear together (in a report, on a site, or across a team's work) look best when
they share colors and fonts, and a table shown on a dark page should turn dark with it. The
[opt\_theme()](GT.opt_theme.md#great_tables.GT.opt_theme) method applies a [`Theme`](Theme.md#great_tables.Theme), a reusable set of colors,
fonts and other options, and sets the table's color mode.

A theme gives the table its colors, fonts and options, and can hold a separate set of colors
for dark mode through its own `dark=` argument. Applying a theme replaces the one already on
the table, rather than merging with it, and `theme=False` removes it. The `mode=` argument
picks which colors are used: `"light"` always uses the light colors, `"dark"` always uses the
dark colors, and `"auto"` (the default for every table, even without a theme) is light unless
the page the table is shown in is dark. Either argument can be given on its own, leaving the
other as it is.

A theme is stored apart from the table's options, so an option set with
[`tab_options()`](GT.tab_options.md#great_tables.GT.tab_options) or an `opt_*()` method takes precedence over
the theme's value for it, whichever is called first. Outputs that have one mode only (LaTeX,
and those made through [`as_gridwell()`](GT.as_gridwell.md#great_tables.GT.as_gridwell), like SVG images and
Word documents) are always light but use the theme values they can show. A theme can also be
built from a brand.yml file with [`Theme.from_brand()`](Theme.md#great_tables.Theme.from_brand), and
the premade styles of [`opt_stylize()`](GT.opt_stylize.md#great_tables.GT.opt_stylize) are another way to give
a table a full look. The User Guide has more on this in [Themes](../user-guide/themes.md) and
[Dark Mode and Web Pages](../user-guide/dark-mode-and-web-pages.md).

## Parameters

::: {.definition-list}

* `theme: Theme | Literal[False] | None = None`
  - The [Theme](Theme.md#great_tables.Theme) to apply. If `None`, the theme already on the table is left as it is, and if
    `False`, it is removed (the mode stays as it is unless `mode=` is given).
* `mode: ThemeMode | None = None`
  - The color mode, one of `"auto"`, `"light"` or `"dark"`. If `None`, the mode already on the
    table is left as it is. An `"auto"` table stays light when a background color is set for
    light mode only (with [tab\_options()](GT.tab_options.md#great_tables.GT.tab_options), [opt\_stylize()](GT.opt_stylize.md#great_tables.GT.opt_stylize), or a theme option with no value in
    the theme's `dark=`).

:::

## Returns

::: {.definition-list}

* `GT`
  - The GT object is returned. This is the same object that the method is called on so that we
    can facilitate method chaining.

:::

## Examples

Using select columns from the [exibble](data.exibble.md#great_tables.data.exibble) dataset, let's create a table and choose its color
mode with [opt\_theme()](GT.opt_theme.md#great_tables.GT.opt_theme).

```{.python .cell-code}
from great_tables import GT, Theme, data

gt_tbl = GT(data.pl.exibble.select("num", "char", "currency", "row"), rowname_col="row")

gt_tbl.opt_theme(mode="dark")
```

*\[Rich HTML output --- view on the documentation site\]*

A custom [Theme](Theme.md#great_tables.Theme) sets the tokens and options that should differ from the defaults.

```{.python .cell-code}
gt_tbl.opt_theme(Theme(border="#9AA5B1", font="Georgia", data_row_padding=4))
```

*\[Rich HTML output --- view on the documentation site\]*

Use the `dark=` argument of [Theme](Theme.md#great_tables.Theme) to give the table its own colors in dark mode.

```{.python .cell-code}
gt_tbl.opt_theme(
    Theme(border="#9AA5B1", dark=Theme(background="#101418", border="#2A3038")),
    mode="dark",
)
```

*\[Rich HTML output --- view on the documentation site\]*
