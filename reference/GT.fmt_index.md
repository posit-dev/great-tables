# GT.fmt_index()

Format values as index characters.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_formats.py#L3862-L4024)

``` python
GT.fmt_index(
    columns=None,
    rows=None,
    case="upper",
    index_algo="repeat",
    pattern="{x}",
    locale=None,
)
```

Letters are often used in place of numbers to label things that are ordered or enumerated, such as the panels of a figure, the options in a survey, the appendices of a report, or the footnote marks of a table. The [`fmt_index()`](../reference/GT.fmt_index.md#great_tables.GT.fmt_index) method transforms numeric values to such index characters, so that `1` becomes `"A"`, `2` becomes `"B"`, and `26` becomes `"Z"`.

Values beyond the 26 letters of the alphabet are handled by the algorithm chosen in `index_algo=`. The default `"repeat"` algorithm repeats the letter once more for each pass through the alphabet (`27` becomes `"AA"`, `28` becomes `"BB"`, and `53` becomes `"AAA"`), which is the convention for labeling lists in documents. The `"excel"` algorithm uses the column naming of spreadsheets instead, where `27` becomes `"AA"`, `28` becomes `"AB"`, and `53` becomes `"BA"`.

Values that aren't whole numbers are rounded to the nearest integer (with halves rounded up, so `2.5` gives `"C"`), negative values are taken as their absolute value (`-3` gives `"C"`), and zero gives an empty string. The letters are uppercase by default, and `case="lower"` gives lowercase letters. The `pattern=` argument places other text around the letters, so that `3` with `case="lower"` and `pattern="({x})"` becomes `"(c)"` (the pattern isn't applied to the empty string from a zero). The index characters are always the letters `A` through `Z`, and the `locale=` argument is currently reserved for future use.

To show the values as Roman numerals instead, use [`fmt_roman()`](../reference/GT.fmt_roman.md#great_tables.GT.fmt_roman).

## Parameters

`columns: SelectExpr = None`  
The columns to target. Can either be a single column name or a series of column names provided in a list.

`rows: RowSelectExpr = None`  
In conjunction with `columns=`, we can specify which of their rows should undergo formatting. The default is all rows, resulting in all rows in targeted columns being formatted. Alternatively, we can supply a row index, a list of row indices, or (for Polars DataFrames) a Polars expression such as `pl.col("x") > 0`.

`case: str = "upper"`  
The case of the resulting index characters. Use `"upper"` (the default) for uppercase letters or `"lower"` for lowercase.

`index_algo: str = "repeat"`  
The algorithm to use when values exceed the index character set size. `"repeat"` (the default) repeats characters (1→A, …, 27→AA, 28→BB). `"excel"` uses Excel-style column naming (1→A, …, 27→AA, 28→AB).

`pattern: str = "{x}"`  
A formatting pattern that allows for decoration of the formatted value. The formatted value is represented by `{x}` and all other characters are interpreted as string literals.

`locale: str | None = None`  
An optional locale ID. Currently reserved for future use; index characters default to the English A-Z set regardless of locale.

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Compatibility Of Formatting Function With Data Values

[`fmt_index()`](../reference/GT.fmt_index.md#great_tables.GT.fmt_index) is compatible with body cells that hold numbers (`int`, `float`, and `Decimal` values, as found in the integer, floating-point, and decimal columns of Pandas and Polars DataFrames). Any other types of body cells are ignored during formatting. This is to say that cells of incompatible data types may be targeted, but there will be no attempt to format them. Boolean values aren't taken to be numbers, so `True` and `False` are left as they are, as are numbers and letters stored as strings (like `"3"` or `"C"`).

An ignored cell keeps the output of any formatter applied to it earlier, which means that a column with mixed types can be formatted by several formatters in turn. Missing values are left unformatted as well, and they can be replaced with [`sub_missing()`](../reference/GT.sub_missing.md#great_tables.GT.sub_missing).

## Adapting Output To A Specific `locale`

The `locale` argument is accepted (and a locale set in [`GT()`](../reference/GT.md#great_tables.GT) is received), but it currently has no effect on the output. The index characters are the English letters `A` through `Z` for every locale, so `3` becomes `"C"` with `locale="el"` or `locale="ru"` just as it does with `locale="en"`. The argument is reserved for future use.

## Examples

Let's use the [towny](../reference/data.towny.md#great_tables.data.towny) dataset to create a table of the five smallest census subdivisions by population. The ranking column is formatted as index characters (A through E) and merged with the subdivision name.

``` python
import polars as pl
from great_tables import GT, md, data

towny_mini = (
    data.pl.towny
    .select("name", "census_div", "population_2021")
    .group_by("census_div")
    .agg(pl.col("population_2021").sum().alias("population"))
    .sort("population")
    .head(5)
    .with_row_index("ranking", offset=1)
    .select("ranking", "census_div", "population")
)

(
    GT(towny_mini)
    .fmt_integer(columns="population")
    .fmt_index(columns="ranking", pattern="{x}.")
    .cols_merge(columns=["ranking", "census_div"])
    .cols_align(align="left", columns="ranking")
    .cols_label(
        ranking=md("Census<br>Subdivision"),
        population=md("Population<br>in 2021"),
    )
    .tab_header(title=md("The Smallest<br>Census Subdivisions"))
    .tab_options(table_width="325px")
)
```

[TABLE]

Using `index_algo="excel"` produces Excel-style column naming when values exceed 26. Here we show both algorithms side by side.

``` python
import polars as pl
from great_tables import GT

df = pl.DataFrame({
    "value": [1, 5, 13, 26, 27, 28, 52, 53, 100],
})

(
    GT(
        df.with_columns(
            repeat=pl.col("value"),
            excel=pl.col("value"),
        )
    )
    .fmt_index(columns="repeat", index_algo="repeat")
    .fmt_index(columns="excel", index_algo="excel")
    .cols_label(value="Value", repeat="Repeat", excel="Excel")
)
```

| Value | Repeat | Excel |
|-------|--------|-------|
| 1     | A      | A     |
| 5     | E      | E     |
| 13    | M      | M     |
| 26    | Z      | Z     |
| 27    | AA     | AA    |
| 28    | BB     | AB    |
| 52    | ZZ     | AZ    |
| 53    | AAA    | BA    |
| 100   | VVVV   | CV    |
