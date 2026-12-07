# GT.text_case_match()

Perform text replacements with a switch-like approach.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_tab_create_modify.py#L683-L818)

``` python
GT.text_case_match(
    *cases,
    default=None,
    replace="all",
    locations=None,
)
```

Codes and abbreviations in data often read better as words in a table, as when `"y"` and `"n"` should be shown as `"Yes"` and `"No"`. The [`text_case_match()`](../reference/GT.text_case_match.md#great_tables.GT.text_case_match) method replaces the text of the targeted cells by looking it up in a series of `(old_text, new_text)` cases, after all formatting has been done. With the cases `("y", "Yes")` and `("n", "No")` and `default="Unknown"`, the cells `"y"`, `"n"`, and `"?"` become `"Yes"`, `"No"`, and `"Unknown"`.

The first element of each case is the text to match, either a single string or a list of strings that all get the same replacement (as in `(["no", "nope"], "No")`). With the default `replace="all"`, a cell is replaced only when its whole text is equal to one of those strings, and the first matching case is used. With `replace="partial"`, every occurrence of each string within the text is replaced, with the cases applied one after another (so a later case also sees the replacements made by the earlier ones). Matching is exact and case-sensitive, with no regular expressions. A `default=` replaces every targeted cell that isn't matched by any case (with `replace="partial"`, every cell whose text wasn't changed), and without it those cells are left as they are.

Without `locations=`, the cases are matched against all body cells, including those of numeric columns, so a `default=` would also replace every number in the table. It's usually best to target the columns that hold the codes, as in `locations=loc.body(columns="status")`. This method is a shortcut for [`text_transform()`](../reference/GT.text_transform.md#great_tables.GT.text_transform), so it works on the same text and follows the same rules. To match text with conditions rather than fixed strings, use [`text_case_when()`](../reference/GT.text_case_when.md#great_tables.GT.text_case_when), and to match with a regular expression, use [`text_replace()`](../reference/GT.text_replace.md#great_tables.GT.text_replace). The [*Case Matching*](../user-guide/text-transforms.md#case-matching) section of the **User Guide** has more examples.

## Parameters

`*cases: tuple[str | list[str], str]`  
One or more tuples of the form `(old_text, new_text)` where `old_text` is a string or list of strings to match, and `new_text` is the replacement string.

`default: str | None = None`  
The replacement text to use when cell values aren't matched by any of the supplied cases. If `None` (the default), unmatched cells are left unchanged.

`replace: Literal["all", "partial"] = "all"`  
The method for text replacement. Use `"all"` (the default) to match and replace the entire cell text, or `"partial"` to match and replace substrings within the cell text.

`locations: Loc | list[Loc] | None = None`  
The cell or set of cells to be associated with the text replacement. Supported locations are [loc.body()](../reference/loc.body.md#great_tables.loc.body), [loc.stub()](../reference/loc.stub.md#great_tables.loc.stub), [loc.row_groups()](../reference/loc.row_groups.md#great_tables.loc.row_groups), and [loc.column_labels()](../reference/loc.column_labels.md#great_tables.loc.column_labels), or a list of them. If `None`, defaults to [loc.body()](../reference/loc.body.md#great_tables.loc.body).

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Text That The Cases Are Matched Against

The cases are matched against the text that will be placed in the table's output, which is the output of any formatter or substitution, already escaped for that output. A number formatted by [`fmt_percent()`](../reference/GT.fmt_percent.md#great_tables.GT.fmt_percent) is matched as text like `"50%"`, and in HTML output a body cell holding `"AT&T"` arrives as `"AT&amp;T"`, so the case `("AT&T", "AT and T")` doesn't match it. For the same reason, `replace="partial"` can match part of an escaped entity (the case `("amp", "and")` turns `"AT&amp;T"` into the broken `"AT&and;T"`), so it's best to match strings that don't contain characters like `&`, `<`, or `>`. The new text is placed in the output without being escaped (except for column labels, which are escaped afterward). Cells that hold missing values are skipped, unless a [`sub_missing()`](../reference/GT.sub_missing.md#great_tables.GT.sub_missing) substitution has given them text.

## Examples

Replace specific cell values in the `char` column with different text.

``` python
from great_tables import GT, loc, exibble

(
    GT(exibble[["num", "char"]].head(4))
    .text_case_match(
        ("apricot", "APRICOT"),
        (["banana", "coconut"], "tropical fruit"),
        default="other",
        locations=loc.body(columns="char"),
    )
)
```

| num    | char           |
|--------|----------------|
| 0.1111 | APRICOT        |
| 2.222  | tropical fruit |
| 33.33  | tropical fruit |
| 444.4  | other          |

Use `replace="partial"` to perform substring replacements.

``` python
from great_tables import GT, loc, exibble

(
    GT(exibble[["num", "char"]].head(4))
    .text_case_match(
        ("an", "@"),
        replace="partial",
        locations=loc.body(columns="char"),
    )
)
```

| num    | char    |
|--------|---------|
| 0.1111 | apricot |
| 2.222  | b@@a    |
| 33.33  | coconut |
| 444.4  | duri@   |
