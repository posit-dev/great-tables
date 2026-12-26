"""
Information tables, for looking up the values that some arguments take.

`info.currencies()` shows the currency codes for `fmt_currency()`, `info.locales()` the locales for
the `locale=` argument of the formatting methods, and `info.flags()` the flags and country codes for
`fmt_flag()`. Each one returns a GT table.
"""

from __future__ import annotations

from ._info import currencies, flags, locales

__all__ = ("currencies", "flags", "locales")
