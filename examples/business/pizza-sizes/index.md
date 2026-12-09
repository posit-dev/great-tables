# The Pizza Place's Best Sellers

*\[Rich HTML output --- view on the documentation site\]*

# About the data

The [pizzaplace](../../../reference/data.pizzaplace.md#great_tables.data.pizzaplace) dataset has every pizza sold at a pizza place in 2015, each with its name, its
kind (classic, chicken, supreme or veggie), its size and its price. The best sellers don't share a
favorite size: the Hawaiian sold best as a small, the Thai Chicken and the Mexicana mostly as
larges, and the Four Cheese wasn't sold as a small at all.

# How it's built

The table uses Pandas.

1.  **The best sellers are picked in two steps.** `groupby().size()` counts each pizza's sales,
    and sorting them before `groupby("type").head(3)` keeps the top three of each kind.
2.  **The sizes are pivoted into columns.** `pivot_table()` counts the sales of each pizza in each
    size, and dividing each row by its total gives the shares. Both are joined on with a prefix,
    as `n_S` and `pct_S`, so the columns of each size can be found by name.
3.  **The counts and shares are merged.** [cols\_merge\_n\_pct()](../../../reference/GT.cols_merge_n_pct.md#great_tables.GT.cols_merge_n_pct) puts each count and its share
    in one cell, like `992 (41%)`, so there's one column for each size rather than two.
4.  **The best size is in bold, not in a color.** `idxmax()` finds the size each pizza sold the
    most in, and a [tab\_style()](../../../reference/GT.tab_style.md#great_tables.GT.tab_style) for each size, with [text()](../../../reference/style.text.md#great_tables.style.text), bolds those rows\' cells
    in that size's column. A source note says what the bold means.
5.  **The prices become a range.** [fmt\_currency()](../../../reference/GT.fmt_currency.md#great_tables.GT.fmt_currency) formats the cheapest and the dearest
    price, and [cols\_merge\_range()](../../../reference/GT.cols_merge_range.md#great_tables.GT.cols_merge_range) joins them with a dash, like `$12.75-$20.75`.
6.  **Missing sizes and stripes.** [sub\_missing()](../../../reference/GT.sub_missing.md#great_tables.GT.sub_missing) shows the Four Cheese's small as a dash,
    and [opt\_row\_striping()](../../../reference/GT.opt_row_striping.md#great_tables.GT.opt_row_striping) shades every other row, in light mode and in dark.

# The code

```python
from great_tables import GT, data, loc, style

SIZES = ["S", "M", "L"]

# The words the pizzas' names are shortened to
WORDS = {"bbq": "BBQ", "ckn": "Chicken", "cali": "California", "dlx": "Deluxe",
         "ital": "Italian", "supr": "Supreme", "veg": "Vegetables"}  # fmt: skip

pizzas = data.pd.pizzaplace

# The three best sellers of each kind
sold = pizzas.groupby(["type", "name"]).size().rename("sold").reset_index()
best = sold.sort_values("sold", ascending=False).groupby("type").head(3)

# How many of each were sold in each size, and that size's share of them
by_size = (
    pizzas[pizzas["name"].isin(best["name"])]
    .pivot_table(index="name", columns="size", values="id", aggfunc="count")
    .loc[:, SIZES]
)
shares = by_size.div(by_size.sum(axis=1), axis=0)
# The prices of the smallest and largest sizes each pizza came in
prices = pizzas.groupby("name")["price"].agg(["min", "max"])

sellers = (
    best.join(by_size.add_prefix("n_"), on="name")
    .join(shares.add_prefix("pct_"), on="name")
    .join(prices.add_prefix("price_"), on="name")
    .assign(
        pizza=lambda df: df["name"].map(
            lambda name: " ".join(WORDS.get(w) or w.capitalize() for w in name.split("_"))
        ),
        type=lambda df: df["type"].str.capitalize(),
        # The size each pizza sold the most in
        most=lambda df: df["name"].map(shares.idxmax(axis=1)),
    )
    .sort_values(["type", "sold"], ascending=[True, False])
    .drop(columns="name")
    .reset_index(drop=True)
)

sizes_table = (
    GT(sellers, rowname_col="pizza", groupname_col="type")
    .tab_header(
        title="The Pizza Place's Best Sellers",
        subtitle="The top three pizzas of each kind in 2015, and the sizes they were sold in",
    )
    .tab_spanner(label="Sold in each size", columns=[f"n_{size}" for size in SIZES])
    .cols_label(
        sold="Sold",
        n_S="Small",
        n_M="Medium",
        n_L="Large",
        price_min="Price, smallest to largest",
    )
    .fmt_integer(columns=["sold", "n_S", "n_M", "n_L"])
    .fmt_percent(columns=["pct_S", "pct_M", "pct_L"], decimals=0)
    .fmt_currency(columns=["price_min", "price_max"])
    .cols_merge_range(col_begin="price_min", col_end="price_max")
    .sub_missing(missing_text="--")
    .cols_hide(columns="most")
    .opt_row_striping()
    .tab_source_note(source_note="Bold marks the size each pizza sold the most in.")
    .tab_source_note(source_note="Source: the pizzaplace dataset.")
)

# Each pizza's count and share in a size are merged into one cell, like "992 (41%)", and the
# size it sold the most in is set in bold
for size in SIZES:
    sizes_table = sizes_table.cols_merge_n_pct(col_n=f"n_{size}", col_pct=f"pct_{size}").tab_style(
        style=style.text(weight="bold"),
        locations=loc.body(
            columns=f"n_{size}", rows=sellers.index[sellers["most"] == size].tolist()
        ),
    )

sizes_table
```

# API used

* [tab\_header()](../../../reference/GT.tab_header.md#great_tables.GT.tab_header), [tab\_spanner()](../../../reference/GT.tab_spanner.md#great_tables.GT.tab_spanner), [cols\_label()](../../../reference/GT.cols_label.md#great_tables.GT.cols_label), [cols\_hide()](../../../reference/GT.cols_hide.md#great_tables.GT.cols_hide),
  [tab\_source\_note()](../../../reference/GT.tab_source_note.md#great_tables.GT.tab_source_note)
* [fmt\_integer()](../../../reference/GT.fmt_integer.md#great_tables.GT.fmt_integer), [fmt\_percent()](../../../reference/GT.fmt_percent.md#great_tables.GT.fmt_percent), [fmt\_currency()](../../../reference/GT.fmt_currency.md#great_tables.GT.fmt_currency), [sub\_missing()](../../../reference/GT.sub_missing.md#great_tables.GT.sub_missing)
* [cols\_merge\_n\_pct()](../../../reference/GT.cols_merge_n_pct.md#great_tables.GT.cols_merge_n_pct), [cols\_merge\_range()](../../../reference/GT.cols_merge_range.md#great_tables.GT.cols_merge_range)
* [tab\_style()](../../../reference/GT.tab_style.md#great_tables.GT.tab_style) with [text()](../../../reference/style.text.md#great_tables.style.text), at [body()](../../../reference/loc.body.md#great_tables.loc.body)
* [opt\_row\_striping()](../../../reference/GT.opt_row_striping.md#great_tables.GT.opt_row_striping)

See also the User Guide on [merging columns](../../../user-guide/merging-columns.md),
[styling the table body](../../../user-guide/styling-the-table-body.md) and
[substituting values](../../../user-guide/substituting-values.md).
