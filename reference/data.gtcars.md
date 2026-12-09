# data.gtcars

Deluxe automobiles from the 2014-2017 period.

`data.gtcars=_read_csv(_gtcars_fname, dtype=_gtcars_dtype)`

Expensive and fast cars. Each row describes a car of a certain make, model, year, and trim. Basic
specifications such as horsepower, torque, EPA MPG ratings, type of drivetrain, and transmission
characteristics are provided. The country of origin for the car manufacturer is also given.

All of the [gtcars](data.gtcars.md#great_tables.data.gtcars) have something else in common (aside from the high asking prices): they are all
grand tourer vehicles. These are proper GT cars that blend pure driving thrills with a level of
comfort that is more expected from a fine limousine (e.g., a Rolls-Royce Phantom EWB). You'll find
that, with these cars, comfort is emphasized over all-out performance. Nevertheless, the driving
experience should also mean motoring at speed, doing so in style and safety.

With 47 rows and a mix of text and numbers, [gtcars](data.gtcars.md#great_tables.data.gtcars) is a good size for a complete table: the
manufacturers can make the row groups (with `groupname_col=`), the models the stub, and the
specifications can sit under spanners made with [`tab_spanner()`](GT.tab_spanner.md#great_tables.GT.tab_spanner).
The prices suit [`fmt_currency()`](GT.fmt_currency.md#great_tables.GT.fmt_currency) and the horsepower and RPM values
[`fmt_integer()`](GT.fmt_integer.md#great_tables.GT.fmt_integer). The Tesla Model S has no torque RPM or MPG
ratings, and those missing values can be shown with
[`sub_missing()`](GT.sub_missing.md#great_tables.GT.sub_missing).

Imported from `great_tables.data`, [gtcars](data.gtcars.md#great_tables.data.gtcars) is a Pandas DataFrame (or a Polars one, if Pandas isn't
installed), and `data.pl.gtcars` gives it as a Polars DataFrame, as does
[`load_dataset()`](load_dataset.md#great_tables.load_dataset) with `tbl_type="polars"`. The examples gallery makes
tables from it in [The Most Powerful Cars From Each
Country](../examples/engineering/supercar-specs/index.md) and [What Goes with What in a
Supercar?](../examples/engineering/spec-correlations/index.md). The [*Working with
Datasets*](../user-guide/datasets.md) page of the **User Guide** has more on getting the datasets.

## Details

This is a dataset with 47 rows and 15 columns.

* `mfr`: The name of the car manufacturer.
* `model`: The car's model name.
* `year`: The car's model year.
* `trim`: A short description of the car model's trim.
* `bdy_style`: An identifier of the car's body style, which is either `"coupe"`, `"convertible"`,
  `"sedan"`, or `"hatchback"`.
* `hp`, `hp_rpm`: The car's horsepower and the associated RPM level.
* `trq`, `trq_rpm`: The car's torque and the associated RPM level.
* `mpg_c`, `mpg_h`: The miles per gallon fuel efficiency rating for city and highway driving.
* `drivetrain`: The car's drivetrain which, for this dataset, is either `"rwd"` (Rear Wheel Drive)
  or `"awd"` (All Wheel Drive).
* `trsmn`: An encoding of the transmission type, where the number part is the number of gears. The
  car could have automatic transmission (`"a"`), manual transmission (`"m"`), an option to switch
  between both types (`"am"`), or, direct drive (`"dd"`)
* `ctry_origin`: The country name for where the vehicle manufacturer is headquartered.
* `msrp`: Manufacturer's suggested retail price in U.S. dollars (USD).

## Preview

Here is the dataset as an interactive table. Each column has its dtype and a profile of its values,
and the rows can be sorted, searched, and filtered by any column.

*\[Rich HTML output --- view on the documentation site\]*
