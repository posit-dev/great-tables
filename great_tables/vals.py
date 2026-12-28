# ruff: noqa: I001

"""
Formatting for single values (or lists of them), outside of a table.

Each `vals.fmt_*()` function takes the same options as the `GT.fmt_*()` method of its name,
and gives a list of formatted strings.
"""

from __future__ import annotations

from ._formats_vals import (
    val_fmt_number as fmt_number,
    val_fmt_integer as fmt_integer,
    val_fmt_scientific as fmt_scientific,
    val_fmt_engineering as fmt_engineering,
    val_fmt_number_si as fmt_number_si,
    val_fmt_percent as fmt_percent,
    val_fmt_partsper as fmt_partsper,
    val_fmt_currency as fmt_currency,
    val_fmt_roman as fmt_roman,
    val_fmt_fraction as fmt_fraction,
    val_fmt_chem as fmt_chem,
    val_fmt_email as fmt_email,
    val_fmt_index as fmt_index,
    val_fmt_url as fmt_url,
    val_fmt_bytes as fmt_bytes,
    val_fmt_duration as fmt_duration,
    val_fmt_date as fmt_date,
    val_fmt_time as fmt_time,
    val_fmt_datetime as fmt_datetime,
    val_fmt_markdown as fmt_markdown,
    val_fmt_image as fmt_image,
)

__all__ = [
    "fmt_bytes",
    "fmt_chem",
    "fmt_currency",
    "fmt_date",
    "fmt_datetime",
    "fmt_duration",
    "fmt_email",
    "fmt_engineering",
    "fmt_fraction",
    "fmt_image",
    "fmt_index",
    "fmt_integer",
    "fmt_markdown",
    "fmt_number",
    "fmt_number_si",
    "fmt_partsper",
    "fmt_percent",
    "fmt_roman",
    "fmt_scientific",
    "fmt_time",
    "fmt_url",
]
