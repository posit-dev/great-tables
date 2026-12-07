# GT.text_case_when()

Perform text replacements using a case-when approach.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_tab_create_modify.py#L821-L936)

``` python
GT.text_case_when(
    *cases,
    default=None,
    locations=None,
)
```

Some replacements depend on a condition rather than on fixed text, as when scores should be shown as letter grades or long entries should be replaced by a note. The [`text_case_when()`](../reference/GT.text_case_when.md#great_tables.GT.text_case_when) method replaces the text of the targeted cells using a series of `(predicate, new_text)` cases, after all formatting has been done. Each predicate is a function that takes the cell's text and returns `True` or `False`, and the first case whose predicate returns `True` gives the new text, much like a chain of `if`/`elif` statements. With the cases `(lambda x: int(x) >= 90, "A")` and `(lambda x: int(x) >= 80, "B")` and `default="C"`, the cells `"95"`, `"88"`, and `"61"` become `"A"`, `"B"`, and `"C"`.

A `default=` replaces every targeted cell for which no predicate returns `True`, and without it those cells are left as they are. Because the predicates receive text, a number has to be converted (with `int()`, `float()`, or similar) before it's compared, and the text is the formatted output: a value formatted as `"1,250"` or `"$12.50"` needs the separators or symbols removed first. An error raised by a predicate isn't caught, so it stops the table from rendering (as when `int()` is given a cell of text). Without `locations=`, the cases are applied to all body cells, including those of other columns, so it's usually best to target the columns of interest, as in `locations=loc.body(columns="score")`.

This method is a shortcut for [`text_transform()`](../reference/GT.text_transform.md#great_tables.GT.text_transform), so it works on the same text and follows the same rules. To match fixed strings, use [`text_case_match()`](../reference/GT.text_case_match.md#great_tables.GT.text_case_match), and to replace values based on the data rather than the text (with a function that receives the data values), use [`sub_values()`](../reference/GT.sub_values.md#great_tables.GT.sub_values). The [*Conditional Text Replacement*](../user-guide/text-transforms.md#conditional-text-replacement) section of the **User Guide** has more examples.

## Parameters

`*cases: tuple[Callable[[str], bool], str]`  
One or more tuples of the form `(predicate_fn, new_text)` where `predicate_fn` is a callable that accepts a string and returns a boolean, and `new_text` is the replacement string to use when the predicate is `True`.

`default: str | None = None`  
The replacement text to use when no predicate matches. If `None` (the default), unmatched cells are left unchanged.

`locations: Loc | list[Loc] | None = None`  
The cell or set of cells to be associated with the text replacement. Supported locations are [loc.body()](../reference/loc.body.md#great_tables.loc.body), [loc.stub()](../reference/loc.stub.md#great_tables.loc.stub), [loc.row_groups()](../reference/loc.row_groups.md#great_tables.loc.row_groups), and [loc.column_labels()](../reference/loc.column_labels.md#great_tables.loc.column_labels), or a list of them. If `None`, defaults to [loc.body()](../reference/loc.body.md#great_tables.loc.body).

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Text That The Predicates Receive

The predicates receive the text that will be placed in the table's output, which is the output of any formatter or substitution, already escaped for that output. In HTML output, a body cell holding `"AT&T"` arrives as `"AT&amp;T"`, so a predicate like `lambda x: x == "AT&T"` returns `False` for it. The new text is placed in the output without being escaped (except for column labels, which are escaped afterward), so HTML tags in it show as markup in body cells. Cells that hold missing values are skipped, unless a [`sub_missing()`](../reference/GT.sub_missing.md#great_tables.GT.sub_missing) substitution has given them text.

## Examples

Conditionally replace cell values based on their content.

``` python
import pandas as pd
from great_tables import GT, loc

df = pd.DataFrame({"score": [95, 72, 88, 61, 100]})

(
    GT(df)
    .fmt_number(columns="score", decimals=0)
    .text_case_when(
        (lambda x: int(x) >= 90, "A"),
        (lambda x: int(x) >= 80, "B"),
        (lambda x: int(x) >= 70, "C"),
        default="F",
        locations=loc.body(columns="score"),
    )
)
```

| score |
|-------|
| A     |
| C     |
| B     |
| F     |
| A     |

Use string methods in predicates to match patterns.

``` python
from great_tables import GT, loc, exibble

(
    GT(exibble[["num", "char"]].head(4))
    .text_case_when(
        (lambda x: x.startswith("a"), "Starts with A"),
        (lambda x: len(x) > 6, "Long text"),
        default="other",
        locations=loc.body(columns="char"),
    )
)
```

| num    | char          |
|--------|---------------|
| 0.1111 | Starts with A |
| 2.222  | other         |
| 33.33  | Long text     |
| 444.4  | other         |
