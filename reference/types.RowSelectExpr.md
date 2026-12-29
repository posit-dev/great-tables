# types.RowSelectExpr

A row selection, as the `rows=` arguments take.

`types.RowSelectExpr: TypeAlias = "RowLiteralSelectExpr | PlExpr | NwExpr | RowSelectCallable"`

It's a row index or (with a stub) a row name, a list of them, a list of booleans (one for each
row), a Polars or Narwhals expression, a function that takes the table's data and returns one of
those, or `None` for every row. A row name that is a number, boolean or date can be given by its
text, as in its label before any formatting (`"2024-01-01"` for a date). If a row name is exactly
that text, only that name is matched.
