# GT.tab_spanner_delim()

Insert spanners by splitting column names with a delimiter.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_spanners.py#L343-L489)

``` python
GT.tab_spanner_delim(
    delim=".",
    columns=None,
    split="last",
    limit=-1,
    reverse=False,
)
```

Wide data often comes with column names that already describe a hierarchy, like `population_2016` and `population_2021`, or `sales.north.q1` and `sales.north.q2`. Rather than setting up every spanner and column label by hand, [tab_spanner_delim()](../reference/GT.tab_spanner_delim.md#great_tables.GT.tab_spanner_delim) reads that structure from the names: it splits each column name at a delimiter, uses the last piece as the column label, and turns the pieces before it into spanners, from the most specific level up.

With the default `delim="."`, the columns `rating.1` and `rating.2` get the column labels `"1"` and `"2"` under a spanner labeled `"rating"`, and a column named `a.b.c` gets the label `"c"` under a spanner `"b"`, which sits under a spanner `"a"`. Names without the delimiter are left as they are, as are columns not chosen in `columns=`. The `limit=` argument caps the number of splits, `split=` says whether they're taken from the end of the name (the default, `"last"`) or from the start (`"first"`), and `reverse=True` flips the order of the pieces, so that the first piece becomes the column label. With `limit=1` and `split="first"`, for example, `a.b.c` is split once, into a spanner `"a"` above the column label `"b.c"`.

Columns aren't moved here, so a group of columns is best kept side by side beforehand (a spanner over columns that aren't adjacent is drawn in pieces). Each spanner gets its label as its ID, with a numeric suffix (`"sales-1"`) when that ID is already taken, so it can be targeted later with [`tab_spanner_label_with()`](../reference/GT.tab_spanner_label_with.md#great_tables.GT.tab_spanner_label_with) or [`loc.spanner_labels()`](../reference/loc.spanner_labels.md#great_tables.loc.spanner_labels). To make spanners one at a time, use [`tab_spanner()`](../reference/GT.tab_spanner.md#great_tables.GT.tab_spanner). The User Guide has more on this in [Making Spanners from Column Names](../user-guide/column-labels.md#making-spanners-from-column-names).

## Parameters

`delim: str = "."`  
Delimiter for splitting, default to `"."`.

`columns: SelectExpr = None`  
The columns to target. Can either be a single column name, a list of column names, or a column selector. By default, all columns are used.

`split: Literal["first", "last"] = "last"`  
Should the delimiter splitting occur from the "last" instance of the delim character or from the "first"? The default here uses the "last" keyword, and splitting begins at the last instance of the delimiter in the column name. This option only has some consequence when there is a limit value applied that is lesser than the number of delimiter characters for a given column name (i.e., number of splits is not the maximum possible number).

`limit: int = -1`  
Limit for splitting. An optional limit to place on the splitting procedure. The default -1 means that a column name will be split as many times are there are delimiter characters. In other words, the default means there is no limit. If an integer value is given to limit then splitting will cease at the iteration given by limit. This works in tandem with split since we can adjust the number of splits from either the right side (split = "last") or left side (split = "first") of the column name.

`reverse: bool = False`  
Should the order of split names be reversed? By default, this is `False`.

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Examples

Let's create a table that includes the column names `province.NL_ZH.pop`, `province.NL_ZH.gdp`, `province.NL_NH.pop`, and `province.NL_NH.gdp`. We can see that we have a naming system that has a well-defined structure. We start with the more general to the left (`"province"`) and move to the more specific on the right (`"pop"`). If the columns are in the table in this exact order, then things are in an ideal state as the eventual spanner labels will form from this neighboring. When using [tab_spanner_delim()](../reference/GT.tab_spanner_delim.md#great_tables.GT.tab_spanner_delim) here with `delim="."` (the default) we get the following table:

``` python
import polars as pl
import polars.selectors as cs
from great_tables import GT

data = {
    "province.NL_ZH.pop": [1, 2, 3],
    "province.NL_ZH.gdp": [4, 5, 6],
    "province.NL_NH.pop": [7, 8, 9],
    "province.NL_NH.gdp": [10, 11, 12],
}

gt_tbl = GT(pl.DataFrame(data))
gt_tbl.tab_spanner_delim()
```

| province |     |       |     |
|----------|-----|-------|-----|
| NL_ZH    |     | NL_NH |     |
| pop      | gdp | pop   | gdp |
| 1        | 4   | 7     | 10  |
| 2        | 5   | 8     | 11  |
| 3        | 6   | 9     | 12  |

With `limit=1`, each column name is split only once. Splitting starts from the last delimiter (the default `split="last"`), so the column labels are `"pop"` and `"gdp"` and a single level of spanners keeps the rest of the name (e.g., `"province.NL_ZH"`).

``` python
gt_tbl.tab_spanner_delim(limit=1)
```

| province.NL_ZH |     | province.NL_NH |     |
|----------------|-----|----------------|-----|
| pop            | gdp | pop            | gdp |
| 1              | 4   | 7              | 10  |
| 2              | 5   | 8              | 11  |
| 3              | 6   | 9              | 12  |

With `reverse=True`, the order of the fragments is reversed, so that the first fragment (`"province"`) becomes the column label of every column, and `"pop"` and `"gdp"` are the top-level spanners.

``` python
gt_tbl.tab_spanner_delim(reverse=True)
```

| pop      | gdp      | pop      | gdp      |
|----------|----------|----------|----------|
| NL_ZH    |          | NL_NH    |          |
| province | province | province | province |
| 1        | 4        | 7        | 10       |
| 2        | 5        | 8        | 11       |
| 3        | 6        | 9        | 12       |

Here's another example, with the `population_*` columns of the [towny](../reference/data.towny.md#great_tables.data.towny) dataset split at the underscore.

``` python
from great_tables.data import towny

lil_towny = (
    pl.DataFrame(towny)
    .select("name", cs.starts_with("population"))
    .head()
)

GT(lil_towny).tab_spanner_delim(delim="_")
```

| name                | population |       |       |        |        |        |
|---------------------|------------|-------|-------|--------|--------|--------|
|                     | 1996       | 2001  | 2006  | 2011   | 2016   | 2021   |
| Addington Highlands | 2429       | 2402  | 2512  | 2517   | 2318   | 2534   |
| Adelaide Metcalfe   | 3128       | 3149  | 3135  | 3028   | 2990   | 3011   |
| Adjala-Tosorontio   | 9359       | 10082 | 10695 | 10603  | 10975  | 10989  |
| Admaston/Bromley    | 2837       | 2824  | 2716  | 2844   | 2935   | 2995   |
| Ajax                | 64430      | 73753 | 90167 | 109600 | 119677 | 126666 |
