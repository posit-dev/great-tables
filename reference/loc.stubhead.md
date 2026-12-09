# loc.stubhead

Target the stubhead.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_locations.py#L249-L298)

```python
loc.stubhead()
```

The stubhead is the cell above the stub, beside the column labels, where a label for the row
labels can go (set with [`tab_stubhead()`](GT.tab_stubhead.md#great_tables.GT.tab_stubhead)). The
[loc.stubhead()](loc.stubhead.md#great_tables.loc.stubhead) location targets it, for use in the `locations=` argument of
[`tab_style()`](GT.tab_style.md#great_tables.GT.tab_style) or of
[`tab_footnote()`](GT.tab_footnote.md#great_tables.GT.tab_footnote).

The stubhead exists only in a table with a stub (made with `rowname_col=` in [GT()](GT.md#great_tables.GT) or with
[`tab_stub()`](GT.tab_stub.md#great_tables.GT.tab_stub)), so on a table without one, a style here has no
effect. The row labels below it are targeted with [`loc.stub()`](loc.stub.md#great_tables.loc.stub),
and the column labels beside it with
[`loc.column_labels()`](loc.column_labels.md#great_tables.loc.column_labels). The User Guide has more on this in
[Location Selection](../user-guide/location-selection.md).

## Returns

::: {.definition-list}

* `LocStubhead`
  - A LocStubhead object, which is used for a `locations=` argument if specifying the stubhead
    of the table.

:::

## Examples

Let's use a subset of the [gtcars](data.gtcars.md#great_tables.data.gtcars) dataset in a new table. This table contains a stub (produced
by setting `rowname_col="model"` in the initial [GT()](GT.md#great_tables.GT) call). The stubhead is given a label by
way of the [`tab_stubhead()`](GT.tab_stubhead.md#great_tables.GT.tab_stubhead) method and this label can be
styled by using `locations=loc.stubhead()` within [`tab_style()`](GT.tab_style.md#great_tables.GT.tab_style).

```{.python .cell-code}
from great_tables import GT, style, loc
from great_tables.data import gtcars

(
    GT(
        gtcars[["mfr", "model", "hp", "trq", "msrp"]].head(5),
        rowname_col="model",
        groupname_col="mfr"
    )
    .tab_stubhead(label="car")
    .tab_style(
        style=style.text(color="red", weight="bold"),
        locations=loc.stubhead()
    )
    .fmt_integer(columns=["hp", "trq"])
    .fmt_currency(columns="msrp", decimals=0)
)
```

*\[Rich HTML output --- view on the documentation site\]*
