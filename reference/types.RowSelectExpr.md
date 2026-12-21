# types.RowSelectExpr

A row selection, as the `rows=` arguments take.

`types.RowSelectExpr: TypeAlias = "RowLiteralSelectExpr | PlExpr | NwExpr | RowSelectCallable"`

It's a row index or (with a stub) a row name, a list of them, a list of booleans (one for each
row), a Polars or Narwhals expression, a function that takes the table's data and returns one of
those, or `None` for every row.
