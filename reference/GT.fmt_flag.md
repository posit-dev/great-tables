# GT.fmt_flag()

Generate flag icons for countries from their country codes.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_formats.py#L8826-L8948)

``` python
GT.fmt_flag(
    columns=None,
    rows=None,
    height="1em",
    sep=" ",
    use_title=True,
)
```

While it is fairly straightforward to insert images into body cells (using [`fmt_image()`](../reference/GT.fmt_image.md#great_tables.GT.fmt_image) is one way to it), there is often the need to incorporate specialized types of graphics within a table. One such group of graphics involves iconography representing different countries, and the [fmt_flag()](../reference/GT.fmt_flag.md#great_tables.GT.fmt_flag) method helps with inserting a flag icon (or multiple) in body cells. To make this work seamlessly, the input cells need to contain some reference to a country, and this can be in the form of a 2- or 3-letter ISO 3166-1 country code (e.g., Egypt has the `"EG"` country code). This method will parse the targeted body cells for those codes and insert the appropriate flag graphics.

Multiple flags can be included per cell by separating country codes with commas (e.g., `"GB,TT"`). The `sep=` argument allows for a common separator to be applied between flag icons.

Any code that isn't recognized as a 2- or 3-letter country code is left as is (i.e., the text is retained in place of a flag icon). This means that a column with a mix of valid and invalid codes can still be formatted, and the cells without flags can be identified and styled separately (e.g., with [tab_style()](../reference/GT.tab_style.md#great_tables.GT.tab_style)).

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
