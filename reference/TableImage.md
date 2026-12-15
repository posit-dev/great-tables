# TableImage

An image or PDF of a table, with its alternative text.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_image.py#L9-L42)

```python
TableImage(alt_text="")
```

This is what [`as_image()`](GT.as_image.md#great_tables.GT.as_image) returns: a nokap `Capture` (so it has
the [data](panel.GTIPane.md#great_tables.panel.GTIPane.data), `format`, `mime_type`, `width`, `height`, `timing` and `diagnostics` of the
capture, and its `base64()`, `data_url()` and `save()` methods), with the table's description
added as `alt_text`.

## Attributes

::: {.definition-list}

* `alt_text: str`
  - The table's alternative text: the description from
    [`describe()`](GT.describe.md#great_tables.GT.describe), unless another was given to [as\_image()](GT.as_image.md#great_tables.GT.as_image). It's
    plain text, so escape it (with `html.escape()`) when putting it in HTML.

:::

## Methods

| Name                                           | Description                                                       |
| ---------------------------------------------- | ----------------------------------------------------------------- |
| [to\_dict()](#great_tables.TableImage.to_dict) | A JSON-ready description of the image, with its alternative text. |

:  {.gd-summary-table .caption-top .table}

### to\_dict()

A JSON-ready description of the image, with its alternative text.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_image.py#L36-L42)

```python
to_dict(
    *,
    data=False,
)
```

[data](panel.GTIPane.md#great_tables.panel.GTIPane.data) (as base64) is only included with `data=True`.
