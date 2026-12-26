# info.currencies()

View a table of the currencies that can be used in `fmt_currency()`.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_info.py#L19-L94)

```python
info.currencies(begins_with=None)
```

The `currency=` argument of [`fmt_currency()`](GT.fmt_currency.md#great_tables.GT.fmt_currency) takes a
three-letter currency code, like `"USD"` or `"EUR"`, and a code that isn't one of the supported
ones raises a `ValueError`. The [info.currencies()](info.currencies.md#great_tables.info.currencies) function shows them all in a table: the
name of each currency, its three-letter code, its numeric code, its number of subunits (the
number of decimal places it's given by default) and the value `49.95` formatted in it.

There are 176 currencies, which makes for a long table. To find one, give the first letters of
its code to `begins_with=`.

## Parameters

::: {.definition-list}

* `begins_with: str | None = None`
  - Show only the currencies whose code begins with these letters (case doesn't matter), so
    `begins_with="e"` shows `EGP`, `ERN`, `ETB` and `EUR`. The default shows all of them. Letters
    that no code begins with raise a `ValueError`.

:::

## Returns

::: {.definition-list}

* `GT`
  - A GT table of the currencies.

:::

## Examples

Let's get a table of the currencies whose code begins with `"h"`.

```{.python .cell-code}
from great_tables import info

info.currencies(begins_with="h")
```

*\[Rich HTML output --- view on the documentation site\]*
