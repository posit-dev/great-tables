# types.TimeStyle

A time style.

`types.TimeStyle: TypeAlias = Literal[     "iso",     "iso-short",     "h_m_s_p",     "h_m_p",     "h_p",     "Hms",     "Hm",     "H",     "EHm",     "EHms",     "Hmsv",     "Hmv",     "hms",     "hm",     "h",     "Ehm",     "Ehms",     "EBhms",     "Bhms",     "EBhm",     "Bhm",     "Bh",     "hmsv",     "hmv",     "ms", ]`

The `time_style=` argument of [`fmt_time()`](GT.fmt_time.md#great_tables.GT.fmt_time) and
[`fmt_datetime()`](GT.fmt_datetime.md#great_tables.GT.fmt_datetime) takes one, and their documentation shows each
style.
