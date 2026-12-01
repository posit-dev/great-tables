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
