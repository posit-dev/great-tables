# A Week of Lab Results

| A Week of Lab Results |  |  |  |  |  |
|----|----|----|----|----|----|
| One patient's tests from the third to the ninth day of Yellow Fever |  |  |  |  |  |
| Test | Units | Day 3 | Day 9 | Days 3 to 9 | Normal range |
| Blood count |  |  |  |  |  |
| White blood cells | ×10⁹/L | 5.26 | 19.03 ↑ | 30.34.005.264.269.9210.524.830.319.0 | 4-10 |
| Hemoglobin | g/L | 153 | 95 ↓ | 16075153135126115758795 | 120-160 |
| Platelets | ×10⁹/L | 67 ↓ | 25.6 ↓ | 30025.667.038.627.426.274.136.225.6 | 100-300 |
| Liver |  |  |  |  |  |
| Alanine aminotransferase | U/L | 12,835 ↑ | 512.4 ↑ | 12.8K9.0012.8K12.6K6.43K4.26K1.62K673512 | 9-50 |
| Aspartate aminotransferase | U/L | 23,672 ↑ | 782.5 ↑ | 23.7K15.023.7K21.4K14.7K8.69K2.19K1.14K782 | 15-40 |
| Total bilirubin | µmol/L | 117.2 ↑ | 163.2 ↑ | 1630117144137158127105163 | 0-18.8 |
| Clotting |  |  |  |  |  |
| Prothrombin time | s | 24.6 ↑ | 29.5 ↑ | 54.09.4024.642.453.754.022.616.829.5 | 9.4-12.5 |
| Fibrinogen | mg/dL | 238.1 | 64.3 ↓ |  40064.323821713585.2106NA64.3 | 200-400 |
| Kidneys |  |  |  |  |  |
| Creatinine | µmol/L | 705.6 ↑ | 211.4 ↑ | 70659.0706684524374260242211 | 59-104 |
| Blood urea nitrogen | mmol/L | 20.13 ↑ | 3.41 | 25.31.7020.125.313.37.844.233.923.41 | 1.7-8.3 |
| Heart |  |  |  |  |  |
| Troponin I | ng/mL | 0.026 | 8.937 ↑ | 8.9400.0260.0410.0460.160.142.848.94 | 0-0.028 |
| Bold values are outside the normal range. The shaded band in each plot is the normal range. |  |  |  |  |  |
| Source: the illness dataset (artificial data). |  |  |  |  |  |

------------------------------------------------------------------------

## About the data

The [illness](../../../reference/data.illness.md#great_tables.data.illness) dataset is an artificial case: daily lab tests for a patient with Yellow Fever, from the third day of the illness to the ninth. Each of its 39 tests has a value per day, its units, and the bounds of its normal range. A lab report has two jobs: to show which results are abnormal and to show where they're heading. Here, the liver enzymes start hundreds of times above normal and fall, while troponin, a marker of heart damage, climbs on the last two days.

## How it's built

The table uses Polars.

1.  **A small DataFrame picks the tests.** `panels` lists each test's code, full name and panel. A left join with `maintain_order="left"` keeps `panels`' order and adds the values, so one structure chooses the rows, names them and makes the `groupname_col=` groups.
2.  **The units are written in units notation.** The dataset has `x10^9 / L` and `umol/L`. [fmt_units()](../../../reference/GT.fmt_units.md#great_tables.GT.fmt_units) turns them into ×10⁹/L and µmol/L.
3.  **The abnormal values are flagged twice.** A loop over the two day columns builds Polars expressions that compare each value with that row's bounds, like `pl.col("day_9") > pl.col("norm_u")`. [fmt_number()](../../../reference/GT.fmt_number.md#great_tables.GT.fmt_number) with `rows=` and a `pattern=` adds an arrow to those cells, and [tab_style()](../../../reference/GT.tab_style.md#great_tables.GT.tab_style) sets them in bold. The arrow says which way, and it doesn't rely on color.
4.  **Each nanoplot has its own normal range.** `reference_area=` takes two values, and every test needs different ones, so a loop calls [fmt_nanoplot()](../../../reference/GT.fmt_nanoplot.md#great_tables.GT.fmt_nanoplot) once per row with `rows=[i]`. `expand_y=` widens the y range to the band, so it stays in view even when the values are far above it.
5.  **The range is one column.** After both bounds are formatted, [cols_merge_range()](../../../reference/GT.cols_merge_range.md#great_tables.GT.cols_merge_range) joins them into `4-10`.

## The code

``` python
import polars as pl
import polars.selectors as cs

from great_tables import GT, data, loc, nanoplot_options, style

# The tests to show, their full names and the panel each belongs to
panels = pl.DataFrame(
    [
        ("WBC", "White blood cells", "Blood count"),
        ("Hb", "Hemoglobin", "Blood count"),
        ("PLT", "Platelets", "Blood count"),
        ("ALT", "Alanine aminotransferase", "Liver"),
        ("AST", "Aspartate aminotransferase", "Liver"),
        ("TBIL", "Total bilirubin", "Liver"),
        ("PT", "Prothrombin time", "Clotting"),
        ("Fibrinogen", "Fibrinogen", "Clotting"),
        ("CREA", "Creatinine", "Kidneys"),
        ("BUN", "Blood urea nitrogen", "Kidneys"),
        ("TnI", "Troponin I", "Heart"),
    ],
    schema=["test", "name", "panel"],
    orient="row",
)

labs = panels.join(data.pl.illness, on="test", how="left", maintain_order="left").select(
    "panel",
    "name",
    "units",
    "day_3",
    "day_9",
    # All seven days in one list, for the nanoplot
    pl.concat_list(cs.starts_with("day_")).alias("trend"),
    "norm_l",
    "norm_u",
)

labs_table = (
    GT(labs, rowname_col="name", groupname_col="panel")
    .tab_header(
        title="A Week of Lab Results",
        subtitle="One patient's tests from the third to the ninth day of Yellow Fever",
    )
    .tab_stubhead(label="Test")
    .cols_label(
        units="Units",
        day_3="Day 3",
        day_9="Day 9",
        trend="Days 3 to 9",
        norm_l="Normal range",
    )
    .fmt_units(columns="units")
    .fmt_number(
        columns=["day_3", "day_9", "norm_l", "norm_u"], decimals=3, drop_trailing_zeros=True
    )
    .cols_merge_range(col_begin="norm_l", col_end="norm_u")
    .tab_source_note(
        source_note="Bold values are outside the normal range. The shaded band in each plot "
        "is the normal range."
    )
    .tab_source_note(source_note="Source: the illness dataset (artificial data).")
)

# Mark the values outside the normal range with an arrow and set them in bold
for day in ["day_3", "day_9"]:
    high = pl.col(day) > pl.col("norm_u")
    low = pl.col(day) < pl.col("norm_l")
    labs_table = (
        labs_table.fmt_number(
            columns=day, rows=high, decimals=3, drop_trailing_zeros=True, pattern="{x} ↑"
        )
        .fmt_number(columns=day, rows=low, decimals=3, drop_trailing_zeros=True, pattern="{x} ↓")
        .tab_style(
            style=style.text(weight="bold"), locations=loc.body(columns=day, rows=high | low)
        )
    )

# Each test has its own normal range, so each row's plot gets its own reference area, and
# its y range is widened to show it
for i, (lower, upper) in enumerate(labs.select("norm_l", "norm_u").iter_rows()):
    labs_table = labs_table.fmt_nanoplot(
        columns="trend",
        rows=[i],
        reference_area=[lower, upper],
        expand_y=[lower, upper],
        options=nanoplot_options(show_data_area=False),
    )

labs_table
```

## API used

- [tab_header()](../../../reference/GT.tab_header.md#great_tables.GT.tab_header), [tab_stubhead()](../../../reference/GT.tab_stubhead.md#great_tables.GT.tab_stubhead), [cols_label()](../../../reference/GT.cols_label.md#great_tables.GT.cols_label), [tab_source_note()](../../../reference/GT.tab_source_note.md#great_tables.GT.tab_source_note)
- [fmt_units()](../../../reference/GT.fmt_units.md#great_tables.GT.fmt_units), [fmt_number()](../../../reference/GT.fmt_number.md#great_tables.GT.fmt_number), [cols_merge_range()](../../../reference/GT.cols_merge_range.md#great_tables.GT.cols_merge_range)
- [fmt_nanoplot()](../../../reference/GT.fmt_nanoplot.md#great_tables.GT.fmt_nanoplot) with [nanoplot_options()](../../../reference/nanoplot_options.md#great_tables.nanoplot_options)
- [tab_style()](../../../reference/GT.tab_style.md#great_tables.GT.tab_style) with [text()](../../../reference/style.text.md#great_tables.style.text) and [body()](../../../reference/loc.body.md#great_tables.loc.body)

See also the User Guide on [nanoplots](../../../user-guide/nanoplots.md), [row selection](../../../user-guide/row-selection.md) and [styling the table body](../../../user-guide/styling-the-table-body.md).
