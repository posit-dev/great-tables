# GT.fmt_chem()

Format chemical formulas.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_formats.py#L3381-L3606)

``` python
GT.fmt_chem(
    columns=None,
    rows=None,
)
```

Chemical formulas are usually stored as plain text, such as `"C2H4O"` for acetaldehyde, since the subscripts and superscripts that they need can't be held in a data column. The [`fmt_chem()`](../reference/GT.fmt_chem.md#great_tables.GT.fmt_chem) method reads text written in a compact chemistry notation and typesets it, so that `"C2H4O"` is displayed as C₂H₄O and a whole reaction like `"2 CH3OH -> CH3OCH3 + H2O"` is displayed as 2 CH₃OH → CH₃OCH₃ + H₂O.

Numbers following an element or a closing bracket become subscripts, while charges are written with a trailing `"+"` or `"-"` (as in `"H+"` or `"[AgCl2]-"`) or after a caret (as in `"CrO4^2-"`), and they become superscripts with a true minus sign (giving CrO₄²⁻). A number placed before a formula is a stoichiometric coefficient, and it is set apart from the formula with a thin space (as in `"2H2O2"` and `"1/2 H2O"`). Isotopes are written with their mass and atomic numbers before the element symbol (`"^{227}_{90}Th"` or `"^227_90Th"`), and these are stacked one over the other.

Reactions can use a range of arrows, including `"->"` for →, `"<=>"` for the equilibrium arrow ⇌, and `"<->"` for ↔, and addition compounds can be joined with a center dot by writing a `"."` or `"*"` with spaces around it (as in `"KCr(SO4)2 . 12 H2O"`). Variables like the *x* in `"NO_x"` are set in italics, Greek letters are written by name between colons (as in `":delta: ^13C"`), and single and double bonds (written as `"-"` and `"="`) are kept as they are. The notation is described in full in the *How to use chemistry notation* section below, and it is typeset in both HTML and LaTeX output.

Chemistry notation can also be used in labels and in units within `"%"` characters (e.g., `"{{%O3%}}"` in [`cols_label()`](../reference/GT.cols_label.md#great_tables.GT.cols_label)), and [`fmt_units()`](../reference/GT.fmt_units.md#great_tables.GT.fmt_units) formats body cells holding units of measurement. The [*Chemical Formulas*](../user-guide/more-formatting.md#chemical-formulas) section of the **User Guide** has more examples.

## Parameters

`columns: SelectExpr = None`  
The columns to target. Can either be a single column name or a series of column names provided in a list.

`rows: RowSelectExpr = None`  
In conjunction with `columns=`, we can specify which of their rows should undergo formatting. The default is all rows, resulting in all rows in targeted columns being formatted. Alternatively, we can supply a row index, a list of row indices, or (for Polars DataFrames) a Polars expression such as `pl.col("x") > 0`.

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Compatibility Of Formatting Function With Data Values

[`fmt_chem()`](../reference/GT.fmt_chem.md#great_tables.GT.fmt_chem) is compatible with body cells that hold strings (as found in the string columns of Pandas and Polars DataFrames). Any other types of body cells are ignored during formatting. This is to say that cells of incompatible data types may be targeted, but there will be no attempt to format them, so a number like `12` is left as it is.

An ignored cell keeps the output of any formatter applied to it earlier, which means that a column with mixed types can be formatted by several formatters in turn. Missing values are left unformatted as well, and they can be replaced with [`sub_missing()`](../reference/GT.sub_missing.md#great_tables.GT.sub_missing).

## How To Use Chemistry Notation

The chemistry notation involves a shorthand for writing chemical formulas and reactions. It should feel familiar in its basic usage and the more advanced typesetting tries to limit the amount of syntax needed. The following table shows the supported features, with inputs and an approximation of how they are displayed (the subscripts and superscripts are set with HTML elements, rather than with the Unicode characters used here).

| Feature | Input | Displayed as |
|----|----|----|
| Subscripts | `"CH3O2"`, `"(NH4)2S"` | CH₃O₂, (NH₄)₂S |
| Charges | `"H+"`, `"[AgCl2]-"` | H⁺, \[AgCl₂\]⁻ |
| Numbered charges | `"CrO4^2-"`, `"Fe^n+"`, `"Y^{99+}"` | CrO₄²⁻, Feⁿ⁺, Y⁹⁹⁺ |
| Stoichiometry | `"2H2O2"`, `"2 H2O2"`, `"0.5 H2O"` | 2 H₂O₂, 0.5 H₂O |
| Fractions | `"1/2 H2O"`, `"(1/2) H2O"` | 1/2 H₂O, (1/2) H₂O |
| Italics | `"NO_x"`, `"x Na(NH4)HPO4"`, `"*n* H2O"` | NOₓ, *x* Na(NH₄)HPO₄, *n* H₂O |
| Isotopes | `"^{227}_{90}Th"`, `"^227_90Th"` | ²²⁷₉₀Th (stacked) |
| Nuclides | `"^{0}_{-1}n^{-}"`, `"^0_-1n-"` | ⁰₋₁n⁻ (stacked) |
| Arrows | `"->"`, `"<-"`, `"<->"`, `"<-->"` | →, ←, ↔, ↔ |
| Equilibria | `"<=>"`, `"<=>>"`, `"<<=>"` | ⇌, ⇀, ↽ |
| Center dots | `"CuSO4 . 5 H2O"`, `"CuSO4 * 5 H2O"` | CuSO₄ · 5 H₂O |
| Bonds | `"C6H5-CHO"`, `"CH3CH=CH2"` | C₆H₅-CHO, CH₃CH=CH₂ |
| Greek letters | `":delta: ^13C"` | δ¹³C |

A stoichiometric value is separated from its formula by a thin space, whether or not there is a space between them in the input. Standalone lowercase letters that are variables (like the *x* in `"NO_x"`) are italicized automatically, and any other text can be italicized by putting it between `"*"` characters. Isotopes and nuclides have their mass number placed above their atomic number, both to the left of the element symbol (with `"^13C"`, only the mass number is given).

In a reaction, the `"+"` signs between the reactants or products should have a space on either side, since a `"+"` that ends a formula is read as a charge (as in `"Na+ + Cl-"`, which is displayed as Na⁺ + Cl⁻). The arrows are given a space on either side in the output, whether or not they have them in the input.

## Examples

Let's use the [reactions](../reference/data.reactions.md#great_tables.data.reactions) dataset and create a table of gas-phase reaction rate constants for selected terminal alkenes. The `cmpd_formula` column contains chemical formulas and [`fmt_chem()`](../reference/GT.fmt_chem.md#great_tables.GT.fmt_chem) will render them with properly subscripted numerals. Notice that the column labels for O₃ and NO₃ use the `{%...%}` chemistry notation within [cols_label()](../reference/GT.cols_label.md#great_tables.GT.cols_label).

``` python
import polars as pl
import polars.selectors as cs
from great_tables import GT, data

reactions_mini = (
    data.pl.reactions
    .filter(
        (pl.col("cmpd_type") == "terminal monoalkene")
        & pl.col("cmpd_name").str.starts_with("1-")
    )
    .select("cmpd_name", "cmpd_formula", cs.ends_with("k298"))
)

(
    GT(reactions_mini)
    .tab_header(title="Gas-Phase Reactions of Selected Terminal Alkenes")
    .tab_spanner(
        label="Reaction Rate Constant at 298 K",
        columns=cs.ends_with("k298"),
    )
    .fmt_chem(columns="cmpd_formula")
    .fmt_scientific(columns=cs.ends_with("k298"))
    .sub_missing()
    .cols_label(
        cmpd_name="Alkene",
        cmpd_formula="Formula",
        OH_k298="OH",
        O3_k298="{{%O3%}}",
        NO3_k298="{{%NO3%}}",
        Cl_k298="Cl",
    )
    .opt_align_table_header(align="left")
)
```

| Gas-Phase Reactions of Selected Terminal Alkenes |  |  |  |  |  |
|----|----|----|----|----|----|
| Alkene | Formula | Reaction Rate Constant at 298 K |  |  |  |
|  |  | OH | O₃ | NO₃ | Cl |
| 1-butene | C₄H₈ | 3.10 × 10⁻¹¹ | 1.00 × 10⁻¹⁷ | 1.30 × 10⁻¹⁴ | 3.00 × 10⁻¹⁰ |
| 1-pentene | C₅H₁₀ | 3.22 × 10⁻¹¹ | 1.06 × 10⁻¹⁷ | 1.50 × 10⁻¹⁴ | 4.20 × 10⁻¹⁰ |
| 1-hexene | C₆H₁₂ | 3.70 × 10⁻¹¹ | 1.15 × 10⁻¹⁷ | 1.80 × 10⁻¹⁴ | 4.00 × 10⁻¹⁰ |
| 1-heptene | C₇H₁₄ | 3.88 × 10⁻¹¹ | 1.16 × 10⁻¹⁷ | 2.00 × 10⁻¹⁴ | 4.40 × 10⁻¹⁰ |
| 1-octene | C₈H₁₆ | 3.44 × 10⁻¹¹ | 1.01 × 10⁻¹⁷ | 2.50 × 10⁻¹⁴ | 5.50 × 10⁻¹⁰ |
| 1-nonene | C₉H₁₈ | 4.32 × 10⁻¹¹ | 9.90 × 10⁻¹⁸ | -- | 5.90 × 10⁻¹⁰ |
| 1-decene | C₁₀H₂₀ | 4.61 × 10⁻¹¹ | 1.11 × 10⁻¹⁷ | 2.60 × 10⁻¹⁴ | -- |
| 1-undecene | C₁₁H₂₂ | 4.79 × 10⁻¹¹ | 1.03 × 10⁻¹⁷ | -- | -- |
| 1-dodecene | C₁₂H₂₄ | 5.03 × 10⁻¹¹ | 1.03 × 10⁻¹⁷ | 2.80 × 10⁻¹⁴ | -- |
| 1-tridecene | C₁₃H₂₆ | 5.09 × 10⁻¹¹ | 9.60 × 10⁻¹⁸ | -- | -- |
| 1-tetradecene | C₁₄H₂₈ | 4.96 × 10⁻¹¹ | 9.70 × 10⁻¹⁸ | 2.80 × 10⁻¹⁴ | -- |

The [photolysis](../reference/data.photolysis.md#great_tables.data.photolysis) dataset contains photolysis pathways where both the `cmpd_formula` and `products` columns hold chemistry notation. We can format both columns with [`fmt_chem()`](../reference/GT.fmt_chem.md#great_tables.GT.fmt_chem) and use [cols_merge()](../reference/GT.cols_merge.md#great_tables.GT.cols_merge) to combine the compound name with its formatted formula.

``` python
photolysis_mini = (
    data.pl.photolysis
    .filter(pl.col("cmpd_name").is_in([
        "hydrogen peroxide", "nitrous acid",
        "nitric acid", "acetaldehyde",
        "methyl peroxide", "methyl nitrate",
        "ethyl nitrate", "isopropyl nitrate",
    ]))
    .select(pl.exclude("l", "m", "n", "quantum_yield", "type"))
)

(
    GT(photolysis_mini)
    .tab_header(title="Photolysis Pathways of Selected VOCs")
    .fmt_chem(columns=["cmpd_formula", "products"])
    .cols_merge(
        columns=["cmpd_name", "cmpd_formula"],
        pattern="{0}, {1}",
    )
    .cols_label(cmpd_name="Compound", products="Products")
    .cols_hide(columns=["wavelength_nm", "sigma_298_cm2"])
    .opt_align_table_header(align="left")
)
```

| Photolysis Pathways of Selected VOCs |                 |
|--------------------------------------|-----------------|
| Compound                             | Products        |
| hydrogen peroxide, H₂O₂              | → OH + OH       |
| nitrous acid, HONO                   | → OH + NO       |
| nitric acid, HNO₃                    | → OH + NO₂      |
| acetaldehyde, CH₃CHO                 | → HCO + CH₃     |
| methyl peroxide, CH₃OOH              | → CH₃O + OH     |
| methyl nitrate, CH₃ONO₂              | → CH₃O + NO₂    |
| ethyl nitrate, C₂H₅ONO₂              | → C₂H₅O + NO₂   |
| isopropyl nitrate, i-C₃H₇ONO₂        | → i-C₃H₇O + NO₂ |

The [nuclides](../reference/data.nuclides.md#great_tables.data.nuclides) dataset contains isotope data with nuclide notation (e.g., `"^{12}_{6}C"`) that [`fmt_chem()`](../reference/GT.fmt_chem.md#great_tables.GT.fmt_chem) renders with properly overstruck mass and atomic numbers. Here we show isotopes of hydrogen and carbon.

``` python
from great_tables import md

nuclides_mini = (
    data.pl.nuclides
    .filter(pl.col("element").is_in(["H", "C"]))
    .with_columns(pl.col("nuclide").str.replace(r"[0-9]+$", ""))
    .select("nuclide", "atomic_mass", "half_life", "decay_1", "is_stable")
)

stable = (
    nuclides_mini.with_row_index()
    .filter(pl.col("is_stable") == "TRUE")["index"].to_list()
)
unstable = (
    nuclides_mini.with_row_index()
    .filter(pl.col("is_stable") == "FALSE")["index"].to_list()
)

(
    GT(nuclides_mini, rowname_col="nuclide")
    .tab_header(title="Isotopes of Hydrogen and Carbon")
    .tab_stubhead(label="Isotope")
    .fmt_chem(columns="nuclide")
    .fmt_scientific(columns="half_life")
    .fmt_number(columns="atomic_mass", decimals=4, scale_by=1 / 1e6)
    .sub_missing(
        columns="half_life", rows=stable, missing_text=md("**STABLE**")
    )
    .sub_missing(columns="half_life", rows=unstable)
    .sub_missing(columns="decay_1")
    .cols_hide(columns="is_stable")
    .cols_align(align="center", columns="decay_1")
    .cols_label(decay_1="Decay Mode")
    .opt_align_table_header(align="left")
    .opt_vertical_padding(scale=0.5)
)
```

[TABLE]
