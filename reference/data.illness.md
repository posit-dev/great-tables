# data.illness

Lab tests for one suffering from an illness.

`data.illness=_read_csv(_illness_fname, dtype=_illness_dtype)`

A dataset with artificial daily lab data for a patient with Yellow Fever (YF). The table comprises
laboratory findings for the patient from day 3 of illness onset until day 9 (after which the patient
died). YF viral DNA was found in serum samples from day 3, where the viral load was 12,000
copies per mL. Several medical interventions were taken to help the patient, including the
administration of fresh frozen plasma, platelets, red cells, and coagulation factor VIII. The
patient also received advanced support treatment in the form of mechanical ventilation and
plasmapheresis. Though the patient's temperature remained stable during their illness,
unfortunately, the patient's condition did not improve. On days 7 and 8, the patient's health
declined further, with symptoms such as nosebleeds, gastrointestinal bleeding, and hematoma.

The various tests are identified in the `test` column. The following listing provides the full names
of any abbreviations seen in that column.

* `"WBC"`: white blood cells.
* `"RBC"`: red blood cells.
* `"Hb"`: hemoglobin.
* `"PLT"`: platelets.
* `"ALT"`: alanine aminotransferase.
* `"AST"`: aspartate aminotransferase.
* `"TBIL"`: total bilirubin.
* `"DBIL"`: direct bilirubin.
* `"NH3"`: ammonia.
* `"PT"`: prothrombin time.
* `"APTT"`: activated partial thromboplastin time.
* `"PTA"`: prothrombin time activity.
* `"DD"`: D-dimer.
* `"FDP"`: fibrinogen degradation products.
* `"LDH"`: lactate dehydrogenase.
* `"HBDH"`: hydroxybutyrate dehydrogenase.
* `"CK"`: creatine kinase.
* `"CKMB"`: the MB fraction of creatine kinase.
* `"BNP"`: B-type natriuretic peptide.
* `"MYO"`: myohemoglobin.
* `"TnI"`: troponin I.
* `"CREA"`: creatinine.
* `"BUN"`: blood urea nitrogen.
* `"AMY"`: amylase.
* `"LPS"`: lipase.
* `"K"`: potassium.
* `"Na"`: sodium.
* `"Cl"`: chloride.
* `"Ca"`: calcium.
* `"P"`: phosphorus.
* `"Lac"`: lactate, blood.
* `"CRP"`: c-reactive protein.
* `"PCT"`: procalcitonin.
* `"IL-6"`: interleukin-6.
* `"CD3+CD4+"`: CD4+T lymphocytes.
* `"CD3+CD8+"`: CD8+T lymphocytes.

The [illness](data.illness.md#great_tables.data.illness) dataset is a wide table, with a column for each day, and it makes a table that reads
across: the days under one spanner, the values formatted with
[`fmt_number()`](GT.fmt_number.md#great_tables.GT.fmt_number), the units (written as `"x10^9 / L"`) typeset with
[`fmt_units()`](GT.fmt_units.md#great_tables.GT.fmt_units), and each normal range put together with
[`cols_merge_range()`](GT.cols_merge_range.md#great_tables.GT.cols_merge_range). The values outside a test's normal range
can be highlighted with [`tab_style()`](GT.tab_style.md#great_tables.GT.tab_style), and a test's values over the
days make a [`fmt_nanoplot()`](GT.fmt_nanoplot.md#great_tables.GT.fmt_nanoplot).

Imported from `great_tables.data`, [illness](data.illness.md#great_tables.data.illness) is a Pandas DataFrame (or a Polars one, if Pandas isn't
installed), and `data.pl.illness` gives it as a Polars DataFrame, as does
[`load_dataset()`](load_dataset.md#great_tables.load_dataset) with `tbl_type="polars"`. The examples gallery makes
a table from it in [A Week of Lab Results](../examples/medicine/lab-results/index.md). The
[*Working with Datasets*](../user-guide/datasets.md) page of the **User Guide** has more on getting
the datasets.

## Details

This is a dataset with 39 rows and 11 columns.

* `test`: The name of the test.
* `units`: The measurement units for the test.
* `day_3`, `day_4`, `day_5`, `day_6`, `day_7`, `day_8`, `day_9`: Measurement values associated with
  each test administered from days 3 to 9. A missing value indicates that the test could not be
  performed that day.
* `norm_l`, `norm_u`: Lower and upper bounds for the normal range associated with the test.

## Preview

Here is the dataset as an interactive table. Each column has its dtype and a profile of its values,
and the rows can be sorted, searched, and filtered by any column.

*\[Rich HTML output --- view on the documentation site\]*
