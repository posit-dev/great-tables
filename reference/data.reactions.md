# data.reactions

Reaction rates for gas-phase atmospheric reactions of organic compounds.

`data.reactions=_read_csv(_reactions_fname, dtype=_reactions_dtype)`

The [reactions](data.reactions.md#great_tables.data.reactions) dataset contains kinetic data for second-order (two body) gas-phase chemical
reactions for 1,683 organic compounds. The reaction-rate values and parameters within this dataset
are useful for studies of the atmospheric environment. Organic pollutants, which are present in
trace amounts in the atmosphere, have been extensively studied by research groups since their
persistence in the atmosphere requires specific attention. Many researchers have reported kinetic
data on specific gas-phase reactions and these mainly involve oxidation reactions with OH, nitrate
radicals, ozone, and chlorine atoms.

This compilation of rate constant (*k*) data as contains the values for rate constants at 298 K (in
units of `cm^3 molecules^-1 s^-1`) as well as parameters that allow for the calculation of rate
constants at different temperatures (the temperature dependence parameters: `A`, `B`, and `n`).
Uncertainty values/factors and temperature limits are also provided here where information is
available.

The rate constants in [reactions](data.reactions.md#great_tables.data.reactions) are tiny numbers (the median OH rate constant is about `1.1e-11`),
which read best with [`fmt_scientific()`](GT.fmt_scientific.md#great_tables.GT.fmt_scientific). Most compounds have
values for only some of the four oxidants, so there are many missing values, for
[`sub_missing()`](GT.sub_missing.md#great_tables.GT.sub_missing). The formulas suit
[`fmt_chem()`](GT.fmt_chem.md#great_tables.GT.fmt_chem), and the four sets of columns, one for each oxidant, suit
[`tab_spanner()`](GT.tab_spanner.md#great_tables.GT.tab_spanner).

Imported from `great_tables.data`, [reactions](data.reactions.md#great_tables.data.reactions) is a Pandas DataFrame (or a Polars one, if Pandas
isn't installed), and `data.pl.reactions` gives it as a Polars DataFrame, as does
[`load_dataset()`](load_dataset.md#great_tables.load_dataset) with `tbl_type="polars"`. The examples gallery makes
tables from it in [Which Reactions Speed Up in the
Heat?](../examples/chemistry/arrhenius-parameters/index.md) and [How Long Pollutants Last in the
Air](../examples/chemistry/voc-lifetimes/index.md). The [*Working with
Datasets*](../user-guide/datasets.md) page of the **User Guide** has more on getting the datasets.

## Details

This is a dataset with 1,683 rows and 39 columns.

* `cmpd_name`: The name of the primary compound undergoing reaction with OH, nitrate radicals,
  ozone, or chlorine atoms.
* `cmpd_mwt`: The molecular weight of the compound in units of g/mol.
* `cmpd_formula`: The chemical formula of the compound.
* `cmpd_type`: The category of compounds that the `cmpd_name` falls under.
* `cmpd_smiles`: The SMILES (simplified molecular-input line-entry system) representation for the
  compound.
* `cmpd_inchi`: The InChI (International Chemical Identifier) representation for the compound.
* `cmpd_inchikey`: The InChIKey, which is a hashed InChI value, has a fixed length of 27 characters.
  These values can be used to more easily perform database searches of chemical compounds.
* `OH_k298`: Rate constant at 298 K for OH reactions.
* `OH_uncert`: Uncertainty as a percentage for certain OH reactions.
* `OH_u_fac`: Uncertainty as a plus/minus difference for certain OH reactions.
* `OH_A`, `OH_B`, `OH_n`: Extended temperature dependence parameters for bimolecular OH reactions,
  to be used in the Arrhenius expression: `k(T)=A exp(-B/T) (T/300)^n`. In that, `A` is expressed as
  cm\^3 molecules\^-1 s\^-1, `B` is in units of K, and `n` is dimensionless. Any missing values indicate
  that data is not available.
* `OH_t_low`, `OH_t_high`: The low and high temperature boundaries (in units of K) for which the
  `OH_A`, `OH_B`, and `OH_n` parameters are valid.
* `O3_k298`: Rate constant at 298 K for ozone reactions.
* `O3_uncert`: Uncertainty as a percentage for certain ozone reactions.
* `O3_u_fac`: Uncertainty as a plus/minus difference for certain ozone reactions.
* `O3_A`, `O3_B`, `O3_n`: Extended temperature dependence parameters for bimolecular ozone
  reactions, to be used in the Arrhenius expression: `k(T)=A exp(-B/T) (T/300)^n`. In that, `A` is
  expressed as cm\^3 molecules\^-1 s\^-1, `B` is in units of K, and `n` is dimensionless. Any missing
  values indicate that data is not available.
* `O3_t_low`, `O3_t_high`: The low and high temperature boundaries (in units of K) for which the
  `O3_A`, `O3_B`, and `O3_n` parameters are valid.
* `NO3_k298`: Rate constant at 298 K for NO3 reactions.
* `NO3_uncert`: Uncertainty as a percentage for certain NO3 reactions.
* `NO3_u_fac`: Uncertainty as a plus/minus difference for certain NO3 reactions.
* `NO3_A`, `NO3_B`, `NO3_n`: Extended temperature dependence parameters for bimolecular NO3
  reactions, to be used in the Arrhenius expression: `k(T)=A exp(-B/T) (T/300)^n`. In that, `A` is
  expressed as cm\^3 molecules\^-1 s\^-1, `B` is in units of K, and `n` is dimensionless. Any missing
  values indicate that data is not available.
* `NO3_t_low`, `NO3_t_high`: The low and high temperature boundaries (in units of K) for which the
  `NO3_A`, `NO3_B`, and `NO3_n` parameters are valid.
* `Cl_k298`: Rate constant at 298 K for Cl reactions.
* `Cl_uncert`: Uncertainty as a percentage for certain Cl reactions.
* `Cl_u_fac`: Uncertainty as a plus/minus difference for certain Cl reactions.
* `Cl_A`, `Cl_B`, `Cl_n`: Extended temperature dependence parameters for bimolecular Cl reactions,
  to be used in the Arrhenius expression: `k(T)=A exp(-B/T) (T/300)^n`. In that, `A` is expressed as
  cm\^3 molecules\^-1 s\^-1, `B` is in units of K, and `n` is dimensionless. Any missing values indicate
  that data is not available.
* `Cl_t_low`, `Cl_t_high`: The low and high temperature boundaries (in units of K) for which the
  `Cl_A`, `Cl_B`, and `Cl_n` parameters are valid.

## Preview

Here is the dataset as an interactive table. Each column has its dtype and a profile of its values,
and the rows can be sorted, searched, and filtered by any column.

*\[Rich HTML output --- view on the documentation site\]*
