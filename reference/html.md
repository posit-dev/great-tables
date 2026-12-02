# html()

Interpret input text as HTML-formatted text.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_helpers.py#L390-L426)

``` python
html(text)
```

For certain pieces of text (like in column labels or table headings) we may want to express them as raw HTML. In fact, with HTML, anything goes so it can be much more than just text. The [html()](../reference/html.md#great_tables.md) function will guard the input HTML against escaping, so, your HTML tags will come through as HTML when rendered.

## Parameters

`text: str`  
The text that is understood to contain HTML formatting.

## Returns

`Html`  
The text, marked as HTML. It can be given wherever a method takes text that may be formatted (a title, a column label, a source note, and so on).

## Examples

Here, [html()](../reference/html.md#great_tables.md) gives the table's title some colored text, and one of its column labels a subscript.

``` python
from great_tables import GT, exibble, html

(
    GT(exibble[["num", "char"]].head(3))
    .tab_header(title=html("A <span style='color: steelblue;'>small</span> table"))
    .cols_label(num=html("num<sub>1</sub>"))
)
```

| A small table |         |
|---------------|---------|
| num₁          | char    |
| 0.1111        | apricot |
| 2.222         | banana  |
| 33.33         | coconut |

See [`tab_header()`](../reference/GT.tab_header.md#great_tables.GT.tab_header) for more examples.
