# GT.tab_stubhead()

Add label text to the stubhead.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_stubhead.py#L11-L88)

``` python
GT.tab_stubhead(label)
```

When a table has a stub (the row labels set with `rowname_col=` in [GT()](../reference/GT.md#great_tables.GT)), the stub column gets no column label of its own: the cell above it, the stubhead, is empty. That's often fine, but a label there tells the reader what the row labels are, like `"Car"` above a column of car models. The [tab_stubhead()](../reference/GT.tab_stubhead.md#great_tables.GT.tab_stubhead) method sets that label.

The label can be plain text (with markup characters escaped), or Markdown or HTML through [`md()`](../reference/md.md#great_tables.md) and [`html()`](../reference/html.md#great_tables.md). With a hierarchical stub (where `rowname_col=` is a list of columns), a single label spans all of the stub columns, while a list of labels gives each stub column its own: with `rowname_col=["mfr", "model"]`, `tab_stubhead(["Maker", "Model"])` labels both. A later call replaces the label set before. Without a stub there's no stubhead, so the label isn't shown.

The stubhead can be styled with [`tab_style()`](../reference/GT.tab_style.md#great_tables.GT.tab_style) and [`loc.stubhead()`](../reference/loc.stubhead.md#great_tables.loc.stubhead), and the label is removed with [`rm_stubhead()`](../reference/GT.rm_stubhead.md#great_tables.GT.rm_stubhead). The User Guide has more on this in [The Stub: Row Labels](../user-guide/header-footer-stub.md#the-stub-row-labels).

## Parameters

`label: str | Text | list[str | Text]`  
The text to be used as the stubhead label. We can optionally use the [`md()`](../reference/md.md#great_tables.md) and [`html()`](../reference/html.md#great_tables.md) helper functions to style the text as Markdown or to retain HTML elements in the text. With a hierarchical stub (where `rowname_col=` is a list of columns), a single label spans all of the stub columns; alternatively, a list of labels can be provided, one per stub column (outermost first).

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Examples

Using a small subset of the [gtcars](../reference/data.gtcars.md#great_tables.data.gtcars) dataset, we can create a table with row labels. Since we have row labels in the stub (via use of `rowname_col="model"` in the [GT()](../reference/GT.md#great_tables.GT) call) we have a stubhead, so, let's add a stubhead label (`"car"`) with the [tab_stubhead()](../reference/GT.tab_stubhead.md#great_tables.GT.tab_stubhead) method to describe what's in the stub.

``` python
from great_tables import GT
from great_tables.data import gtcars

gtcars_mini = gtcars[["model", "year", "hp", "trq"]].head(5)

(
    GT(gtcars_mini, rowname_col="model")
    .tab_stubhead(label="car")
)
```

| car          | year | hp    | trq   |
|--------------|------|-------|-------|
| GT           | 2017 | 647.0 | 550.0 |
| 458 Speciale | 2015 | 597.0 | 398.0 |
| 458 Spider   | 2015 | 562.0 | 398.0 |
| 458 Italia   | 2014 | 562.0 | 398.0 |
| 488 GTB      | 2016 | 661.0 | 561.0 |

We can also use Markdown formatting for the stubhead label. In this example, we'll use `md("*Car*")` to make the label italicized.

``` python
from great_tables import GT, md
from great_tables.data import gtcars

(
    GT(gtcars_mini, rowname_col="model")
    .tab_stubhead(label=md("*Car*"))
)
```

| *Car*        | year | hp    | trq   |
|--------------|------|-------|-------|
| GT           | 2017 | 647.0 | 550.0 |
| 458 Speciale | 2015 | 597.0 | 398.0 |
| 458 Spider   | 2015 | 562.0 | 398.0 |
| 458 Italia   | 2014 | 562.0 | 398.0 |
| 488 GTB      | 2016 | 661.0 | 561.0 |
