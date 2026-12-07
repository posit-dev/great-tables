# GT.tab_stub()

Add a table stub, to emphasize row and group information.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_modify_rows.py#L105-L203)

``` python
GT.tab_stub(
    rowname_col=None,
    groupname_col=None,
)
```

Many tables have a column that names each row, like a country, a product, or a date, and the rest of the columns hold values about it. Placing that column in the stub, the area to the left of the table body, sets the row labels apart from the data, with a vertical line between them. Rows can also be gathered into row groups, each under a heading of its own. The [tab_stub()](../reference/GT.tab_stub.md#great_tables.GT.tab_stub) method sets up both.

The `rowname_col=` column becomes the stub, and its values become the row labels. A list of columns makes a hierarchical stub: the last column holds the row labels, and the columns before it are outer levels, with repeated values merged across adjacent rows. The `groupname_col=` column splits the rows into groups, with one row group per distinct value, in the order the values first appear (see [`row_group_order()`](../reference/GT.row_group_order.md#great_tables.GT.row_group_order) to change it). These are the same settings as the `rowname_col=` and `groupname_col=` arguments of [GT()](../reference/GT.md#great_tables.GT), which are the usual place for them; [tab_stub()](../reference/GT.tab_stub.md#great_tables.GT.tab_stub) is handy when a [GT](../reference/GT.md#great_tables.GT) object is already made. Each call sets both arguments, so a call that leaves one out removes that part of the stub, and [tab_stub()](../reference/GT.tab_stub.md#great_tables.GT.tab_stub) with no arguments removes the stub and the row groups altogether.

The stub can be labeled with [`tab_stubhead()`](../reference/GT.tab_stubhead.md#great_tables.GT.tab_stubhead), its labels indented with [`tab_stub_indent()`](../reference/GT.tab_stub_indent.md#great_tables.GT.tab_stub_indent), and styled with [`tab_style()`](../reference/GT.tab_style.md#great_tables.GT.tab_style) and [`loc.stub()`](../reference/loc.stub.md#great_tables.loc.stub). The User Guide has more on this in [The Stub: Row Labels](../user-guide/header-footer-stub.md#the-stub-row-labels) and [Row Groups](../user-guide/header-footer-stub.md#row-groups).

## Parameters

`rowname_col: str | list[str] | None = None`  
The column to use for row names. By default, no row names added. A list of columns creates a hierarchical stub: the last column holds the row names, and the columns before it are outer levels (outermost first), with repeated values merged across adjacent rows.

`groupname_col: str | None = None`  
The column to use for group names. By default no group names added.

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Examples

By default, all data is together in the body of the table.

``` python
from great_tables import GT, exibble

GT(exibble)
```

| num | char | fctr | date | time | datetime | currency | row | group |
|----|----|----|----|----|----|----|----|----|
| 0.1111 | apricot | one | 2015-01-15 | 13:35 | 2018-01-01 02:22 | 49.95 | row_1 | grp_a |
| 2.222 | banana | two | 2015-02-15 | 14:40 | 2018-02-02 14:33 | 17.95 | row_2 | grp_a |
| 33.33 | coconut | three | 2015-03-15 | 15:45 | 2018-03-03 03:44 | 1.39 | row_3 | grp_a |
| 444.4 | durian | four | 2015-04-15 | 16:50 | 2018-04-04 15:55 | 65100.0 | row_4 | grp_a |
| 5550.0 | None | five | 2015-05-15 | 17:55 | 2018-05-05 04:00 | 1325.81 | row_5 | grp_b |
| None | fig | six | 2015-06-15 | None | 2018-06-06 16:11 | 13.255 | row_6 | grp_b |
| 777000.0 | grapefruit | seven | None | 19:10 | 2018-07-07 05:22 | None | row_7 | grp_b |
| 8880000.0 | honeydew | eight | 2015-08-15 | 20:20 | None | 0.44 | row_8 | grp_b |

The table stub separates row names with a vertical line, and puts group names on their own line.

``` python
GT(exibble).tab_stub(rowname_col="row", groupname_col="group")
```

|       | num       | char       | fctr  | date       | time  | datetime         | currency |
|-------|-----------|------------|-------|------------|-------|------------------|----------|
| grp_a |           |            |       |            |       |                  |          |
| row_1 | 0.1111    | apricot    | one   | 2015-01-15 | 13:35 | 2018-01-01 02:22 | 49.95    |
| row_2 | 2.222     | banana     | two   | 2015-02-15 | 14:40 | 2018-02-02 14:33 | 17.95    |
| row_3 | 33.33     | coconut    | three | 2015-03-15 | 15:45 | 2018-03-03 03:44 | 1.39     |
| row_4 | 444.4     | durian     | four  | 2015-04-15 | 16:50 | 2018-04-04 15:55 | 65100.0  |
| grp_b |           |            |       |            |       |                  |          |
| row_5 | 5550.0    | None       | five  | 2015-05-15 | 17:55 | 2018-05-05 04:00 | 1325.81  |
| row_6 | None      | fig        | six   | 2015-06-15 | None  | 2018-06-06 16:11 | 13.255   |
| row_7 | 777000.0  | grapefruit | seven | None       | 19:10 | 2018-07-07 05:22 | None     |
| row_8 | 8880000.0 | honeydew   | eight | 2015-08-15 | 20:20 | None             | 0.44     |

Passing a list of columns to `rowname_col=` creates a hierarchical stub. Here, the rows are labeled by `"group"` and then `"row"`, and the repeated group values are merged.

``` python
GT(exibble[["group", "row", "num", "char"]]).tab_stub(rowname_col=["group", "row"])
```

|       |       | num       | char       |
|-------|-------|-----------|------------|
| grp_a | row_1 | 0.1111    | apricot    |
|       | row_2 | 2.222     | banana     |
|       | row_3 | 33.33     | coconut    |
|       | row_4 | 444.4     | durian     |
| grp_b | row_5 | 5550.0    | None       |
|       | row_6 | None      | fig        |
|       | row_7 | 777000.0  | grapefruit |
|       | row_8 | 8880000.0 | honeydew   |
