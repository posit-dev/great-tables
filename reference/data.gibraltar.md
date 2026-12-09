# data.gibraltar

Weather conditions in Gibraltar, May 2023.

`data.gibraltar=_read_csv(_gibraltar_fname, dtype=_gibraltar_dtype)`

The [gibraltar](data.gibraltar.md#great_tables.data.gibraltar) dataset has meteorological data for the Gibraltar Airport Station from May 1 to May
31, 2023. Gibraltar is a British Overseas Territory and city located at the southern end of the
Iberian Peninsula, on the Bay of Gibraltar. This weather station is located at the airport (GIB),
where it's at an elevation of 5 meters above mean sea level (AMSL).

With 42 to 55 observations a day, [gibraltar](data.gibraltar.md#great_tables.data.gibraltar) is a dense table, and tables made from it usually sum
it up by day: the low and high temperatures (put together with
[`cols_merge_range()`](GT.cols_merge_range.md#great_tables.GT.cols_merge_range)), the humidity (as a percentage, with
[`fmt_percent()`](GT.fmt_percent.md#great_tables.GT.fmt_percent)), and a day's readings as a
[`fmt_nanoplot()`](GT.fmt_nanoplot.md#great_tables.GT.fmt_nanoplot). The `date` and `time` strings can be formatted
with [`fmt_date()`](GT.fmt_date.md#great_tables.GT.fmt_date) and [`fmt_time()`](GT.fmt_time.md#great_tables.GT.fmt_time), and
the `wind_dir` column holds a compass direction or `"CALM"`.

Imported from `great_tables.data`, [gibraltar](data.gibraltar.md#great_tables.data.gibraltar) is a Pandas DataFrame (or a Polars one, if Pandas
isn't installed), and `data.pl.gibraltar` gives it as a Polars DataFrame, as does
[`load_dataset()`](load_dataset.md#great_tables.load_dataset) with `tbl_type="polars"`. The examples gallery makes
a table from it in [A Stormy Week at Gibraltar](../examples/earth/gibraltar-week/index.md). The
[*Working with Datasets*](../user-guide/datasets.md) page of the **User Guide** has more on getting
the datasets.

## Details

This is a dataset with 1,431 rows and 10 columns.

* `date`, `time`: The date and time of the observation.
* `temp`, `dew_point`: The air temperature and dew point values, both in degrees Celsius.
* `humidity`: The relative humidity as a value between `0` and `1`.
* `wind_dir`, `wind_speed`, `wind_gust`: Observations related to wind. The wind direction is given
  as the typical 'blowing from' value, simplified to one of 16 compass directions. The wind speed is
  provided in units of meters per second. If there was a measurable wind gust, the maximum gust speed
  is recorded as m/s values (otherwise the value is `0`).
* `pressure`: The atmospheric pressure in hectopascals (hPa).
* `condition`: The weather condition.

## Preview

Here is the dataset as an interactive table. Each column has its dtype and a profile of its values,
and the rows can be sorted, searched, and filtered by any column.

*\[Rich HTML output --- view on the documentation site\]*
