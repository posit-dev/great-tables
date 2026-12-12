# types.NumberSystem

A numbering system for grouping digits.

`types.NumberSystem: TypeAlias = Literal["intl", "ind"]`

The `system=` argument of [`fmt_number()`](GT.fmt_number.md#great_tables.GT.fmt_number) and
[`fmt_integer()`](GT.fmt_integer.md#great_tables.GT.fmt_integer) takes one: `"intl"` groups every three digits and
`"ind"` (Indian) the last three, then every two.
