# GT.fmt\_auto()

Format the values of columns automatically.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_formats.py#L11694-L11879)

```python
GT.fmt_auto(
    columns=None,
    rows=None,
    scope=None,
    lg_num_pref="sci",
    locale=None,
)
```

A table's numbers are often left as the data has them, with too many decimal places or none of
the digit separators that make large values readable. The
[`fmt_auto()`](GT.fmt_auto.md#great_tables.GT.fmt_auto) method formats each numeric column in a way that
suits its values, without being told how. It's a good first step for a table of data that
hasn't been formatted yet, and the formatting of any column can still be set with another
method afterward.

The values in a column of numbers are formatted with
[`fmt_number()`](GT.fmt_number.md#great_tables.GT.fmt_number), so `1234.5678` becomes `"1,234.568"`: a column
of whole numbers gets no decimal places and other columns get up to three, without trailing
zeros. Very small and very large values (below `0.001` or from `1,000,000` on, but not zero) are
put in scientific notation with
[`fmt_scientific()`](GT.fmt_scientific.md#great_tables.GT.fmt_scientific), so `25000000` becomes `"2.500 × 10⁷"`.
With `lg_num_pref="suf"`, large values from a million up to a quadrillion are shortened with a
suffix instead (`"25M"`), and only the rest are put in scientific notation. When a column has
no values in scientific notation or with suffixes, its values are aligned on their decimal
marks with [`cols_align_decimal()`](GT.cols_align_decimal.md#great_tables.GT.cols_align_decimal).

A column of numbers whose name ends with a currency code after an underscore or a period (as
in `price_usd` or `cost.EUR`) is taken to hold amounts in that currency, and it's formatted with
[`fmt_currency()`](GT.fmt_currency.md#great_tables.GT.fmt_currency) instead, so `1234.5` in `price_eur` becomes
`"€1,234.50"`. Columns of other types (like strings and dates) are left as they are, as are the
stub and the row group labels.

## Parameters

::: {.definition-list}

* `columns: SelectExpr = None`
  - The columns to target. Can either be a single column name or a series of column names
    provided in a list. By default, every column is targeted (and those that don't hold numbers
    are left as they are).
* `rows: RowSelectExpr = None`
  - In conjunction with `columns=`, we can specify which of their rows should undergo
    formatting. The default is all rows, resulting in all rows in targeted columns being
    formatted. Alternatively, we can supply a row index, a list of row indices, a Narwhals
    expression such as `nw.col("x") > 0`, or (for Polars DataFrames) a Polars expression such as
    `pl.col("x") > 0`. Only the values of these rows decide how a column is formatted.
* `scope: Literal["numbers", "currency"] | list[Literal["numbers", "currency"]] | None = None`
  - The kinds of values to format: `"numbers"`, `"currency"`, or both in a list. By default
    (with `None`), both are formatted. With `scope="numbers"`, a column like `price_usd` is
    formatted as numbers rather than as a currency, and with `scope="currency"`, only the
    columns with a currency code in their names are formatted.
* `lg_num_pref: Literal["sci", "suf"] = "sci"`
  - How to format large values: in scientific notation (`"sci"`, the default), or shortened
    with a suffix like `K`, `M`, `B` or `T` (`"suf"`). Very small values are put in scientific
    notation either way.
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

## Compatibility Of Formatting Function With Data Values

[`fmt_auto()`](GT.fmt_auto.md#great_tables.GT.fmt_auto) formats the columns that have a numeric type (the
integer, floating-point, and decimal columns of Pandas and Polars DataFrames, but not boolean
ones). Missing values are left unformatted, and they can be replaced with
[`sub_missing()`](GT.sub_missing.md#great_tables.GT.sub_missing). Since it formats with other methods, this
method replaces the output of any formatter applied to the same cells earlier, and a formatter
applied to them afterward replaces its output.

## Examples

Let's use the [exibble](data.exibble.md#great_tables.data.exibble) dataset to create a table, and format all of its columns
automatically. The `num` and `currency` columns are formatted as numbers (the very large value
in `num` is in scientific notation), and the other columns are left as they are.

```{.python .cell-code}
from great_tables import GT, exibble

GT(exibble).fmt_auto()
```

*\[Rich HTML output --- view on the documentation site\]*

With `lg_num_pref="suf"`, the large numbers in a table of country populations are shortened
with suffixes.

```{.python .cell-code}
import polars as pl
from great_tables.data import countrypops

populations = (
    pl.from_pandas(countrypops)
    .filter(
        pl.col("country_code_3").is_in(["CHN", "IND", "USA", "PAK", "IDN"]),
        pl.col("year") >= 1980,
        pl.col("year") % 10 == 0,
    )
    .pivot(on="year", index="country_code_3", values="population")
    .sort("2020", descending=True)
)

GT(populations, rowname_col="country_code_3").fmt_auto(lg_num_pref="suf")
```

*\[Rich HTML output --- view on the documentation site\]*

The currency codes at the end of the column names here (`usd` and `jpy`) make these columns
amounts in those currencies.

```{.python .cell-code}
prices = pl.DataFrame(
    {"item": ["tea", "coffee"], "price_usd": [3.5, 4.25], "price_jpy": [520, 640]}
)

GT(prices).fmt_auto()
```

*\[Rich HTML output --- view on the documentation site\]*
