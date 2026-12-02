# Formatting Values

Raw data values in a table are rarely in their ideal presentation form. Numbers might need consistent decimal places, large values need digit separators, and currencies require the appropriate symbols. The `fmt_*()` family of methods in **Great Tables** handles all of this, letting you transform cell values into well-formatted text while preserving the underlying data for things like sorting and colorization.

Unformatted numbers are hard to scan. When every number has a different number of decimal places, or when large numbers lack digit separators, readers slow down as they try to parse each value. Consistent formatting reduces cognitive load and makes comparisons across rows immediate.

This page covers numbers: plain numbers, integers, percentages, currencies and scientific notation, along with the options they share. [Formatting Dates and Times](formatting-dates-and-times.md) covers dates, times and durations, and [More Formatting Options](more-formatting.md) covers the specialized formatters (byte sizes, units, chemical formulas, flags, images and more).

## Formatting Cells in the Table Body

The values within the table body, specifically those within the body cells, can be formatted with a large selection of `fmt_*()` methods like [fmt_number()](../reference/GT.fmt_number.md#great_tables.GT.fmt_number), [fmt_integer()](../reference/GT.fmt_integer.md#great_tables.GT.fmt_integer), [fmt_scientific()](../reference/GT.fmt_scientific.md#great_tables.GT.fmt_scientific), and more. Let's use a portion of the [exibble](../reference/data.exibble.md#great_tables.data.exibble) dataset and introduce some formatting to the cell values. First, we'll generate the basic GT object and take a look at the table without any cell formatting applied.

``` python
from great_tables import GT, data, vals

gt_ex = GT(data.pl.exibble.select("num", "currency").head(5))

gt_ex
```

| num    | currency |
|--------|----------|
| 0.1111 | 49.95    |
| 2.222  | 17.95    |
| 33.33  | 1.39     |
| 444.4  | 65100.0  |
| 5550.0 | 1325.81  |

The `num` column contains both small and much larger numbers. We can use the [fmt_number()](../reference/GT.fmt_number.md#great_tables.GT.fmt_number) method to obtain formatted values that have a fixed level of decimal precision and grouping separators. At the same time, we'll format the numeric values in the `currency` column to get monetary values.

``` python
gt_ex = gt_ex.fmt_number(columns="num", decimals=2).fmt_currency(columns="currency")

gt_ex
```

| num      | currency    |
|----------|-------------|
| 0.11     | \$49.95     |
| 2.22     | \$17.95     |
| 33.33    | \$1.39      |
| 444.40   | \$65,100.00 |
| 5,550.00 | \$1,325.81  |

Formatting methods can be called in any order and on overlapping column selections. The last formatter to touch a given cell wins, which gives you flexibility to set a broad default across an entire column and then override specific rows or subsets afterward. Formatting the `num` column again, this time in scientific notation, replaces the earlier formatting.

``` python
gt_ex = gt_ex.fmt_scientific(columns="num", decimals=1)

gt_ex
```

| num        | currency    |
|------------|-------------|
| 1.1 × 10⁻¹ | \$49.95     |
| 2.2        | \$17.95     |
| 3.3 × 10¹  | \$1.39      |
| 4.4 × 10²  | \$65,100.00 |
| 5.6 × 10³  | \$1,325.81  |

Within the selected `columns=` we can choose to target specific cells with the `rows=` argument. The latter argument allows us to pass in a list of row indices.

``` python
gt_ex = gt_ex.fmt_currency(columns="currency", rows=[2, 3, 4], currency="GBP")

gt_ex
```

| num        | currency   |
|------------|------------|
| 1.1 × 10⁻¹ | \$49.95    |
| 2.2        | \$17.95    |
| 3.3 × 10¹  | £1.39      |
| 4.4 × 10²  | £65,100.00 |
| 5.6 × 10³  | £1,325.81  |

Now the first two rows display in USD and the last three in GBP, demonstrating how the same column can present different currencies by targeting specific rows. The `rows=` argument also takes a Polars expression (like `pl.col("currency") > 100`) or, with a Pandas DataFrame, a function that returns a boolean Series; [Row Selection](row-selection.md) has all the options.

Per-row formatting like this is particularly useful for international datasets where different rows may need different currency symbols or number conventions. Rather than splitting the data into separate tables by locale, you can handle everything in a single table with targeted formatting calls.

## Precision

How many digits to show is the most important formatting decision for a numeric column. Show enough that the values differ where they should, no more than the measurement supports, and the same number of decimals down the column so that the digits line up. There are three ways to set it with [fmt_number()](../reference/GT.fmt_number.md#great_tables.GT.fmt_number):

- `decimals=`: a fixed number of decimal places (the default is `2`)
- `n_sigfig=`: a fixed number of significant figures, whatever the size of the value
- `drop_trailing_zeros=True`: drop zeros at the end of the decimal part (`2.50` becomes `2.5`)

``` python
import polars as pl

precision_df = pl.DataFrame({
    "sample": ["A", "B", "C", "D"],
    "concentration": [0.0012345, 0.12345, 12.345, 12345.6],
    "reading": [2.5, 12.25, 0.125, 100.0],
})

(
    GT(precision_df, rowname_col="sample")
    .fmt_number(columns="concentration", n_sigfig=3)
    .fmt_number(columns="reading", decimals=3, drop_trailing_zeros=True)
)
```

|     | concentration | reading |
|-----|---------------|---------|
| A   | 0.00123       | 2.5     |
| B   | 0.123         | 12.25   |
| C   | 12.3          | 0.125   |
| D   | 12,300        | 100     |

Significant figures suit values spanning several orders of magnitude, where a fixed number of decimals would either show nothing for the smallest values or false precision for the largest. For values spanning many more, scientific notation (see below) is the better choice. With `drop_trailing_zeros=True` the decimal marks no longer line up; [cols_align_decimal()](../reference/GT.cols_align_decimal.md#great_tables.GT.cols_align_decimal) (on the [More Formatting Options](more-formatting.md) page) puts them back in line.

## Integers

The [fmt_integer()](../reference/GT.fmt_integer.md#great_tables.GT.fmt_integer) method rounds to whole numbers and adds digit separators. Counts, populations and other whole quantities belong here.

Not every number is a quantity, though. Years, ZIP codes and identifiers are labels that happen to be written in digits, and digit separators make them wrong: the year 2021 shouldn't appear as "2,021". Set `use_seps=False` for these, or leave them unformatted.

``` python
city_df = pl.DataFrame({
    "city": ["Toronto", "Montreal", "Calgary"],
    "founded": [1793, 1642, 1884],
    "population": [2794356, 1762949, 1306784],
})

(
    GT(city_df, rowname_col="city")
    .fmt_integer(columns="founded", use_seps=False)
    .fmt_integer(columns="population")
)
```

|          | founded | population |
|----------|---------|------------|
| Toronto  | 1793    | 2,794,356  |
| Montreal | 1642    | 1,762,949  |
| Calgary  | 1884    | 1,306,784  |

Polars selectors like `cs.numeric()` are a convenient way to format every numeric column at once, but they also catch year and ID columns, so format those afterward (the last formatter wins) or leave them out of the selection.

## Percentages

The [fmt_percent()](../reference/GT.fmt_percent.md#great_tables.GT.fmt_percent) method formats numeric values as percentages. By default, it assumes the input values are proportions (e.g., `0.25` becomes `"25.00%"`). If your values are already in percent form, set `scale_values=False`.

``` python
pct_df = pl.DataFrame({
    "metric": ["Conversion rate", "Bounce rate", "Click-through"],
    "proportion": [0.034, 0.621, 0.158],
    "already_pct": [3.4, 62.1, 15.8],
})

(
    GT(pct_df, rowname_col="metric")
    .fmt_percent(columns="proportion", decimals=1)
    .fmt_percent(columns="already_pct", decimals=1, scale_values=False)
)
```

|                 | proportion | already_pct |
|-----------------|------------|-------------|
| Conversion rate | 3.4%       | 3.4%        |
| Bounce rate     | 62.1%      | 62.1%       |
| Click-through   | 15.8%      | 15.8%       |

Both columns display correctly as percentages, but the `proportion` column needed scaling (the default behavior) while `already_pct` did not. Getting this wrong is easy to miss in a table of small values: a share of `0.45` left unscaled appears as "0.45%", which looks plausible.

## Signs and Negative Values

A column of changes reads more easily when every value carries its sign, so that a rise and a fall look different at a glance. Set `force_sign=True` to put a plus sign on positive values. Financial tables often show negative values in parentheses instead of with a minus sign, which `accounting=True` does.

``` python
change_df = pl.DataFrame({
    "region": ["North", "South", "East", "West"],
    "growth": [0.042, -0.013, 0.0, 0.087],
    "net_income": [125000.0, -48200.0, 3900.0, -1250.0],
})

(
    GT(change_df, rowname_col="region")
    .fmt_percent(columns="growth", decimals=1, force_sign=True)
    .fmt_currency(columns="net_income", decimals=0, accounting=True)
)
```

|       | growth | net_income |
|-------|--------|------------|
| North | +4.2%  | \$125,000  |
| South | −1.3%  | (\$48,200) |
| East  | 0.0%   | \$3,900    |
| West  | +8.7%  | (\$1,250)  |

Zero gets no sign with `force_sign=True`, since it is neither a rise nor a fall.

## Large Numbers

Large values are easier to compare when they're short. With `compact=True`, values in the thousands, millions, billions and trillions are scaled and given a suffix (`"K"`, `"M"`, `"B"`, `"T"`). The `scale_by=` argument multiplies every value first, and `pattern=` decorates the formatted value, where `{x}` stands for the value.

``` python
company_df = pl.DataFrame({
    "company": ["Alpha", "Beta", "Gamma", "Delta"],
    "revenue": [1_420_000_000, 1_610_000_000, 845_000_000, 52_300_000],
})

(
    GT(company_df, rowname_col="company")
    .cols_label(revenue="Revenue")
    .fmt_number(columns="revenue", compact=True)
)
```

|       | Revenue |
|-------|---------|
| Alpha | 1.42B   |
| Beta  | 1.61B   |
| Gamma | 845.00M |
| Delta | 52.30M  |

Compact values keep only a little precision, so check that they still separate the values a reader needs to tell apart: with `decimals=0`, 1.42B and 1.61B would become "1B" and "2B", which looks like a doubling. When every value in a column has the same magnitude, an alternative is to scale them all to one unit and say so in the label.

``` python
(
    GT(company_df, rowname_col="company")
    .cols_label(revenue="Revenue (USD millions)")
    .fmt_number(columns="revenue", scale_by=1e-6, decimals=1)
)
```

|       | Revenue (USD millions) |
|-------|------------------------|
| Alpha | 1,420.0                |
| Beta  | 1,610.0                |
| Gamma | 845.0                  |
| Delta | 52.3                   |

Here every value is in the same unit, so the column can be compared digit by digit, and the unit appears once in the label rather than in every cell.

## Currencies

The [fmt_currency()](../reference/GT.fmt_currency.md#great_tables.GT.fmt_currency) method takes a currency code (like `"USD"`, `"EUR"`, `"JPY"` or `"INR"`) through `currency=`, and uses the right symbol and the usual number of decimal places for it.

``` python
price_df = pl.DataFrame({
    "item": ["Coffee", "Sandwich", "Dinner"],
    "usd": [4.5, 11.25, 68.0],
    "jpy": [680.0, 1650.0, 9800.0],
    "eur": [4.2, 10.4, 62.75],
})

(
    GT(price_df, rowname_col="item")
    .fmt_currency(columns="usd", currency="USD")
    .fmt_currency(columns="jpy", currency="JPY")
    .fmt_currency(columns="eur", currency="EUR", placement="right", incl_space=True)
)
```

|          | usd     | jpy    | eur     |
|----------|---------|--------|---------|
| Coffee   | \$4.50  | ¥680   | 4.20 €  |
| Sandwich | \$11.25 | ¥1,650 | 10.40 € |
| Dinner   | \$68.00 | ¥9,800 | 62.75 € |

The yen has no subunits, so it gets no decimal places. Other options include:

- `use_subunits=False`: drop the cents (or other subunits) for whole amounts
- `placement="right"` with `incl_space=True`: put the symbol after the amount, as is usual in many European countries
- `compact=True`: short forms like `"$1.4B"`
- `accounting=True`: negative amounts in parentheses

## Scientific Notation

For very large or very small values, [fmt_scientific()](../reference/GT.fmt_scientific.md#great_tables.GT.fmt_scientific) writes a mantissa and a power of ten. The `decimals=` (or `n_sigfig=`) argument sets the precision of the mantissa.

``` python
constants_df = pl.DataFrame({
    "constant": ["Planck", "Boltzmann", "Avogadro", "Speed of light"],
    "value": [6.62607015e-34, 1.380649e-23, 6.02214076e23, 299792458.0],
})

(
    GT(constants_df, rowname_col="constant")
    .fmt_scientific(columns="value", decimals=3)
)
```

|                | value         |
|----------------|---------------|
| Planck         | 6.626 × 10⁻³⁴ |
| Boltzmann      | 1.381 × 10⁻²³ |
| Avogadro       | 6.022 × 10²³  |
| Speed of light | 2.998 × 10⁸   |

Use `exp_style="E"` for the `1.23E5` form, and `force_sign_m=` or `force_sign_n=` to put a sign on the mantissa or the exponent. When your readers think in SI prefixes (kilo, mega, micro), the engineering notation of [fmt_engineering()](../reference/GT.fmt_engineering.md#great_tables.GT.fmt_engineering) or the prefixes of [fmt_number_si()](../reference/GT.fmt_number_si.md#great_tables.GT.fmt_number_si) may suit them better; both are on the [More Formatting Options](more-formatting.md) page.

## Locales

Number conventions differ around the world. In much of Europe, `1,234.5` is written `1.234,5`. Set a locale for the whole table with `GT(locale=...)`, or for one formatting call with the `locale=` argument of any `fmt_*()` method.

``` python
sales_df = pl.DataFrame({
    "store": ["Berlin", "Munich", "Hamburg"],
    "revenue": [1234567.5, 987654.25, 456789.0],
    "share": [0.462, 0.369, 0.169],
})

(
    GT(sales_df, rowname_col="store", locale="de")
    .fmt_currency(columns="revenue", currency="EUR", placement="right", incl_space=True)
    .fmt_percent(columns="share", decimals=1)
)
```

|         | revenue        | share |
|---------|----------------|-------|
| Berlin  | 1.234.567,50 € | 46,2% |
| Munich  | 987.654,25 €   | 36,9% |
| Hamburg | 456.789,00 €   | 16,9% |

A locale ID is a language code (`"de"`, `"fr"`, `"ja"`), optionally with a region (`"de-AT"`, `"fr-CA"`, `"en-IN"`). The locale sets the decimal mark, the digit separators and the month and day names used by date formatters. It doesn't move the currency symbol, which [fmt_currency()](../reference/GT.fmt_currency.md#great_tables.GT.fmt_currency) puts before the amount unless you set `placement="right"` (with `incl_space=True` for the space that German and French use). To set only the marks, `sep_mark=` and `dec_mark=` override them directly.

The [with_locale()](../reference/GT.with_locale.md#great_tables.GT.with_locale) method sets the table's locale too, which is handy when the table is made somewhere else. A formatter uses the locale the table has when the formatter is called, so call [with_locale()](../reference/GT.with_locale.md#great_tables.GT.with_locale) before the formatters it should change. Here, the revenue is formatted after the locale is set and follows it, while the share was formatted before and doesn't.

``` python
(
    GT(sales_df, rowname_col="store")
    .fmt_percent(columns="share", decimals=1)
    .with_locale("fr")
    .fmt_currency(columns="revenue", currency="EUR", placement="right", incl_space=True)
)
```

|         | revenue        | share |
|---------|----------------|-------|
| Berlin  | 1 234 567,50 € | 46.2% |
| Munich  | 987 654,25 €   | 36.9% |
| Hamburg | 456 789,00 €   | 16.9% |

A `locale=` given to a formatter takes precedence over the table's locale, wherever it was set.

Digits can also be grouped with the Indian numbering system by using `system="ind"` in [fmt_number()](../reference/GT.fmt_number.md#great_tables.GT.fmt_number) and [fmt_integer()](../reference/GT.fmt_integer.md#great_tables.GT.fmt_integer). Here, the last three digits are separated and then groups of two follow, which corresponds to thousands, lakhs, and crores. With `compact=True`, large values are then expressed in lakhs (`Lac`) and crores (`Cr`).

``` python
fmt_number_ind_1 = vals.fmt_number([3000.63, 236742.37, 12345678.9], system="ind")
fmt_number_ind_2 = vals.fmt_number([3000.63, 236742.37, 12345678.9], system="ind", compact=True)

print(fmt_number_ind_1, fmt_number_ind_2, sep="\n")
```

    ['3,000.63', '2,36,742.37', '1,23,45,678.90']
    ['3,000.63', '2.37 Lac', '1.23 Cr']

## Formatting Values Outside a Table

While we can use the `fmt_*()` methods on a table, we can also use the functional versions of these methods on scalar values or lists of values. These variants exist within the `vals` module. While arguments across these functions and their corresponding method aren't exactly the same, there are nonetheless many arguments that are shared among them. Here are some of the most commonly used arguments:

- `decimals=`: set a fixed precision of decimal places
- `sep_mark=`, `dec_mark=`: set digit separators and the decimal symbol (defaults are `","` and `"."`)
- `scale_by=`: we can choose to scale targeted values by a multiplier value
- `compact=`: larger figures (thousands, millions, etc.) can be autoscaled and decorated with the appropriate suffixes (e.g., `"10000"` becomes `"10K"`)
- `pattern=`: option to use a text pattern for decoration of the formatted values
- `locale=`: providing a locale ID (e.g., `"en"`, `"fr"`, `"de-AT"`, etc.) will result in numeric formatting specific to the chosen locale

Here are a number of examples that use [vals.fmt_number()](../reference/vals.fmt_number.md#great_tables.vals.fmt_number).

``` python
fmt_number_1 = vals.fmt_number([1.64, 3.26, 3000.63, 236742.37])
fmt_number_2 = vals.fmt_number([1.64, 3.26, 3000.63, 236742.37], compact=True)
fmt_number_3 = vals.fmt_number([1.64, 3.26, 3000.63, 236742.37], decimals=3)
fmt_number_4 = vals.fmt_number([1.64, 3.26, 3000.63, 236742.37], pattern="[{x}]")
fmt_number_5 = vals.fmt_number([1.64, 3.26, 3000.63, 236742.37], locale="es")

print(fmt_number_1, fmt_number_2, fmt_number_3, fmt_number_4, fmt_number_5, sep="\n")
```

    ['1.64', '3.26', '3,000.63', '236,742.37']
    ['1.64', '3.26', '3.00K', '236.74K']
    ['1.640', '3.260', '3,000.630', '236,742.370']
    ['[1.64]', '[3.26]', '[3,000.63]', '[236,742.37]']
    ['1,64', '3,26', '3000,63', '236.742,37']

Scientific notation can be done with [vals.fmt_scientific()](../reference/vals.fmt_scientific.md#great_tables.vals.fmt_scientific).

``` python
fmt_sci_1 = vals.fmt_scientific([0.00064, 7.353, 863454.63])
fmt_sci_2 = vals.fmt_scientific([1.64, 3.26, 3000.63], decimals=3)
fmt_sci_3 = vals.fmt_scientific([1.64, 3.26, 3000.63], exp_style="E")
fmt_sci_4 = vals.fmt_scientific([1.64, 3.26, 3000.63], locale="de")

print(fmt_sci_1, fmt_sci_2, fmt_sci_3, fmt_sci_4, sep="\n")
```

    ["6.40&nbsp;×&nbsp;10<sup style='font-size: 65%;'>−4</sup>", '7.35', "8.63&nbsp;×&nbsp;10<sup style='font-size: 65%;'>5</sup>"]
    ['1.640', '3.260', "3.001&nbsp;×&nbsp;10<sup style='font-size: 65%;'>3</sup>"]
    ['1.64E00', '3.26E00', '3.00E03']
    ['1,64', '3,26', "3,00&nbsp;×&nbsp;10<sup style='font-size: 65%;'>3</sup>"]

The `vals` functions are especially handy during development, when you want to quickly test how a formatting option looks without building a full table. They're also what summary rows use: the `fmt=` argument of [summary_rows()](../reference/GT.summary_rows.md#great_tables.GT.summary_rows) takes a `vals` function (see [Summary Rows](summary-rows.md)). There are many options to explore with each type of formatting and so visiting the [API Reference](../reference/index.md) is certainly worthwhile.

## HTML Escaping of Cell Values

When rendering to HTML, **Great Tables** automatically escapes special characters (`<`, `>`, `&`, `"`, `'`) in body cells that have *not* been processed by a `fmt_*()` method. This prevents cross-site scripting (XSS) when displaying untrusted data (e.g., user-submitted text, CSV uploads) in web applications, dashboards, or reports.

Cells that *have* been formatted (e.g., with [fmt_number()](../reference/GT.fmt_number.md#great_tables.GT.fmt_number), [fmt_markdown()](../reference/GT.fmt_markdown.md#great_tables.GT.fmt_markdown), [fmt_image()](../reference/GT.fmt_image.md#great_tables.GT.fmt_image), etc.) are treated as trusted HTML and are not escaped. This allows formatters to produce rich HTML content like images, links, and styled text.

To include raw HTML or Markdown in cells that would otherwise be escaped, use a formatting method with the [html()](../reference/html.md#great_tables.md) or [md()](../reference/md.md#great_tables.md) helpers:

``` python
from great_tables import html, md

df = pl.DataFrame({
    "plain": ["x & y", "a < b"],
    "rich_html": ["<b>bold</b>", "<em>italic</em>"],
    "rich_md": ["**bold**", "*italic*"],
})

(
    GT(df)
    .fmt(columns="rich_html", fns=lambda x: html(x).to_html())
    .fmt(columns="rich_md", fns=lambda x: md(x).to_html())
)
```

| plain  | rich_html | rich_md  |
|--------|-----------|----------|
| x & y  | **bold**  | **bold** |
| a \< b | *italic*  | *italic* |

In the table above, the `plain` column values are automatically escaped (e.g., `&` becomes `&amp;`), while the `rich_html` and `rich_md` column values are rendered as HTML because they were processed through [fmt()](../reference/GT.fmt.md#great_tables.GT.fmt) with the [html()](../reference/html.md#great_tables.md) and [md()](../reference/md.md#great_tables.md) helpers respectively.

For finer control, [fmt_passthrough()](../reference/GT.fmt_passthrough.md#great_tables.GT.fmt_passthrough) marks cells as formatted without transforming their values. By default it escapes special characters (just like unformatted cells), but you can set `escape=False` to pass values through as raw HTML. It also accepts a `pattern=` argument for decorating values:

``` python
df = pl.DataFrame({
    "safe_text": ["x & y", "a < b"],
    "raw_html": ["<b>bold</b>", "<em>italic</em>"],
    "decorated": ["ABC", "DEF"],
})

(
    GT(df)
    .fmt_passthrough(columns="safe_text")
    .fmt_passthrough(columns="raw_html", escape=False)
    .fmt_passthrough(columns="decorated", pattern="[{x}]")
)
```

| safe_text | raw_html | decorated |
|-----------|----------|-----------|
| x & y     | **bold** | \[ABC\]   |
| a \< b    | *italic* | \[DEF\]   |

The same escaping applies to row group labels, summary row labels, column labels, the title and subtitle, footnotes, and source notes. In all of these places, wrap the text in [md()](../reference/md.md#great_tables.md) or [html()](../reference/html.md#great_tables.md) when you do want it interpreted as Markdown or HTML.

Formatting is one of the most impactful things you can do to improve a table's readability. Choose the precision a column needs, keep it the same down the column, give changes a sign, and keep years and IDs free of separators. With the `fmt_*()` methods on a [GT](../reference/GT.md#great_tables.GT) object and the corresponding functions in the `vals` module, you have a comprehensive toolkit for turning raw numbers into polished, publication-ready content. Next, [Formatting Dates and Times](formatting-dates-and-times.md) does the same for dates, times and durations.
