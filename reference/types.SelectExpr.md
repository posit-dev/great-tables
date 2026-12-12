# types.SelectExpr

A column selection, as the `columns=` arguments take.

`types.SelectExpr: TypeAlias = (     str     | list[str]     | int     | list[int]     | list["str | int"]     | PlSelectExpr     | list[PlSelectExpr]     | Callable[[str], bool]     | None )`

It's a column name or position, a list of them, a Polars selector (or a list of them), a function
that takes a column name and returns whether to select it, or `None` (every column, for the
`fmt_*()` methods).
