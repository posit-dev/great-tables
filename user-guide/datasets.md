# Working with Datasets

**Great Tables** includes sixteen built-in datasets that are used throughout this User Guide and in
the API documentation. These datasets cover a range of subject areas and sizes, from the small
[exibble](../reference/data.exibble.md#great_tables.data.exibble) toy table (8 rows) to the larger [pizzaplace](../reference/data.pizzaplace.md#great_tables.data.pizzaplace) dataset (nearly 50,000 rows). You can load
any of them as a Pandas DataFrame, a Polars DataFrame, or both, depending on how you prefer to
work.

These built-in datasets exist so you can experiment with Great Tables features without needing to
bring your own data. They make it easy to follow along with examples, test table-building code, and
explore different formatting options. They also demonstrate the range of data types and structures
that Great Tables handles well, from small categorical tables to large transactional datasets with
dates, currencies, and numeric measurements.

# Accessing Datasets Directly

The simplest way to use a dataset is to import it by name from `great_tables.data`. This returns a
Pandas DataFrame by default (or a Polars DataFrame if Pandas is not installed).

```{.python .cell-code}
from great_tables import GT
from great_tables.data import exibble

GT(exibble)
```

*\[Rich HTML output --- view on the documentation site\]*

The [exibble](../reference/data.exibble.md#great_tables.data.exibble) dataset is also available directly on the top-level `great_tables` module, which can
be convenient for quick experimentation:

```{.python .cell-code}
import great_tables as gt

GT(gt.exibble)
```

*\[Rich HTML output --- view on the documentation site\]*

All sixteen datasets are available this way: [countrypops](../reference/data.countrypops.md#great_tables.data.countrypops), [sza](../reference/data.sza.md#great_tables.data.sza), [gtcars](../reference/data.gtcars.md#great_tables.data.gtcars), [sp500](../reference/data.sp500.md#great_tables.data.sp500), [pizzaplace](../reference/data.pizzaplace.md#great_tables.data.pizzaplace),
[exibble](../reference/data.exibble.md#great_tables.data.exibble), [towny](../reference/data.towny.md#great_tables.data.towny), [peeps](../reference/data.peeps.md#great_tables.data.peeps), [films](../reference/data.films.md#great_tables.data.films), [metro](../reference/data.metro.md#great_tables.data.metro), [gibraltar](../reference/data.gibraltar.md#great_tables.data.gibraltar), [constants](../reference/data.constants.md#great_tables.data.constants), [illness](../reference/data.illness.md#great_tables.data.illness), [reactions](../reference/data.reactions.md#great_tables.data.reactions),
[photolysis](../reference/data.photolysis.md#great_tables.data.photolysis), and [nuclides](../reference/data.nuclides.md#great_tables.data.nuclides). Each one has its own documentation page in the API reference with a
full description of its columns and contents.

This direct import approach is the most concise option and works well when you're writing examples
or exploring the package. Since the default backend is Pandas, existing code that imports datasets
this way will continue to work without any changes.

# Choosing a Backend with `data.pd` and `data.pl`

If you want to be explicit about whether you get a Pandas or Polars DataFrame, use the `data.pd` and
`data.pl` namespaces. Being explicit about your backend is especially important in shared codebases
or library code where you want to guarantee the DataFrame type, regardless of what packages happen
to be installed in a given environment. Datasets accessed through these namespaces are loaded on
first access and cached for subsequent use, so there's no performance penalty for repeated access.

To get a dataset as a Polars DataFrame, use `data.pl`:

```{.python .cell-code}
from great_tables import GT, data

GT(data.pl.exibble)
```

*\[Rich HTML output --- view on the documentation site\]*

To explicitly request a Pandas DataFrame, use `data.pd`:

```{.python .cell-code}
GT(data.pd.exibble)
```

*\[Rich HTML output --- view on the documentation site\]*

The `data.pl` namespace is especially useful in Polars-only workflows. It reads directly from the
underlying CSV files using Polars\' own reader, so there is no dependency on Pandas and no need to
convert with `pl.from_pandas()`. Similarly, `data.pd` always uses the Pandas CSV reader regardless
of what other libraries are installed.

# Using `load_dataset()`

The [load\_dataset()](../reference/load_dataset.md#great_tables.load_dataset) function provides a programmatic way to load any dataset in a specific format.
This is convenient when the dataset name or backend is determined at runtime, for example in a
loop, a parameterized notebook, or a function that accepts the table type as an argument.

```{.python .cell-code}
from great_tables import GT, load_dataset

gtcars_pl = load_dataset(dataset="gtcars", tbl_type="polars")

(
    GT(gtcars_pl.head(5))
    .cols_hide(columns=["trim", "trsmn", "drivetrain", "bdy_style"])
)
```

*\[Rich HTML output --- view on the documentation site\]*

The `tbl_type=` parameter accepts `"pandas"` (the default) or `"polars"`, and the `dataset=`
parameter accepts any of the sixteen dataset names listed above. Here is the same idea with a Pandas
DataFrame:

```{.python .cell-code}
sp500_pd = load_dataset(dataset="sp500", tbl_type="pandas")

GT(sp500_pd.head(5))
```

*\[Rich HTML output --- view on the documentation site\]*

If you pass an unrecognized dataset name or table type, [load\_dataset()](../reference/load_dataset.md#great_tables.load_dataset) raises a `ValueError` with
a message listing the valid options. This makes it safe to use in automated workflows where a typo
might otherwise lead to a confusing `AttributeError`.

# Summary of Access Patterns

The table below summarizes the three approaches. All of them read directly from the package's
bundled CSV files, so no network access is needed and the data is always available.

| Pattern                                                                | Returns          | Use when...                              |
| ---------------------------------------------------------------------- | ---------------- | ---------------------------------------- |
| [data.exibble](../reference/data.exibble.md#great_tables.data.exibble) | Pandas (default) | You want the simplest import             |
| `data.pd.exibble`                                                      | Pandas (always)  | You want to be explicit about Pandas     |
| `data.pl.exibble`                                                      | Polars (always)  | You're working in a Polars-only workflow |
| `load_dataset("exibble", tbl_type="polars")`                           | Polars           | The dataset name or type is a variable   |

Whichever approach you choose, the resulting DataFrame can be passed directly to [GT()](../reference/GT.md#great_tables.GT) to start
building a table. In the rest of this User Guide we'll mostly use Polars DataFrames loaded through
`data.pl` (e.g., `data.pl.gtcars`), but everything you see works just as well with the Pandas
versions of the datasets. The next page, [Supported Environments](supported-environments.md),
shows how tables look in the notebooks, editors, and documents you might use them in.
