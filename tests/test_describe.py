import polars as pl
import pytest

from great_tables import GT, GTI, html, loc, md

DF = pl.DataFrame({"region": ["N", "N", "S"], "country": ["A", "B", "C"], "value": [1, 2, 3]})


def test_describe_size_and_columns():
    assert GT(DF).describe() == "A table with 3 rows and 3 columns: region, country, and value."


def test_describe_counts():
    one = pl.DataFrame({"a": [1]})
    assert GT(one).describe() == "A table with 1 row and 1 column: a."
    assert GT(one.head(0)).describe() == "A table with no rows and 1 column: a."
    assert GT(DF.select("region", "value")).describe().endswith("2 columns: region and value.")

    wide = pl.DataFrame({f"c{i}": [1] for i in range(1200)})
    assert GT(pl.concat([wide] * 1001)).describe() == (
        "A table with 1,001 rows and 1,200 columns: "
        "c0, c1, c2, c3, c4, c5, c6, c7, c8, c9, and 1,190 more."
    )


def test_describe_heading():
    tbl = GT(DF).tab_header(title="Sales by Country", subtitle="In 2026")
    assert tbl.describe().startswith("Sales by Country. In 2026. A table with 3 rows")

    # (A title that ends a sentence of its own isn't given another period)
    assert GT(DF).tab_header(title="Sales?").describe().startswith("Sales? A table")

    # Markdown and HTML are given as their text
    tbl = GT(DF).tab_header(title=md("**Sales** by _Country_"), subtitle=html("<i>2026</i>"))
    assert tbl.describe().startswith("Sales by Country. 2026. A table")


def test_describe_column_labels():
    tbl = (
        GT(DF)
        .cols_label(region=md("**Region**"), country="", value="Speed ({{m s^-1}})")
        .cols_hide("country")
    )
    # Hidden columns aren't described, and a column without a label is named by its name
    assert tbl.describe() == "A table with 3 rows and 2 columns: Region and Speed (m s⁻¹)."
    assert GT(DF).cols_label(country="").describe().endswith("region, country, and value.")


def test_describe_stub():
    tbl = GT(DF, rowname_col="country")
    assert tbl.describe() == (
        "A table with 3 rows and 2 columns: region and value. The rows are labeled by country."
    )
    assert tbl.cols_label(country="Country").describe().endswith("labeled by Country.")
    assert tbl.tab_stubhead(md("**Nation**")).describe().endswith("labeled by Nation.")


def test_describe_hierarchical_stub():
    tbl = GT(DF, rowname_col=["region", "country"])
    assert tbl.describe().endswith("The rows are labeled by region and country.")
    assert tbl.tab_stubhead("Place").describe().endswith("labeled by Place.")
    assert tbl.tab_stubhead(["Region", "Country"]).describe().endswith("Region and Country.")
    assert tbl.tab_stubhead(["Region"]).describe().endswith("Region and country.")


def test_describe_row_groups():
    assert GT(DF, groupname_col="region").describe() == (
        "A table with 3 rows and 2 columns: country and value. The rows are in 2 groups: N and S."
    )
    assert (
        GT(DF, rowname_col="country", groupname_col="region")
        .describe()
        .endswith("The rows are labeled by country, in 2 groups: N and S.")
    )

    groups = pl.DataFrame({"g": [f"g{i}" for i in range(12)], "x": range(12)})
    assert (
        GT(groups, groupname_col="g")
        .describe()
        .endswith("12 groups: g0, g1, g2, g3, g4, g5, g6, g7, g8, g9, and 2 more.")
    )


@pytest.mark.parametrize("cls", [GT, GTI])
def test_describe_pandas_and_gti(cls: type[GT]):
    assert cls(DF.to_pandas()).describe() == GT(DF).describe()


def test_describe_follows_text_transforms_and_group_order():
    tbl = (
        GT(DF.select("region", "value"), groupname_col="region")
        .text_transform(loc.row_groups(), str.lower)
        .text_transform(loc.column_labels(), lambda x: x.title())
        .row_group_order(["S", "N"])
    )
    assert (
        tbl.describe()
        == "A table with 3 rows and 1 column: Value. The rows are in 2 groups: s and n."
    )
