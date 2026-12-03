# How Long Pollutants Last in the Air

| How Long Pollutants Last in the Air |  |  |  |  |
|----|----|----|----|----|
| Lifetimes of 14 volatile organic compounds against the atmosphere's oxidants |  |  |  |  |
| Compound | Formula | Lifetime against1 |  |  |
|  |  | OH | O₃ | NO₃ |
| Alkanes |  |  |  |  |
| ethane | C₂H₆ | 3w 2d | -- | -- |
| propane | C₃H₈ | 5d 5h | -- | -- |
| n-butane | C₄H₁₀ | 2d 10h | -- | -- |
| Alkenes |  |  |  |  |
| ethene | C₂H₄ | 16h 18m | 1w 3d | 15w 5d |
| propene | C₃H₆ | 5h 41m | 1d 13h | 2d 10h |
| Emitted by plants |  |  |  |  |
| isoprene | C₅H₈ | 1h 23m | 1d 7h | 51m 16s |
| α-pinene | C₁₀H₁₆ | 2h 37m | 4h 8m | 5m 22s |
| limonene | C₁₀H₁₆ | 50m 30s | 1h 48m | 2m 46s |
| Aromatics |  |  |  |  |
| benzene | C₆H₆ | 4d 19h | -- | -- |
| toluene | C₇H₈ | 1d 0h | -- | 50w 0d |
| m-xylene | C₈H₁₀ | 6h 0m | -- | 14w 2d |
| Oxygenates |  |  |  |  |
| methanol | CH₄O | 6d 14h | -- | 25w 3d |
| formaldehyde | CH₂O | 16h 20m | -- | 6w 0d |
| acetone | C₃H₆O | 4w 2d | -- | -- |
| 1 At typical levels: OH 2 × 10⁶ cm⁻³ by day, O₃ 30 ppb, NO₃ 20 ppt by night. A dash means a lifetime of more than a year, or no known reaction. |  |  |  |  |
| Bold marks the oxidant that removes each compound fastest. |  |  |  |  |
| Source: rate constants at 298 K from the reactions dataset. |  |  |  |  |

------------------------------------------------------------------------

## About the data

The [reactions](../../../reference/data.reactions.md#great_tables.data.reactions) dataset holds rate constants for the reactions of 1,683 compounds with the air's main oxidants: the hydroxyl radical (OH), ozone (O₃), the nitrate radical (NO₃) and chlorine atoms. A rate constant is hard to read on its own. Multiplied by a typical concentration of the oxidant and inverted, it becomes a lifetime: roughly how long a molecule lasts before it reacts. That shows which compounds linger for weeks, and which ones plants release only to lose within minutes after dark.

## How it's built

The table uses Polars.

1.  **A dictionary picks the compounds and groups them.** Its keys are names in the dataset and its values are the group labels, so the same dictionary filters the rows, orders them (by casting to a Polars `Enum`) and builds the `group` column for `groupname_col=`.
2.  **The lifetimes are computed in Polars**, one column per oxidant, as 1 / (k \[X\]) in seconds. A list comprehension writes the three expressions from the `oxidants` dictionary. Lifetimes beyond a year are set to null, because the oxidant plays no real part then.
3.  **Seconds become durations.** [fmt_duration()](../../../reference/GT.fmt_duration.md#great_tables.GT.fmt_duration) with `input_units="seconds"` writes `3w 2d` and `51m 16s`. `max_output_units=2` keeps the two largest units, and `trim_zero_units="leading"` keeps a zero that falls between them, so 1 day and 48 minutes reads `1d 0h` and doesn't look more precise than its neighbors.
4.  **The formulas and labels use chemical notation.** [fmt_chem()](../../../reference/GT.fmt_chem.md#great_tables.GT.fmt_chem) writes the subscripts in `C10H16`, and the labels `{O_3}` and `{NO_3}` in [cols_label()](../../../reference/GT.cols_label.md#great_tables.GT.cols_label) are set in units notation.
5.  **The fastest sink is bold.** A loop calls [tab_style()](../../../reference/GT.tab_style.md#great_tables.GT.tab_style) once per oxidant, with a Polars expression in `loc.body(rows=)` that compares that column with `pl.min_horizontal()` across all three. Bold, not color, marks the winner, and a source note says what it means.
6.  **Assumptions go in a footnote.** The lifetimes depend on the concentrations chosen, so [tab_footnote()](../../../reference/GT.tab_footnote.md#great_tables.GT.tab_footnote) states them on the spanner, along with what the dashes mean.

## The code

``` python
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
    .sub_missing(missing_text="--")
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
```

## API used

- [tab_header()](../../../reference/GT.tab_header.md#great_tables.GT.tab_header), [tab_stubhead()](../../../reference/GT.tab_stubhead.md#great_tables.GT.tab_stubhead), [tab_spanner()](../../../reference/GT.tab_spanner.md#great_tables.GT.tab_spanner), [cols_label()](../../../reference/GT.cols_label.md#great_tables.GT.cols_label), [tab_source_note()](../../../reference/GT.tab_source_note.md#great_tables.GT.tab_source_note)
- [fmt_chem()](../../../reference/GT.fmt_chem.md#great_tables.GT.fmt_chem), [fmt_duration()](../../../reference/GT.fmt_duration.md#great_tables.GT.fmt_duration), [sub_missing()](../../../reference/GT.sub_missing.md#great_tables.GT.sub_missing)
- [tab_style()](../../../reference/GT.tab_style.md#great_tables.GT.tab_style) with [text()](../../../reference/style.text.md#great_tables.style.text) and [body()](../../../reference/loc.body.md#great_tables.loc.body)
- [tab_footnote()](../../../reference/GT.tab_footnote.md#great_tables.GT.tab_footnote) with [spanner_labels()](../../../reference/loc.spanner_labels.md#great_tables.loc.spanner_labels)

See also the User Guide on [styling the table body](../../../user-guide/styling-the-table-body.md), [row selection](../../../user-guide/row-selection.md) and [more formatting](../../../user-guide/more-formatting.md).
