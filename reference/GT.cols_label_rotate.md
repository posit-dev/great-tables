# GT.cols\_label\_rotate()

Rotate the column label for one or more columns.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_boxhead.py#L583-L744)

```python
GT.cols_label_rotate(
    columns=None,
    dir="sideways-lr",
    align=None,
    padding=8,
)
```

A table with many narrow columns (like a grid of yes/no answers, or counts by year) often has
labels much wider than the values below them, so the labels set the widths of the columns.
The [`cols_label_rotate()`](GT.cols_label_rotate.md#great_tables.GT.cols_label_rotate) method turns the text of the
column labels so that it runs vertically, and the columns can then be as narrow as their
values. Without `columns=`, every column label is rotated.

The `dir=` argument sets the direction of the text: with the default `"sideways-lr"`, it reads
from bottom to top, and with `"sideways-rl"` or `"vertical-lr"`, from top to bottom (the two
differ only for CJK characters, which `"vertical-lr"` keeps upright; see the note below). A
rotated label is kept on one line and centered across its column, so a long label makes the
column labels row taller. The `align=` argument places a shorter label along that height:
`"left"` puts it where its text starts (the bottom for `"sideways-lr"`, the top otherwise),
`"right"` where it ends, and `"center"` in the middle, and by default the label sits at the
bottom. The `padding=` argument sets the padding above and below the labels, in pixels.

The rotation is done with CSS, so it applies to HTML output only: LaTeX output shows the
labels unrotated. Line breaks in a label made with [`html()`](html.md#great_tables.md) aren't
supported, since Safari shows only the first line. To relabel the columns first, use
[`cols_label()`](GT.cols_label.md#great_tables.GT.cols_label), and to set the columns\' widths, use
[`cols_width()`](GT.cols_width.md#great_tables.GT.cols_width). The [*Rotating Column
Labels*](../user-guide/column-labels.md#rotating-column-labels) section of the
**User Guide** has more examples.

## Parameters

::: {.definition-list}

* `columns: SelectExpr = None`
  - The columns to target. Can either be a single column name or a series of column names
    provided in a list. If `None`, the labels of all columns are rotated.
* `dir: Literal["sideways-lr", "sideways-rl", "vertical-lr"] = "sideways-lr"`
  - A string that gives the direction of the text. Options: `"sideways-lr"`, `"sideways-rl"`,
    `"vertical-lr"`. See note for information on text layout.
* `align: Literal["left", "center", "right"] | None = None`
  - The alignment to apply along the height of the column labels row. Must be one of `"left"`,
    `"center"`, `"right"`, or `None`. `"left"` places the label where its text starts (the
    bottom for `"sideways-lr"`, the top otherwise), `"right"` where it ends, and `"center"` in
    the middle. With `None`, the label is placed at the bottom.
* `padding: int = 8`
  - The vertical padding to apply to the column labels, in pixels. By default, this is `8`.

:::

## Returns

::: {.definition-list}

* `GT`
  - The GT object is returned. This is the same object that the method is called on so that we
    can facilitate method chaining.

:::

## Notes

The `dir` parameter uses the following keywords to alter the direction of the column label text.

##### `"sideways-lr"`

For ltr scripts, content flows vertically from bottom to top. For rtl scripts, content flows
vertically from top to bottom. Characters are set sideways toward the left.

##### `"sideways-rl"`

For ltr scripts, content flows vertically from top to bottom. For rtl scripts, content flows
vertically from bottom to top. Characters are set sideways toward the right.

##### `"vertical-lr"`

Like `"sideways-rl"`, but CJK characters are kept upright rather than set sideways.

## Examples

The example below rotates column labels such that the text is set to the left.

```{.python .cell-code}
from great_tables import GT, style, loc, exibble

exibble_sm = exibble[["num", "fctr", "row", "group"]]

(
    GT(exibble_sm, rowname_col="row", groupname_col="group")
    .cols_label_rotate(columns=["num", "fctr"])
)
```

*\[Rich HTML output --- view on the documentation site\]*

All three `dir` values can be compared side by side by assigning each direction to a different
column and renaming the labels to the direction names.

```{.python .cell-code}
(
    GT(exibble[["num", "char", "fctr"]])
    .cols_label(num="sideways-lr", char="sideways-rl", fctr="vertical-lr")
    .cols_label_rotate(columns="num", dir="sideways-lr")
    .cols_label_rotate(columns="char", dir="sideways-rl")
    .cols_label_rotate(columns="fctr", dir="vertical-lr")
)
```

*\[Rich HTML output --- view on the documentation site\]*

`"sideways-rl"` and `"vertical-lr"` look the same with Latin text. They differ with CJK
characters, which `"vertical-lr"` keeps upright.

Other styles you provide won't override the column label rotation directives. Here we set the
text to the right with `dir="vertical-lr"` and make the `fctr` label bold.

```{.python .cell-code}
(
    GT(exibble_sm, rowname_col="row", groupname_col="group")
    .cols_label_rotate(columns=["num", "fctr"], dir="vertical-lr")
    .tab_style(style=style.text(weight="bold"), locations=loc.column_labels(["fctr"]))
)
```

*\[Rich HTML output --- view on the documentation site\]*

A long label makes the column labels row taller, since a rotated label isn't wrapped. The
`align=` argument places a shorter label along that height. Here `"center"` puts the `num`
label in the middle.

```{.python .cell-code}
(
    GT(exibble_sm, rowname_col="row", groupname_col="group")
    .cols_label({"fctr": "A longer description of the values"})
    .cols_label_rotate(columns="fctr")
    .cols_label_rotate(columns="num", align="center")
)
```

*\[Rich HTML output --- view on the documentation site\]*
