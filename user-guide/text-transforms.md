# Text Transforms

Sometimes the final step in preparing a table involves modifying the text content of cells after all
formatting has been applied. The `text_*()` methods operate on the already-rendered text in cells,
giving you a post-processing layer for tasks like replacing abbreviations, applying conditional
labels, or inserting custom HTML. These methods complement the `fmt_*()` methods, which work on raw
data values.

To clarify the distinction: `fmt_*()` methods work on raw data values *before* they become text.
Text transforms work on the *already-rendered text* after formatting. This means you can use
[fmt\_number()](../reference/GT.fmt_number.md#great_tables.GT.fmt_number) to get consistent decimal places, and then use [text\_transform()](../reference/GT.text_transform.md#great_tables.GT.text_transform) to wrap
the result in custom HTML or append a unit label. The two layers complement each other, where
formatting handles the numeric conversion, and text transforms handle the final presentation
touches.

A cell gets its text in a fixed order, whatever order the methods are called in: its value is
formatted (with `fmt_*()`), then substituted (`sub_*()`), merged with other columns
(`cols_merge*()`), and transformed (`text_*()`). Text transforms come last, so they see the text
that the others have made:

![](d2-e89045bf9d79-light.svg){.light-mode-only .img-fluid fig-alt="D2 diagram"}

![](d2-e89045bf9d79-dark.svg){.dark-mode-only .img-fluid fig-alt="D2 diagram"}

# Setting Up the Example Data

```{.python .cell-code}
import polars as pl
from great_tables import GT, loc

status_df = pl.DataFrame({
    "task": ["Data collection", "Analysis", "Report writing", "Peer review"],
    "status": ["DONE", "IN_PROGRESS", "NOT_STARTED", "DONE"],
    "priority": ["high", "high", "medium", "low"],
    "progress": [100, 65, 0, 100],
})

gt_tbl = GT(status_df, rowname_col="task")
gt_tbl
```

*\[Rich HTML output --- view on the documentation site\]*

This produces a basic table with coded status values and numeric progress, which we will transform
using the text methods below.

# Custom Text Transformations

The [text\_transform()](../reference/GT.text_transform.md#great_tables.GT.text_transform) method is the most flexible of the text methods. It takes a location
specifier and a function that receives a cell's text content as a string and returns the transformed
string. The transformation runs after all `fmt_*()` methods have been applied.

```{.python .cell-code}
(
    gt_tbl
    .text_transform(
        locations=loc.body(columns="status"),
        fn=lambda text: text.replace("_", " ").title()
    )
)
```

*\[Rich HTML output --- view on the documentation site\]*

The underscores in status values are replaced with spaces and the text is converted to title case.
This is useful when your data contains coded values that need to be made more readable.

You can also return HTML from the transform function to add visual elements to cells.

```{.python .cell-code}
def add_progress_indicator(text):
    value = int(text)
    color = "green" if value == 100 else "orange" if value > 0 else "gray"
    bar = f'<div style="background:{color};width:{value}%;height:8px;border-radius:4px;"></div>'
    return f'{text}%<br>{bar}'

(
    gt_tbl
    .text_transform(
        locations=loc.body(columns="progress"),
        fn=add_progress_indicator
    )
)
```

*\[Rich HTML output --- view on the documentation site\]*

Each progress cell now displays both the numeric percentage and a colored bar beneath it. Returning
raw HTML from the function lets you embed rich visual elements directly in table cells.

# Text Replacement with Regex

The [text\_replace()](../reference/GT.text_replace.md#great_tables.GT.text_replace) method performs regex-based find-and-replace on cell content. It is a
simpler alternative to [text\_transform()](../reference/GT.text_transform.md#great_tables.GT.text_transform) when you just need pattern matching.

```{.python .cell-code}
(
    gt_tbl
    .text_replace(
        pattern=r"_",
        replacement=" ",
        locations=loc.body(columns="status")
    )
)
```

*\[Rich HTML output --- view on the documentation site\]*

All underscores in the `status` column are replaced with spaces. The `pattern=` argument accepts
full Python regex syntax, so you can use capture groups and backreferences in the `replacement=`
string.

```{.python .cell-code}
(
    gt_tbl
    .text_replace(
        pattern=r"(\w+)_(\w+)",
        replacement=r"\1 \2",
        locations=loc.body(columns="status")
    )
)
```

*\[Rich HTML output --- view on the documentation site\]*

The regex captures the two words separated by an underscore and reconstructs them with a space in
between. This technique is especially handy when your data has structured codes with consistent
delimiters.

# Case Matching

The [text\_case\_match()](../reference/GT.text_case_match.md#great_tables.GT.text_case_match) method provides a switch-like mechanism for replacing cell text. You
supply tuples of `(old_text, new_text)` and the method matches cell content against each case in
order.

```{.python .cell-code}
(
    gt_tbl
    .text_case_match(
        ("DONE", "Complete ✓"),
        ("IN_PROGRESS", "In Progress"),
        ("NOT_STARTED", "Not Started"),
        locations=loc.body(columns="status")
    )
)
```

*\[Rich HTML output --- view on the documentation site\]*

Each status code is mapped to a more readable label. By default, [text\_case\_match()](../reference/GT.text_case_match.md#great_tables.GT.text_case_match) compares the
entire cell text (i.e., `replace="all"`). You can set `replace="partial"` to match substrings
instead.

When you have a known, finite set of values to map (like status codes, country abbreviations, or
category labels) [text\_case\_match()](../reference/GT.text_case_match.md#great_tables.GT.text_case_match) is more readable and self-documenting than a [text\_transform()](../reference/GT.text_transform.md#great_tables.GT.text_transform)
call with a lambda containing if/elif chains. The mapping is declared as data rather than buried in
control flow. Reserve [text\_transform()](../reference/GT.text_transform.md#great_tables.GT.text_transform) for open-ended transformations where the logic can't be
expressed as a simple lookup table.

## Matching Multiple Values to One Replacement

The first element of each case tuple can be a list of strings, allowing you to map multiple values
to the same replacement.

```{.python .cell-code}
(
    gt_tbl
    .text_case_match(
        (["DONE", "IN_PROGRESS"], "Active"),
        ("NOT_STARTED", "Pending"),
        locations=loc.body(columns="status")
    )
)
```

*\[Rich HTML output --- view on the documentation site\]*

Both `"DONE"` and `"IN_PROGRESS"` map to `"Active"`, reducing several statuses down to fewer
categories. This is convenient when you want to simplify grouped labels for presentation.

## Providing a Default

If some cell values do not match any case, they remain unchanged by default. You can set a fallback
value with the `default=` argument.

```{.python .cell-code}
(
    gt_tbl
    .text_case_match(
        ("DONE", "Complete"),
        default="Other",
        locations=loc.body(columns="status")
    )
)
```

*\[Rich HTML output --- view on the documentation site\]*

Cells containing `"IN_PROGRESS"` and `"NOT_STARTED"` both become `"Other"` since they did not match
the single case provided.

# Conditional Text Replacement

The [text\_case\_when()](../reference/GT.text_case_when.md#great_tables.GT.text_case_when) method gives you predicate-based replacement logic. Each case is a tuple
of `(predicate_function, replacement_text)`, where the predicate receives the cell text as a string
and returns `True` or `False`. The first matching predicate determines the replacement.

```{.python .cell-code}
(
    gt_tbl
    .text_case_when(
        (lambda x: x == "100", "Complete"),
        (lambda x: int(x) > 0, "In Progress"),
        (lambda x: x == "0", "Not Started"),
        locations=loc.body(columns="progress")
    )
)
```

*\[Rich HTML output --- view on the documentation site\]*

This approach is particularly powerful when your replacement logic depends on the value itself (such
as numeric thresholds) rather than exact string matching.

The key difference from [text\_case\_match()](../reference/GT.text_case_match.md#great_tables.GT.text_case_match) is that [text\_case\_when()](../reference/GT.text_case_when.md#great_tables.GT.text_case_when) is predicate-based: each case
is a function that can express numeric thresholds, string containment tests, length checks, or any
other boolean logic. Use it when your replacement logic goes beyond exact string matching. If you
find yourself writing predicates that are just `lambda x: x == "some_value"`, that's a sign you
should use [text\_case\_match()](../reference/GT.text_case_match.md#great_tables.GT.text_case_match) instead.

# Targeting Different Locations

All text methods support the `locations=` argument, which defaults to [loc.body()](../reference/loc.body.md#great_tables.loc.body) when not
specified. You can target other parts of the table as well.

## Transforming Row Group Labels

```{.python .cell-code}
df_grouped = pl.DataFrame({
    "name": ["Alice", "Bob", "Charlie", "Diana"],
    "team": ["team_alpha", "team_alpha", "team_beta", "team_beta"],
    "score": [92, 87, 95, 78],
})

(
    GT(df_grouped, rowname_col="name", groupname_col="team")
    .text_replace(
        pattern=r"team_(\w+)",
        replacement=r"Team \1",
        locations=loc.row_groups()
    )
)
```

*\[Rich HTML output --- view on the documentation site\]*

The row group labels are transformed from `"team_alpha"` and `"team_beta"` to `"Team alpha"` and
`"Team beta"`. This keeps the source data unchanged while presenting a polished label in the table.

## Transforming Column Labels

```{.python .cell-code}
(
    gt_tbl
    .text_transform(
        locations=loc.column_labels(columns="progress"),
        fn=lambda text: text.upper()
    )
)
```

*\[Rich HTML output --- view on the documentation site\]*

The `"progress"` column label is converted to uppercase. You can target any combination of column
labels using the `columns=` argument within [loc.column\_labels()](../reference/loc.column_labels.md#great_tables.loc.column_labels).

# Combining Text Methods

You can chain multiple text methods together. They are applied in the order specified, so when two
of them target the same cells, the later one operates on the result of the earlier one. Here, the
`status` labels produced by [text\_case\_match()](../reference/GT.text_case_match.md#great_tables.GT.text_case_match) are then bolded by [text\_transform()](../reference/GT.text_transform.md#great_tables.GT.text_transform)
whenever they read `"Complete"`.

```{.python .cell-code}
(
    gt_tbl
    .text_case_match(
        ("DONE", "Complete"),
        ("IN_PROGRESS", "In Progress"),
        ("NOT_STARTED", "Not Started"),
        locations=loc.body(columns="status")
    )
    .text_transform(
        locations=loc.body(columns="status"),
        fn=lambda text: f"<strong>{text}</strong>" if text == "Complete" else text
    )
    .text_case_match(
        ("high", "High ●"),
        ("medium", "Medium ●"),
        ("low", "Low ●"),
        locations=loc.body(columns="priority")
    )
)
```

*\[Rich HTML output --- view on the documentation site\]*

The text transformation methods provide a final layer of control over how your table content
appears. Whether you need simple find-and-replace, switch-like mappings, or complex conditional
logic, these methods let you shape the text to match your exact presentation needs. The next page,
[Styling the Table Body](styling-the-table-body.md), turns to how cells look, with fills,
borders, and text styles.
