# The Stable Isotopes, Hydrogen to Oxygen

*\[Rich HTML output --- view on the documentation site\]*

# About the data

The [nuclides](../../../reference/data.nuclides.md#great_tables.data.nuclides) dataset describes all 3,383 known nuclides, the stable and the radioactive. Only 16
of the nuclides of the first eight elements are stable, and they're the ones this table shows.
Most elements are dominated by a single isotope, and the binding energy shows why helium-4 is
so common: it's bound far more tightly than its neighbors.

# How it's built

The table uses Polars.

1.  **The isotope notation is built in Polars** as a string like `^{12}_{6}C`, with the mass
    number after `^` and the atomic number after `_`. [fmt\_chem()](../../../reference/GT.fmt_chem.md#great_tables.GT.fmt_chem) reads that notation and
    stacks the two numbers before the symbol, as in a textbook.
2.  **Each element is a row group.** A dictionary maps the symbols in `element` to names, and
    `groupname_col="element"` turns the names into group labels. Sorting by `z` and `n` first
    puts the groups and the isotopes inside them in order.
3.  **A column is computed from the data.** The binding energy per nucleon is the mass lost when
    the protons and neutrons come together, converted to energy and divided by the mass number.
    It's one Polars expression, using constants defined at the top of the code.
4.  **Units go in the column labels.** [cols\_label()](../../../reference/GT.cols_label.md#great_tables.GT.cols_label) reads units notation inside `{ }`,
    so `"Charge radius, {{fm}}"` sets the unit apart from the label. The same notation
    handles exponents and subscripts when a unit needs them.
5.  **The trace isotopes stay readable.** Helium-3 makes up about 0.0002% of helium, which
    would round to 0.00. [sub\_small\_vals()](../../../reference/GT.sub_small_vals.md#great_tables.GT.sub_small_vals) shows it as \<0.01 instead, so it doesn't look
    absent.
6.  **Each uncertainty sits beside its value.** [cols\_merge\_uncert()](../../../reference/GT.cols_merge_uncert.md#great_tables.GT.cols_merge_uncert) folds
    `radius_uncert` into `radius` as `0.8783 ± 0.0086` and drops the uncertainty column. Both
    columns are formatted first with [fmt\_number()](../../../reference/GT.fmt_number.md#great_tables.GT.fmt_number), so the merge combines formatted values.

# The code

```python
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
```

# API used

* [tab\_header()](../../../reference/GT.tab_header.md#great_tables.GT.tab_header), [tab\_stubhead()](../../../reference/GT.tab_stubhead.md#great_tables.GT.tab_stubhead), [cols\_label()](../../../reference/GT.cols_label.md#great_tables.GT.cols_label), [tab\_source\_note()](../../../reference/GT.tab_source_note.md#great_tables.GT.tab_source_note)
* [fmt\_chem()](../../../reference/GT.fmt_chem.md#great_tables.GT.fmt_chem), [fmt\_number()](../../../reference/GT.fmt_number.md#great_tables.GT.fmt_number), [sub\_small\_vals()](../../../reference/GT.sub_small_vals.md#great_tables.GT.sub_small_vals)
* [cols\_merge\_uncert()](../../../reference/GT.cols_merge_uncert.md#great_tables.GT.cols_merge_uncert)

See also the User Guide on [merging columns](../../../user-guide/merging-columns.md),
[column labels](../../../user-guide/column-labels.md) and
[more formatting](../../../user-guide/more-formatting.md).
