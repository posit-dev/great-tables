# GT.describe()

Describe a table in a few plain sentences.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_describe.py#L19-L96)

```python
GT.describe()
```

An image of a table can't be read by a screen reader, and a model that can't see images (or a
chat app that drops them) gets nothing from it. The [describe()](GT.describe.md#great_tables.GT.describe) method gives a short
description of the table in words, for the alternative text of an image of it, or for the text
around one. It says what the table is (its title and subtitle), how big it is, what its columns
are, what labels its rows, and how its rows are grouped. It describes the table's structure,
not its data: for summary statistics of the data, use the DataFrame's own [describe()](GT.describe.md#great_tables.GT.describe).

The description is in English, and is plain text, so it should be escaped when it's put in
HTML (with `html.escape()`, for an `alt=` attribute). An image made with
[`as_image()`](GT.as_image.md#great_tables.GT.as_image) comes with it, as its `alt_text` attribute.

## Returns

::: {.definition-list}

* `str`
  - The description, as one to three sentences.

:::

## Examples

Let's make a table of some cars from the [gtcars](data.gtcars.md#great_tables.data.gtcars) dataset, with a title and the models in the
stub, and describe it.

```{.python .cell-code}
from great_tables import GT, data

gtcars_mini = data.pl.gtcars.select(["mfr", "model", "year", "msrp"]).head(5)

gt_tbl = (
    GT(gtcars_mini, rowname_col="model")
    .tab_header(title="Some Cars from gtcars")
    .cols_label(mfr="Manufacturer", year="Year", msrp="MSRP")
    .fmt_currency(columns="msrp")
)

gt_tbl.describe()
```

```
'Some Cars from gtcars. A table with 5 rows and 3 columns: Manufacturer, Year, and MSRP. The rows are labeled by model.'
```

With row groups, the description names them too.

```{.python .cell-code}
GT(gtcars_mini, rowname_col="model", groupname_col="mfr").describe()
```

```
'A table with 5 rows and 2 columns: year and msrp. The rows are labeled by model, in 2 groups: Ford and Ferrari.'
```
