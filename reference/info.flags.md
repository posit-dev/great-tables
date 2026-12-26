# info.flags()

View a table of the flags that can be used in [fmt\_flag()](GT.fmt_flag.md#great_tables.GT.fmt_flag).

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_info.py#L174-L233)

```python
info.flags()
```

The [`fmt_flag()`](GT.fmt_flag.md#great_tables.GT.fmt_flag) method replaces country codes with flag icons.
The [info.flags()](info.flags.md#great_tables.info.flags) function shows every flag it has in a table, with the name of the country
(or other entity, like the European Union) and its two-letter and three-letter codes. Either
code can be used in [fmt\_flag()](GT.fmt_flag.md#great_tables.GT.fmt_flag).

## Returns

::: {.definition-list}

* `GT`
  - A GT table of the flags.

:::

## Examples

Let's get the table of flags.

```{.python .cell-code}
from great_tables import info

info.flags()
```

*\[Rich HTML output --- view on the documentation site\]*
