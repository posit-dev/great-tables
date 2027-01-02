# Theme

A set of design tokens and table options that style a table.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_theme.py#L100-L381)

```python
Theme(
    *,
    background=None,
    foreground=None,
    border=None,
    border_strong=None,
    stripe=None,
    accent=None,
    font=None,
    font_size=None,
    dark=None,
    **options,
)
```

Giving many tables the same look with [`tab_options()`](GT.tab_options.md#great_tables.GT.tab_options) means
repeating the same options for each one. A [Theme](Theme.md#great_tables.Theme) holds those choices in one object that can
be applied to any table with [`opt_theme()`](GT.opt_theme.md#great_tables.GT.opt_theme), so a report, a site
or a team's work can share a look that's defined in one place.

A theme has a small set of tokens, the broad choices that many options follow: `border`, for
example, sets the color of all of the table's regular lines, `border_strong` the lines above
and below the table, and `stripe` the color of striped rows. Any option accepted by
[tab\_options()](GT.tab_options.md#great_tables.GT.tab_options) can be given too (as in `Theme(data_row_padding="3px")`), for the details the
tokens don't cover. Only the tokens and options that are given are stored, and they're
checked when the theme is made: an option with the wrong type raises a `TypeError`, while an
unknown option, or an option of interactive tables (set with
[`opt_interactive()`](GT.opt_interactive.md#great_tables.GT.opt_interactive) instead), raises a `ValueError`.

The `dark=` argument holds a second [Theme](Theme.md#great_tables.Theme) with the colors to use in dark mode. A theme can
also be made from a brand.yml file with
[`Theme.from_brand()`](Theme.md#great_tables.Theme.from_brand). The User Guide has more on this in
[Writing a Theme](../user-guide/themes.md#writing-a-theme). Each token is exposed in the
table's CSS as a custom property, which the CSS of a web page can set to restyle the table:

| Token           | CSS variable               |
| --------------- | -------------------------- |
| `background`    | `--gt-color-background`    |
| `foreground`    | `--gt-color-foreground`    |
| `border`        | `--gt-color-border`        |
| `border_strong` | `--gt-color-border-strong` |
| `stripe`        | `--gt-color-stripe`        |
| `accent`        | `--gt-color-accent`        |
| `font`          | `--gt-font-family`         |
| `font_size`     | `--gt-font-size`           |

## Parameters

::: {.definition-list}

* `background: str | None = None`
  - The background color of the table.
* `foreground: str | None = None`
  - The color of text in the table.
* `border: str | None = None`
  - The color of the table's regular lines.
* `border_strong: str | None = None`
  - The color of the table's emphasized lines, the ones above and below the table.
* `stripe: str | None = None`
  - The background color of striped rows.
* `accent: str | None = None`
  - The accent color, used for interactive elements.
* `font: str | list[str] | None = None`
  - The font or fonts of the table, as a single name or a list of names in order of preference.
* `font_size: str | int | None = None`
  - The base font size of the table, as a CSS length or a number of pixels.
* `dark: Theme | None = None`
  - A [Theme](Theme.md#great_tables.Theme) with the values to use instead when the table is shown in dark mode. It can hold
    only the color tokens `background`, `foreground`, `border`, `border_strong` and `stripe`,
    and color options that are written to the table's stylesheet (such as
    `table_body_hlines_color`). A background option of the theme with no value here keeps an
    `"auto"` table light, and a border color option with no value here is blended toward the
    text color in dark mode.
* `**options: Any`
  - Any option accepted by [GT.tab\_options()](GT.tab_options.md#great_tables.GT.tab_options), for example `data_row_padding`.

:::

## Examples

A theme that sets a border color and font, with its own colors for dark mode.

```{.python .cell-code}
from great_tables import GT, Theme, data

theme = Theme(
    border="#CCCCCC",
    font="Inter",
    dark=Theme(background="#101418", border="#2A3038"),
)

GT(data.pl.exibble.select("num", "char", "currency")).opt_theme(theme)
```

*\[Rich HTML output --- view on the documentation site\]*

## Methods

| Name                                            | Description                                                         |
| ----------------------------------------------- | ------------------------------------------------------------------- |
| [from\_brand()](#great_tables.Theme.from_brand) | Build a [Theme](Theme.md#great_tables.Theme) from a brand.yml file. |

:  {.gd-summary-table .caption-top .table}

### from\_brand()

Build a [Theme](Theme.md#great_tables.Theme) from a brand.yml file.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_theme.py#L251-L381)

```python
from_brand(
    brand=None,
    dark=None,
)
```

A [brand.yml](https://posit-dev.github.io/brand-yml/) file describes the colors and fonts of
a brand. [Theme.from\_brand()](Theme.md#great_tables.Theme.from_brand) reads one and maps these fields to the tokens of a [Theme](Theme.md#great_tables.Theme):

| brand.yml field          | [Theme](Theme.md#great_tables.Theme) token |
| ------------------------ | ------------------------------------------ |
| `color.background`       | `background`                               |
| `color.foreground`       | `foreground`                               |
| `color.primary`          | `accent`                                   |
| `typography.base.family` | `font`                                     |
| `typography.base.size`   | `font_size`                                |

Colors that name an entry of `color.palette` are used as the color of that entry. Fields
that the brand does not have are left out of the theme. This method requires the
[brand\_yml](https://pypi.org/project/brand-yml/) package, which is installed with
`pip install great_tables[brand]`.

The theme is applied with [`opt_theme()`](GT.opt_theme.md#great_tables.GT.opt_theme), like any other
[Theme](Theme.md#great_tables.Theme). The User Guide has more on this in [Themes from
brand.yml](../user-guide/themes.md#themes-from-brand.yml).

#### Parameters

::: {.definition-list}

* `brand: str | Path | Brand | None = None`
  - The brand to use: the path to a brand.yml file, a `brand_yml.Brand` object, or `None` to
    have `brand_yml` find a brand file itself (see `brand_yml.Brand.from_yaml()`).
* `dark: str | Path | Brand | None = None`
  - A brand to use in dark mode, given in the same ways as `brand`. Only its `background`
    and `foreground` colors are used, as the colors of the theme's `dark=` theme.

:::

#### Returns

::: {.definition-list}

* `Theme`
  - A [Theme](Theme.md#great_tables.Theme) that can be applied to a table with [GT.opt\_theme()](GT.opt_theme.md#great_tables.GT.opt_theme).

:::

#### Examples

Take a brand file `_brand.yml` with these contents.

```yaml
color:
  palette:
    navy: "#001F3F"
  background: "#FDF6E3"
  foreground: "#073642"
  primary: navy
typography:
  fonts:
    - family: Inter
      source: system
  base:
    family: Inter
    size: 14px
```

Building a theme from it and applying the theme to a table looks like this.

```python
from great_tables import GT, Theme, data

theme = Theme.from_brand("_brand.yml")

GT(data.pl.exibble).opt_theme(theme)
```

The result is the same as the theme made directly with
`Theme(background="#FDF6E3", foreground="#073642", accent="#001F3F", font="Inter", font_size="14px")`. A second brand file can supply colors for dark mode with
`Theme.from_brand("_brand.yml", dark="_brand-dark.yml")`.
