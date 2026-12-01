import polars as pl

from great_tables import GT, data, loc, nanoplot_options, style, vals

HOURS = range(11, 23)

# Each pizza sold is a row, and the pizzas of an order share its `id`
pizzas = data.pl.pizzaplace.with_columns(
    date=pl.col("date").str.to_date(),
    hour=pl.col("time").str.slice(0, 2).cast(pl.Int32),
).with_columns(weekday=pl.col("date").dt.weekday(), day=pl.col("date").dt.strftime("%A"))

# The orders in each hour of each day of the week, as an average over the days it was open
hourly = (
    pizzas.group_by("weekday", "hour")
    .agg(orders_in_hour=pl.col("id").n_unique() / pl.col("date").n_unique())
    .pivot(on="hour", index="weekday", values="orders_in_hour", sort_columns=True)
    .select("weekday", by_hour=pl.concat_list(pl.col(str(h)).fill_null(0) for h in HOURS))
)

week = (
    pizzas.group_by("weekday", "day")
    .agg(
        days=pl.col("date").n_unique(),
        orders=pl.col("id").n_unique(),
        pizzas=pl.len(),
        sales=pl.col("price").sum(),
    )
    .with_columns(average=pl.col("sales") / pl.col("orders"))
    .join(hourly, on="weekday")
    .sort("weekday")
    .drop("weekday")
)

week_table = (
    GT(week, rowname_col="day")
    .tab_header(
        title="When a Pizza Place Is Busiest",
        subtitle="A year of orders at a pizza place, by the day of the week, in 2015",
    )
    .cols_label(
        days="Days open",
        orders="Orders",
        pizzas="Pizzas",
        sales="Sales, $",
        average="Average order, $",
        by_hour="Orders an hour, 11:00 to 23:00",
    )
    .fmt_integer(columns=["days", "orders", "pizzas", "sales"])
    .fmt_number(columns="average", decimals=2)
    .fmt_nanoplot(
        columns="by_hour",
        plot_type="bar",
        # The same scale on every row, so the bars compare across the week
        autoscale=True,
        plot_height="2.5em",
        options=nanoplot_options(data_bar_fill_color="#C8553D", data_bar_stroke_color="#8A3324"),
    )
    # The year's totals (an average of the averages would be wrong, so that one is left blank)
    .grand_summary_rows(
        fns={"The year": pl.col("days", "orders", "pizzas", "sales").sum()},
        fmt=vals.fmt_integer,
        missing_text="",
    )
    .tab_style(style=style.text(weight="bold"), locations=loc.grand_summary())
    .tab_source_note(
        source_note="Each bar is the average number of orders in an hour, over the days of that "
        "kind the place was open."
    )
    .tab_source_note(source_note="Source: the pizzaplace dataset.")
)

week_table
