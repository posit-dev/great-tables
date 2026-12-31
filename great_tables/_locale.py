from __future__ import annotations

import sys
from csv import DictReader
from functools import cache
from html import escape
from importlib.resources import files
from io import TextIOWrapper
from typing import TYPE_CHECKING, TypedDict, TypeVar, cast

if TYPE_CHECKING:
    from ._gt_data import GTData

    if sys.version_info >= (3, 11):
        from importlib.resources.abc import Traversable
    else:
        from importlib.abc import Traversable

DATA_MOD = files("great_tables") / "data"


T_Row = TypeVar("T_Row")


def read_csv(fname: Traversable, row_type: type[T_Row]) -> list[T_Row]:
    """Read a packaged CSV into rows typed as `row_type`, a TypedDict of `str` fields."""
    # The stdlib's `Traversable.open()` is typed without `newline=`, so wrap the binary stream
    with TextIOWrapper(fname.open("rb"), encoding="utf8", newline="") as f:
        reader = DictReader(f)
        rows = list(reader)

    # The cast below is only as good as this check that the header has every key of `row_type`
    missing = set(getattr(row_type, "__required_keys__", ())) - set(reader.fieldnames or ())
    if missing:
        raise RuntimeError(f"Internal Error, {fname.name} lacks the columns {sorted(missing)}.")
    return cast("list[T_Row]", rows)


def page_lang(data: GTData) -> str:
    """
    The `lang` of a table's page: the table's locale (`GT(locale=)`) as a language tag, as the
    gridwell IR has it, or `"en"` for a table without one.
    """
    locale = data._locale._locale if data._locale is not None else None
    return escape((locale or "en").replace("_", "-"))


class LocalesDict(TypedDict):
    locale: str
    lang_name: str
    lang_desc: str
    script_name: str
    script_desc: str
    territory_name: str
    territory_desc: str
    variant_name: str
    variant_desc: str
    chr_index: str
    decimal: str
    group: str
    percent_sign: str
    plus_sign: str
    minus_sign: str
    approx_sign: str
    exp_sign: str
    sup_exp: str
    per_mille: str
    infinity: str
    nan: str
    approx_pattern: str
    at_least_pattern: str
    at_most_pattern: str
    range_pattern: str
    decimal_format: str
    sci_format: str
    percent_format: str
    currency_format: str
    accounting_format: str
    default_numbering_system: str
    minimum_grouping_digits: str
    currency_code: str
    no_table_data_text: str
    sort_label_text: str
    filter_label_text: str
    search_placeholder_text: str
    page_next_text: str
    page_previous_text: str
    page_numbers_text: str
    page_info_text: str
    page_size_options_text: str
    page_next_label_text: str
    page_previous_label_text: str
    page_number_label_text: str
    page_jump_label_text: str
    page_size_options_label_text: str


class DefaultLocalesDict(TypedDict):
    default_locale: str
    base_locale: str


class CurrenciesDataDict(TypedDict):
    curr_code: str
    curr_number: str
    exponent: str
    curr_name: str
    symbol: str


class CurrencySymbolsDataDict(TypedDict):
    curr_symbol: str
    symbol: str


class FlagsDataDict(TypedDict):
    country_code_2: str
    country_code_3: str
    country_name: str
    country_flag: str


# The loaders below are cached, so every caller shares the same lists: treat them as read-only.


@cache
def _get_locales_data() -> list[LocalesDict]:
    fname = DATA_MOD / "x_locales.csv"

    return read_csv(fname, LocalesDict)


@cache
def _get_default_locales_data() -> list[DefaultLocalesDict]:
    fname = DATA_MOD / "x_default_locales.csv"
    return read_csv(fname, DefaultLocalesDict)


@cache
def _get_currencies_data() -> list[CurrenciesDataDict]:
    fname = DATA_MOD / "x_currencies.csv"

    return read_csv(fname, CurrenciesDataDict)


@cache
def _get_currency_symbols_data() -> list[CurrencySymbolsDataDict]:
    fname = DATA_MOD / "x_currency_symbols.csv"

    return read_csv(fname, CurrencySymbolsDataDict)


@cache
def _get_flags_data() -> list[FlagsDataDict]:
    fname = DATA_MOD / "x_flags.csv"

    return read_csv(fname, FlagsDataDict)


class DurationsDataDict(TypedDict):
    locale: str
    type: str
    week_zero: str
    week_one: str
    week_two: str
    week_few: str
    week_many: str
    week_other: str
    day_zero: str
    day_one: str
    day_two: str
    day_few: str
    day_many: str
    day_other: str
    hour_zero: str
    hour_one: str
    hour_two: str
    hour_few: str
    hour_many: str
    hour_other: str
    minute_zero: str
    minute_one: str
    minute_two: str
    minute_few: str
    minute_many: str
    minute_other: str
    second_zero: str
    second_one: str
    second_two: str
    second_few: str
    second_many: str
    second_other: str


@cache
def _get_durations_data() -> list[DurationsDataDict]:
    fname = DATA_MOD / "x_durations.csv"

    return read_csv(fname, DurationsDataDict)
