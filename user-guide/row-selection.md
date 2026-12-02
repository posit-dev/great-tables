# Row Selection

Just as you can target specific columns, **Great Tables** also provides flexible ways to select rows. The `rows=` argument appears in formatting methods, location specifiers, and styling calls, allowing you to apply operations to a precise subset of your data. This page covers each of the available selection mechanisms.

Row selection matters because many table operations (formatting, styling, footnotes) need to target specific rows. Without it, you would need to pre-filter your DataFrame or apply formatting to an entire column and then somehow undo it for the rows that don't apply. Row selection keeps the logic in the table layer, close to where it's used, so your data preparation stays clean and your formatting intent is expressed declaratively alongside the styling calls.

## Selection Options

Location and formatter functions (e.g. [loc.body()](../reference/loc.body.md#great_tables.loc.body) and [fmt_number()](../reference/GT.fmt_number.md#great_tables.GT.fmt_number)) can be applied to specific rows, using the `rows=` argument.

Rows may be specified using any of the following:

- `None` (the default), to select everything.
- an integer for the row's position.
- a list of integers.
- a list (or NumPy array) of booleans, one for each row, as a mask (`None` leaves its row unselected).
- a **Polars** expression for filtering.
- a function that takes a DataFrame and returns a boolean Series (or a list or NumPy array of booleans).

The following sections will use a subset of the [exibble](../reference/data.exibble.md#great_tables.data.exibble) data to demonstrate these options.

``` python
import polars as pl
from great_tables import GT, data, loc, style

lil_exibble = data.pl.exibble.select("num", "char", "currency").head(3)
gt_ex = GT(lil_exibble)
```

## Using Integers

Use a single integer, or a list of integers, to select rows by position.

``` python
gt_ex.fmt_currency("currency", rows=0, decimals=1)
```

| num    | char    | currency |
|--------|---------|----------|
| 0.1111 | apricot | \$50.0   |
| 2.222  | banana  | 17.95    |
| 33.33  | coconut | 1.39     |

Notice that a dollar sign (`$`) was only added to the first row (index `0` in Python).

Indexing works the same as selecting items from a Python list. This means that negative integers select relative to the final row.

``` python
gt_ex.fmt_currency("currency", rows=[0, -1], decimals=1)
```

| num    | char    | currency |
|--------|---------|----------|
| 0.1111 | apricot | \$50.0   |
| 2.222  | banana  | 17.95    |
| 33.33  | coconut | \$1.4    |

The first and last rows now show currency formatting, while the middle row remains unchanged. Negative indices count backward from the end, just as with Python lists.

## Using Polars Expressions

The `rows=` argument accepts Polars expressions, which return a boolean Series indicating which rows to operate on.

For example, the code below formats the `num` column, but only when `currency` is less than 40.

``` python
gt_ex.fmt_integer("num", rows=pl.col("currency") < 40)
```

| num    | char    | currency |
|--------|---------|----------|
| 0.1111 | apricot | 49.95    |
| 2      | banana  | 17.95    |
| 33     | coconut | 1.39     |

Here's a more realistic example, which highlights the row with the highest value for currency.

``` python
import polars.selectors as cs

gt_ex.tab_style(
    style.fill("yellow"),
    loc.body(
        columns=cs.all(),
        rows=pl.col("currency") == pl.col("currency").max()
    )
)
```

| num    | char    | currency |
|--------|---------|----------|
| 0.1111 | apricot | 49.95    |
| 2.222  | banana  | 17.95    |
| 33.33  | coconut | 1.39     |

The row with the maximum currency value is highlighted with a yellow background. Using expressions for row selection keeps the logic declarative and close to the styling call.

Expression-based row selection is especially powerful for conditional formatting, where the styling rule depends on the data itself. For example, you can highlight rows where a metric exceeds a threshold, format only the rows that contain the maximum or minimum value, or apply different styles based on category membership (all without any imperative filtering logic).

## Using a Function

Since libraries like Pandas don't have lazy expressions, the `rows=` argument also accepts a function for selecting rows. The function should take a DataFrame and return a boolean Series. A missing value in that Series leaves its row unselected, as it does with a Polars expression. The function can also return a list or NumPy array with a `True` or `False` for each row, where a missing value likewise leaves its row unselected.

Here's the same example as the previous Polars section, but with Pandas data and a lambda for selecting rows.

``` python
gt_ex_pd = GT(data.pd.exibble[["num", "char", "currency"]].head(3))

gt_ex_pd.fmt_integer("num", rows=lambda D: D["currency"] < 40)
```

| num    | char    | currency |
|--------|---------|----------|
| 0.1111 | apricot | 49.95    |
| 2      | banana  | 17.95    |
| 33     | coconut | 1.39     |

Here's the styling example from the previous Polars section.

``` python
gt_ex_pd.tab_style(
    style.fill("yellow"),
    loc.body(
        columns=lambda colname: True,
        rows=lambda D: D["currency"] == D["currency"].max()
    )
)
```

| num    | char    | currency |
|--------|---------|----------|
| 0.1111 | apricot | 49.95    |
| 2.222  | banana  | 17.95    |
| 33.33  | coconut | 1.39     |

Whether you prefer integer indexing for quick positional access, Polars expressions for declarative filtering, or functions for compatibility with Pandas, the `rows=` argument adapts to your data workflow. Combined with column selection, these tools give you fine-grained control over exactly which cells your formatting and styling operations affect. The next page, [Location Selection](location-selection.md), uses both to target the parts of a table with the `loc` module.
