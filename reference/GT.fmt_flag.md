# GT.fmt_flag()

Generate flag icons for countries from their country codes.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_formats.py#L9706-L9854)

``` python
GT.fmt_flag(
    columns=None,
    rows=None,
    height="1em",
    sep=" ",
    use_title=True,
)
```

Flags are a familiar way to mark the countries in a table, whether a table of populations, of results in an international competition, or of the offices of a company, and they help readers find a country at a glance. The [`fmt_flag()`](../reference/GT.fmt_flag.md#great_tables.GT.fmt_flag) method replaces the country codes in the targeted cells with circular flag icons.

The codes are the 2- or 3-letter codes of ISO 3166-1, so Egypt can be given as `"EG"` or `"EGY"` (in uppercase or lowercase), and both give the same flag. A cell can hold several codes separated by commas (like `"GB,TT"`), and the flags are then placed side by side with the string in `sep=` (a space by default) between them. A code that isn't recognized is kept as text in place of a flag, so `"XX"` is left as it is, which means that a column with a mix of valid and invalid codes can still be formatted, and the cells without flags can be found and styled separately.

The flags are 1em tall by default, the height of a line of text, and `height=` can make them larger or smaller, where a number is taken as a length in pixels (`height=20` gives a height of `20px`). Each flag has the country's name as a title, which is shown as a tooltip when the pointer is over it and which screen readers announce (so `"EG"` is announced as "Egypt"), while `use_title=False` drops the title and marks the flags as decorative. The flags are drawn as inline SVG, and their data is included in **Great Tables**, so no web requests are made to get them.

The [*Country Flags*](../user-guide/more-formatting.md#country-flags) section of the **User Guide** has more on this method, and the [*Images, Icons, Flags, and Nanoplots*](../user-guide/accessibility.md#images-icons-flags-and-nanoplots) section covers the accessibility of the flags. Other graphics can be placed in cells with [`fmt_image()`](../reference/GT.fmt_image.md#great_tables.GT.fmt_image) and [`fmt_icon()`](../reference/GT.fmt_icon.md#great_tables.GT.fmt_icon).

## Parameters

`columns: SelectExpr = None`  
The columns to target. Can either be a single column name or a series of column names provided in a list.

`rows: RowSelectExpr = None`  
In conjunction with `columns=`, we can specify which of their rows should undergo formatting. The default is all rows, resulting in all rows in targeted columns being formatted. Alternatively, we can supply a row index, a list of row indices, or (for Polars DataFrames) a Polars expression such as `pl.col("x") > 0`.

`height: str | float | None = "1em"`  
The height of the flag icons. The default value is `"1em"`. If given as a number, it is assumed to be in pixels.

`sep: str = " "`  
In the output of multiple flag icons within a body cell, `sep=` provides the separator between each of the flag icons.

`use_title: bool = True`  
The option to include a title attribute with the country name when hovering over the flag icon. The default is `True`.

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Compatibility Of Formatting Function With Data Values

[`fmt_flag()`](../reference/GT.fmt_flag.md#great_tables.GT.fmt_flag) is compatible with body cells that hold strings (as found in the string columns of Pandas and Polars DataFrames), and every string is taken to be one or more country codes. Any other types of body cells are ignored during formatting. This is to say that cells of incompatible data types may be targeted, but there will be no attempt to format them, so a number like `12` is left as it is.

An ignored cell keeps the output of any formatter applied to it earlier, which means that a column with mixed types can be formatted by several formatters in turn. Missing values are left unformatted as well, and they can be replaced with [`sub_missing()`](../reference/GT.sub_missing.md#great_tables.GT.sub_missing). The flags are only shown in HTML output, since this method isn't implemented for LaTeX output (where it leaves the country codes as they are, with a warning).

## Examples

Let's use the [countrypops](../reference/data.countrypops.md#great_tables.data.countrypops) dataset to create a new table with flag icons. We will only include a few columns and rows from that table. The `country_code_2` column has 2-letter country codes in the format required for [fmt_flag()](../reference/GT.fmt_flag.md#great_tables.GT.fmt_flag) and using that method transforms the codes to circular flag icons.

``` python
from great_tables import GT, data
import polars as pl

countrypops_mini = (
    data.pl.countrypops
    .filter(pl.col("year") == 2021)
    .filter(pl.col("country_name").str.starts_with("S"))
    .sort("country_name")
    .head(10)
    .drop(["year", "country_code_3"])
)

(
    GT(countrypops_mini)
    .fmt_integer(columns="population")
    .fmt_flag(columns="country_code_2")
    .cols_label(
        country_code_2="",
        country_name="Country",
        population="Population (2021)"
    )
    .cols_move_to_start(columns="country_code_2")
)
```

|                            | Country                   | Population (2021) |
|----------------------------|---------------------------|-------------------|
| Samoa                      | Samoa                     | 213,779           |
| San Marino                 | San Marino                | 34,252            |
| Sao Tome and Principe      | Sao Tome and Principe     | 221,961           |
| Saudi Arabia               | Saudi Arabia              | 30,784,383        |
| Senegal                    | Senegal                   | 17,220,867        |
| Serbia                     | Serbia                    | 6,834,326         |
| Seychelles                 | Seychelles                | 99,258            |
| Sierra Leone               | Sierra Leone              | 8,094,602         |
| Singapore                  | Singapore                 | 5,453,566         |
| Sint Maarten (Dutch part)  | Sint Maarten (Dutch part) | 41,571            |

Here's another example (again using [countrypops](../reference/data.countrypops.md#great_tables.data.countrypops)) where we generate a table providing populations every five years for the Benelux countries (`"BEL"`, `"NLD"`, and `"LUX"`). After some filtering and a pivot, the [fmt_flag()](../reference/GT.fmt_flag.md#great_tables.GT.fmt_flag) method is used to obtain flag icons from 3-letter country codes present in the `country_code_3` column.

``` python
import polars.selectors as cs

countrypops_mini = (
    data.pl.countrypops
    .filter(pl.col("country_code_3").is_in(["BEL", "NLD", "LUX"]))
    .filter((pl.col("year") % 10 == 0) & (pl.col("year") >= 1960))
    .pivot("year", index = ["country_code_3", "country_name"], values="population")
)

(
    GT(countrypops_mini)
    .tab_header(title="Populations of the Benelux Countries")
    .tab_spanner(label="Year", columns=cs.numeric())
    .fmt_integer(columns=cs.numeric())
    .fmt_flag(columns="country_code_3")
    .cols_label(
        country_code_3="",
        country_name="Country"
    )
)
```

| Populations of the Benelux Countries |  |  |  |  |  |  |  |  |
|----|----|----|----|----|----|----|----|----|
|  | Country | Year |  |  |  |  |  |  |
|  |  | 1960 | 1970 | 1980 | 1990 | 2000 | 2010 | 2020 |
| Belgium | Belgium | 9,153,489 | 9,655,549 | 9,859,242 | 9,967,379 | 10,251,250 | 10,895,586 | 11,538,604 |
| Luxembourg | Luxembourg | 313,970 | 339,171 | 364,150 | 381,850 | 436,300 | 506,953 | 630,419 |
| Netherlands | Netherlands | 11,486,631 | 13,038,526 | 14,149,800 | 14,951,510 | 15,925,513 | 16,615,394 | 17,441,500 |
