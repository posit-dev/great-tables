# One Number and One Date, in Twelve Locales

*\[Rich HTML output --- view on the documentation site\]*

# About the data

The [exibble](../../../reference/data.exibble.md#great_tables.data.exibble) dataset is a small table of every common type of value, made for trying out the
formatting methods. This example takes the number and the date of one row, 8,880,000 and
Saturday, August 15, 2015, and writes them as software would for readers in twelve places. The
digits are grouped with commas, periods, spaces or apostrophes, the decimal mark is a period or
a comma, and the day, the month and the year come in a different order from one language to the
next.

# How it's built

The table uses Polars.

1.  **One row becomes twelve.** A cross join with a frame of the locales repeats the number and
    the date once for each, and `str.extract()` takes each locale's country code for its flag.
2.  **Each row is formatted in its own locale.** `locale=` applies to a whole method call, so a
    loop calls [fmt\_number()](../../../reference/GT.fmt_number.md#great_tables.GT.fmt_number) and [fmt\_date()](../../../reference/GT.fmt_date.md#great_tables.GT.fmt_date) once for each row, with `rows=[i]` and
    that row's locale.
3.  **Flexible date styles follow the locale's order.** `date_style="yMMMEd"` asks for the year,
    the short month, the day and the weekday, and each locale puts them in its own order, with its
    own words and marks. `"yQQQQ"` does the same for the quarter of the year.
4.  **Codes become flags.** [fmt\_flag()](../../../reference/GT.fmt_flag.md#great_tables.GT.fmt_flag) turns the two-letter country codes into flag icons,
    each with the country's name as its text alternative, and an empty label keeps their column
    narrow.

# The code

```python
import polars as pl

from great_tables import GT, data

# The locales to show, with the language and country each one is for
LOCALES = {
    "en-US": "English (United States)",
    "de-CH": "German (Switzerland)",
    "fr-FR": "French (France)",
    "es-MX": "Spanish (Mexico)",
    "pt-BR": "Portuguese (Brazil)",
    "pl-PL": "Polish (Poland)",
    "ru-RU": "Russian (Russia)",
    "tr-TR": "Turkish (Turkey)",
    "hu-HU": "Hungarian (Hungary)",
    "ar-EG": "Arabic (Egypt)",
    "ja-JP": "Japanese (Japan)",
    "zh-Hans-CN": "Chinese (China)",
}

# The number and the date of one row of exibble, repeated for every locale
honeydew = data.pl.exibble.filter(pl.col("char") == "honeydew").select("num", "date")

locales = (
    pl.DataFrame({"locale": list(LOCALES), "language": list(LOCALES.values())})
    .join(honeydew, how="cross")
    .select(
        "language",
        country=pl.col("locale").str.extract(r"-([A-Z]{2})$"),
        locale="locale",
        number="num",
        date=pl.col("date").str.to_date(),
        quarter=pl.col("date").str.to_date(),
    )
)

locales_table = (
    GT(locales, rowname_col="language")
    .tab_header(
        title="One Number and One Date, in Twelve Locales",
        subtitle="How the marks in a number, and the words and order of a date, change with the "
        "locale",
    )
    .tab_stubhead(label="Language")
    .cols_label(country="", locale="Locale", number="Number", date="Date", quarter="Quarter")
    .fmt_flag(columns="country")
    .cols_align(align="left", columns=["date", "quarter"])
    .tab_source_note(
        source_note="Every row formats the same number and date, those of the honeydew row."
    )
    .tab_source_note(source_note="Source: the exibble dataset.")
)

# Each row is formatted in its own locale
for i, locale in enumerate(LOCALES):
    locales_table = (
        locales_table.fmt_number(columns="number", rows=[i], decimals=2, locale=locale)
        .fmt_date(columns="date", rows=[i], date_style="yMMMEd", locale=locale)
        .fmt_date(columns="quarter", rows=[i], date_style="yQQQQ", locale=locale)
    )

locales_table
```

# API used

* [tab\_header()](../../../reference/GT.tab_header.md#great_tables.GT.tab_header), [tab\_stubhead()](../../../reference/GT.tab_stubhead.md#great_tables.GT.tab_stubhead), [cols\_label()](../../../reference/GT.cols_label.md#great_tables.GT.cols_label), [cols\_align()](../../../reference/GT.cols_align.md#great_tables.GT.cols_align),
  [tab\_source\_note()](../../../reference/GT.tab_source_note.md#great_tables.GT.tab_source_note)
* [fmt\_number()](../../../reference/GT.fmt_number.md#great_tables.GT.fmt_number), [fmt\_date()](../../../reference/GT.fmt_date.md#great_tables.GT.fmt_date) with `locale=` and `rows=`
* [fmt\_flag()](../../../reference/GT.fmt_flag.md#great_tables.GT.fmt_flag)

See also the User Guide on [formatting values](../../../user-guide/formatting-values.md) and
[row selection](../../../user-guide/row-selection.md).
