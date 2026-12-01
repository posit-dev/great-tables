import polars as pl
import polars.selectors as cs

from great_tables import GT, data, loc

compounds = [
    "ethene",
    "propene",
    "1-butene",
    "(E)-2-butene",
    "1,3-butadiene",
    "isoprene",
    "methacrolein",
    "methyl vinyl ketone",
    "alpha-pinene",
    "beta-pinene",
    "limonene",
]

# The oxidants, with the labels of their spanners
oxidants = {"OH": "Reaction with OH", "O3": "Reaction with {{O_3}}"}

# The gas constant in kJ per mol and kelvin
R = 8.314462618e-3


def rate(ox: str, t: float) -> pl.Expr:
    """The rate constant at temperature `t`, from k(T) = A exp(-B/T) (T/300)^n."""
    n = pl.col(f"{ox}_n").fill_null(0)
    return pl.col(f"{ox}_A") * (-pl.col(f"{ox}_B") / t).exp() * (t / 300) ** n


arrhenius = (
    data.pl.reactions.filter(pl.col("cmpd_name").is_in(compounds))
    .sort(pl.col("cmpd_name").cast(pl.Enum(compounds)))
    .select(
        pl.col("cmpd_name")
        .str.replace("alpha-", "α-")
        .str.replace("beta-", "β-")
        .alias("compound"),
        *[
            expr
            for ox in oxidants
            for expr in [
                # The activation energy at 25 °C, E_a = R (B + nT)
                (R * (pl.col(f"{ox}_B") + pl.col(f"{ox}_n").fill_null(0) * 298.15)).alias(
                    ox + ".{{E_a}}, kJ/mol"
                ),
                (rate(ox, 308.15) / rate(ox, 298.15) - 1).alias(f"{ox}.Rate, 25→35 °C"),
                pl.col(f"{ox}_t_low").alias(f"{ox}.Valid range"),
                pl.col(f"{ox}_t_high").alias(f"{ox}.t_high"),
            ]
        ],
    )
)

arrhenius_table = (
    GT(arrhenius, rowname_col="compound")
    .tab_header(
        title="Which Reactions Speed Up in the Heat?",
        subtitle="Warmer air slightly slows the reactions with OH but speeds up those with ozone",
    )
    .tab_stubhead(label="Compound")
    .tab_spanner_delim(delim=".")
    .tab_spanner_label_with(fn=lambda ox: oxidants[ox])
    .fmt_number(columns=cs.contains("E_a"), decimals=1)
    .fmt_percent(columns=cs.ends_with("°C"), decimals=0, force_sign=True)
    .fmt_number(columns=cs.ends_with("t_high"), decimals=0, pattern="{x} K")
    .fmt_number(columns=cs.ends_with("Valid range"), decimals=0)
    .cols_merge_range(col_begin="OH.Valid range", col_end="OH.t_high")
    .cols_merge_range(col_begin="O3.Valid range", col_end="O3.t_high")
    .tab_footnote(
        footnote="The temperatures that the Arrhenius parameters were measured over.",
        locations=loc.column_labels(columns=cs.ends_with("Valid range")),
    )
    .tab_source_note(
        source_note="Eₐ is the activation energy at 25 °C. A negative one means the reaction "
        "slows as the air warms, which is typical of OH adding to a double bond."
    )
    .tab_source_note(source_note="Source: the reactions dataset.")
)

arrhenius_table
