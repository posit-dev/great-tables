# types.FormatFn

A formatting function, which takes a value and returns its text.

`types.FormatFn=Callable[[Any], "str | FormatterSkipElement"]`

[`fmt()`](GT.fmt.md#great_tables.GT.fmt) takes one, as does the `fmt=` argument of
[`summary_rows()`](GT.summary_rows.md#great_tables.GT.summary_rows).
