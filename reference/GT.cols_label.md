# GT.cols_label()

Relabel one or more columns.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_boxhead.py#L19-L173)

``` python
GT.cols_label(
    cases=None,
    **kwargs,
)
```

Column names in data are often short, lowercase, or full of underscores (like `pop_2021` or `gdp_usd`), which suits code but not a table meant for readers. The [`cols_label()`](../reference/GT.cols_label.md#great_tables.GT.cols_label) method gives columns new labels, which are shown in the column labels row instead of the column names. Each label is given as a keyword argument of the form `column_name="New Label"` (so `cols_label(pop_2021="Population")`), or as a dictionary in `cases=` for column names that aren't valid Python identifiers. If a column is given a label both ways, the keyword argument's label is used.

A label can be a plain string, which is shown as text (so `"a<b"` shows the `<` rather than being taken as HTML), or text made with [`md()`](../reference/md.md#great_tables.md) or [`html()`](../reference/html.md#great_tables.md) for formatted labels. Plain strings can also use units notation inside double curly braces, so `"Area ({{ft^2}})"` shows as "Area (ft²)" (see [`define_units()`](../reference/define_units.md#great_tables.define_units) for the syntax). Several columns may share the same label, and calling [cols_label()](../reference/GT.cols_label.md#great_tables.GT.cols_label) again on a column replaces its label.

Relabeling a column doesn't rename it: every other method still refers to the column by its name in the data. Naming a column that isn't in the table raises an error. The label of the stub column (set with `rowname_col=` in [`GT()`](../reference/GT.md#great_tables.GT)) isn't shown, since the stub has a stubhead instead, which is labeled with [`tab_stubhead()`](../reference/GT.tab_stubhead.md#great_tables.GT.tab_stubhead).

To relabel many columns with a function (for example, to make them all uppercase), use [`cols_label_with()`](../reference/GT.cols_label_with.md#great_tables.GT.cols_label_with), and to group labels under a shared heading, use [`tab_spanner()`](../reference/GT.tab_spanner.md#great_tables.GT.tab_spanner). The [*Moving and Relabeling Columns*](../user-guide/column-labels.md#moving-and-relabeling-columns) section of the **User Guide** has more examples.

## Parameters

`cases: dict[str, str | BaseText] | None = None`  
A dictionary where the keys are column names and the values are the labels. Labels may use [`md()`](../reference/md.md#great_tables.md) or [`html()`](../reference/html.md#great_tables.md) helpers for formatting.

`**kwargs: str | BaseText`  
Keyword arguments to specify column labels. Each keyword corresponds to a column name, with its value indicating the new label.

## Returns

`GT`  
The GT object is returned. This is the same object that the method is called on so that we can facilitate method chaining.

## Examples

The example below relabels columns from the [countrypops](../reference/data.countrypops.md#great_tables.data.countrypops) data to start with uppercase.

``` python
from great_tables import GT
from great_tables.data import countrypops

countrypops_mini = countrypops.loc[countrypops["country_name"] == "Uganda"][
    ["country_name", "year", "population"]
].tail(5)

(
    GT(countrypops_mini)
    .cols_label(
        country_name="Country Name",
        year="Year",
        population="Population"
    )
)
```

| Country Name | Year | Population |
|--------------|------|------------|
| Uganda       | 2021 | 45910930   |
| Uganda       | 2022 | 47312719   |
| Uganda       | 2023 | 48656601   |
| Uganda       | 2024 | 50015092   |
| Uganda       | 2025 | 51384894   |

Note that we supplied the name of the column as the key, and the new label as the value.

We can also use Markdown formatting for the column labels. In this example, we'll use `md("*Population*")` to make the label italicized.

``` python
from great_tables import GT, md
from great_tables.data import countrypops

(
    GT(countrypops_mini)
    .cols_label(
        country_name="Name",
        year="Year",
        population=md("*Population*")
    )
)
```

| Name   | Year | *Population* |
|--------|------|--------------|
| Uganda | 2021 | 45910930     |
| Uganda | 2022 | 47312719     |
| Uganda | 2023 | 48656601     |
| Uganda | 2024 | 50015092     |
| Uganda | 2025 | 51384894     |

We can also use unit notation to format the column labels. In this example, we'll use `{cm^3 molecules^-1 s^-1}` for part of the label for the `OH_k298` column.

``` python
from great_tables import GT, data
import polars as pl

reactions_mini = (
    data.pl.reactions
    .filter(pl.col("cmpd_type") == "mercaptan")
    .select(["cmpd_name", "OH_k298"])
)

(
    GT(reactions_mini)
    .fmt_scientific("OH_k298")
    .sub_missing()
    .cols_label(
        cmpd_name="Compound Name",
        OH_k298="OH, {{cm^3 molecules^-1 s^-1}}",
    )
)
```

| Compound Name           | OH, cm³ molecules⁻¹ s⁻¹ |
|-------------------------|-------------------------|
| methanethiol            | 3.50 × 10⁻¹¹            |
| ethanethiol             | 4.50 × 10⁻¹¹            |
| propanethiol            | 5.30 × 10⁻¹¹            |
| 2-propanethiol          | 3.90 × 10⁻¹¹            |
| 1-butanethiol           | 5.60 × 10⁻¹¹            |
| 2-methyl-1-propanethiol | 4.60 × 10⁻¹¹            |
| 2-butanethiol           | 3.80 × 10⁻¹¹            |
| t-butylsulfide          | 2.90 × 10⁻¹¹            |
| 2-methylbutanethiol     | 5.20 × 10⁻¹¹            |
| n-pentanethiol          | --                       |
| 1,2-ethanedithiol       | 3.80 × 10⁻¹¹            |
