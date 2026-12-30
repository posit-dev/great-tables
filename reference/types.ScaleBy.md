# types.ScaleBy

A factor to multiply numbers by: a `float`, an integer (also a NumPy one) or a `Decimal`.

`types.ScaleBy: TypeAlias = float | Decimal | SupportsIndex`

The `scale_by=` argument of [`fmt_number()`](GT.fmt_number.md#great_tables.GT.fmt_number) and the other methods for
numbers takes one.
