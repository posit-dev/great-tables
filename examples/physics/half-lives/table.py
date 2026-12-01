import math

import polars as pl

from great_tables import GT, col_numeric, data, loc

known_for = {
    "H5": "Falls apart almost as soon as it forms",
    "Be8": "Its instability is why stars need the triple-alpha process",
    "Po212": "The shortest-lived link in thorium's decay chain",
    "O15": "Traces blood flow in PET scans",
    "F18": "The tracer in most PET scans",
    "Rn222": "Radon gas, seeping from rock into basements",
    "I131": "Treats thyroid cancer",
    "Co60": "Sterilizes medical equipment",
    "H3": "Tritium, which makes exit signs glow",
    "Cs137": "The main long-term contaminant after Chernobyl",
    "C14": "Radiocarbon dating",
    "Pu239": "Fuel for reactors and weapons",
    "U238": "Its half-life is close to the age of the Earth",
    "Bi209": "Thought to be stable until 2003",
    "Te128": "Among the longest half-lives ever measured",
}

YEAR = 365.25 * 24 * 3600

half_lives = (
    data.pl.nuclides.with_columns(a=pl.col("z") + pl.col("n"))
    .with_columns(key=pl.concat_str("element", "a"))
    .filter(pl.col("key").is_in(list(known_for)))
    .sort("half_life")
    .with_columns(
        nuclide=pl.concat_str(pl.lit("^{"), "a", pl.lit("}_{"), "z", pl.lit("}"), "element"),
        known_for=pl.col("key").replace_strict(known_for),
        seconds=pl.col("half_life"),
    )
    .select("nuclide", "known_for", "decay_1", "half_life", "seconds")
)

# Map the log of each half-life onto the palette, so every order of magnitude counts the same
to_color = col_numeric(palette="viridis", domain=[-23, 33])

half_lives_table = (
    GT(half_lives, rowname_col="nuclide")
    .tab_header(
        title="From Yoctoseconds to Septillions of Years",
        subtitle="Fifteen half-lives that span 55 orders of magnitude",
    )
    .fmt_chem(columns="nuclide")
    .cols_label(known_for="Known for", decay_1="Decay", half_life="Half-life", seconds="In seconds")
    .text_case_match(
        ("B-", "β⁻"),
        ("EC+B+", "β⁺"),
        ("A", "α"),
        ("2N", "2n"),
        ("2B-", "2β⁻"),
        locations=loc.body(columns="decay_1"),
    )
    # Each range of half-lives gets the formatter that reads best for it
    .fmt_number_si(columns="half_life", rows=pl.col("half_life") < 60, unit="s", n_sigfig=3)
    .fmt_duration(
        columns="half_life",
        rows=pl.col("half_life").is_between(60, YEAR, closed="left"),
        input_units="seconds",
        max_output_units=2,
    )
    .fmt_number(
        columns="half_life",
        rows=pl.col("half_life").is_between(YEAR, 1e12 * YEAR, closed="left"),
        scale_by=1 / YEAR,
        n_sigfig=3,
        compact=True,
        pattern="{x} years",
    )
    .fmt_scientific(
        columns="half_life",
        rows=pl.col("half_life") >= 1e12 * YEAR,
        scale_by=1 / YEAR,
        n_sigfig=3,
        pattern="{x} years",
    )
    .fmt_scientific(columns="seconds", n_sigfig=3)
    .data_color(columns="half_life", fn=lambda x: to_color([math.log10(v) for v in x]))
    .cols_align(align="center", columns="decay_1")
    .tab_source_note(
        source_note="Decay modes: α, alpha; β⁻, electron emission; β⁺, positron emission or "
        "electron capture; 2n, two neutrons; 2β⁻, two electrons at once."
    )
    .tab_source_note(source_note="Source: the nuclides dataset.")
)

half_lives_table
