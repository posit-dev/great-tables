# spec\_to\_python()

Write a spec as the Python code that makes its table.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_spec.py#L1205-L1279)

```python
spec_to_python(spec)
```

A spec (as one that [`to_spec()`](GT.to_spec.md#great_tables.GT.to_spec) writes, or one that a model
writes) says how a table is made, and the [spec\_to\_python()](spec_to_python.md#great_tables.spec_to_python) function writes the same table
as Python code, with the GT methods of the spec's calls chained one after the other. The code
is for Polars: the spec's data are a `pl.DataFrame()`, and rows chosen by their values (with
`{"where": ...}`) are a Polars expression. A spec without data gets the code for its table,
for a [data](panel.GTIPane.md#great_tables.panel.GTIPane.data) that has to be filled in.

The spec is checked as [`GT.from_spec()`](GT.from_spec.md#great_tables.GT.from_spec) checks it, and one that
can't be followed raises the same errors. (The columns of rows chosen by their values are
checked only for a spec with its data in it, or with a dataset. For one whose data are read
from a file, or are left out, a date compared with a column's values is written as text, which
Polars compares only with a column of text.)

## Parameters

::: {.definition-list}

* `spec: dict[str, Any] | str`
  - The spec, as a dictionary or as JSON text.

:::

## Returns

::: {.definition-list}

* `str`
  - The Python code.

:::

## Examples

```{.python .cell-code}
from great_tables import spec_to_python

spec = {
    "spec": "great_tables/1",
    "data": {"columns": {"region": ["North", "South"], "sales": [18450.5, 12980.0]}},
    "gt": {"rowname_col": "region"},
    "calls": [
        ["tab_header", {"title": {"md": "**Sales**"}}],
        ["fmt_currency", {"columns": "sales", "rows": {"where": ["sales", ">", 15000]}}],
    ],
}

print(spec_to_python(spec))
```

```
import polars as pl
from great_tables import GT, md

data = pl.DataFrame(
    {
        "region": ["North", "South"],
        "sales": [18450.5, 12980.0],
    }
)

gt_tbl = (
    GT(data, rowname_col="region")
    .tab_header(title=md("**Sales**"))
    .fmt_currency(columns="sales", rows=pl.col("sales") > 15000)
)

gt_tbl
```
