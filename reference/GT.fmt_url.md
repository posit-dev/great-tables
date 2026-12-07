# GT.fmt_url()

Format values as URL links.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_formats.py#L4225-L4448)

``` python
GT.fmt_url(
    columns=None,
    rows=None,
    label=None,
    as_button=False,
    color="auto",
    show_underline="auto",
    button_fill="auto",
    button_width=None,
    button_outline=None,
    target="_blank",
)
```

Tables often list web addresses, such as the home pages of organizations, the sources of data, or the download pages of software, and a reader expects to be able to click on them. The [`fmt_url()`](../reference/GT.fmt_url.md#great_tables.GT.fmt_url) method turns URL strings in the table body into links, so that `"https://posit.co"` is displayed as an underlined link with that same text.

A link opens in a new browser tab by default, and `target=None` makes it open in the same tab. The text of a link can be changed in three ways: `label=` takes a string that is used for every link in the targeted cells (e.g., `label="Website"`), or a function that receives each URL and returns its label (such as one that removes the `"https://"` prefix), and a cell holding a Markdown-style link like `"[Posit](https://posit.co)"` gets its own label (`"Posit"`). A label is shown as written (so `"<b>New</b>"` isn't read as HTML) unless it's given with [`html()`](../reference/html.md#great_tables.md). A URL is used as it is, so it should include its scheme (like `"https://"`) to work as an external link.

Links take the color of the text around them by default (so that a web page's link color doesn't reach into the table), and they are underlined, though `color=` sets a different color and `show_underline=False` removes the underline. With `as_button=True`, each link is styled as a button, which is steel blue (`"#4682B4"`) with white text by default. The button's fill color is set with `button_fill=` (where the text color is then chosen for contrast), its width with `button_width=` (e.g., `"150px"`), and its outline with `button_outline=`. In LaTeX output, the links are written with the `href` command (so the **hyperref** package needs to be loaded), and the styling options only apply to HTML output.

For email addresses, there is [`fmt_email()`](../reference/GT.fmt_email.md#great_tables.GT.fmt_email), which writes `mailto:` links with the same styling options.

## Parameters

`columns: SelectExpr = None`  
The columns to target. Can either be a single column name or a series of column names provided in a list.

`rows: RowSelectExpr = None`  
In conjunction with `columns=`, we can specify which of their rows should undergo formatting. The default is all rows, resulting in all rows in targeted columns being formatted. Alternatively, we can supply a row index, a list of row indices, or (for Polars DataFrames) a Polars expression such as `pl.col("x") > 0`.

`label: str | BaseText | Callable[[str], str | BaseText] | None = None`  
An optional label to use for the link. If a string is provided, it will be used as the visible text for all links. If a callable is provided, it will be called with the URL string and should return the display label. The label is escaped, so any HTML in it is shown as text, unless it's wrapped in [html()](../reference/html.md#great_tables.md) (which a callable can also return).

`as_button: bool = False`  
Should the link be styled as a button? By default this is `False`.

`color: str = "auto"`  
The color of the link text. The default `"auto"` gives regular links the color of the text around them (so that a page's link color doesn't reach into the table) and buttons `"#FFFFFF"` (white). Any CSS color name or hex value can be used.

`show_underline: str | bool = "auto"`  
Should the link be underlined? The default `"auto"` uses `True` for regular links and `False` for buttons. Set explicitly to `True` or `False` to override.

`button_fill: str = "auto"`  
The background color for button-style links. The default `"auto"` uses `"#4682B4"` (steel blue). Only used when `as_button=True`.

`button_width: str | None = None`  
The width of the button. Should be a CSS width string (e.g., `"150px"`). By default buttons size to their content.

`button_outline: str | None = None`  
The CSS outline for the button (e.g., `"2px solid #ccc"`). By default, a light gray outline is automatically added when the button fill color is very light, and hidden otherwise.

`target: str | None = "_blank"`  
The `target` attribute for the anchor element. Defaults to `"_blank"` to open links in a new tab. Set to `None` to open in the same tab.

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Compatibility Of Formatting Function With Data Values

[`fmt_url()`](../reference/GT.fmt_url.md#great_tables.GT.fmt_url) is compatible with body cells that hold strings (as found in the string columns of Pandas and Polars DataFrames). Any other types of body cells are ignored during formatting. This is to say that cells of incompatible data types may be targeted, but there will be no attempt to format them, so a number like `12` is left as it is.

An ignored cell keeps the output of any formatter applied to it earlier, which means that a column with mixed types can be formatted by several formatters in turn. Missing values are left unformatted as well, and they can be replaced with [`sub_missing()`](../reference/GT.sub_missing.md#great_tables.GT.sub_missing).

## Examples

Using a subset of the [towny](../reference/data.towny.md#great_tables.data.towny) dataset, let's format the `website` column as URL links.

``` python
import polars as pl
from great_tables import GT, md, data

towny_top = (
    data.pl.towny
    .filter(pl.col("csd_type") == "city")
    .select("name", "website", "population_2021")
    .sort("population_2021", descending=True)
    .head(10)
)

(
    GT(towny_top)
    .tab_header(
        title=md("The 10 Largest Municipalities in `towny`"),
        subtitle="Population values taken from the 2021 census.",
    )
    .fmt_integer(columns="population_2021")
    .fmt_url(columns="website")
    .cols_label(
        name="Name",
        website="Site",
        population_2021="Population",
    )
)
```

| The 10 Largest Municipalities in `towny` |  |  |
|----|----|----|
| Population values taken from the 2021 census. |  |  |
| Name | Site | Population |
| Toronto | <https://www.toronto.ca> | 2,794,356 |
| Ottawa | <https://ottawa.ca> | 1,017,449 |
| Mississauga | <https://www.mississauga.ca> | 717,961 |
| Brampton | <https://www.brampton.ca> | 656,480 |
| Hamilton | <https://www.hamilton.ca> | 569,353 |
| London | <https://london.ca> | 422,324 |
| Markham | <https://www.markham.ca> | 338,503 |
| Vaughan | <https://www.vaughan.ca> | 323,103 |
| Kitchener | <https://www.kitchener.ca> | 256,885 |
| Windsor | <https://www.citywindsor.ca> | 229,660 |

We can use a static label and disable underlines for a cleaner look, merging the URL column into the name column.

``` python
(
    GT(towny_top)
    .tab_header(
        title=md("The 10 Largest Municipalities in `towny`"),
        subtitle="Population values taken from the 2021 census.",
    )
    .fmt_integer(columns="population_2021")
    .fmt_url(columns="website", label="site", show_underline=False)
    .cols_merge(columns=["name", "website"], pattern="{0} ({1})")
    .cols_label(name="Name", population_2021="Population")
)
```

| The 10 Largest Municipalities in `towny`         |            |
|--------------------------------------------------|------------|
| Population values taken from the 2021 census.    |            |
| Name                                             | Population |
| Toronto ([site](https://www.toronto.ca))         | 2,794,356  |
| Ottawa ([site](https://ottawa.ca))               | 1,017,449  |
| Mississauga ([site](https://www.mississauga.ca)) | 717,961    |
| Brampton ([site](https://www.brampton.ca))       | 656,480    |
| Hamilton ([site](https://www.hamilton.ca))       | 569,353    |
| London ([site](https://london.ca))               | 422,324    |
| Markham ([site](https://www.markham.ca))         | 338,503    |
| Vaughan ([site](https://www.vaughan.ca))         | 323,103    |
| Kitchener ([site](https://www.kitchener.ca))     | 256,885    |
| Windsor ([site](https://www.citywindsor.ca))     | 229,660    |

Button-styled links can be created with `as_button=True`.

``` python
(
    GT(towny_top)
    .fmt_integer(columns="population_2021")
    .fmt_url(
        columns="website",
        label=lambda x: x.replace("https://", "").replace("www.", ""),
        as_button=True,
        button_fill="steelblue",
        button_width="150px",
    )
    .cols_label(
        name="Name",
        website="Website",
        population_2021="Population",
    )
)
```

| Name        | Website                                      | Population |
|-------------|----------------------------------------------|------------|
| Toronto     | [toronto.ca](https://www.toronto.ca)         | 2,794,356  |
| Ottawa      | [ottawa.ca](https://ottawa.ca)               | 1,017,449  |
| Mississauga | [mississauga.ca](https://www.mississauga.ca) | 717,961    |
| Brampton    | [brampton.ca](https://www.brampton.ca)       | 656,480    |
| Hamilton    | [hamilton.ca](https://www.hamilton.ca)       | 569,353    |
| London      | [london.ca](https://london.ca)               | 422,324    |
| Markham     | [markham.ca](https://www.markham.ca)         | 338,503    |
| Vaughan     | [vaughan.ca](https://www.vaughan.ca)         | 323,103    |
| Kitchener   | [kitchener.ca](https://www.kitchener.ca)     | 256,885    |
| Windsor     | [citywindsor.ca](https://www.citywindsor.ca) | 229,660    |
