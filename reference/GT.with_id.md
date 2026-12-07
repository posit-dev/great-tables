# GT.with_id()

Set the id for this table.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_modify_rows.py#L274-L314)

``` python
GT.with_id(id=None)
```

In HTML output, every table is wrapped in an element with an ID, and the table's CSS is scoped to that ID so that the styles of one table don't leak into others on the same page. By default, the ID is a random string that changes each time the table is rendered. A fixed ID is useful when you need to refer to the table yourself: from your own CSS or JavaScript, in a link to the table, or in tests that compare HTML output.

With `with_id("my-table")`, the table is wrapped in `<div id="my-table">` and its CSS rules start with `#my-table`. Each table on a page should have its own ID. Calling [with_id()](../reference/GT.with_id.md#great_tables.GT.with_id) with no argument returns to a random ID.

This is a shortcut for the `table_id=` option of [`tab_options()`](../reference/GT.tab_options.md#great_tables.GT.tab_options), and the same as the `id=` argument of [GT()](../reference/GT.md#great_tables.GT). To write your own CSS for the table, see [`opt_css()`](../reference/GT.opt_css.md#great_tables.GT.opt_css), and for a random ID of your own, [`random_id()`](../reference/random_id.md#great_tables.random_id).

## Parameters

`id: str | None = None`  
By default (with `None`) the table ID will be a random, ten-letter string as generated through internal use of the [random_id()](../reference/random_id.md#great_tables.random_id) function. A custom table ID can be used here by providing a string.

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Examples

The use of [with_id](../reference/GT.with_id.md#great_tables.GT.with_id) is straightforward--simply pass a string to `id=` to set the table ID:

``` python
from great_tables import GT, exibble

GT(exibble).with_id("your-table-id")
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
