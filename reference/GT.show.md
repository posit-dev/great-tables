# GT.show()

Display the table in a notebook or a web browser.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_export.py#L83-L148)

``` python
GT.show(target="auto")
```

Note that this function is often unnecessary in a notebook. However, it's sometimes useful for manually triggering display within a code cell.

## Parameters

`target: Literal["auto", "notebook", "browser"] = "auto"`  
Where to show the table. If "auto", infer whether the table can be displayed inline (e.g. in a notebook), or whether a browser is needed (e.g. in a console).

## Returns

`None`  
The table is displayed, and nothing is returned.

## Examples

In a notebook (or in the Great Tables documentation), each table shown with [show()](../reference/GT.show.md#great_tables.GT.show) appears in the output of the cell, so one cell can show more than one table.

``` python
from great_tables import GT, exibble

GT(exibble.head(2)).show()
GT(exibble.tail(2)).show()
```

| num    | char    | fctr | date       | time  | datetime         | currency | row   | group |
|--------|---------|------|------------|-------|------------------|----------|-------|-------|
| 0.1111 | apricot | one  | 2015-01-15 | 13:35 | 2018-01-01 02:22 | 49.95    | row_1 | grp_a |
| 2.222  | banana  | two  | 2015-02-15 | 14:40 | 2018-02-02 14:33 | 17.95    | row_2 | grp_a |

| num | char | fctr | date | time | datetime | currency | row | group |
|----|----|----|----|----|----|----|----|----|
| 777000.0 | grapefruit | seven | None | 19:10 | 2018-07-07 05:22 | None | row_7 | grp_b |
| 8880000.0 | honeydew | eight | 2015-08-15 | 20:20 | None | 0.44 | row_8 | grp_b |
