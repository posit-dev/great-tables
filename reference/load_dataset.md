# load_dataset()

Load a dataset from the library as a specified table type.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/data/__init__.py#L1639-L1719)

``` python
load_dataset(
    dataset="exibble",
    tbl_type="pandas",
)
```

Each dataset can be imported by name from `great_tables.data`, but code that picks a dataset by its name, as a string, or that needs one kind of DataFrame whatever else is installed, is better served by a function. The [load_dataset()](../reference/load_dataset.md#great_tables.load_dataset) function loads any of the 16 datasets by name, as a Pandas DataFrame (the default) or as a Polars DataFrame. These datasets are used throughout the documentation's examples and are useful for experimenting with the library's functionality.

Each call reads the dataset anew, so the DataFrame it gives back can be changed without changing what other code gets. (The `data.pd` and `data.pl` namespaces, by contrast, keep the DataFrame they first load, and give back that same one each time.) An unknown dataset name or table type raises a `ValueError` that lists the ones available.

Each dataset has its own page in this reference, with a description of its columns and an interactive preview. The [*Using `load_dataset()`*](../user-guide/datasets.md#using-load_dataset) section of the **User Guide** has more on this.

## Parameters

`dataset: _DatasetNames = "exibble"`  
The name of the dataset to load. Available datasets are: `"countrypops"`, `"sza"`, `"gtcars"`, `"sp500"`, `"pizzaplace"`, `"exibble"`, `"towny"`, `"peeps"`, `"films"`, `"metro"`, `"gibraltar"`, `"constants"`, `"illness"`, `"reactions"`, `"photolysis"`, and `"nuclides"`.

`tbl_type: _TblTypes = "pandas"`  
The type of table to generate from the dataset. Options are `"pandas"` (the default) and `"polars"`.

## Returns

`Any`  
A Pandas DataFrame or Polars DataFrame, depending on the value of `tbl_type`.

## Examples

Load the `"exibble"` dataset as a Pandas DataFrame (the default):

``` python
from great_tables.data import load_dataset

exibble_pd = load_dataset(dataset="exibble", tbl_type="pandas")
```

Load the `"gtcars"` dataset as a Polars DataFrame, and make a table from its first five rows:

``` python
from great_tables import GT
from great_tables.data import load_dataset

gtcars_pl = load_dataset(dataset="gtcars", tbl_type="polars")

GT(gtcars_pl.head(5))
```

| mfr | model | year | trim | bdy_style | hp | hp_rpm | trq | trq_rpm | mpg_c | mpg_h | drivetrain | trsmn | ctry_origin | msrp |
|----|----|----|----|----|----|----|----|----|----|----|----|----|----|----|
| Ford | GT | 2017 | Base Coupe | coupe | 647.0 | 6250.0 | 550.0 | 5900.0 | 11.0 | 18.0 | rwd | 7a | United States | 447000.0 |
| Ferrari | 458 Speciale | 2015 | Base Coupe | coupe | 597.0 | 9000.0 | 398.0 | 6000.0 | 13.0 | 17.0 | rwd | 7a | Italy | 291744.0 |
| Ferrari | 458 Spider | 2015 | Base | convertible | 562.0 | 9000.0 | 398.0 | 6000.0 | 13.0 | 17.0 | rwd | 7a | Italy | 263553.0 |
| Ferrari | 458 Italia | 2014 | Base Coupe | coupe | 562.0 | 9000.0 | 398.0 | 6000.0 | 13.0 | 17.0 | rwd | 7a | Italy | 233509.0 |
| Ferrari | 488 GTB | 2016 | Base Coupe | coupe | 661.0 | 8000.0 | 561.0 | 3000.0 | 15.0 | 22.0 | rwd | 7a | Italy | 245400.0 |
