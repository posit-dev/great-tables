# data.peeps

A table of personal information for people all over the world.

`data.peeps=_read_csv(_peeps_fname, dtype=_peeps_dtype)`

The [peeps](data.peeps.md#great_tables.data.peeps) dataset contains records for one hundred people residing in ten different countries.
Each person in the table has address information along with their email address and phone number.
There are also personal characteristics like date of birth, height, and weight. This data has been
synthesized, and so the names within the table have not been taken or based on individuals in real
life. The street addresses were generated from actual street names within real geographic
localities, however, the street numbers were assigned randomly from a constrained number set. While
these records do not relate to real people, efforts were made to make the data as realistic as
possible.

The [peeps](data.peeps.md#great_tables.data.peeps) dataset has the kinds of values that a table of contacts or study participants holds:
email addresses (for [`fmt_email()`](GT.fmt_email.md#great_tables.GT.fmt_email)), 3-letter country codes (for
[`fmt_flag()`](GT.fmt_flag.md#great_tables.GT.fmt_flag)), dates of birth (for
[`fmt_date()`](GT.fmt_date.md#great_tables.GT.fmt_date)), and heights and weights (for
[`fmt_number()`](GT.fmt_number.md#great_tables.GT.fmt_number)). The given and family names can be put together with
[`cols_merge()`](GT.cols_merge.md#great_tables.GT.cols_merge), and the 70 missing `state_prov` values shown with
[`sub_missing()`](GT.sub_missing.md#great_tables.GT.sub_missing).

Imported from `great_tables.data`, [peeps](data.peeps.md#great_tables.data.peeps) is a Pandas DataFrame (or a Polars one, if Pandas isn't
installed), and `data.pl.peeps` gives it as a Polars DataFrame, as does
[`load_dataset()`](load_dataset.md#great_tables.load_dataset) with `tbl_type="polars"`. The examples gallery makes
a table from it in [Who Is in the Study?](../examples/medicine/cohort-characteristics/index.md).
The [*Working with Datasets*](../user-guide/datasets.md) page of the **User Guide** has more on
getting the datasets.

## Details

This is a dataset with 100 rows and 14 columns.

* `name_given`, `name_family`: The given and family name of individual.
* `address`: The street address of the individual.
* `city`: The name of the city or locality in which the individual resides.
* `state_prov`: The state or province associated with the `city` and `address`. This is `None` for
  individuals residing in countries where subdivision data is not needed for generating a valid
  mailing address.
* `postcode`: The post code associated with the `city` and `address`.
* `country`: The 3-letter ISO 3166-1 country code representative of the individual's country.
* `email_addr`: The individual's email address.
* `phone_number`, `country_code`: The individual's phone number and the country code associated with
  the phone number.
* `gender`: The gender of the individual.
* `dob`: The individual's date of birth (DOB) in the ISO 8601 form of `YYYY-MM-DD`.
* `height_cm`, `weight_kg`: The height and weight of the individual in centimeters (cm) and
  kilograms (kg), respectively.

## Preview

Here is the dataset as an interactive table. Each column has its dtype and a profile of its values,
and the rows can be sorted, searched, and filtered by any column.

*\[Rich HTML output --- view on the documentation site\]*
