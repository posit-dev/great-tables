# GT.row_group_order()

Set the order of the row groups.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_modify_rows.py#L27-L85)

``` python
GT.row_group_order(groups)
```

When a table has row groups (set with `groupname_col=` in [GT()](../reference/GT.md#great_tables.GT) or with [`tab_stub()`](../reference/GT.tab_stub.md#great_tables.GT.tab_stub)), the groups appear in the order their first rows have in the data. That order is often an accident of how the data was put together, while the table may need a meaningful one: the most important group first, or regions in their usual order. With [row_group_order()](../reference/GT.row_group_order.md#great_tables.GT.row_group_order), you can put the groups in any order you like, without sorting the data itself.

The `groups=` list gives the row group IDs, which are the values of the `groupname_col=` column, in the order the groups should appear. The list doesn't need to name every group: with the groups `"a"`, `"b"` and `"c"`, `row_group_order(["c", "a"])` gives the order `"c"`, `"a"`, `"b"`, since groups that aren't in the list follow the listed ones in the order they had before. The rows within each group keep their order. Every name in the list must be an existing group ID, and the table must have row groups to begin with.

Row group labels can be styled with [`tab_style()`](../reference/GT.tab_style.md#great_tables.GT.tab_style) and [`loc.row_groups()`](../reference/loc.row_groups.md#great_tables.loc.row_groups). The User Guide has more on this in [Ordering Row Groups](../user-guide/header-footer-stub.md#ordering-row-groups).

## Parameters

`groups: RowGroups`  
A list of row group IDs (the values of the `groupname_col=` column), in the order they should appear. Groups that aren't in the list follow the listed ones, in the order they had before.

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Examples

In this piece of the [exibble](../reference/data.exibble.md#great_tables.data.exibble) dataset, the `"grp_a"` rows come first, so that group is shown first.

``` python
from great_tables import GT, data

exibble_mini = data.pl.exibble.select("num", "char", "row", "group")

GT(exibble_mini, rowname_col="row", groupname_col="group")
```

|       | num       | char       |
|-------|-----------|------------|
| grp_a |           |            |
| row_1 | 0.1111    | apricot    |
| row_2 | 2.222     | banana     |
| row_3 | 33.33     | coconut    |
| row_4 | 444.4     | durian     |
| grp_b |           |            |
| row_5 | 5550.0    | None       |
| row_6 | None      | fig        |
| row_7 | 777000.0  | grapefruit |
| row_8 | 8880000.0 | honeydew   |

Giving [row_group_order()](../reference/GT.row_group_order.md#great_tables.GT.row_group_order) a list of the groups puts `"grp_b"` first.

``` python
(
    GT(exibble_mini, rowname_col="row", groupname_col="group")
    .row_group_order(["grp_b", "grp_a"])
)
```

|       | num       | char       |
|-------|-----------|------------|
| grp_b |           |            |
| row_5 | 5550.0    | None       |
| row_6 | None      | fig        |
| row_7 | 777000.0  | grapefruit |
| row_8 | 8880000.0 | honeydew   |
| grp_a |           |            |
| row_1 | 0.1111    | apricot    |
| row_2 | 2.222     | banana     |
| row_3 | 33.33     | coconut    |
| row_4 | 444.4     | durian     |
