# types.SummaryFormatFn

A function that formats summary values: it takes a list of values and returns their texts, as the `vals.fmt_*()` functions do.

`types.SummaryFormatFn: TypeAlias = Callable[[list[Any]], list[str]]`
