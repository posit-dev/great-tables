# data.constants

The fundamental physical constants.

`data.constants=_read_csv(_constants_fname, dtype=_constants_dtype)`

This dataset contains values for over 300 basic fundamental constants in nature. The values
originate from the 2018 adjustment which is based on the latest relevant precision measurements and
improvements of theoretical calculations. Such work has been carried out under the authority of the
Task Group on Fundamental Constants (TGFC) of the Committee on Data of the International Science
Council (CODATA). These updated values became available on May 20, 2019. They are published at
http://physics.nist.gov/constants, a website of the Fundamental Constants Data Center of the
National Institute of Standards and Technology (NIST), Gaithersburg, Maryland, USA.

The values in [constants](data.constants.md#great_tables.data.constants) span over a hundred orders of magnitude, so this is a dataset for
[`fmt_scientific()`](GT.fmt_scientific.md#great_tables.GT.fmt_scientific), with each uncertainty set beside its value
through [`cols_merge_uncert()`](GT.cols_merge_uncert.md#great_tables.GT.cols_merge_uncert). The units are written in the
notation that [`fmt_units()`](GT.fmt_units.md#great_tables.GT.fmt_units) typesets (as `"kg mol^-1"`), and the
`sf_value` and `sf_uncert` columns give the number of significant figures to show for each value and
uncertainty.

Imported from `great_tables.data`, [constants](data.constants.md#great_tables.data.constants) is a Pandas DataFrame (or a Polars one, if Pandas
isn't installed), and `data.pl.constants` gives it as a Polars DataFrame, as does
[`load_dataset()`](load_dataset.md#great_tables.load_dataset) with `tbl_type="polars"`. The examples gallery makes
a table from it in [The Constants Behind the SI](../examples/physics/si-constants/index.md). The
[*Working with Datasets*](../user-guide/datasets.md) page of the **User Guide** has more on getting
the datasets.

## Details

This is a dataset with 354 rows and 6 columns.

* `name`: The name of the constant.
* `value`: The value of the constant.
* `uncert`: The uncertainty associated with the value. If missing then the value is seen as an
  'exact' value (e.g., an electron volt has the exact value of 1.602 176 634 e-19 J).
* `sf_value`, `sf_uncert`: The number of significant figures associated with the value and any
  uncertainty value.
* `units`: The units associated with the constant.

## Preview

Here is the dataset as an interactive table. Each column has its dtype and a profile of its values,
and the rows can be sorted, searched, and filtered by any column.

*\[Rich HTML output --- view on the documentation site\]*
