# GT.fmt_email()

Format values as email links.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_formats.py#L4451-L4681)

``` python
GT.fmt_email(
    columns=None,
    rows=None,
    display_name=None,
    as_button=False,
    color="auto",
    show_underline="auto",
    button_fill="auto",
    button_width=None,
    button_outline=None,
    target="_blank",
)
```

A table of contacts, such as a staff directory or a list of the authors of a report, is more useful when its email addresses can be clicked to start writing a message. The [`fmt_email()`](../reference/GT.fmt_email.md#great_tables.GT.fmt_email) method turns email addresses in the table body into `mailto:` links, so that `"ann@example.com"` is displayed as an underlined link that opens the reader's email program with a new message to that address.

The address itself is the text of the link by default, and `display_name=` can replace it with a string used for every link (e.g., `display_name="Send Email"`) or with a function that receives each address and returns the text to show (`lambda x: x.split("@")[0]` gives `"ann"`). This text is shown as written (so `"<b>Ann</b>"` isn't read as HTML) unless it's given with [`html()`](../reference/html.md#great_tables.md). Links take the color of the text around them by default, and they are underlined, though `color=` sets a different color and `show_underline=False` removes the underline.

With `as_button=True`, each link is styled as a button, which is steel blue (`"#4682B4"`) with white text by default, and its fill color, width, and outline are set with `button_fill=`, `button_width=`, and `button_outline=` (the text color is chosen for contrast with a custom fill). The links have `target="_blank"` by default (so a webmail service opens in a new tab), and `target=None` removes the attribute. In LaTeX output, the links are written with the `href` command (so the **hyperref** package needs to be loaded), and the styling options only apply to HTML output.

For web addresses, there is [`fmt_url()`](../reference/GT.fmt_url.md#great_tables.GT.fmt_url), which has the same styling options.

## Parameters

`columns: SelectExpr = None`  
The columns to target. Can either be a single column name or a series of column names provided in a list.

`rows: RowSelectExpr = None`  
In conjunction with `columns=`, we can specify which of their rows should undergo formatting. The default is all rows, resulting in all rows in targeted columns being formatted. Alternatively, we can supply a row index, a list of row indices, or (for Polars DataFrames) a Polars expression such as `pl.col("x") > 0`.

`display_name: str | BaseText | Callable[[str], str | BaseText] | None = None`  
An optional display name to use instead of the raw email address. If a string is provided, it will be used as the visible text for all links. If a callable is provided, it will be called with the email address and should return the display text. The text is escaped, so any HTML in it is shown as text, unless it's wrapped in [html()](../reference/html.md#great_tables.md) (which a callable can also return).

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

[`fmt_email()`](../reference/GT.fmt_email.md#great_tables.GT.fmt_email) is compatible with body cells that hold strings (as found in the string columns of Pandas and Polars DataFrames). Any other types of body cells are ignored during formatting. This is to say that cells of incompatible data types may be targeted, but there will be no attempt to format them, so a number like `12` is left as it is. The strings aren't checked to be valid email addresses, so every string in the targeted cells becomes a link.

An ignored cell keeps the output of any formatter applied to it earlier, which means that a column with mixed types can be formatted by several formatters in turn. Missing values are left unformatted as well, and they can be replaced with [`sub_missing()`](../reference/GT.sub_missing.md#great_tables.GT.sub_missing).

## Examples

Using a subset of the [peeps](../reference/data.peeps.md#great_tables.data.peeps) dataset filtered to contacts in Australia, let's format the `email_addr` column as email links.

``` python
import polars as pl
from great_tables import GT, md, data

peeps_aus = (
    data.pl.peeps
    .filter(pl.col("country") == "AUS")
    .select(
        "name_given", "name_family", "address", "city",
        "state_prov", "postcode", "country", "email_addr",
    )
)

(
    GT(peeps_aus, rowname_col="name_family")
    .tab_header(title="Our Contacts in Australia")
    .fmt_email(columns="email_addr")
    .cols_label(
        name_given="First Name",
        address="Address",
        city="City",
        state_prov="State",
        postcode="Postcode",
        country="Country",
        email_addr="Email",
    )
)
```

| Our Contacts in Australia |  |  |  |  |  |  |  |
|----|----|----|----|----|----|----|----|
|  | First Name | Address | City | State | Postcode | Country | Email |
| Christison | Milla | 34 McGregor Street | Kinalung | NSW | 2880 | AUS | <milla_c@example.com> |
| Stead | Alannah | 44 Mt Berryman Road | Ropeley | QLD | 4343 | AUS | <alannahstead@example.com> |
| Fitzhardinge | Lucas | 88 Dossiter Street | Waterloo | TAS | 7109 | AUS | <lucas_fitz@example.com> |
| Goldhar | Lucinda | 24 Settlement Road | Dargo | VIC | 3862 | AUS | <lucinda_g@example.com> |
| Dearth | Alexis | 60 Sunnyside Road | Taylorville | SA | 5330 | AUS | <alexisdearth@example.com> |
| Hansen | Christopher | 99 Weemala Avenue | Gooloogong | NSW | 2805 | AUS | <chrishansen85@example.com> |
| Kaczmarek | Scott | 94 Peninsula Drive | Illawong | NSW | 2234 | AUS | <scott_kaczmarek@example.com> |
| Pugliesi | Brandon | 83 McDowall Street | Balmoral Ridge | QLD | 4552 | AUS | <brandon_pugliesi@example.com> |
| Bremer | Rachel | 80 Argyle Street | Stratford | NSW | 2422 | AUS | <rachel_bremer@example.com> |
| Kerferd | Kaitlyn | 15 Souttar Terrace | Kingsley | WA | 6026 | AUS | <kaitlyn_kerferd@example.com> |

We can use `display_name=` with a callable to show just the local part of the email address before the `@` sign.

``` python
(
    GT(peeps_aus, rowname_col="name_family")
    .tab_header(title="Our Contacts in Australia")
    .fmt_email(
        columns="email_addr",
        display_name=lambda x: x.split("@")[0],
        color="gray25",
    )
    .cols_label(
        name_given="First Name",
        address="Address",
        city="City",
        state_prov="State",
        postcode="Postcode",
        country="Country",
        email_addr="Email",
    )
)
```

| Our Contacts in Australia |  |  |  |  |  |  |  |
|----|----|----|----|----|----|----|----|
|  | First Name | Address | City | State | Postcode | Country | Email |
| Christison | Milla | 34 McGregor Street | Kinalung | NSW | 2880 | AUS | [milla_c](mailto:milla_c@example.com) |
| Stead | Alannah | 44 Mt Berryman Road | Ropeley | QLD | 4343 | AUS | [alannahstead](mailto:alannahstead@example.com) |
| Fitzhardinge | Lucas | 88 Dossiter Street | Waterloo | TAS | 7109 | AUS | [lucas_fitz](mailto:lucas_fitz@example.com) |
| Goldhar | Lucinda | 24 Settlement Road | Dargo | VIC | 3862 | AUS | [lucinda_g](mailto:lucinda_g@example.com) |
| Dearth | Alexis | 60 Sunnyside Road | Taylorville | SA | 5330 | AUS | [alexisdearth](mailto:alexisdearth@example.com) |
| Hansen | Christopher | 99 Weemala Avenue | Gooloogong | NSW | 2805 | AUS | [chrishansen85](mailto:chrishansen85@example.com) |
| Kaczmarek | Scott | 94 Peninsula Drive | Illawong | NSW | 2234 | AUS | [scott_kaczmarek](mailto:scott_kaczmarek@example.com) |
| Pugliesi | Brandon | 83 McDowall Street | Balmoral Ridge | QLD | 4552 | AUS | [brandon_pugliesi](mailto:brandon_pugliesi@example.com) |
| Bremer | Rachel | 80 Argyle Street | Stratford | NSW | 2422 | AUS | [rachel_bremer](mailto:rachel_bremer@example.com) |
| Kerferd | Kaitlyn | 15 Souttar Terrace | Kingsley | WA | 6026 | AUS | [kaitlyn_kerferd](mailto:kaitlyn_kerferd@example.com) |

Button-styled email links are also supported.

``` python
(
    GT(peeps_aus.head(5), rowname_col="name_family")
    .tab_header(title="Contact Us")
    .fmt_email(
        columns="email_addr",
        display_name="Send Email",
        as_button=True,
        button_fill="#228B22",
    )
    .cols_label(
        name_given="First Name",
        address="Address",
        city="City",
        state_prov="State",
        postcode="Postcode",
        country="Country",
        email_addr="Email",
    )
)
```

| Contact Us |  |  |  |  |  |  |  |
|----|----|----|----|----|----|----|----|
|  | First Name | Address | City | State | Postcode | Country | Email |
| Christison | Milla | 34 McGregor Street | Kinalung | NSW | 2880 | AUS | [Send Email](mailto:milla_c@example.com) |
| Stead | Alannah | 44 Mt Berryman Road | Ropeley | QLD | 4343 | AUS | [Send Email](mailto:alannahstead@example.com) |
| Fitzhardinge | Lucas | 88 Dossiter Street | Waterloo | TAS | 7109 | AUS | [Send Email](mailto:lucas_fitz@example.com) |
| Goldhar | Lucinda | 24 Settlement Road | Dargo | VIC | 3862 | AUS | [Send Email](mailto:lucinda_g@example.com) |
| Dearth | Alexis | 60 Sunnyside Road | Taylorville | SA | 5330 | AUS | [Send Email](mailto:alexisdearth@example.com) |
