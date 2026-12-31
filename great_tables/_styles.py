from __future__ import annotations

from dataclasses import dataclass, fields, replace
from typing import TYPE_CHECKING, Any, Literal, TypeAlias, Union

from ._helpers import GoogleFont, px
from ._tbl_data import NwExpr, PlExpr, TblData, _get_cell, eval_transform, is_na
from ._utils import _as_css_font_family_attr

if TYPE_CHECKING:
    from collections.abc import Callable

    from typing_extensions import Self

    from ._locations import Loc


# Cell Styles ==========================================================================
# TODO: stubbed out the styles in helpers.R as dataclasses while I was reading it,
# but have no worked on any runtime validation, etc..
ColumnExpr: TypeAlias = Union["FromColumn", PlExpr, NwExpr, "FromValues"]


@dataclass
class FromColumn:
    """Specify that a style value should be fetched from a column in the data.

    A style set with a single value gives every targeted cell the same look. Often, though, the
    look should differ by row: each country's row in its flag's color, a status column that says
    which rows to highlight, a size that grows with a value. With `from_column()`, a style takes
    its value for each cell from a column of the data, in the cell's row, so that
    `style.fill(color=from_column("color"))` gives each cell the color in the `color` column.

    It works for any argument of [`style.text()`](`great_tables.style.text`),
    [`style.fill()`](`great_tables.style.fill`) and
    [`style.borders()`](`great_tables.style.borders`), with the cells chosen by
    [`loc.body()`](`great_tables.loc.body`) (the other locations have no rows of data to take values
    from). The column can be hidden with [`cols_hide()`](`great_tables.GT.cols_hide`) and still be
    used, so the data can carry styling that isn't shown. The column's values are used as they are,
    unless `fn=` is given to turn each value into a style value (as with `fn=px` for sizes), which
    is how a missing value (given to `fn=` as `None`) can be given a style of its own. Without
    `fn=`, a missing value leaves that part of the style out of the cell (a missing color in
    [`style.borders()`](`great_tables.style.borders`) leaves the cell without a border).

    A Narwhals expression (like `nw.col("color")`, or one that works out the values) can be given
    instead, with any DataFrame, and so can a Polars expression with a Polars DataFrame. The images
    of [`fmt_image()`](`great_tables.GT.fmt_image`) and the plots of
    [`fmt_nanoplot()`](`great_tables.GT.fmt_nanoplot`) can also take their alternative text from a
    column with `from_column()`, in `alt=`. The User Guide has more on this in [Column-Based
    Styles](../user-guide/styling-the-table-body.qmd#column-based-styles).

    Parameters
    ----------
    column
        A column name in the data containing the styling information.
    na_value
        A single value to replace any NA values in the column (currently not supported).
    fn
        A callable applied to transform each value extracted from `column=`. In `tab_style()`, it
        gets a missing value (`NaN`, `NaT`, `pd.NA`) as `None`.

    Examples
    --------
    This example demonstrates styling the `"x"` column.

    Style the text color using the `"color"` column:

    ```{python}
    import pandas as pd
    import polars as pl
    from great_tables import GT, from_column, loc, style, px

    df = pd.DataFrame({"x": [15, 20], "color": ["red", "blue"]})

    (GT(df).tab_style(style=style.text(color=from_column("color")), locations=loc.body(columns=["x"])))
    ```

    With polars, you can pass expressions directly:

    ```{python}
    df_polars = pl.from_pandas(df)

    (
        GT(df_polars).tab_style(
            style=style.text(color=pl.col("color")), locations=loc.body(columns=["x"])
        )
    )
    ```

    A Narwhals expression does the same with any DataFrame, here the pandas one:

    ```{python}
    import narwhals as nw

    GT(df).tab_style(style=style.text(color=nw.col("color")), locations=loc.body(columns=["x"]))
    ```

    Style the text size using values from the `"x"` column, with the
    `px()` helper function as the `fn=` parameter:

    ```{python}
    (
        GT(df).tab_style(
            style=style.text(color=from_column("color"), size=from_column("x", fn=px)),
            locations=loc.body(columns=["x"]),
        )
    )
    ```
    """

    column: str
    # TODO: na_value currently unused
    na_value: Any | None = None
    fn: Callable[[Any], Any] | None = None


@dataclass
class FromValues:
    values: list[Any]
    expr: PlExpr | NwExpr | Callable[[TblData], Any] | None = None


# TODO: what goes into CellStyle?
@dataclass
class CellStyle:
    """A style specification.

    The `style.*()` classes, like [`style.fill()`](`great_tables.style.fill`), are styles, for the
    `style=` argument of [`tab_style()`](`great_tables.GT.tab_style`).
    """

    def _to_html_style(self) -> str:
        raise NotImplementedError  # pragma: no cover

    def _evaluate_expressions(self, data: TblData) -> Self:
        new_fields: dict[str, FromValues] = {}
        for field in fields(self):
            attr = getattr(self, field.name)
            if isinstance(attr, (PlExpr, NwExpr)) or callable(attr):
                col_res = eval_transform(data, attr)
                new_fields[field.name] = FromValues(expr=attr, values=col_res)

        if not new_fields:
            return self

        return replace(self, **new_fields)

    def _from_row(self, data: TblData, row: int) -> Self:
        """Return a new object with FromColumn replaced with values from row.

        Note that if no FromColumn fields are present, this returns the original object.
        """

        new_fields: dict[str, Any] = {}
        for field in fields(self):
            attr = getattr(self, field.name)
            if isinstance(attr, FromColumn):
                # TODO: could validate that the value fetched from data is allowed.
                # e.g. that color is a string, etc..
                raw = _get_cell(data, row, attr.column)
                val = None if is_na(data, raw) else raw

                new_fields[field.name] = val if attr.fn is None else attr.fn(val)
            elif isinstance(attr, FromValues):
                raw = attr.values[row]
                new_fields[field.name] = None if is_na(data, raw) else raw

        if not new_fields:
            return self

        return replace(self, **new_fields)

    def _raise_if_requires_data(self, loc: Loc) -> None:
        for field in fields(self):
            attr = getattr(self, field.name)
            if isinstance(attr, FromColumn):
                kind = "FromColumn"
            elif isinstance(attr, (PlExpr, NwExpr)):
                kind = "a column expression"
            elif callable(attr):
                kind = "a function"
            else:
                continue
            raise TypeError(
                f"Location type {type(loc)} cannot use {kind}."
                f"\n\nStyle type: {type(self)}"
                f"\nField with {kind}: {field.name}"
            )


@dataclass
class CellStyleCss(CellStyle):
    """A style specification for custom CSS rules.

    The other style classes cover the common CSS properties, but CSS has many more: letter
    spacing, small capitals, text shadows, padding, and so on. The `style.css()` class applies CSS
    declarations of your own to targeted cells, for use in the `style=` argument of
    [`tab_style()`](`great_tables.GT.tab_style`), with the cells chosen by its `locations=`.

    The `rule=` argument takes one or more CSS declarations, written as they would be in a `style`
    attribute, like `"letter-spacing: 0.05em; font-variant: small-caps;"`. It's added to the cells
    as it is, without being checked, so end each declaration with a semicolon (including the last,
    if other styles go with it in a list).

    For the properties they cover, [`style.text()`](`great_tables.style.text`),
    [`style.fill()`](`great_tables.style.fill`) and
    [`style.borders()`](`great_tables.style.borders`) are simpler, and can take their values from
    a column. To add CSS rules for the whole table (with selectors, hover effects and so on), use
    [`opt_css()`](`great_tables.GT.opt_css`). The User Guide has more on this in [Styling the
    Table Body](../user-guide/styling-the-table-body.qmd).

    Parameters
    ----------
    rule
        The CSS declarations to apply to the targeted cells, such as `"background-color: red;"` or
        `"font-size: 14px;"`. Each declaration should end with a semicolon.

    Returns
    -------
    CellStyleCss
        A CellStyleCss object, which is used for a `style=` argument if specifying a custom CSS
        rule.

    Examples
    --------
    Here, `style.css()` sets the `char` column's values in small capitals, a CSS property that
    [`style.text()`](`great_tables.style.text`) doesn't have.

    ```{python}
    from great_tables import GT, exibble, loc, style

    (
        GT(exibble[["num", "char", "fctr"]].head(4))
        .tab_style(
            style=style.css("font-variant: small-caps; letter-spacing: 0.05em;"),
            locations=loc.body(columns="char"),
        )
    )
    ```

    See [`GT.tab_style()`](`great_tables.GT.tab_style`) for more examples.
    """

    rule: str

    def _to_html_style(self) -> str:
        return self.rule


@dataclass
class CellStyleText(CellStyle):
    """A style specification for cell text.

    The text of a cell says as much through its look as through its words: bold for a total,
    italics for an estimate, a muted color for a value that matters less. The `style.text()` class
    sets how the text of targeted cells looks, for use in the `style=` argument of
    [`tab_style()`](`great_tables.GT.tab_style`), with the cells chosen by its `locations=`.

    It covers the text's color, font, size, alignment (horizontal and vertical), style, weight,
    stretch, decoration, case and white-space handling, and only the arguments that are given are
    set. Each is written as the matching CSS property, so the values are those CSS takes, and
    they aren't checked. A font from [`google_font()`](`great_tables.google_font`) also adds the
    import that loads it. Each argument can take its values from a column, with
    [`from_column()`](`great_tables.from_column`) (or, for a Polars DataFrame, a Polars
    expression), so that each targeted cell gets the value in its row.

    A text style can be combined with others by giving `tab_style()` a list, as in
    `[style.text(weight="bold"), style.fill("lightyellow")]`, and a text color given here takes
    the place of the one that [`style.fill()`](`great_tables.style.fill`) would choose. For a CSS
    property that isn't covered here, use [`style.css()`](`great_tables.style.css`), and to set the
    font of the whole table, use [`opt_table_font()`](`great_tables.GT.opt_table_font`). The User
    Guide has more on this in [Customizing
    Text](../user-guide/styling-the-table-body.qmd#customizing-text).

    Parameters
    ----------
    color
        The text color can be modified through the `color` argument. This can be any valid CSS color
        value, such as a hex code, a named color, or an RGB value.
    font
        The font family, as a CSS `font-family` value (e.g., `"Georgia, serif"`, where the names
        after the first are fallbacks), a Google Font from
        [`google_font()`](`great_tables.google_font`), or a list of font names and Google Fonts
        (e.g., a themed font stack from [`system_fonts()`](`great_tables.system_fonts`)), in order
        of preference.
    size
        The size of the font, as a CSS length (e.g., `"14px"`, which the
        [`px()`](`great_tables.px`) helper function gives for `px(14)`, or `"80%"`). We can also use
        one of the following absolute size keywords: `"xx-small"`, `"x-small"`, `"small"`,
        `"medium"`, `"large"`, `"x-large"`, or `"xx-large"`.
    align
        The text in a cell can be horizontally aligned though one of the following options:
        `"center"`, `"left"`, `"right"`, or `"justify"`.
    v_align
        The vertical alignment of the text in the cell can be modified through the options
        `"middle"`, `"top"`, or `"bottom"`.
    style
        Can be one of either `"normal"`, `"italic"`, or `"oblique"`.
    weight
        The weight of the font can be modified through a text-based option such as `"normal"`,
        `"bold"`, `"lighter"`, `"bolder"`, or, a numeric value between `1` and `1000`, inclusive.
        Note that only variable fonts may support the numeric mapping of weight.
    stretch
        Allows for text to either be condensed or expanded. We can use one of the following
        text-based keywords to describe the degree of condensation/expansion: `"ultra-condensed"`,
        `"extra-condensed"`, `"condensed"`, `"semi-condensed"`, `"normal"`, `"semi-expanded"`,
        `"expanded"`, `"extra-expanded"`, or `"ultra-expanded"`. Alternatively, we can supply
        percentage values from `0%` to `200%`, inclusive. Negative percentage values are not
        allowed.
    decorate
        Allows for text decoration effect to be applied. Here, we can use `"overline"`,
        `"line-through"`, or `"underline"`.
    transform
        Allows for the transformation of text. Options are `"uppercase"`, `"lowercase"`, or
        `"capitalize"`.
    whitespace
        A white-space preservation option. By default, runs of white-space will be collapsed into
        single spaces but several options exist to govern how white-space is collapsed and how lines
        might wrap at soft-wrap opportunities. The options are `"normal"`, `"nowrap"`, `"pre"`,
        `"pre-wrap"`, `"pre-line"`, and `"break-spaces"`.

    Returns
    -------
    CellStyleText
        A CellStyleText object, which is used for a `style=` argument if specifying any cell text
        properties.

    Examples
    --------
    Here, `style.text()` sets the `num` column's values in a bold, dark blue font, and the `char`
    column's values in italics, aligned to the right.

    ```{python}
    from great_tables import GT, exibble, loc, style

    (
        GT(exibble[["num", "char", "fctr"]].head(4))
        .tab_style(
            style=style.text(color="darkblue", weight="bold"),
            locations=loc.body(columns="num"),
        )
        .tab_style(
            style=style.text(style="italic", align="right"),
            locations=loc.body(columns="char"),
        )
    )
    ```

    See [`GT.tab_style()`](`great_tables.GT.tab_style`) for more examples.
    """

    color: str | ColumnExpr | None = None
    font: str | list[str | GoogleFont] | ColumnExpr | GoogleFont | None = None
    size: str | ColumnExpr | None = None
    align: Literal["center", "left", "right", "justify"] | ColumnExpr | None = None
    v_align: Literal["middle", "top", "bottom"] | ColumnExpr | None = None
    style: Literal["normal", "italic", "oblique"] | ColumnExpr | None = None
    weight: Literal["normal", "bold", "bolder", "lighter"] | ColumnExpr | None = None
    stretch: (
        Literal[
            "normal",
            "condensed",
            "ultra-condensed",
            "extra-condensed",
            "semi-condensed",
            "semi-expanded",
            "expanded",
            "extra-expanded",
            "ultra-expanded",
        ]
        | ColumnExpr
        | None
    ) = None
    decorate: (
        Literal["overline", "line-through", "underline", "underline overline"] | ColumnExpr | None
    ) = None
    transform: Literal["uppercase", "lowercase", "capitalize"] | ColumnExpr | None = None
    whitespace: (
        Literal["normal", "nowrap", "pre", "pre-wrap", "pre-line", "break-spaces"]
        | ColumnExpr
        | None
    ) = None

    def _to_html_style(self) -> str:
        # (An empty string, like `None`, gives no rule)
        rendered = ""

        if (color := self.color) not in (None, ""):
            rendered += f"color: {color};"

        if (font := self.font) not in (None, "", []):
            if isinstance(font, (str, FromColumn)):
                # Case where `font=` is a string or a FromColumn expression
                font_name = font
            elif isinstance(font, GoogleFont):
                # Case where `font=` is a GoogleFont
                font_name = font.get_font_name()
            elif isinstance(font, list) and all(isinstance(x, (str, GoogleFont)) for x in font):
                # Case where `font=` is a list of fonts (like a stack from `system_fonts()`), whose
                # names are quoted as CSS needs
                names = [x.get_font_name() if isinstance(x, GoogleFont) else x for x in font]
                font_name = _as_css_font_family_attr(names, value_only=True)
            else:
                # Case where font is of an invalid type
                raise ValueError(f"Invalid font type '{type(font)}' provided.")
            rendered += f"font-family: {font_name};"
        if self.size not in (None, ""):
            rendered += f"font-size: {self.size};"
        if self.align not in (None, ""):
            rendered += f"text-align: {self.align};"
        if self.v_align not in (None, ""):
            rendered += f"vertical-align: {self.v_align};"
        if self.style not in (None, ""):
            rendered += f"font-style: {self.style};"
        if self.weight not in (None, ""):
            rendered += f"font-weight: {self.weight};"
        if self.stretch not in (None, ""):
            rendered += f"font-stretch: {self.stretch};"
        if self.decorate not in (None, ""):
            rendered += f"text-decoration: {self.decorate};"
        if self.transform not in (None, ""):
            rendered += f"text-transform: {self.transform};"
        if self.whitespace not in (None, ""):
            rendered += f"white-space: {self.whitespace};"

        return rendered


@dataclass
class CellStyleFill(CellStyle):
    """A style specification for the background fill of targeted cells.

    A background color draws the eye: it can mark the rows that matter, set a column apart, or
    show what a value means (red for a loss, say). The `style.fill()` class gives targeted cells a
    background color, for use in the `style=` argument of
    [`tab_style()`](`great_tables.GT.tab_style`), with the cells chosen by its `locations=`.

    The `color=` argument takes any CSS color (a name like `"lightyellow"`, a hexadecimal code, or
    an `rgb()` value), or the colors in a column of the data, with
    [`from_column()`](`great_tables.from_column`) or a Narwhals or Polars expression, so that each
    cell gets the color in its row. Unless a text color is also set for the cells (with
    [`style.text()`](`great_tables.style.text`)), the text is given a light or a dark color to
    stand out against the fill, so that `"red"` gets light text and `"yellow"` dark text.

    A fill can be combined with other styles by giving `tab_style()` a list, as in
    `[style.fill("lightyellow"), style.text(weight="bold")]`. To color cells along a scale by their
    values, use [`data_color()`](`great_tables.GT.data_color`) instead, and to color whole parts
    of the table (like the column labels), use the background options of
    [`tab_options()`](`great_tables.GT.tab_options`). The User Guide has more on this in [Styling
    the Table Body](../user-guide/styling-the-table-body.qmd).

    Parameters
    ----------
    color
        The color to use for the cell background fill. This can be any valid CSS color value, such
        as a hex code, a named color, or an RGB value. It can also take its values from a column,
        with [`from_column()`](`great_tables.from_column`) (or, for a Polars DataFrame, a Polars
        expression), so that each targeted cell gets the color in its row.

    Returns
    -------
    CellStyleFill
        A CellStyleFill object, which is used for a `style=` argument if specifying a cell fill
        value.

    Examples
    --------
    Here, `style.fill()` gives the rows with a `num` value above `100` a light yellow background.

    ```{python}
    from great_tables import GT, exibble, loc, style

    (
        GT(exibble[["num", "char", "fctr"]].head(6))
        .tab_style(
            style=style.fill(color="lightyellow"),
            locations=loc.body(rows=lambda df: df["num"] > 100),
        )
    )
    ```

    The color can also come from a column of the data, with
    [`from_column()`](`great_tables.from_column`). Here, each `color` cell is filled with the color
    it names, and the `color` column is then hidden from the table.

    ```{python}
    import polars as pl
    from great_tables import GT, from_column, loc, style

    df = pl.DataFrame(
        {"fruit": ["apple", "banana", "plum"], "color": ["#F8C9C9", "#FFF3B0", "#D9C8F0"]}
    )

    (
        GT(df)
        .tab_style(
            style=style.fill(color=from_column("color")),
            locations=loc.body(columns="fruit"),
        )
        .cols_hide(columns="color")
    )
    ```

    See [`GT.tab_style()`](`great_tables.GT.tab_style`) for more examples.
    """

    color: str | ColumnExpr
    # alpha: float | None = None

    def _to_html_style(self) -> str:
        if self.color in (None, ""):
            return ""
        return f"background-color: {self.color};"


@dataclass
class _FillWithoutContrastText(CellStyleFill):
    """A fill from `data_color(autocolor_text=False)`: the table gives a cell with it no contrast
    text color, as it does other fills without a text color."""


@dataclass
class CellStyleBorders(CellStyle):
    """A style specification for cell borders.

    Lines can divide a table where its content changes: below a header row of data, between a
    group of columns and the next, or around a cell that needs attention. The `style.borders()`
    class draws lines on the sides of targeted cells, for use in the `style=` argument of
    [`tab_style()`](`great_tables.GT.tab_style`), with the cells chosen by its `locations=`.

    The `sides=` argument picks the sides, as `"top"`, `"bottom"`, `"left"`, `"right"` or a list of
    them, or `"all"` (the default) for all four; another side raises a `ValueError` when the table
    is rendered. The line is a solid, black, `1px` one unless `color=`, `style=` and `weight=` say
    otherwise, where a number for `weight=` is taken as pixels. Each of these can also take its
    values from a column, with [`from_column()`](`great_tables.from_column`) or a Polars
    expression.

    A line drawn this way is on the targeted cells only, so a line under a whole row needs
    `loc.body(rows=...)` (and, for the row label, [`loc.stub()`](`great_tables.loc.stub`) too).
    For the lines of the table's own parts (like the line under the column labels, or the
    outline), use the border options of [`tab_options()`](`great_tables.GT.tab_options`) or
    [`opt_table_outline()`](`great_tables.GT.opt_table_outline`). The User Guide has more on this
    in [Customizing Borders](../user-guide/styling-the-table-body.qmd#customizing-borders).

    Parameters
    ----------
    sides
        The border sides to be modified. Options include `"left"`, `"right"`, `"top"`, and
        `"bottom"`, or a list of them. For all borders surrounding the selected cells, we can use
        the `"all"` option (the default).
    color
        The border `color` can be defined with any valid CSS color value, such as a hex code, a
        named color, or an RGB value. The default `color` value is `"#000000"` (black).
    style
        The border `style` can be one of either `"solid"` (the default), `"dashed"`, `"dotted"`,
        `"hidden"`, or `"double"`.
    weight
        The thickness of the borders, as a CSS length (e.g., `"2px"`, which the
        [`px()`](`great_tables.px`) helper function gives for `px(2)`). The default value for
        `weight` is `"1px"` and higher values will become more visually prominent.

    Returns
    -------
    CellStyleBorders
        A CellStyleBorders object, which is used for a `style=` argument if specifying cell borders.

    Examples
    --------
    Here, `style.borders()` draws a thick red line below the third row, and dashed lines on either
    side of the `char` column's values.

    ```{python}
    from great_tables import GT, exibble, loc, style

    (
        GT(exibble[["num", "char", "fctr"]].head(5))
        .tab_style(
            style=style.borders(sides="bottom", color="red", weight="3px"),
            locations=loc.body(rows=[2]),
        )
        .tab_style(
            style=style.borders(sides=["left", "right"], style="dashed"),
            locations=loc.body(columns="char"),
        )
    )
    ```

    See [`GT.tab_style()`](`great_tables.GT.tab_style`) for more examples.
    """

    sides: (
        Literal["all", "top", "bottom", "left", "right"]
        | list[Literal["all", "top", "bottom", "left", "right"]]
    ) = "all"
    color: str | ColumnExpr = "#000000"
    style: str | ColumnExpr = "solid"
    weight: str | ColumnExpr = "1px"

    def _to_html_style(self) -> str:
        # If sides is an empty list, return an empty string
        if isinstance(self.sides, list) and not self.sides:
            return ""

        # Normalize string sides into a local list so shared style instances are not mutated
        sides = [self.sides] if isinstance(self.sides, str) else self.sides

        # If 'all' is provided then call the function recursively with all sides
        if "all" in sides:
            return CellStyleBorders(
                sides=["top", "bottom", "left", "right"],
                color=self.color,
                style=self.style,
                weight=self.weight,
            )._to_html_style()

        weight = self.weight
        if isinstance(weight, int):
            weight = px(weight)

        color = self.color
        style = self.style
        if color in (None, "") or style in (None, "") or weight in (None, ""):
            return ""

        border_css_list: list[str] = []
        for side in sides:
            if side not in ("top", "bottom", "left", "right"):
                raise ValueError(f"Invalid side '{side}' provided.")
            border_css_list.append(f"border-{side}: {weight} {style} {color};")

        border_css = "".join(border_css_list)
        return border_css
