from __future__ import annotations

from collections.abc import Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from . import loc, style
from ._helpers import html, md, system_fonts
from ._locale import _get_currencies_data, _get_flags_data, _get_locales_data
from ._tbl_data import frame_from_dict

if TYPE_CHECKING:
    from ._locale import LocalesDict
    from ._tbl_data import DataFrameLike
    from .gt import GT

T = TypeVar("T", bound=Mapping[str, Any])


def currencies(begins_with: str | None = None) -> GT:
    """View a table of the currencies that can be used in `fmt_currency()`.

    The `currency=` argument of [`fmt_currency()`](`great_tables.GT.fmt_currency`) takes a
    three-letter currency code, like `"USD"` or `"EUR"`, and a code that isn't one of the supported
    ones raises a `ValueError`. The `info.currencies()` function shows them all in a table: the
    name of each currency, its three-letter code, its numeric code, its number of subunits (the
    number of decimal places it's given by default) and the value `49.95` formatted in it.

    There are 176 currencies, which makes for a long table. To find one, give the first letters of
    its code to `begins_with=`.

    Parameters
    ----------
    begins_with
        Show only the currencies whose code begins with these letters (case doesn't matter), so
        `begins_with="e"` shows `EGP`, `ERN`, `ETB` and `EUR`. The default shows all of them. Letters
        that no code begins with raise a `ValueError`.

    Returns
    -------
    GT
        A GT table of the currencies.

    Examples
    --------
    Let's get a table of the currencies whose code begins with `"h"`.

    ```{python}
    from great_tables import info

    info.currencies(begins_with="h")
    ```
    """
    rows = _filter_rows(_get_currencies_data(), "curr_code", begins_with, "currency code")

    data = frame_from_dict(
        {
            "curr_name": [row["curr_name"] for row in rows],
            "curr_code": [row["curr_code"] for row in rows],
            "curr_number": [_int_or_none(row["curr_number"]) for row in rows],
            "exponent": [_int_or_none(row["exponent"]) for row in rows],
            "value": [49.95] * len(rows),
        }
    )

    gt = _info_table(
        data,
        len(rows),
        title="Currencies Supported in **Great Tables**",
        subtitle="Currency codes are used in the `fmt_currency()` method.",
    )

    # Each value is formatted in the currency of its own row
    for i, row in enumerate(rows):
        gt = gt.fmt_currency(columns="value", rows=[i], currency=row["curr_code"])

    # With a missing value, a Pandas column of these integers is a float one, so it's formatted
    return (
        gt.fmt_integer(columns=["curr_number", "exponent"], use_seps=False)
        .sub_missing(columns=["curr_number", "exponent"])
        .cols_label(
            curr_name=html("Currency<br>Name"),
            curr_code=html("Alpha<br>Code"),
            curr_number=html("Numeric<br>Code"),
            exponent=html("No. of<br>Subunits"),
            value=html("Formatted<br>Currency"),
        )
        .cols_width(
            curr_name="325px", curr_code="75px", curr_number="85px", exponent="85px", value="125px"
        )
        .tab_style(
            style=style.text(font=[*system_fonts("monospace-code")], size="12px"),
            locations=loc.body(columns=["curr_code", "curr_number"]),
        )
    )


def locales(begins_with: str | None = None) -> GT:
    """View a table of the locales that can be used in formatting.

    Many of the `fmt_*()` methods, like [`fmt_number()`](`great_tables.GT.fmt_number`) and
    [`fmt_currency()`](`great_tables.GT.fmt_currency`), have a `locale=` argument that formats
    values the way they're written in a language and region, and `GT(locale=)` sets one for the
    whole table. The `info.locales()` function shows all of the supported locales in a table: each
    locale's identifier and name, its group (thousands) separator and decimal mark, and the value
    `11027` formatted with `fmt_number()` in it. A separator that's a space (a no-break space or a
    narrow one) is shown as `␠`.

    A language's locale can also be given with its default region, as `"en-US"`, `"de-DE"` or
    `"fr-FR"`: these are the same as `"en"`, `"de"` and `"fr"`, whose names in the table show that
    region.

    There are 574 locales, which makes for a long table. To find one, give the first letters of its
    identifier to `begins_with=`.

    Parameters
    ----------
    begins_with
        Show only the locales whose identifier begins with these letters (case doesn't matter), so
        `begins_with="de"` shows `de` and its regional variants, like `de-AT` and `de-CH`. The
        default shows all of them. Letters that no identifier begins with raise a `ValueError`.

    Returns
    -------
    GT
        A GT table of the locales.

    Examples
    --------
    Let's get a table of the locales whose identifier begins with `"fr"`.

    ```{python}
    from great_tables import info

    info.locales(begins_with="fr")
    ```
    """
    rows = _filter_rows(_get_locales_data(), "locale", begins_with, "locale identifier")

    data = frame_from_dict(
        {
            "locale": [row["locale"] for row in rows],
            "display_name": [_locale_display_name(row) for row in rows],
            "group": [_show_space(row["group"]) for row in rows],
            "decimal": [row["decimal"] for row in rows],
            "value": [11027] * len(rows),
        }
    )

    gt = _info_table(
        data,
        len(rows),
        title="Locales Supported in **Great Tables**",
        subtitle="Locale identifiers are used in the `locale=` argument of many `fmt_*()` methods.",
    )

    # Each value is formatted in the locale of its own row
    for i, row in enumerate(rows):
        gt = gt.fmt_number(columns="value", rows=[i], locale=row["locale"])

    return (
        gt.cols_merge(
            columns=["locale", "display_name"],
            pattern='<code>{0}</code><br><span style="font-size:11px;">{1}</span>',
        )
        .cols_label(
            locale="Locale", group="Group", decimal="Decimal", value=html("Formatted<br>Value")
        )
        .cols_align(align="center", columns=["group", "decimal"])
        .cols_width(locale="400px", group="100px", decimal="100px", value="150px")
        .tab_style(style=style.text(size="32px"), locations=loc.body(columns=["group", "decimal"]))
    )


def flags() -> GT:
    """View a table of the flags that can be used in `fmt_flag()`.

    The [`fmt_flag()`](`great_tables.GT.fmt_flag`) method replaces country codes with flag icons.
    The `info.flags()` function shows every flag it has in a table, with the name of the country
    (or other entity, like the European Union) and its two-letter and three-letter codes. Either
    code can be used in `fmt_flag()`.

    Returns
    -------
    GT
        A GT table of the flags.

    Examples
    --------
    Let's get the table of flags.

    ```{python}
    from great_tables import info

    info.flags()
    ```
    """
    rows = _get_flags_data()

    data = frame_from_dict(
        {
            "flag": [row["country_code_2"] for row in rows],
            "country_name": [row["country_name"] for row in rows],
            "country_code_2": [row["country_code_2"] for row in rows],
            "country_code_3": [row["country_code_3"] for row in rows],
        }
    )

    gt = _info_table(
        data,
        len(rows),
        title="Flags Usable in **Great Tables**",
        subtitle="Flags like these can be used with the `fmt_flag()` method.",
    )

    return (
        gt.fmt_flag(columns="flag")
        .cols_label(
            flag="", country_name="Entity", country_code_2="Alpha-2", country_code_3="Alpha-3"
        )
        .cols_align(align="center", columns="flag")
        .cols_width(
            flag="80px", country_name="400px", country_code_2="120px", country_code_3="120px"
        )
        .tab_style(
            style=style.text(font=[*system_fonts("monospace-code")], size="12px"),
            locations=loc.body(columns=["country_name", "country_code_2", "country_code_3"]),
        )
        .tab_style(
            style=style.borders(sides=["left", "right"], color="lightblue", weight="1.5px"),
            locations=loc.body(columns="country_name"),
        )
        .tab_style(style=style.fill(color="white"), locations=loc.body(columns="flag"))
    )


def _info_table(data: DataFrameLike, n_rows: int, title: str, subtitle: str) -> GT:
    # The look shared by the info tables, as in R gt: a large left-aligned title, capitalized
    # column labels that stay in view while a long table scrolls, and no table lines
    from .gt import GT

    return (
        GT(data)
        .tab_header(title=md(title), subtitle=md(subtitle))
        .opt_all_caps()
        .opt_stylize(style=6)
        .opt_align_table_header(align="left")
        .opt_horizontal_padding(scale=2)
        .opt_vertical_padding(scale=0.8)
        .tab_options(
            # A short table (from `begins_with=`) isn't given the height, which would leave a gap
            container_height="620px" if n_rows > 15 else None,
            heading_title_font_size="24px",
            heading_subtitle_font_size="18px",
            heading_padding="8px",
            table_border_top_style="none",
            table_border_bottom_style="none",
            heading_border_bottom_style="none",
            column_labels_border_top_style="none",
            column_labels_border_bottom_style="none",
            table_body_border_top_style="none",
            table_body_border_bottom_style="none",
            table_body_hlines_style="none",
        )
        .tab_style(
            style=style.css("position: sticky; top: 0; z-index: 10;"),
            locations=loc.column_labels(),
        )
    )


def _filter_rows(rows: list[T], key: str, begins_with: str | None, noun: str) -> list[T]:
    if begins_with is None:
        return rows

    if not isinstance(begins_with, str) or begins_with == "":
        raise ValueError("`begins_with=` must be a non-empty string, or `None` for all rows.")

    prefix = begins_with.casefold()
    filtered = [row for row in rows if row[key].casefold().startswith(prefix)]

    if not filtered:
        raise ValueError(f"No {noun} begins with {begins_with!r}.")

    return filtered


def _int_or_none(x: str) -> int | None:
    # The CSVs have an empty value or `NA` where a currency has no numeric code or subunits
    return int(x) if x.isdigit() else None


def _locale_display_name(row: LocalesDict) -> str:
    # As in R gt: the language, then the territory, script and variant that the locale has, as
    # in "Serbian (Bosnia & Herzegovina, Latin)"
    details = [row[k] for k in ("territory_desc", "script_desc", "variant_desc") if row[k]]

    return f"{row['lang_desc']} ({', '.join(details)})" if details else row["lang_desc"]


def _show_space(mark: str) -> str:
    # A separator that's a space would be invisible, so U+2420 (SYMBOL FOR SPACE) stands for it
    return "␠" if mark.isspace() else mark
