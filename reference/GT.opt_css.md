# GT.opt_css()

Option to add custom CSS for the table.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_options.py#L2069-L2170)

``` python
GT.opt_css(
    css,
    add=True,
    allow_duplicates=False,
)
```

The options of [`tab_options()`](../reference/GT.tab_options.md#great_tables.GT.tab_options) cover most of a table's look, but not everything CSS can do: a hover effect, a rule for a class added by your own HTML, or a change to a part of the table that has no option. The [opt_css()](../reference/GT.opt_css.md#great_tables.GT.opt_css) method adds CSS rules of your own to the table's `<style>` element, after the CSS that Great Tables writes, so a rule of yours wins over a built-in rule that is just as specific.

The rules apply to the whole page the table is in, so they should start with the table's ID (as in `#one .gt_table`), which keeps them from reaching other tables. Without an ID, the table gets a random one each time it's rendered, so set one with `GT(id=)` (or [`with_id()`](../reference/GT.with_id.md#great_tables.GT.with_id)) to have something fixed to write the rules against. Each call adds to the CSS from earlier calls, the same CSS isn't added twice (unless `allow_duplicates=True`), and `add=False` replaces the earlier CSS. The rules are part of the HTML output only, and with `as_raw_html(inline_css=True)` they're inlined like the rest.

To style particular cells, use [`tab_style()`](../reference/GT.tab_style.md#great_tables.GT.tab_style) with [`style.css()`](../reference/style.css.md#great_tables.style.css), which needs no selectors. The User Guide has more on this in [Adding Your Own CSS](../user-guide/table-options.md#adding-your-own-css).

## Parameters

`css: str`  
The CSS to include as part of the rendered table's `<style>` element.

`add: bool = True`  
If `True`, the default, the CSS is added to any already-defined CSS (typically from previous calls of [opt_css()](../reference/GT.opt_css.md#great_tables.GT.opt_css) or `tab_options(table_additional_css=...)`). If this is set to `False`, the CSS provided here will replace any previously-stored CSS.

`allow_duplicates: bool = False`  
When this is `False` (the default), the CSS provided here won't be added (provided that `add=True`) if it is seen in the already-defined CSS.

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Examples

Let's use the [exibble](../reference/data.exibble.md#great_tables.data.exibble) dataset to create a simple, two-column table (keeping only the `num` and `currency` columns). Through use of the [opt_css()](../reference/GT.opt_css.md#great_tables.GT.opt_css) method, we can insert CSS rulesets as a string. We need to ensure that the table ID is set explicitly (we've done so here with the ID value of `"one"`, setting it up with `GT(id=)`).

``` python
from great_tables import GT, data
import polars as pl

exibble_mini = data.pl.exibble.select(["num", "currency"])

(
    GT(exibble_mini, id="one")
    .fmt_currency(columns="currency", currency="HKD")
    .fmt_scientific(columns="num")
    .opt_css(
        css='''
        #one .gt_table {
          background-color: skyblue;
        }
        #one .gt_row {
          padding: 20px 30px;
        }
        #one .gt_col_heading {
          text-align: center !important;
        }
        '''
    )
)
```

| num         | currency      |
|-------------|---------------|
| 1.11 × 10⁻¹ | HK\$49.95     |
| 2.22        | HK\$17.95     |
| 3.33 × 10¹  | HK\$1.39      |
| 4.44 × 10²  | HK\$65,100.00 |
| 5.55 × 10³  | HK\$1,325.81  |
| None        | HK\$13.26     |
| 7.77 × 10⁵  | None          |
| 8.88 × 10⁶  | HK\$0.44      |
