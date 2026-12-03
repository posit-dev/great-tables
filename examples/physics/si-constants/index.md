# The Constants Behind the SI

| The Constants Behind the SI |  |  |  |  |
|----|----|----|----|----|
| Seven are fixed by definition; the rest are measured |  |  |  |  |
|  | Constant | Value | Relative uncertainty | Units |
| Exact, by definition1 |  |  |  |  |
| Δν_(Cs) | hyperfine transition frequency of Cs-133 | 9.192631770 × 10⁹ | exact | Hz |
| c | speed of light in vacuum | 2.99792458 × 10⁸ | exact | m s⁻¹ |
| h | Planck constant | 6.62607015 × 10⁻³⁴ | exact | J Hz⁻¹ |
| e | elementary charge | 1.602176634 × 10⁻¹⁹ | exact | C |
| k | Boltzmann constant | 1.380649 × 10⁻²³ | exact | J K⁻¹ |
| N_(A) | Avogadro constant | 6.02214076 × 10²³ | exact | mol⁻¹ |
| K_(cd) | luminous efficacy | 6.83 × 10² | exact | lm W⁻¹ |
| Measured |  |  |  |  |
| R_(∞) | Rydberg constant | 1.0973731568160 × 10⁷ | 1.9 × 10⁻¹² | m⁻¹ |
| α | fine-structure constant | 7.2973525693 × 10⁻³ | 1.5 × 10⁻¹⁰ | (dimensionless) |
| μ₀ | vacuum mag. permeability | 1.25663706212 × 10⁻⁶ | 1.5 × 10⁻¹⁰ | N A⁻² |
| m_(p) | proton mass | 1.67262192369 × 10⁻²⁷ | 3.0 × 10⁻¹⁰ | kg |
| m_(e) | electron mass | 9.1093837015 × 10⁻³¹ | 3.1 × 10⁻¹⁰ | kg |
| G | Newtonian constant of gravitation | 6.67430 × 10⁻¹¹ | 2.2 × 10⁻⁵ | m³ kg⁻¹ s⁻² |
| 1 Since the 2019 revision of the SI, these values define the units themselves. |  |  |  |  |
| Source: CODATA 2018 recommended values, published by NIST. |  |  |  |  |

------------------------------------------------------------------------

## About the data

The [constants](../../../reference/data.constants.md#great_tables.data.constants) dataset holds the 354 CODATA 2018 values for the fundamental physical constants. Since 2019, seven of them have exact values: the SI fixed them, and the second, meter, kilogram, ampere, kelvin, mole and candela are now defined from them. Every other constant is still measured. This table sets the seven beside six measured constants, so the contrast shows in the uncertainty column.

## How it's built

The table uses Polars.

1.  **One dictionary picks the rows, orders them and names them.** Its keys are the constants' names in the dataset, and its values are their symbols. Casting `name` to a Polars `Enum` built from the keys sorts the rows in the dictionary's order.
2.  **The symbols are written in units notation**, so [fmt_units()](../../../reference/GT.fmt_units.md#great_tables.GT.fmt_units) can typeset them: `N_A` becomes NA and `μ_0` becomes μ0. The same call formats the `units` column, turning `m^3 kg^-1 s^-2` into proper superscripts.
3.  **Two row groups split exact from measured.** The `kind` column comes from whether `uncert` is missing, and `groupname_col="kind"` makes it the grouping. `rowname_col="symbol"` puts the symbols in the stub.
4.  **Each value gets its own precision.** [fmt_scientific()](../../../reference/GT.fmt_scientific.md#great_tables.GT.fmt_scientific) takes `n_sigfig=`, but every constant has its own count, stored in `sf_value`. The loop makes one call per distinct count, targeting those rows with a Polars expression in `rows=`. [cols_hide()](../../../reference/GT.cols_hide.md#great_tables.GT.cols_hide) keeps `sf_value` out of sight; hidden columns can still drive formatting.
5.  **The uncertainty is relative**, computed in Polars as `uncert / |value|`, so a mass in kilograms and a frequency in hertz can be compared. It's shown to two figures, which is all a reader needs to see that G is known five orders of magnitude less well than the others.
6.  **Missing values say what they mean.** [sub_missing()](../../../reference/GT.sub_missing.md#great_tables.GT.sub_missing) writes "exact" where there's no uncertainty, and "(dimensionless)" for α, which has no units.
7.  **A footnote explains the first group.** [tab_footnote()](../../../reference/GT.tab_footnote.md#great_tables.GT.tab_footnote) with [loc.row_groups()](../../../reference/loc.row_groups.md#great_tables.loc.row_groups) attaches the mark to the group label rather than to any one row.

## The code

``` python
import polars as pl

from great_tables import GT, data, loc

# The constants to show, in table order, with each one's symbol in units notation
symbols = {
    "hyperfine transition frequency of Cs-133": "Δν_Cs",
    "speed of light in vacuum": "c",
    "Planck constant": "h",
    "elementary charge": "e",
    "Boltzmann constant": "k",
    "Avogadro constant": "N_A",
    "luminous efficacy": "K_cd",
    "Rydberg constant": "R_∞",
    "fine-structure constant": "α",
    "vacuum mag. permeability": "μ_0",
    "proton mass": "m_p",
    "electron mass": "m_e",
    "Newtonian constant of gravitation": "G",
}

si_constants = (
    data.pl.constants.filter(pl.col("name").is_in(list(symbols)))
    .sort(pl.col("name").cast(pl.Enum(list(symbols))))
    .with_columns(
        symbol=pl.col("name").replace_strict(symbols),
        rel_uncert=pl.col("uncert") / pl.col("value").abs(),
        kind=pl.when(pl.col("uncert").is_null())
        .then(pl.lit("Exact, by definition"))
        .otherwise(pl.lit("Measured")),
    )
    .select("kind", "symbol", "name", "value", "sf_value", "rel_uncert", "units")
)

si_table = (
    GT(si_constants, rowname_col="symbol", groupname_col="kind")
    .tab_header(
        title="The Constants Behind the SI",
        subtitle="Seven are fixed by definition; the rest are measured",
    )
    .cols_label(
        name="Constant",
        value="Value",
        rel_uncert="Relative uncertainty",
        units="Units",
    )
    .cols_hide(columns="sf_value")
    .fmt_units(columns=["symbol", "units"])
    .fmt_scientific(columns="rel_uncert", decimals=1)
    .sub_missing(columns="rel_uncert", missing_text="exact")
    .sub_missing(columns="units", missing_text="(dimensionless)")
    .tab_footnote(
        footnote="Since the 2019 revision of the SI, these values define the units themselves.",
        locations=loc.row_groups(rows="Exact, by definition"),
    )
    .tab_source_note(source_note="Source: CODATA 2018 recommended values, published by NIST.")
)

# Show each value to its own published number of significant figures
for n in si_constants["sf_value"].unique():
    si_table = si_table.fmt_scientific(columns="value", rows=pl.col("sf_value") == n, n_sigfig=n)

si_table
```

## API used

- [tab_header()](../../../reference/GT.tab_header.md#great_tables.GT.tab_header), [cols_label()](../../../reference/GT.cols_label.md#great_tables.GT.cols_label), [cols_hide()](../../../reference/GT.cols_hide.md#great_tables.GT.cols_hide), [tab_source_note()](../../../reference/GT.tab_source_note.md#great_tables.GT.tab_source_note)
- [fmt_scientific()](../../../reference/GT.fmt_scientific.md#great_tables.GT.fmt_scientific), [fmt_units()](../../../reference/GT.fmt_units.md#great_tables.GT.fmt_units), [sub_missing()](../../../reference/GT.sub_missing.md#great_tables.GT.sub_missing)
- [tab_footnote()](../../../reference/GT.tab_footnote.md#great_tables.GT.tab_footnote) with [row_groups()](../../../reference/loc.row_groups.md#great_tables.loc.row_groups)

See also the User Guide on [formatting values](../../../user-guide/formatting-values.md), [substituting values](../../../user-guide/substituting-values.md) and [footnotes](../../../user-guide/footnotes.md).
