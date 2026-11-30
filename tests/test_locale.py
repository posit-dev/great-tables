import sys
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import TYPE_CHECKING, cast

import pytest

from great_tables._locale import (
    FlagsDataDict,
    Locale,
    _get_currencies_data,
    _get_default_locales_data,
    _get_durations_data,
    _get_flags_data,
    _get_locales_data,
    read_csv,
)

if TYPE_CHECKING:
    if sys.version_info >= (3, 11):
        from importlib.resources.abc import Traversable
    else:
        from importlib.abc import Traversable


def test_locale_default():
    loc = Locale()

    assert loc._locale == "en"


def test_locale_none_becomes_en():
    loc = Locale(None)

    assert loc._locale == "en"


def test_locale_empty_string_becomes_en():
    loc = Locale("")

    assert loc._locale == "en"


def test_locale_custom():
    loc = Locale("fr")

    assert loc._locale == "fr"


def test_get_locales_data():
    result = _get_locales_data()

    assert isinstance(result, list)
    assert len(result) > 0
    assert "locale" in result[0]


def test_get_default_locales_data():
    result = _get_default_locales_data()

    assert isinstance(result, list)
    assert len(result) > 0
    assert "default_locale" in result[0]


def test_get_currencies_data():
    result = _get_currencies_data()

    assert isinstance(result, list)
    assert len(result) > 0
    assert "curr_code" in result[0]


def test_get_flags_data():
    result = _get_flags_data()

    assert isinstance(result, list)
    assert len(result) > 0
    assert "country_code_2" in result[0]


def test_get_durations_data():
    result = _get_durations_data()

    assert isinstance(result, list)
    assert len(result) > 0
    assert "locale" in result[0]


@pytest.mark.parametrize(
    "loader",
    [
        _get_locales_data,
        _get_default_locales_data,
        _get_currencies_data,
        _get_flags_data,
        _get_durations_data,
    ],
)
def test_locale_data_is_cached(loader: Callable[[], Sequence[object]]) -> None:
    # Formatters call these per column (currencies: per cell), so re-reading the CSV is costly
    assert loader() is loader()


def test_read_csv_rejects_missing_columns(tmp_path: Path) -> None:
    fname = tmp_path / "x_flags.csv"
    fname.write_text("country_code_2,country_name\nIT,Italy\n", encoding="utf8")

    with pytest.raises(
        RuntimeError, match=r"x_flags.csv lacks the columns \['country_code_3', 'country_flag'\]"
    ):
        # files() returns a Path at runtime too; the stubs just don't match Traversable exactly
        read_csv(cast("Traversable", fname), FlagsDataDict)
