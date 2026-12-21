# types.SelectExpr

A column selection, as the `columns=` arguments take.

`types.SelectExpr: TypeAlias = (     str     | list[str]     | int     | list[int]     | list["str | int | NwExpr"]     | NwExpr     | PlSelectExpr     | list[PlSelectExpr]     | Callable[[str], bool]     | None )`

It's a column name or position, a Narwhals selector or expression (like `ncs.numeric()` or
`nw.col("a", "b")`, with any DataFrame), a list of these, a Polars selector (or a list of them, with
a Polars DataFrame), a function that takes a column name and returns whether to select it, or `None`
(every column, for the `fmt_*()` methods).
