# load\_dataset()

Load a dataset from the library as a specified table type.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/data/__init__.py#L1639-L1719)

```python
load_dataset(
    dataset="exibble",
    tbl_type="pandas",
)
```

Each dataset can be imported by name from `great_tables.data`, but code that picks a dataset by
its name, as a string, or that needs one kind of DataFrame whatever else is installed, is
better served by a function. The [load\_dataset()](load_dataset.md#great_tables.load_dataset) function loads any of the 16 datasets by
name, as a Pandas DataFrame (the default) or as a Polars DataFrame. These datasets are used
throughout the documentation's examples and are useful for experimenting with the library's
functionality.

Each call reads the dataset anew, so the DataFrame it gives back can be changed without
changing what other code gets. (The `data.pd` and `data.pl` namespaces, by contrast, keep the
DataFrame they first load, and give back that same one each time.) An unknown dataset name or
table type raises a `ValueError` that lists the ones available.

Each dataset has its own page in this reference, with a description of its columns and an
interactive preview. The [*Using
`load_dataset()`*](../user-guide/datasets.md#using-load_dataset) section of the **User Guide**
has more on this.

## Parameters

::: {.definition-list}

* `dataset: _DatasetNames = "exibble"`
  - The name of the dataset to load. Available datasets are: `"countrypops"`, `"sza"`,
    `"gtcars"`, `"sp500"`, `"pizzaplace"`, `"exibble"`, `"towny"`, `"peeps"`, `"films"`,
    `"metro"`, `"gibraltar"`, `"constants"`, `"illness"`, `"reactions"`, `"photolysis"`, and
    `"nuclides"`.
* `tbl_type: _TblTypes = "pandas"`
  - The type of table to generate from the dataset. Options are `"pandas"` (the default) and
    `"polars"`.

:::

## Returns

::: {.definition-list}

* `Any`
  - A Pandas DataFrame or Polars DataFrame, depending on the value of `tbl_type`.

:::

## Examples

Load the `"exibble"` dataset as a Pandas DataFrame (the default):

```python
from great_tables.data import load_dataset

exibble_pd = load_dataset(dataset="exibble", tbl_type="pandas")
```

Load the `"gtcars"` dataset as a Polars DataFrame, and make a table from its first five rows:

```{.python .cell-code}
from great_tables import GT
from great_tables.data import load_dataset

gtcars_pl = load_dataset(dataset="gtcars", tbl_type="polars")

GT(gtcars_pl.head(5))
```

*\[Rich HTML output --- view on the documentation site\]*
