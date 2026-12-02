# Substituting Values

Real-world data often contains missing values, zeros, or extreme numbers that can look awkward or misleading when displayed directly in a table. The `sub_*()` family of methods lets you replace these problematic values with more meaningful text, improving readability without altering your underlying data.

It is worth noting that substitution is about communication, not data cleaning. The underlying DataFrame is unchanged--what changes is how problematic values are *presented* to the reader. A `None` displayed as "N/A" or an em dash is immediately understood as intentionally missing, whereas a raw `None` can look like a bug or an incomplete pipeline. Similarly, replacing a zero with "none" or capping an extreme value with "\>10B" tells the reader that you've accounted for these cases deliberately.

## Setting Up the Example Data

For the examples on this page, we will use a small DataFrame with a mix of values that includes missing data, zeros, and both very small and very large numbers.

``` python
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

|          | count | rate  | revenue          |
|----------|-------|-------|------------------|
| Widget A | 150   | 0.003 | 4500.0           |
| Widget B | 0     | 0.0   | 0.0              |
| Widget C | 42    | 0.542 | 10000000000000.0 |
| Widget D | None  | 0.871 | 75.5             |
| Widget E | 3     | None  | None             |

Notice how the table displays `None` values and raw numbers in a way that may not be ideal for a presentation table. The `sub_*()` methods let us address each of these cases.

## Substituting Missing Values

The [sub_missing()](../reference/GT.sub_missing.md#great_tables.GT.sub_missing) method replaces missing values (`None`, or `NaN` in Pandas) with a text string of your choice. By default, it inserts an em dash, but you can provide any replacement text through the `missing_text=` argument.

``` python
gt_tbl.sub_missing(missing_text="N/A")
```

|          | count | rate  | revenue          |
|----------|-------|-------|------------------|
| Widget A | 150   | 0.003 | 4500.0           |
| Widget B | 0     | 0.0   | 0.0              |
| Widget C | 42    | 0.542 | 10000000000000.0 |
| Widget D | N/A   | 0.871 | 75.5             |
| Widget E | 3     | N/A   | N/A              |

You can also target specific columns, leaving other columns to display their missing values as-is.

``` python
gt_tbl.sub_missing(columns="count", missing_text="not reported")
```

|          | count        | rate  | revenue          |
|----------|--------------|-------|------------------|
| Widget A | 150          | 0.003 | 4500.0           |
| Widget B | 0            | 0.0   | 0.0              |
| Widget C | 42           | 0.542 | 10000000000000.0 |
| Widget D | not reported | 0.871 | 75.5             |
| Widget E | 3            | None  | None             |

Only the `count` column has its missing value replaced with our custom text. The `rate` and `revenue` columns still show their default missing representation.

## Substituting Zero Values

When zeros are not meaningful in context (for example, in a column that tracks incidents or errors), you can use [sub_zero()](../reference/GT.sub_zero.md#great_tables.GT.sub_zero) to replace them with explanatory text. The default replacement is `"nil"`, but this is customizable through the `zero_text=` argument.

``` python
gt_tbl.sub_zero(columns="count", zero_text="none")
```

|          | count | rate  | revenue          |
|----------|-------|-------|------------------|
| Widget A | 150   | 0.003 | 4500.0           |
| Widget B | none  | 0.0   | 0.0              |
| Widget C | 42    | 0.542 | 10000000000000.0 |
| Widget D | None  | 0.871 | 75.5             |
| Widget E | 3     | None  | None             |

Here the zero in the `count` column now reads as `"none"`, which is clearer for the reader.

## Substituting Small Values

Very small numbers can be distracting in a table, especially when they fall below a meaningful threshold. The [sub_small_vals()](../reference/GT.sub_small_vals.md#great_tables.GT.sub_small_vals) method replaces positive values between zero and a given threshold with indicator text like `"<0.01"`.

``` python
gt_tbl.sub_small_vals(columns="rate", threshold=0.01)
```

|          | count | rate   | revenue          |
|----------|-------|--------|------------------|
| Widget A | 150   | \<0.01 | 4500.0           |
| Widget B | 0     | 0.0    | 0.0              |
| Widget C | 42    | 0.542  | 10000000000000.0 |
| Widget D | None  | 0.871  | 75.5             |
| Widget E | 3     | None   | None             |

The value `0.003` in the `rate` column is now displayed as `"<0.01"` since it falls below the threshold. All other values remain unchanged.

You can also handle negative small values by setting `sign="-"`. This substitutes values that are between `0` and the negative of the threshold.

``` python
df_neg = pl.DataFrame({
    "label": ["X", "Y", "Z"],
    "change": [-0.002, -5.3, 0.7],
})

GT(df_neg, rowname_col="label").sub_small_vals(columns="change", threshold=0.01, sign="-")
```

|     | change  |
|-----|---------|
| X   | \>-0.01 |
| Y   | -5.3    |
| Z   | 0.7     |

The `-0.002` value is replaced since its absolute value falls below the threshold. The `sign="-"` argument tells the method to look for small negative values rather than small positive ones.

## Substituting Large Values

In some datasets, extremely large values can skew the reader's perception of the data. The [sub_large_vals()](../reference/GT.sub_large_vals.md#great_tables.GT.sub_large_vals) method lets you cap the displayed values at a threshold, replacing anything above it with indicator text.

``` python
gt_tbl.sub_large_vals(columns="revenue", threshold=1e10)
```

|          | count | rate  | revenue |
|----------|-------|-------|---------|
| Widget A | 150   | 0.003 | 4500.0  |
| Widget B | 0     | 0.0   | 0.0     |
| Widget C | 42    | 0.542 | ≥1e+10  |
| Widget D | None  | 0.871 | 75.5    |
| Widget E | 3     | None  | None    |

The value `1e13` in the `revenue` column is now shown as `"≥1e+10"` rather than displaying the full number. You can customize the pattern with the `large_pattern=` argument.

``` python
gt_tbl.sub_large_vals(columns="revenue", threshold=1e10, large_pattern="OVER {x}")
```

|          | count | rate  | revenue    |
|----------|-------|-------|------------|
| Widget A | 150   | 0.003 | 4500.0     |
| Widget B | 0     | 0.0   | 0.0        |
| Widget C | 42    | 0.542 | OVER 1e+10 |
| Widget D | None  | 0.871 | 75.5       |
| Widget E | 3     | None  | None       |

The `{x}` placeholder in the pattern is replaced with the threshold value, giving you full control over how the capped text reads.

## General Value Substitution

For more flexible replacement logic, [sub_values()](../reference/GT.sub_values.md#great_tables.GT.sub_values) provides three modes of matching: by exact value, by regex pattern, or by a custom function.

### Matching by Value

You can supply a specific value (or list of values) to match against. Any cell containing that value gets replaced.

``` python
GT(df, rowname_col="item").sub_values(columns="count", values=0, replacement="zero")
```

|          | count | rate  | revenue          |
|----------|-------|-------|------------------|
| Widget A | 150   | 0.003 | 4500.0           |
| Widget B | zero  | 0.0   | 0.0              |
| Widget C | 42    | 0.542 | 10000000000000.0 |
| Widget D | None  | 0.871 | 75.5             |
| Widget E | 3     | None  | None             |

Every cell in the `count` column that contains exactly `0` is replaced with the string `"zero"`. You can also pass a list of values to match against multiple targets.

### Matching by Pattern

A regex pattern can target string-based cell content for replacement.

``` python
df_text = pl.DataFrame({
    "code": ["PASS-001", "FAIL-002", "PASS-003"],
    "result": ["ok", "error", "ok"],
})

GT(df_text).sub_values(columns="code", pattern=r"^FAIL.*", replacement="FLAGGED")
```

| code     | result |
|----------|--------|
| PASS-001 | ok     |
| FLAGGED  | error  |
| PASS-003 | ok     |

The regex matches any cell starting with `"FAIL"` and replaces the entire content with `"FLAGGED"`. This is particularly useful for cleaning up status codes or categorized identifiers.

### Matching by Function

The most flexible approach uses a custom function. The function receives a cell value and should return `True` for values that need to be replaced. A missing value arrives as `None`, so the example below checks for it before comparing.

``` python
GT(df, rowname_col="item").sub_values(
    columns="revenue",
    fn=lambda x: x is not None and x > 10000,
    replacement="HIGH"
)
```

|          | count | rate  | revenue |
|----------|-------|-------|---------|
| Widget A | 150   | 0.003 | 4500.0  |
| Widget B | 0     | 0.0   | 0.0     |
| Widget C | 42    | 0.542 | HIGH    |
| Widget D | None  | 0.871 | 75.5    |
| Widget E | 3     | None  | None    |

The function evaluates each cell value individually. When it returns `True`, that cell is replaced with the specified text. This mode handles complex logic that cannot be expressed as a simple value match or regex pattern.

## Combining Substitution Methods

You can chain multiple `sub_*()` calls together to handle several cases in a single table. If two substitutions match the same cell, the one called last wins.

``` python
(
    GT(df, rowname_col="item")
    .sub_missing(missing_text="N/A")
    .sub_zero(columns=["count", "rate"], zero_text="none")
    .sub_small_vals(columns="rate", threshold=0.01)
    .sub_large_vals(columns="revenue", threshold=1e10, large_pattern=">10B")
)
```

|          | count | rate   | revenue |
|----------|-------|--------|---------|
| Widget A | 150   | \<0.01 | 4500.0  |
| Widget B | none  | none   | 0.0     |
| Widget C | 42    | 0.542  | \>10B   |
| Widget D | N/A   | 0.871  | 75.5    |
| Widget E | 3     | N/A    | N/A     |

This combination addresses missing data, zero values, very small numbers, and very large numbers all at once, producing a clean and informative table.

Substitutions are applied after all of the formatters have run, so you can chain `sub_*()` and `fmt_*()` calls in any order. The formatter handles the regular values and the substitution replaces the special cases--missing values, zeros, outliers--whichever was called first. This separation keeps your table code clean and predictable: each layer has a single responsibility, and you don't need to write conditional logic inside your formatters to account for edge cases.

``` python
(
    GT(df, rowname_col="item")
    .sub_zero(columns="count", zero_text="none")
    .fmt_integer(columns="count")
    .fmt_currency(columns="revenue")
    .sub_missing(missing_text="N/A")
)
```

|          | count | rate  | revenue                 |
|----------|-------|-------|-------------------------|
| Widget A | 150   | 0.003 | \$4,500.00              |
| Widget B | none  | 0.0   | \$0.00                  |
| Widget C | 42    | 0.542 | \$10,000,000,000,000.00 |
| Widget D | N/A   | 0.871 | \$75.50                 |
| Widget E | 3     | N/A   | N/A                     |

Even though [sub_zero()](../reference/GT.sub_zero.md#great_tables.GT.sub_zero) was called before [fmt_integer()](../reference/GT.fmt_integer.md#great_tables.GT.fmt_integer), the zero in the `count` column still reads `"none"`, while the other counts are formatted as integers.

The next page, [Text Transforms](text-transforms.md), changes the text of cells in other ways: with regular expressions, with mappings of values to new text, and with functions of your own.
