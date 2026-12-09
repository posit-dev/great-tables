# Who Is in the Study?

*\[Rich HTML output --- view on the documentation site\]*

# About the data

The [peeps](../../../reference/data.peeps.md#great_tables.data.peeps) dataset is a synthesized list of 100 people, ten from each of ten countries, with a
date of birth, a height and a weight for each. That's enough for the first table of nearly every
medical paper, which describes who took part: a column for each group, a row for each
characteristic, and a summary statistic in each cell. Here the groups are the sexes, and the
cohort's men are taller, heavier and older than its women.

# How it's built

The table uses Pandas.

1.  **The new variables are made with `assign()`.** Age is the time from the date of birth to a
    fixed day, so the table doesn't change when it's run again. BMI is the weight over the height
    squared, and `pd.cut()` puts it into the four standard categories.
2.  **The statistics are computed before the table is made.** A loop over the measurements gives
    each row a mean and a standard deviation for every cohort, and a loop over the categories
    gives a count and a share. Both go in the same pair of columns, `female_stat` and
    `female_spread` for instance, and a `kind` column records which a row holds.
3.  **Functions choose the rows.** `is_measurement()` and `is_category()` take the DataFrame and
    return a boolean Series, which `rows=` accepts for a Pandas table. The formatters use them to
    give the means one decimal place, the counts none, and the shares a percent sign.
4.  **The pairs are merged differently by row.** For each cohort, [cols\_merge()](../../../reference/GT.cols_merge.md#great_tables.GT.cols_merge) joins the
    measurement rows with the pattern `"{0} ({1})"`, and [cols\_merge\_n\_pct()](../../../reference/GT.cols_merge_n_pct.md#great_tables.GT.cols_merge_n_pct) joins the
    category rows as `47 (84%)`. A count of zero shows as `0`, with no percentage.
5.  **The levels are indented under their headings.** The heading rows have no values, which
    [sub\_missing()](../../../reference/GT.sub_missing.md#great_tables.GT.sub_missing) leaves blank, and [tab\_stub\_indent()](../../../reference/GT.tab_stub_indent.md#great_tables.GT.tab_stub_indent) moves the levels in, so the
    whole table stays one list of rows rather than splitting into row groups.
6.  **The labels carry the group sizes.** [md()](../../../reference/md.md#great_tables.md) puts each cohort's N on a second line under
    its name.

# The code

```python
import pandas as pd

from great_tables import GT, data, md

# The regions outside Europe, where the other six countries are
regions = {"CAN": "North America", "USA": "North America", "AUS": "Oceania", "NZL": "Oceania"}

peeps = data.pd.peeps.assign(
    age=lambda df: (pd.Timestamp("2025-01-01") - pd.to_datetime(df["dob"])).dt.days / 365.25,
    bmi=lambda df: df["weight_kg"] / (df["height_cm"] / 100) ** 2,
    bmi_category=lambda df: pd.cut(
        df["bmi"],
        bins=[0, 18.5, 25, 30, float("inf")],
        labels=["Underweight", "Healthy weight", "Overweight", "Obesity"],
        right=False,
    ),
    region=lambda df: df["country"].map(regions).fillna("Europe"),
)

# The columns of the table: each sex, then everyone
cohorts = {
    "female": peeps[peeps["gender"] == "female"],
    "male": peeps[peeps["gender"] == "male"],
    "all": peeps,
}

# One row per measurement, with its mean and standard deviation in each cohort
rows = []
for label, col in [
    ("Age, years", "age"),
    ("Height, cm", "height_cm"),
    ("Weight, kg", "weight_kg"),
    ("BMI, kg/m²", "bmi"),
]:
    row = {"label": label, "kind": "measurement"}
    for name, df in cohorts.items():
        row[f"{name}_stat"] = df[col].mean()
        row[f"{name}_spread"] = df[col].std()
    rows.append(row)

# A heading for each category, then one row per level with its count and share in each cohort
for heading, col in [("BMI category", "bmi_category"), ("Region", "region")]:
    rows.append({"label": heading, "kind": "heading"})
    # (The BMI categories keep the order of their bins, and the regions are sorted)
    for level in peeps[col].astype("category").cat.categories:
        row = {"label": level, "kind": "category"}
        for name, df in cohorts.items():
            row[f"{name}_stat"] = (df[col] == level).sum()
            row[f"{name}_spread"] = (df[col] == level).mean()
        rows.append(row)

characteristics = pd.DataFrame(rows)


def is_measurement(df):
    return df["kind"] == "measurement"


def is_category(df):
    return df["kind"] == "category"


cohort_table = (
    GT(characteristics, rowname_col="label")
    .tab_header(
        title="Who Is in the Study?",
        subtitle="The characteristics of 100 participants, by sex",
    )
    .tab_stubhead(label="Characteristic")
    .cols_hide(columns="kind")
    .cols_label(
        female_stat=md(f"**Female**<br>N = {len(cohorts['female'])}"),
        male_stat=md(f"**Male**<br>N = {len(cohorts['male'])}"),
        all_stat=md(f"**All**<br>N = {len(cohorts['all'])}"),
    )
    .fmt_number(columns=lambda name: name.endswith("_stat"), rows=is_measurement, decimals=1)
    .fmt_number(columns=lambda name: name.endswith("_spread"), rows=is_measurement, decimals=1)
    .fmt_integer(columns=lambda name: name.endswith("_stat"), rows=is_category)
    .fmt_percent(columns=lambda name: name.endswith("_spread"), rows=is_category, decimals=0)
    .sub_missing(missing_text="")
    .tab_stub_indent(rows=is_category, indent=2)
    .opt_horizontal_padding(scale=2)
    .tab_source_note(source_note="Measurements: mean (standard deviation).")
    .tab_source_note(source_note="Categories: number of participants (percent of the column).")
    .tab_source_note(source_note="Ages are on 1 January 2025.")
    .tab_source_note(source_note="Source: the peeps dataset (synthesized data).")
)

# Join each cohort's pair of columns into one, with a pattern that depends on the row
for name in cohorts:
    cohort_table = cohort_table.cols_merge(
        columns=[f"{name}_stat", f"{name}_spread"],
        rows=is_measurement,
        pattern="{0} ({1})",
    ).cols_merge_n_pct(col_n=f"{name}_stat", col_pct=f"{name}_spread", rows=is_category)

cohort_table
```

# API used

* [tab\_header()](../../../reference/GT.tab_header.md#great_tables.GT.tab_header), [tab\_stubhead()](../../../reference/GT.tab_stubhead.md#great_tables.GT.tab_stubhead), [cols\_label()](../../../reference/GT.cols_label.md#great_tables.GT.cols_label) with [md()](../../../reference/md.md#great_tables.md),
  [tab\_source\_note()](../../../reference/GT.tab_source_note.md#great_tables.GT.tab_source_note)
* [fmt\_number()](../../../reference/GT.fmt_number.md#great_tables.GT.fmt_number), [fmt\_integer()](../../../reference/GT.fmt_integer.md#great_tables.GT.fmt_integer), [fmt\_percent()](../../../reference/GT.fmt_percent.md#great_tables.GT.fmt_percent), [sub\_missing()](../../../reference/GT.sub_missing.md#great_tables.GT.sub_missing)
* [cols\_merge()](../../../reference/GT.cols_merge.md#great_tables.GT.cols_merge), [cols\_merge\_n\_pct()](../../../reference/GT.cols_merge_n_pct.md#great_tables.GT.cols_merge_n_pct), [cols\_hide()](../../../reference/GT.cols_hide.md#great_tables.GT.cols_hide)
* [tab\_stub\_indent()](../../../reference/GT.tab_stub_indent.md#great_tables.GT.tab_stub_indent), [opt\_horizontal\_padding()](../../../reference/GT.opt_horizontal_padding.md#great_tables.GT.opt_horizontal_padding)

See also the User Guide on [merging columns](../../../user-guide/merging-columns.md),
[row selection](../../../user-guide/row-selection.md) and
[substituting values](../../../user-guide/substituting-values.md).
