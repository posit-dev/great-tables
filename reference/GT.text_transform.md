# GT.text\_transform()

Apply a custom text transformation to cells at specified locations.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_tab_create_modify.py#L444-L567)

```python
GT.text_transform(
    locations,
    fn,
)
```

Formatters turn data values into text, but sometimes the finished text needs one more change:
wrapping it in parentheses, changing its case, adding a marker, or rewriting it entirely. The
[`text_transform()`](GT.text_transform.md#great_tables.GT.text_transform) method applies a function of our own to
the text of the targeted cells, after all formatting has been done. With
`fn=lambda x: f"({x})"` on a column formatted by
[`fmt_number()`](GT.fmt_number.md#great_tables.GT.fmt_number), a cell showing `"1,234.50"` becomes
`"(1,234.50)"`.

The function is called once for each targeted cell with the cell's text as a string, and it
must return a string. That text is the output of any formatter or substitution applied to the
cell (like `"$1,234.50"` from [`fmt_currency()`](GT.fmt_currency.md#great_tables.GT.fmt_currency)), not the
data value, so a number arrives as text and has to be converted with `float()` (or similar)
before doing arithmetic with it. Cells that hold missing values are skipped, unless a
[`sub_missing()`](GT.sub_missing.md#great_tables.GT.sub_missing) substitution has given them text.

The `locations=` argument targets body cells with [`loc.body()`](loc.body.md#great_tables.loc.body),
and it can also target the row labels with [`loc.stub()`](loc.stub.md#great_tables.loc.stub), the row
group labels with [`loc.row_groups()`](loc.row_groups.md#great_tables.loc.row_groups), and the column labels
with [`loc.column_labels()`](loc.column_labels.md#great_tables.loc.column_labels). A list of locations applies the
same function to each of them. The transformations are applied when the table is rendered, in
the order that they were called, so a second [text\_transform()](GT.text_transform.md#great_tables.GT.text_transform) call receives the text returned
by the first.

The related methods [`text_replace()`](GT.text_replace.md#great_tables.GT.text_replace),
[`text_case_match()`](GT.text_case_match.md#great_tables.GT.text_case_match), and
[`text_case_when()`](GT.text_case_when.md#great_tables.GT.text_case_when) cover common kinds of transformations
without needing a function of our own. To replace values based on the data rather than the
text, use [`sub_values()`](GT.sub_values.md#great_tables.GT.sub_values), and to format values with a function,
use [`fmt()`](GT.fmt.md#great_tables.GT.fmt). The [*Custom Text
Transformations*](../user-guide/text-transforms.md#custom-text-transformations) section of the
**User Guide** has more examples.

## Parameters

::: {.definition-list}

* `locations: Loc | list[Loc]`
  - The cell or set of cells to be associated with the text transformation. Supported
    locations are [loc.body()](loc.body.md#great_tables.loc.body), [loc.stub()](loc.stub.md#great_tables.loc.stub), [loc.row\_groups()](loc.row_groups.md#great_tables.loc.row_groups), and [loc.column\_labels()](loc.column_labels.md#great_tables.loc.column_labels),
    or a list of them.
* `fn: Callable[[str], str]`
  - A function that takes a cell's text as a string and returns the transformed text as a
    string.

:::

## Returns

::: {.definition-list}

* `GT`
  - The GT object is returned. This is the same object that the method is called on so that we
    can facilitate method chaining.

:::

## Text That The Transformation Receives

The function receives the text that will be placed in the table's output, so it has already
been escaped for that output. In HTML output, a body cell holding `"AT&T"` arrives as
`"AT&amp;T"` and one holding `"a<b"` arrives as `"a&lt;b"`; in LaTeX output, the same cells
arrive as `"AT\&T"` and `"a\textless{}b"`. Row labels and row group labels are escaped in
the same way. The text returned by the function is placed in the output as it is, without being
escaped, so a body cell can be given HTML like `"<em>text</em>"` (and any `&`, `<`, or `>`
characters that should show as text need to be escaped by the function).

Column labels are handled differently: the function receives the label text before it is
escaped, and the text it returns is escaped afterward, so HTML returned for a column label
shows as text. Labels made with [`md()`](md.md#great_tables.md) or [`html()`](html.md#great_tables.md),
or that use units notation, are left as they are. Other locations, such as the header, the
footer, and the spanner labels, aren't supported yet, and a transformation that targets them has
no effect.

## Examples

Let's use the [exibble](data.exibble.md#great_tables.data.exibble) dataset to demonstrate [text\_transform()](GT.text_transform.md#great_tables.GT.text_transform). We'll format the `num`
column and then apply a text transformation to wrap the values in parentheses.

```{.python .cell-code}
from great_tables import GT, loc, exibble

(
    GT(exibble[["num", "char"]].head(4))
    .fmt_number(columns="num", decimals=1)
    .text_transform(
        locations=loc.body(columns="num"),
        fn=lambda x: f"({x})",
    )
)
```

*\[Rich HTML output --- view on the documentation site\]*

Using [text\_transform()](GT.text_transform.md#great_tables.GT.text_transform) we can also convert specific cells to uppercase. Here we target only
the first two rows of the `char` column.

```{.python .cell-code}
from great_tables import GT, loc, exibble

(
    GT(exibble[["num", "char"]].head(4))
    .text_transform(
        locations=loc.body(columns="char", rows=[0, 1]),
        fn=lambda x: x.upper(),
    )
)
```

*\[Rich HTML output --- view on the documentation site\]*

Multiple locations can be targeted at once by passing a list. In this example, we add a
prefix to all cells in both the `num` and `char` columns.

```{.python .cell-code}
from great_tables import GT, loc, exibble

(
    GT(exibble[["num", "char"]].head(4))
    .fmt_number(columns="num", decimals=2)
    .text_transform(
        locations=[loc.body(columns="num"), loc.body(columns="char")],
        fn=lambda x: f"~ {x}",
    )
)
```

*\[Rich HTML output --- view on the documentation site\]*
