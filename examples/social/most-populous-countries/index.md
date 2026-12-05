# The World's Most Populous Countries

| The World's Most Populous Countries |  |  |  |  |  |
|----|----|----|----|----|----|
| The ten largest in 2025, and how each has grown since 1960 |  |  |  |  |  |
|  | Country | Population | Share of the world | Growth since 1960 | 1960 to 2025 |
| 1 | India India | 1.46B | 17.9% | 3.4× | 6.341.001.001.021.051.071.101.121.151.171.201.221.251.281.311.341.371.401.441.471.501.541.581.611.651.691.731.771.811.861.901.941.982.032.072.112.162.202.252.292.342.382.432.472.522.562.612.652.692.732.772.812.852.892.932.973.013.053.083.123.153.193.223.243.273.303.333.36 |
| 2 | China China | 1.41B | 17.2% | 2.1× | 6.340.991.000.991.001.021.051.071.101.131.161.191.231.261.291.321.351.371.401.411.431.451.471.491.511.531.551.581.601.631.651.681.701.731.751.771.791.811.831.841.861.881.891.911.921.931.941.951.971.981.992.002.012.022.032.042.062.072.082.092.102.112.122.122.122.112.112.11 |
| 3 | United States United States | 342M | 4.2% | 1.9× | 6.341.001.001.021.031.051.061.081.091.101.111.121.131.151.161.171.181.201.211.221.231.251.261.271.281.291.311.321.331.341.351.371.381.401.421.441.461.471.491.511.531.541.561.581.591.611.621.641.651.671.681.701.711.731.741.751.771.781.801.811.821.831.841.841.851.861.881.89 |
| 4 | Indonesia Indonesia | 286M | 3.5% | 3.2× | 6.341.001.001.031.061.091.121.151.181.211.241.271.311.351.381.421.461.491.531.571.611.651.691.731.771.811.851.891.931.972.002.042.082.122.152.192.232.262.302.342.382.412.452.482.522.552.582.612.652.682.722.752.792.832.862.902.932.973.003.033.063.093.113.133.163.183.213.24 |
| 5 | Pakistan Pakistan | 255M | 3.1% | 5.6× | 6.341.001.001.031.051.081.111.141.171.211.241.281.321.351.391.431.471.521.571.621.671.731.801.881.952.022.082.152.222.302.382.462.542.632.702.782.862.943.033.123.213.293.393.483.573.663.753.843.934.044.154.254.364.464.544.624.694.754.824.884.965.055.145.245.335.415.505.58 |
| 6 | Nigeria Nigeria | 238M | 2.9% | 5.3× | 6.341.001.001.021.041.061.091.111.141.161.191.211.241.271.301.331.371.411.451.491.541.591.641.691.741.791.831.881.941.992.042.102.162.212.272.332.402.462.522.592.662.732.812.882.963.053.133.223.313.403.503.603.703.803.914.024.134.234.344.444.554.654.754.854.955.065.165.27 |
| 7 | Brazil Brazil | 213M | 2.6% | 2.9× | 6.341.001.001.031.061.091.131.161.191.221.251.291.321.351.381.421.451.491.521.561.601.641.671.711.751.791.831.871.911.951.992.022.062.102.132.172.202.232.272.302.342.372.402.442.472.502.522.552.582.602.632.652.682.702.722.742.762.792.812.832.852.872.882.892.912.922.932.94 |
| 8 | Bangladesh Bangladesh | 176M | 2.1% | 3.4× | 6.341.001.001.031.061.091.121.161.191.231.261.301.331.361.381.421.461.501.541.581.621.661.701.741.791.841.891.931.982.032.072.112.152.202.242.282.322.372.412.452.502.552.602.642.682.722.762.792.822.862.882.912.942.962.993.023.053.083.103.133.163.183.213.233.273.313.353.39 |
| 9 | Russian Federation Russian Federation | 144M | 1.8% | 1.2× | 6.341.001.001.011.021.031.051.061.061.071.081.081.091.091.101.111.111.121.131.141.141.151.161.171.171.181.191.201.211.221.221.231.231.241.241.241.241.241.241.231.231.231.221.221.211.211.201.201.191.191.191.191.191.191.201.201.201.211.211.211.211.211.211.211.201.201.201.20 |
| 10 | Ethiopia Ethiopia | 135M | 1.7% | 6.3× | 6.341.001.001.021.051.081.111.141.171.201.231.271.301.341.371.411.451.481.521.551.581.601.611.651.721.771.811.861.921.992.072.152.232.332.432.512.602.692.782.872.963.063.153.253.353.453.563.673.783.894.004.124.244.364.484.604.734.864.995.135.275.415.565.715.876.026.186.34 |
| The plots show each population as a multiple of its size in 1960, all on the same scale. |  |  |  |  |  |
| Source: the countrypops dataset, from the World Bank. |  |  |  |  |  |

------------------------------------------------------------------------

## About the data

The [countrypops](../../../reference/data.countrypops.md#great_tables.data.countrypops) dataset has the population of 215 countries in every year from 1960 to 2025, from the World Bank. India passed China in 2021, and China's population has fallen since. Some of the other eight have grown far faster: Pakistan and Nigeria are more than five times their size in 1960 and Ethiopia six times, while Russia's population peaked in 1992 and is smaller now.

## How it's built

The table uses Pandas.

1.  **The table is computed in a few lines.** `nlargest()` picks the ten countries, and `assign()` adds their rank, their share of the total for 2025 and their growth since 1960, which `map()` looks up from a Series of the 1960 populations indexed by country code.
2.  **A list in each cell holds a whole history.** `groupby().agg(list)` gives each country its 66 yearly populations as one list, each divided by the 1960 value, and `map()` puts it in a column of the table.
3.  **The plots share a scale.** By default, each nanoplot spans its own values, so every line would look alike. `expand_y=` widens every row to the same range, from 1 (no growth) to the largest growth, so the steeper lines are the faster-growing countries.
4.  **Codes become flags.** [fmt_flag()](../../../reference/GT.fmt_flag.md#great_tables.GT.fmt_flag) turns the two-letter codes into flag icons, and [cols_merge()](../../../reference/GT.cols_merge.md#great_tables.GT.cols_merge) puts the name beside each flag.
5.  **Large numbers are made compact.** [fmt_number()](../../../reference/GT.fmt_number.md#great_tables.GT.fmt_number) with `compact=True` and `n_sigfig=3` writes 1,463,865,525 as `1.46B`, and a `pattern=` adds the `×` to the growth.

## The code

``` python
from great_tables import GT, data, nanoplot_options

pops = data.pd.countrypops
in_1960 = pops[pops["year"] == 1960].set_index("country_code_3")["population"]
in_2025 = pops[pops["year"] == 2025]

# Each country's population in every year as a multiple of its population in 1960, as one list
# for the nanoplot
histories = (
    pops.assign(growth=pops["population"] / pops["country_code_3"].map(in_1960))
    .sort_values("year")
    .groupby("country_code_3")["growth"]
    .agg(list)
)

top_ten = (
    in_2025.nlargest(10, "population")
    .assign(
        rank=range(1, 11),
        share=lambda df: df["population"] / in_2025["population"].sum(),
        growth=lambda df: df["population"] / df["country_code_3"].map(in_1960),
        history=lambda df: df["country_code_3"].map(histories),
    )
    .loc[:, ["rank", "country_code_2", "country_name", "population", "share", "growth", "history"]]
)

countries_table = (
    GT(top_ten)
    .tab_header(
        title="The World's Most Populous Countries",
        subtitle="The ten largest in 2025, and how each has grown since 1960",
    )
    .cols_label(
        rank="",
        country_code_2="Country",
        population="Population",
        share="Share of the world",
        growth="Growth since 1960",
        history="1960 to 2025",
    )
    .fmt_flag(columns="country_code_2")
    .cols_merge(columns=["country_code_2", "country_name"], pattern="{0} {1}")
    .fmt_number(columns="population", compact=True, n_sigfig=3)
    .fmt_percent(columns="share", decimals=1)
    .fmt_number(columns="growth", decimals=1, pattern="{x}×")
    .fmt_nanoplot(
        columns="history",
        plot_type="line",
        # The same range on every row, from no growth to the most
        expand_y=[1, top_ten["growth"].max()],
        options=nanoplot_options(
            show_data_points=False,
            data_area_fill_color="#9BB7D4",
            data_line_stroke_color="#3A5F8A",
        ),
    )
    .cols_align(align="left", columns="country_code_2")
    .tab_source_note(
        source_note="The plots show each population as a multiple of its size in 1960, all on "
        "the same scale."
    )
    .tab_source_note(source_note="Source: the countrypops dataset, from the World Bank.")
)

countries_table
```

## API used

- [tab_header()](../../../reference/GT.tab_header.md#great_tables.GT.tab_header), [cols_label()](../../../reference/GT.cols_label.md#great_tables.GT.cols_label), [cols_align()](../../../reference/GT.cols_align.md#great_tables.GT.cols_align), [tab_source_note()](../../../reference/GT.tab_source_note.md#great_tables.GT.tab_source_note)
- [fmt_flag()](../../../reference/GT.fmt_flag.md#great_tables.GT.fmt_flag), [fmt_number()](../../../reference/GT.fmt_number.md#great_tables.GT.fmt_number), [fmt_percent()](../../../reference/GT.fmt_percent.md#great_tables.GT.fmt_percent)
- [fmt_nanoplot()](../../../reference/GT.fmt_nanoplot.md#great_tables.GT.fmt_nanoplot) with [nanoplot_options()](../../../reference/nanoplot_options.md#great_tables.nanoplot_options)
- [cols_merge()](../../../reference/GT.cols_merge.md#great_tables.GT.cols_merge)

See also the User Guide on [nanoplots](../../../user-guide/nanoplots.md), [formatting values](../../../user-guide/formatting-values.md) and [merging columns](../../../user-guide/merging-columns.md).
