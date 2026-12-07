# GT.fmt()

Set a column format with a formatter function.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_formats.py#L152-L278)

``` python
GT.fmt(
    fns,
    columns=None,
    rows=None,
    is_substitution=False,
)
```

The `fmt_*()` methods cover the most common ways of formatting values, but a table sometimes calls for a presentation that none of them provides, like a format specific to a field or a rule that depends on the value itself. The [`fmt()`](../reference/GT.fmt.md#great_tables.GT.fmt) method formats the targeted cells with a function of our own, which receives each raw value and returns the text to show in its place. So `fns=lambda x: f"{x:.1f} kg"` turns `12.345` into `"12.3 kg"`.

The function is called once for every targeted cell, with the cell's value as it is in the DataFrame (before any other formatting). Missing values (`None`, `NaN`, `NaT`, and `pd.NA`) are given to the function as `None`, so it can decide how they are shown (`"n/a"` or an empty string, for instance). Whatever the function returns is converted to a string, so a function that returns the number `7` gives `"7"`.

The text returned by the function is used as it is, without the escaping that is applied to unformatted cells. This lets the function return HTML, so that `fns=lambda x: f"<b>{x}</b>"` shows the values in bold in HTML output. It also means that the function has to deal with any special characters itself: a returned `"AT&T"` isn't escaped to `"AT&amp;T"` in HTML output, and a returned `"50%"` begins a comment in LaTeX output (where it should be `"50\%"`).

Apart from the body cells, `columns=` can target the column given as `rowname_col=` in [`GT()`](../reference/GT.md#great_tables.GT) (formatting the row labels in the stub) and the column given as `groupname_col=` (formatting the row group labels). The [*Custom Formatting with `fmt()`*](../user-guide/more-formatting.md#custom-formatting-with-fmt) section of the **User Guide** has more examples. To change the text of cells after they have been formatted, use [`text_transform()`](../reference/GT.text_transform.md#great_tables.GT.text_transform), and to replace particular values with other text, use [`sub_values()`](../reference/GT.sub_values.md#great_tables.GT.sub_values) or one of the other `sub_*()` methods.

## Parameters

`fns: FormatFn`  
A formatting function to apply to the targeted cells. It takes a single cell value and returns the formatted text (any other return value is converted to a string). It gets a missing value (`NaN`, `NaT`, `pd.NA`) as `None`.

`columns: SelectExpr = None`  
The columns to target. Can either be a single column name or a series of column names provided in a list.

`rows: RowSelectExpr = None`  
In conjunction with `columns=`, we can specify which of their rows should undergo formatting. The default is all rows, resulting in all rows in `columns` being formatted. Alternatively, we can supply a row index, a list of row indices, or (for Polars DataFrames) a Polars expression such as `pl.col("x") > 0`.

`is_substitution: bool = False`  
Whether the formatter is a substitution. Substitutions are run last, after other formatters, which is how the `sub_*()` methods replace the output of any formatter applied to the same cells, whichever is called first.

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Compatibility Of Formatting Function With Data Values

[`fmt()`](../reference/GT.fmt.md#great_tables.GT.fmt) is compatible with body cells of any type, since every targeted value is given to the function. A function that only works with certain types (like numbers) should therefore check the type of the value or be used with `columns=` and `rows=` that target only those values. Any error raised by the function (like the `TypeError` from adding a number to a string) is raised when the table is rendered.

Since every targeted cell is formatted, this method replaces the output of any formatter applied to the same cells earlier, and a formatter applied later replaces its output in turn wherever that formatter applies.

## Examples

Let's use the [exibble](../reference/data.exibble.md#great_tables.data.exibble) dataset to create a table. With the [`fmt()`](../reference/GT.fmt.md#great_tables.GT.fmt) method, we'll add a prefix `^` and a suffix `$` to the `row` and `group` columns.

``` python
from great_tables import GT, exibble

(
    GT(exibble)
    .fmt(lambda x: f"^{x}$", columns=["row", "group"])
)
```

| num | char | fctr | date | time | datetime | currency | row | group |
|----|----|----|----|----|----|----|----|----|
| 0.1111 | apricot | one | 2015-01-15 | 13:35 | 2018-01-01 02:22 | 49.95 | ^row_1\$ | ^grp_a\$ |
| 2.222 | banana | two | 2015-02-15 | 14:40 | 2018-02-02 14:33 | 17.95 | ^row_2\$ | ^grp_a\$ |
| 33.33 | coconut | three | 2015-03-15 | 15:45 | 2018-03-03 03:44 | 1.39 | ^row_3\$ | ^grp_a\$ |
| 444.4 | durian | four | 2015-04-15 | 16:50 | 2018-04-04 15:55 | 65100.0 | ^row_4\$ | ^grp_a\$ |
| 5550.0 | None | five | 2015-05-15 | 17:55 | 2018-05-05 04:00 | 1325.81 | ^row_5\$ | ^grp_b\$ |
| None | fig | six | 2015-06-15 | None | 2018-06-06 16:11 | 13.255 | ^row_6\$ | ^grp_b\$ |
| 777000.0 | grapefruit | seven | None | 19:10 | 2018-07-07 05:22 | None | ^row_7\$ | ^grp_b\$ |
| 8880000.0 | honeydew | eight | 2015-08-15 | 20:20 | None | 0.44 | ^row_8\$ | ^grp_b\$ |

A formatting function can apply its own rules, and deal with missing values (given to it as `None`) however it likes. Here, values of `1000` or more in the `num` column are shown in bold and the missing value is shown as `"no value"`.

``` python
def bold_large(x):
    if x is None:
        return "no value"
    if x >= 1000:
        return f"<strong>{x:,.1f}</strong>"
    return f"{x:,.1f}"

GT(exibble[["num", "char"]]).fmt(bold_large, columns="num")
```

| num             | char       |
|-----------------|------------|
| 0.1             | apricot    |
| 2.2             | banana     |
| 33.3            | coconut    |
| 444.4           | durian     |
| **5,550.0**     | None       |
| no value        | fig        |
| **777,000.0**   | grapefruit |
| **8,880,000.0** | honeydew   |
