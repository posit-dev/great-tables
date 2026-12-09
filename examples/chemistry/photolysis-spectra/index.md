# How Fast Sunlight Breaks Molecules Apart

*\[Rich HTML output --- view on the documentation site\]*

# About the data

Some molecules in the air are broken apart by sunlight itself. How quickly depends on which
wavelengths a molecule absorbs, and the [photolysis](../../../reference/data.photolysis.md#great_tables.data.photolysis) dataset holds each compound's absorption
spectrum as two comma-separated strings, one of wavelengths and one of cross sections. It also
gives three parameters, `l`, `m` and `n`, for the photolysis rate as a function of the sun's
angle: J = l cos(χ)`<sup>`{=html}m`</sup>`{=html} exp(-n sec χ). Nitrous acid absorbs the near-UV light that
reaches the ground, and lasts minutes. Nitric acid absorbs mostly at wavelengths the ozone layer
filters out, and lasts weeks.

# How it's built

The table uses Polars.

1.  **A spectrum is one cell.** `pl.struct(x="wavelength_nm", y="sigma_298_cm2")` packs the two
    strings into a struct. [fmt\_nanoplot()](../../../reference/GT.fmt_nanoplot.md#great_tables.GT.fmt_nanoplot) reads a struct (or a dictionary) with `x` and
    `y` keys as paired values, so each line is drawn at its true wavelengths rather than evenly
    spaced.
2.  **The spectra share a wavelength axis.** By default, each nanoplot fills its own width.
    `expand_x=[180, 700]` widens every plot's x range to the same span, so a spectrum in the UV
    sits to the left of one in the visible. The y axes stay separate, since the peak cross
    sections differ by a factor of several hundred.
3.  **The lines are drawn plainly.** A spectrum has hundreds of points, so [nanoplot\_options()](../../../reference/nanoplot_options.md#great_tables.nanoplot_options)
    turns off the data points and joins them with straight segments; a curved line isn't
    available with x values. Hovering over a plot still shows the values under the pointer.
4.  **Lifetimes are computed in Polars.** A small `j_rate()` function returns the expression for
    J at a given solar zenith angle, and 1 / J is the lifetime in seconds. [fmt\_duration()](../../../reference/GT.fmt_duration.md#great_tables.GT.fmt_duration)
    turns those seconds into `8m 24s` or `2w 2d`.
5.  **The reactions use chemical notation.** `pl.concat_str()` joins the formula to the products,
    which the dataset writes as `-> OH + NO`, and [fmt\_chem()](../../../reference/GT.fmt_chem.md#great_tables.GT.fmt_chem) sets the arrow and the
    subscripts.
6.  **The dataset's labels become row groups.** `replace_strict()` maps the `type` values to
    shorter group names, merging the two smallest families into one group.

# The code

```python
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
        spectrum="Absorption, 180-700 nm",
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
```

# API used

* [tab\_header()](../../../reference/GT.tab_header.md#great_tables.GT.tab_header), [tab\_stubhead()](../../../reference/GT.tab_stubhead.md#great_tables.GT.tab_stubhead), [tab\_spanner()](../../../reference/GT.tab_spanner.md#great_tables.GT.tab_spanner), [cols\_label()](../../../reference/GT.cols_label.md#great_tables.GT.cols_label),
  [tab\_source\_note()](../../../reference/GT.tab_source_note.md#great_tables.GT.tab_source_note)
* [fmt\_nanoplot()](../../../reference/GT.fmt_nanoplot.md#great_tables.GT.fmt_nanoplot) with [nanoplot\_options()](../../../reference/nanoplot_options.md#great_tables.nanoplot_options)
* [fmt\_chem()](../../../reference/GT.fmt_chem.md#great_tables.GT.fmt_chem), [fmt\_scientific()](../../../reference/GT.fmt_scientific.md#great_tables.GT.fmt_scientific), [fmt\_duration()](../../../reference/GT.fmt_duration.md#great_tables.GT.fmt_duration)

See also the User Guide on [nanoplots](../../../user-guide/nanoplots.md) and
[more formatting](../../../user-guide/more-formatting.md).
