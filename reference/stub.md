# stub

Sentinel for selecting the stub column(s).

`stub=_StubSentinel()`

Use it in [`cols_width()`](GT.cols_width.md#great_tables.GT.cols_width), or in the `columns=` of methods that can
target the stub (e.g., the `fmt_*()` methods, or [`cols_hide()`](GT.cols_hide.md#great_tables.GT.cols_hide)), as
in `fmt_number(columns=stub)`. It refers to the stub whatever its column is named, so the same code
works for tables with different stubs. Methods that don't apply to the stub (e.g., spanners) skip
it, just as they skip a stub column given by name.

With a hierarchical stub (where `rowname_col=` is a list of columns), [stub](stub.md#great_tables.stub) refers to every stub
column. Call it with a number to refer to a single level, counting from the right: `stub(1)` is the
last (row label) column, `stub(2)` the one to its left, and so on.

## Examples

Pass [stub](stub.md#great_tables.stub) as a dictionary key to set the width of the stub column without risking a collision
with a data column named `"stub"`.

```{.python .cell-code}
from great_tables import GT, exibble, stub

GT(exibble[["row", "num", "char"]], rowname_col="row").cols_width(
    cases={stub: "150px", "num": "100px"}
)
```

*\[Rich HTML output --- view on the documentation site\]*

With a hierarchical stub, `stub(1)` and `stub(2)` set the widths of its two columns separately.

```{.python .cell-code}
GT(exibble[["group", "row", "num"]].head(4), rowname_col=["group", "row"]).cols_width(
    cases={stub(2): "120px", stub(1): "80px"}
)
```

*\[Rich HTML output --- view on the documentation site\]*

The stub's values can be formatted like any column's. Here the stub holds doses, which
[`fmt_number()`](GT.fmt_number.md#great_tables.GT.fmt_number) gives one decimal place and a unit.

```{.python .cell-code}
import polars as pl

df = pl.DataFrame({"dose": [0.5, 1, 2.5], "response": [12.1, 25.4, 47.9]})

GT(df, rowname_col="dose").fmt_number(columns=stub, decimals=1, pattern="{x} mg")
```

*\[Rich HTML output --- view on the documentation site\]*
