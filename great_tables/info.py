"""Information tables for common internationalization reference data.

The functions in this module return :class:`~great_tables.GT` tables that can
be used to explore values accepted by Great Tables formatters and locale
options. The reference data is provided by Babel (Unicode CLDR).
"""

from __future__ import annotations

from babel import Locale, localedata
from babel.core import get_global

from .gt import GT


def info_countries() -> GT:
    """Create a table of country and territory codes and English names.

    The ``country_code`` column contains two-letter territory identifiers;
    ISO 3166-1 alpha-2 country codes are included.
    """
    import pandas as pd

    territories = Locale.parse("en").territories
    rows = [
        {"country_code": code, "country_name": name}
        for code, name in territories.items()
        if len(code) == 2 and code.isalpha()
    ]
    data = pd.DataFrame(rows).sort_values("country_code").reset_index(drop=True)
    return GT(data)


def info_currencies() -> GT:
    """Create a table of currency codes, English names, and symbols.

    Currency information is sourced from Babel's Unicode CLDR data. The
    table includes currency codes known to the installed Babel version.
    """
    import pandas as pd

    locale = Locale.parse("en")
    currency_codes = get_global("all_currencies")
    rows = [
        {
            "currency_code": code,
            "currency_name": locale.currencies.get(code),
            "currency_symbol": locale.currency_symbols.get(code),
        }
        for code in currency_codes
    ]
    data = pd.DataFrame(rows).sort_values("currency_code").reset_index(drop=True)
    return GT(data)


def info_locales() -> GT:
    """Create a table of locale identifiers and their components.

    The ``locale`` column contains identifiers accepted by Babel, such as
    ``en``, ``en_US``, and ``fr_CA``.
    """
    import pandas as pd

    rows = []
    for locale_id in localedata.locale_identifiers():
        locale = Locale.parse(str(locale_id))
        rows.append(
            {
                "locale": str(locale),
                "language": locale.language,
                "territory": locale.territory,
                "script": locale.script,
                "variant": locale.variant,
            }
        )
    data = pd.DataFrame(rows).sort_values("locale").reset_index(drop=True)
    return GT(data)


__all__ = ("info_countries", "info_currencies", "info_locales")
