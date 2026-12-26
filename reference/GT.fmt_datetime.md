# GT.fmt\_datetime()

Format values as datetimes.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_formats.py#L7039-L7337)

```python
GT.fmt_datetime(
    columns=None,
    rows=None,
    date_style="iso",
    time_style="iso",
    format_str=None,
    sep=" ",
    pattern="{x}",
    locale=None,
)
```

Datetimes, such as timestamps of events or of updates to records, are commonly stored in the ISO
8601 form `"2026-03-15 14:35:09"`, which is precise but not always the most readable form for a
table.

The [`fmt_datetime()`](GT.fmt_datetime.md#great_tables.GT.fmt_datetime) method formats both parts of a datetime
in one of two ways. The first combines one of the 41 preset date styles of
[`fmt_date()`](GT.fmt_date.md#great_tables.GT.fmt_date) (in `date_style=`) with one of the 25 preset time
styles of [`fmt_time()`](GT.fmt_time.md#great_tables.GT.fmt_time) (in `time_style=`), joining the formatted
date and time with a space, or with the string given to `sep=`. With the defaults, the output is
in the ISO 8601 form (`"2026-03-15 14:35:09"`), while `date_style="m_day_year"` and
`time_style="h_m_p"` give `"Mar 15, 2026 2:35 PM"`, and adding `sep=" at "` gives
`"Mar 15, 2026 at 2:35 PM"`.

The second way is to give a pattern to `format_str=`, which sets every field and the text
between them, so the CLDR pattern `"EEEE, MMMM d 'at' h:mm a"` gives
`"Sunday, March 15 at 2:35 PM"` and the pattern `"QQQQ y"` gives `"1st quarter 2026"`. A
`strftime()` format string, like `"%Y-%m-%d %H:%M"` (giving `"2026-03-15 14:35"`), can be used
in `format_str=` as well.

The datetimes can be `datetime` values (as found in the datetime columns of Pandas and Polars
DataFrames) or strings in an ISO 8601 form, where a string without a time (like `"2026-03-15"`)
is taken to be at midnight. The preset styles and the CLDR patterns adapt to a locale, and the
result can be decorated with other text through `pattern=`, so `pattern="Updated {x}"` gives
`"Updated Mar 15, 2026 2:35 PM"` with the styles above.

The [*Date-Times*](../user-guide/formatting-dates-and-times.md#date-times) and
[*Date-Time Patterns*](../user-guide/formatting-dates-and-times.md#date-time-patterns) sections
of the **User Guide** show datetimes being formatted with both styles and patterns.

## Parameters

::: {.definition-list}

* `columns: SelectExpr = None`
  - The columns to target. Can either be a single column name or a series of column names
    provided in a list.
* `rows: RowSelectExpr = None`
  - In conjunction with `columns=`, we can specify which of their rows should undergo
    formatting. The default is all rows, resulting in all rows in targeted columns being
    formatted. Alternatively, we can supply a row index, a list of row indices, a Narwhals
    expression such as `nw.col("x") > 0`, or (for Polars DataFrames) a Polars expression such as
    `pl.col("x") > 0`.
* `date_style: DateStyle = "iso"`
  - The date style to use. By default this is the short name `"iso"` which corresponds to
    ISO 8601 date formatting. There are 41 date styles in total, and they are listed in the
    *Formatting with the `date_style=` and `time_style=` arguments* section.
* `time_style: TimeStyle = "iso"`
  - The time style to use. By default this is the short name `"iso"` which corresponds to how
    times are formatted within ISO 8601 datetime values. There are 25 time styles in total.
* `format_str: str | None = None`
  - A format string to use instead of the preset styles. This can be a CLDR datetime pattern
    (e.g., `"EEEE, d MMMM y"`), which is localized using `locale=` (or the table locale), or a
    `strftime()` format string (any string containing `%`, e.g., `"%d.%m.%Y"`), which isn't
    localized. If `format_str=` is provided, the `date_style=`, `time_style=`, and `sep=`
    arguments are ignored.
* `sep: str = " "`
  - A string that separates the date and time components of the datetime string. The default is
    a space character (`" "`). This is ignored if `format_str=` is provided.
* `pattern: str = "{x}"`
  - A formatting pattern that allows for decoration of the formatted value. The formatted value
    is represented by the `{x}` (which can be used multiple times, if needed) and all other
    characters will be interpreted as string literals.
* `locale: str | None = None`
  - An optional locale identifier that can be used for formatting values according the locale's
    rules. Examples include `"en"` for English (United States) and `"fr"` for French (France).
    This can't be used with a `strftime()` format string in `format_str=`, since that isn't
    localized (with one, a table locale set in [`GT()`](GT.md#great_tables.GT) is ignored).

:::

## Returns

::: {.definition-list}

* `GT`
  - The GT object is returned. This is the same object that the method is called on so that we
    can facilitate method chaining.

:::

## Compatibility Of Formatting Function With Data Values

[`fmt_datetime()`](GT.fmt_datetime.md#great_tables.GT.fmt_datetime) is compatible with body cells that hold
`datetime` values (as found in the datetime columns of Pandas and Polars DataFrames) or strings.
A string needs to be in an ISO 8601 form (`"YYYY-MM-DD HH:MM:SS"`, with either a space or a `T`
between the date and the time, or `"YYYY-MM-DD"` for midnight), and any other string raises an
error. Any other types of body cells are ignored during formatting. This is to say that cells of
incompatible data types may be targeted, but there will be no attempt to format them, so `date`
and `time` values (which [`fmt_date()`](GT.fmt_date.md#great_tables.GT.fmt_date) and
[`fmt_time()`](GT.fmt_time.md#great_tables.GT.fmt_time) can format) and numbers such as Unix timestamps are
left as they are.

An ignored cell keeps the output of any formatter applied to it earlier, which means that a
column with mixed types can be formatted by several formatters in turn. Missing values are left
unformatted as well, and they can be replaced with
[`sub_missing()`](GT.sub_missing.md#great_tables.GT.sub_missing).

## Formatting With The `date_style=` And `time_style=` Arguments

If not supplying a formatting string to `format_str=` we need to supply a preset date style to
the `date_style=` argument and a preset time style to the `time_style=` argument. The date and
time parts are formatted separately and joined by `sep=`. The styles are numerous and can
handle localization to any supported locale. Those termed flexible adapt their output to any
`locale=` provided: the order of the fields, the punctuation, and even which fields are
abbreviated follow the locale's conventions. That feature makes the flexible formats a better
option for locales other than `"en"` (the default locale).

The following table provides a listing of all date styles and their output values
(corresponding to an input of `2000-02-29 14:35:00`).

|     | Date Style              | Output                         | Notes    |
| --- | ----------------------- | ------------------------------ | -------- |
| 1   | `"iso"`                 | `"2000-02-29"`                 | ISO 8601 |
| 2   | `"wday_month_day_year"` | `"Tuesday, February 29, 2000"` |          |
| 3   | `"wd_m_day_year"`       | `"Tue, Feb 29, 2000"`          |          |
| 4   | `"wday_day_month_year"` | `"Tuesday 29 February 2000"`   |          |
| 5   | `"month_day_year"`      | `"February 29, 2000"`          |          |
| 6   | `"m_day_year"`          | `"Feb 29, 2000"`               |          |
| 7   | `"day_m_year"`          | `"29 Feb 2000"`                |          |
| 8   | `"day_month_year"`      | `"29 February 2000"`           |          |
| 9   | `"day_month"`           | `"29 February"`                |          |
| 10  | `"day_m"`               | `"29 Feb"`                     |          |
| 11  | `"year"`                | `"2000"`                       |          |
| 12  | `"month"`               | `"February"`                   |          |
| 13  | `"day"`                 | `"29"`                         |          |
| 14  | `"year.mn.day"`         | `"2000/02/29"`                 |          |
| 15  | `"y.mn.day"`            | `"00/02/29"`                   |          |
| 16  | `"year_week"`           | `"2000-W09"`                   | ISO 8601 |
| 17  | `"year_quarter"`        | `"2000-Q1"`                    |          |
| 18  | `"yMd"`                 | `"2/29/2000"`                  | flexible |
| 19  | `"yMEd"`                | `"Tue, 2/29/2000"`             | flexible |
| 20  | `"yMMM"`                | `"Feb 2000"`                   | flexible |
| 21  | `"yMMMM"`               | `"February 2000"`              | flexible |
| 22  | `"yMMMd"`               | `"Feb 29, 2000"`               | flexible |
| 23  | `"yMMMEd"`              | `"Tue, Feb 29, 2000"`          | flexible |
| 24  | `"GyMd"`                | `"2/29/2000 AD"`               | flexible |
| 25  | `"GyMMMd"`              | `"Feb 29, 2000 AD"`            | flexible |
| 26  | `"GyMMMEd"`             | `"Tue, Feb 29, 2000 AD"`       | flexible |
| 27  | `"yM"`                  | `"2/2000"`                     | flexible |
| 28  | `"Md"`                  | `"2/29"`                       | flexible |
| 29  | `"MEd"`                 | `"Tue, 2/29"`                  | flexible |
| 30  | `"MMMd"`                | `"Feb 29"`                     | flexible |
| 31  | `"MMMEd"`               | `"Tue, Feb 29"`                | flexible |
| 32  | `"MMMMd"`               | `"February 29"`                | flexible |
| 33  | `"GyMMM"`               | `"Feb 2000 AD"`                | flexible |
| 34  | `"yQQQ"`                | `"Q1 2000"`                    | flexible |
| 35  | `"yQQQQ"`               | `"1st quarter 2000"`           | flexible |
| 36  | `"Gy"`                  | `"2000 AD"`                    | flexible |
| 37  | `"y"`                   | `"2000"`                       | flexible |
| 38  | `"M"`                   | `"2"`                          | flexible |
| 39  | `"MMM"`                 | `"Feb"`                        | flexible |
| 40  | `"d"`                   | `"29"`                         | flexible |
| 41  | `"Ed"`                  | `"29 Tue"`                     | flexible |

The `"year_week"` style gives the ISO 8601 week date in every locale: weeks start on Monday,
week 1 is the week containing the first Thursday of the year, and the year shown is the one the
week belongs to (so `2024-12-30` is `"2025-W01"`).

The following table provides a listing of all time styles and their output values
(corresponding to an input of `2000-02-29 14:35:00`). It is noted which of these represent 12-
or 24-hour time.

|     | Time Style    | Output                           | Notes         |
| --- | ------------- | -------------------------------- | ------------- |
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

The styles with the time zone (`v`) give its generic name for an aware value (e.g., `"ET"` for
`America/New_York`), falling back to a name like `"UTC"` or an offset like `"-0500"` for a zone
without one. A naive value is taken to be in UTC.

## Formatting With A Pattern In `format_str=`

For full control over the output, a CLDR datetime pattern can be given to `format_str=`. In a
pattern, runs of letters are fields that are replaced with parts of the datetime, and the
length of a run sets the form of that field. Literal text that has letters must be put in
single quotes (e.g., `"h 'o''clock' a"`, where `''` is a single quote). Some of the fields are:

| Field             | Letters                  | Output for `2000-02-29 14:35:07`                    |
| ----------------- | ------------------------ | --------------------------------------------------- |
| year              | `y`, `yy`                | `"2000"`, `"00"`                                    |
| quarter           | `Q`, `QQQ`, `QQQQ`       | `"1"`, `"Q1"`, `"1st quarter"`                      |
| month             | `M`, `MM`, `MMM`, `MMMM` | `"2"`, `"02"`, `"Feb"`, `"February"`                |
| day of the month  | `d`, `dd`                | `"29"`, `"29"`                                      |
| day of the week   | `E`, `EEEE`              | `"Tue"`, `"Tuesday"`                                |
| hour (1-12)       | `h`, `hh`                | `"2"`, `"02"`                                       |
| hour (0-23)       | `H`, `HH`                | `"14"`, `"14"`                                      |
| AM or PM          | `a`                      | `"PM"`                                              |
| period of the day | `B`                      | `"in the afternoon"`                                |
| minute            | `mm`                     | `"35"`                                              |
| second            | `ss`                     | `"07"`                                              |
| time zone         | `z`, `zzzz`, `xxx`       | `"UTC"`, `"Coordinated Universal Time"`, `"+00:00"` |

Every field, with all of its forms and their output, is described in the
[*Date-Time Patterns*](../user-guide/formatting-dates-and-times.md#date-time-patterns) section
of the **User Guide**. The output of a pattern is localized (e.g., `"EEEE, d MMMM y"` gives
`"Dienstag, 29 Februar 2000"` with `locale="de"`), though the pattern itself fixes the order of
the fields and the punctuation.

A `strftime()` format string can be used instead (any value with `%` is treated as one). Its
output isn't localized, so it can't be used together with `locale=`.

## Adapting Output To A Specific `locale`

This formatting method can adapt outputs according to a provided `locale` value. Examples
include `"en"` for English (United States) and `"fr"` for French (France). The date and time
styles are localized just as they are in [`fmt_date()`](GT.fmt_date.md#great_tables.GT.fmt_date) and
[`fmt_time()`](GT.fmt_time.md#great_tables.GT.fmt_time), so the flexible styles follow the locale's order of
fields and punctuation while the others only have their names translated. As an example,
`date_style="yMMMd"` and `time_style="Hm"` give `"15. März 2026 14:35"` with `locale="de"` and
`"2026年3月15日 14:35"` with `locale="ja"`, while `date_style="month_day_year"` gives
`"März 15, 2026 14:35:09"` with `locale="de"`.

With a CLDR pattern in `format_str=`, the names of months, weekdays, and periods of the day are
translated, though the pattern keeps its order of fields and its punctuation
(`"EEEE d MMMM y, HH:mm"` gives `"dimanche 15 mars 2026, 14:35"` with `locale="fr"`). A
`strftime()` format string isn't localized at all, and so giving one along with `locale=` raises
an error.

Note that a `locale` value provided here will override any global locale setting performed in
[`GT()`](GT.md#great_tables.GT)\'s own `locale` argument (it is settable there as a value received by
all other methods that have a `locale` argument). More on this can be found in the
[*Locales*](../user-guide/formatting-values.md#locales) section of the **User Guide**.

## Examples

Let's use the [exibble](data.exibble.md#great_tables.data.exibble) dataset to create a simple, two-column table (keeping only the `date`
and `time` columns). With the `fmt_datetime()` method, we'll format the `date` column to display
dates formatted with the `"month_day_year"` date style and the `time` column to display times
formatted with the `"h_m_s_p"` time style.

```{.python .cell-code}
from great_tables import GT, exibble

exibble_mini = exibble[["date", "time"]]

(
    GT(exibble_mini)
    .fmt_datetime(
        columns="date",
        date_style="month_day_year",
        time_style="h_m_s_p"
    )
)
```

*\[Rich HTML output --- view on the documentation site\]*

With a CLDR pattern in `format_str=`, we choose the fields and their order ourselves. The
names of the weekdays and months are still localized, here for a table in French.

```{.python .cell-code}
(
    GT(exibble_mini, locale="fr")
    .fmt_datetime(columns="date", format_str="EEEE d MMMM y")
)
```

*\[Rich HTML output --- view on the documentation site\]*
