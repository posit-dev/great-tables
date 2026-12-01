from __future__ import annotations

from typing import TYPE_CHECKING

from ._render import infer_render_env_defaults
from ._scss import shared_stylesheet
from ._theme import Theme

if TYPE_CHECKING:
    from ._types import GTSelf


class SharedCSS:
    """
    The CSS that tables made with `opt_shared_css()` share, as `shared_css()` gives it.

    As a string it is the CSS itself. Displayed in a notebook, or put in a template that takes what
    has an `__html__()` as HTML, it is a `<style>` element with that CSS.
    """

    def __init__(self, theme: Theme | None = None, all_important: bool | None = None) -> None:
        self.theme = theme
        self.all_important = all_important

    def __str__(self) -> str:
        return shared_stylesheet(self.theme, all_important=bool(self.all_important))

    def _repr_html_(self) -> str:
        # (As with a table's own CSS: marked important where the environment needs it to be)
        all_important = self.all_important
        if all_important is None:
            all_important = infer_render_env_defaults()["all_important"]

        return f"<style>\n{shared_stylesheet(self.theme, all_important=all_important)}\n</style>"

    def __html__(self) -> str:
        return self._repr_html_()


def _check_theme(theme: object) -> None:
    if theme is not None and not isinstance(theme, Theme):
        raise TypeError(f"`theme=` must be a `Theme` or `None`, not {type(theme).__name__}.")


def shared_css(theme: Theme | None = None, all_important: bool | None = None) -> SharedCSS:
    """
    The CSS shared by the tables of a page, for the page to have once.

    Each table normally comes with all of its CSS, most of which is the same for every table. On a
    page with many tables, give the page this CSS once and make each table with
    [`opt_shared_css()`](`great_tables.GT.opt_shared_css`): such a table then has only the CSS that
    is its own (none, for a table with no theme and no options set).

    The shared CSS has the rules for every table and the built-in light and dark colors, or those
    of a `theme=` for the page's tables. What a table sets itself (a theme with `opt_theme()`,
    options with `tab_options()`) stays with that table and takes precedence, wherever the shared
    CSS is on the page.

    Parameters
    ----------
    theme
        A [`Theme`](`great_tables.Theme`) for the page's tables, which the shared CSS then has once.
        Give each table the same theme, as `opt_shared_css(theme=)`: it then has that theme, and
        none of the theme's CSS.
    all_important
        Whether each declaration in the rules is marked `!important`. By default (`None`) they are
        only when the CSS is displayed in an environment that needs them to be (VS Code, where the
        notebook's own CSS would otherwise restyle the tables), and not in the CSS as a string.

    Returns
    -------
    SharedCSS
        The CSS. As a string (`str()`) it is the CSS itself, for a `.css` file or a `<style>`
        element. Displayed in a notebook it is a `<style>` element, as it is in a template that
        takes what has an `__html__()` as HTML (Jinja, FastHTML).

    Examples
    --------
    In a notebook, display the shared CSS once (its cell must keep its output) and make each table
    with `opt_shared_css()`:

    ```python
    from great_tables import GT, exibble, shared_css

    shared_css()
    ```

    ```python
    GT(exibble).opt_shared_css()
    ```

    On a page you write yourself, put the CSS in the `<head>` and the tables in the `<body>`:

    ```{python}
    from great_tables import GT, exibble, shared_css

    tables = [GT(exibble.head(n)).opt_shared_css().as_raw_html() for n in (2, 3)]
    page = f"<html><head><style>{shared_css()}</style></head><body>{''.join(tables)}</body></html>"
    ```

    The two tables together have a small part of the CSS that either would have alone:

    ```{python}
    len("".join(tables)), len(GT(exibble.head(2)).as_raw_html())
    ```

    With a theme for the page, the shared CSS has the theme and the tables have none of it:

    ```{python}
    from great_tables import Theme

    theme = Theme(border="#CC3333", data_row_padding="2px", dark=Theme(background="#101418"))

    css = str(shared_css(theme))
    html = GT(exibble.head(2)).opt_shared_css(theme=theme).as_raw_html()

    "--gt-color-border: #CC3333" in css, "<style>" in html
    ```
    """
    _check_theme(theme)

    return SharedCSS(theme=theme, all_important=all_important)


def opt_shared_css(self: GTSelf, shared_css: bool = True, theme: Theme | None = None) -> GTSelf:
    """
    Leave the CSS that every table has to the page.

    A table normally comes with all of its CSS. With `opt_shared_css()`, the table has only the CSS
    that is its own (its theme, the options set for it, the CSS added with `opt_css()`), and the
    page must have the rest once, as [`shared_css()`](`great_tables.shared_css`) gives it. This is
    for a page with many tables, where the CSS would otherwise be repeated for each of them.

    Without the shared CSS on the page, the table is shown unstyled. Where the table's HTML has to
    work alone, the option is ignored and the table has all of its CSS: a page that the table makes
    (`as_raw_html(make_page=True)`, `show()` in a browser), inlined CSS
    (`as_raw_html(inline_css=True)`), and images (`gtsave()`).

    Parameters
    ----------
    shared_css
        Whether the table leaves the shared CSS to the page. `False` gives the table all of its CSS
        again.
    theme
        The [`Theme`](`great_tables.Theme`) that the page's shared CSS was made with
        (`shared_css(theme)`), if it was made with one. The table has that theme, unless it has
        one of its own from `opt_theme()`, and leaves the theme's CSS to the page too. Without
        `theme=`, the table is made for shared CSS with the built-in colors.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Examples
    --------
    A table with no theme and no options set has no CSS of its own, so its HTML has no `<style>`
    element:

    ```{python}
    from great_tables import GT, exibble

    html = GT(exibble.head(2)).opt_shared_css().as_raw_html()
    "<style>" in html
    ```

    See [`shared_css()`](`great_tables.shared_css`) for the CSS that the page needs, and for a
    page whose shared CSS has a theme.
    """
    _check_theme(theme)

    return self._replace(
        _shared_css=shared_css,
        _shared_theme=theme,
        _theme=self._theme if self._theme is not None else theme,
    )
