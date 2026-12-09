# GT.with\_locale()

Set the default locale of the table.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_modify_rows.py#L206-L271)

```python
GT.with_locale(locale=None)
```

Numbers, currencies, and dates are written differently from one place to another: one thousand
and a half is `1,000.50` in English but `1.000,50` in German, and month names change with the
language. Most formatting methods take a `locale=` argument for this, but when a whole table is
meant for one audience, repeating it in every call is tedious and easy to miss. The
[with\_locale()](GT.with_locale.md#great_tables.GT.with_locale) method sets a default locale for the table instead.

Formatting methods like [`fmt_number()`](GT.fmt_number.md#great_tables.GT.fmt_number),
[`fmt_currency()`](GT.fmt_currency.md#great_tables.GT.fmt_currency) and
[`fmt_date()`](GT.fmt_date.md#great_tables.GT.fmt_date) then use that locale, so with `with_locale("de")`,
`fmt_number(decimals=2)` turns `1000.5` into `"1.000,50"`. A formatter's own `locale=` takes
precedence over the table's locale. A formatter uses the locale the table has when the
formatter is called, so call [with\_locale()](GT.with_locale.md#great_tables.GT.with_locale) before the formatters it should affect: the same
`fmt_number()` call placed before `with_locale("de")` still gives `"1,000.50"`.

This sets the same thing as the `locale=` argument of [GT()](GT.md#great_tables.GT), and [with\_locale()](GT.with_locale.md#great_tables.GT.with_locale) with no
argument returns to the default (no locale, which formats as in English). The examples below
end with a table of all the supported locales.

## Parameters

::: {.definition-list}

* `locale: str | None = None`
  - An optional locale identifier that can be used for formatting values according the locale's
    rules. Examples include `"en"` for English (United States) and `"fr"` for French (France).

:::

## Returns

::: {.definition-list}

* `GT`
  - The GT object is returned. This is the same object that the method is called on so that we
    can facilitate method chaining.

:::

## Examples

Let's create a table and set its `locale=` to `"ja"` for Japan. Then, we call
[`fmt_currency()`](GT.fmt_currency.md#great_tables.GT.fmt_currency) to format the `"currency"` column. Since we
didn't specify a `locale=` for [`fmt_currency()`](GT.fmt_currency.md#great_tables.GT.fmt_currency), it will adopt
the globally set `"ja"` locale.

```{.python .cell-code}
from great_tables import GT, exibble


(
    GT(exibble)
    .with_locale("ja")
    .fmt_currency(
        columns="currency",
        decimals=3,
        use_seps=False
    )
)
```

*\[Rich HTML output --- view on the documentation site\]*

**Great Tables** internally supports many locale options. You can find the available locales in
the following table:

```{.python .cell-code}
from great_tables.data import __x_locales

columns = ["locale", "lang_name", "lang_desc", "territory_name", "territory_desc"]
GT(__x_locales.loc[:, columns]).cols_align("right")
```

*\[Rich HTML output --- view on the documentation site\]*
