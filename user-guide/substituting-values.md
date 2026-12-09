# Substituting Values

Real-world data often contains missing values, zeros, or extreme numbers that can look awkward or
misleading when displayed directly in a table. The `sub_*()` family of methods lets you replace
these problematic values with more meaningful text, improving readability without altering your
underlying data.

It is worth noting that substitution is about communication, not data cleaning. The underlying
DataFrame is unchanged---what changes is how problematic values are *presented* to the reader. A
`None` displayed as "N/A" or an em dash is immediately understood as intentionally missing, whereas
a raw `None` can look like a bug or an incomplete pipeline. Similarly, replacing a zero with "none"
or capping an extreme value with "\>10B" tells the reader that you've accounted for these cases
deliberately.

# Setting Up the Example Data

For the examples on this page, we will use a small DataFrame with a mix of values that includes
missing data, zeros, and both very small and very large numbers.

```{.python .cell-code}
import polars as pl
from great_tables import GT

df = pl.DataFrame({
    "item": ["Widget A", "Widget B", "Widget C", "Widget D", "Widget E"],
    "count": [150, 0, 42, None, 3],
    "rate": [0.003, 0.0, 0.542, 0.871, None],
    "revenue": [4500.00, 0.00, 1e13, 75.50, None],
})

gt_tbl = GT(df, rowname_col="item")
gt_tbl
```

*\[Rich HTML output --- view on the documentation site\]*

Notice how the table displays `None` values and raw numbers in a way that may not be ideal for a
presentation table. The `sub_*()` methods let us address each of these cases.

# Substituting Missing Values

The [sub\_missing()](../reference/GT.sub_missing.md#great_tables.GT.sub_missing) method replaces missing values (`None`, or `NaN` in Pandas) with a text
string of your choice. By default, it inserts an em dash, but you can provide any replacement text
through the `missing_text=` argument.

```{.python .cell-code}
gt_tbl.sub_missing(missing_text="N/A")
```

*\[Rich HTML output --- view on the documentation site\]*

You can also target specific columns, leaving other columns to display their missing values as-is.

```{.python .cell-code}
gt_tbl.sub_missing(columns="count", missing_text="not reported")
```

*\[Rich HTML output --- view on the documentation site\]*

Only the `count` column has its missing value replaced with our custom text. The `rate` and
`revenue` columns still show their default missing representation.

# Substituting Zero Values

When zeros are not meaningful in context (for example, in a column that tracks incidents or errors),
you can use [sub\_zero()](../reference/GT.sub_zero.md#great_tables.GT.sub_zero) to replace them with explanatory text. The default replacement is
`"nil"`, but this is customizable through the `zero_text=` argument.

```{.python .cell-code}
gt_tbl.sub_zero(columns="count", zero_text="none")
```

*\[Rich HTML output --- view on the documentation site\]*

Here the zero in the `count` column now reads as `"none"`, which is clearer for the reader.

# Substituting Small Values

Very small numbers can be distracting in a table, especially when they fall below a meaningful
threshold. The [sub\_small\_vals()](../reference/GT.sub_small_vals.md#great_tables.GT.sub_small_vals) method replaces positive values between zero and a given
threshold with indicator text like `"<0.01"`.

```{.python .cell-code}
gt_tbl.sub_small_vals(columns="rate", threshold=0.01)
```

*\[Rich HTML output --- view on the documentation site\]*

The value `0.003` in the `rate` column is now displayed as `"<0.01"` since it falls below the
threshold. All other values remain unchanged.

You can also handle negative small values by setting `sign="-"`. This substitutes values that are
between `0` and the negative of the threshold.

```{.python .cell-code}
df_neg = pl.DataFrame({
    "label": ["X", "Y", "Z"],
    "change": [-0.002, -5.3, 0.7],
})

GT(df_neg, rowname_col="label").sub_small_vals(columns="change", threshold=0.01, sign="-")
```

*\[Rich HTML output --- view on the documentation site\]*

The `-0.002` value is replaced since its absolute value falls below the threshold. The `sign="-"`
argument tells the method to look for small negative values rather than small positive ones.

# Substituting Large Values

In some datasets, extremely large values can skew the reader's perception of the data. The
[sub\_large\_vals()](../reference/GT.sub_large_vals.md#great_tables.GT.sub_large_vals) method lets you cap the displayed values at a threshold, replacing anything
above it with indicator text.

```{.python .cell-code}
gt_tbl.sub_large_vals(columns="revenue", threshold=1e10)
```

*\[Rich HTML output --- view on the documentation site\]*

The value `1e13` in the `revenue` column is now shown as `"≥1e+10"` rather than displaying the full
number. You can customize the pattern with the `large_pattern=` argument.

```{.python .cell-code}
gt_tbl.sub_large_vals(columns="revenue", threshold=1e10, large_pattern="OVER {x}")
```

*\[Rich HTML output --- view on the documentation site\]*

The `{x}` placeholder in the pattern is replaced with the threshold value, giving you full control
over how the capped text reads.

# General Value Substitution

For more flexible replacement logic, [sub\_values()](../reference/GT.sub_values.md#great_tables.GT.sub_values) provides three modes of matching: by exact
value, by regex pattern, or by a custom function.

## Matching by Value

You can supply a specific value (or list of values) to match against. Any cell containing that value
gets replaced.

```{.python .cell-code}
GT(df, rowname_col="item").sub_values(columns="count", values=0, replacement="zero")
```

*\[Rich HTML output --- view on the documentation site\]*

Every cell in the `count` column that contains exactly `0` is replaced with the string `"zero"`. You
can also pass a list of values to match against multiple targets.

## Matching by Pattern

A regex pattern can target string-based cell content for replacement.

```{.python .cell-code}
df_text = pl.DataFrame({
    "code": ["PASS-001", "FAIL-002", "PASS-003"],
    "result": ["ok", "error", "ok"],
})

GT(df_text).sub_values(columns="code", pattern=r"^FAIL.*", replacement="FLAGGED")
```

*\[Rich HTML output --- view on the documentation site\]*

The regex matches any cell starting with `"FAIL"` and replaces the entire content with `"FLAGGED"`.
This is particularly useful for cleaning up status codes or categorized identifiers.

## Matching by Function

The most flexible approach uses a custom function. The function receives a cell value and should
return `True` for values that need to be replaced. A missing value arrives as `None`, so the example
below checks for it before comparing.

```{.python .cell-code}
GT(df, rowname_col="item").sub_values(
    columns="revenue",
    fn=lambda x: x is not None and x > 10000,
    replacement="HIGH"
)
```

*\[Rich HTML output --- view on the documentation site\]*

The function evaluates each cell value individually. When it returns `True`, that cell is replaced
with the specified text. This mode handles complex logic that cannot be expressed as a simple value
match or regex pattern.

# Combining Substitution Methods

You can chain multiple `sub_*()` calls together to handle several cases in a single table. If two
substitutions match the same cell, the one called last wins.

```{.python .cell-code}
(
    GT(df, rowname_col="item")
    .sub_missing(missing_text="N/A")
    .sub_zero(columns=["count", "rate"], zero_text="none")
    .sub_small_vals(columns="rate", threshold=0.01)
    .sub_large_vals(columns="revenue", threshold=1e10, large_pattern=">10B")
)
```

*\[Rich HTML output --- view on the documentation site\]*

This combination addresses missing data, zero values, very small numbers, and very large numbers all
at once, producing a clean and informative table.

Substitutions are applied after all of the formatters have run, so you can chain `sub_*()` and
`fmt_*()` calls in any order. The formatter handles the regular values and the substitution replaces
the special cases---missing values, zeros, outliers---whichever was called first. This separation
keeps your table code clean and predictable: each layer has a single responsibility, and you don't
need to write conditional logic inside your formatters to account for edge cases.

```{.python .cell-code}
(
    GT(df, rowname_col="item")
    .sub_zero(columns="count", zero_text="none")
    .fmt_integer(columns="count")
    .fmt_currency(columns="revenue")
    .sub_missing(missing_text="N/A")
)
```

*\[Rich HTML output --- view on the documentation site\]*

Even though [sub\_zero()](../reference/GT.sub_zero.md#great_tables.GT.sub_zero) was called before [fmt\_integer()](../reference/GT.fmt_integer.md#great_tables.GT.fmt_integer), the zero in the `count` column
still reads `"none"`, while the other counts are formatted as integers.

The next page, [Text Transforms](text-transforms.md), changes the text of cells in other ways:
with regular expressions, with mappings of values to new text, and with functions of your own.
