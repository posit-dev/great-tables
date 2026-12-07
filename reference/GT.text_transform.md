# GT.text_transform()

Apply a custom text transformation to cells at specified locations.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_tab_create_modify.py#L456-L577)

``` python
GT.text_transform(
    locations,
    fn,
)
```

Formatters turn data values into text, but sometimes the finished text needs one more change: wrapping it in parentheses, changing its case, adding a marker, or rewriting it entirely. The [`text_transform()`](../reference/GT.text_transform.md#great_tables.GT.text_transform) method applies a function of our own to the text of the targeted cells, after all formatting has been done. With `fn=lambda x: f"({x})"` on a column formatted by [`fmt_number()`](../reference/GT.fmt_number.md#great_tables.GT.fmt_number), a cell showing `"1,234.50"` becomes `"(1,234.50)"`.

The function is called once for each targeted cell with the cell's text as a string, and it must return a string. That text is the output of any formatter or substitution applied to the cell (like `"$1,234.50"` from [`fmt_currency()`](../reference/GT.fmt_currency.md#great_tables.GT.fmt_currency)), not the data value, so a number arrives as text and has to be converted with `float()` (or similar) before doing arithmetic with it. Cells that hold missing values are skipped, unless a [`sub_missing()`](../reference/GT.sub_missing.md#great_tables.GT.sub_missing) substitution has given them text.

The `locations=` argument targets body cells with [`loc.body()`](../reference/loc.body.md#great_tables.loc.body), and it can also target the row labels with [`loc.stub()`](../reference/loc.stub.md#great_tables.loc.stub), the row group labels with [`loc.row_groups()`](../reference/loc.row_groups.md#great_tables.loc.row_groups), and the column labels with [`loc.column_labels()`](../reference/loc.column_labels.md#great_tables.loc.column_labels). A list of locations applies the same function to each of them. The transformations are applied when the table is rendered, in the order that they were called, so a second [text_transform()](../reference/GT.text_transform.md#great_tables.GT.text_transform) call receives the text returned by the first.

The related methods [`text_replace()`](../reference/GT.text_replace.md#great_tables.GT.text_replace), [`text_case_match()`](../reference/GT.text_case_match.md#great_tables.GT.text_case_match), and [`text_case_when()`](../reference/GT.text_case_when.md#great_tables.GT.text_case_when) cover common kinds of transformations without needing a function of our own. To replace values based on the data rather than the text, use [`sub_values()`](../reference/GT.sub_values.md#great_tables.GT.sub_values), and to format values with a function, use [`fmt()`](../reference/GT.fmt.md#great_tables.GT.fmt). The [*Custom Text Transformations*](../user-guide/text-transforms.md#custom-text-transformations) section of the **User Guide** has more examples.

## Parameters

`locations: Loc | list[Loc]`  
The cell or set of cells to be associated with the text transformation. Supported locations are [loc.body()](../reference/loc.body.md#great_tables.loc.body), [loc.stub()](../reference/loc.stub.md#great_tables.loc.stub), [loc.row_groups()](../reference/loc.row_groups.md#great_tables.loc.row_groups), and [loc.column_labels()](../reference/loc.column_labels.md#great_tables.loc.column_labels), or a list of them.

`fn: Callable[[str], str]`  
A function that takes a cell's text as a string and returns the transformed text as a string.

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Text That The Transformation Receives

The function receives the text that will be placed in the table's output, so it has already been escaped for that output. In HTML output, a body cell holding `"AT&T"` arrives as `"AT&amp;T"` and one holding `"a<b"` arrives as `"a&lt;b"`; in LaTeX output, the same cells arrive as `"AT\&T"` and `"a\textless{}b"`. Row labels and row group labels are escaped in the same way. The text returned by the function is placed in the output as it is, without being escaped, so a body cell can be given HTML like `"<em>text</em>"` (and any `&`, `<`, or `>` characters that should show as text need to be escaped by the function).

Column labels are handled differently: the function receives the label text before it is escaped, and the text it returns is escaped afterward, so HTML returned for a column label shows as text. Other locations, such as the header, the footer, and the spanner labels, aren't supported yet, and a transformation that targets them has no effect.

## Examples

Let's use the [exibble](../reference/data.exibble.md#great_tables.data.exibble) dataset to demonstrate [text_transform()](../reference/GT.text_transform.md#great_tables.GT.text_transform). We'll format the `num` column and then apply a text transformation to wrap the values in parentheses.

``` python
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

| num     | char    |
|---------|---------|
| (0.1)   | apricot |
| (2.2)   | banana  |
| (33.3)  | coconut |
| (444.4) | durian  |

Using [text_transform()](../reference/GT.text_transform.md#great_tables.GT.text_transform) we can also convert specific cells to uppercase. Here we target only the first two rows of the `char` column.

``` python
from great_tables import GT, loc, exibble

(
    GT(exibble[["num", "char"]].head(4))
    .text_transform(
        locations=loc.body(columns="char", rows=[0, 1]),
        fn=lambda x: x.upper(),
    )
)
```

| num    | char    |
|--------|---------|
| 0.1111 | APRICOT |
| 2.222  | BANANA  |
| 33.33  | coconut |
| 444.4  | durian  |

Multiple locations can be targeted at once by passing a list. In this example, we add a prefix to all cells in both the `num` and `char` columns.

``` python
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

| num      | char      |
|----------|-----------|
| ~ 0.11   | ~ apricot |
| ~ 2.22   | ~ banana  |
| ~ 33.33  | ~ coconut |
| ~ 444.40 | ~ durian  |
