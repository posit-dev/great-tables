# md()

Interpret input text as Markdown-formatted text.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_helpers.py#L348-L387)

``` python
md(text)
```

Markdown can be used in certain places (e.g., source notes, table title/subtitle, etc.) and we can expect it to render to HTML. There is also the [`html()`](../reference/html.md#great_tables.md) helper function that allows you to use raw HTML text.

## Parameters

`text: str`  
The text that is understood to contain Markdown formatting.

## Returns

`Md`  
The text, marked as Markdown. It can be given wherever a method takes text that may be formatted (a title, a column label, a source note, and so on).

## Examples

Here, [md()](../reference/md.md#great_tables.md) gives the table's title some bold text, its subtitle a link, and one of its column labels some italic text.

``` python
from great_tables import GT, exibble, md

(
    GT(exibble[["num", "char"]].head(3))
    .tab_header(
        title=md("A **small** table"),
        subtitle=md("From [Great Tables](https://posit-dev.github.io/great-tables/)"),
    )
    .cols_label(char=md("*char*"))
)
```

| A **small** table                                              |         |
|----------------------------------------------------------------|---------|
| From [Great Tables](https://posit-dev.github.io/great-tables/) |         |
| num                                                            | *char*  |
| 0.1111                                                         | apricot |
| 2.222                                                          | banana  |
| 33.33                                                          | coconut |

See [`tab_header()`](../reference/GT.tab_header.md#great_tables.GT.tab_header) and [`tab_source_note()`](../reference/GT.tab_source_note.md#great_tables.GT.tab_source_note) for more examples.
