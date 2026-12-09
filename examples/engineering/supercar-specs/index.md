# The Most Powerful Cars From Each Country

*\[Rich HTML output --- view on the documentation site\]*

# About the data

The [gtcars](../../../reference/data.gtcars.md#great_tables.data.gtcars) dataset has 47 high-performance cars from the 2014 to 2017 model years, with their
engines\' power and torque, the engine speeds those peak at, their fuel economy, their drivetrain
and gearbox, and their price. The most powerful, the Ferrari LaFerrari, has 949 hp and cost
\$1.4 million, while the Corvette, the most powerful American car, has 650 hp for about \$88,000.

# How it's built

The table uses Polars.

1.  **The top three of each country are kept.** Sorting by power before
    `group_by(maintain_order=True).head(3)` keeps each country's three most powerful cars, with
    the countries in the order of their most powerful car.
2.  **The codes are spelled out.** The data writes a gearbox like `7a`, so `str.extract()` pulls
    out the number of speeds and the type, and `replace_strict()` turns the type into words, like
    `7-speed automatic`.
3.  **Each pair of values becomes one cell.** [cols\_merge()](../../../reference/GT.cols_merge.md#great_tables.GT.cols_merge) with a `pattern=` like
    `"{0} hp<br>at {1} rpm"` joins a figure and its engine speed, and the `<br>` puts them on two
    lines, so each cell stays narrow. The fuel economy, and the drivetrain and gearbox, are paired
    the same way.
4.  **Rows are grouped by country.** `groupname_col=` makes a row group of each country, and
    `rowname_col=` puts each car's name in the stub.
5.  **The numbers are formatted before they're merged.** [fmt\_integer()](../../../reference/GT.fmt_integer.md#great_tables.GT.fmt_integer) adds the thousands
    separators to the engine speeds, and [fmt\_currency()](../../../reference/GT.fmt_currency.md#great_tables.GT.fmt_currency) writes the prices in whole dollars.

# The code

```python
import polars as pl

from great_tables import GT, data

# How the gearboxes are written in the data, like "7a" for a 7-speed automatic
GEARBOXES = {"a": "automatic", "am": "automated manual", "m": "manual", "dd": "direct drive"}

# The columns of the table, in order
COLUMNS = ["ctry_origin", "car", "hp", "hp_rpm", "trq", "trq_rpm", "mpg_c", "mpg_h", "drivetrain",
           "gearbox", "msrp"]  # fmt: skip

# The three most powerful cars from each country, with the countries in order of their most
# powerful car
cars = (
    data.pl.gtcars.sort("hp", descending=True)
    .group_by("ctry_origin", maintain_order=True)
    .head(3)
    .with_columns(
        car=pl.concat_str("mfr", "model", separator=" "),
        drivetrain=pl.col("drivetrain").str.to_uppercase(),
        gearbox=pl.col("trsmn").str.extract(r"^(\d+)")
        + "-speed "
        + pl.col("trsmn").str.extract(r"([a-z]+)$").replace_strict(GEARBOXES),
    )
    .select(COLUMNS)
)

specs_table = (
    GT(cars, rowname_col="car", groupname_col="ctry_origin")
    .tab_header(
        title="The Most Powerful Cars From Each Country",
        subtitle="The top three from each by horsepower, of 47 high-performance cars from 2014 "
        "to 2017",
    )
    .tab_stubhead(label="Car")
    .cols_label(
        hp="Power",
        trq="Torque",
        mpg_c="Miles a gallon",
        drivetrain="Drivetrain",
        msrp="Price",
    )
    .fmt_integer(columns=["hp", "hp_rpm", "trq", "trq_rpm", "mpg_c", "mpg_h"])
    .fmt_currency(columns="msrp", decimals=0)
    # Each pair of values becomes one cell of two lines, like "949 hp" over "at 9,000 rpm"
    .cols_merge(columns=["hp", "hp_rpm"], pattern="{0} hp<br>at {1} rpm")
    .cols_merge(columns=["trq", "trq_rpm"], pattern="{0} lb-ft<br>at {1} rpm")
    .cols_merge(columns=["mpg_c", "mpg_h"], pattern="{0} city<br>{1} highway")
    .cols_merge(columns=["drivetrain", "gearbox"], pattern="{0}<br>{1}")
    .cols_align(align="right", columns=["hp", "trq", "mpg_c"])
    .tab_source_note(
        source_note="Power and torque peak at the engine speeds given. AWD is all-wheel drive and "
        "RWD rear-wheel drive. Prices are the makers' suggested retail prices, in U.S. dollars."
    )
    .tab_source_note(source_note="Source: the gtcars dataset.")
)

specs_table
```

# API used

* [tab\_header()](../../../reference/GT.tab_header.md#great_tables.GT.tab_header), [tab\_stubhead()](../../../reference/GT.tab_stubhead.md#great_tables.GT.tab_stubhead), [cols\_label()](../../../reference/GT.cols_label.md#great_tables.GT.cols_label), [cols\_align()](../../../reference/GT.cols_align.md#great_tables.GT.cols_align),
  [tab\_source\_note()](../../../reference/GT.tab_source_note.md#great_tables.GT.tab_source_note)
* [fmt\_integer()](../../../reference/GT.fmt_integer.md#great_tables.GT.fmt_integer), [fmt\_currency()](../../../reference/GT.fmt_currency.md#great_tables.GT.fmt_currency)
* [cols\_merge()](../../../reference/GT.cols_merge.md#great_tables.GT.cols_merge)

See also the User Guide on [merging columns](../../../user-guide/merging-columns.md) and
[the header, footer and stub](../../../user-guide/header-footer-stub.md).
