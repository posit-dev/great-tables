import polars as pl

from great_tables import GT, data

elements = {
    "H": "Hydrogen",
    "He": "Helium",
    "Li": "Lithium",
    "Be": "Beryllium",
    "B": "Boron",
    "C": "Carbon",
    "N": "Nitrogen",
    "O": "Oxygen",
}

# Masses of the hydrogen atom and the neutron in u, and the energy of 1 u in MeV
M_H, M_N, U_MEV = 1.00782503207, 1.00866491595, 931.49410242

isotopes = (
    data.pl.nuclides.filter(pl.col("is_stable") == "TRUE", pl.col("element").is_in(list(elements)))
    .sort("z", "n")
    .with_columns(atomic_mass=pl.col("atomic_mass") / 1e6, a=pl.col("z") + pl.col("n"))
    .with_columns(
        # Isotope notation for `fmt_chem()`: the mass number above, the atomic number below
        isotope=pl.concat_str(pl.lit("^{"), "a", pl.lit("}_{"), "z", pl.lit("}"), "element"),
        element=pl.col("element").replace_strict(elements),
        abundance=pl.col("abundance") * 100,
        # The mass lost in binding the nucleons together, as energy per nucleon
        binding=(pl.col("z") * M_H + pl.col("n") * M_N - pl.col("atomic_mass"))
        * U_MEV
        / pl.col("a"),
    )
    .select("element", "isotope", "abundance", "atomic_mass", "binding", "radius", "radius_uncert")
)

isotopes_table = (
    GT(isotopes, rowname_col="isotope", groupname_col="element")
    .tab_header(
        title="The Stable Isotopes, Hydrogen to Oxygen",
        subtitle="Sixteen nuclei that never decay: how common each one is and how tightly it's bound",
    )
    .tab_stubhead(label="Isotope")
    .fmt_chem(columns="isotope")
    .cols_label(
        abundance="Abundance, %",
        atomic_mass="Atomic mass, {{u}}",
        binding="Binding energy, {{MeV}}",
        radius="Charge radius, {{fm}}",
    )
    .fmt_number(columns="abundance", decimals=2)
    .sub_small_vals(columns="abundance", threshold=0.01)
    .fmt_number(columns="atomic_mass", decimals=6)
    .fmt_number(columns="binding", decimals=3)
    .fmt_number(columns=["radius", "radius_uncert"], decimals=4)
    .cols_merge_uncert(col_val="radius", col_uncert="radius_uncert")
    .tab_source_note(
        source_note="Abundance is the share of an element's atoms that are this isotope. "
        "Binding energy is per nucleon, computed from the atomic masses."
    )
    .tab_source_note(source_note="Source: the nuclides dataset.")
)

isotopes_table
