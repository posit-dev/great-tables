import re

import pytest

from great_tables import GT, info
from great_tables._tbl_data import _get_column_values, get_column_names, n_rows


def _body_cells(gt: GT, column: str) -> list[str]:
    # The rendered contents of a column's body cells
    html = gt.as_raw_html()
    return re.findall(rf'<td[^>]*headers="{column}"[^>]*>(.*?)</td>', html)


def test_currencies():
    gt = info.currencies()

    assert isinstance(gt, GT)
    assert n_rows(gt._tbl_data) == 176
    assert get_column_names(gt._tbl_data) == [
        "curr_name",
        "curr_code",
        "curr_number",
        "exponent",
        "value",
    ]
    assert "Currencies Supported in <strong>Great Tables</strong>" in gt.as_raw_html()


def test_currencies_formatted():
    gt = info.currencies(begins_with="h")

    assert _get_column_values(gt._tbl_data, "curr_code") == ["HKD", "HNL", "HRK", "HTG", "HUF"]
    assert _body_cells(gt, "curr_number") == ["344", "340", "191", "332", "348"]
    assert _body_cells(gt, "value") == ["HK$49.95", "L49.95", "kn49.95", "G49.95", "Ft49.95"]


def test_currencies_missing_codes():
    # IMP has no numeric code and XAU no number of subunits
    gt = info.currencies(begins_with="i")
    imp = _get_column_values(gt._tbl_data, "curr_code").index("IMP")
    assert _body_cells(gt, "curr_number")[imp] == "&mdash;"

    gt = info.currencies(begins_with="xau")
    assert _body_cells(gt, "exponent") == ["&mdash;"]


def test_currencies_begins_with_case():
    lower = _get_column_values(info.currencies(begins_with="eu")._tbl_data, "curr_code")
    upper = _get_column_values(info.currencies(begins_with="EU")._tbl_data, "curr_code")

    assert lower == upper == ["EUR"]


def test_locales():
    gt = info.locales()

    assert isinstance(gt, GT)
    assert n_rows(gt._tbl_data) == 574
    assert get_column_names(gt._tbl_data) == ["locale", "display_name", "group", "decimal", "value"]


def test_locales_formatted():
    gt = info.locales(begins_with="af")

    assert _get_column_values(gt._tbl_data, "locale") == ["af", "af-NA"]
    assert _body_cells(gt, "locale")[1] == (
        '<code>af-NA</code><br><span style="font-size:11px;">Afrikaans (Namibia)</span>'
    )
    # A separator that's a space is shown as a symbol
    assert _body_cells(gt, "group") == ["␠", "␠"]
    assert _body_cells(gt, "decimal") == [",", ","]
    assert _body_cells(gt, "value") == ["11 027,00", "11 027,00"]


def test_locales_display_name():
    # The territory, script and variant follow the language
    gt = info.locales(begins_with="sr-latn-ba")
    assert _get_column_values(gt._tbl_data, "display_name") == [
        "Serbian (Bosnia & Herzegovina, Latin)"
    ]


def test_locales_begins_with():
    locales = _get_column_values(info.locales(begins_with="FR")._tbl_data, "locale")

    assert "fr" in locales and "fr-CA" in locales
    assert all(locale.startswith("fr") for locale in locales)


def test_flags():
    gt = info.flags()

    assert isinstance(gt, GT)
    assert n_rows(gt._tbl_data) == 242
    assert get_column_names(gt._tbl_data) == [
        "flag",
        "country_name",
        "country_code_2",
        "country_code_3",
    ]

    codes = _get_column_values(gt._tbl_data, "country_code_2")
    assert "US" in codes and "EU" in codes

    flags = _body_cells(gt, "flag")
    assert all("<svg" in flag for flag in flags)


@pytest.mark.parametrize("begins_with", ["", 1, ["h"]])
def test_begins_with_invalid(begins_with):
    with pytest.raises(ValueError, match="must be a non-empty string"):
        info.currencies(begins_with=begins_with)


def test_begins_with_no_match():
    with pytest.raises(ValueError, match="No currency code begins with 'qq'"):
        info.currencies(begins_with="qq")

    with pytest.raises(ValueError, match="No locale identifier begins with 'qq'"):
        info.locales(begins_with="qq")


def test_long_table_scrolls():
    # Only a long table is given a height, with its column labels kept in view
    assert "height:620px" in info.currencies().as_raw_html()
    assert "height:620px" not in info.currencies(begins_with="h").as_raw_html()


def test_error_messages_point_to_info():
    with pytest.raises(ValueError, match=r"`info\.currencies\(\)` shows them all"):
        GT(info.currencies()._tbl_data).fmt_currency(columns="value", currency="QQQ")

    with pytest.raises(ValueError, match=r"`info\.locales\(\)` shows them all"):
        GT(info.currencies()._tbl_data).fmt_number(columns="value", locale="qq")
