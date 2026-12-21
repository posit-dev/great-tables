# GT.to\_spec()

Write the table as a spec.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_spec.py#L1038-L1120)

```python
GT.to_spec(data=False)
```

Every GT table keeps a record of how it was made: the arguments it was given in [GT()](GT.md#great_tables.GT) and the
methods called on it since. The [to\_spec()](GT.to_spec.md#great_tables.GT.to_spec) method writes that record as a spec, the JSON
description of a table that [`GT.from_spec()`](GT.from_spec.md#great_tables.GT.from_spec) reads. A spec can
be kept (as text, with `json.dumps()`), given to a model as the table to change, or written
as Python code with [`spec_to_python()`](spec_to_python.md#great_tables.spec_to_python).

A spec can't hold functions, so a table made with one (like the `fns=` of [fmt()](GT.fmt.md#great_tables.GT.fmt)) can't be
written as a spec, and neither can one made with Narwhals or Polars expressions or selectors
(like `rows=pl.col("x") > 0`). For these, [to\_spec()](GT.to_spec.md#great_tables.GT.to_spec) raises an error that names the call.
Methods called by other code (like those of an add-on, or of a function given to [pipe()](GT.pipe.md#great_tables.GT.pipe)) are
in the spec as well.

## Parameters

::: {.definition-list}

* `data: bool = False`
  - Whether to put the table's data in the spec. By default, this is `False`, so that the spec
    says how the table is made from its data (and `GT.from_spec(spec, data=df)` makes it
    again). With `True`, the data are written as `{"columns": ...}`, with dates and times in
    ISO 8601 form (a table made by [GT.from\_spec()](GT.from_spec.md#great_tables.GT.from_spec) has its data written as the spec gave
    them).

:::

## Returns

::: {.definition-list}

* `dict[str, Any]`
  - The spec, which `json.dumps()` writes as JSON.

:::

## Examples

Here's a table, written as a spec.

```{.python .cell-code}
import json
from great_tables import GT, exibble

gt_tbl = (
    GT(exibble[["num", "char", "currency"]].head(3), rowname_col="char")
    .tab_header(title="Three Rows of exibble")
    .fmt_currency(columns="currency")
)

print(json.dumps(gt_tbl.to_spec(), indent=2))
```

```
{
  "spec": "great_tables/1",
  "gt": {
    "rowname_col": "char"
  },
  "calls": [
    [
      "tab_header",
      {
        "title": "Three Rows of exibble"
      }
    ],
    [
      "fmt_currency",
      {
        "columns": "currency"
      }
    ]
  ]
}
```

With `data=True`, the spec has the data too, so it makes the same table on its own.

```{.python .cell-code}
GT.from_spec(gt_tbl.to_spec(data=True))
```

*\[Rich HTML output --- view on the documentation site\]*
