import polars as pl

from great_tables import GT, data, loc, style

compounds = {
    "ethane": "Alkanes",
    "propane": "Alkanes",
    "n-butane": "Alkanes",
    "ethene": "Alkenes",
    "propene": "Alkenes",
    "isoprene": "Emitted by plants",
    "alpha-pinene": "Emitted by plants",
    "limonene": "Emitted by plants",
    "benzene": "Aromatics",
    "toluene": "Aromatics",
    "m-xylene": "Aromatics",
    "methanol": "Oxygenates",
    "formaldehyde": "Oxygenates",
    "acetone": "Oxygenates",
}

# Typical concentrations of each oxidant, in molecules per cm^3
oxidants = {"OH": 2.0e6, "O3": 7.0e11, "NO3": 5.0e8}
YEAR = 365.25 * 24 * 3600

lifetimes = (
    data.pl.reactions.filter(pl.col("cmpd_name").is_in(list(compounds)))
    .sort(pl.col("cmpd_name").cast(pl.Enum(list(compounds))))
    .select(
        pl.col("cmpd_name").replace_strict(compounds).alias("group"),
        pl.col("cmpd_name").str.replace("alpha-", "α-").alias("name"),
        pl.col("cmpd_formula").alias("formula"),
        # A lifetime is 1 / (k [X]), in seconds
        *[(1 / (pl.col(f"{ox}_k298") * conc)).alias(ox) for ox, conc in oxidants.items()],
    )
    # Past a year, that oxidant doesn't matter
    .with_columns(pl.when(pl.col(ox) < YEAR).then(pl.col(ox)).alias(ox) for ox in oxidants)
)

lifetimes_table = (
    GT(lifetimes, rowname_col="name", groupname_col="group")
    .tab_header(
        title="How Long Pollutants Last in the Air",
        subtitle="Lifetimes of 14 volatile organic compounds against the atmosphere's oxidants",
    )
    .tab_stubhead(label="Compound")
    .tab_spanner(label="Lifetime against", columns=list(oxidants), id="lifetime")
    .cols_label(formula="Formula", O3="{{O_3}}", NO3="{{NO_3}}")
    .fmt_chem(columns="formula")
    .fmt_duration(
        columns=list(oxidants),
        input_units="seconds",
        max_output_units=2,
        trim_zero_units="leading",
    )
    .sub_missing(missing_text="—")
    .tab_footnote(
        footnote="At typical levels: OH 2 × 10⁶ cm⁻³ by day, O₃ 30 ppb, NO₃ 20 ppt by night. "
        "A dash means a lifetime of more than a year, or no known reaction.",
        locations=loc.spanner_labels(ids=["lifetime"]),
    )
    .tab_source_note(source_note="Bold marks the oxidant that removes each compound fastest.")
    .tab_source_note(source_note="Source: rate constants at 298 K from the reactions dataset.")
)

# Bold each compound's shortest lifetime
for ox in oxidants:
    lifetimes_table = lifetimes_table.tab_style(
        style=style.text(weight="bold"),
        locations=loc.body(columns=ox, rows=pl.col(ox) == pl.min_horizontal(list(oxidants))),
    )

lifetimes_table
