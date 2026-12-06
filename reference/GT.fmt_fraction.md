# GT.fmt_fraction()

Format values as mixed fractions.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_formats.py#L3028-L3269)

``` python
GT.fmt_fraction(
    columns=None,
    rows=None,
    accuracy="low",
    simplify=True,
    layout="inline",
    use_seps=True,
    pattern="{x}",
    sep_mark=",",
    locale=None,
)
```

Fractions are the natural way to give measurements in fields like cooking, carpentry, and finance (where share prices were once quoted in eighths), and they can be easier to grasp at a glance than decimals. The [`fmt_fraction()`](../reference/GT.fmt_fraction.md#great_tables.GT.fmt_fraction) method formats numeric values as mixed fractions, which have a whole-number part followed by a proper fraction, so `0.75` becomes `"3/4"` and `1.5` becomes `"1 1/2"`.

The fraction is the closest one that can be made with the denominators allowed by `accuracy=`, which can be `"low"` (denominators of one digit, the default), `"med"` (up to two digits), or `"high"` (up to three digits). For example, `3.14159` becomes `"3 1/7"`, `"3 14/99"`, and `"3 71/500"` with these three settings.

An integer value for `accuracy=` fixes the denominator instead, so `accuracy=10` gives tenths (`0.3` becomes `"3/10"`), and since such fractions are reduced by default (`0.5` with `accuracy=4` is `"1/2"`), `simplify=False` keeps the fixed denominator for every value (giving `"2/4"`). A value that is closer to a whole number than to any allowed fraction is shown as that whole number (`0.04` gives `"0"` at the `"low"` accuracy but `"1/25"` with `"med"`).

Negative values have a minus sign (`-0.25` becomes `"−1/4"`), and the whole-number part has digit grouping separators (`1234.5` becomes `"1,234 1/2"`), which can be turned off with `use_seps=False` or changed with `sep_mark=`. The `"inline"` layout writes the fraction on the baseline with a slash, and `layout="diagonal"` typesets it in HTML output with a raised numerator, a lowered denominator, and a fraction slash (`⁄`) between them. A `pattern=` can add other text, such as `pattern="{x} cups"` (`2.5` becomes `"2 1/2 cups"`), and a `locale=` value sets the digit grouping separator of a language and region.

For decimal output, there is [`fmt_number()`](../reference/GT.fmt_number.md#great_tables.GT.fmt_number). The [*Fraction Formatting*](../user-guide/more-formatting.md#fraction-formatting) section of the **User Guide** has more examples.

## Parameters

`columns: SelectExpr = None`  
The columns to target. Can either be a single column name or a series of column names provided in a list.

`rows: RowSelectExpr = None`  
In conjunction with `columns=`, we can specify which of their rows should undergo formatting. The default is all rows, resulting in all rows in targeted columns being formatted. Alternatively, we can supply a row index, a list of row indices, or (for Polars DataFrames) a Polars expression such as `pl.col("x") > 0`.

`accuracy: str | int = "low"`  
The accuracy of the fraction. Use `"low"` for denominators up to 1 digit (e.g., halves, thirds, quarters, etc.), `"med"` for up to 2-digit denominators, and `"high"` for up to 3-digit denominators. Alternatively, supply a positive integer to fix the denominator to that value (e.g., `accuracy=8` gives eighths). The default is `"low"`.

`simplify: bool = True`  
When `accuracy=` is an integer, should the fraction be simplified via GCD reduction? For example, with `accuracy=4` and a value of `0.5`, `simplify=True` yields `"1/2"` while `simplify=False` yields `"2/4"`. This has no effect when `accuracy=` is a keyword. The default is `True`.

`layout: str = "inline"`  
The layout of the fraction. `"inline"` renders the fraction on the baseline with a standard slash (e.g., `3/4`). `"diagonal"` renders a diagonal fraction with a raised numerator, lowered denominator, and a fraction slash character (HTML only and falls back to inline in other contexts). The default is `"inline"`.

`use_seps: bool = True`  
Whether to use digit grouping separators in the whole-number part. The default is `True`.

`pattern: str = "{x}"`  
A formatting pattern that allows for decoration of the formatted value. The formatted value is represented by the `{x}` (which can be used multiple times, if needed) and all other characters will be interpreted as string literals.

`sep_mark: str = ","`  
The mark to use as a thousands separator. The default is `","` and can be overridden by a locale setting.

`locale: str | None = None`  
An optional locale ID that can be used for applying a locale-specific thousands separator.

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Compatibility Of Formatting Function With Data Values

[`fmt_fraction()`](../reference/GT.fmt_fraction.md#great_tables.GT.fmt_fraction) is compatible with body cells that hold numbers (`int`, `float`, and `Decimal` values, as found in the integer, floating-point, and decimal columns of Pandas and Polars DataFrames). Any other types of body cells are ignored during formatting. This is to say that cells of incompatible data types may be targeted, but there will be no attempt to format them. Boolean values aren't taken to be numbers, so `True` and `False` are left as they are, as are numbers and fractions stored as strings (like `"0.75"` or `"3/4"`).

An ignored cell keeps the output of any formatter applied to it earlier, which means that a column with mixed types can be formatted by several formatters in turn. Missing values are left unformatted as well, and they can be replaced with [`sub_missing()`](../reference/GT.sub_missing.md#great_tables.GT.sub_missing).

## Adapting Output To A Specific `locale`

This formatting method can adapt outputs according to a provided `locale` value. Examples include `"en"` for English (United States) and `"fr"` for French (France). The use of a valid locale ID here means that the digit grouping separator in the whole-number part will be correct for the given locale (e.g., `1234.5` is `"1 234 1/2"` with `locale="fr"`), and any value provided in `sep_mark` will be overridden by the locale's preferred value. Only the separator is taken from the locale, as the fraction itself is always written with Western Arabic digits and a slash.

Note that a `locale` value provided here will override any global locale setting performed in [`GT()`](../reference/GT.md#great_tables.GT)'s own `locale` argument (it is settable there as a value received by all other methods that have a `locale` argument). More on this can be found in the [*Locales*](../user-guide/formatting-values.md#locales) section of the **User Guide**.

## Examples

Let's format the `num` column of the [exibble](../reference/data.exibble.md#great_tables.data.exibble) dataset as fractions with the default `"low"` accuracy.

``` python
from great_tables import GT
from great_tables.data import exibble

(
    GT(exibble[["num", "char"]])
    .fmt_fraction(columns="num")
)
```

| num       | char       |
|-----------|------------|
| 1/9       | apricot    |
| 2 2/9     | banana     |
| 33 1/3    | coconut    |
| 444 2/5   | durian     |
| 5,550     | None       |
| None      | fig        |
| 777,000   | grapefruit |
| 8,880,000 | honeydew   |

We can increase the accuracy to `"med"` or `"high"` for more precise fractions. We can also use a fixed denominator (here, tenths) to get uniform fractions. With `simplify=False`, the denominator stays fixed even when the fraction could be reduced, and `layout="diagonal"` gives us a typeset diagonal-fraction style.

``` python
import polars as pl

df = pl.DataFrame({
    "item": ["Icate", "Octyl", "Sepal", "Unkel"],
    "frac_sales": [0.3, 0.1, 0.8, 0.5],
    "frac_revenue": [0.2, 0.4, 0.7, 0.9],
})

(
    GT(df, rowname_col="item")
    .fmt_fraction(
        columns=["frac_sales", "frac_revenue"],
        accuracy=10,
        simplify=False,
        layout="diagonal",
    )
)
```

|       | frac_sales | frac_revenue |
|-------|------------|--------------|
| Icate | 3⁄10       | 2⁄10         |
| Octyl | 1⁄10       | 4⁄10         |
| Sepal | 8⁄10       | 7⁄10         |
| Unkel | 5⁄10       | 9⁄10         |

The [pizzaplace](../reference/data.pizzaplace.md#great_tables.data.pizzaplace) dataset has a full year of sales data. We can summarize the sell count and revenue by pizza size within each type, then express those as fractions. Using `layout="diagonal"` with `accuracy=10` and `simplify=False` gives uniform tenths in a typeset style, and [text_transform()](../reference/GT.text_transform.md#great_tables.GT.text_transform) replaces any zero-fraction values with *nil*.

``` python
import polars as pl
import polars.selectors as cs
from great_tables import md, loc, data

grouped = (
    data.pl.pizzaplace
    .group_by("type", "size")
    .agg(
        pl.col("id").count().alias("sold"),
        pl.col("price").sum().alias("income"),
    )
    .with_columns(
        (pl.col("sold") / pl.col("sold").sum().over("type")).alias("f_sold"),
        (pl.col("income") / pl.col("income").sum().over("type")).alias("f_income"),
    )
    .sort(["type", "income"], descending=[False, True])
)

(
    GT(grouped, rowname_col="size", groupname_col="type")
    .tab_header(
        title="Pizzas Sold in 2015",
        subtitle="Fraction of Sell Count and Revenue by Size per Type",
    )
    .fmt_integer(columns="sold")
    .fmt_currency(columns="income")
    .fmt_fraction(
        columns=cs.starts_with("f_"),
        accuracy=10,
        simplify=False,
        layout="diagonal",
    )
    .sub_missing(missing_text="")
    .tab_spanner(label="Sold", columns=cs.contains("sold"))
    .tab_spanner(label="Revenue", columns=cs.contains("income"))
    .text_transform(
        locations=loc.body(),
        fn=lambda x: "<em>nil</em>" if x == "0" else x,
    )
    .cols_label(
        sold="Amount",
        income="Amount",
        f_sold=md("_f_"),
        f_income=md("_f_"),
    )
    .cols_align(align="center", columns=cs.starts_with("f"))
    .tab_options(
        table_width="400px",
        row_group_as_column=True,
    )
)
```

| Pizzas Sold in 2015 |  |  |  |  |  |
|----|----|----|----|----|----|
| Fraction of Sell Count and Revenue by Size per Type |  |  |  |  |  |
|  |  | Sold |  | Revenue |  |
|  |  | Amount | *f* | Amount | *f* |
| chicken | L | 4,932 | 4⁄10 | \$102,339.00 | 5⁄10 |
|  | M | 3,894 | 4⁄10 | \$65,224.50 | 3⁄10 |
|  | S | 2,224 | 2⁄10 | \$28,356.00 | 1⁄10 |
| classic | L | 4,057 | 3⁄10 | \$74,518.50 | 3⁄10 |
|  | S | 6,139 | 4⁄10 | \$69,870.25 | 3⁄10 |
|  | M | 4,112 | 3⁄10 | \$60,581.75 | 3⁄10 |
|  | XL | 552 | *nil* | \$14,076.00 | 1⁄10 |
|  | XXL | 28 | *nil* | \$1,006.60 | *nil* |
| supreme | L | 4,564 | 4⁄10 | \$94,258.50 | 5⁄10 |
|  | M | 4,046 | 3⁄10 | \$66,475.00 | 3⁄10 |
|  | S | 3,377 | 3⁄10 | \$47,463.50 | 2⁄10 |
| veggie | L | 5,403 | 5⁄10 | \$104,202.70 | 5⁄10 |
|  | M | 3,583 | 3⁄10 | \$57,101.00 | 3⁄10 |
|  | S | 2,663 | 2⁄10 | \$32,386.75 | 2⁄10 |
