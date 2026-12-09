# data.photolysis

Data on photolysis rates for gas-phase organic compounds.

`data.photolysis=_read_csv(_photolysis_fname, dtype=_photolysis_dtype)`

The [photolysis](data.photolysis.md#great_tables.data.photolysis) dataset contains numerical values for describing the photolytic degradation
pathways of 25 compounds of relevance in atmospheric chemistry. Many volatile organic compounds
(VOCs) are emitted in substantial quantities from both biogenic and anthropogenic sources, and they
can have a major influence on the chemistry of the lower atmosphere. A portion of these can be
transformed into other VOCs via the energy provided from light.

In order to realistically predict the composition of the atmosphere and how it evolves over time, we
need accurate estimates of photolysis rates. The data provided here in [photolysis](data.photolysis.md#great_tables.data.photolysis) allows for
computations of photolysis rates (*J*, having units of `s^-1`) as a function of the solar zenith
angle (SZA). Having such values is essential when deploying atmospheric chemistry models.

The [photolysis](data.photolysis.md#great_tables.data.photolysis) dataset is small but varied: formulas for
[`fmt_chem()`](GT.fmt_chem.md#great_tables.GT.fmt_chem), products written after an `->` (which `fmt_chem()` makes
an arrow), and an `l` parameter that spans several orders of magnitude, for
[`fmt_scientific()`](GT.fmt_scientific.md#great_tables.GT.fmt_scientific). The `wavelength_nm` and `sigma_298_cm2`
columns each hold a comma-separated series of numbers, and together (as the x and y values of a
Polars struct) they make a spectrum with [`fmt_nanoplot()`](GT.fmt_nanoplot.md#great_tables.GT.fmt_nanoplot).

Imported from `great_tables.data`, [photolysis](data.photolysis.md#great_tables.data.photolysis) is a Pandas DataFrame (or a Polars one, if Pandas
isn't installed), and `data.pl.photolysis` gives it as a Polars DataFrame, as does
[`load_dataset()`](load_dataset.md#great_tables.load_dataset) with `tbl_type="polars"`. The examples gallery makes
a table from it in [How Fast Sunlight Breaks Molecules
Apart](../examples/chemistry/photolysis-spectra/index.md). The [*Working with
Datasets*](../user-guide/datasets.md) page of the **User Guide** has more on getting the datasets.

## Details

This is a dataset with 34 rows and 10 columns.

* `cmpd_name`: The name of the primary compound undergoing photolysis.
* `cmpd_formula`: The chemical formula of the compound.
* `products`: A product pathway for the photolysis of the compound.
* `type`: The type of organic compound undergoing photolysis.
* `l`, `m`, `n`: The parameter values given in the `l`, `m`, and `n` columns can be used to
  calculate the photolysis rate (*J*) as a function of the solar zenith angle (*X*, in radians)
  through the expression: `J = l * cos(X)^m * exp(-n * sec(X))`.
* `quantum_yield`: In the context of photolysis reactions, this is the efficiency of a given
  photolytic reaction. In other words, it's the number of product molecules formed over the number of
  photons absorbed.
* `wavelength_nm`, `sigma_298_cm2`: The `wavelength_nm` and `sigma_298_cm2` columns provide
  photoabsorption data for the compound undergoing photolysis. The values in `wavelength_nm` provide
  the wavelength of light in nanometer units; the `sigma_298_cm2` values are paired with the
  `wavelength_nm` values and they are in units of `cm^2 molecule^-1`.

## Preview

Here is the dataset as an interactive table. Each column has its dtype and a profile of its values,
and the rows can be sorted, searched, and filtered by any column. The `wavelength_nm` and
`sigma_298_cm2` columns hold long lists of values, so they're cut short; widen either column to see
more of them.

*\[Rich HTML output --- view on the documentation site\]*
