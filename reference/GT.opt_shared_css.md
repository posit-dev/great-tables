# GT.opt_shared_css()

Leave the CSS that every table has to the page.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_shared_css.py#L147-L212)

``` python
GT.opt_shared_css(
    shared_css=True,
    theme=None,
)
```

A table normally comes with all of its CSS. With [opt_shared_css()](../reference/GT.opt_shared_css.md#great_tables.GT.opt_shared_css), the table has only the CSS that is its own (its theme, the options set for it, the CSS added with [opt_css()](../reference/GT.opt_css.md#great_tables.GT.opt_css)), and the page must have the rest once, as [`shared_css()`](../reference/shared_css.md#great_tables.shared_css) gives it. This is for a page with many tables, where the CSS would otherwise be repeated for each of them.

Without the shared CSS on the page, the table is shown unstyled. Where the table's HTML has to work alone, the option is ignored and the table has all of its CSS: a page that the table makes (`as_raw_html(make_page=True)`), [show()](../reference/GT.show.md#great_tables.GT.show) (which shows the table apart from the notebook, or in a browser), inlined CSS (`as_raw_html(inline_css=True)`), images ([gtsave()](../reference/GT.gtsave.md#great_tables.GT.gtsave)), and a table in a shadow root that Great Tables makes (a [GTI](../reference/GTI.md#great_tables.GTI) row's details, Panel's [GTIPane](../reference/panel.GTIPane.md#great_tables.panel.GTIPane)).

The User Guide has more on this in [Many Tables on One Page](../user-guide/dark-mode-and-web-pages.md#many-tables-on-one-page).

## Parameters

`shared_css: bool = True`  
Whether the table leaves the shared CSS to the page. `False` gives the table all of its CSS again, without the page's theme.

`theme: Theme | None = None`  
The [`Theme`](../reference/Theme.md#great_tables.Theme) that the page's shared CSS was made with (`shared_css(theme)`), if it was made with one. The table has that theme, unless it has one of its own from [opt_theme()](../reference/GT.opt_theme.md#great_tables.GT.opt_theme), and leaves the theme's CSS to the page too. Without `theme=`, the table is made for shared CSS with the built-in colors. A later call replaces the page's theme.

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Examples

A table with no theme and no options set has no CSS of its own, so its HTML has no `<style>` element:

``` python
from great_tables import GT, exibble

html = GT(exibble.head(2)).opt_shared_css().as_raw_html()
"<style>" in html
```

    False

See [`shared_css()`](../reference/shared_css.md#great_tables.shared_css) for the CSS that the page needs, and for a page whose shared CSS has a theme.
