# Column Labels

Column labels are the primary way readers identify what data each column contains. Raw DataFrame column names are often abbreviated, inconsistently cased, or full of underscores. Presentation-ready column labels are one of the highest-impact improvements you can make to a table, and they require very little effort.

Beyond simple labels, **Great Tables** lets you group related columns together under spanner labels, reorder columns for clarity, and customize label text with rich formatting. This page walks through each of these capabilities.

## Working with Column Data

The table's **Column Labels** part contains, at a minimum, columns and their *column labels*. The last example had a single column: `population`. Just as in the **Stub**, we can create groupings called *spanner labels* that encompass one or more columns.

To better demonstrate how **Column Labels** work and are displayed, let's use an input data table with more columns. In this case, that input table will be made from [gibraltar](../reference/data.gibraltar.md#great_tables.data.gibraltar), which has weather observations from the Gibraltar Airport Station. We'll keep these of its columns:

- `temp`: the air temperature in degrees Celsius (°C)
- `humidity`: the relative humidity, as a value between `0` and `1`
- `wind_speed`: the wind speed in meters per second (m s−1)
- `pressure`: the atmospheric pressure in hectopascals (hPa)
- `date`, `time`: the date and time of the observation

The date and time columns are placed last here, so that we can move them later on.

``` python
from great_tables import GT, data, html

gibraltar_mini = data.pl.gibraltar.head(10).select(
    "temp", "humidity", "wind_speed", "pressure", "date", "time"
)

gibraltar_mini
```

shape: (10, 6)

| temp | humidity | wind_speed | pressure | date         | time    |
|------|----------|------------|----------|--------------|---------|
| f64  | f64      | f64        | f64      | str          | str     |
| 18.9 | 0.68     | 6.7        | 1015.2   | "2023-05-01" | "00:20" |
| 18.9 | 0.73     | 7.2        | 1015.2   | "2023-05-01" | "00:50" |
| 17.8 | 0.77     | 6.7        | 1014.6   | "2023-05-01" | "01:20" |
| 18.9 | 0.73     | 6.7        | 1014.6   | "2023-05-01" | "01:50" |
| 18.9 | 0.68     | 6.7        | 1014.6   | "2023-05-01" | "02:20" |
| 17.8 | 0.73     | 6.7        | 1014.6   | "2023-05-01" | "02:50" |
| 17.8 | 0.73     | 7.2        | 1014.6   | "2023-05-01" | "03:20" |
| 17.8 | 0.73     | 6.3        | 1013.5   | "2023-05-01" | "03:50" |
| 18.9 | 0.64     | 4.0        | 1014.6   | "2023-05-01" | "04:20" |
| 18.9 | 0.64     | 3.1        | 1014.6   | "2023-05-01" | "04:50" |

This ten-row subset of the Gibraltar weather dataset has both measurement and time columns, making it a good candidate for organizing with column spanners.

## Adding Column Spanners

Column spanners are most useful when you have a logical grouping of columns and want the reader to grasp the table's structure at a glance. For example, grouping all measurement columns under "Measurement" and all date-related columns under "Time" immediately communicates the two-part nature of the data. Spanners work especially well in wide tables where the column count might otherwise feel overwhelming.

Let's organize the time information under a `Time` *spanner label*, and put the other columns under a `Measurement` *spanner label*. We can do this with the [tab_spanner()](../reference/GT.tab_spanner.md#great_tables.GT.tab_spanner) method.

``` python
gt_gibraltar = (
    GT(gibraltar_mini)
    .tab_header(
        title="Weather at Gibraltar Airport",
        subtitle="Observations from the early hours of May 1, 2023"
    )
    .tab_spanner(
        label="Time",
        columns=["date", "time"]
    )
    .tab_spanner(
        label="Measurement",
        columns=["temp", "humidity", "wind_speed", "pressure"]
    )
)

gt_gibraltar
```

| Weather at Gibraltar Airport |  |  |  |  |  |
|----|----|----|----|----|----|
| Observations from the early hours of May 1, 2023 |  |  |  |  |  |
| Measurement |  |  |  | Time |  |
| temp | humidity | wind_speed | pressure | date | time |
| 18.9 | 0.68 | 6.7 | 1015.2 | 2023-05-01 | 00:20 |
| 18.9 | 0.73 | 7.2 | 1015.2 | 2023-05-01 | 00:50 |
| 17.8 | 0.77 | 6.7 | 1014.6 | 2023-05-01 | 01:20 |
| 18.9 | 0.73 | 6.7 | 1014.6 | 2023-05-01 | 01:50 |
| 18.9 | 0.68 | 6.7 | 1014.6 | 2023-05-01 | 02:20 |
| 17.8 | 0.73 | 6.7 | 1014.6 | 2023-05-01 | 02:50 |
| 17.8 | 0.73 | 7.2 | 1014.6 | 2023-05-01 | 03:20 |
| 17.8 | 0.73 | 6.3 | 1013.5 | 2023-05-01 | 03:50 |
| 18.9 | 0.64 | 4.0 | 1014.6 | 2023-05-01 | 04:20 |
| 18.9 | 0.64 | 3.1 | 1014.6 | 2023-05-01 | 04:50 |

## Making Spanners from Column Names

Sometimes the grouping is already part of the column names, as with `population_1996` and `density_1996` in the [towny](../reference/data.towny.md#great_tables.data.towny) dataset. The [tab_spanner_delim()](../reference/GT.tab_spanner_delim.md#great_tables.GT.tab_spanner_delim) method splits column names at a delimiter, turning the first part into a spanner label and the rest into the column label.

``` python
towny_mini = data.pl.towny.head(5).select(
    "name", "population_1996", "population_2021", "density_1996", "density_2021"
)

gt_towny = GT(towny_mini, rowname_col="name").tab_spanner_delim(delim="_")

gt_towny
```

|                     | population |        | density |         |
|---------------------|------------|--------|---------|---------|
|                     | 1996       | 2021   | 1996    | 2021    |
| Addington Highlands | 2429       | 2534   | 1.88    | 1.96    |
| Adelaide Metcalfe   | 3128       | 3011   | 9.45    | 9.09    |
| Adjala-Tosorontio   | 9359       | 10989  | 25.19   | 29.58   |
| Admaston/Bromley    | 2837       | 2995   | 5.46    | 5.76    |
| Ajax                | 64430      | 126666 | 966.84  | 1900.75 |

The spanner labels come straight from the column names, so they're lowercase. The [tab_spanner_label_with()](../reference/GT.tab_spanner_label_with.md#great_tables.GT.tab_spanner_label_with) method relabels spanners with a function, here `str.title`:

``` python
gt_towny.tab_spanner_label_with(fn=str.title)
```

|                     | Population |        | Density |         |
|---------------------|------------|--------|---------|---------|
|                     | 1996       | 2021   | 1996    | 2021    |
| Addington Highlands | 2429       | 2534   | 1.88    | 1.96    |
| Adelaide Metcalfe   | 3128       | 3011   | 9.45    | 9.09    |
| Adjala-Tosorontio   | 9359       | 10989  | 25.19   | 29.58   |
| Admaston/Bromley    | 2837       | 2995   | 5.46    | 5.76    |
| Ajax                | 64430      | 126666 | 966.84  | 1900.75 |

The function can be limited to some of the spanners, by spanner ID (with `spanners=`) or by level (with `levels=`). Relabeling doesn't change spanner IDs (here, the original `"population"` and `"density"` labels), so methods like [tab_style()](../reference/GT.tab_style.md#great_tables.GT.tab_style) and [rm_spanners()](../reference/GT.rm_spanners.md#great_tables.GT.rm_spanners) still target the spanners by those IDs. To relabel column labels with a function instead, use [cols_label_with()](../reference/GT.cols_label_with.md#great_tables.GT.cols_label_with).

## Moving and Relabeling Columns

We can do two more things to make this presentable:

- move the `Time` columns to the beginning of the series (using [cols_move_to_start()](../reference/GT.cols_move_to_start.md#great_tables.GT.cols_move_to_start))
- customize the column labels so that they are more descriptive (using [cols_label()](../reference/GT.cols_label.md#great_tables.GT.cols_label))

Let's do both of these things in the next example:

``` python
(
    gt_gibraltar
    .cols_move_to_start(columns=["date", "time"])
    .cols_label(
        date="Date",
        time="Time",
        temp=html("Temp,<br>&deg;C"),
        humidity="Humidity",
        wind_speed=html("Wind,<br>m s<sup>&minus;1</sup>"),
        pressure=html("Pressure,<br>hPa")
    )
)
```

[TABLE]

Column order matters because readers scan left to right. Placing the most important or identifying columns first improves usability. In many tables, time or context columns work well on the left, with measurements and results on the right. This mirrors how people naturally ask questions about data: "when and where" before "what happened."

Note that even though columns were moved using [cols_move_to_start()](../reference/GT.cols_move_to_start.md#great_tables.GT.cols_move_to_start), the *spanner column labels* still spanned above the correct *column labels*. There are a number of methods on [GT](../reference/GT.md#great_tables.GT) to move columns, including [cols_move()](../reference/GT.cols_move.md#great_tables.GT.cols_move) and [cols_move_to_end()](../reference/GT.cols_move_to_end.md#great_tables.GT.cols_move_to_end), and [cols_reorder()](../reference/GT.cols_reorder.md#great_tables.GT.cols_reorder) sets the order of every column in a single call. Columns can also be hidden, as shown [below](#hiding-columns).

Multiple columns can be renamed in a single use of [cols_label()](../reference/GT.cols_label.md#great_tables.GT.cols_label). Further to this, the helper functions [md()](../reference/md.md#great_tables.md) and [html()](../reference/html.md#great_tables.md) can be used to create column labels with additional styling. In the above example, we provided column labels as HTML so that we can insert linebreaks with `<br>`, insert a superscripted `−1` (with `<sup>&minus;1</sup>`), and insert a degree symbol as an HTML entity (`&deg;`).

## Rotating Column Labels

When a table has many narrow columns with long labels, the labels can be rotated so that they run vertically. The [cols_label_rotate()](../reference/GT.cols_label_rotate.md#great_tables.GT.cols_label_rotate) method does this for the columns you choose (or all of them, if `columns=` is left out):

``` python
(
    GT(gibraltar_mini.head(3))
    .cols_label_rotate(columns=["temp", "humidity", "wind_speed", "pressure"])
)
```

| temp | humidity | wind_speed | pressure | date       | time  |
|------|----------|------------|----------|------------|-------|
| 18.9 | 0.68     | 6.7        | 1015.2   | 2023-05-01 | 00:20 |
| 18.9 | 0.73     | 7.2        | 1015.2   | 2023-05-01 | 00:50 |
| 17.8 | 0.77     | 6.7        | 1014.6   | 2023-05-01 | 01:20 |

The `dir=` argument controls the direction of the text (`"sideways-lr"`, the default, reads from bottom to top).

## Column Widths and Alignment

Each column is as wide as its content needs, and it's aligned by the type of its values. Numbers, dates, and text that reads as a number go to the right, other text goes to the left, and anything else is centered. That's why the `date` and `time` columns of `gibraltar_mini` are on the right: they hold text like `"2023-05-01"` and `"00:20"`.

[cols_align()](../reference/GT.cols_align.md#great_tables.GT.cols_align) sets the alignment (`"left"`, `"center"`, or `"right"`) of the columns you choose, for their labels and their cells. [cols_width()](../reference/GT.cols_width.md#great_tables.GT.cols_width) sets the widths of columns, as a pixel length like `"80px"` or a percentage of the table's width like `"20%"`.

``` python
(
    GT(gibraltar_mini.head(4))
    .cols_move_to_start(columns=["date", "time"])
    .cols_align(align="center", columns=["date", "time"])
    .cols_width(date="120px", time="80px")
)
```

    /home/runner/work/great-tables/great-tables/great_tables/_render_checks.py:37: RenderWarning: Rendering table with .cols_width() in Quarto may result in unexpected behavior. This is because Quarto performs custom table processing. Either use all percentage widths, or set .tab_options(quarto_disable_processing=True) to disable Quarto table processing.
      warnings.warn(

| date       | time  | temp | humidity | wind_speed | pressure |
|------------|-------|------|----------|------------|----------|
| 2023-05-01 | 00:20 | 18.9 | 0.68     | 6.7        | 1015.2   |
| 2023-05-01 | 00:50 | 18.9 | 0.73     | 7.2        | 1015.2   |
| 2023-05-01 | 01:20 | 17.8 | 0.77     | 6.7        | 1014.6   |
| 2023-05-01 | 01:50 | 18.9 | 0.73     | 6.7        | 1014.6   |

The widths can be given as keyword arguments, as here, or as a dictionary through `cases=`. A dictionary also takes the [stub](../reference/stub.md#great_tables.stub) sentinel (`from great_tables import stub`) as a key, for the width of the stub. The [px()](../reference/px.md#great_tables.px) and [pct()](../reference/pct.md#great_tables.pct) helpers write the same lengths from a number, so `px(80)` is `"80px"` and `pct(20)` is `"20%"`.

A width set for some of the columns is honored, with the others sized to their content. Once every column has a width, the table uses exactly those widths, even when content is wider than its column. To line numbers up on their decimal marks rather than on their right edges, see [Aligning on the Decimal Mark](more-formatting.md#aligning-on-the-decimal-mark).

## Hiding Columns

A column can be in the data without being shown. [cols_hide()](../reference/GT.cols_hide.md#great_tables.GT.cols_hide) hides the columns you choose, and [cols_unhide()](../reference/GT.cols_unhide.md#great_tables.GT.cols_unhide) shows them again, which helps when a table comes from a function that hid columns you want to see.

``` python
gt_hidden = GT(gibraltar_mini.head(3)).cols_hide(columns=["humidity", "pressure", "date"])

gt_hidden
```

| temp | wind_speed | time  |
|------|------------|-------|
| 18.9 | 6.7        | 00:20 |
| 18.9 | 7.2        | 00:50 |
| 17.8 | 6.7        | 01:20 |

``` python
gt_hidden.cols_unhide(columns="pressure")
```

| temp | wind_speed | pressure | time  |
|------|------------|----------|-------|
| 18.9 | 6.7        | 1015.2   | 00:20 |
| 18.9 | 7.2        | 1015.2   | 00:50 |
| 17.8 | 6.7        | 1014.6   | 01:20 |

A hidden column is still part of the table, so other methods can use its values. For example, a style on the visible columns can be driven by a hidden one (see [Styling the Table Body](styling-the-table-body.md#combining-styling-with-cols_hide)).

## Targeting Columns for `columns=`

In the above examples, we selected columns to span or move using a list of column names (as strings). However, **Great Tables** supports a wide range of ways to select columns.

For example, you can use a lambda function:

``` python
(
    GT(gibraltar_mini)
    .cols_move_to_start(columns=lambda colname: colname.startswith("wind"))
)
```

| wind_speed | temp | humidity | pressure | date       | time  |
|------------|------|----------|----------|------------|-------|
| 6.7        | 18.9 | 0.68     | 1015.2   | 2023-05-01 | 00:20 |
| 7.2        | 18.9 | 0.73     | 1015.2   | 2023-05-01 | 00:50 |
| 6.7        | 17.8 | 0.77     | 1014.6   | 2023-05-01 | 01:20 |
| 6.7        | 18.9 | 0.73     | 1014.6   | 2023-05-01 | 01:50 |
| 6.7        | 18.9 | 0.68     | 1014.6   | 2023-05-01 | 02:20 |
| 6.7        | 17.8 | 0.73     | 1014.6   | 2023-05-01 | 02:50 |
| 7.2        | 17.8 | 0.73     | 1014.6   | 2023-05-01 | 03:20 |
| 6.3        | 17.8 | 0.73     | 1013.5   | 2023-05-01 | 03:50 |
| 4.0        | 18.9 | 0.64     | 1014.6   | 2023-05-01 | 04:20 |
| 3.1        | 18.9 | 0.64     | 1014.6   | 2023-05-01 | 04:50 |

Inputs like strings, integers, and Polars selectors are also supported. For more information, see [Column Selection](column-selection.md).

Between spanners, relabeling, and reordering, you have full control over how your column labels communicate the structure of your data. These tools let you transform raw DataFrame column names into polished, informative headers that guide readers through the table. The next page, [Merging Columns](merging-columns.md), combines the values of several columns into one.
