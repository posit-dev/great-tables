# Which Reactions Speed Up in the Heat?

| Which Reactions Speed Up in the Heat? |  |  |  |  |  |  |
|----|----|----|----|----|----|----|
| Warmer air slightly slows the reactions with OH but speeds up those with ozone |  |  |  |  |  |  |
| Compound | Reaction with OH |  |  | Reaction with O₃ |  |  |
|  | E_(a), kJ/mol | Rate, 25→35 °C | Valid range1 | E_(a), kJ/mol | Rate, 25→35 °C | Valid range1 |
| ethene | −3.6 | −5% | 290-425 K | 20.8 | +31% | 180-360 K |
| propene | −3.3 | −4% | 165-608 K | 15.6 | +23% | 230-370 K |
| 1-butene | −3.9 | −5% | 290-430 K | 14.6 | +21% | 220-370 K |
| (E)-2-butene | −5.8 | −7% | 295-800 K | 8.8 | +12% | 220-370 K |
| 1,3-butadiene | −4.4 | −6% | 240-673 K | 19.0 | +28% | 231-324 K |
| isoprene | −3.2 | −4% | 240-430 K | 16.6 | +24% | 240-360 K |
| methacrolein | −3.2 | −4% | 230-380 K | 17.5 | +26% | 240-330 K |
| methyl vinyl ketone | −5.1 | −6% | 230-380 K | 12.6 | +18% | 240-330 K |
| α-pinene | −3.4 | −4% | 240-360 K | 5.3 | +7% | 240-370 K |
| β-pinene | −3.8 | −5% | 240-420 K | 10.6 | +15% | 290-370 K |
| limonene | −3.9 | −5% | 220-363 K | 6.4 | +9% | 290-370 K |
| 1 The temperatures that the Arrhenius parameters were measured over. |  |  |  |  |  |  |
| Eₐ is the activation energy at 25 °C. A negative one means the reaction slows as the air warms, which is typical of OH adding to a double bond. |  |  |  |  |  |  |
| Source: the reactions dataset. |  |  |  |  |  |  |

------------------------------------------------------------------------

## About the data

Besides each rate constant at 25 °C, the [reactions](../../../reference/data.reactions.md#great_tables.data.reactions) dataset gives the parameters that describe how it changes with temperature: k(T) = A exp(-B/T) (T/300)n, along with the range of temperatures they were measured over. Those parameters are hard to compare by eye, so the table turns them into two quantities that are easier to read: the activation energy, and how much faster or slower the reaction runs on a day 10 °C warmer. The compounds are alkenes, including the ones that trees release, and the pattern is clear: OH reacts a little more slowly in warmer air, while ozone reacts faster.

## How it's built

The table uses Polars.

1.  **The quantities are computed in Polars.** A small `rate()` function returns a Polars expression for k(T), so the rate change is `rate(ox, 308.15) / rate(ox, 298.15) - 1`. The activation energy is R (B + nT). A nested list comprehension writes the same four columns for each oxidant.
2.  **The column names carry the structure.** The columns are named like `OH.Valid range` and `O3.Valid range`. [tab_spanner_delim()](../../../reference/GT.tab_spanner_delim.md#great_tables.GT.tab_spanner_delim) splits each name at the `.`, makes the first part a spanner and the second the column label, so the three labels are written once in the code rather than once per oxidant.
3.  **The spanners are relabeled.** [tab_spanner_label_with()](../../../reference/GT.tab_spanner_label_with.md#great_tables.GT.tab_spanner_label_with) runs a function over the spanner labels. Here the function looks each one up in `oxidants`, which turns `O3` into `Reaction with {{O_3}}`, set in units notation. The labels can use units notation too, as in `{E_a}, kJ/mol`.
4.  **Selectors pick a column of each kind.** `cs.contains("E_a")` and `cs.ends_with("°C")` from `polars.selectors` find the matching column under both spanners, so each format is written once. [fmt_percent()](../../../reference/GT.fmt_percent.md#great_tables.GT.fmt_percent) with `force_sign=True` puts a `+` in front of the increases.
5.  **Two columns become a range.** [cols_merge_range()](../../../reference/GT.cols_merge_range.md#great_tables.GT.cols_merge_range) joins the low and high temperatures into `290-425 K` and hides the second column. Only the high end gets the `pattern="{x} K"`, so the unit is written once.
6.  **One footnote, two marks.** [tab_footnote()](../../../reference/GT.tab_footnote.md#great_tables.GT.tab_footnote) targets both `Valid range` labels with a selector in [loc.column_labels()](../../../reference/loc.column_labels.md#great_tables.loc.column_labels), and the note appears once in the footer.

## The code

``` python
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
```

## API used

- [tab_header()](../../../reference/GT.tab_header.md#great_tables.GT.tab_header), [tab_stubhead()](../../../reference/GT.tab_stubhead.md#great_tables.GT.tab_stubhead), [tab_source_note()](../../../reference/GT.tab_source_note.md#great_tables.GT.tab_source_note)
- [tab_spanner_delim()](../../../reference/GT.tab_spanner_delim.md#great_tables.GT.tab_spanner_delim), [tab_spanner_label_with()](../../../reference/GT.tab_spanner_label_with.md#great_tables.GT.tab_spanner_label_with)
- [fmt_number()](../../../reference/GT.fmt_number.md#great_tables.GT.fmt_number), [fmt_percent()](../../../reference/GT.fmt_percent.md#great_tables.GT.fmt_percent)
- [cols_merge_range()](../../../reference/GT.cols_merge_range.md#great_tables.GT.cols_merge_range)
- [tab_footnote()](../../../reference/GT.tab_footnote.md#great_tables.GT.tab_footnote) with [column_labels()](../../../reference/loc.column_labels.md#great_tables.loc.column_labels)

See also the User Guide on [making spanners from column names](../../../user-guide/column-labels.md#making-spanners-from-column-names), [merging columns](../../../user-guide/merging-columns.md) and [footnotes](../../../user-guide/footnotes.md).
