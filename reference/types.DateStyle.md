# types.DateStyle

A date style.

`types.DateStyle: TypeAlias = Literal[     "iso",     "wday_month_day_year",     "wd_m_day_year",     "wday_day_month_year",     "month_day_year",     "m_day_year",     "day_m_year",     "day_month_year",     "day_month",     "day_m",     "year",     "month",     "day",     "year.mn.day",     "y.mn.day",     "year_week",     "year_quarter",     "yMd",     "yMEd",     "yMMM",     "yMMMM",     "yMMMd",     "yMMMEd",     "GyMd",     "GyMMMd",     "GyMMMEd",     "yM",     "Md",     "MEd",     "MMMd",     "MMMEd",     "MMMMd",     "GyMMM",     "yQQQ",     "yQQQQ",     "Gy",     "y",     "M",     "MMM",     "d",     "Ed", ]`

The `date_style=` argument of [`fmt_date()`](GT.fmt_date.md#great_tables.GT.fmt_date) and
[`fmt_datetime()`](GT.fmt_datetime.md#great_tables.GT.fmt_datetime) takes one, and their documentation shows each
style.
