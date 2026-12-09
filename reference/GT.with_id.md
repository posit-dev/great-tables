# GT.with\_id()

Set the id for this table.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_modify_rows.py#L274-L314)

```python
GT.with_id(id=None)
```

In HTML output, every table is wrapped in an element with an ID, and the table's CSS is scoped
to that ID so that the styles of one table don't leak into others on the same page. By
default, the ID is a random string that changes each time the table is rendered. A fixed ID is
useful when you need to refer to the table yourself: from your own CSS or JavaScript, in a link
to the table, or in tests that compare HTML output.

With `with_id("my-table")`, the table is wrapped in `<div id="my-table">` and its CSS rules
start with `#my-table`. Each table on a page should have its own ID. Calling [with\_id()](GT.with_id.md#great_tables.GT.with_id) with no
argument returns to a random ID.

This is a shortcut for the `table_id=` option of
[`tab_options()`](GT.tab_options.md#great_tables.GT.tab_options), and the same as the `id=` argument of
[GT()](GT.md#great_tables.GT). To write your own CSS for the table, see [`opt_css()`](GT.opt_css.md#great_tables.GT.opt_css),
and for a random ID of your own, [`random_id()`](random_id.md#great_tables.random_id).

## Parameters

::: {.definition-list}

* `id: str | None = None`
  - By default (with `None`) the table ID will be a random, ten-letter string as generated
    through internal use of the [random\_id()](random_id.md#great_tables.random_id) function. A custom table ID can be used here by
    providing a string.

:::

## Returns

::: {.definition-list}

* `GT`
  - The GT object is returned. This is the same object that the method is called on so that we
    can facilitate method chaining.

:::

## Examples

The use of [with\_id](GT.with_id.md#great_tables.GT.with_id) is straightforward---simply pass a string to `id=` to set the table ID:

```{.python .cell-code}
from great_tables import GT, exibble

GT(exibble).with_id("your-table-id")
```

*\[Rich HTML output --- view on the documentation site\]*
