# data.sp500

Daily S&P 500 Index data from 1950 to 2025.

`data.sp500=_read_csv(_sp500_fname, dtype=_sp500_dtype)`

This dataset provides daily price indicators for the S&P 500 index from the beginning of 1950 to the end of 2025. The index includes 500 leading companies and captures about 80 percent coverage of available market capitalization.

## Details

This is a dataset with 19,121 rows and 7 columns.

- `date`: The date expressed as `Date` values.
- `open`, `high`, `low`, `close`: The day's opening, high, low, and closing prices in USD. The `close` price is adjusted for splits.
- `volume`: The number of trades for the given `date`.
- `adj_close`: The close price adjusted for both dividends and splits.

## Preview

Here is the dataset as an interactive table. Each column has its dtype and a profile of its values, and the rows can be sorted, searched, and filtered by any column.

| date       | open      | high      | low       | close     | volume       | adj_close |
|------------|-----------|-----------|-----------|-----------|--------------|-----------|
| 2025-12-31 | 6898.8198 | 6901.4199 | 6844.5498 | 6845.5    | 3261830000.0 | 6845.5    |
| 2025-12-30 | 6900.4399 | 6913.25   | 6893.4702 | 6896.2402 | 3309930000.0 | 6896.2402 |
| 2025-12-29 | 6903.6001 | 6920.21   | 6888.7598 | 6905.7402 | 3541750000.0 | 6905.7402 |
| 2025-12-26 | 6936.02   | 6945.77   | 6921.6001 | 6929.9399 | 2586550000.0 | 6929.9399 |
| 2025-12-24 | 6904.9102 | 6937.3198 | 6904.9102 | 6932.0498 | 1798270000.0 | 6932.0498 |
| 2025-12-23 | 6872.4102 | 6910.8799 | 6868.8101 | 6909.79   | 3820560000.0 | 6909.79   |
| 2025-12-22 | 6865.21   | 6882.0298 | 6855.7402 | 6878.4902 | 4465030000.0 | 6878.4902 |
| 2025-12-19 | 6792.6201 | 6840.02   | 6792.6201 | 6834.5    | 8554470000.0 | 6834.5    |
| 2025-12-18 | 6778.0601 | 6816.1299 | 6758.5    | 6774.7598 | 5101190000.0 | 6774.7598 |
| 2025-12-17 | 6802.8799 | 6812.2598 | 6720.4302 | 6721.4302 | 5122120000.0 | 6721.4302 |
