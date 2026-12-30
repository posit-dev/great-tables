from __future__ import annotations

from contextvars import ContextVar
from decimal import Decimal
from functools import partial, wraps
from typing import (
    TYPE_CHECKING,
    Any,
    Concatenate,
    Literal,
    ParamSpec,
    Protocol,
    TypeAlias,
    cast,
    overload,
)

from ._formats import (
    _fmt_bytes_formatter,
    _fmt_chem_formatter,
    _fmt_currency_formatter,
    _fmt_date_formatter,
    _fmt_datetime_formatter,
    _fmt_duration_formatter,
    _fmt_email_formatter,
    _fmt_engineering_formatter,
    _fmt_fraction_formatter,
    _fmt_image_formatter,
    _fmt_index_formatter,
    _fmt_integer_formatter,
    _fmt_markdown_formatter,
    _fmt_number_formatter,
    _fmt_number_si_formatter,
    _fmt_partsper_formatter,
    _fmt_percent_formatter,
    _fmt_roman_formatter,
    _fmt_scientific_formatter,
    _fmt_time_formatter,
    _fmt_url_formatter,
    _is_date,
    _is_datetime,
    _is_duration,
    _is_number,
    _is_str,
    _is_time,
)
from ._gt_data import FormatterSkipElement, FramelessData
from ._tbl_data import NwSeries, PdDataFrame, PdSeries, PlExpr, SeriesLike, is_na, to_list
from ._text import _process_text

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from ._formats import DateStyle, NumberSystem, TimeStyle
    from ._gt_data import ScaleBy
    from ._text import BaseText


X: TypeAlias = "Any | list[Any] | SeriesLike | PlExpr"


# decorator for dispatching Polars expressions ----

P = ParamSpec("P")


# The output context that the `vals.fmt_*()` functions format for. It's "html" except while Great
# Tables formats summary row values for LaTeX output (see `_summary_value_latex()`)
_VALS_CONTEXT: ContextVar[str] = ContextVar("great_tables_vals_context", default="html")


def _is_vals_formatter(fn: Any) -> bool:
    """Whether `fn` is one of the `vals.fmt_*()` functions (possibly wrapped in a `partial`)."""
    while isinstance(fn, partial):
        fn = fn.func
    return getattr(fn, "__module__", None) == __name__


class _Expressive(Protocol[P]):
    """A `vals.fmt_*()` function: a Polars expression gives an expression, other data a list."""

    @overload
    def __call__(self, data: PlExpr, /, *args: P.args, **kwargs: P.kwargs) -> PlExpr: ...

    @overload
    def __call__(self, data: X, /, *args: P.args, **kwargs: P.kwargs) -> list[str]: ...


def expressive(
    func: Callable[Concatenate[X, P], list[str]],
) -> _Expressive[P]:
    @wraps(func)
    def wrapper(data: X, *args: P.args, **kwargs: P.kwargs) -> list[str]:
        return func(data, *args, **kwargs)

    # (The checkers can't tell that the type of the result follows from the type of `data`)
    return cast("_Expressive[P]", wrapper)


# everything else ----


def _frameless(x: X) -> tuple[FramelessData, list[Any] | PlExpr]:
    """
    The values of `x` to format (a single value is a list of one, and a Polars expression stays as
    it is) and a stand-in for the table that the formatters take. A Pandas Series has missing values
    of its own (like `pd.NaT`), so its stand-in has an (empty) Pandas DataFrame for telling them.
    """
    if isinstance(x, NwSeries):
        x = x.to_native()
    x = _array_to_list(x)
    if isinstance(x, PdSeries):
        return FramelessData(x.iloc[:0].to_frame()), to_list(x)
    if isinstance(x, SeriesLike):
        return FramelessData(), to_list(x)
    if isinstance(x, PlExpr):
        return FramelessData(), x
    if isinstance(x, (list, tuple)):
        return FramelessData(), list(x)
    return FramelessData(), [x]


def _format_values(
    values: list[Any] | PlExpr,
    data: FramelessData,
    pf_format: Callable[..., Any],
    compat: Callable[[Any], bool] | None = None,
) -> list[str]:
    """
    Format values as the cells of a table's column are formatted, giving the text of each as the
    table's body has it: a value that `compat` doesn't accept is left unformatted (but escaped for
    the output context), and a missing value is given as the text of one.

    A Polars expression gives an expression, which formats every value with the same `pf_format`.
    """
    if isinstance(values, PlExpr):
        from polars import String

        def format_value(x: Any) -> str:
            _, x_values = _frameless(x)
            return _format_values(x_values, data, pf_format, compat).pop()

        # (`expressive()` gives the type of this result)
        return cast("list[str]", values.map_elements(format_value, return_dtype=String))

    context = _VALS_CONTEXT.get()
    tbl_data = data._tbl_data

    formatted: list[str] = []
    for value in values:
        # As in `fmt_by_context()`, missing values are given to the formatter, which handles them
        if compat is None or is_na(tbl_data, value) or compat(value):
            result = pf_format(value, context=context)
        else:
            result = FormatterSkipElement()

        # An unformatted missing value stays as the body's own missing value (a null)
        if isinstance(result, FormatterSkipElement):
            result = None if is_na(tbl_data, value) else _process_text(str(value), context=context)

        formatted.append(_missing_text(result, data) if is_na(tbl_data, result) else str(result))

    return formatted


def _missing_text(x: Any, data: FramelessData) -> str:
    """
    The text of a missing value in a table's body: a Pandas DataFrame's is `<NA>`, and any other
    table's is `None` (or `NaN` for a float or `Decimal` NaN).
    """
    if isinstance(data._tbl_data, PdDataFrame):
        return "<NA>"
    # (A missing float or `Decimal` is a NaN)
    return "NaN" if isinstance(x, (float, Decimal)) else str(x)


def _array_to_list(x: Any) -> Any:
    """
    A one-dimensional NumPy array, Pandas Index or Pandas array (as `Series.unique()` can give) as a
    list of its values. Anything else is returned as it is.
    """
    from narwhals.stable.v2.dependencies import get_numpy, get_pandas

    numpy, pandas = get_numpy(), get_pandas()  # None unless the user already imported them

    if numpy is not None and isinstance(x, numpy.ndarray) and x.ndim == 1:
        # `tolist()` gives nanoseconds as integers, so such dates and durations are first taken to
        # microseconds, which Python's `datetime` and `timedelta` hold
        if x.dtype.kind in "Mm" and numpy.datetime_data(x.dtype)[0] in ("ns", "ps", "fs", "as"):
            x = x.astype(f"{x.dtype.kind}8[us]")
        return x.tolist()

    if pandas is not None and isinstance(x, (pandas.Index, pandas.api.extensions.ExtensionArray)):
        return x.tolist()

    return x


@expressive
def val_fmt_number(
    x: X,
    decimals: int = 2,
    n_sigfig: int | None = None,
    drop_trailing_zeros: bool = False,
    drop_trailing_dec_mark: bool = True,
    use_seps: bool = True,
    accounting: bool = False,
    scale_by: ScaleBy = 1,
    compact: bool = False,
    pattern: str = "{x}",
    sep_mark: str = ",",
    dec_mark: str = ".",
    force_sign: bool = False,
    min_sep_threshold: int = 1,
    locale: str | None = None,
    system: NumberSystem = "intl",
) -> list[str]:
    """
    Format numeric values.

    A number worked out in code often has to appear in text: a total in a table's title, a mean in a
    source note, a value in a label. Python's own formatting can round a number and add commas, but
    not group its digits the way a locale does, or shorten it to `1.23M`. The `vals.fmt_number()`
    function formats numbers as a table's cells are formatted, and gives them back as strings, so
    that `vals.fmt_number(1234.5)` is `["1,234.50"]`.

    With numeric values in a list, we can perform number-based formatting so that the values are
    rendered with some level of precision. The following major options are available:

    - decimals: choice of the number of decimal places, option to drop trailing zeros, and a choice
    of the decimal symbol
    - digit grouping separators: options to enable/disable digit separators and provide a choice of
    separator symbol
    - scaling: we can choose to scale targeted values by a multiplier value
    - large-number suffixing: larger figures (thousands, millions, etc.) can be autoscaled and
    decorated with the appropriate suffixes
    - pattern: option to use a text pattern for decoration of the formatted values
    - locale-based formatting: providing a locale ID will result in number formatting specific to
    the chosen locale

    Like the other `vals.fmt_*()` functions, `vals.fmt_number()` takes a single value, a list of
    values, or a Pandas or Polars Series, and returns a list of strings, one for each value. Given a
    Polars expression, it returns an expression that formats the values (as in
    `df.with_columns(vals.fmt_number(pl.col("x")))`).

    The [`fmt_number()`](`great_tables.GT.fmt_number`) method formats the cells of a table's columns
    in the same way, and says more about the options. Given as `fmt=` to
    [`summary_rows()`](`great_tables.GT.summary_rows`) or
    [`grand_summary_rows()`](`great_tables.GT.grand_summary_rows`), `vals.fmt_number` formats the
    values of summary rows. The User Guide has more on this in [Formatting Values Outside a
    Table](../user-guide/formatting-values.qmd#formatting-values-outside-a-table).

    Parameters
    ----------
    x
        A list of values to be formatted.
    decimals
        The `decimals` values corresponds to the exact number of decimal places to use. A value such
        as `2.34` can, for example, be formatted with `0` decimal places and it would result in
        `"2"`. With `4` decimal places, the formatted value becomes `"2.3400"`. The trailing zeros
        can be removed with `drop_trailing_zeros=True`. If you always need `decimals = 0`, the
        [`vals.fmt_integer()`](`great_tables.vals.fmt_integer`) function should be
        considered.
    n_sigfig
        An option to format numbers to *n* significant figures. By default, this is `None` and thus
        number values will be formatted according to the number of decimal places set via
        `decimals`. If opting to format according to the rules of significant figures, `n_sigfig`
        must be a number greater than or equal to `1`. Any values passed to the `decimals` and
        `drop_trailing_zeros` arguments will be ignored.
    drop_trailing_zeros
        A boolean value that allows for removal of trailing zeros (those redundant zeros after the
        decimal mark).
    drop_trailing_dec_mark
        A boolean value that determines whether decimal marks should always appear even if there are
        no decimal digits to display after formatting (e.g., `23` becomes `23.` if `False`). By
        default trailing decimal marks are not shown.
    use_seps
        The `use_seps` option allows for the use of digit group separators. The type of digit group
        separator is set by `sep_mark` and overridden if a locale ID is provided to `locale`. This
        setting is `True` by default.
    accounting
        An option to use accounting style for values. Normally, negative values will be shown with a
        minus sign but using accounting style will instead put any negative values in parentheses.
    scale_by
        All numeric values will be multiplied by the `scale_by` value before undergoing formatting.
        Since the `default` value is `1`, no values will be changed unless a different multiplier
        value is supplied.
    compact
        A boolean value that allows for compact formatting of numeric values. Values will be scaled
        and decorated with the appropriate suffixes (e.g., `1230` becomes `1.23K`, and `1230000`
        becomes `1.23M`). The `compact` option is `False` by default. With `system="ind"`, values
        are expressed in lakhs and crores instead (e.g., `1234567` becomes `12.35 Lac`).
    pattern
        A formatting pattern that allows for decoration of the formatted value. The formatted value
        is represented by the `{x}` (which can be used multiple times, if needed) and all other
        characters will be interpreted as string literals.
    sep_mark
        The string to use as a separator between groups of digits. For example, using `sep_mark=","`
        with a value of `1000` would result in a formatted value of `"1,000"`. This argument is
        ignored if a `locale` is supplied (i.e., is not `None`).
    dec_mark
        The string to be used as the decimal mark. For example, using `dec_mark=","` with the value
        `0.152` would result in a formatted value of `"0,152"`). This argument is ignored if a
        `locale` is supplied (i.e., is not `None`).
    force_sign
        Should the positive sign be shown for positive values (effectively showing a sign for all
        values except zero)? If so, use `True` for this option. The default is `False`, where only
        negative numbers will display a minus sign.
    min_sep_threshold
        The minimum number of digits in the integer part of a number for digit grouping
        separators to be used. The default of `1` uses separators from 4-digit numbers onward
        (e.g., `1,000`), `2` starts at 5-digit numbers (`10,000`), and `3` starts at 6-digit
        numbers (`100,000`). When a `locale=` value is provided, the locale's own minimum grouping
        digits value is used instead (it's `2` for locales like `"es"` and `"pl"`).
    locale
        An optional locale identifier that can be used for formatting values according the locale's
        rules. Examples include `"en"` for English (United States) and `"fr"` for French (France).
    system
        The numbering system to use for digit grouping. The international numbering system
        (`"intl"`, the default) always separates groups of three digits (e.g., `"1,234,567"`). The
        Indian numbering system (`"ind"`) separates the last three digits and then groups of two,
        which correspond to thousands, lakhs, crores, and higher quantities (e.g., `"12,34,567"`).
        The separator itself is still set by `sep_mark=` (or the locale) and can be turned off with
        `use_seps=False`.


    Returns
    -------
    list[str]
        A list of formatted values is returned.

    Examples
    --------
    ```{python}
    from great_tables import vals

    vals.fmt_number([0.325, 777000], decimals=2)
    ```
    """

    data, values = _frameless(x)

    pf_format = _fmt_number_formatter(
        data,
        decimals=decimals,
        n_sigfig=n_sigfig,
        drop_trailing_zeros=drop_trailing_zeros,
        drop_trailing_dec_mark=drop_trailing_dec_mark,
        use_seps=use_seps,
        accounting=accounting,
        scale_by=scale_by,
        compact=compact,
        pattern=pattern,
        sep_mark=sep_mark,
        dec_mark=dec_mark,
        force_sign=force_sign,
        min_sep_threshold=min_sep_threshold,
        locale=locale,
        system=system,
    )

    return _format_values(values, data, pf_format, compat=_is_number)


@expressive
def val_fmt_integer(
    x: X,
    use_seps: bool = True,
    accounting: bool = False,
    scale_by: ScaleBy = 1,
    compact: bool = False,
    pattern: str = "{x}",
    sep_mark: str = ",",
    force_sign: bool = False,
    min_sep_threshold: int = 1,
    locale: str | None = None,
    system: NumberSystem = "intl",
) -> list[str]:
    """
    Format values as integers.

    A count or a whole-number total often has to appear in text, like a title that says how many
    rows a table has. The `vals.fmt_integer()` function formats numbers as integers, rounding them
    as needed and grouping their digits, and gives them back as strings, so that
    `vals.fmt_integer(56789.2)` is `["56,789"]`.

    With numeric values in a list, we can perform number-based formatting so that the input values
    are always rendered as integer values. We can have fine control over integer formatting
    with the following options:

    - digit grouping separators: options to enable/disable digit separators and provide a choice of
    separator symbol
    - scaling: we can choose to scale targeted values by a multiplier value
    - large-number suffixing: larger figures (thousands, millions, etc.) can be autoscaled and
    decorated with the appropriate suffixes
    - pattern: option to use a text pattern for decoration of the formatted values
    - locale-based formatting: providing a locale ID will result in number formatting specific to
    the chosen locale

    Like the other `vals.fmt_*()` functions, `vals.fmt_integer()` takes a single value, a list of
    values, or a Pandas or Polars Series, and returns a list of strings, one for each value. Given a
    Polars expression, it returns an expression that formats the values (as in
    `df.with_columns(vals.fmt_integer(pl.col("x")))`).

    The [`fmt_integer()`](`great_tables.GT.fmt_integer`) method formats the cells of a table's
    columns in the same way, and says more about the options. Given as `fmt=` to
    [`summary_rows()`](`great_tables.GT.summary_rows`) or
    [`grand_summary_rows()`](`great_tables.GT.grand_summary_rows`), `vals.fmt_integer` formats the
    values of summary rows. The User Guide has more on this in [Formatting Values Outside a
    Table](../user-guide/formatting-values.qmd#formatting-values-outside-a-table).

    Parameters
    ----------
    x
        A list of values to be formatted.
    use_seps
        The `use_seps` option allows for the use of digit group separators. The type of digit group
        separator is set by `sep_mark` and overridden if a locale ID is provided to `locale`. This
        setting is `True` by default.
    accounting
        An option to use accounting style for values. Normally, negative values will be shown with a
        minus sign but using accounting style will instead put any negative values in parentheses.
    scale_by
        All numeric values will be multiplied by the `scale_by` value before undergoing formatting.
        Since the `default` value is `1`, no values will be changed unless a different multiplier
        value is supplied.
    compact
        A boolean value that allows for compact formatting of numeric values. Values will be scaled
        and decorated with the appropriate suffixes (e.g., `1230` becomes `1K`, and `1230000`
        becomes `1M`). The `compact` option is `False` by default. With `system="ind"`, values are
        expressed in lakhs and crores instead (e.g., `1234567` becomes `12 Lac`).
    pattern
        A formatting pattern that allows for decoration of the formatted value. The formatted value
        is represented by the `{x}` (which can be used multiple times, if needed) and all other
        characters will be interpreted as string literals.
    sep_mark
        The string to use as a separator between groups of digits. For example, using `sep_mark=","`
        with a value of `1000` would result in a formatted value of `"1,000"`. This argument is
        ignored if a `locale` is supplied (i.e., is not `None`).
    force_sign
        Should the positive sign be shown for positive values (effectively showing a sign for all
        values except zero)? If so, use `True` for this option. The default is `False`, where only
        negative numbers will display a minus sign.
    min_sep_threshold
        The minimum number of digits in the integer part of a number for digit grouping
        separators to be used. The default of `1` uses separators from 4-digit numbers onward
        (e.g., `1,000`), `2` starts at 5-digit numbers (`10,000`), and `3` starts at 6-digit
        numbers (`100,000`). When a `locale=` value is provided, the locale's own minimum grouping
        digits value is used instead (it's `2` for locales like `"es"` and `"pl"`).
    locale
        An optional locale identifier that can be used for formatting values according the locale's
        rules. Examples include `"en"` for English (United States) and `"fr"` for French (France).
    system
        The numbering system to use for digit grouping. The international numbering system
        (`"intl"`, the default) always separates groups of three digits (e.g., `"1,234,567"`). The
        Indian numbering system (`"ind"`) separates the last three digits and then groups of two,
        which correspond to thousands, lakhs, crores, and higher quantities (e.g., `"12,34,567"`).
        The separator itself is still set by `sep_mark=` (or the locale) and can be turned off with
        `use_seps=False`.


    Returns
    -------
    list[str]
        A list of formatted values is returned.

    Examples
    --------
    ```{python}
    from great_tables import vals

    vals.fmt_integer([100000.1, 2000000000.2], use_seps=False)
    ```
    """

    data, values = _frameless(x)

    pf_format = _fmt_integer_formatter(
        data,
        use_seps=use_seps,
        scale_by=scale_by,
        accounting=accounting,
        compact=compact,
        pattern=pattern,
        sep_mark=sep_mark,
        force_sign=force_sign,
        min_sep_threshold=min_sep_threshold,
        locale=locale,
        system=system,
    )

    return _format_values(values, data, pf_format, compat=_is_number)


@expressive
def val_fmt_scientific(
    x: X,
    decimals: int = 2,
    n_sigfig: int | None = None,
    drop_trailing_zeros: bool = False,
    drop_trailing_dec_mark: bool = True,
    scale_by: ScaleBy = 1,
    exp_style: str = "x10n",
    pattern: str = "{x}",
    sep_mark: str = ",",
    dec_mark: str = ".",
    force_sign_m: bool = False,
    force_sign_n: bool = False,
    locale: str | None = None,
) -> list[str]:
    """
    Format values to scientific notation.

    Very large and very small numbers are hard to read in full, and a note or a label that quotes
    one is easier to take in with the number in scientific notation. The `vals.fmt_scientific()`
    function formats numbers that way and gives them back as strings, so that
    `vals.fmt_scientific(2500000000)` is 2.50 × 10⁹.

    With numeric values in a list, we can perform formatting so that the input values are rendered
    in scientific notation, where extremely large or very small numbers can be expressed in a more
    practical fashion. Here, numbers are written in the form of a mantissa (`m`) and an exponent
    (`n`) with the construction *m* x 10^*n* or *m*E*n*. The mantissa component is a number between
    `1` and `10`. For instance, `2.5 x 10^9` can be used to represent the value 2,500,000,000 in
    scientific notation. In a similar way, 0.00000012 can be expressed as `1.2 x 10^-7`. Due to its
    ability to describe numbers more succinctly and its ease of calculation, scientific notation is
    widely employed in scientific and technical domains.

    We have fine control over the formatting task, with the following options:

    - decimals: choice of the number of decimal places, option to drop trailing zeros, and a choice
    of the decimal symbol
    - scaling: we can choose to scale targeted values by a multiplier value
    - pattern: option to use a text pattern for decoration of the formatted values
    - locale-based formatting: providing a locale ID will result in formatting specific to the
    chosen locale

    Like the other `vals.fmt_*()` functions, `vals.fmt_scientific()` takes a single value, a list of
    values, or a Pandas or Polars Series, and returns a list of strings, one for each value. Given a
    Polars expression, it returns an expression that formats the values (as in
    `df.with_columns(vals.fmt_scientific(pl.col("x")))`). The strings are HTML (for the superscript
    exponent, and the nonbreaking spaces around the `×`), so they go into a table's title or notes
    as [`html()`](`great_tables.html`) text.

    The [`fmt_scientific()`](`great_tables.GT.fmt_scientific`) method formats the cells of a table's
    columns in the same way, and says more about the options. Given as `fmt=` to
    [`summary_rows()`](`great_tables.GT.summary_rows`) or
    [`grand_summary_rows()`](`great_tables.GT.grand_summary_rows`), `vals.fmt_scientific` formats
    the values of summary rows. The User Guide has more on this in [Formatting Values Outside a
    Table](../user-guide/formatting-values.qmd#formatting-values-outside-a-table).

    Parameters
    ----------
    x
        A list of values to be formatted.
    decimals
        The `decimals` values corresponds to the exact number of decimal places to use. A value such
        as `2.34` can, for example, be formatted with `0` decimal places and it would result in
        `"2"`. With `4` decimal places, the formatted value becomes `"2.3400"`. The trailing zeros
        can be removed with `drop_trailing_zeros=True`.
    n_sigfig
        An option to format numbers to *n* significant figures. By default, this is `None` and thus
        number values will be formatted according to the number of decimal places set via
        `decimals`. If opting to format according to the rules of significant figures, `n_sigfig`
        must be a number greater than or equal to `1`. Any values passed to the `decimals` and
        `drop_trailing_zeros` arguments will be ignored.
    drop_trailing_zeros
        A boolean value that allows for removal of trailing zeros (those redundant zeros after the
        decimal mark).
    drop_trailing_dec_mark
        A boolean value that determines whether decimal marks should always appear even if there are
        no decimal digits to display after formatting (e.g., `23` becomes `23.` if `False`). By
        default trailing decimal marks are not shown.
    scale_by
        All numeric values will be multiplied by the `scale_by` value before undergoing formatting.
        Since the `default` value is `1`, no values will be changed unless a different multiplier
        value is supplied.
    exp_style
        Style of formatting to use for the scientific notation formatting. By default this is
        `"x10n"` but other options include using a single letter (e.g., `"e"`, `"E"`, etc.), a
        letter followed by a `"1"` to signal a minimum digit width of one, or `"low-ten"` for using
        a stylized `"10"` marker.
    pattern
        A formatting pattern that allows for decoration of the formatted value. The formatted value
        is represented by the `{x}` (which can be used multiple times, if needed) and all other
        characters will be interpreted as string literals.
    sep_mark
        The string to use as a separator between groups of digits. For example, using `sep_mark=","`
        with a value of `1000` would result in a formatted value of `"1,000"`. This argument is
        ignored if a `locale` is supplied (i.e., is not `None`).
    dec_mark
        The string to be used as the decimal mark. For example, using `dec_mark=","` with the value
        `0.152` would result in a formatted value of `"0,152"`). This argument is ignored if a
        `locale` is supplied (i.e., is not `None`).
    force_sign_m
        Should the plus sign be shown for positive values of the mantissa (first component)? This
        would effectively show a sign for all values except zero on the first numeric component of
        the notation. If so, use `True` (the default for this is `False`), where only negative
        numbers will display a sign.
    force_sign_n
        Should the plus sign be shown for positive values of the exponent (second component)? This
        would effectively show a sign for all values except zero on the second numeric component of
        the notation. If so, use `True` (the default for this is `False`), where only negative
        numbers will display a sign.
    locale
        An optional locale identifier that can be used for formatting values according the locale's
        rules. Examples include `"en"` for English (United States) and `"fr"` for French (France).

    Returns
    -------
    list[str]
        A list of formatted values is returned.

    Examples
    --------
    ```{python}
    from great_tables import vals

    vals.fmt_scientific([123456, 0.425639], decimals=2)
    ```
    """

    data, values = _frameless(x)

    pf_format = _fmt_scientific_formatter(
        data,
        decimals=decimals,
        n_sigfig=n_sigfig,
        drop_trailing_zeros=drop_trailing_zeros,
        drop_trailing_dec_mark=drop_trailing_dec_mark,
        scale_by=scale_by,
        exp_style=exp_style,
        pattern=pattern,
        sep_mark=sep_mark,
        dec_mark=dec_mark,
        force_sign_m=force_sign_m,
        force_sign_n=force_sign_n,
        locale=locale,
    )

    return _format_values(values, data, pf_format, compat=_is_number)


@expressive
def val_fmt_engineering(
    x: X,
    decimals: int = 2,
    n_sigfig: int | None = None,
    drop_trailing_zeros: bool = False,
    drop_trailing_dec_mark: bool = True,
    scale_by: ScaleBy = 1,
    exp_style: str = "x10n",
    pattern: str = "{x}",
    dec_mark: str = ".",
    force_sign_m: bool = False,
    force_sign_n: bool = False,
    locale: str | None = None,
) -> list[str]:
    """
    Format values to engineering notation.

    A number quoted in a note or a label is often easiest to relate to units in engineering
    notation, whose exponent is a multiple of 3 (as for milli-, micro- and kilo-). The
    `vals.fmt_engineering()` function formats numbers that way and gives them back as strings, so
    that `vals.fmt_engineering(0.0000345)` is 34.50 × 10⁻⁶.

    With numeric values in a list, we can perform formatting so that the input values are rendered
    in engineering notation, where numbers are written in the form of a mantissa (`m`) and an
    exponent (`n`). When combined the construction is either of the form *m* x 10^*n* or *m*E*n*.
    The mantissa is a number between `1` and `1000` and the exponent is a multiple of `3`. For
    example, the number `0.0000345` can be written in engineering notation as `34.50 x 10^-6`. This
    notation helps to simplify calculations and make it easier to compare numbers that are on very
    different scales.

    Engineering notation is particularly useful as it aligns with SI prefixes (e.g., *milli-*,
    *micro-*, *kilo-*, *mega-*). For instance, numbers in engineering notation with exponent `-3`
    correspond to milli-units, while those with exponent `6` correspond to mega-units.

    We have fine control over the formatting task, with the following options:

    - decimals: choice of the number of decimal places, option to drop trailing zeros, and a choice
    of the decimal symbol
    - scaling: we can choose to scale targeted values by a multiplier value
    - pattern: option to use a text pattern for decoration of the formatted values
    - locale-based formatting: providing a locale ID will result in formatting specific to the
    chosen locale

    Like the other `vals.fmt_*()` functions, `vals.fmt_engineering()` takes a single value, a list
    of values, or a Pandas or Polars Series, and returns a list of strings, one for each value.
    Given a Polars expression, it returns an expression that formats the values (as in
    `df.with_columns(vals.fmt_engineering(pl.col("x")))`). The strings are HTML (for the superscript
    exponent, and the nonbreaking spaces around the `×`), so they go into a table's title or notes
    as [`html()`](`great_tables.html`) text.

    The [`fmt_engineering()`](`great_tables.GT.fmt_engineering`) method formats the cells of a
    table's columns in the same way, and says more about the options. Given as `fmt=` to
    [`summary_rows()`](`great_tables.GT.summary_rows`) or
    [`grand_summary_rows()`](`great_tables.GT.grand_summary_rows`), `vals.fmt_engineering` formats
    the values of summary rows. The User Guide has more on this in [Formatting Values Outside a
    Table](../user-guide/formatting-values.qmd#formatting-values-outside-a-table).

    Parameters
    ----------
    x
        A list of values to be formatted.
    decimals
        The `decimals` values corresponds to the exact number of decimal places to use. A value such
        as `2.34` can, for example, be formatted with `0` decimal places and it would result in
        `"2"`. With `4` decimal places, the formatted value becomes `"2.3400"`. The trailing zeros
        can be removed with `drop_trailing_zeros=True`.
    n_sigfig
        An option to format numbers to *n* significant figures. By default, this is `None` and thus
        number values will be formatted according to the number of decimal places set via
        `decimals`. If opting to format according to the rules of significant figures, `n_sigfig`
        must be a number greater than or equal to `1`. Any values passed to the `decimals` and
        `drop_trailing_zeros` arguments will be ignored.
    drop_trailing_zeros
        A boolean value that allows for removal of trailing zeros (those redundant zeros after the
        decimal mark).
    drop_trailing_dec_mark
        A boolean value that determines whether decimal marks should always appear even if there are
        no decimal digits to display after formatting (e.g., `23` becomes `23.` if `False`). By
        default trailing decimal marks are not shown.
    scale_by
        All numeric values will be multiplied by the `scale_by` value before undergoing formatting.
        Since the `default` value is `1`, no values will be changed unless a different multiplier
        value is supplied.
    exp_style
        Style of formatting to use for the engineering notation formatting. By default this is
        `"x10n"` but other options include using a single letter (e.g., `"e"`, `"E"`, etc.), a
        letter followed by a `"1"` to signal a minimum digit width of one, or `"low-ten"` for using
        a stylized `"10"` marker.
    pattern
        A formatting pattern that allows for decoration of the formatted value. The formatted value
        is represented by the `{x}` (which can be used multiple times, if needed) and all other
        characters will be interpreted as string literals.
    dec_mark
        The string to be used as the decimal mark. For example, using `dec_mark=","` with the value
        `0.152` would result in a formatted value of `"0,152"`). This argument is ignored if a
        `locale` is supplied (i.e., is not `None`).
    force_sign_m
        Should the plus sign be shown for positive values of the mantissa (first component)? This
        would effectively show a sign for all values except zero on the first numeric component of
        the notation. If so, use `True` (the default for this is `False`), where only negative
        numbers will display a sign.
    force_sign_n
        Should the plus sign be shown for positive values of the exponent (second component)? This
        would effectively show a sign for all values except zero on the second numeric component of
        the notation. If so, use `True` (the default for this is `False`), where only negative
        numbers will display a sign.
    locale
        An optional locale identifier that can be used for formatting values according the locale's
        rules. Examples include `"en"` for English (United States) and `"fr"` for French (France).

    Returns
    -------
    list[str]
        A list of formatted values is returned.

    Examples
    --------
    ```{python}
    from great_tables import vals

    vals.fmt_engineering([123456789, 0.000000425639], decimals=2)
    ```
    """

    data, values = _frameless(x)

    pf_format = _fmt_engineering_formatter(
        data,
        decimals=decimals,
        n_sigfig=n_sigfig,
        drop_trailing_zeros=drop_trailing_zeros,
        drop_trailing_dec_mark=drop_trailing_dec_mark,
        scale_by=scale_by,
        exp_style=exp_style,
        pattern=pattern,
        dec_mark=dec_mark,
        force_sign_m=force_sign_m,
        force_sign_n=force_sign_n,
        locale=locale,
    )

    return _format_values(values, data, pf_format, compat=_is_number)


@expressive
def val_fmt_number_si(
    x: X,
    unit: str | None = None,
    decimals: int = 2,
    n_sigfig: int | None = None,
    drop_trailing_zeros: bool = False,
    drop_trailing_dec_mark: bool = True,
    scale_by: ScaleBy = 1,
    prefix_mode: str = "engineering",
    pattern: str = "{x}",
    sep_mark: str = ",",
    dec_mark: str = ".",
    force_sign: bool = False,
    incl_space: bool = True,
    locale: str | None = None,
) -> list[str]:
    """
    Format values with SI (metric) prefixes.

    A measurement quoted in text reads best with an SI prefix, as `5.2 kW` rather than `5200 W`. The
    `vals.fmt_number_si()` function formats numbers with the prefix that fits each one (and a unit,
    if given), and gives them back as strings, so that `vals.fmt_number_si(5200, unit="W")` is
    `["5.20 kW"]`.

    Format numeric values with SI (International System of Units) prefixes, automatically selecting
    the appropriate prefix to keep the mantissa in a readable range. SI prefixes range from quetta
    (Q, 10^30) to quecto (q, 10^-30) and are commonly used in scientific and engineering contexts
    to represent very large or very small quantities with units (e.g., `"5.2 kW"`, `"3.8 ng"`,
    `"1.2 GHz"`, etc.).

    Like the other `vals.fmt_*()` functions, `vals.fmt_number_si()` takes a single value, a list of
    values, or a Pandas or Polars Series, and returns a list of strings, one for each value. Given a
    Polars expression, it returns an expression that formats the values (as in
    `df.with_columns(vals.fmt_number_si(pl.col("x")))`).

    The [`fmt_number_si()`](`great_tables.GT.fmt_number_si`) method formats the cells of a table's
    columns in the same way, and says more about the options. Given as `fmt=` to
    [`summary_rows()`](`great_tables.GT.summary_rows`) or
    [`grand_summary_rows()`](`great_tables.GT.grand_summary_rows`), `vals.fmt_number_si` formats the
    values of summary rows. The User Guide has more on this in [Formatting Values Outside a
    Table](../user-guide/formatting-values.qmd#formatting-values-outside-a-table).

    Parameters
    ----------
    x
        A list of values to be formatted.
    unit
        A character string specifying the unit to append after the SI prefix (e.g., `"g"` for
        grams, `"W"` for watts, `"Hz"` for hertz, `"m"` for meters). If `None`, only the prefix
        will be shown.
    decimals
        The `decimals` values corresponds to the exact number of decimal places to use. A value such
        as `2.34` can, for example, be formatted with `0` decimal places and it would result in
        `"2"`. With `4` decimal places, the formatted value becomes `"2.3400"`. The trailing zeros
        can be removed with `drop_trailing_zeros=True`. If `n_sigfig` is provided, `decimals` is
        ignored.
    n_sigfig
        An option to format numbers to *n* significant figures. By default, this is `None` and thus
        number values will be formatted according to the number of decimal places set via
        `decimals=`. If opting to format according to the rules of significant figures, `n_sigfig=`
        must be a number greater than or equal to `1`. Any values passed to the `decimals=` and
        `drop_trailing_zeros=` arguments will be ignored.
    drop_trailing_zeros
        A boolean value that allows for removal of trailing zeros (those redundant zeros after the
        decimal mark).
    drop_trailing_dec_mark
        A boolean value that determines whether decimal marks should always appear even if there are
        no decimal digits to display after formatting (e.g., `23` becomes `23.` if `False`). By
        default trailing decimal marks are not shown.
    scale_by
        All numeric values will be multiplied by the `scale_by` value before undergoing formatting.
        Since the `default` value is `1`, no values will be changed unless a different multiplier
        value is supplied. This is useful for unit conversions (e.g., converting metric tons to
        grams by using `scale_by=1_000_000`).
    prefix_mode
        The type of SI prefixes to use. Use `"engineering"` (the default) for prefixes that
        correspond to powers of 1000 only. Use `"decimal"` to include all SI prefixes (also those
        for powers of 10 and 100).
    pattern
        A formatting pattern that allows for decoration of the formatted value. The formatted value
        is represented by the `{x}` (which can be used multiple times, if needed) and all other
        characters will be interpreted as string literals.
    sep_mark
        The string to use as a separator between groups of digits.
    dec_mark
        The string to be used as the decimal mark.
    force_sign
        Should the positive sign be shown for positive values (effectively showing a sign for all
        values except zero)? If so, use `True` for this option.
    incl_space
        An option for whether to include a space between the numerical value and the SI prefix +
        unit (e.g., `True` for `"1.5 kW"`, `False` for `"1.5kW"`). Per SI convention, there should
        be a space between the value and the unit symbol. The default is `True`.
    locale
        An optional locale identifier that can be used for formatting values according the locale's
        rules. Examples include `"en"` for English (United States) and `"fr"` for French (France).
        When provided, overrides `sep_mark` and `dec_mark` with locale-appropriate values.

    Returns
    -------
    list[str]
        A list of formatted values is returned.

    Examples
    --------
    Let's format a list of numeric values with SI prefixes.

    ```{python}
    from great_tables import vals

    vals.fmt_number_si([1.5e9, 2.7e6, 4200, 0.3, 0.00012, 2.4e-8])
    ```

    We can add a unit designation to show what the values represent (e.g., watts).

    ```{python}
    vals.fmt_number_si([1.5e9, 2.7e6, 4200], unit="W")
    ```

    The `scale_by` option is useful for unit conversions. For instance, to convert metric tons to
    grams before formatting:

    ```{python}
    vals.fmt_number_si([455, 331, 235, 30], unit="g", scale_by=1_000_000, decimals=0)
    ```

    We can control the space between the number and unit with `incl_space`.

    ```{python}
    vals.fmt_number_si([2.4e9, 5.0e9, 900e6], unit="Hz", incl_space=False, decimals=1)
    ```
    """

    data, values = _frameless(x)

    pf_format = _fmt_number_si_formatter(
        data,
        unit=unit,
        decimals=decimals,
        n_sigfig=n_sigfig,
        drop_trailing_zeros=drop_trailing_zeros,
        drop_trailing_dec_mark=drop_trailing_dec_mark,
        scale_by=scale_by,
        prefix_mode=prefix_mode,
        pattern=pattern,
        sep_mark=sep_mark,
        dec_mark=dec_mark,
        force_sign=force_sign,
        incl_space=incl_space,
        locale=locale,
    )

    return _format_values(values, data, pf_format, compat=_is_number)


@expressive
def val_fmt_percent(
    x: X,
    decimals: int = 2,
    drop_trailing_zeros: bool = False,
    drop_trailing_dec_mark: bool = True,
    scale_values: bool = True,
    accounting: bool = False,
    use_seps: bool = True,
    min_sep_threshold: int = 1,
    pattern: str = "{x}",
    sep_mark: str = ",",
    dec_mark: str = ".",
    force_sign: bool = False,
    placement: str = "right",
    incl_space: bool = False,
    locale: str | None = None,
) -> list[str]:
    """
    Format values as a percentage.

    A proportion quoted in text, like a share in a title or a rate in a footnote, usually reads best
    as a percentage. The `vals.fmt_percent()` function formats proportions as percentages and gives
    them back as strings, so that `vals.fmt_percent(0.0525, decimals=1)` is `["5.2%"]`.

    With numeric values in a list, we can perform percentage-based formatting. It is assumed the
    input numeric values are proportional values and, in this case, the values will be automatically
    multiplied by `100` before decorating with a percent sign (the other case is accommodated though
    setting `scale_values` to `False`). For more control over percentage formatting, we can use the
    following options:

    - percent sign placement: the percent sign can be placed after or before the values and a space
    can be inserted between the symbol and the value.
    - decimals: choice of the number of decimal places, option to drop trailing zeros, and a choice
    of the decimal symbol
    - digit grouping separators: options to enable/disable digit separators and provide a choice of
    separator symbol
    - value scaling toggle: choose to disable automatic value scaling in the situation that values
    are already scaled coming in (and just require the percent symbol)
    - pattern: option to use a text pattern for decoration of the formatted values
    - locale-based formatting: providing a locale ID will result in number formatting specific to
    the chosen locale

    Like the other `vals.fmt_*()` functions, `vals.fmt_percent()` takes a single value, a list of
    values, or a Pandas or Polars Series, and returns a list of strings, one for each value. Given a
    Polars expression, it returns an expression that formats the values (as in
    `df.with_columns(vals.fmt_percent(pl.col("x")))`).

    The [`fmt_percent()`](`great_tables.GT.fmt_percent`) method formats the cells of a table's
    columns in the same way, and says more about the options. Given as `fmt=` to
    [`summary_rows()`](`great_tables.GT.summary_rows`) or
    [`grand_summary_rows()`](`great_tables.GT.grand_summary_rows`), `vals.fmt_percent` formats the
    values of summary rows. The User Guide has more on this in [Formatting Values Outside a
    Table](../user-guide/formatting-values.qmd#formatting-values-outside-a-table).

    Parameters
    ----------
    x
        A list of values to be formatted.
    decimals
        The `decimals` values corresponds to the exact number of decimal places to use. A value such
        as `2.34` can, for example, be formatted with `0` decimal places and it would result in
        `"2"`. With `4` decimal places, the formatted value becomes `"2.3400"`. The trailing zeros
        can be removed with `drop_trailing_zeros=True`.
    drop_trailing_zeros
        A boolean value that allows for removal of trailing zeros (those redundant zeros after the
        decimal mark).
    drop_trailing_dec_mark
        A boolean value that determines whether decimal marks should always appear even if there are
        no decimal digits to display after formatting (e.g., `23` becomes `23.` if `False`). By
        default trailing decimal marks are not shown.
    scale_values
        Should the values be scaled through multiplication by 100? By default this scaling is
        performed since the expectation is that incoming values are usually proportional. Setting to
        `False` signifies that the values are already scaled and require only the percent sign when
        formatted.
    accounting
        An option to use accounting style for values. Normally, negative values will be shown with a
        minus sign but using accounting style will instead put any negative values in parentheses.
    use_seps
        The `use_seps` option allows for the use of digit group separators. The type of digit group
        separator is set by `sep_mark` and overridden if a locale ID is provided to `locale`. This
        setting is `True` by default.
    min_sep_threshold
        The minimum number of digits in the integer part of a number for digit grouping
        separators to be used. The default of `1` uses separators from 4-digit numbers onward
        (e.g., `1,000`), `2` starts at 5-digit numbers (`10,000`), and `3` starts at 6-digit
        numbers (`100,000`). When a `locale=` value is provided, the locale's own minimum grouping
        digits value is used instead (it's `2` for locales like `"es"` and `"pl"`).
    pattern
        A formatting pattern that allows for decoration of the formatted value. The formatted value
        is represented by the `{x}` (which can be used multiple times, if needed) and all other
        characters will be interpreted as string literals.
    sep_mark
        The string to use as a separator between groups of digits. For example, using `sep_mark=","`
        with a value of `1000` would result in a formatted value of `"1,000"`. This argument is
        ignored if a `locale` is supplied (i.e., is not `None`).
    dec_mark
        The string to be used as the decimal mark. For example, using `dec_mark=","` with the value
        `0.152` would result in a formatted value of `"0,152"`). This argument is ignored if a
        `locale` is supplied (i.e., is not `None`).
    force_sign
        Should the positive sign be shown for positive values (effectively showing a sign for all
        values except zero)? If so, use `True` for this option. The default is `False`, where only
        negative numbers will display a minus sign.
    placement
        This option governs the placement of the percent sign. This can be either be `"right"` (the
        default) or `"left"`.
    incl_space
        An option for whether to include a space between the value and the percent sign. The default
        is to not introduce a space character.
    locale
        An optional locale identifier that can be used for formatting values according the locale's
        rules. Examples include `"en"` for English (United States) and `"fr"` for French (France).


    Returns
    -------
    list[str]
        A list of formatted values is returned.

    Examples
    --------
    ```{python}
    from great_tables import vals

    vals.fmt_percent([0.3, 0.926132], decimals=2)
    ```
    """

    data, values = _frameless(x)

    pf_format = _fmt_percent_formatter(
        data,
        decimals=decimals,
        drop_trailing_zeros=drop_trailing_zeros,
        drop_trailing_dec_mark=drop_trailing_dec_mark,
        scale_values=scale_values,
        use_seps=use_seps,
        min_sep_threshold=min_sep_threshold,
        accounting=accounting,
        pattern=pattern,
        sep_mark=sep_mark,
        dec_mark=dec_mark,
        force_sign=force_sign,
        placement=placement,
        incl_space=incl_space,
        locale=locale,
    )

    return _format_values(values, data, pf_format, compat=_is_number)


@expressive
def val_fmt_partsper(
    x: X,
    to_units: str = "per-mille",
    symbol: str = "auto",
    decimals: int = 2,
    drop_trailing_zeros: bool = False,
    drop_trailing_dec_mark: bool = True,
    scale_values: bool = True,
    use_seps: bool = True,
    pattern: str = "{x}",
    sep_mark: str = ",",
    dec_mark: str = ".",
    force_sign: bool = False,
    incl_space: str | bool = "auto",
    locale: str | None = None,
) -> list[str]:
    """
    Format values as parts-per quantities.

    Concentrations and other tiny proportions are usually given in parts per thousand, million or
    billion, and a note that quotes one should use the same units as the table. The
    `vals.fmt_partsper()` function formats proportions in those units and gives them back as
    strings, so that `vals.fmt_partsper(0.000012, to_units="ppm")` is `["12.00 ppm"]`.

    With numeric values in a list, we can format the values so that they are rendered as
    parts-per quantities (per mille, ppm, ppb, etc.). The following keywords are available for
    the `to_units` parameter:

    - `"per-mille"`: Per mille (1 part in 1,000)
    - `"per-myriad"`: Per myriad (1 part in 10,000)
    - `"pcm"`: Per cent mille (1 part in 100,000)
    - `"ppm"`: Parts per million (1 part in 1,000,000)
    - `"ppb"`: Parts per billion (1 part in 1,000,000,000)
    - `"ppt"`: Parts per trillion (1 part in 1,000,000,000,000)
    - `"ppq"`: Parts per quadrillion (1 part in 1,000,000,000,000,000)

    Like the other `vals.fmt_*()` functions, `vals.fmt_partsper()` takes a single value, a list of
    values, or a Pandas or Polars Series, and returns a list of strings, one for each value. Given a
    Polars expression, it returns an expression that formats the values (as in
    `df.with_columns(vals.fmt_partsper(pl.col("x")))`).

    The [`fmt_partsper()`](`great_tables.GT.fmt_partsper`) method formats the cells of a table's
    columns in the same way, and says more about the options. Given as `fmt=` to
    [`summary_rows()`](`great_tables.GT.summary_rows`) or
    [`grand_summary_rows()`](`great_tables.GT.grand_summary_rows`), `vals.fmt_partsper` formats the
    values of summary rows. The User Guide has more on this in [Formatting Values Outside a
    Table](../user-guide/formatting-values.qmd#formatting-values-outside-a-table).

    Parameters
    ----------
    x
        A list of values to be formatted.
    to_units
        A keyword that signifies the desired output quantity. This can be any from the following
        set: `"per-mille"`, `"per-myriad"`, `"pcm"`, `"ppm"`, `"ppb"`, `"ppt"`, or `"ppq"`.
    symbol
        The symbol/units to use for the quantity. By default, this is set to `"auto"` and the
        appropriate symbol will be chosen based on the `to_units` keyword. This can be changed by
        supplying a string (e.g., using `symbol="ppbV"` when `to_units="ppb"`).
    decimals
        The `decimals` values corresponds to the exact number of decimal places to use. A value such
        as `2.34` can, for example, be formatted with `0` decimal places and it would result in
        `"2"`. With `4` decimal places, the formatted value becomes `"2.3400"`. The trailing zeros
        can be removed with `drop_trailing_zeros=True`.
    drop_trailing_zeros
        A boolean value that allows for removal of trailing zeros (those redundant zeros after the
        decimal mark).
    drop_trailing_dec_mark
        A boolean value that determines whether decimal marks should always appear even if there are
        no decimal digits to display after formatting (e.g., `23` becomes `23.` if `False`). By
        default trailing decimal marks are not shown.
    scale_values
        Should the values be scaled through multiplication according to the keyword set in
        `to_units`? By default this is `True` since the expectation is that normally values are
        proportions. Setting to `False` signifies that the values are already scaled and require
        only the appropriate symbol/units when formatted.
    use_seps
        The `use_seps` option allows for the use of digit group separators. The type of digit group
        separator is set by `sep_mark` and overridden if a locale ID is provided to `locale`. This
        setting is `True` by default.
    pattern
        A formatting pattern that allows for decoration of the formatted value. The formatted value
        is represented by the `{x}` (which can be used multiple times, if needed) and all other
        characters will be interpreted as string literals.
    sep_mark
        The string to use as a separator between groups of digits. For example, using `sep_mark=","`
        with a value of `1000` would result in a formatted value of `"1,000"`. This argument is
        ignored if a `locale` is supplied (i.e., is not `None`).
    dec_mark
        The string to be used as the decimal mark. For example, using `dec_mark=","` with the value
        `0.152` would result in a formatted value of `"0,152"`). This argument is ignored if a
        `locale` is supplied (i.e., is not `None`).
    force_sign
        Should the positive sign be shown for positive values (effectively showing a sign for all
        values except zero)? If so, use `True` for this option. The default is `False`, where only
        negative numbers will display a minus sign.
    incl_space
        An option for whether to include a space between the value and the symbol/units. The default
        is `"auto"` which provides spacing dependent on the mark itself (symbols like `‰` get no
        space; text abbreviations like `ppm` get a space). This can be directly controlled by using
        either `True` or `False`.
    locale
        An optional locale identifier that can be used for formatting values according the locale's
        rules. Examples include `"en"` for English (United States) and `"fr"` for French (France).

    Returns
    -------
    list[str]
        A list of formatted values is returned.

    Examples
    --------
    ```{python}
    from great_tables import vals

    vals.fmt_partsper([0.001, 0.0001], to_units="per-mille")
    ```

    ```{python}
    from great_tables import vals

    vals.fmt_partsper([0.0000015, 0.00035], to_units="ppm")
    ```
    """

    data, values = _frameless(x)

    pf_format = _fmt_partsper_formatter(
        data,
        to_units=to_units,
        symbol=symbol,
        decimals=decimals,
        drop_trailing_zeros=drop_trailing_zeros,
        drop_trailing_dec_mark=drop_trailing_dec_mark,
        scale_values=scale_values,
        use_seps=use_seps,
        pattern=pattern,
        sep_mark=sep_mark,
        dec_mark=dec_mark,
        force_sign=force_sign,
        incl_space=incl_space,
        locale=locale,
    )

    return _format_values(values, data, pf_format, compat=_is_number)


@expressive
def val_fmt_currency(
    x: X,
    currency: str | None = None,
    use_subunits: bool = True,
    decimals: int | None = None,
    drop_trailing_dec_mark: bool = True,
    accounting: bool = False,
    use_seps: bool = True,
    min_sep_threshold: int = 1,
    scale_by: ScaleBy = 1,
    compact: bool = False,
    pattern: str = "{x}",
    sep_mark: str = ",",
    dec_mark: str = ".",
    force_sign: bool = False,
    placement: str = "left",
    incl_space: bool = False,
    locale: str | None = None,
    system: NumberSystem = "intl",
) -> list[str]:
    """
    Format values as currencies.

    An amount of money quoted in text, like a total in a title, needs its currency's symbol and its
    number of decimal places. The `vals.fmt_currency()` function formats numbers as amounts of a
    currency and gives them back as strings, so that `vals.fmt_currency(12.5)` is `["$12.50"]`.

    With numeric values, we can perform currency-based formatting with the `vals.fmt_currency()`
    function. This supports both automatic formatting with a three-letter currency code. We have
    fine control over the conversion from numeric values to currency values, where we could take
    advantage of the following options:

    - the currency: providing a currency code or common currency name will procure the correct
    currency symbol and number of currency subunits
    - currency symbol placement: the currency symbol can be placed before or after the values
    - decimals/subunits: choice of the number of decimal places, and a choice of the decimal symbol,
    and an option on whether to include or exclude the currency subunits (the decimal portion)
    - digit grouping separators: options to enable/disable digit separators and provide a choice of
    separator symbol, with the grouping of either the international or the Indian numbering system
    - scaling: we can choose to scale targeted values by a multiplier value
    - pattern: option to use a text pattern for decoration of the formatted currency values
    - locale-based formatting: providing a locale ID will result in currency formatting specific to
    the chosen locale; it will also retrieve the locale's currency if none is explicitly given

    Like the other `vals.fmt_*()` functions, `vals.fmt_currency()` takes a single value, a list of
    values, or a Pandas or Polars Series, and returns a list of strings, one for each value. Given a
    Polars expression, it returns an expression that formats the values (as in
    `df.with_columns(vals.fmt_currency(pl.col("x")))`). The strings are HTML (for symbols other than
    `$`, written as character references (as `"&#8364;"` for `€`)), so they go into a table's title
    or notes as [`html()`](`great_tables.html`) text.

    The [`fmt_currency()`](`great_tables.GT.fmt_currency`) method formats the cells of a table's
    columns in the same way, and says more about the options. Given as `fmt=` to
    [`summary_rows()`](`great_tables.GT.summary_rows`) or
    [`grand_summary_rows()`](`great_tables.GT.grand_summary_rows`), `vals.fmt_currency` formats the
    values of summary rows. The User Guide has more on this in [Formatting Values Outside a
    Table](../user-guide/formatting-values.qmd#formatting-values-outside-a-table).

    Parameters
    ----------
    x
        A list of values to be formatted.
    currency
        The currency to use for the numeric value. This input can be supplied as a 3-letter currency
        code (e.g., `"USD"` for U.S. Dollars, `"EUR"` for the Euro currency).
    use_subunits
        An option for whether the subunits portion of a currency value should be displayed. For
        example, with an input value of `273.81`, the default formatting will produce `"$273.81"`.
        Removing the subunits (with `use_subunits = False`) will give us `"$273"`.
    decimals
        The `decimals` values corresponds to the exact number of decimal places to use. This value
        is optional as a currency has an intrinsic number of decimal places (i.e., the subunits).
        A value such as `2.34` can, for example, be formatted with `0` decimal places and if the
        currency used is `"USD"` it would result in `"$2"`. With `4` decimal places, the formatted
        value becomes `"$2.3400"`.
    drop_trailing_dec_mark
        A boolean value that determines whether decimal marks should always appear even if there are
        no decimal digits to display after formatting (e.g., `23` becomes `23.` if `False`). By
        default trailing decimal marks are not shown.
    accounting
        An option to use accounting style for values. Normally, negative values will be shown with a
        minus sign but using accounting style will instead put any negative values in parentheses.
    use_seps
        The `use_seps` option allows for the use of digit group separators. The type of digit group
        separator is set by `sep_mark` and overridden if a locale ID is provided to `locale`. This
        setting is `True` by default.
    min_sep_threshold
        The minimum number of digits in the integer part of a number for digit grouping
        separators to be used. The default of `1` uses separators from 4-digit numbers onward
        (e.g., `1,000`), `2` starts at 5-digit numbers (`10,000`), and `3` starts at 6-digit
        numbers (`100,000`). When a `locale=` value is provided, the locale's own minimum grouping
        digits value is used instead (it's `2` for locales like `"es"` and `"pl"`).
    scale_by
        All numeric values will be multiplied by the `scale_by` value before undergoing formatting.
        Since the `default` value is `1`, no values will be changed unless a different multiplier
        value is supplied.
    compact
        Whether to use compact formatting. This is a boolean value that, when set to `True`, will
        format large numbers in a more compact form (e.g., `1,000,000` becomes `1M`). This is
        `False` by default. With `system="ind"`, values are expressed in lakhs and crores instead
        (e.g., `1234567` becomes `12.35 Lac`).
    pattern
        A formatting pattern that allows for decoration of the formatted value. The formatted value
        is represented by the `{x}` (which can be used multiple times, if needed) and all other
        characters will be interpreted as string literals.
    sep_mark
        The string to use as a separator between groups of digits. For example, using `sep_mark=","`
        with a value of `1000` would result in a formatted value of `"1,000"`. This argument is
        ignored if a `locale` is supplied (i.e., is not `None`).
    dec_mark
        The string to be used as the decimal mark. For example, using `dec_mark=","` with the value
        `0.152` would result in a formatted value of `"0,152"`). This argument is ignored if a
        `locale` is supplied (i.e., is not `None`).
    force_sign
        Should the positive sign be shown for positive values (effectively showing a sign for all
        values except zero)? If so, use `True` for this option. The default is `False`, where only
        negative numbers will display a minus sign.
    placement
        The placement of the currency symbol. This can be either be `"left"` (as in `"$450"`) or
        `"right"` (which yields `"450$"`).
    incl_space
        An option for whether to include a space between the value and the currency symbol. The
        default is to not introduce a space character.
    locale
        An optional locale identifier that can be used for formatting values according the locale's
        rules. Examples include `"en"` for English (United States) and `"fr"` for French (France).
    system
        The numbering system to use for digit grouping. The international numbering system
        (`"intl"`, the default) always separates groups of three digits (e.g., `"1,234,567"`). The
        Indian numbering system (`"ind"`) separates the last three digits and then groups of two,
        which correspond to thousands, lakhs, crores, and higher quantities (e.g., `"12,34,567"`).
        The separator itself is still set by `sep_mark=` (or the locale) and can be turned off with
        `use_seps=False`.


    Returns
    -------
    list[str]
        A list of formatted values is returned.

    Examples
    --------
    ```{python}
    from great_tables import vals

    vals.fmt_currency([1.02, 3.46], decimals=3)
    ```
    """

    data, values = _frameless(x)

    pf_format = _fmt_currency_formatter(
        data,
        currency=currency,
        use_subunits=use_subunits,
        decimals=decimals,
        drop_trailing_dec_mark=drop_trailing_dec_mark,
        use_seps=use_seps,
        min_sep_threshold=min_sep_threshold,
        accounting=accounting,
        scale_by=scale_by,
        compact=compact,
        pattern=pattern,
        sep_mark=sep_mark,
        dec_mark=dec_mark,
        force_sign=force_sign,
        placement=placement,
        incl_space=incl_space,
        locale=locale,
        system=system,
    )

    return _format_values(values, data, pf_format, compat=_is_number)


@expressive
def val_fmt_roman(
    x: X,
    case: str = "upper",
    pattern: str = "{x}",
) -> list[str]:
    """
    Format values as Roman numerals.

    Roman numerals still number things like volumes, acts and events, and text about them may need
    the same numerals as the table. The `vals.fmt_roman()` function formats numbers as Roman
    numerals and gives them back as strings, so that `vals.fmt_roman(2026)` is `["MMXXVI"]`.

    With numeric values we can transform those to Roman numerals, rounding values as necessary.

    Like the other `vals.fmt_*()` functions, `vals.fmt_roman()` takes a single value, a list of
    values, or a Pandas or Polars Series, and returns a list of strings, one for each value. Given a
    Polars expression, it returns an expression that formats the values (as in
    `df.with_columns(vals.fmt_roman(pl.col("x")))`).

    The [`fmt_roman()`](`great_tables.GT.fmt_roman`) method formats the cells of a table's columns
    in the same way, and says more about the options. The User Guide has more on this in [Formatting
    Values Outside a Table](../user-guide/formatting-values.qmd#formatting-values-outside-a-table).

    Parameters
    ----------
    x
        A list of values to be formatted.
    case
        Should Roman numerals should be rendered as uppercase (`"upper"`) or lowercase (`"lower"`)
        letters? By default, this is set to `"upper"`.
    pattern
        A formatting pattern that allows for decoration of the formatted value. The formatted value
        is represented by the `{x}` (which can be used multiple times, if needed) and all other
        characters will be interpreted as string literals.

    Returns
    -------
    list[str]
        A list of formatted values is returned.

    Examples
    --------
    ```{python}
    from great_tables import vals

    vals.fmt_roman([3, 5])
    ```
    """

    data, values = _frameless(x)

    pf_format = _fmt_roman_formatter(
        data,
        case=case,
        pattern=pattern,
    )

    return _format_values(values, data, pf_format, compat=_is_number)


@expressive
def val_fmt_fraction(
    x: X,
    accuracy: str | int = "low",
    simplify: bool = True,
    layout: str = "inline",
    use_seps: bool = True,
    pattern: str = "{x}",
    sep_mark: str = ",",
    locale: str | None = None,
) -> list[str]:
    """
    Format values as mixed fractions.

    Some quantities, like recipe amounts and measurements in inches, are read as fractions rather
    than decimals. The `vals.fmt_fraction()` function formats numbers as mixed fractions and gives
    them back as strings, so that `vals.fmt_fraction(1.25)` is `["1 1/4"]`.

    With numeric values we can perform mixed-fraction-based formatting. The `accuracy` parameter
    controls the type of fractions generated: use a keyword (`"low"`, `"med"`, `"high"`) to get
    denominators of up to 1, 2, or 3 digits, or supply a positive integer to fix the denominator
    (e.g., `2` for halves, `4` for quarters).

    Like the other `vals.fmt_*()` functions, `vals.fmt_fraction()` takes a single value, a list of
    values, or a Pandas or Polars Series, and returns a list of strings, one for each value. Given a
    Polars expression, it returns an expression that formats the values (as in
    `df.with_columns(vals.fmt_fraction(pl.col("x")))`).

    The [`fmt_fraction()`](`great_tables.GT.fmt_fraction`) method formats the cells of a table's
    columns in the same way, and says more about the options. The User Guide has more on this in
    [Formatting Values Outside a
    Table](../user-guide/formatting-values.qmd#formatting-values-outside-a-table).

    Parameters
    ----------
    x
        A list of values to be formatted.
    accuracy
        The accuracy of the fraction. Use `"low"` for denominators up to 1 digit (e.g., halves,
        thirds, quarters, etc.), `"med"` for up to 2-digit denominators, `"high"` for up to 3-digit
        denominators, or a positive integer for a fixed denominator. The default is `"low"`.
    simplify
        When `accuracy` is an integer, should the fraction be simplified via GCD reduction? For
        example, with `accuracy=4` and a value of `0.5`, `simplify=True` yields `"1/2"` while
        `simplify=False` yields `"2/4"`. The default is `True`.
    layout
        `"inline"` for baseline fractions with a standard slash (e.g., `3/4`), `"diagonal"` for
        raised/lowered numerals with a fraction slash character (HTML only). The default is
        `"inline"`.
    use_seps
        Whether to use digit grouping separators in the whole-number part. The default is `True`.
    pattern
        A formatting pattern that allows for decoration of the formatted value. The formatted value
        is represented by the `{x}` and all other characters are interpreted as string literals.
    sep_mark
        The mark to use as a thousands separator. The default is `","`.
    locale
        An optional locale ID that can be used for applying a locale-specific thousands separator.

    Returns
    -------
    list[str]
        A list of formatted values is returned.

    Examples
    --------
    ```{python}
    from great_tables import vals

    vals.fmt_fraction([1.5, 0.25, 3.75])
    ```
    """

    data, values = _frameless(x)

    pf_format = _fmt_fraction_formatter(
        data,
        accuracy=accuracy,
        simplify=simplify,
        layout=layout,
        use_seps=use_seps,
        pattern=pattern,
        sep_mark=sep_mark,
        locale=locale,
    )

    return _format_values(values, data, pf_format, compat=_is_number)


@expressive
def val_fmt_chem(
    x: X,
) -> list[str]:
    """
    Format chemical formulas.

    A chemical formula in text needs its numbers as subscripts and its charges as superscripts,
    which a plain string can't have. The `vals.fmt_chem()` function typesets formulas and gives them
    back as strings, so that `vals.fmt_chem("CO2")` is CO₂.

    With string values in a list, we can transform chemical formula notation into properly typeset
    HTML with subscripted numbers, superscripted charges, reaction arrows, and more. The input text
    should conform to the chemistry notation described in
    [`fmt_chem()`](`great_tables.GT.fmt_chem`).

    Like the other `vals.fmt_*()` functions, `vals.fmt_chem()` takes a single value, a list of
    values, or a Pandas or Polars Series, and returns a list of strings, one for each value. Given a
    Polars expression, it returns an expression that formats the values (as in
    `df.with_columns(vals.fmt_chem(pl.col("x")))`). The strings are HTML (for the subscripts and
    superscripts), so they go into a table's title or notes as [`html()`](`great_tables.html`) text.

    The [`fmt_chem()`](`great_tables.GT.fmt_chem`) method formats the cells of a table's columns in
    the same way, and says more about the options. The User Guide has more on this in [Formatting
    Values Outside a Table](../user-guide/formatting-values.qmd#formatting-values-outside-a-table).

    Parameters
    ----------
    x
        A list of string values to be formatted as chemical formulas.

    Returns
    -------
    list[str]
        A list of formatted values is returned.

    Examples
    --------
    ```{python}
    from great_tables import vals

    vals.fmt_chem(["C6H12O6", "H2O", "CH4 + 2 O2 -> CO2 + 2 H2O"])
    ```
    """

    data, values = _frameless(x)

    pf_format = _fmt_chem_formatter(data)

    return _format_values(values, data, pf_format, compat=_is_str)


@expressive
def val_fmt_index(
    x: X,
    case: str = "upper",
    index_algo: str = "repeat",
    pattern: str = "{x}",
    locale: str | None = None,
) -> list[str]:
    """
    Format values as index characters.

    Items are often labeled with letters rather than numbers, as A, B, C, and text that refers to
    them needs the same labels. The `vals.fmt_index()` function turns numbers into letters and gives
    them back as strings, so that `vals.fmt_index(3)` is `["C"]`.

    With numeric values in a list, we can transform those to index values based on letters. The
    value `1` maps to `"A"`, `2` to `"B"`, and so on through the alphabet. When values exceed 26,
    the `index_algo` parameter controls how additional characters are generated.

    Like the other `vals.fmt_*()` functions, `vals.fmt_index()` takes a single value, a list of
    values, or a Pandas or Polars Series, and returns a list of strings, one for each value. Given a
    Polars expression, it returns an expression that formats the values (as in
    `df.with_columns(vals.fmt_index(pl.col("x")))`).

    The [`fmt_index()`](`great_tables.GT.fmt_index`) method formats the cells of a table's columns
    in the same way, and says more about the options. The User Guide has more on this in [Formatting
    Values Outside a Table](../user-guide/formatting-values.qmd#formatting-values-outside-a-table).

    Parameters
    ----------
    x
        A list of numeric values to be formatted as index characters.
    case
        The case of the resulting characters. `"upper"` (default) or `"lower"`.
    index_algo
        The algorithm for values exceeding the character set size. `"repeat"` (default) repeats
        characters whereas `"excel"` uses Excel-style column naming.
    pattern
        A formatting pattern; `{x}` is the formatted value placeholder.
    locale
        An optional locale ID. Currently reserved for future use.

    Returns
    -------
    list[str]
        A list of formatted values is returned.

    Examples
    --------
    ```{python}
    from great_tables import vals

    vals.fmt_index([1, 2, 3, 26, 27])
    ```
    """

    data, values = _frameless(x)

    pf_format = _fmt_index_formatter(
        data,
        case=case,
        index_algo=index_algo,
        pattern=pattern,
        locale=locale,
    )

    return _format_values(values, data, pf_format, compat=_is_number)


@expressive
def val_fmt_url(
    x: X,
    label: str | BaseText | Callable[[str], str | BaseText] | None = None,
    as_button: bool = False,
    color: str = "auto",
    show_underline: str | bool = "auto",
    button_fill: str = "auto",
    button_width: str | None = None,
    button_outline: str | None = None,
    target: str | None = "_blank",
) -> list[str]:
    """
    Format values as URL links.

    A link in a table's title or notes has to be written as HTML. The `vals.fmt_url()` function
    makes clickable links from URLs, styled as the links of a table's cells, and gives them back as
    strings. It's the standalone version of [`GT.fmt_url()`](`great_tables.GT.fmt_url`), which
    says more about the options.

    Like the other `vals.fmt_*()` functions, `vals.fmt_url()` takes a single value, a list of
    values, or a Pandas or Polars Series, and returns a list of strings, one for each value. Given a
    Polars expression, it returns an expression that formats the values (as in
    `df.with_columns(vals.fmt_url(pl.col("x")))`). The strings are HTML (for the `<a>` elements of
    the links), so they go into a table's title or notes as [`html()`](`great_tables.html`) text.

    The User Guide has more on this in [Formatting Values Outside a
    Table](../user-guide/formatting-values.qmd#formatting-values-outside-a-table).

    Parameters
    ----------
    x
        A list of URL strings (or a single URL string) to be formatted.
    label
        An optional label to use for the link. If a string is provided, it will be used as the
        visible text for all links. If a callable is provided, it will be called with the URL string
        and should return the display label. By default, the URL itself is the label. The label is
        escaped, so any HTML in it is shown as text, unless it's wrapped in `html()` (which a
        callable can also return).
    as_button
        Should the link be styled as a button? By default this is `False`.
    color
        The color of the link text. The default `"auto"` gives regular links the color of the text
        around them (so that a page's link color doesn't reach them) and buttons `"#FFFFFF"`
        (white). Any CSS color name or hex value can be used.
    show_underline
        Should the link be underlined? The default `"auto"` uses `True` for regular links and
        `False` for buttons. Set explicitly to `True` or `False` to override.
    button_fill
        The background color for button-style links. The default `"auto"` uses `"#4682B4"` (steel
        blue). Only used when `as_button=True`.
    button_width
        The width of the button. Should be a CSS width string (e.g., `"150px"`). By default buttons
        size to their content.
    button_outline
        The CSS outline for the button (e.g., `"2px solid #ccc"`). By default, a light gray outline
        is automatically added when the button fill color is very light, and hidden otherwise.
    target
        The `target` attribute for the anchor element. Defaults to `"_blank"` to open links in a new
        tab. Set to `None` to open in the same tab.

    Returns
    -------
    list[str]
        A list of formatted values is returned.

    Examples
    --------
    By default, each URL is its own label. A string given to `label=` is the label of every link.

    ```{python}
    from great_tables import vals

    vals.fmt_url(
        ["https://posit-dev.github.io/great-tables/", "https://posit.co"],
        label="Visit",
    )
    ```

    A function given to `label=` makes each link's label from its URL, and `as_button=True` styles
    the link as a button.

    ```{python}
    vals.fmt_url(
        "https://posit.co",
        label=lambda url: url.removeprefix("https://"),
        as_button=True,
    )
    ```
    """

    data, values = _frameless(x)

    pf_format = _fmt_url_formatter(
        data,
        label=label,
        as_button=as_button,
        color=color,
        show_underline=show_underline,
        button_fill=button_fill,
        button_width=button_width,
        button_outline=button_outline,
        target=target,
    )

    return _format_values(values, data, pf_format, compat=_is_str)


@expressive
def val_fmt_email(
    x: X,
    display_name: str | BaseText | Callable[[str], str | BaseText] | None = None,
    as_button: bool = False,
    color: str = "auto",
    show_underline: str | bool = "auto",
    button_fill: str = "auto",
    button_width: str | None = None,
    button_outline: str | None = None,
    target: str | None = "_blank",
) -> list[str]:
    """
    Format values as email links.

    An email address in a table's title or notes is most useful as a link that opens an email, which
    has to be written as HTML. The `vals.fmt_email()` function makes such `mailto:` links and gives
    them back as strings. It's the standalone version of
    [`GT.fmt_email()`](`great_tables.GT.fmt_email`), which says more about the options.

    Like the other `vals.fmt_*()` functions, `vals.fmt_email()` takes a single value, a list of
    values, or a Pandas or Polars Series, and returns a list of strings, one for each value. Given a
    Polars expression, it returns an expression that formats the values (as in
    `df.with_columns(vals.fmt_email(pl.col("x")))`). The strings are HTML (for the `<a>` elements of
    the links), so they go into a table's title or notes as [`html()`](`great_tables.html`) text.

    The User Guide has more on this in [Formatting Values Outside a
    Table](../user-guide/formatting-values.qmd#formatting-values-outside-a-table).

    Parameters
    ----------
    x
        A list of email address strings (or a single string) to be formatted.
    display_name
        An optional display name to use instead of the raw email address. If a string is
        provided, it will be used as the visible text for all links. If a callable is provided, it
        will be called with the email address and should return the display text. The text is
        escaped, so any HTML in it is shown as text, unless it's wrapped in `html()` (which a
        callable can also return).
    as_button
        Should the link be styled as a button? By default this is `False`.
    color
        The color of the link text. The default `"auto"` gives regular links the color of the text
        around them (so that a page's link color doesn't reach them) and buttons `"#FFFFFF"`
        (white). Any CSS color name or hex value can be used.
    show_underline
        Should the link be underlined? The default `"auto"` uses `True` for regular links and
        `False` for buttons. Set explicitly to `True` or `False` to override.
    button_fill
        The background color for button-style links. The default `"auto"` uses `"#4682B4"` (steel
        blue). Only used when `as_button=True`.
    button_width
        The width of the button. Should be a CSS width string (e.g., `"150px"`). By default buttons
        size to their content.
    button_outline
        The CSS outline for the button (e.g., `"2px solid #ccc"`). By default, a light gray outline
        is automatically added when the button fill color is very light, and hidden otherwise.
    target
        The `target` attribute for the anchor element. Defaults to `"_blank"` to open links in a new
        tab. Set to `None` to open in the same tab.

    Returns
    -------
    list[str]
        A list of formatted values is returned.

    Examples
    --------
    Each email address becomes a `mailto:` link, with the address as its text.

    ```{python}
    from great_tables import vals

    vals.fmt_email(["info@example.com", "support@example.com"])
    ```

    A function given to `display_name=` makes each link's text from its address (here, the part
    before the `@`).

    ```{python}
    vals.fmt_email(
        ["info@example.com", "support@example.com"],
        display_name=lambda address: address.split("@")[0].title(),
    )
    ```
    """

    data, values = _frameless(x)

    pf_format = _fmt_email_formatter(
        data,
        display_name=display_name,
        as_button=as_button,
        color=color,
        show_underline=show_underline,
        button_fill=button_fill,
        button_width=button_width,
        button_outline=button_outline,
        target=target,
    )

    return _format_values(values, data, pf_format, compat=_is_str)


@expressive
def val_fmt_bytes(
    x: X,
    standard: Literal["decimal", "binary"] = "decimal",
    decimals: int = 1,
    n_sigfig: int | None = None,
    drop_trailing_zeros: bool = True,
    drop_trailing_dec_mark: bool = True,
    use_seps: bool = True,
    min_sep_threshold: int = 1,
    pattern: str = "{x}",
    sep_mark: str = ",",
    dec_mark: str = ".",
    force_sign: bool = False,
    incl_space: bool = True,
    locale: str | None = None,
) -> list[str]:
    """
    Format values as bytes.

    File and memory sizes are hard to read as counts of bytes, and a note that quotes one reads
    better as `1.5 MB`. The `vals.fmt_bytes()` function formats byte counts with units and gives
    them back as strings, so that `vals.fmt_bytes(1500000)` is `["1.5 MB"]`.

    With numeric values in a list, we can transform those to values of bytes with human readable
    units. The `vals.fmt_bytes()` function allows for the formatting of byte sizes to either of two
    common representations: (1) with decimal units (powers of 1000, examples being `"kB"` and
    `"MB"`), and (2) with binary units (powers of 1024, examples being `"KiB"` and `"MiB"`). It is
    assumed the input numeric values represent the number of bytes and automatic truncation of
    values will occur. The numeric values will be scaled to be in the range of 1 to <1000 and then
    decorated with the correct unit symbol according to the standard chosen. For more control over
    the formatting of byte sizes, we can use the following options:

    - decimals: choice of the number of decimal places, option to drop trailing zeros, and a choice
    of the decimal symbol
    - digit grouping separators: options to enable/disable digit separators and provide a choice of
    separator symbol
    - pattern: option to use a text pattern for decoration of the formatted values
    - locale-based formatting: providing a locale ID will result in number formatting specific to
    the chosen locale

    Like the other `vals.fmt_*()` functions, `vals.fmt_bytes()` takes a single value, a list of
    values, or a Pandas or Polars Series, and returns a list of strings, one for each value. Given a
    Polars expression, it returns an expression that formats the values (as in
    `df.with_columns(vals.fmt_bytes(pl.col("x")))`).

    The [`fmt_bytes()`](`great_tables.GT.fmt_bytes`) method formats the cells of a table's columns
    in the same way, and says more about the options. Given as `fmt=` to
    [`summary_rows()`](`great_tables.GT.summary_rows`) or
    [`grand_summary_rows()`](`great_tables.GT.grand_summary_rows`), `vals.fmt_bytes` formats the
    values of summary rows. The User Guide has more on this in [Formatting Values Outside a
    Table](../user-guide/formatting-values.qmd#formatting-values-outside-a-table).

    Parameters
    ----------
    x
        A list of values to be formatted.
    standard
        The form of expressing large byte sizes is divided between: (1) decimal units (powers of
        1000; e.g., `"kB"` and `"MB"`), and (2) binary units (powers of 1024; e.g., `"KiB"` and
        `"MiB"`). The default is to use decimal units with the `"decimal"` option. The alternative
        is to use binary units with the `"binary"` option.
    decimals
        This corresponds to the exact number of decimal places to use. A value such as `2.34` can,
        for example, be formatted with `0` decimal places and it would result in `"2"`. With `4`
        decimal places, the formatted value becomes `"2.3400"`. The trailing zeros can be removed
        with `drop_trailing_zeros=True`.
    n_sigfig
        An option to format the scaled values to *n* significant figures. By default, this is
        `None` and thus values will be formatted according to the number of decimal places set via
        `decimals`. If opting to format according to the rules of significant figures, `n_sigfig`
        must be a number greater than or equal to `1`. Any values passed to the `decimals` and
        `drop_trailing_zeros` arguments will be ignored.
    drop_trailing_zeros
        A boolean value that allows for removal of trailing zeros (those redundant zeros after the
        decimal mark).
    drop_trailing_dec_mark
        A boolean value that determines whether decimal marks should always appear even if there are
        no decimal digits to display after formatting (e.g., `23` becomes `23.` if `False`). By
        default trailing decimal marks are not shown.
    use_seps
        The `use_seps` option allows for the use of digit group separators. The type of digit group
        separator is set by `sep_mark` and overridden if a locale ID is provided to `locale`. This
        setting is `True` by default.
    min_sep_threshold
        The minimum number of digits in the integer part of a number for digit grouping
        separators to be used. The default of `1` uses separators from 4-digit numbers onward
        (e.g., `1,000`), `2` starts at 5-digit numbers (`10,000`), and `3` starts at 6-digit
        numbers (`100,000`). When a `locale=` value is provided, the locale's own minimum grouping
        digits value is used instead (it's `2` for locales like `"es"` and `"pl"`).
    pattern
        A formatting pattern that allows for decoration of the formatted value. The formatted value
        is represented by the `{x}` (which can be used multiple times, if needed) and all other
        characters will be interpreted as string literals.
    sep_mark
        The string to use as a separator between groups of digits. For example, using `sep_mark=","`
        with a value of `1000` would result in a formatted value of `"1,000"`. This argument is
        ignored if a `locale` is supplied (i.e., is not `None`).
    dec_mark
        The string to be used as the decimal mark. For example, using `dec_mark=","` with the value
        `0.152` would result in a formatted value of `"0,152"`). This argument is ignored if a
        `locale` is supplied (i.e., is not `None`).
    force_sign
        Should the positive sign be shown for positive values (effectively showing a sign for all
        values except zero)? If so, use `True` for this option. The default is `False`, where only
        negative numbers will display a minus sign.
    incl_space
        An option for whether to include a space between the value and the unit symbol (e.g.,
        `"1.2 MB"` versus `"1.2MB"`). The default is `True`, which includes the space.
    locale
        An optional locale identifier that can be used for formatting values according the locale's
        rules. Examples include `"en"` for English (United States) and `"fr"` for French (France).

    Returns
    -------
    list[str]
        A list of formatted values is returned.

    Examples
    --------
    ```{python}
    from great_tables import vals

    vals.fmt_bytes([123.45, 3615844.256], standard="decimal")
    ```
    """

    data, values = _frameless(x)

    pf_format = _fmt_bytes_formatter(
        data,
        standard=standard,
        decimals=decimals,
        n_sigfig=n_sigfig,
        drop_trailing_zeros=drop_trailing_zeros,
        drop_trailing_dec_mark=drop_trailing_dec_mark,
        use_seps=use_seps,
        min_sep_threshold=min_sep_threshold,
        pattern=pattern,
        sep_mark=sep_mark,
        dec_mark=dec_mark,
        force_sign=force_sign,
        incl_space=incl_space,
        locale=locale,
    )

    return _format_values(values, data, pf_format, compat=_is_number)


@expressive
def val_fmt_duration(
    x: X,
    input_units: str | None = None,
    output_units: str | list[str] | None = None,
    duration_style: str = "narrow",
    trim_zero_units: bool | str | list[str] = True,
    max_output_units: int | None = None,
    pattern: str = "{x}",
    use_seps: bool = True,
    sep_mark: str = ",",
    force_sign: bool = False,
    locale: str | None = None,
) -> list[str]:
    """
    Format values as time duration strings.

    A length of time is easier to read as `1h 30m` than as 90 minutes or 5400 seconds, in text as in
    a table. The `vals.fmt_duration()` function formats numbers as durations and gives them back as
    strings, so that `vals.fmt_duration(90, input_units="minutes")` is `["1h 30m"]`.

    With numeric values in a list, we can transform those to values of time duration with various
    human readable styles. The `vals.fmt_duration()` function allows for formatting of duration
    values to narrow, wide, colon-separated, and ISO 8601 forms.

    Like the other `vals.fmt_*()` functions, `vals.fmt_duration()` takes a single value, a list of
    values, or a Pandas or Polars Series, and returns a list of strings, one for each value. Given a
    Polars expression, it returns an expression that formats the values (as in
    `df.with_columns(vals.fmt_duration(pl.col("x")))`).

    The [`fmt_duration()`](`great_tables.GT.fmt_duration`) method formats the cells of a table's
    columns in the same way, and says more about the options. The User Guide has more on this in
    [Formatting Values Outside a
    Table](../user-guide/formatting-values.qmd#formatting-values-outside-a-table).

    Parameters
    ----------
    x
        A list of numeric values to be formatted as durations.
    input_units
        The time units of the input numeric values. Required for numeric input. The accepted units
        are: `"seconds"`, `"minutes"`, `"hours"`, `"days"`, and `"weeks"`.
    output_units
        Controls the output time units. The default (`None`) means that output units will be
        automatically chosen. Can be a list of keywords from: `"weeks"`, `"days"`, `"hours"`,
        `"minutes"`, or `"seconds"`.
    duration_style
        Style for representing duration values. One of `"narrow"` (default, e.g., `"1d 8h 24m"`),
        `"wide"` (e.g., `"1 day 8 hours 24 minutes"`), `"colon-sep"` (e.g., `"1/08:24:00"`), or
        `"iso"` (e.g., `"P1DT8H24M"`).
    trim_zero_units
        Provides methods to remove output time units that have zero values. By default this is
        `True`. Can also be one of `"leading"`, `"trailing"`, or `"internal"`, or a list of these.
    max_output_units
        Maximum number of time units to display. By default (`None`), all possible time units will
        be displayed.
    pattern
        A formatting pattern that allows for decoration of the formatted value.
    use_seps
        Whether to use digit group separators.
    sep_mark
        The string to use as a separator between groups of digits.
    force_sign
        Should the positive sign be shown for positive values?
    locale
        An optional locale identifier for formatting values.

    Returns
    -------
    list[str]
        A list of formatted values is returned.

    Examples
    --------
    ```{python}
    from great_tables import vals

    vals.fmt_duration([3661, 86400, 172800], input_units="seconds")
    ```
    """

    data, values = _frameless(x)

    pf_format = _fmt_duration_formatter(
        data,
        input_units=input_units,
        output_units=output_units,
        duration_style=duration_style,
        trim_zero_units=trim_zero_units,
        max_output_units=max_output_units,
        pattern=pattern,
        use_seps=use_seps,
        sep_mark=sep_mark,
        force_sign=force_sign,
        locale=locale,
    )

    return _format_values(values, data, pf_format, compat=_is_duration)


@expressive
def val_fmt_date(
    x: X,
    date_style: DateStyle = "iso",
    pattern: str = "{x}",
    locale: str | None = None,
) -> list[str]:
    """
    Format values as dates.

    A date quoted in text, like the date of the data in a title, should be written the way readers
    expect, not as Python prints it. The `vals.fmt_date()` function formats dates in a chosen style
    and gives them back as strings, so that `vals.fmt_date("2024-01-05",
    date_style="month_day_year")` is `["January 5, 2024"]`.

    Format input values to date values using one of 41 preset date styles. Input can be in the form
    of `date` type or as a ISO-8601 string (in the form of `YYYY-MM-DD HH:MM:SS` or `YYYY-MM-DD`).

    Like the other `vals.fmt_*()` functions, `vals.fmt_date()` takes a single value, a list of
    values, or a Pandas or Polars Series, and returns a list of strings, one for each value. Given a
    Polars expression, it returns an expression that formats the values (as in
    `df.with_columns(vals.fmt_date(pl.col("x")))`).

    The [`fmt_date()`](`great_tables.GT.fmt_date`) method formats the cells of a table's columns in
    the same way, and says more about the options. The User Guide has more on this in [Formatting
    Values Outside a Table](../user-guide/formatting-values.qmd#formatting-values-outside-a-table).

    Parameters
    ----------
    x
        A list of values to be formatted.
    date_style
        The date style to use. By default this is the short name `"iso"` which corresponds to
        ISO 8601 date formatting. There are 41 date styles in total.
    pattern
        A formatting pattern that allows for decoration of the formatted value. The formatted value
        is represented by the `{x}` (which can be used multiple times, if needed) and all other
        characters will be interpreted as string literals.
    locale
        An optional locale identifier that can be used for formatting values according the locale's
        rules. Examples include `"en"` for English (United States) and `"fr"` for French (France).

    Formatting with the `date_style` argument
    -----------------------------------------

    We need to supply a preset date style to the `date_style` argument. The date styles are numerous
    and can handle localization to any supported locale. Those termed flexible adapt their output
    to any `locale=` provided, following the locale's conventions for the order of the fields, the
    punctuation, and which fields are abbreviated. The following table provides a listing of all
    date styles and their output values (corresponding to an input date of `2000-02-29`).

    |    | Date Style             | Output                         | Notes    |
    |----|------------------------|--------------------------------|----------|
    | 1  | `"iso"`                | `"2000-02-29"`                 | ISO 8601 |
    | 2  | `"wday_month_day_year"`| `"Tuesday, February 29, 2000"` |          |
    | 3  | `"wd_m_day_year"`      | `"Tue, Feb 29, 2000"`          |          |
    | 4  | `"wday_day_month_year"`| `"Tuesday 29 February 2000"`   |          |
    | 5  | `"month_day_year"`     | `"February 29, 2000"`          |          |
    | 6  | `"m_day_year"`         | `"Feb 29, 2000"`               |          |
    | 7  | `"day_m_year"`         | `"29 Feb 2000"`                |          |
    | 8  | `"day_month_year"`     | `"29 February 2000"`           |          |
    | 9  | `"day_month"`          | `"29 February"`                |          |
    | 10 | `"day_m"`              | `"29 Feb"`                     |          |
    | 11 | `"year"`               | `"2000"`                       |          |
    | 12 | `"month"`              | `"February"`                   |          |
    | 13 | `"day"`                | `"29"`                         |          |
    | 14 | `"year.mn.day"`        | `"2000/02/29"`                 |          |
    | 15 | `"y.mn.day"`           | `"00/02/29"`                   |          |
    | 16 | `"year_week"`          | `"2000-W09"`                   | ISO 8601 |
    | 17 | `"year_quarter"`       | `"2000-Q1"`                    |          |
    | 18 | `"yMd"`                | `"2/29/2000"`                  | flexible |
    | 19 | `"yMEd"`               | `"Tue, 2/29/2000"`             | flexible |
    | 20 | `"yMMM"`               | `"Feb 2000"`                   | flexible |
    | 21 | `"yMMMM"`              | `"February 2000"`              | flexible |
    | 22 | `"yMMMd"`              | `"Feb 29, 2000"`               | flexible |
    | 23 | `"yMMMEd"`             | `"Tue, Feb 29, 2000"`          | flexible |
    | 24 | `"GyMd"`               | `"2/29/2000 AD"`               | flexible |
    | 25 | `"GyMMMd"`             | `"Feb 29, 2000 AD"`            | flexible |
    | 26 | `"GyMMMEd"`            | `"Tue, Feb 29, 2000 AD"`       | flexible |
    | 27 | `"yM"`                 | `"2/2000"`                     | flexible |
    | 28 | `"Md"`                 | `"2/29"`                       | flexible |
    | 29 | `"MEd"`                | `"Tue, 2/29"`                  | flexible |
    | 30 | `"MMMd"`               | `"Feb 29"`                     | flexible |
    | 31 | `"MMMEd"`              | `"Tue, Feb 29"`                | flexible |
    | 32 | `"MMMMd"`              | `"February 29"`                | flexible |
    | 33 | `"GyMMM"`              | `"Feb 2000 AD"`                | flexible |
    | 34 | `"yQQQ"`               | `"Q1 2000"`                    | flexible |
    | 35 | `"yQQQQ"`              | `"1st quarter 2000"`           | flexible |
    | 36 | `"Gy"`                 | `"2000 AD"`                    | flexible |
    | 37 | `"y"`                  | `"2000"`                       | flexible |
    | 38 | `"M"`                  | `"2"`                          | flexible |
    | 39 | `"MMM"`                | `"Feb"`                        | flexible |
    | 40 | `"d"`                  | `"29"`                         | flexible |
    | 41 | `"Ed"`                 | `"29 Tue"`                     | flexible |

    The names of the flexible date styles are CLDR skeletons, where each letter stands for a field:
    `G` is the era, `y` the year, `Q` the quarter, `M` the month, `d` the day of the month, and `E`
    the day of the week. A longer run of `Q`, `M`, or `E` gives a longer form of that field.

    Returns
    -------
    list[str]
        A list of formatted values is returned.

    Examples
    --------
    ```{python}
    from great_tables import vals

    vals.fmt_date(["2025-01-01", "2025-01-02"], date_style="month_day_year")
    ```
    """

    data, values = _frameless(x)

    pf_format = _fmt_date_formatter(
        data,
        date_style=date_style,
        pattern=pattern,
        locale=locale,
    )

    return _format_values(values, data, pf_format, compat=_is_date)


@expressive
def val_fmt_time(
    x: X,
    time_style: TimeStyle = "iso",
    pattern: str = "{x}",
    locale: str | None = None,
) -> list[str]:
    """
    Format values as times.

    A time quoted in text should be written the way readers expect, on a 12- or 24-hour clock. The
    `vals.fmt_time()` function formats times in a chosen style and gives them back as strings, so
    that `vals.fmt_time("13:05:00", time_style="h_m_p")` is `["1:05 PM"]`.

    Format input values to time values using one of 25 preset time styles. Input can be in the form
    of `time` values, or strings in the ISO 8601 forms of `HH:MM:SS` or `YYYY-MM-DD HH:MM:SS`.

    Like the other `vals.fmt_*()` functions, `vals.fmt_time()` takes a single value, a list of
    values, or a Pandas or Polars Series, and returns a list of strings, one for each value. Given a
    Polars expression, it returns an expression that formats the values (as in
    `df.with_columns(vals.fmt_time(pl.col("x")))`).

    The [`fmt_time()`](`great_tables.GT.fmt_time`) method formats the cells of a table's columns in
    the same way, and says more about the options. The User Guide has more on this in [Formatting
    Values Outside a Table](../user-guide/formatting-values.qmd#formatting-values-outside-a-table).

    Parameters
    ----------
    x
        A list of values to be formatted.
    time_style
        The time style to use. By default this is the short name `"iso"` which corresponds to how
        times are formatted within ISO 8601 datetime values. There are 25 time styles in total.
    pattern
        A formatting pattern that allows for decoration of the formatted value. The formatted value
        is represented by the `{x}` (which can be used multiple times, if needed) and all other
        characters will be interpreted as string literals.
    locale
        An optional locale identifier that can be used for formatting values according the locale's
        rules. Examples include `"en"` for English (United States) and `"fr"` for French (France).

    Formatting with the `time_style` argument
    -----------------------------------------

    We need to supply a preset time style to the `time_style` argument. The time styles are numerous
    and can handle localization to any supported locale. Those termed flexible adapt their output
    to any `locale=` provided. The following table provides a listing of all time styles and their
    output values (corresponding to an input of `2000-02-29 14:35:00`).

    |    | Time Style    | Output                            | Notes         |
    |----|---------------|-----------------------------------|---------------|
    | 1  | `"iso"`       | `"14:35:00"`                      | ISO 8601, 24h |
    | 2  | `"iso-short"` | `"14:35"`                         | ISO 8601, 24h |
    | 3  | `"h_m_s_p"`   | `"2:35:00 PM"`                    | 12h           |
    | 4  | `"h_m_p"`     | `"2:35 PM"`                       | 12h           |
    | 5  | `"h_p"`       | `"2 PM"`                          | 12h           |
    | 6  | `"Hms"`       | `"14:35:00"`                      | flexible, 24h |
    | 7  | `"Hm"`        | `"14:35"`                         | flexible, 24h |
    | 8  | `"H"`         | `"14"`                            | flexible, 24h |
    | 9  | `"EHm"`       | `"Tue 14:35"`                     | flexible, 24h |
    | 10 | `"EHms"`      | `"Tue 14:35:00"`                  | flexible, 24h |
    | 11 | `"Hmsv"`      | `"14:35:00 UTC"`                  | flexible, 24h |
    | 12 | `"Hmv"`       | `"14:35 UTC"`                     | flexible, 24h |
    | 13 | `"hms"`       | `"2:35:00 PM"`                    | flexible, 12h |
    | 14 | `"hm"`        | `"2:35 PM"`                       | flexible, 12h |
    | 15 | `"h"`         | `"2 PM"`                          | flexible, 12h |
    | 16 | `"Ehm"`       | `"Tue 2:35 PM"`                   | flexible, 12h |
    | 17 | `"Ehms"`      | `"Tue 2:35:00 PM"`                | flexible, 12h |
    | 18 | `"EBhms"`     | `"Tue 2:35:00 in the afternoon"`  | flexible, 12h |
    | 19 | `"Bhms"`      | `"2:35:00 in the afternoon"`      | flexible, 12h |
    | 20 | `"EBhm"`      | `"Tue 2:35 in the afternoon"`     | flexible, 12h |
    | 21 | `"Bhm"`       | `"2:35 in the afternoon"`         | flexible, 12h |
    | 22 | `"Bh"`        | `"2 in the afternoon"`            | flexible, 12h |
    | 23 | `"hmsv"`      | `"2:35:00 PM UTC"`                | flexible, 12h |
    | 24 | `"hmv"`       | `"2:35 PM UTC"`                   | flexible, 12h |
    | 25 | `"ms"`        | `"35:00"`                         | flexible      |

    The names of the flexible time styles are CLDR skeletons, where each letter stands for a field:
    `H` is the hour (0-23), `h` the hour (1-12) with AM or PM, `B` the hour with a period of the day
    (e.g., "in the afternoon"), `m` the minute, `s` the second, `E` the day of the week, and `v` the
    time zone.

    The styles with the day of the week (`E`) need `datetime` values (or datetime strings); a `time`
    value without a date raises an error with them. The styles with the time zone (`v`) give its
    generic name for an aware value (e.g., `"ET"` for `America/New_York`), falling back to a name
    like `"UTC"` or an offset like `"-0500"` for a zone without one. A naive value is taken to be in
    UTC.

    Returns
    -------
    list[str]
        A list of formatted values is returned.

    Examples
    --------
    ```{python}
    from great_tables import vals

    vals.fmt_time(["05:32:17", "13:01:02"], time_style="h_m_s_p")
    ```
    """

    data, values = _frameless(x)

    pf_format = _fmt_time_formatter(
        data,
        time_style=time_style,
        pattern=pattern,
        locale=locale,
    )

    return _format_values(values, data, pf_format, compat=_is_time)


@expressive
def val_fmt_datetime(
    x: X,
    date_style: DateStyle = "iso",
    time_style: TimeStyle = "iso",
    format_str: str | None = None,
    sep: str = " ",
    pattern: str = "{x}",
    locale: str | None = None,
) -> list[str]:
    """
    Format values as datetimes.

    A date and time quoted in text, like when the data was last updated, should be written the way
    readers expect. The `vals.fmt_datetime()` function formats datetimes in a chosen date style and
    time style (or with a format string) and gives them back as strings, so that
    `vals.fmt_datetime("2024-01-05 13:05:00", date_style="month_day_year", time_style="h_m_p")` is
    `["January 5, 2024 1:05 PM"]`.

    Format input values to datetime values using one of 41 preset date styles and one of 25 preset
    time styles, or with a format string. Input can be in the form of `datetime` values, or strings
    in the ISO 8601 forms of `YYYY-MM-DD HH:MM:SS` or `YYYY-MM-DD`.

    Like the other `vals.fmt_*()` functions, `vals.fmt_datetime()` takes a single value, a list of
    values, or a Pandas or Polars Series, and returns a list of strings, one for each value. Given a
    Polars expression, it returns an expression that formats the values (as in
    `df.with_columns(vals.fmt_datetime(pl.col("x")))`).

    The [`fmt_datetime()`](`great_tables.GT.fmt_datetime`) method formats the cells of a table's
    columns in the same way, and says more about the options. The User Guide has more on this in
    [Formatting Values Outside a
    Table](../user-guide/formatting-values.qmd#formatting-values-outside-a-table).

    Parameters
    ----------
    x
        A list of values to be formatted.
    date_style
        The date style to use. By default this is the short name `"iso"` which corresponds to
        ISO 8601 date formatting. There are 41 date styles in total.
    time_style
        The time style to use. By default this is the short name `"iso"` which corresponds to how
        times are formatted within ISO 8601 datetime values. There are 25 time styles in total.
    format_str
        A format string to use instead of the preset styles. This can be a CLDR datetime pattern
        (e.g., `"EEEE, d MMMM y"`), which is localized using `locale=`, or a `strftime()` format
        string (any string containing `%`, e.g., `"%d.%m.%Y"`), which isn't localized. If
        `format_str=` is provided, the `date_style=`, `time_style=`, and `sep=` arguments are
        ignored.
    sep
        A string that separates the date and time components of the datetime string. The default is
        a space character (`" "`). This is ignored if `format_str=` is provided.
    pattern
        A formatting pattern that allows for decoration of the formatted value. The formatted value
        is represented by the `{x}` (which can be used multiple times, if needed) and all other
        characters will be interpreted as string literals.
    locale
        An optional locale identifier that can be used for formatting values according the locale's
        rules. Examples include `"en"` for English (United States) and `"fr"` for French (France).
        This can't be used with a `strftime()` format string in `format_str=`, since that isn't
        localized.

    Formatting with the `date_style` and `time_style` arguments
    -----------------------------------------------------------

    The date and time parts are formatted separately, with the styles of
    [`fmt_date()`](`great_tables.vals.fmt_date`) and [`fmt_time()`](`great_tables.vals.fmt_time`)
    (see those for tables of the styles and their output), and joined by `sep=`.

    Formatting with a pattern in `format_str=`
    ------------------------------------------

    A CLDR datetime pattern given to `format_str=` sets the fields to show and their order. In a
    pattern, runs of letters are fields (e.g., `y` for the year, `MMMM` for the month's name, `d` for
    the day, `EEEE` for the weekday's name, `HH` for the hour, and `mm` for the minute) and literal
    text with letters must be put in single quotes. See
    [`GT.fmt_datetime()`](`great_tables.GT.fmt_datetime`) for a table of the most common fields,
    and the [*Date-Time Patterns*](../user-guide/formatting-dates-and-times.qmd#date-time-patterns)
    section of the **User Guide** for all of them.

    Returns
    -------
    list[str]
        A list of formatted values is returned.

    Examples
    --------
    ```{python}
    from great_tables import vals

    vals.fmt_datetime(
        ["2025-01-01 09:30", "2025-07-14 17:45"],
        date_style="yMMMEd",
        time_style="hm",
    )
    ```

    A CLDR pattern in `format_str=` is localized:

    ```{python}
    vals.fmt_datetime(
        ["2025-01-01 09:30", "2025-07-14 17:45"],
        format_str="EEEE d MMMM y, HH:mm",
        locale="fr",
    )
    ```
    """

    data, values = _frameless(x)

    pf_format = _fmt_datetime_formatter(
        data,
        date_style=date_style,
        time_style=time_style,
        format_str=format_str,
        sep=sep,
        pattern=pattern,
        locale=locale,
    )

    return _format_values(values, data, pf_format, compat=_is_datetime)


@expressive
def val_fmt_markdown(
    x: X,
) -> list[str]:
    """
    Format Markdown text.

    Text in Markdown has to become HTML before a page can show it. The `vals.fmt_markdown()`
    function turns Markdown into HTML, as a table's cells are turned, and gives it back as strings,
    so that `vals.fmt_markdown("*a*")` is `["<em>a</em>"]`. It's the standalone version of
    [`GT.fmt_markdown()`](`great_tables.GT.fmt_markdown`), which describes the Markdown it reads.

    Like the other `vals.fmt_*()` functions, `vals.fmt_markdown()` takes a single value, a list of
    values, or a Pandas or Polars Series, and returns a list of strings, one for each value. Given a
    Polars expression, it returns an expression that formats the values (as in
    `df.with_columns(vals.fmt_markdown(pl.col("x")))`). The strings are HTML (for the elements that
    the Markdown becomes), so they go into a table's title or notes as
    [`html()`](`great_tables.html`) text.

    The User Guide has more on this in [Formatting Values Outside a
    Table](../user-guide/formatting-values.qmd#formatting-values-outside-a-table).

    Parameters
    ----------
    x
        A list of values to be formatted.

    Returns
    -------
    list[str]
        A list of formatted values is returned.

    Examples
    --------
    ```{python}
    from great_tables import vals

    text_1 = \"""
    ### This is Markdown.

    Markdown’s syntax is comprised entirely of
    punctuation characters, which punctuation
    characters have been carefully chosen so as
    to look like what they mean... assuming
    you’ve ever used email.
    \"""

    text_2 = \"""
    Info on Markdown syntax can be found
    [here](https://daringfireball.net/projects/markdown/).
    \"""

    vals.fmt_markdown([text_1, text_2])
    ```
    """

    data, values = _frameless(x)

    pf_format = _fmt_markdown_formatter(data)

    return _format_values(values, data, pf_format)


@expressive
def val_fmt_image(
    x: X,
    height: str | int | None = None,
    width: str | int | None = None,
    sep: str = " ",
    path: str | Path | None = None,
    file_pattern: str = "{}",
    encode: bool = True,
) -> list[str]:
    """Format image paths to generate images in cells.

    An image in a table's title or notes, like a logo, has to be written as HTML. The
    `vals.fmt_image()` function makes `<img>` elements from references to image files, sized and
    aligned as the images of a table's cells, and gives them back as strings.

    It's the standalone version of [`GT.fmt_image()`](`great_tables.GT.fmt_image`), which inserts
    graphics into body cells. Each value can make one or more images. The values need to contain
    some reference to an image file, either:
    (1) complete http/https or local paths to the files; (2) the file names, where a common path can
    be provided via `path=`; or (3) a fragment of the file name, where the `file_pattern=` argument
    helps to compose the entire file name and `path=` provides the path information. This should be
    expressly used on values that are *only* references to image files (i.e., no image references
    as part of a larger block of text). Multiple images can be made from one value by separating
    image references by commas. The `sep=` argument allows for a common separator to be applied
    between images.

    Like the other `vals.fmt_*()` functions, `vals.fmt_image()` takes a single value, a list of
    values, or a Pandas or Polars Series, and returns a list of strings, one for each value. Given a
    Polars expression, it returns an expression that formats the values (as in
    `df.with_columns(vals.fmt_image(pl.col("x")))`). The strings are HTML (for the `<img>`
    elements), so they go into a table's title or notes as [`html()`](`great_tables.html`) text.

    The User Guide has more on this in [Formatting Values Outside a
    Table](../user-guide/formatting-values.qmd#formatting-values-outside-a-table).

    Parameters
    ----------
    x
        A list of values to be formatted.
    height
        The height of the rendered images, as a CSS length string (e.g., `"30px"`) or a number of
        pixels.
    width
        The width of the rendered images, as a CSS length string or a number of pixels.
    sep
        In the output of images within a body cell, `sep=` provides the separator between each
        image.
    path
        An optional path to local image files or an HTTP/HTTPS URL.
        This is combined with the filenames to form the complete image paths.
    file_pattern
        The pattern to use for mapping input values in the body cells to the names of the graphics
        files. The string supplied should use `"{}"` in the pattern to map filename fragments to
        input strings.
    encode
        The option to always use Base64 encoding for image paths that are determined to be local. By
        default, this is `True`.

    Returns
    -------
    list[str]
        A list of formatted values is returned.

    Examples
    --------
    A complete URL to an image makes an `<img>` tag that refers to it, at the height given.

    ```{python}
    from great_tables import vals

    vals.fmt_image("https://posit-dev.github.io/great-tables/assets/GT_logo.svg", height=30)
    ```

    With `path=` and `file_pattern=`, the values can be fragments of the file names. Here, the
    values `"1"` and `"2,3"` refer to SVG files of Paris Metro line logos that come with Great
    Tables, and the second value makes two images. These are local files, so they're embedded in the
    HTML (with Base64 encoding).

    ```{python}
    from importlib.resources import files

    metro_images = files("great_tables") / "data/metro_images"

    imgs = vals.fmt_image(
        ["1", "2,3"], height=20, path=metro_images, file_pattern="metro_{}.svg"
    )

    [img[:80] for img in imgs]
    ```
    """
    data, values = _frameless(x)

    pf_format = _fmt_image_formatter(
        data,
        height=height,
        width=width,
        sep=sep,
        path=path,
        file_pattern=file_pattern,
        encode=encode,
        alt=None,
    )

    return _format_values(values, data, pf_format, compat=_is_str)
