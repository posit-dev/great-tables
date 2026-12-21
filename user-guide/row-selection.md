# Row Selection

Just as you can target specific columns, **Great Tables** also provides flexible ways to select
rows. The `rows=` argument appears in formatting methods, location specifiers, and styling calls,
allowing you to apply operations to a precise subset of your data. This page covers each of the
available selection mechanisms.

Row selection matters because many table operations (formatting, styling, footnotes) need to target
specific rows. Without it, you would need to pre-filter your DataFrame or apply formatting to an
entire column and then somehow undo it for the rows that don't apply. Row selection keeps the logic
in the table layer, close to where it's used, so your data preparation stays clean and your
formatting intent is expressed declaratively alongside the styling calls.

# Selection Options

Location and formatter functions (e.g. [loc.body()](../reference/loc.body.md#great_tables.loc.body) and [fmt\_number()](../reference/GT.fmt_number.md#great_tables.GT.fmt_number)) can be applied to
specific rows, using the `rows=` argument.

Rows may be specified using any of the following:

* `None` (the default), to select everything.
* an integer for the row's position.
* a list of integers.
* a list (or NumPy array) of booleans, one for each row, as a mask (`None` leaves its row
  unselected).
* a **Narwhals** expression for filtering, with any DataFrame.
* a **Polars** expression for filtering, with a Polars DataFrame.
* a function that takes a DataFrame and returns a boolean Series (or a list or NumPy array of
  booleans).

The following sections will use a subset of the [exibble](../reference/data.exibble.md#great_tables.data.exibble) data to demonstrate these options.

```{.python .cell-code}
import narwhals as nw
import polars as pl
from great_tables import GT, data, loc, style

lil_exibble = data.pl.exibble.select("num", "char", "currency").head(3)
gt_ex = GT(lil_exibble)
```

# Using Integers

Use a single integer, or a list of integers, to select rows by position.

```{.python .cell-code}
gt_ex.fmt_currency("currency", rows=0, decimals=1)
```

*\[Rich HTML output --- view on the documentation site\]*

Notice that a dollar sign (`$`) was only added to the first row (index `0` in Python).

Indexing works the same as selecting items from a Python list. This means that negative integers
select relative to the final row.

```{.python .cell-code}
gt_ex.fmt_currency("currency", rows=[0, -1], decimals=1)
```

*\[Rich HTML output --- view on the documentation site\]*

The first and last rows now show currency formatting, while the middle row remains unchanged.
Negative indices count backward from the end, just as with Python lists.

# Using Narwhals Expressions

The `rows=` argument accepts [Narwhals](https://narwhals-dev.github.io/narwhals/) expressions. A
Narwhals expression gives a boolean value for each row, and it works with any DataFrame: Polars,
Pandas, PyArrow, or a Narwhals DataFrame. The examples below use the Pandas version of the same
data.

For example, the code below formats the `num` column, but only when `currency` is less than 40.

```{.python .cell-code}
gt_ex_pd = GT(data.pd.exibble[["num", "char", "currency"]].head(3))

gt_ex_pd.fmt_integer("num", rows=nw.col("currency") < 40)
```

*\[Rich HTML output --- view on the documentation site\]*

The next example highlights the row with the highest `currency` value. When `columns=` isn't given,
[loc.body()](../reference/loc.body.md#great_tables.loc.body) targets every column.

```{.python .cell-code}
gt_ex_pd.tab_style(
    style.fill("yellow"),
    loc.body(rows=nw.col("currency") == nw.col("currency").max())
)
```

*\[Rich HTML output --- view on the documentation site\]*

If the expression gives a missing value for a row, that row isn't selected, as with a function. The
same expressions also work on `gt_ex`, the Polars table.

# Using Polars Expressions

With a Polars DataFrame, the `rows=` argument also accepts Polars expressions. A Polars expression
gives a boolean Series that selects the rows.

For example, the code below formats the `num` column, but only when `currency` is less than 40.

```{.python .cell-code}
gt_ex.fmt_integer("num", rows=pl.col("currency") < 40)
```

*\[Rich HTML output --- view on the documentation site\]*

Here's a more realistic example, which highlights the row with the highest value for currency.

```{.python .cell-code}
import polars.selectors as cs

gt_ex.tab_style(
    style.fill("yellow"),
    loc.body(
        columns=cs.all(),
        rows=pl.col("currency") == pl.col("currency").max()
    )
)
```

*\[Rich HTML output --- view on the documentation site\]*

The row with the maximum currency value is highlighted with a yellow background. Using expressions
for row selection keeps the logic declarative and close to the styling call.

Expression-based row selection is especially powerful for conditional formatting, where the styling
rule depends on the data itself. For example, you can highlight rows where a metric exceeds a
threshold, format only the rows that contain the maximum or minimum value, or apply different styles
based on category membership (all without any imperative filtering logic).

# Using a Function

The `rows=` argument also accepts a function. Use a function when an expression can't express the
logic. The function takes a DataFrame and returns a boolean Series. A missing value in that Series
leaves its row unselected, as with an expression. The function can also return a list or NumPy array
with `True` or `False` for each row. A missing value there also leaves its row unselected.

The example below is the same as in the previous sections, with the Pandas data and a lambda to
select rows.

```{.python .cell-code}
gt_ex_pd.fmt_integer("num", rows=lambda D: D["currency"] < 40)
```

*\[Rich HTML output --- view on the documentation site\]*

Here's the styling example from the previous sections.

```{.python .cell-code}
gt_ex_pd.tab_style(
    style.fill("yellow"),
    loc.body(
        columns=lambda colname: True,
        rows=lambda D: D["currency"] == D["currency"].max()
    )
)
```

*\[Rich HTML output --- view on the documentation site\]*

Whether you prefer integer indexing for quick positional access, Narwhals or Polars expressions for
declarative filtering, or functions for custom logic, the `rows=` argument adapts to your data
workflow. Combined with column selection, these tools give you fine-grained control over exactly
which cells your formatting and styling operations affect. The next page,
[Location Selection](location-selection.md), uses both to target the parts of a table with
the `loc` module.
