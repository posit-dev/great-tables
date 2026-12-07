# GT.fmt_time()

Format values as times.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_formats.py#L6127-L6324)

``` python
GT.fmt_time(
    columns=None,
    rows=None,
    time_style="iso",
    pattern="{x}",
    locale=None,
)
```

Times of day are often stored in the 24-hour ISO 8601 form `"14:35:09"`, and that form may need to change for a table's readers, perhaps to a 12-hour clock, to a shorter form without the seconds, or to the conventions of another language. The [`fmt_time()`](../reference/GT.fmt_time.md#great_tables.GT.fmt_time) method formats times with one of 25 preset time styles chosen in `time_style=`.

The default `"iso"` style keeps the ISO 8601 form (`"14:35:09"`), and `"iso-short"` drops the seconds (`"14:35"`). The 12-hour styles give `"2:35:09 PM"` (`"h_m_s_p"`), `"2:35 PM"` (`"h_m_p"`), and `"2 PM"` (`"h_p"`), and there are styles that name the period of the day instead, like `"Bhm"`, which gives `"2:35 in the afternoon"`.

The styles named with letters, like `"hm"`, are flexible styles, which adapt the order of the fields and the way that the period of the day is written to the locale, so `"hm"` gives `"2:35 PM"` in English, `"午後2:35"` with `locale="ja"`, and `"PM 2:35"` with `locale="ko"`. Some of the flexible styles add the day of the week (`"Ehm"` gives `"Sun 2:35 PM"` for a time on a Sunday) or the time zone (`"Hmv"` gives `"14:35 UTC"` for a time without a time zone).

The times can be `time` values or `datetime` values (as found in the time and datetime columns of Pandas and Polars DataFrames), where only the time part of a `datetime` is shown, or strings in an ISO 8601 form such as `"14:35:09"`, `"14:35"`, or `"2026-03-15 14:35:09"`. The result can be decorated with other text through `pattern=`, so `pattern="{x} ET"` with the `"h_m_p"` style gives `"2:35 PM ET"`.

The [*Formatting Times*](../user-guide/formatting-dates-and-times.md#formatting-times) section of the **User Guide** shows the time styles in use. For dates, there is [`fmt_date()`](../reference/GT.fmt_date.md#great_tables.GT.fmt_date), and both a date and a time can be formatted together with [`fmt_datetime()`](../reference/GT.fmt_datetime.md#great_tables.GT.fmt_datetime).

## Parameters

`columns: SelectExpr = None`  
The columns to target. Can either be a single column name or a series of column names provided in a list.

`rows: RowSelectExpr = None`  
In conjunction with `columns=`, we can specify which of their rows should undergo formatting. The default is all rows, resulting in all rows in targeted columns being formatted. Alternatively, we can supply a row index, a list of row indices, or (for Polars DataFrames) a Polars expression such as `pl.col("x") > 0`.

`time_style: TimeStyle = "iso"`  
The time style to use. By default this is the short name `"iso"` which corresponds to how times are formatted within ISO 8601 datetime values. There are 25 time styles in total, and they are listed in the *Formatting with the `time_style=` argument* section.

`pattern: str = "{x}"`  
A formatting pattern that allows for decoration of the formatted value. The formatted value is represented by the `{x}` (which can be used multiple times, if needed) and all other characters will be interpreted as string literals.

`locale: str | None = None`  
An optional locale identifier that can be used for formatting values according the locale's rules. Examples include `"en"` for English (United States) and `"fr"` for French (France).

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Compatibility Of Formatting Function With Data Values

[`fmt_time()`](../reference/GT.fmt_time.md#great_tables.GT.fmt_time) is compatible with body cells that hold `time` or `datetime` values (as found in the time and datetime columns of Pandas and Polars DataFrames) or strings. A string needs to be a time or a date and time in an ISO 8601 form (`"HH:MM:SS"`, `"HH:MM"`, or `"YYYY-MM-DD HH:MM:SS"`), and any other string raises an error, as does a date without a time (like `"2026-03-15"`), which [`fmt_date()`](../reference/GT.fmt_date.md#great_tables.GT.fmt_date) can format instead. Any other types of body cells are ignored during formatting. This is to say that cells of incompatible data types may be targeted, but there will be no attempt to format them, so a number like `1435` is left as it is.

An ignored cell keeps the output of any formatter applied to it earlier, which means that a column with mixed types can be formatted by several formatters in turn. Missing values are left unformatted as well, and they can be replaced with [`sub_missing()`](../reference/GT.sub_missing.md#great_tables.GT.sub_missing).

## Formatting With The `time_style=` Argument

We need to supply a preset time style to the `time_style=` argument. The time styles are numerous and can handle localization to any supported locale. Many of the time styles are termed flexible time formats and this means that their output will adapt to any `locale=` provided. That feature makes the flexible time formats a better option for locales other than `"en"` (the default locale).

The following table provides a listing of all time styles and their output values (corresponding to an input of `2000-02-29 14:35:00`). It is noted which of these represent 12- or 24-hour time.

|     | Time Style    | Output                           | Notes         |
|-----|---------------|----------------------------------|---------------|
| 1   | `"iso"`       | `"14:35:00"`                     | ISO 8601, 24h |
| 2   | `"iso-short"` | `"14:35"`                        | ISO 8601, 24h |
| 3   | `"h_m_s_p"`   | `"2:35:00 PM"`                   | 12h           |
| 4   | `"h_m_p"`     | `"2:35 PM"`                      | 12h           |
| 5   | `"h_p"`       | `"2 PM"`                         | 12h           |
| 6   | `"Hms"`       | `"14:35:00"`                     | flexible, 24h |
| 7   | `"Hm"`        | `"14:35"`                        | flexible, 24h |
| 8   | `"H"`         | `"14"`                           | flexible, 24h |
| 9   | `"EHm"`       | `"Tue 14:35"`                    | flexible, 24h |
| 10  | `"EHms"`      | `"Tue 14:35:00"`                 | flexible, 24h |
| 11  | `"Hmsv"`      | `"14:35:00 UTC"`                 | flexible, 24h |
| 12  | `"Hmv"`       | `"14:35 UTC"`                    | flexible, 24h |
| 13  | `"hms"`       | `"2:35:00 PM"`                   | flexible, 12h |
| 14  | `"hm"`        | `"2:35 PM"`                      | flexible, 12h |
| 15  | `"h"`         | `"2 PM"`                         | flexible, 12h |
| 16  | `"Ehm"`       | `"Tue 2:35 PM"`                  | flexible, 12h |
| 17  | `"Ehms"`      | `"Tue 2:35:00 PM"`               | flexible, 12h |
| 18  | `"EBhms"`     | `"Tue 2:35:00 in the afternoon"` | flexible, 12h |
| 19  | `"Bhms"`      | `"2:35:00 in the afternoon"`     | flexible, 12h |
| 20  | `"EBhm"`      | `"Tue 2:35 in the afternoon"`    | flexible, 12h |
| 21  | `"Bhm"`       | `"2:35 in the afternoon"`        | flexible, 12h |
| 22  | `"Bh"`        | `"2 in the afternoon"`           | flexible, 12h |
| 23  | `"hmsv"`      | `"2:35:00 PM UTC"`               | flexible, 12h |
| 24  | `"hmv"`       | `"2:35 PM UTC"`                  | flexible, 12h |
| 25  | `"ms"`        | `"35:00"`                        | flexible      |

The names of the flexible time styles are CLDR skeletons, where each letter stands for a field: `H` is the hour (0-23), `h` the hour (1-12) with AM or PM, `B` the hour with a period of the day (e.g., "in the afternoon"), `m` the minute, `s` the second, `E` the day of the week, and `v` the time zone.

The styles with the day of the week (`E`) need `datetime` values (or datetime strings); a `time` value without a date raises an error with them. The styles with the time zone (`v`) give its generic name for an aware value (e.g., `"ET"` for `America/New_York`), falling back to a name like `"UTC"` or an offset like `"-0500"` for a zone without one. A naive value is taken to be in UTC.

## Adapting Output To A Specific `locale`

This formatting method can adapt outputs according to a provided `locale` value. Examples include `"en"` for English (United States) and `"fr"` for French (France). The flexible time styles are the ones that are localized, as they follow the locale's conventions for the order of the fields and for the way that the period of the day and the day of the week are written. For instance, the `"hm"` style gives `"2:35 pm"` with `locale="en-GB"` and `"午後2:35"` with `locale="ja"`, the `"Bhm"` style gives `"2:35 après-midi"` with `locale="fr"`, and the `"EHm"` style gives `"So., 14:35"` with `locale="de"` for a time on a Sunday.

The `"iso"`, `"iso-short"`, `"h_m_s_p"`, `"h_m_p"`, and `"h_p"` styles are the same in every locale, so `"h_m_p"` gives `"2:35 PM"` with `locale="de"` as well. The choice between a 12-hour and a 24-hour clock is always made by the time style and not by the locale.

Note that a `locale` value provided here will override any global locale setting performed in [`GT()`](../reference/GT.md#great_tables.GT)'s own `locale` argument (it is settable there as a value received by all other methods that have a `locale` argument). More on this can be found in the [*Locales*](../user-guide/formatting-values.md#locales) section of the **User Guide**.

## Examples

Let's use the [exibble](../reference/data.exibble.md#great_tables.data.exibble) dataset to create a simple, two-column table (keeping only the `date` and `time` columns). With the [`fmt_time()`](../reference/GT.fmt_time.md#great_tables.GT.fmt_time) method, we'll format the `time` column to display times formatted with the `"h_m_s_p"` time style.

``` python
from great_tables import GT, exibble

exibble_mini = exibble[["date", "time"]]

(
    GT(exibble_mini)
    .fmt_time(columns="time", time_style="h_m_s_p")
)
```

| date       | time       |
|------------|------------|
| 2015-01-15 | 1:35:00 PM |
| 2015-02-15 | 2:40:00 PM |
| 2015-03-15 | 3:45:00 PM |
| 2015-04-15 | 4:50:00 PM |
| 2015-05-15 | 5:55:00 PM |
| 2015-06-15 | None       |
| None       | 7:10:00 PM |
| 2015-08-15 | 8:20:00 PM |

A flexible time style adapts to the locale. Here, the `"hm"` style is used to format the times for a table in Japanese.

``` python
(
    GT(exibble_mini, locale="ja")
    .fmt_time(columns="time", time_style="hm")
)
```

| date       | time     |
|------------|----------|
| 2015-01-15 | 午後1:35 |
| 2015-02-15 | 午後2:40 |
| 2015-03-15 | 午後3:45 |
| 2015-04-15 | 午後4:50 |
| 2015-05-15 | 午後5:55 |
| 2015-06-15 | None     |
| None       | 午後7:10 |
| 2015-08-15 | 午後8:20 |
