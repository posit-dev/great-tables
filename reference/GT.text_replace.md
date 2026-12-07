# GT.text_replace()

Perform targeted text replacement with a regex pattern.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_tab_create_modify.py#L580-L680)

``` python
GT.text_replace(
    pattern,
    replacement,
    locations=None,
)
```

Small, regular changes to the text of a table (swapping a separator, trimming a prefix, or marking up part of a label) are often easiest to express as a regular expression. The [`text_replace()`](../reference/GT.text_replace.md#great_tables.GT.text_replace) method replaces every part of the targeted cells' text that matches `pattern=` with `replacement=`, after all formatting has been done. With `pattern=r"_0*"` and `replacement="-"`, the cells `"NY_001"` and `"CA_042"` become `"NY-1"` and `"CA-42"`.

The replacement is made with Python's `re.sub()`, so the pattern uses the syntax of the `re` module and the replacement can refer to the pattern's capture groups (`r"\1"` for the first group, or `r"\g<name>"` for a named group). Because of that, a backslash that should appear in the replacement text needs to be doubled. Cells where the pattern doesn't match are left as they are. Without `locations=`, the replacement is made in all body cells, including those of numeric columns, and the stub, row group labels, and column labels can also be targeted.

This method is a shortcut for [`text_transform()`](../reference/GT.text_transform.md#great_tables.GT.text_transform) with a function that calls `re.sub()`, so it works on the same text and follows the same rules. To replace whole cells by matching their text, use [`text_case_match()`](../reference/GT.text_case_match.md#great_tables.GT.text_case_match), and to replace values by matching the data rather than the text, use [`sub_values()`](../reference/GT.sub_values.md#great_tables.GT.sub_values). The [*Text Replacement with Regex*](../user-guide/text-transforms.md#text-replacement-with-regex) section of the **User Guide** has more examples.

## Parameters

`pattern: str`  
A regular expression pattern used to find text fragments in the targeted cells.

`replacement: str`  
The replacement text for any matched text fragments. Backreferences (e.g., `"\\1"`) can be used to refer to capture groups in the pattern.

`locations: Loc | list[Loc] | None = None`  
The cell or set of cells to be associated with the text replacement. Supported locations are [loc.body()](../reference/loc.body.md#great_tables.loc.body), [loc.stub()](../reference/loc.stub.md#great_tables.loc.stub), [loc.row_groups()](../reference/loc.row_groups.md#great_tables.loc.row_groups), and [loc.column_labels()](../reference/loc.column_labels.md#great_tables.loc.column_labels), or a list of them. If `None`, defaults to [loc.body()](../reference/loc.body.md#great_tables.loc.body).

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Text That The Replacement Works On

The pattern is matched against the text that will be placed in the table's output, which is the output of any formatter or substitution, already escaped for that output. In HTML output, a body cell holding `"AT&T"` arrives as `"AT&amp;T"`, so a pattern like `r"amp"` matches part of the entity (and replacing it would break the entity). The replaced text is placed in the output without being escaped (except for column labels, which are escaped afterward), so HTML tags in the replacement show as markup in body cells. Cells that hold missing values are skipped, unless a [`sub_missing()`](../reference/GT.sub_missing.md#great_tables.GT.sub_missing) substitution has given them text. See [`text_transform()`](../reference/GT.text_transform.md#great_tables.GT.text_transform) for more on how each location is handled.

## Examples

Use [text_replace()](../reference/GT.text_replace.md#great_tables.GT.text_replace) to add HTML emphasis tags around text in parentheses.

``` python
import pandas as pd
from great_tables import GT, loc

df = pd.DataFrame({"item": ["Column A (details)", "Column B (info)"], "value": [1, 2]})

(
    GT(df)
    .text_replace(
        pattern=r"\((.+?)\)",
        replacement=r"(<em>\1</em>)",
        locations=loc.body(columns="item"),
    )
)
```

| item                 | value |
|----------------------|-------|
| Column A (*details*) | 1     |
| Column B (*info*)    | 2     |

Replace underscores with spaces in the stub (row labels).

``` python
from great_tables import GT, loc, exibble

(
    GT(exibble[["num", "char", "row"]].head(4), rowname_col="row")
    .text_replace(pattern="_", replacement=" ", locations=loc.stub())
)
```

|       | num    | char    |
|-------|--------|---------|
| row 1 | 0.1111 | apricot |
| row 2 | 2.222  | banana  |
| row 3 | 33.33  | coconut |
| row 4 | 444.4  | durian  |
