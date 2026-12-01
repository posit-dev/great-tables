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
