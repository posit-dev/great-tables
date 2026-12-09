# From Yoctoseconds to Septillions of Years

*\[Rich HTML output --- view on the documentation site\]*

# About the data

The [nuclides](../../../reference/data.nuclides.md#great_tables.data.nuclides) dataset gives the half-life of each radioactive nuclide in seconds. That's one
unit for a range no single unit suits: hydrogen-5 lasts 10`<sup>`{=html}-22`</sup>`{=html} seconds and
tellurium-128 about 10`<sup>`{=html}32`</sup>`{=html}. The fifteen nuclides here are spread across that range,
and most are known for something outside the lab.

# How it's built

The table uses Polars.

1.  **The rows are picked by key.** A key like `C14` is built from `element` and the mass
    number, and the `known_for` dictionary both chooses the rows and supplies their
    descriptions. Sorting by `half_life` turns the table into a scale from shortest to longest.
2.  **One column gets four formatters**, each on its own range of rows, chosen with a Polars
    expression in `rows=`:
    * under a minute, [fmt\_number\_si()](../../../reference/GT.fmt_number_si.md#great_tables.GT.fmt_number_si) with `unit="s"` picks the SI prefix: 86.1 ys
      (yoctoseconds), 294 ns;
    * up to a year, [fmt\_duration()](../../../reference/GT.fmt_duration.md#great_tables.GT.fmt_duration) writes days, hours and minutes, keeping the two
      largest units with `max_output_units=2`;
    * up to a trillion years, [fmt\_number()](../../../reference/GT.fmt_number.md#great_tables.GT.fmt_number) with `compact=True` and `scale_by=` converts
      to years and writes 5.70K;
    * beyond that, [fmt\_scientific()](../../../reference/GT.fmt_scientific.md#great_tables.GT.fmt_scientific) takes over.
3.  **The color follows the logarithm.** On a linear scale, every half-life but the last would
    be the same color. [data\_color()](../../../reference/GT.data_color.md#great_tables.GT.data_color) accepts a function in `fn=`, so the code takes the
    log of each value and hands it to a [col\_numeric()](../../../reference/col_numeric.md#great_tables.col_numeric) color scale with a domain from
    10`<sup>`{=html}-23`</sup>`{=html} to 10`<sup>`{=html}33`</sup>`{=html} seconds. The column keeps its raw seconds, so the
    formatters above still work on them.
4.  **The exact values stay in view.** The `seconds` column is a copy of `half_life`, formatted
    with [fmt\_scientific()](../../../reference/GT.fmt_scientific.md#great_tables.GT.fmt_scientific), so the exponent shows the order of magnitude directly.
5.  **The decay codes become symbols.** The dataset writes `B-` and `A`. [text\_case\_match()](../../../reference/GT.text_case_match.md#great_tables.GT.text_case_match)
    swaps each whole value for its symbol (β⁻, α), and `locations=` limits that to the decay
    column. A source note spells the symbols out.

# The code

```python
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
```

# API used

* [tab\_header()](../../../reference/GT.tab_header.md#great_tables.GT.tab_header), [cols\_label()](../../../reference/GT.cols_label.md#great_tables.GT.cols_label), [cols\_align()](../../../reference/GT.cols_align.md#great_tables.GT.cols_align), [tab\_source\_note()](../../../reference/GT.tab_source_note.md#great_tables.GT.tab_source_note)
* [fmt\_chem()](../../../reference/GT.fmt_chem.md#great_tables.GT.fmt_chem), [fmt\_number\_si()](../../../reference/GT.fmt_number_si.md#great_tables.GT.fmt_number_si), [fmt\_duration()](../../../reference/GT.fmt_duration.md#great_tables.GT.fmt_duration), [fmt\_number()](../../../reference/GT.fmt_number.md#great_tables.GT.fmt_number),
  [fmt\_scientific()](../../../reference/GT.fmt_scientific.md#great_tables.GT.fmt_scientific)
* [data\_color()](../../../reference/GT.data_color.md#great_tables.GT.data_color) with [col\_numeric()](../../../reference/col_numeric.md#great_tables.col_numeric)
* [text\_case\_match()](../../../reference/GT.text_case_match.md#great_tables.GT.text_case_match)

See also the User Guide on [colorizing with data](../../../user-guide/colorizing-with-data.md),
[more formatting](../../../user-guide/more-formatting.md) and
[text transforms](../../../user-guide/text-transforms.md).
