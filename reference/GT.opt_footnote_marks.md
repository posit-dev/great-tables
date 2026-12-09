# GT.opt\_footnote\_marks()

Option to modify the set of footnote marks.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_options.py#L800-L874)

```python
GT.opt_footnote_marks(marks="numbers")
```

Footnote marks are numbers by default, which suits most tables. But numbers can be mistaken
for exponents or part of a value in a table full of figures, and some publications call for
letters or the traditional symbols. The [opt\_footnote\_marks()](GT.opt_footnote_marks.md#great_tables.GT.opt_footnote_marks) method chooses the set of marks
used for the footnotes added with [`tab_footnote()`](GT.tab_footnote.md#great_tables.GT.tab_footnote).

The `marks=` argument takes a keyword or a list of marks. The keywords are `"numbers"` (the
default: `1`, `2`, `3`, ...), `"letters"` (`a` to `z`), `"LETTERS"` (`A` to `Z`), `"standard"`
(`*`, `†`, `‡` and `§`) and `"extended"` (the standard four with `‖` and `¶`). A list, like
`["α", "β", "γ"]`, gives marks of your own, used in order. When a table has more footnotes than
a set has marks, the marks repeat, doubled and then tripled: the 27th letter mark is `aa`, and
the fifth standard mark is `**`. Numbers never run out.

This method is a shortcut for `tab_options(footnotes_marks=)`. The look of the marks (such as
superscript, bold, or parentheses around them) is set with
[`opt_footnote_spec()`](GT.opt_footnote_spec.md#great_tables.GT.opt_footnote_spec), and the order of the notes in the
footer with [`opt_footnote_order()`](GT.opt_footnote_order.md#great_tables.GT.opt_footnote_order). The User Guide has
more on this in [Choosing the Footnote
Marks](../user-guide/footnotes.md#choosing-the-footnote-marks).

## Parameters

::: {.definition-list}

* `marks: str | list[str] = "numbers"`
  - Either a list of strings that will represent the series of marks or a keyword string
    that represents a preset sequence of marks. The valid keywords are: `"numbers"` (for
    numeric marks), `"letters"` and `"LETTERS"` (for lowercase and uppercase alphabetic
    marks), `"standard"` (for a traditional set of four symbol marks), and `"extended"`
    (which adds two more symbols to the standard set).

:::

## Returns

::: {.definition-list}

* `GT`
  - The GT object is returned. This is the same object that the method is called on so that we
    can facilitate method chaining.

:::

## Examples

Let's make a table with three footnotes, which are marked with numbers by default.

```{.python .cell-code}
from great_tables import GT, exibble, loc

gt_tbl = (
    GT(exibble[["num", "char", "currency"]].head(4))
    .tab_footnote("A number.", locations=loc.body(columns="num", rows=[0]))
    .tab_footnote("A fruit.", locations=loc.body(columns="char", rows=[1]))
    .tab_footnote("Money.", locations=loc.column_labels(columns="currency"))
)

gt_tbl
```

*\[Rich HTML output --- view on the documentation site\]*

With the `"standard"` keyword, the marks are symbols instead.

```{.python .cell-code}
gt_tbl.opt_footnote_marks(marks="standard")
```

*\[Rich HTML output --- view on the documentation site\]*

A list of strings gives marks of our own (here, Greek letters), used in order.

```{.python .cell-code}
gt_tbl.opt_footnote_marks(marks=["α", "β", "γ"])
```

*\[Rich HTML output --- view on the documentation site\]*
