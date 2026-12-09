# random\_id()

Helper for creating a random `id` for an output table.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_helpers.py#L459-L494)

```python
random_id(n=10)
```

A table's `id` is the `id=` attribute of the HTML element that holds it, which CSS (as in
[`opt_css()`](GT.opt_css.md#great_tables.GT.opt_css)) can use to target that table alone. Give one with
`GT(id=)` or [`with_id()`](GT.with_id.md#great_tables.GT.with_id).

## Parameters

::: {.definition-list}

* `n: int = 10`
  - The number of lowercase letters to use in the random ID string. Defaults to 10.

:::

## Returns

::: {.definition-list}

* `str`
  - A string that constitutes a random ID value.

:::

## Examples

Each call gives a new string of random lowercase letters.

```{.python .cell-code}
from great_tables import random_id

random_id(), random_id(n=5)
```

```
('fvcwspmxab', 'iqiei')
```

Here, the table gets a random ID, which its CSS is then scoped to.

```{.python .cell-code}
from great_tables import GT, exibble

GT(exibble[["num", "char"]].head(3)).with_id(random_id())
```

*\[Rich HTML output --- view on the documentation site\]*
