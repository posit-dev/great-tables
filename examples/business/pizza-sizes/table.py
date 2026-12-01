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
    .sub_missing(missing_text="—")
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
