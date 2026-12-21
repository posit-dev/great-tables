# Column Selection

Many **Great Tables** methods accept a `columns=` argument for targeting specific columns. Rather
than limiting you to a simple list of column names, the package supports a flexible selection system
that includes positional indexing, pattern-matching functions, and Narwhals and Polars selectors.
This page demonstrates each of these approaches.

As your table-building code grows, hardcoding column names becomes fragile. If a column is renamed
or added upstream, your table code breaks silently or raises an error. Pattern-based selection
(whether through functions or selectors) makes your code more resilient to upstream changes
and more expressive about intent. Instead of listing every column by name, you can declare
*what kind* of columns you want (e.g., all numeric columns, all columns starting with a prefix), and
the selection adapts automatically as the data evolves.

# Selection Options

The `columns=` argument for methods like [tab\_spanner()](../reference/GT.tab_spanner.md#great_tables.GT.tab_spanner), [cols\_move()](../reference/GT.cols_move.md#great_tables.GT.cols_move), and
[tab\_style()](../reference/GT.tab_style.md#great_tables.GT.tab_style) allows a range of options for selecting columns.

The simplest approach is just a list of strings with the exact column names. However, we can specify
columns using any of the following:

* a single string column name.
* an integer for the column's position.
* a list of strings or integers.
* a **Narwhals** selector, with any DataFrame.
* a **Polars** selector, with a Polars DataFrame.
* a function that takes a string and returns `True` or `False`.

```{.python .cell-code}
from great_tables import GT, data

lil_exibble = data.pl.exibble.select("num", "char", "fctr", "date", "time").head(4)
gt_ex = GT(lil_exibble)

gt_ex
```

*\[Rich HTML output --- view on the documentation site\]*

This five-column table will serve as the basis for demonstrating each selection approach.

# Using Strings and Integers

We can use a list of strings or integers to select columns by name or position, respectively.

```{.python .cell-code}
gt_ex.cols_move_to_start(columns=["date", 1, -1])
```

*\[Rich HTML output --- view on the documentation site\]*

Note the code above moved the following columns:

* The string `"date"` matched the column of the same name.
* The integer `1` matched the second column (this is similar to list indexing).
* The integer `-1` matched the last column.

Moreover, the order of the list defines the order of selected columns. In this case, `"date"` was
the first entry, so it's the very first column in the new table.

# Using **Narwhals** Selectors

[**Narwhals** selectors](https://narwhals-dev.github.io/narwhals/api-reference/selectors/) work with
any DataFrame: Polars, Pandas, PyArrow, or a Narwhals DataFrame. The example below uses
`ncs.matches()` and a regular expression to move all columns whose names start with `"c"` or `"f"`
to the start of the table.

```{.python .cell-code}
import narwhals.selectors as ncs

gt_ex.cols_move_to_start(columns=ncs.matches("^[cf]"))
```

*\[Rich HTML output --- view on the documentation site\]*

Selectors can also select columns by data type, and the same selector works with any DataFrame
library. Here, `ncs.numeric()` selects the numeric columns of a Pandas DataFrame for formatting:

```{.python .cell-code}
exibble_pd = data.pd.exibble[["num", "char", "currency"]].head(4)

GT(exibble_pd).fmt_number(columns=ncs.numeric(), decimals=1)
```

*\[Rich HTML output --- view on the documentation site\]*

A data-type selector uses the data types of the DataFrame library. For example, a Pandas column of
`Decimal` values has the `object` type, so `ncs.numeric()` doesn't select it. A Polars `Decimal`
column is numeric, so `ncs.numeric()` selects it.

# Using **Polars** Selectors

When using a **Polars** DataFrame, you can select columns using
[**Polars** selectors](https://docs.pola.rs/api/python/stable/reference/selectors.html).
The example below uses **Polars** selectors to move all columns that start with `"c"` or `"f"` to
the start of the table.

```{.python .cell-code}
import polars.selectors as cs

gt_ex.cols_move_to_start(columns=cs.starts_with("c") | cs.starts_with("f"))
```

*\[Rich HTML output --- view on the documentation site\]*

In general, selection should match the behaviors of the **Polars** `DataFrame.select()` method.

```{.python .cell-code}
lil_exibble.select(cs.starts_with("c") | cs.starts_with("f")).columns
```

```
['char', 'fctr']
```

Selectors can also pick columns by their data type. Here `cs.numeric()` selects the only numeric
column, `num`, and `cs.temporal()` would select date and time columns that have a date or time type
(the `date` and `time` columns of [exibble](../reference/data.exibble.md#great_tables.data.exibble) hold strings, so it would select none of them here).

```{.python .cell-code}
gt_ex.fmt_number(columns=cs.numeric(), decimals=1)
```

*\[Rich HTML output --- view on the documentation site\]*

Selecting by type keeps working when numeric columns are added or renamed, which suits a formatter
that should apply to every number in the table. The selection includes a numeric column used for
the row labels (like an ID or a year), so leave that column out (e.g.,
`cs.numeric() - cs.by_name("year")`) or format it afterward.

See the [Selectors page in the Polars docs](https://docs.pola.rs/api/python/stable/reference/selectors.html)
for more information on this.

# Selecting Columns in a **Pandas** DataFrame

Polars selectors need a Polars DataFrame: with a Pandas DataFrame, a Polars selector raises an
error. Use a Narwhals selector instead (see [Using Narwhals Selectors](#using-narwhals-selectors)),
or any of the other options. Pandas itself can also find the columns of a type: `select_dtypes()`
returns them, and its `.columns` gives their names as a list.

```{.python .cell-code}
GT(exibble_pd).fmt_number(columns=exibble_pd.select_dtypes("number").columns.tolist(), decimals=1)
```

*\[Rich HTML output --- view on the documentation site\]*

# Using Functions

A function can be used to select columns. It should take a column name as a string and return `True`
or `False`.

```{.python .cell-code}
gt_ex.cols_move_to_start(columns=lambda x: "c" in x)
```

*\[Rich HTML output --- view on the documentation site\]*

To summarize when to reach for each approach: use a plain list of names when you know exactly which
columns you want and the list is short. Use selectors when you want to match by dtype, prefix,
suffix, or other structural properties of the columns (Narwhals selectors with any DataFrame, Polars
selectors with a Polars DataFrame). Use a function when you need custom logic that doesn't fit
neatly into a selector (e.g., matching against an external list or applying a complex naming
convention rule).

These selection methods work consistently across all **Great Tables** methods that accept a
`columns=` argument. Whether you prefer explicit column names, positional indexing, selectors, or
custom functions, you can choose the approach that best fits your workflow and data. The next page,
[Row Selection](row-selection.md), does the same for the `rows=` argument.
