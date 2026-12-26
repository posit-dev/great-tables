# info.locales()

View a table of the locales that can be used in formatting.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_info.py#L97-L171)

```python
info.locales(begins_with=None)
```

Many of the `fmt_*()` methods, like [`fmt_number()`](GT.fmt_number.md#great_tables.GT.fmt_number) and
[`fmt_currency()`](GT.fmt_currency.md#great_tables.GT.fmt_currency), have a `locale=` argument that formats
values the way they're written in a language and region, and `GT(locale=)` sets one for the
whole table. The [info.locales()](info.locales.md#great_tables.info.locales) function shows all of the supported locales in a table: each
locale's identifier and name, its group (thousands) separator and decimal mark, and the value
`11027` formatted with `fmt_number()` in it. A separator that's a space (a no-break space or a
narrow one) is shown as `␠`.

A language's locale can also be given with its default region, as `"en-US"`, `"de-DE"` or
`"fr-FR"`: these are the same as `"en"`, `"de"` and `"fr"`, whose names in the table show that
region.

There are 574 locales, which makes for a long table. To find one, give the first letters of its
identifier to `begins_with=`.

## Parameters

::: {.definition-list}

* `begins_with: str | None = None`
  - Show only the locales whose identifier begins with these letters (case doesn't matter), so
    `begins_with="de"` shows `de` and its regional variants, like `de-AT` and `de-CH`. The
    default shows all of them. Letters that no identifier begins with raise a `ValueError`.

:::

## Returns

::: {.definition-list}

* `GT`
  - A GT table of the locales.

:::

## Examples

Let's get a table of the locales whose identifier begins with `"fr"`.

```{.python .cell-code}
from great_tables import info

info.locales(begins_with="fr")
```

*\[Rich HTML output --- view on the documentation site\]*
