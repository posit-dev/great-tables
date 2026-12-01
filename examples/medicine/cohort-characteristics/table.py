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
