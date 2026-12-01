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
