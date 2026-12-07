# google_font()

Specify a font from the *Google Fonts* service.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_helpers.py#L535-L608)

``` python
google_font(name)
```

The fonts that a table can count on are those of the reader's system, which vary from one system to the next. Google Fonts serves many free fonts over the web, so that a table can have the same distinctive font wherever it's shown. The [google_font()](../reference/google_font.md#great_tables.google_font) helper names one of these fonts, as in `google_font("IBM Plex Mono")`, for use where a font is given.

There are two such places: `font=` in [`opt_table_font()`](../reference/GT.opt_table_font.md#great_tables.GT.opt_table_font), for the font of the whole table, and `font=` in [`style.text()`](../reference/style.text.md#great_tables.style.text) (used with [`tab_style()`](../reference/GT.tab_style.md#great_tables.GT.tab_style)), for the font of some cells. Either way, the table's CSS gets an `@import` rule that loads the font from Google Fonts, so the font is shown only where the reader is online. Give fallback fonts after it (as a list in [opt_table_font()](../reference/GT.opt_table_font.md#great_tables.GT.opt_table_font)) for when it isn't. The name must be that of a font on Google Fonts, as it isn't checked.

Fonts only reach HTML output (and images made from it), so a Google Font has no effect in LaTeX output. For fonts that need no download, see the stacks of [`system_fonts()`](../reference/system_fonts.md#great_tables.system_fonts).

## Parameters

`name: str`  
The name of the Google Font to use.

## Returns

`GoogleFont`  
A GoogleFont object, which contains the name of the font and methods for incorporating the font in HTML output tables.

## Examples

Let's use the [exibble](../reference/data.exibble.md#great_tables.data.exibble) dataset to create a table of two columns and eight rows. We'll replace missing values with em dashes using [`sub_missing()`](../reference/GT.sub_missing.md#great_tables.GT.sub_missing). For text in the time column, we will use the font called `"IBM Plex Mono"` which is available from Google Fonts. This is defined inside the [google_font()](../reference/google_font.md#great_tables.google_font) call, itself within the [`style.text()`](../reference/style.text.md#great_tables.style.text) method that's applied to the `style=` parameter of [`tab_style()`](../reference/GT.tab_style.md#great_tables.GT.tab_style).

``` python
from great_tables import GT, exibble, style, loc, google_font

(
    GT(exibble[["char", "time"]])
    .sub_missing()
    .tab_style(
        style=style.text(font=google_font(name="IBM Plex Mono")),
        locations=loc.body(columns="time")
    )
)
```

| char       | time  |
|------------|-------|
| apricot    | 13:35 |
| banana     | 14:40 |
| coconut    | 15:45 |
| durian     | 16:50 |
| --          | 17:55 |
| fig        | --     |
| grapefruit | 19:10 |
| honeydew   | 20:20 |

We can use a subset of the [sp500](../reference/data.sp500.md#great_tables.data.sp500) dataset to create a small table. With [`fmt_currency()`](../reference/GT.fmt_currency.md#great_tables.GT.fmt_currency), we can display values as monetary values. Then, we'll set a larger font size for the table and opt to use the `"Merriweather"` font by calling [google_font()](../reference/google_font.md#great_tables.google_font) within [`opt_table_font()`](../reference/GT.opt_table_font.md#great_tables.GT.opt_table_font). In cases where that font may not materialize, we include two font fallbacks: `"Cochin"` and the catchall `"Serif"` group.

``` python
from great_tables import GT, google_font
from great_tables.data import sp500

(
    GT(sp500.drop(columns=["volume", "adj_close"]).head(10))
    .fmt_currency(columns=["open", "high", "low", "close"])
    .tab_options(table_font_size="20px")
    .opt_table_font(font=[google_font(name="Merriweather"), "Cochin", "Serif"])
)
```

| date       | open       | high       | low        | close      |
|------------|------------|------------|------------|------------|
| 2025-12-31 | \$6,898.82 | \$6,901.42 | \$6,844.55 | \$6,845.50 |
| 2025-12-30 | \$6,900.44 | \$6,913.25 | \$6,893.47 | \$6,896.24 |
| 2025-12-29 | \$6,903.60 | \$6,920.21 | \$6,888.76 | \$6,905.74 |
| 2025-12-26 | \$6,936.02 | \$6,945.77 | \$6,921.60 | \$6,929.94 |
| 2025-12-24 | \$6,904.91 | \$6,937.32 | \$6,904.91 | \$6,932.05 |
| 2025-12-23 | \$6,872.41 | \$6,910.88 | \$6,868.81 | \$6,909.79 |
| 2025-12-22 | \$6,865.21 | \$6,882.03 | \$6,855.74 | \$6,878.49 |
| 2025-12-19 | \$6,792.62 | \$6,840.02 | \$6,792.62 | \$6,834.50 |
| 2025-12-18 | \$6,778.06 | \$6,816.13 | \$6,758.50 | \$6,774.76 |
| 2025-12-17 | \$6,802.88 | \$6,812.26 | \$6,720.43 | \$6,721.43 |
