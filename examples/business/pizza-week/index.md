# When a Pizza Place Is Busiest

| When a Pizza Place Is Busiest |  |  |  |  |  |  |
|----|----|----|----|----|----|----|
| A year of orders at a pizza place, by the day of the week, in 2015 |  |  |  |  |  |  |
|  | Days open | Orders | Pizzas | Sales, \$ | Average order, \$ | Orders an hour, 11:00 to 23:00 |
| Monday | 48 | 2,794 | 6,485 | 107,330 | 38.41 | 8.4204.718.296.903.874.005.156.606.314.903.702.911.71 |
| Tuesday | 52 | 2,973 | 6,895 | 114,134 | 38.39 | 8.4203.628.107.134.003.755.676.065.795.274.282.732.08 |
| Wednesday | 52 | 3,024 | 6,946 | 114,408 | 37.83 | 8.4204.628.087.333.944.124.986.606.444.583.782.842.06 |
| Thursday | 52 | 3,239 | 7,478 | 123,528 | 38.14 | 8.4204.288.358.424.574.385.567.236.945.194.172.381.71 |
| Friday | 50 | 3,538 | 8,242 | 136,074 | 38.46 | 8.4203.848.308.264.423.805.386.887.746.946.385.363.67 |
| Saturday | 52 | 3,158 | 7,493 | 123,182 | 39.01 | 8.4202.184.355.004.414.525.656.257.467.136.315.203.00 |
| Sunday | 52 | 2,624 | 6,035 | 99,204 | 37.81 | 8.4202.264.045.024.284.355.356.196.355.403.943.001.84 |
| The year | 358 | 21,350 | 49,574 | 817,860 |  |  |
| Each bar is the average number of orders in an hour, over the days of that kind the place was open. |  |  |  |  |  |  |
| Source: the pizzaplace dataset. |  |  |  |  |  |  |

------------------------------------------------------------------------

## About the data

The [pizzaplace](../../../reference/data.pizzaplace.md#great_tables.data.pizzaplace) dataset has every pizza sold at a pizza place in 2015, nearly 50,000 of them, with the order each was part of, its time, its size and its price. Friday is the busiest day and Sunday the quietest, but an order comes to about \$38 whatever the day. On weekdays the orders peak at lunch, from 12:00 to 14:00, and again in the early evening. Weekends have no lunch rush, and on Fridays and Saturdays the evening runs late.

## How it's built

The table uses Polars.

1.  **Orders are counted, not pizzas.** The pizzas of one order share its `id`, so `n_unique()` on it counts the orders, while `len()` counts the pizzas. Dividing the sales by the orders gives the average order.
2.  **Each day gets a list of hourly averages.** The orders in each hour of each weekday are divided by the number of those weekdays the place was open, then `pivot()` and `concat_list()` gather the twelve hours, from 11:00 to 23:00, into one list a row (an hour with no orders on that day of the week counts as 0).
3.  **The bars share a scale.** [fmt_nanoplot()](../../../reference/GT.fmt_nanoplot.md#great_tables.GT.fmt_nanoplot) draws each list as bars, and `autoscale=True` puts every row on the same scale, so Friday evening's bars stand taller than Sunday's.
4.  **A grand summary row adds up the year.** [grand_summary_rows()](../../../reference/GT.grand_summary_rows.md#great_tables.GT.grand_summary_rows) sums the days, orders, pizzas and sales. The average order and the plots are left blank (with `missing_text=""`), since an average of the averages would be wrong, and [text()](../../../reference/style.text.md#great_tables.style.text) sets the row in bold.

## The code

``` python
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
```

## API used

- [tab_header()](../../../reference/GT.tab_header.md#great_tables.GT.tab_header), [cols_label()](../../../reference/GT.cols_label.md#great_tables.GT.cols_label), [tab_source_note()](../../../reference/GT.tab_source_note.md#great_tables.GT.tab_source_note)
- [fmt_integer()](../../../reference/GT.fmt_integer.md#great_tables.GT.fmt_integer), [fmt_number()](../../../reference/GT.fmt_number.md#great_tables.GT.fmt_number)
- [fmt_nanoplot()](../../../reference/GT.fmt_nanoplot.md#great_tables.GT.fmt_nanoplot) with [nanoplot_options()](../../../reference/nanoplot_options.md#great_tables.nanoplot_options)
- [grand_summary_rows()](../../../reference/GT.grand_summary_rows.md#great_tables.GT.grand_summary_rows) with [fmt_integer()](../../../reference/vals.fmt_integer.md#great_tables.vals.fmt_integer)
- [tab_style()](../../../reference/GT.tab_style.md#great_tables.GT.tab_style) with [text()](../../../reference/style.text.md#great_tables.style.text), at [grand_summary()](../../../reference/loc.grand_summary.md#great_tables.loc.grand_summary)

See also the User Guide on [nanoplots](../../../user-guide/nanoplots.md) and [summary rows](../../../user-guide/summary-rows.md).
