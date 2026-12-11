import os
from dataclasses import fields
from unittest import mock

import pandas as pd
import polars as pl
import pytest

from great_tables import GT, GTI, google_font, loc, style
from great_tables._render import infer_render_env


@pytest.fixture
def gt():
    return GT(pd.DataFrame({"x": [1, 2], "y": [4, 5]}), id="test")


def assert_rendered_html_repr(snapshot, gt):
    html_repr_output = gt._repr_html_()
    assert snapshot == html_repr_output


@mock.patch.dict(os.environ, {"QUARTO_BIN_PATH": "1"}, clear=True)
def test_repr_html_quarto(gt, snapshot):
    assert infer_render_env() == "quarto"

    assert_rendered_html_repr(snapshot, gt)


@mock.patch.dict(os.environ, {"DATABRICKS_RUNTIME_VERSION": "1"}, clear=True)
def test_repr_html_databricks(gt, snapshot):
    assert infer_render_env() == "databricks"

    assert_rendered_html_repr(snapshot, gt)


@mock.patch.dict(os.environ, {"VSCODE_PID": "1"}, clear=True)
def test_repr_html_vscode(gt, snapshot):
    assert infer_render_env() == "vscode"

    assert_rendered_html_repr(snapshot, gt)


@mock.patch.dict(os.environ, {"POSITRON_VERSION": "1"}, clear=True)
def test_repr_html_positron(gt, snapshot):
    assert infer_render_env() == "positron"

    assert_rendered_html_repr(snapshot, gt)


def test_repr_html_default(gt, snapshot):
    assert infer_render_env() == "default"

    assert_rendered_html_repr(snapshot, gt)


def test_repr_latex(gt):
    # A longtable, which stays where the output is (a `table` float doesn't)
    assert gt._repr_latex_() == gt.as_latex(use_longtable=True)
    assert "\\begin{longtable" in gt._repr_latex_()


def test_repr_latex_doesnt_warn(gt, recwarn):
    # as_latex() warns that styles are left out, which would happen on every display
    latex = gt.tab_style(style.fill("red"), loc.body())._repr_latex_()

    assert latex == gt.as_latex(use_longtable=True)
    assert len(recwarn) == 0


def test_repr_latex_none_when_as_latex_raises(gt):
    # Footnotes can't be in LaTeX yet, so there's only the HTML
    assert gt.tab_header("T").tab_footnote("A note", loc.title())._repr_latex_() is None


def test_repr_console_minimal():
    gt = GT(pd.DataFrame({"x": [1, 2], "y": ["a", "b"]}))
    r = repr(gt)

    assert r.startswith("GT(\n")
    assert r.endswith("\n)")
    for f in fields(gt):
        assert f"    {f.name}=" in r

    assert "_tbl_data=<DataFrame 2x2>," in r
    assert "_body=<Body 2x2>," in r
    assert "_boxhead=<Boxhead (2 columns)>," in r
    assert "_stub=<Stub (2 rows)>," in r
    assert "_spanners=<Spanners (0 items)>," in r
    assert "_heading=Heading()," in r
    assert "_summary_rows=<SummaryRows (0 items)>," in r
    assert "_summary_rows_grand=<SummaryRows (0 items)>," in r
    assert "_styles=[]," in r
    assert "_locale=Locale(None)," in r
    assert "_options=<Options (0 set of " in r
    assert "OptionsInfo(" not in r
    assert "0x" not in r


def test_repr_console_populated_polars():
    df = pl.DataFrame(
        {
            "row": ["r1", "r2"],
            "grp": ["g1", "g1"],
            "a": [1.5, 2.5],
            "b": [3.0, 4.0],
        }
    )
    gt = (
        GT(df, rowname_col="row", groupname_col="grp", locale="de")
        .tab_header(title="Sales", subtitle="Q1")
        .tab_spanner(label="Values", columns=["a", "b"])
        .tab_stubhead(label="Item")
        .tab_source_note("Note")
        .tab_footnote("Foot", locations=loc.body(columns="a", rows=[0]))
        .fmt_number(columns="a", decimals=1)
        .tab_style(style.fill("yellow"), loc.body(columns="a", rows=[0]))
        .opt_table_font(font=google_font("IBM Plex Mono"))
        .tab_options(table_width="80%")
        .grand_summary_rows(fns={"Total": pl.col("a").sum()})
    )
    r = repr(gt)

    assert "_tbl_data=<DataFrame 2x4>," in r
    assert "_boxhead=<Boxhead (4 columns)>," in r
    assert "_stub=<Stub (2 rows, 1 group)>," in r
    assert "_spanners=<Spanners (1 item)>," in r
    assert "_heading=Heading(title='Sales', subtitle='Q1')," in r
    assert "_stubhead='Item'," in r
    assert "_summary_rows_grand=<SummaryRows (1 item)>," in r
    assert "_source_notes=<list (1 item)>," in r
    assert "_footnotes=<list (1 item)>," in r
    assert "_styles=<list (2 items)>," in r
    assert "_locale=Locale('de')," in r
    assert "_formats=<list (1 item)>," in r
    assert "_options=<Options (2 set of " in r
    assert "_google_font_imports=<GoogleFontImports (1 item)>," in r


def test_repr_console_empty_and_gti():
    empty_gt = GT(pd.DataFrame({"only_col": []}))
    r_empty = repr(empty_gt)
    assert "_tbl_data=<DataFrame 0x1>," in r_empty
    assert "_boxhead=<Boxhead (1 column)>," in r_empty
    assert "_stub=<Stub (0 rows)>," in r_empty

    gti = GTI(pd.DataFrame({"x": [1]}))
    r_gti = repr(gti)
    assert r_gti.startswith("GTI(\n")
    assert "_tbl_data=<DataFrame 1x1>," in r_gti
    assert "_stub=<Stub (1 row)>," in r_gti
