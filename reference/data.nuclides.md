# data.nuclides

Nuclide data.

`data.nuclides=_read_csv(_nuclides_fname, dtype=_nuclides_dtype)`

The [nuclides](data.nuclides.md#great_tables.data.nuclides) dataset contains information on all known nuclides, providing data on nuclear
structure and decay modes across 118 elements. There is data here on natural abundances, atomic
mass, spin, half-life, and more. The typical users for such a dataset include researchers in fields
such as nuclear physics, radiochemistry, and nuclear medicine.

Many of the columns of [nuclides](data.nuclides.md#great_tables.data.nuclides) are uncertainties, so it suits tables that set each value beside
its uncertainty through [`cols_merge_uncert()`](GT.cols_merge_uncert.md#great_tables.GT.cols_merge_uncert). The half-lives
range from about 10⁻²² seconds to 10³² seconds, which calls for
[`fmt_scientific()`](GT.fmt_scientific.md#great_tables.GT.fmt_scientific) or for several formatters, each given its own
`rows=`. The `nuclide` column ends with the neutron count (as in `^{1}_{1}H0`), so for
[`fmt_chem()`](GT.fmt_chem.md#great_tables.GT.fmt_chem) it's best to build the symbol from the `z`, `n` and
`element` columns.

Imported from `great_tables.data`, [nuclides](data.nuclides.md#great_tables.data.nuclides) is a Pandas DataFrame (or a Polars one, if Pandas
isn't installed), and `data.pl.nuclides` gives it as a Polars DataFrame, as does
[`load_dataset()`](load_dataset.md#great_tables.load_dataset) with `tbl_type="polars"`. The examples gallery makes
tables from it in [From Yoctoseconds to Septillions of
Years](../examples/physics/half-lives/index.md) and [The Stable Isotopes, Hydrogen to
Oxygen](../examples/physics/stable-isotopes/index.md). The [*Working with
Datasets*](../user-guide/datasets.md) page of the **User Guide** has more on getting the datasets.

## Details

This is a dataset with 3,383 rows and 29 columns.

* `nuclide`: The symbol for the nuclide.
* `z`, `n`: The number of protons and neutrons.
* `element`: The element symbol.
* `radius`, `radius_uncert`: The charge radius and its associated uncertainty. In units of fm.
* `abundance`, `abundance_uncert`: The abundance of the stable isotope as a mole fraction (in
  relation to other stable isotopes of the same element). Values are provided for the nuclide only if
  `is_stable` is `"TRUE"`.
* `is_stable`: Is the nuclide a stable isotope?
* `half_life`, `half_life_uncert`: The nuclide's half life represented as seconds.
* `isospin`: The isospin, or the quantum number related to the up and down quark content of the
  particle.
* `decay_1`, `decay_2`, `decay_3`: The 1st, 2nd, and 3rd decay modes.
* `decay_1_pct`, `decay_1_pct_uncert`, `decay_2_pct`, `decay_2_pct_uncert`, `decay_3_pct`,
  `decay_3_pct_uncert`: The branching proportions for the 1st, 2nd, and 3rd decays (along with
  uncertainty values).
* `magnetic_dipole`, `magnetic_dipole_uncert`: The magnetic dipole and its associated uncertainty.
  Expressed in units of micro N, or nuclear magneton values.
* `electric_quadrupole`, `electric_quadrupole_uncert`: The electric quadrupole and its associated
  uncertainty. In units of barn (b).
* `atomic_mass`, `atomic_mass_uncert`: The atomic mass and its associated uncertainty. In units of
  micro AMU.
* `mass_excess`, `mass_excess_uncert`: The mass excess and its associated uncertainty. In units of
  keV.

## Preview

Here is the dataset as an interactive table. Each column has its dtype and a profile of its values,
and the rows can be sorted, searched, and filtered by any column.

*\[Rich HTML output --- view on the documentation site\]*
