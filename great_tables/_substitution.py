from __future__ import annotations

import numbers
import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from decimal import Decimal
from enum import Flag
from typing import TYPE_CHECKING, Any, Literal

from ._formats import fmt
from ._gt_data import FormatFns, FormatterSkipElement
from ._helpers import html
from ._locations import resolve_cols_c
from ._tbl_data import DataFrameLike, SelectExpr, is_na
from ._text import Text, _process_text
from ._utils import _held_as_float32, _is_bool, _is_float32, _with_other_types

if TYPE_CHECKING:
    from collections.abc import Callable

    from ._locations import RowSelectExpr
    from ._types import GTSelf


def _convert_missing(context: Literal["html"], el: str):
    """Convert el to a context specific representation."""

    # TODO: how is context passed? Could use a literal string (e.g. "html") for now?
    # TODO: detect if el has some kind of AsIs feature specified
    # which indicates it should not be converted

    # If a table row has all empty cells, they collapse. So add a single line break.
    # See https://stackoverflow.com/q/2789372/1144523
    if context == "html" and el == "":
        return "<br />"

    return el


def sub_missing(
    self: GTSelf,
    columns: SelectExpr = None,
    rows: RowSelectExpr = None,
    missing_text: str | Text | None = None,
) -> GTSelf:
    """
    Substitute missing values in the table body.

    Most real-world data has gaps, and a table should make clear where a value is missing without
    drawing too much attention to it. Left as they are, missing values are shown as `"None"` in the
    rendered table, which is rarely what we want readers to see. The
    [`sub_missing()`](`great_tables.GT.sub_missing`) method replaces the missing values in the
    targeted cells with other text, and by default that text is an em dash (`"—"`), a common way of
    marking a missing value in a table.

    Values count as missing when they are `None`, `NaN`, `NaT`, or `pd.NA`, which covers the missing
    values of Pandas and Polars DataFrames (including the null values and the `NaN` values of
    Polars float columns). Any other text can be given to `missing_text=`, like `"n/a"` or
    `"not measured"`, and the text is escaped for the output, so `"<n/a>"` is shown as it's written.
    For text with formatting, use the [`md()`](`great_tables.md`) or
    [`html()`](`great_tables.html`) helper functions (as in `missing_text=md("*n/a*")`).

    Like the other `sub_*()` methods, this is a substitution, which is applied after all of the
    `fmt_*()` formatters, no matter the order in which the methods are called. The formatters leave
    missing values as they are, so formatting a column with
    [`fmt_number()`](`great_tables.GT.fmt_number`) and calling `sub_missing()` on it gives formatted
    numbers alongside dashes. The [*Substituting Missing
    Values*](../user-guide/substituting-values.qmd#substituting-missing-values) section of the
    **User Guide** has more examples. To replace zeros instead, use
    [`sub_zero()`](`great_tables.GT.sub_zero`), and to replace any other particular values, use
    [`sub_values()`](`great_tables.GT.sub_values`).

    Parameters
    ----------
    columns
        The columns to target. Can either be a single column name or a series of column names
        provided in a list.
    rows
        In conjunction with `columns=`, we can specify which of their rows should be scanned for
        missing values. The default is all rows, resulting in all rows in all targeted columns being
        considered for this substitution. Alternatively, we can supply a row index, a list of row
        indices, a Narwhals expression such as `nw.col("x") > 0`, or (for Polars DataFrames) a
        Polars expression such as `pl.col("x") > 0`.
    missing_text
        The text to be used in place of missing values in the rendered table. We can optionally use
        the [`md()`](`great_tables.md`) or [`html()`](`great_tables.html`) helper functions to style
        the text as Markdown or to retain HTML elements in the text.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Compatibility of substitution with data values
    ----------------------------------------------
    [`sub_missing()`](`great_tables.GT.sub_missing`) is compatible with body cells of any type.
    Every targeted cell that holds a missing value is replaced, and all other cells keep their
    values (or the output of any formatter applied to them). When more than one substitution
    replaces the same cell, the one called last is used, so calling `sub_missing()` with
    `missing_text="A"` and then with `missing_text="B"` on the same columns gives `"B"`.

    Examples
    --------
    Using a subset of the `exibble` dataset, let's create a new table. The missing values in two
    selections of columns will be given different variations of replacement text (across two
    separate calls of `sub_missing()`).

    ```{python}
    from great_tables import GT, data, md, html
    import polars as pl
    import polars.selectors as cs

    exibble_mini = data.pl.exibble.drop("row", "group", "fctr").slice(4, 8)

    (
        GT(exibble_mini)
        .sub_missing(
            columns=["num", "char"],
            missing_text="missing"
        )
        .sub_missing(
            columns=cs.contains(("date", "time")) | cs.by_name("currency"),
            missing_text="nothing"
        )
    )
    ```
    """

    subber = SubMissing(self._tbl_data, missing_text)
    return fmt(self, fns=subber.format_fns(), columns=columns, rows=rows, is_substitution=True)


def sub_zero(
    self: GTSelf,
    columns: SelectExpr = None,
    rows: RowSelectExpr = None,
    zero_text: str = "nil",
) -> GTSelf:
    """
    Substitute zero values in the table body.

    In many tables a zero means that nothing was counted or measured, and a word or a symbol can
    say that more clearly than a column of `0.00` values does. The
    [`sub_zero()`](`great_tables.GT.sub_zero`) method replaces the zero values in the targeted cells
    with other text, which is `"nil"` by default. Other common choices are an en dash (`"–"`), a
    dot, or `"none"`, and any of these can be given to `zero_text=`.

    Only values that are exactly zero in the data are replaced (`0`, `0.0`, `-0.0`, and a `Decimal`
    zero like `Decimal("0.00")`), so a small value like `0.001` that is formatted as `"0.00"` is
    kept (to replace small values, use [`sub_small_vals()`](`great_tables.GT.sub_small_vals`)). The
    text is escaped for the output, and the [`md()`](`great_tables.md`) and
    [`html()`](`great_tables.html`) helper functions can be used for text with formatting.

    This is a substitution, so it's applied after all of the `fmt_*()` formatters, no matter the
    order in which the methods are called. In a column formatted with
    [`fmt_number()`](`great_tables.GT.fmt_number`), the zeros are replaced and every other value is
    formatted. The
    [*Substituting Zero Values*](../user-guide/substituting-values.qmd#substituting-zero-values)
    section of the **User Guide** has more examples, and missing values can be replaced with
    [`sub_missing()`](`great_tables.GT.sub_missing`).

    Parameters
    ----------
    columns
        The columns to target. Can either be a single column name or a series of column names
        provided in a list.
    rows
        In conjunction with `columns=`, we can specify which of their rows should be scanned for
        zeros. The default is all rows, resulting in all rows in all targeted columns being
        considered for this substitution. Alternatively, we can supply a row index, a list of row
        indices, a Narwhals expression such as `nw.col("x") > 0`, or (for Polars DataFrames) a
        Polars expression such as `pl.col("x") > 0`.
    zero_text
        The text to be used in place of zero values in the rendered table. We can optionally use the
        [`md()`](`great_tables.md`) or [`html()`](`great_tables.html`) functions to style the text
        as Markdown or to retain HTML elements in the text.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Compatibility of substitution with data values
    ----------------------------------------------
    [`sub_zero()`](`great_tables.GT.sub_zero`) is compatible with body cells that hold numbers
    (`int`, `float`, and `Decimal` values, as found in the integer, floating-point, and decimal
    columns of Pandas and Polars DataFrames). Any other types of body cells are left as they are.
    Boolean values aren't taken to be numbers, so `False` isn't replaced, and neither are numbers
    stored as strings (like `"0"`) or missing values. When more than one substitution replaces the
    same cell, the one called last is used.

    Examples
    --------
    Let's generate a simple table that contains an assortment of values that could potentially
    undergo some substitution via the `sub_zero()` method (i.e., there are two `0` values). The
    ordering of the [`fmt_scientific()`](`great_tables.GT.fmt_scientific`) and `sub_zero()` calls
    in the example below doesn't affect the final result since any `sub_*()` method won't interfere
    with the formatting of the table.

    ```{python}
    from great_tables import GT
    import polars as pl

    single_vals_df = pl.DataFrame(
        {
            "i": range(1, 8),
            "numbers": [2.75, 0, -3.2, 8, 1e-10, 0, 2.6e9]
        }
    )

    GT(single_vals_df).fmt_scientific(columns="numbers").sub_zero()
    ```
    """

    subber = SubZero(self._tbl_data, zero_text)
    return fmt(self, fns=subber.format_fns(), columns=columns, rows=rows, is_substitution=True)


class Substitution:
    """Base class for substitutions, with the replacement text rendered for each output context."""

    def substitute(self, x: Any, context: str) -> str | FormatterSkipElement:
        raise NotImplementedError

    def to_html(self, x: Any) -> str | FormatterSkipElement:
        return self.substitute(x, context="html")

    def to_latex(self, x: Any) -> str | FormatterSkipElement:
        return self.substitute(x, context="latex")

    def format_fns(self) -> FormatFns:
        return FormatFns(html=self.to_html, latex=self.to_latex, default=self.to_html)


@dataclass
class SubMissing(Substitution):
    dispatch_frame: DataFrameLike
    missing_text: str | Text | None

    def __post_init__(self):
        if self.missing_text is None:
            self.missing_text = html("&mdash;")

    def substitute(self, x: Any, context: str) -> str | FormatterSkipElement:
        if is_na(self.dispatch_frame, x):
            return _process_text(self.missing_text, context=context)

        return FormatterSkipElement()


@dataclass
class SubZero(Substitution):
    dispatch_frame: DataFrameLike
    zero_text: str | Text

    def substitute(self, x: Any, context: str) -> str | FormatterSkipElement:
        # Skip missing values first; comparing `pd.NA` with zero doesn't give a boolean
        if is_na(self.dispatch_frame, x):
            return FormatterSkipElement()

        # Only numeric values are zero; `False == 0` is true in Python, but a boolean isn't
        # replaced (see `_as_number()`)
        x = _as_number(x)

        if x is not None and x == 0:
            return _process_text(self.zero_text, context=context)

        return FormatterSkipElement()


def sub_small_vals(
    self: GTSelf,
    columns: SelectExpr = None,
    rows: RowSelectExpr = None,
    threshold: float = 0.01,
    small_pattern: str | None = None,
    sign: str = "+",
) -> GTSelf:
    """
    Substitute small values in the table body.

    When values are rounded for display, a very small value can end up looking like a zero, as when
    `0.0003` is formatted with two decimal places to give `"0.00"`. It's often better to say that
    the value is small but not zero, and the convention for this (seen in tables of p-values, for
    instance) is to write `"<0.01"` or `"<0.001"`. The
    [`sub_small_vals()`](`great_tables.GT.sub_small_vals`) method replaces the values that are
    smaller than a `threshold=` (`0.01` by default) with such text, so `0.0003` becomes `"<0.01"`.

    Only values strictly between zero and the threshold are replaced, which means that neither zero
    nor the threshold value itself is replaced (`0.01` is kept with the default threshold). To
    replace zeros, use [`sub_zero()`](`great_tables.GT.sub_zero`). By default only positive values
    are considered, and with `sign="-"` the small negative values (those between `-threshold` and
    zero) are replaced instead, giving `">-0.01"` for `-0.005`.

    The `small_pattern=` argument sets the replacement text, where `{x}` stands for the threshold
    value (written compactly, so `0.0001` gives `"1e-04"`). The default pattern is `"<{x}"` for
    positive values and `">-{x}"` for negative values, and a pattern like `"tiny (<{x})"` gives
    `"tiny (<0.01)"`. This is a substitution, so it's applied after all of the `fmt_*()` formatters,
    no matter the order in which the methods are called. The
    [*Substituting Small Values*](../user-guide/substituting-values.qmd#substituting-small-values)
    section of the **User Guide** has more examples. For values at the other end of the scale, use
    [`sub_large_vals()`](`great_tables.GT.sub_large_vals`).

    Parameters
    ----------
    columns
        The columns to target. Can either be a single column name or a series of column names
        provided in a list.
    rows
        In conjunction with `columns=`, we can specify which of their rows should be scanned for
        small values. The default is all rows, resulting in all rows in all targeted columns being
        considered for this substitution. Alternatively, we can supply a row index, a list of row
        indices, a Narwhals expression such as `nw.col("x") > 0`, or (for Polars DataFrames) a
        Polars expression such as `pl.col("x") > 0`.
    threshold
        The threshold value with which values should be considered small enough for replacement.
        Values strictly between zero and the threshold (or, with `sign="-"`, between the negative
        threshold and zero) are replaced. A negative threshold is taken as its absolute value.
    small_pattern
        The pattern text to be used in place of the suitably small values in the rendered table.
        The `{x}` placeholder within the pattern will be replaced with the threshold value
        (written compactly, e.g., `0.01` or `1e-04`). If not provided, the default is `"<{x}"` for
        positive values and `">-{x}"` for negative values.
    sign
        The sign of the numbers to be considered in the replacement. By default, we only consider
        positive values (`"+"`). The other option (`"-"`) can be used to consider only negative
        values.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Compatibility of substitution with data values
    ----------------------------------------------
    [`sub_small_vals()`](`great_tables.GT.sub_small_vals`) is compatible with body cells that hold
    numbers (`int`, `float`, and `Decimal` values, as found in the integer, floating-point, and
    decimal columns of Pandas and Polars DataFrames). Any other types of body cells are left as they
    are, including boolean values, numbers stored as strings (like `"0.001"`), and missing values.
    The pattern text is escaped for the output, so the `<` of the default pattern is shown as it's
    written in both HTML and LaTeX output. When more than one substitution replaces the same cell,
    the one called last is used.

    Examples
    --------
    Let's generate a simple, single-column table that contains an assortment of values that could
    potentially undergo some substitution via `sub_small_vals()`.

    ```{python}
    from great_tables import GT
    import polars as pl

    single_vals_df = pl.DataFrame(
        {
            "i": range(1, 8),
            "numbers": [0.0001, 0.001, 0.01, 0.1, 1.0, 10.0, 100.0]
        }
    )

    GT(single_vals_df).fmt_number(columns="numbers").sub_small_vals()
    ```

    We can also target small negative values by setting `sign="-"` and use a custom
    `small_pattern` to provide alternative replacement text.

    ```{python}
    from great_tables import GT
    import polars as pl

    neg_vals_df = pl.DataFrame(
        {
            "i": range(1, 6),
            "numbers": [-0.0001, -0.005, -0.05, -1.0, -100.0]
        }
    )

    (
        GT(neg_vals_df)
        .fmt_number(columns="numbers")
        .sub_small_vals(sign="-", threshold=0.01, small_pattern="~0")
    )
    ```
    """

    if sign not in ("+", "-"):
        raise ValueError('The `sign` option should be either "+" or "-".')

    threshold = abs(threshold)

    if small_pattern is None:
        small_pattern = "<{x}" if sign == "+" else ">-{x}"

    subber = SubSmallVals(threshold=threshold, small_pattern=small_pattern, sign=sign)
    return fmt(self, fns=subber.format_fns(), columns=columns, rows=rows, is_substitution=True)


def sub_large_vals(
    self: GTSelf,
    columns: SelectExpr = None,
    rows: RowSelectExpr = None,
    threshold: float = 1e12,
    large_pattern: str = ">={x}",
    sign: str = "+",
) -> GTSelf:
    """
    Substitute large values in the table body.

    Some values are too large to be shown usefully in a table, such as the readings past the upper
    limit of an instrument, or the outliers that would widen a column and make its other values hard
    to compare. The [`sub_large_vals()`](`great_tables.GT.sub_large_vals`) method replaces the
    values that are at least as large as a `threshold=` (`1e12` by default) with text that marks
    them as large, so that with `threshold=1000` the value `25000` becomes `"≥1000"`.

    The threshold value itself is replaced too, since the comparison includes it. By default only
    positive values are considered, and with `sign="-"` the large negative values (those at or below
    `-threshold`) are replaced instead, so `-25000` becomes `"≤−1000"` with `threshold=1000`.

    The `large_pattern=` argument sets the replacement text, where `{x}` stands for the threshold
    value (written compactly, so `100000` gives `"1e+05"` and `123456` stays as `"123456"`). The
    default pattern, `">={x}"`, is shown with a `≥` mark (or a `≤` mark and a minus sign with
    `sign="-"`), and a pattern like `"over {x}"` gives `"over 1000"`. This is a substitution, so
    it's applied after all of the `fmt_*()` formatters, no matter the order in which the methods are
    called. The
    [*Substituting Large Values*](../user-guide/substituting-values.qmd#substituting-large-values)
    section of the **User Guide** has more examples. For values at the other end of the scale, use
    [`sub_small_vals()`](`great_tables.GT.sub_small_vals`).

    Parameters
    ----------
    columns
        The columns to target. Can either be a single column name or a series of column names
        provided in a list.
    rows
        In conjunction with `columns=`, we can specify which of their rows should be scanned for
        large values. The default is all rows, resulting in all rows in all targeted columns being
        considered for this substitution. Alternatively, we can supply a row index, a list of row
        indices, a Narwhals expression such as `nw.col("x") > 0`, or (for Polars DataFrames) a
        Polars expression such as `pl.col("x") > 0`.
    threshold
        The threshold value with which values should be considered large enough for replacement.
        Values at or above the threshold (or, with `sign="-"`, at or below the negative threshold)
        are replaced. A negative threshold is taken as its absolute value.
    large_pattern
        The pattern text to be used in place of the suitably large values in the rendered table.
        The `{x}` placeholder within the pattern will be replaced with the threshold value
        (written compactly, e.g., `1e+12` or `1000`). The default pattern, `">={x}"`, is shown with
        a `≥` mark (e.g., `≥1e+12`).
    sign
        The sign of the numbers to be considered in the replacement. By default, we only consider
        positive values (`"+"`). The other option (`"-"`) can be used to consider only negative
        values. Note that when `sign="-"` and the default `large_pattern=">={x}"` is used, the
        output is shown with a `≤` mark and the negative threshold (e.g., `≤−1e+12`); in a custom
        pattern, `">="` is changed to `"<="`.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Compatibility of substitution with data values
    ----------------------------------------------
    [`sub_large_vals()`](`great_tables.GT.sub_large_vals`) is compatible with body cells that hold
    numbers (`int`, `float`, and `Decimal` values, as found in the integer, floating-point, and
    decimal columns of Pandas and Polars DataFrames). Any other types of body cells are left as they
    are, including boolean values, numbers stored as strings (like `"25000"`), and missing values.
    The `≥` and `≤` marks of the default pattern are written as `$\\geq$` and `$\\leq$` in LaTeX
    output, and the text of a custom pattern is escaped for the output. When more than one
    substitution replaces the same cell, the one called last is used.

    Examples
    --------
    Let's generate a simple, single-column table that contains an assortment of values that could
    potentially undergo some substitution via `sub_large_vals()`.

    ```{python}
    from great_tables import GT
    import polars as pl

    single_vals_df = pl.DataFrame(
        {
            "i": range(1, 8),
            "numbers": [0.0, 10.0, 1e8, 1e9, 1e10, 1e11, 1e12]
        }
    )

    GT(single_vals_df).fmt_number(columns="numbers").sub_large_vals(threshold=1e10)
    ```

    Large negative values can also be targeted with `sign="-"`. Notice that the default pattern is
    then shown with a `≤` mark and the negative threshold (here, `"≤−1000"`).

    ```{python}
    from great_tables import GT
    import polars as pl

    neg_vals_df = pl.DataFrame(
        {
            "i": range(1, 5),
            "numbers": [-10.0, -500.0, -1e6, -1e12]
        }
    )

    (
        GT(neg_vals_df)
        .fmt_number(columns="numbers")
        .sub_large_vals(threshold=1000, sign="-")
    )
    ```
    """

    if sign not in ("+", "-"):
        raise ValueError('The `sign` option should be either "+" or "-".')

    threshold = abs(threshold)

    subber = SubLargeVals(threshold=threshold, large_pattern=large_pattern, sign=sign)
    return fmt(self, fns=subber.format_fns(), columns=columns, rows=rows, is_substitution=True)


def sub_values(
    self: GTSelf,
    columns: SelectExpr = None,
    rows: RowSelectExpr = None,
    values: list[Any] | Any | None = None,
    pattern: str | None = None,
    fn: Callable[[Any], bool] | None = None,
    replacement: str | float | Text | None = None,
) -> GTSelf:
    """
    Substitute targeted values in the table body.

    Data often holds placeholder values that shouldn't be shown as they are, like a `-99` for an
    unrecorded reading, a code like `"NR"` for "not reported", or a sentinel date. The
    [`sub_values()`](`great_tables.GT.sub_values`) method replaces particular values in the
    targeted cells with a `replacement=` text, so `values=-99` with `replacement="n/a"` turns every
    `-99` into `"n/a"`. Where [`sub_missing()`](`great_tables.GT.sub_missing`) and
    [`sub_zero()`](`great_tables.GT.sub_zero`) each replace one kind of value, this method replaces
    whichever values we pick out, in one of three ways.

    With `values=`, a value (or a list of values) is compared with each cell's value in the data
    (before any formatting), so `values=[74, 500]` replaces `74`, `74.0`, and `500`, but not the
    string `"74"`. Booleans aren't taken to be numbers, so `values=1` doesn't replace `True`. With
    `pattern=`, a regular expression is searched for in string values, so `pattern="^NR"` replaces
    any text that starts with `"NR"` (numbers and other values that aren't strings are never matched
    by a pattern). For any other rule, `fn=` takes a function that gets each value and returns
    `True` for those that should be replaced, as in
    `fn=lambda x: isinstance(x, float) and x < 0` for the negative floats. If more than one of these
    is given, `fn=` is used over `pattern=`, and `pattern=` is used over `values=`.

    The replacement is converted to a string (so `replacement=0` gives `"0"`) and is escaped for the
    output. This is a substitution, so it's applied after all of the `fmt_*()` formatters, no matter
    the order in which the methods are called, and the values are always matched against the data
    rather than against the formatted text. The
    [*General Value Substitution*](../user-guide/substituting-values.qmd#general-value-substitution)
    section of the **User Guide** has more examples. To change the text of cells after they have
    been formatted (rather than replace values), use
    [`text_case_match()`](`great_tables.GT.text_case_match`) or
    [`text_replace()`](`great_tables.GT.text_replace`).

    Parameters
    ----------
    columns
        The columns to target. Can either be a single column name or a series of column names
        provided in a list.
    rows
        In conjunction with `columns=`, we can specify which of their rows should be targeted for
        substitution. The default is all rows, resulting in all rows in all targeted columns being
        considered for this substitution. Alternatively, we can supply a row index, a list of row
        indices, a Narwhals expression such as `nw.col("x") > 0`, or (for Polars DataFrames) a
        Polars expression such as `pl.col("x") > 0`.
    values
        The specific value or values that should be replaced with a `replacement` value. If
        `pattern` is also supplied then `values` will be ignored. Missing values (e.g., `None`,
        `NaN`, `pd.NA`) are never replaced, even when listed in `values`; use
        [`sub_missing()`](`great_tables.GT.sub_missing`) to replace them.
    pattern
        A regex pattern that can target solely those values in character-based columns. If `values`
        is also supplied, `pattern` will take precedence.
    fn
        A supplied function that operates on each cell value `x` and should return a boolean
        indicating whether that value should be replaced. It gets missing values (`NaN`, `NaT`,
        `pd.NA`) too, as `None`, so `fn=lambda x: x is None` targets them. A value for which `fn`
        raises a `TypeError` or `ValueError` isn't replaced. If either of `values` or `pattern` is
        also supplied, `fn` will take precedence.
    replacement
        The replacement value for any cell values matched by either `values`, `pattern`, or `fn`.
        Must be a string or numeric value. We can optionally use the [`md()`](`great_tables.md`) or
        [`html()`](`great_tables.html`) helper functions to style the text as Markdown or to retain
        HTML elements in the text.

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Compatibility of substitution with data values
    ----------------------------------------------
    [`sub_values()`](`great_tables.GT.sub_values`) is compatible with body cells of any type, since
    `values=` and `fn=` can match any value (`pattern=` only matches strings). Missing values
    (`None`, `NaN`, `NaT`, and `pd.NA`) are never matched by `values=` or `pattern=`, even when
    they are listed in `values=`, but they are given to an `fn=` function as `None`. A value for
    which the comparison or the function raises a `TypeError` or `ValueError` (like comparing a
    string with a number in `fn=lambda x: x > 10`) isn't replaced. When more than one substitution
    replaces the same cell, the one called last is used.

    Examples
    --------
    Let's create an input table with three columns containing an assortment of values that could
    potentially undergo some substitution via `sub_values()`.

    ```{python}
    from great_tables import GT
    import polars as pl

    tbl = pl.DataFrame(
        {
            "num_1": [-0.01, 74.0, None, 0.0, 500.0, 0.001, 84.3],
            "int_1": [1, -100000, 800, 5, None, 1, -32],
            "lett": ["A", "B", "C", "D", "E", "F", "G"],
        }
    )

    GT(tbl).sub_values(values=[74, 500], replacement="—")
    ```

    For the most flexibility, use the `fn` argument. The function you provide should accept a cell
    value and return a boolean indicating whether it should be replaced.

    ```{python}
    from great_tables import GT
    import polars as pl

    tbl = pl.DataFrame(
        {
            "num_1": [-0.01, 74.0, None, 0.0, 500.0, 0.001, 84.3],
            "int_1": [1, -100000, 800, 5, None, 1, -32],
            "lett": ["A", "B", "C", "D", "E", "F", "G"],
        }
    )

    (
        GT(tbl)
        .sub_values(
            fn=lambda x: isinstance(x, (int, float)) and x >= 0 and x < 50,
            replacement="small"
        )
    )
    ```
    """

    if values is None and pattern is None and fn is None:
        raise ValueError("One of `values`, `pattern`, or `fn` must be supplied to `sub_values()`.")

    if replacement is None:
        raise ValueError("A `replacement` value must be provided.")

    if fn is not None and not callable(fn):
        raise TypeError("A function must be provided to the `fn` argument.")

    subber = SubValues(
        self._tbl_data, values=values, pattern=pattern, fn=fn, replacement=replacement
    )
    result = fmt(self, fns=subber.format_fns(), columns=columns, rows=rows, is_substitution=True)

    # `float32` columns are also searched for the numbers they hold for `values=`
    if fn is None and pattern is None and (held := _held_as_float32(subber.values or [])):
        cols = resolve_cols_c(self, columns, excl_stub=False, excl_group=False)
        if float32_cols := [col for col in cols if _is_float32(self._tbl_data, col)]:
            fns = SubValues(self._tbl_data, held, None, None, replacement).format_fns()
            result = fmt(result, fns=fns, columns=float32_cols, rows=rows, is_substitution=True)

    return result


def _as_number(x: Any) -> float | None:
    """Get a cell value as a number for `sub_zero()`, `sub_small_vals()` and `sub_large_vals()`,
    or `None`.

    Real numbers (including NumPy scalars, e.g., from a pandas column) and `Decimal` values (e.g.,
    from a polars `Decimal` column) are numbers. Booleans aren't, whether Python `bool` (polars,
    PyArrow) or NumPy `bool_` (pandas), as in R gt where logical values aren't numeric.
    """

    if _is_bool(x):
        return None
    if isinstance(x, Decimal):
        return float(x)
    if isinstance(x, numbers.Real):
        return x
    return None


@dataclass
class SubSmallVals(Substitution):
    threshold: float
    small_pattern: str
    sign: str

    def substitute(self, x: Any, context: str) -> str | FormatterSkipElement:
        # Only operate on numeric values (see `_as_number()`)
        x = _as_number(x)
        if x is None:
            return FormatterSkipElement()

        # Skip NA/NaN values
        if x != x:  # NaN check
            return FormatterSkipElement()

        # Skip zero values
        if x == 0:
            return FormatterSkipElement()

        if self.sign == "+":
            # Value must be positive and less than threshold
            if x > 0 and x < self.threshold:
                return self._format_text(context)
        else:
            # Value must be negative and greater than -threshold (closer to zero)
            if x < 0 and x > -self.threshold:
                return self._format_text(context)

        return FormatterSkipElement()

    def _format_text(self, context: str) -> str:
        text = self.small_pattern.replace("{x}", _format_threshold(self.threshold))
        return _process_text(text, context=context)


@dataclass
class SubLargeVals(Substitution):
    threshold: float
    large_pattern: str
    sign: str

    def substitute(self, x: Any, context: str) -> str | FormatterSkipElement:
        # Only operate on numeric values (see `_as_number()`)
        x = _as_number(x)
        if x is None:
            return FormatterSkipElement()

        # Skip NA/NaN values
        if x != x:  # NaN check
            return FormatterSkipElement()

        if self.sign == "+":
            # Value must be >= threshold
            if x >= self.threshold:
                return self._format_text(context)
        else:
            # Value must be <= -threshold
            if x <= -self.threshold:
                return self._format_text(context)

        return FormatterSkipElement()

    def _format_text(self, context: str) -> str:
        pattern = self.large_pattern
        threshold = _format_threshold(self.threshold)

        # The default pattern is shown with a `≥` mark (or `≤` and a minus sign for `sign="-"`, e.g.
        # `≤−1e+12`), as in R gt; the mark is added after the text is processed so that its LaTeX
        # form (`$\geq$`) isn't escaped
        if pattern == ">={x}":
            if self.sign == "-":
                minus_mark = "-" if context == "latex" else "\u2212"
                return _context_inequality_mark("<=", context) + minus_mark + threshold
            return _context_inequality_mark(">=", context) + threshold

        # When sign is "-", flip ">=" to "<=" in a custom pattern
        if self.sign == "-":
            pattern = pattern.replace(">=", "<=")

        text = pattern.replace("{x}", threshold)
        return _process_text(text, context=context)


def _format_threshold(threshold: float) -> str:
    """Write a `sub_small_vals()` / `sub_large_vals()` threshold compactly (e.g., `1e+12`).

    As in R's default printing of numbers, exponent notation is used when it's shorter than fixed
    notation (`1e+12` rather than `1000000000000`), and fixed notation otherwise (`0.01`, `1000`,
    `123456789`). All of the threshold's significant digits are kept.
    """
    value = Decimal(repr(float(threshold))).normalize()
    n_digits = len(value.as_tuple().digits)

    fixed = format(value, "f")
    scientific = f"{float(threshold):.{n_digits - 1}e}"

    return scientific if len(scientific) < len(fixed) else fixed


def _context_inequality_mark(mark: str, context: str) -> str:
    """Get the `≥` / `≤` mark for `">="` / `"<="` in the output context."""
    if context == "latex":
        return "$\\geq$" if mark == ">=" else "$\\leq$"
    return "\u2265" if mark == ">=" else "\u2264"


@dataclass
class SubValues(Substitution):
    dispatch_frame: DataFrameLike
    values: list[Any] | Any | None
    pattern: str | None
    fn: Callable[[Any], bool] | None
    replacement: str | int | float | Text

    def __post_init__(self):
        if self.values is not None:
            values = self.values
            # As in `tab_style_body()`, the values can be in any iterable. A string is one value,
            # and so are a combined `enum.Flag`, a dict (a struct cell) and an array that isn't
            # one-dimensional (like a 0-d NumPy array)
            if (
                isinstance(values, (str, bytes, bytearray, Mapping, Flag))
                or not isinstance(values, Iterable)
                or getattr(values, "ndim", 1) != 1
            ):
                values = [values]
            self.values = _with_other_types(list(values))

    def substitute(self, x: Any, context: str) -> str | FormatterSkipElement:
        if self._is_match(x):
            replacement = self.replacement
            if not isinstance(replacement, Text):
                replacement = str(replacement)
            return _process_text(replacement, context=context)

        return FormatterSkipElement()

    def _is_match(self, x: Any) -> bool:
        # Priority: fn > pattern > values. As in R gt, `fn` also gets missing values (as None)
        if self.fn is not None:
            try:
                result = self.fn(None if is_na(self.dispatch_frame, x) else x)
                return bool(result)
            except (TypeError, ValueError):
                return False

        # Missing values (`None`, `NaN`, `pd.NA`, `NaT`) are never matched by `pattern` or `values`,
        # even when listed in `values`, as in R gt; `sub_missing()` replaces them
        if is_na(self.dispatch_frame, x):
            return False

        if self.pattern is not None:
            # Pattern matching only works on string values
            if not isinstance(x, str):
                return False
            return bool(re.search(self.pattern, x))

        if self.values is not None:
            for value in self.values:
                # `True == 1` in Python, but a boolean only matches a boolean
                if _is_bool(x) != _is_bool(value):
                    continue
                try:
                    is_equal = x == value
                    # An array-like cell is compared element-wise (`np.array([1]) == 1` gives
                    # `array([True])`), so it doesn't match a single value
                    if getattr(is_equal, "shape", ()) == () and bool(is_equal):
                        return True
                except (TypeError, ValueError):
                    continue
            return False

        return False
