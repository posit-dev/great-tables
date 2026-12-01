import math

import polars as pl

from great_tables import GT, data, nanoplot_options

compounds = {
    "ozone": "ozone",
    "hydrogen peroxide": "hydrogen peroxide",
    "nitrous acid": "nitrous acid",
    "nitric acid": "nitric acid",
    "formaldeyde": "formaldehyde",
    "acetaldehyde": "acetaldehyde",
    "acetone": "acetone",
    "glyoxal": "glyoxal",
    "methylglyoxal": "methylglyoxal",
    "biacetyl": "biacetyl",
    "methyl peroxide": "methyl hydroperoxide",
    "methyl nitrate": "methyl nitrate",
}

families = {
    "inorganic reactions": "Inorganic",
    "carbonyls": "Carbonyls",
    ":alpha:-dicarbonyls": "α-Dicarbonyls",
    "hydroperoxides": "Peroxides and nitrates",
    "organic nitrates": "Peroxides and nitrates",
}


def j_rate(sza: float) -> pl.Expr:
    """The photolysis rate at a solar zenith angle in degrees, J = l cos(χ)^m exp(-n sec(χ))."""
    cos_sza = math.cos(math.radians(sza))
    return pl.col("l") * cos_sza ** pl.col("m") * (-pl.col("n") / cos_sza).exp()


photolysis = (
    data.pl.photolysis.filter(pl.col("cmpd_name").is_in(list(compounds)))
    # Keep the first pathway listed for each compound
    .unique("cmpd_name", keep="first", maintain_order=True)
    .select(
        family=pl.col("type").replace_strict(families),
        compound=pl.col("cmpd_name").replace_strict(compounds),
        # Write the excited oxygen atom with a superscript term symbol
        reaction=pl.concat_str("cmpd_formula", pl.lit(" "), "products").str.replace(
            "(^1D)", "(¹D)", literal=True
        ),
        spectrum=pl.struct(x="wavelength_nm", y="sigma_298_cm2"),
        j_overhead=j_rate(0),
        lifetime_overhead=1 / j_rate(0),
        lifetime_low=1 / j_rate(60),
    )
)

photolysis_table = (
    GT(photolysis, rowname_col="compound", groupname_col="family")
    .tab_header(
        title="How Fast Sunlight Breaks Molecules Apart",
        subtitle="Each compound's absorption spectrum, and how long it lasts in the sun",
    )
    .tab_stubhead(label="Compound")
    .tab_spanner(label="Lifetime in sunlight", columns=["lifetime_overhead", "lifetime_low"])
    .cols_label(
        reaction="Pathway",
        spectrum="Absorption, 180–700 nm",
        j_overhead="{{J}}, {{s^-1}}",
        lifetime_overhead="Sun overhead",
        lifetime_low="Sun 30° high",
    )
    .fmt_chem(columns="reaction")
    .fmt_nanoplot(
        columns="spectrum",
        expand_x=[180, 700],
        options=nanoplot_options(
            show_data_points=False,
            data_line_type="straight",
        ),
    )
    .fmt_scientific(columns="j_overhead", decimals=1)
    .fmt_duration(
        columns=["lifetime_overhead", "lifetime_low"],
        input_units="seconds",
        max_output_units=2,
        trim_zero_units="leading",
    )
    .tab_source_note(
        source_note="The spectra share one wavelength axis, but each has its own vertical scale. "
        "J is the photolysis rate with the sun directly overhead."
    )
    .tab_source_note(source_note="Source: the photolysis dataset.")
)

photolysis_table
