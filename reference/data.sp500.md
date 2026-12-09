# data.sp500

Daily S&P 500 Index data from 1950 to 2025.

`data.sp500=_read_csv(_sp500_fname, dtype=_sp500_dtype)`

This dataset provides daily price indicators for the S&P 500 index from the beginning of 1950 to the
end of 2025. The index includes 500 leading companies and captures about 80 percent coverage of
available market capitalization.

The [sp500](data.sp500.md#great_tables.data.sp500) dataset is a long run of daily prices, newest first, so tables made from it usually take
a span of days or sum it up by month or by year. The `date` column holds ISO 8601 strings, which
[`fmt_date()`](GT.fmt_date.md#great_tables.GT.fmt_date) formats as they are, the prices suit
[`fmt_currency()`](GT.fmt_currency.md#great_tables.GT.fmt_currency), and the volumes read well with
[`fmt_number()`](GT.fmt_number.md#great_tables.GT.fmt_number) and `compact=True` (as `3.26B`). A month of closing
prices makes a [`fmt_nanoplot()`](GT.fmt_nanoplot.md#great_tables.GT.fmt_nanoplot).

Imported from `great_tables.data`, [sp500](data.sp500.md#great_tables.data.sp500) is a Pandas DataFrame (or a Polars one, if Pandas isn't
installed), and `data.pl.sp500` gives it as a Polars DataFrame, as does
[`load_dataset()`](load_dataset.md#great_tables.load_dataset) with `tbl_type="polars"`. The examples gallery makes
tables from it in [Ten Years of the S&P 500, Month by
Month](../examples/finance/sp500-calendar/index.md) and [Eight Decades of the S&P
500](../examples/finance/sp500-decades/index.md). The [*Working with
Datasets*](../user-guide/datasets.md) page of the **User Guide** has more on getting the datasets.

## Details

This is a dataset with 19,121 rows and 7 columns.

* `date`: The date, as a string in the ISO 8601 form of `YYYY-MM-DD`. The rows run from the
  newest date to the oldest.
* `open`, `high`, `low`, `close`: The day's opening, high, low, and closing prices in USD. The
  `close` price is adjusted for splits.
* `volume`: The number of trades for the given `date`.
* `adj_close`: The close price adjusted for both dividends and splits.

## Preview

Here is the dataset as an interactive table. Each column has its dtype and a profile of its values,
and the rows can be sorted, searched, and filtered by any column.

*\[Rich HTML output --- view on the documentation site\]*
