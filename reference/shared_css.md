# shared\_css()

The CSS shared by the tables of a page, for the page to have once.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_shared_css.py#L61-L144)

```python
shared_css(
    theme=None,
    all_important=None,
)
```

Each table normally comes with all of its CSS, most of which is the same for every table. On a
page with many tables, give the page this CSS once and make each table with
[`opt_shared_css()`](GT.opt_shared_css.md#great_tables.GT.opt_shared_css): such a table then has only the CSS that
is its own (none, for a table with no theme and no options set).

The shared CSS has the rules for every table and the built-in light and dark colors, or those
of a `theme=` for the page's tables. What a table sets itself (a theme with [opt\_theme()](GT.opt_theme.md#great_tables.GT.opt_theme),
options with [tab\_options()](GT.tab_options.md#great_tables.GT.tab_options), CSS added with [opt\_css()](GT.opt_css.md#great_tables.GT.opt_css)) stays with that table and takes
precedence, wherever the shared CSS is on the page. Put the shared CSS after the page's other
stylesheets: the page's rules that are as specific as the shared ones (like `#content .gt_row`)
then don't restyle the tables, as they don't restyle a table that has all of its CSS.

The User Guide has more on this in [Many Tables on One
Page](../user-guide/dark-mode-and-web-pages.md#many-tables-on-one-page).

## Parameters

::: {.definition-list}

* `theme: Theme | None = None`
  - A [`Theme`](Theme.md#great_tables.Theme) for the page's tables, which the shared CSS then has once.
    Give each table the same theme, as `opt_shared_css(theme=)`: it then has that theme, and
    none of the theme's CSS.
* `all_important: bool | None = None`
  - Whether each declaration in the rules is marked `!important`. By default (`None`) they are
    only when the CSS is displayed in an environment that needs them to be (VS Code, where the
    notebook's own CSS would otherwise restyle the tables), and not in the CSS as a string.

:::

## Returns

::: {.definition-list}

* `SharedCSS`
  - The CSS, as a string (a `str` subclass), for a `.css` file or a `<style>` element. Displayed
    in a notebook it is a `<style>` element, as it is in a template that takes what has an
    `__html__()` as HTML (Jinja, FastHTML).

:::

## Examples

In a notebook, display the shared CSS once (its cell must keep its output) and make each table
with [opt\_shared\_css()](GT.opt_shared_css.md#great_tables.GT.opt_shared_css):

```python
from great_tables import GT, exibble, shared_css

shared_css()
```

```python
GT(exibble).opt_shared_css()
```

On a page you write yourself, put the CSS at the end of the `<head>` and the tables in the
`<body>`:

```{.python .cell-code}
from great_tables import GT, exibble, shared_css

tables = [GT(exibble.head(n)).opt_shared_css().as_raw_html() for n in (2, 3)]
page = f"<html><head><style>{shared_css()}</style></head><body>{''.join(tables)}</body></html>"
```

The two tables together have a small part of the CSS that either would have alone:

```{.python .cell-code}
len("".join(tables)), len(GT(exibble.head(2)).as_raw_html())
```

```
(5703, 24132)
```

With a theme for the page, the shared CSS has the theme and the tables have none of it:

```{.python .cell-code}
from great_tables import Theme

theme = Theme(border="#CC3333", data_row_padding="2px", dark=Theme(background="#101418"))

css = shared_css(theme)
html = GT(exibble.head(2)).opt_shared_css(theme=theme).as_raw_html()

"--gt-color-border: #CC3333" in css, "<style>" in html
```

```
(True, False)
```
