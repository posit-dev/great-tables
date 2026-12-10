# More Formatting Options

The [Formatting Values](formatting-values.md) page covered numbers, percentages and
currencies, and [Formatting Dates and Times](formatting-dates-and-times.md) covered dates,
times and durations. But **Great Tables** has a much larger formatting toolkit. This page covers
the specialized formatters that handle fractions, byte sizes, engineering notation, SI prefixes,
scientific units, chemical formulas, icons, flags, images, boolean values, Markdown, and more. Each
formatter transforms raw cell data into presentation-ready content.

When choosing a formatter, start with the semantic meaning of your data. If a column represents a
file size, reach for [fmt\_bytes()](../reference/GT.fmt_bytes.md#great_tables.GT.fmt_bytes) rather than [fmt\_number()](../reference/GT.fmt_number.md#great_tables.GT.fmt_number) with manual suffix logic. If
a column holds time durations, use [fmt\_duration()](../reference/GT.fmt_duration.md#great_tables.GT.fmt_duration) (on the
[previous page](formatting-dates-and-times.md#durations)) instead of formatting seconds by hand.
Semantic formatters produce more consistent output and handle edge cases (like unit boundaries and
scaling) automatically, so you get correct results without writing extra logic.

# Fraction Formatting

The [fmt\_fraction()](../reference/GT.fmt_fraction.md#great_tables.GT.fmt_fraction) method shows decimal values as mixed fractions. This suits quantities that
are conventionally given as fractions, like recipe amounts or measurements in inches.

```{.python .cell-code}
import polars as pl
from great_tables import GT

fraction_df = pl.DataFrame({
    "ingredient": ["Flour", "Sugar", "Butter", "Vanilla"],
    "cups": [2.25, 0.75, 0.5, 0.0625],
})

(
    GT(fraction_df, rowname_col="ingredient")
    .fmt_fraction(columns="cups", accuracy=16)
)
```

*\[Rich HTML output --- view on the documentation site\]*

The `accuracy=` argument sets the largest allowed denominator (here `16`). It can also be one of
the keywords `"low"` (the default, for denominators up to 9), `"med"` (up to 99), or `"high"` (up
to 999). Set `layout="diagonal"` to typeset the fractions with a diagonal bar instead of a slash.

# Byte Size Formatting

The [fmt\_bytes()](../reference/GT.fmt_bytes.md#great_tables.GT.fmt_bytes) method converts raw byte counts into human-readable sizes. It automatically
selects the appropriate unit (kB, MB, GB, etc.) based on the magnitude of the value.

```{.python .cell-code}
bytes_df = pl.DataFrame({
    "file": ["photo.jpg", "video.mp4", "document.pdf", "database.sqlite"],
    "size_bytes": [2_048_000, 1_573_000_000, 524_288, 85_000_000_000],
})

(
    GT(bytes_df, rowname_col="file")
    .fmt_bytes(columns="size_bytes", standard="decimal")
)
```

*\[Rich HTML output --- view on the documentation site\]*

The `standard=` argument controls the unit system. Use `"decimal"` for powers of 1000 (kB, MB, GB)
or `"binary"` for powers of 1024 (KiB, MiB, GiB).

```{.python .cell-code}
(
    GT(bytes_df, rowname_col="file")
    .fmt_bytes(columns="size_bytes", standard="binary")
)
```

*\[Rich HTML output --- view on the documentation site\]*

With the binary standard, the same byte values display in KiB, MiB, and GiB units. Choose whichever
standard matches the conventions of your domain.

As a rule of thumb, use decimal units (kB, MB, GB) for storage marketed to consumers (disk drives,
cloud storage quotas, and network transfer speeds all use powers of 1000). Use binary units (KiB,
MiB, GiB) for memory and technical contexts where powers of 1024 are precise, such as RAM capacity,
cache sizes, and buffer allocations. Picking the right standard avoids confusing your readers with
numbers that don't match what they see elsewhere.

# Engineering Notation

The [fmt\_engineering()](../reference/GT.fmt_engineering.md#great_tables.GT.fmt_engineering) method formats values in engineering notation, where the exponent is
always a multiple of 3. This aligns with SI prefixes (kilo, mega, milli, micro, etc.) and is common
in technical and scientific contexts.

```{.python .cell-code}
eng_df = pl.DataFrame({
    "quantity": ["Resistance", "Capacitance", "Frequency", "Power"],
    "value": [4700.0, 0.0000001, 2400000000.0, 0.0035],
})

(
    GT(eng_df, rowname_col="quantity")
    .fmt_engineering(columns="value")
)
```

*\[Rich HTML output --- view on the documentation site\]*

Each value is expressed with a mantissa between 1 and 999 and an exponent that is a multiple of 3.
This makes it straightforward to mentally convert to SI prefixes (e.g., 4.70 × 10^3^ is 4.7 kilo).

Engineering notation is preferred over scientific notation when your audience thinks in terms of SI
prefixes. Because the exponent is always a multiple of 3, values map directly to familiar units:
kilohms, microfarads, gigahertz, milliwatts, and so on. Readers can interpret the numbers without
mental conversion. If your data spans a wide range of magnitudes in a technical domain, engineering
notation is almost always the better choice.

To go one step further and write the SI prefix itself, use [fmt\_number\_si()](../reference/GT.fmt_number_si.md#great_tables.GT.fmt_number_si). It picks the
prefix from the size of each value and can append a unit with `unit=`.

```{.python .cell-code}
power_df = pl.DataFrame({
    "device": ["Sensor", "Laptop", "Power plant"],
    "power": [0.0035, 65.0, 2_400_000_000.0],
})

(
    GT(power_df, rowname_col="device")
    .fmt_number_si(columns="power", unit="W")
)
```

*\[Rich HTML output --- view on the documentation site\]*

# Parts-Per Formatting

The [fmt\_partsper()](../reference/GT.fmt_partsper.md#great_tables.GT.fmt_partsper) method formats values as parts-per quantities: per mille, ppm, ppb, and
more. By default, it assumes input values are proportions and scales them accordingly.

```{.python .cell-code}
ppm_df = pl.DataFrame({
    "substance": ["Lead", "Mercury", "Arsenic"],
    "concentration": [0.000015, 0.000001, 0.00001],
})

(
    GT(ppm_df, rowname_col="substance")
    .fmt_partsper(columns="concentration", to_units="ppm")
)
```

*\[Rich HTML output --- view on the documentation site\]*

The `to_units=` argument accepts the following values: `"per-mille"`, `"per-myriad"`, `"pcm"`,
`"ppm"`, `"ppb"`, `"ppt"`, and `"ppq"`.

# Roman Numeral Formatting

The [fmt\_roman()](../reference/GT.fmt_roman.md#great_tables.GT.fmt_roman) method converts integer values into Roman numerals. This can be useful for
numbering chapters, sections, or ranked items.

```{.python .cell-code}
roman_df = pl.DataFrame({
    "event": ["Opening", "Keynote", "Workshop", "Closing"],
    "order": [1, 2, 3, 4],
})

(
    GT(roman_df, rowname_col="event")
    .fmt_roman(columns="order")
)
```

*\[Rich HTML output --- view on the documentation site\]*

The `case=` argument accepts `"upper"` (the default, producing `"I"`, `"II"`, `"III"`) or `"lower"`
(producing `"i"`, `"ii"`, `"iii"`).

A close relative is [fmt\_index()](../reference/GT.fmt_index.md#great_tables.GT.fmt_index), which turns integers into letters (`1` becomes `"A"`, `2`
becomes `"B"`, and so on), with the same `case=` argument. This is handy for labeling items in
outlines or multiple-choice options.

```{.python .cell-code}
(
    GT(roman_df, rowname_col="event")
    .fmt_index(columns="order", case="lower")
)
```

*\[Rich HTML output --- view on the documentation site\]*

# Scientific Units

The [fmt\_units()](../reference/GT.fmt_units.md#great_tables.GT.fmt_units) method renders measurement units with proper subscripts, superscripts, and
special symbols. It uses a concise notation syntax where `^` indicates superscripts, `_` indicates
subscripts, and special names are referenced with colons.

```{.python .cell-code}
units_df = pl.DataFrame({
    "quantity": ["Speed of light", "Boltzmann constant", "Planck constant", "Acceleration"],
    "units": ["m/s", "J K^-1", "kg m^2 s^-1", "m s^-2"],
})

(
    GT(units_df, rowname_col="quantity")
    .fmt_units(columns="units")
)
```

*\[Rich HTML output --- view on the documentation site\]*

The units notation supports Greek letters (`:alpha:`, `:beta:`, `:sigma:`), chemical formulas in
percent delimiters (`%H2O%`), and combined subscripts and superscripts (`t_i^2`).

The same notation works in column labels and spanner labels, between double braces. A label like
`"Speed ({{m s^-1}})"` shows the units part as units. Elsewhere (a title, a footnote, or a source
note), wrap the text in [md()](../reference/md.md#great_tables.md) and the units inside it are formatted too.

```{.python .cell-code}
from great_tables import md

speeds_df = pl.DataFrame({"site": ["Gibraltar", "Tarifa"], "wind": [6.7, 9.4]})

(
    GT(speeds_df, rowname_col="site")
    .cols_label(wind="Wind speed ({{m s^-1}})")
    .tab_source_note(md("Gusts above 15 {{m s^-1}} are left out."))
)
```

*\[Rich HTML output --- view on the documentation site\]*

For units in HTML of your own, [define\_units()](../reference/define_units.md#great_tables.define_units) turns the notation into HTML (with `.to_html()`),
which [html()](../reference/html.md#great_tables.md) can then place in the table.

# Chemical Formulas

For columns that hold chemical formulas or reactions, [fmt\_chem()](../reference/GT.fmt_chem.md#great_tables.GT.fmt_chem) sets the subscripts,
charges, and reaction arrows. Element counts become subscripts, and charges (a terminating `+` or
`-`, or a numbered charge like `^2-`) become superscripts.

```{.python .cell-code}
chem_df = pl.DataFrame({
    "name": ["Water", "Sulfate ion", "Hydroxide ion", "Photosynthesis"],
    "formula": ["H2O", "SO4^2-", "OH-", "6 CO2 + 6 H2O -> C6H12O6 + 6 O2"],
})

(
    GT(chem_df, rowname_col="name")
    .fmt_chem(columns="formula")
)
```

*\[Rich HTML output --- view on the documentation site\]*

# True/False Formatting

The [fmt\_tf()](../reference/GT.fmt_tf.md#great_tables.GT.fmt_tf) method transforms boolean values into visual indicators. It offers a variety of
preset styles including text labels, check marks, shapes, and arrows.

```{.python .cell-code}
tf_df = pl.DataFrame({
    "feature": ["Dark mode", "Auto-save", "Spell check", "Notifications"],
    "enabled": [True, True, False, True],
    "premium": [False, True, False, True],
})

(
    GT(tf_df, rowname_col="feature")
    .fmt_tf(columns="enabled", tf_style="check-mark")
    .fmt_tf(columns="premium", tf_style="circles")
)
```

*\[Rich HTML output --- view on the documentation site\]*

The available `tf_style=` values include: `"true-false"`, `"yes-no"`, `"up-down"`, `"check-mark"`,
`"circles"`, `"squares"`, `"diamonds"`, `"arrows"`, `"triangles"`, and `"triangles-lr"`.

You can also apply colors to the True/False indicators using the `colors=` argument.

```{.python .cell-code}
(
    GT(tf_df, rowname_col="feature")
    .fmt_tf(columns="enabled", tf_style="check-mark", colors=["green", "red"])
)
```

*\[Rich HTML output --- view on the documentation site\]*

When you provide two colors, the first applies to `True` values and the second to `False` values.

# Markdown in Cells

The [fmt\_markdown()](../reference/GT.fmt_markdown.md#great_tables.GT.fmt_markdown) method renders Markdown-formatted text that appears in cells. This is
useful when your data contains text with emphasis, links, or other inline formatting.

```{.python .cell-code}
md_df = pl.DataFrame({
    "package": ["polars", "pandas", "numpy"],
    "description": [
        "**Fast** DataFrame library for *Rust* and Python",
        "Flexible data analysis with **labeled** axes",
        "Fundamental package for *scientific computing*",
    ],
})

(
    GT(md_df, rowname_col="package")
    .fmt_markdown(columns="description")
)
```

*\[Rich HTML output --- view on the documentation site\]*

The Markdown is converted to HTML during rendering, so standard inline Markdown syntax (bold,
italic, links, code) is supported.

## Math in Markdown

Markdown text can also hold TeX math: `$...$` for inline math and `$$...$$` for display math. The
math is typeset as MathML, which browsers draw on their own (no MathJax or KaTeX needed), and in
LaTeX output it becomes `\(...\)`. This works in cells with [fmt\_markdown()](../reference/GT.fmt_markdown.md#great_tables.GT.fmt_markdown) and anywhere
[md()](../reference/md.md#great_tables.md) is used, like the title, the column labels, or a source note.

```{.python .cell-code}
formulas_df = pl.DataFrame({
    "statistic": ["Mean", "Variance", "Standard error"],
    "formula": [
        "$$\\bar{x} = \\frac{1}{n} \\sum_{i=1}^{n} x_i$$",
        "$$s^2 = \\frac{1}{n - 1} \\sum_{i=1}^{n} (x_i - \\bar{x})^2$$",
        "$$\\mathrm{SE} = \\frac{s}{\\sqrt{n}}$$",
    ],
})

(
    GT(formulas_df, rowname_col="statistic")
    .fmt_markdown(columns="formula")
    .cols_label(formula="Formula")
    .tab_header(title=md("Summaries of a sample $x_1, \\ldots, x_n$"))
)
```

*\[Rich HTML output --- view on the documentation site\]*

Dollar signs that don't surround math stay as they are: an opening `$` must be followed by a
non-space character, and a closing `$` must follow one and can't be followed by a digit. So `"It costs $5 or $10"` is plain text. To show a dollar sign that would otherwise start math, escape it
as `\$`.

# Icons in Cells

The [fmt\_icon()](../reference/GT.fmt_icon.md#great_tables.GT.fmt_icon) method renders Font Awesome icons based on icon names stored in cells. This is
a visually engaging way to represent categories, statuses, or types.

```{.python .cell-code}
icon_df = pl.DataFrame({
    "platform": ["Web", "Mobile", "Desktop"],
    "icon_name": ["globe", "mobile", "desktop"],
    "users": [45000, 32000, 12000],
})

(
    GT(icon_df, rowname_col="platform")
    .fmt_icon(columns="icon_name", fill_color="steelblue")
    .fmt_number(columns="users", compact=True)
)
```

*\[Rich HTML output --- view on the documentation site\]*

The `fill_color=` argument accepts a single color (applied to all icons) or a dictionary mapping
icon names to specific colors.

```{.python .cell-code}
(
    GT(icon_df, rowname_col="platform")
    .fmt_icon(
        columns="icon_name",
        fill_color={"globe": "royalblue", "mobile": "forestgreen", "desktop": "slategray"}
    )
)
```

*\[Rich HTML output --- view on the documentation site\]*

Using a dictionary for `fill_color=` lets you assign semantically meaningful colors to each icon,
making the visual distinction immediate.

# Country Flags

The [fmt\_flag()](../reference/GT.fmt_flag.md#great_tables.GT.fmt_flag) method generates flag icons from ISO 3166-1 country codes (two- or
three-letter codes). This is useful for international datasets.

```{.python .cell-code}
country_df = pl.DataFrame({
    "country_code": ["US", "GB", "JP", "DE", "BR"],
    "country": ["United States", "United Kingdom", "Japan", "Germany", "Brazil"],
    "gdp_trillion": [25.5, 3.1, 4.2, 4.1, 1.9],
})

(
    GT(country_df, rowname_col="country")
    .fmt_flag(columns="country_code")
    .fmt_number(columns="gdp_trillion", decimals=1)
    .cols_label(country_code="Flag", gdp_trillion="GDP (USD trillions)")
)
```

*\[Rich HTML output --- view on the documentation site\]*

The flags render as small inline images with a hover tooltip showing the country name (controlled by
`use_title=`).

# Images in Cells

The [fmt\_image()](../reference/GT.fmt_image.md#great_tables.GT.fmt_image) method renders image paths or URLs as inline images within cells. This is
useful for product catalogs, team rosters, or any dataset where visual identification matters.

```python
img_df = pl.DataFrame({
    "planet": ["Earth", "Mars", "Jupiter"],
    "image_file": ["earth.png", "mars.png", "jupiter.png"],
    "diameter_km": [12742, 6779, 139820],
})

(
    GT(img_df, rowname_col="planet")
    .fmt_image(columns="image_file", path="images/", height="40px")
    .fmt_number(columns="diameter_km", decimals=0)
)
```

The `path=` argument provides a common prefix for all file references, and `height=`/`width=`
control the rendered dimensions. When `encode=True` (the default), local image files are
base64-encoded directly into the HTML output, making the table self-contained.

# Aligning on the Decimal Mark

Formatting with a fixed number of decimal places lines up the decimal marks in a column. When values
have varying numbers of decimal places (e.g., after `drop_trailing_zeros=True`), the
[cols\_align\_decimal()](../reference/GT.cols_align_decimal.md#great_tables.GT.cols_align_decimal) method pads the formatted values with figure spaces so that the decimal
marks still line up.

```{.python .cell-code}
measure_df = pl.DataFrame({
    "sample": ["A", "B", "C", "D"],
    "reading": [1.5, 10.25, 100.0, 0.125],
})

(
    GT(measure_df, rowname_col="sample")
    .fmt_number(columns="reading", decimals=3, drop_trailing_zeros=True)
    .cols_align_decimal(columns="reading")
)
```

*\[Rich HTML output --- view on the documentation site\]*

Because the alignment happens after formatting, it works with the output of any of the `fmt_*()`
methods, including values with a `%` or other suffix.

# Custom Formatting with `fmt()`

When none of the built-in formatters fit your needs, the generic [fmt()](../reference/GT.fmt.md#great_tables.GT.fmt) method lets you supply
any function as a formatter. The function receives a raw cell value and should return a formatted
string. A missing value arrives as `None`, whatever the DataFrame library.

```{.python .cell-code}
def format_score(value):
    """Convert a 0-100 score to a letter grade."""
    if value is None:
        return ""
    elif value >= 90:
        return "A"
    elif value >= 80:
        return "B"
    elif value >= 70:
        return "C"
    elif value >= 60:
        return "D"
    else:
        return "F"

grades_df = pl.DataFrame({
    "student": ["Alice", "Bob", "Charlie", "Diana"],
    "score": [95, 82, 67, 91],
})

(
    GT(grades_df, rowname_col="student")
    .fmt(fns=format_score, columns="score")
)
```

*\[Rich HTML output --- view on the documentation site\]*

The [fmt()](../reference/GT.fmt.md#great_tables.GT.fmt) method is the escape hatch for any formatting logic that the specialized `fmt_*()`
methods do not cover. Your function can return plain text or HTML strings for rich formatting.

[fmt()](../reference/GT.fmt.md#great_tables.GT.fmt) is what makes **Great Tables**\' formatting system fully extensible. Any transformation you
can express in Python (lookups, conditional logic, external API calls) can become a cell formatter.
If you find yourself writing the same custom formatter repeatedly, consider wrapping it in a
reusable function and sharing it across tables. This is exactly the pattern described in the
[Extending Great Tables](extensions.md) page.

The formatting methods in **Great Tables** cover a wide spectrum of data types and presentation
needs. From scientific notation to country flags, from boolean indicators to custom functions, you
have the tools to make every column in your table look exactly right for its audience and context.
The next page, [Substituting Values](substituting-values.md), replaces missing values, zeros,
and values too small or too large to show with text of your choosing.
