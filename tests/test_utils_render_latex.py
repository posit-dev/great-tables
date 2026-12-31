import pytest
import re
from enum import Enum
from unittest import mock
import pandas as pd
import polars as pl
import os

from great_tables import GT, exibble, html, loc, md
from great_tables.data import gtcars

from great_tables._utils_render_latex import (
    is_css_length_string,
    is_number_without_units,
    css_length_has_supported_units,
    get_px_conversion,
    get_units_from_length_string,
    convert_to_px,
    convert_to_pt,
    create_wrap_start_l,
    create_fontsize_statement_l,
    create_heading_component_l,
    create_body_component_l,
    create_columns_component_l,
    create_footer_component_l,
    create_wrap_end_l,
    create_table_end_l,
    create_table_start_l,
    derive_table_width_statement_l,
    _render_as_latex,
)


@pytest.fixture
def gt_tbl():
    return GT(pd.DataFrame({"x": [1, 2], "y": [4, 5]}))


@pytest.fixture
def gt_tbl_dec():
    return GT(pd.DataFrame({"x": [1.52, 2.23], "y": [4.75, 5.23]}))


@pytest.fixture
def gt_tbl_sci():
    return GT(pd.DataFrame({"x": [465633.46, -0.00000000345], "y": [4.509, 176.23]}))


@pytest.fixture
def gt_tbl_pct():
    return GT(pd.DataFrame({"x": [0.53, 0.0674], "y": [0.17, 0.32]}))


@pytest.fixture
def gt_tbl_dttm():
    return GT(
        pd.DataFrame(
            {
                "date": ["2023-08-12", "2020-11-17"],
                "time": ["09:21:23", "22:45:02"],
                "dttm": ["2023-08-12 09:21:23", "2020-11-17 22:45:02"],
            }
        )
    )


def test_is_css_length_string():
    assert is_css_length_string("12.5pt")
    assert is_css_length_string("12.5px")
    assert is_css_length_string("12.5")
    assert is_css_length_string("12.5units")


def test_is_number_without_units():
    assert is_number_without_units("12.5")
    assert not is_number_without_units("12.5pt")


def test_css_length_has_supported_units():
    assert css_length_has_supported_units("12.5pt")
    assert css_length_has_supported_units("12.5px")
    assert css_length_has_supported_units("12.5")
    assert css_length_has_supported_units("12.5pt", no_units_valid=False)
    assert css_length_has_supported_units("12.5px", no_units_valid=False)
    assert not css_length_has_supported_units("12.5", no_units_valid=False)
    assert not css_length_has_supported_units("12.8units")
    assert not css_length_has_supported_units("units12.8")


def test_get_units_from_length_string():
    assert get_units_from_length_string("12.5pt") == "pt"
    assert get_units_from_length_string("") == "px"


def test_get_px_conversion_val():
    assert get_px_conversion(length="2343.23pt") == 4 / 3
    assert get_px_conversion(length="43.2px") == 1.0


def test_get_px_conversion_val_raises():
    with pytest.raises(ValueError) as exc_info:
        get_px_conversion(length="12.8bolts")

    assert "Invalid units: bolts" in exc_info.value.args[0]


def test_convert_to_px():
    assert convert_to_px("12.5pt") == 17.0
    assert convert_to_px("12.5px") == 12.5


def test_convert_to_pt():
    assert convert_to_pt("16px") == 12.0


def test_create_fontsize_statement_l(gt_tbl: GT):
    assert create_fontsize_statement_l(gt_tbl) == "\\fontsize{12.0pt}{14.4pt}\\selectfont\n"


def test_create_fontsize_statement_l_pt(gt_tbl: GT):
    gt_tbl_new = gt_tbl.tab_options(table_font_size="18.2pt")

    assert create_fontsize_statement_l(gt_tbl_new) == "\\fontsize{18.2pt}{21.8pt}\\selectfont\n"


def test_create_fontsize_statement_l_px(gt_tbl: GT):
    gt_tbl_new = gt_tbl.tab_options(table_font_size="11px")

    assert create_fontsize_statement_l(gt_tbl_new) == "\\fontsize{8.2pt}{9.9pt}\\selectfont\n"


def test_create_fontsize_statement_l_pct(gt_tbl: GT):
    gt_tbl_new = gt_tbl.tab_options(table_font_size="50%")

    assert create_fontsize_statement_l(gt_tbl_new) == "\\fontsize{6.0pt}{7.2pt}\\selectfont\n"


def test_create_fontsize_statement_l_cm(gt_tbl: GT):
    gt_tbl_new = gt_tbl.tab_options(table_font_size="0.6cm")

    assert create_fontsize_statement_l(gt_tbl_new) == "\\fontsize{17.2pt}{20.7pt}\\selectfont\n"


def test_create_fontsize_statement_l_unknown_unit(gt_tbl: GT):
    gt_tbl_new = gt_tbl.tab_options(table_font_size="1span")

    assert create_fontsize_statement_l(gt_tbl_new) == ""


def test_derive_table_width_statement_l_px_lt(gt_tbl: GT):
    gt_tbl_new = gt_tbl.tab_options(table_width="500px")

    assert (
        derive_table_width_statement_l(gt_tbl_new, use_longtable=True)
        == "\\setlength\\LTleft{\\dimexpr(0.5\\linewidth - 187.5pt)}\n\\setlength\\LTright{\\dimexpr(0.5\\linewidth - 187.5pt)}"
    )


def test_derive_table_width_statement_l_pct_lt(gt_tbl: GT):
    gt_tbl_new = gt_tbl.tab_options(table_width="45%")

    assert (
        derive_table_width_statement_l(gt_tbl_new, use_longtable=True)
        == "\\setlength\\LTleft{0.275\\linewidth}\n\\setlength\\LTright{0.275\\linewidth}"
    )


@pytest.mark.parametrize("table_width", ["50rem", "80vw", "calc(100% - 10px)", "fit-content"])
def test_table_width_without_a_latex_length(gt_tbl: GT, table_width: str):
    gt_tbl_new = gt_tbl.tab_options(table_width=table_width)

    # Both kinds of table are as wide as the line
    assert "\\begin{tabular*}{\\linewidth}" in gt_tbl_new.as_latex()

    with pytest.warns(UserWarning, match="`table_width` value .* can't be used in LaTeX output"):
        latex = gt_tbl_new.as_latex(use_longtable=True)

    assert "\\setlength\\LTleft{0pt}\n\\setlength\\LTright{0pt}\n" in latex


def test_derive_table_width_statement_l_px_no_lt(gt_tbl: GT):
    gt_tbl_new = gt_tbl.tab_options(table_width="500px")

    assert derive_table_width_statement_l(gt_tbl_new, use_longtable=False) == ""


def test_create_fontsize_statement_l_settings():
    gt_tbl = GT(exibble).tab_options(table_font_size="18.5px")

    assert create_fontsize_statement_l(gt_tbl) == "\\fontsize{13.9pt}{16.6pt}\\selectfont\n"


def test_create_heading_component_l():
    gt_tbl_no_heading = GT(exibble)
    gt_tbl_title = GT(exibble).tab_header(title="Title")
    gt_tbl_title_subtitle = GT(exibble).tab_header(title="Title", subtitle="Subtitle")

    assert create_heading_component_l(gt_tbl_no_heading, use_longtable=False) == ""
    assert (
        create_heading_component_l(gt_tbl_title, use_longtable=False)
        == "\\caption*{\n{\\large Title}\n} "
    )
    assert (
        create_heading_component_l(gt_tbl_title_subtitle, use_longtable=False)
        == "\\caption*{\n{\\large Title} \\\\\n{\\small Subtitle}\n} "
    )


def test_create_heading_component_l_label():
    gt_tbl_title = GT(exibble).tab_header(title="Title")
    gt_tbl_title_subtitle = GT(exibble).tab_header(title="Title", subtitle="Subtitle")

    assert (
        create_heading_component_l(gt_tbl_title, use_longtable=False, label="tab:x")
        == "\\caption{Title}\\label{tab:x} "
    )
    assert (
        create_heading_component_l(gt_tbl_title, use_longtable=True, label="tab:x")
        == "\\caption{Title}\\label{tab:x} \\\\"
    )
    assert (
        create_heading_component_l(gt_tbl_title_subtitle, use_longtable=False, label="tab:x")
        == "\\caption[{Title}]{Title \\\\ {\\small Subtitle}}\\label{tab:x} "
    )


def test_create_heading_component_l_label_without_title_raises():
    with pytest.raises(ValueError, match="needs a title"):
        create_heading_component_l(GT(exibble), use_longtable=False, label="tab:x")


@pytest.mark.parametrize("use_longtable", [False, True])
def test_as_latex_label(use_longtable: bool):
    gt_tbl = GT(exibble).tab_header(title="Title", subtitle="Subtitle")

    latex = gt_tbl.as_latex(use_longtable=use_longtable, label="tab:x")

    assert "\\caption[{Title}]{Title \\\\ {\\small Subtitle}}\\label{tab:x}" in latex
    assert "\\caption*" not in latex
    assert latex.count("\\label{") == 1


@pytest.mark.parametrize("label", ["", "tab:{x}", "tab:x%", "tab:#1", "tab:\\x"])
def test_as_latex_label_invalid_raises(label: str):
    gt_tbl = GT(exibble).tab_header(title="Title")

    with pytest.raises(ValueError, match="`label=` must be a non-empty string"):
        gt_tbl.as_latex(label=label)


def test_create_columns_component_l_simple():
    gt_tbl = GT(exibble)

    assert (
        create_columns_component_l(data=gt_tbl)
        == "\\toprule\nnum & char & fctr & date & time & datetime & currency & row & group \\\\ \n\\midrule\\addlinespace[2.5pt]"
    )


def test_create_columns_component_l_simple_hidden_cols():
    gt_tbl = GT(exibble).cols_hide(columns=["char", "date"])

    assert (
        create_columns_component_l(data=gt_tbl)
        == "\\toprule\nnum & fctr & time & datetime & currency & row & group \\\\ \n\\midrule\\addlinespace[2.5pt]"
    )


def test_create_columns_component_l_one_spanner():
    gt_tbl = GT(exibble).tab_spanner(label="Spanner", columns=["num", "char"])

    assert (
        create_columns_component_l(data=gt_tbl)
        == "\\toprule\n\\multicolumn{2}{c}{Spanner} &  &  &  &  &  &  &  \\\\ \n\\cmidrule(lr){1-2}\nnum & char & fctr & date & time & datetime & currency & row & group \\\\ \n\\midrule\\addlinespace[2.5pt]"
    )


def test_create_columns_component_l_adjacent_spanners_hiding():
    gt_tbl = (
        GT(exibble)
        .tab_spanner(label="Spanner 1", columns=["num", "char"])
        .tab_spanner(label="Spanner 2", columns=["date", "time"])
        .tab_spanner(label="Spanner 3", columns=["currency", "row"])
        .cols_hide(columns="row")
    )

    assert (
        create_columns_component_l(data=gt_tbl)
        == "\\toprule\n\\multicolumn{2}{c}{Spanner 1} &  & \\multicolumn{2}{c}{Spanner 2} &  & \\multicolumn{1}{c}{Spanner 3} &  \\\\ \n\\cmidrule(lr){1-2} \\cmidrule(lr){4-5} \\cmidrule(lr){7-7}\nnum & char & fctr & date & time & datetime & currency & group \\\\ \n\\midrule\\addlinespace[2.5pt]"
    )


def test_create_columns_component_l_many_spanners():
    gt_tbl = (
        GT(exibble)
        .tab_spanner(label="Spanner 1", columns=["num", "char"])
        .tab_spanner(label="Spanner 2", columns=["date", "time"])
        .tab_spanner(label="Spanner 3", columns=["currency", "row"])
        .tab_spanner(label="Spanner Above 1", columns=["char", "fctr"])
        .tab_spanner(label="Spanner Above 2", columns=["time", "datetime"])
    )

    assert (
        create_columns_component_l(data=gt_tbl)
        == "\\toprule\n & \\multicolumn{2}{c}{Spanner Above 1} &  & \\multicolumn{2}{c}{Spanner Above 2} &  &  &  \\\\ \n\\cmidrule(lr){2-3} \\cmidrule(lr){5-6}\n\\multicolumn{2}{c}{Spanner 1} &  & \\multicolumn{2}{c}{Spanner 2} &  & \\multicolumn{2}{c}{Spanner 3} &  \\\\ \n\\cmidrule(lr){1-2} \\cmidrule(lr){4-5} \\cmidrule(lr){7-8}\nnum & char & fctr & date & time & datetime & currency & row & group \\\\ \n\\midrule\\addlinespace[2.5pt]"
    )


def _latex_row_width(row: str) -> int:
    """Count the columns a latex row covers, counting each multicolumn by its span."""
    width = 0
    for cell in row.split("&"):
        match = re.search(r"multicolumn\{(\d+)\}", cell)
        width += int(match.group(1)) if match else 1
    return width


@pytest.mark.parametrize(
    "gt_tbl",
    [
        GT(exibble).tab_spanner(label="Spanner", columns=["num", "char"]),
        GT(exibble).tab_spanner(label="Spanner", columns=["fctr", "date"]),
        GT(exibble)
        .tab_spanner(label="Spanner 1", columns=["num", "char"])
        .tab_spanner(label="Spanner 2", columns=["date", "time"])
        .tab_spanner(label="Spanner Above", columns=["char", "fctr"]),
        GT(exibble)
        .tab_stub(rowname_col="row")
        .tab_spanner(label="Spanner", columns=["fctr", "date"]),
    ],
)
def test_create_columns_component_l_rows_span_every_column(gt_tbl: GT):
    rows = [
        row for row in create_columns_component_l(data=gt_tbl).splitlines() if row.endswith("\\\\ ")
    ]

    # Every spanner row has to cover the same number of columns as the headings row
    assert len({_latex_row_width(row) for row in rows}) == 1


def test_create_columns_component_l_cmidrule_follows_the_spanned_columns():
    gt_tbl = GT(exibble).tab_spanner(label="Spanner", columns=["fctr", "date"])

    # fctr and date are the third and fourth columns of exibble
    assert "\\cmidrule(lr){3-4}" in create_columns_component_l(data=gt_tbl)


def test_create_body_component_l_simple(gt_tbl: GT):
    assert create_body_component_l(data=gt_tbl._build_data("latex")) == "1 & 4 \\\\\n2 & 5 \\\\"


def test_create_footer_component_one_note(gt_tbl: GT):
    gt_tbl_new = gt_tbl.tab_source_note(source_note="Source Note.")

    assert (
        create_footer_component_l(gt_tbl_new)
        == "\\begin{minipage}{\\linewidth}\nSource Note.\\\\\n\\end{minipage}"
    )


def test_create_footer_component_two_notes(gt_tbl: GT):
    gt_tbl_new = gt_tbl.tab_source_note(source_note="Source Note 1.").tab_source_note(
        source_note="Source Note 2."
    )

    assert (
        create_footer_component_l(gt_tbl_new)
        == "\\begin{minipage}{\\linewidth}\nSource Note 1.\\\\\nSource Note 2.\\\\\n\\end{minipage}"
    )


def test_create_footer_component_no_notes(gt_tbl: GT):
    assert create_footer_component_l(gt_tbl) == ""


def test_create_body_component_l_fmt_number(gt_tbl_dec: GT):
    gt_tbl_built = gt_tbl_dec.fmt_number(
        columns="x", rows=0, scale_by=-1, decimals=3, pattern="{x} _"
    )._build_data(context="latex")

    assert create_body_component_l(data=gt_tbl_built) == "-1.520 \\_ & 4.75 \\\\\n2.23 & 5.23 \\\\"


def test_create_body_component_l_fmt_integer(gt_tbl_dec: GT):
    gt_tbl_built = gt_tbl_dec.fmt_integer(
        columns="x", rows=0, scale_by=-1, pattern="{x} _"
    )._build_data(context="latex")

    assert create_body_component_l(data=gt_tbl_built) == "-2 \\_ & 4.75 \\\\\n2.23 & 5.23 \\\\"


def test_create_body_component_l_fmt_scientific(gt_tbl_sci: GT):
    gt_tbl_built = gt_tbl_sci.fmt_scientific(columns="x", pattern="{x} _")._build_data(
        context="latex"
    )

    assert (
        create_body_component_l(data=gt_tbl_built)
        == "4.66 $\\times$ 10\\textsuperscript{5} \\_ & 4.509 \\\\\n-3.45 $\\times$ 10\\textsuperscript{-9} \\_ & 176.23 \\\\"
    )


def test_create_body_component_l_fmt_percent(gt_tbl_pct: GT):
    gt_tbl_built = gt_tbl_pct.fmt_percent(columns="x", pattern="{x} _")._build_data(context="latex")

    assert (
        create_body_component_l(data=gt_tbl_built)
        == "53.00\\% \\_ & 0.17 \\\\\n6.74\\% \\_ & 0.32 \\\\"
    )


def test_create_body_component_l_fmt_currency(gt_tbl_dec: GT):
    gt_tbl_built = gt_tbl_dec.fmt_currency(columns="x", pattern="{x} _")._build_data(
        context="latex"
    )

    assert (
        create_body_component_l(data=gt_tbl_built)
        == "\\$1.52 \\_ & 4.75 \\\\\n\\$2.23 \\_ & 5.23 \\\\"
    )


def test_create_body_component_l_fmt_bytes(gt_tbl_sci: GT):
    gt_tbl_built = gt_tbl_sci.fmt_bytes(columns="x", pattern="{x} _")._build_data(context="latex")

    assert (
        create_body_component_l(data=gt_tbl_built)
        == "465.6 kB \\_ & 4.509 \\\\\n0 B \\_ & 176.23 \\\\"
    )


def test_create_body_component_l_fmt_date(gt_tbl_dttm: GT):
    gt_tbl_built = gt_tbl_dttm.fmt_date(
        columns="date", date_style="wday_month_day_year", pattern="{x} _"
    )._build_data(context="latex")

    assert (
        create_body_component_l(data=gt_tbl_built)
        == "Saturday, August 12, 2023 \\_ & 09:21:23 & 2023-08-12 09:21:23 \\\\\nTuesday, November 17, 2020 \\_ & 22:45:02 & 2020-11-17 22:45:02 \\\\"
    )


def test_create_body_component_l_fmt_time(gt_tbl_dttm: GT):
    gt_tbl_built = gt_tbl_dttm.fmt_time(
        columns="time", time_style="h_m_s_p", pattern="{x} _"
    )._build_data(context="latex")

    assert (
        create_body_component_l(data=gt_tbl_built)
        == "2023-08-12 & 9:21:23 AM \\_ & 2023-08-12 09:21:23 \\\\\n2020-11-17 & 10:45:02 PM \\_ & 2020-11-17 22:45:02 \\\\"
    )


def test_create_body_component_l_fmt_datetime(gt_tbl_dttm: GT):
    gt_tbl_built = gt_tbl_dttm.fmt_datetime(
        columns="dttm", date_style="wday_month_day_year", time_style="h_m_s_p", pattern="{x} _"
    )._build_data(context="latex")

    assert (
        create_body_component_l(data=gt_tbl_built)
        == "2023-08-12 & 09:21:23 & Saturday, August 12, 2023 9:21:23 AM \\_ \\\\\n2020-11-17 & 22:45:02 & Tuesday, November 17, 2020 10:45:02 PM \\_ \\\\"
    )


def test_create_body_component_l_fmt_roman(gt_tbl_dec: GT):
    gt_tbl_built = gt_tbl_dec.fmt_roman(columns="x", rows=0, pattern="{x} _")._build_data(
        context="latex"
    )

    assert create_body_component_l(data=gt_tbl_built) == "II \\_ & 4.75 \\\\\n2.23 & 5.23 \\\\"


def test_create_wrap_start():
    assert create_wrap_start_l(use_longtable=False, tbl_pos=None) == "\\begin{table}[!t]"
    assert create_wrap_start_l(use_longtable=False, tbl_pos="!b") == "\\begin{table}[!b]"
    assert create_wrap_start_l(use_longtable=True, tbl_pos=None) == "\\begingroup"


@mock.patch.dict(os.environ, {"QUARTO_BIN_PATH": "1"}, clear=True)
def test_create_wrap_start_quarto():
    assert create_wrap_start_l(use_longtable=False, tbl_pos="!t") == "\\begin{table}"
    assert create_wrap_start_l(use_longtable=True, tbl_pos="!t") == "\\begingroup"


def test_create_wrap_end_l():
    assert create_wrap_end_l(use_longtable=False) == "\\end{table}"
    assert create_wrap_end_l(use_longtable=True) == "\\endgroup"


def test_create_table_end_l_longtable():
    assert create_table_end_l(use_longtable=False) == "\\bottomrule\n\\end{tabular*}"
    assert create_table_end_l(use_longtable=True) == "\\bottomrule\n\\end{longtable}"


def test_create_table_start_l_longtable(gt_tbl: GT):
    gt_tbl_no_source_notes = gt_tbl._build_data(context="latex")
    gt_tbl_source_notes = gt_tbl.tab_source_note(source_note="Note")._build_data(context="latex")

    assert (
        create_table_start_l(
            data=gt_tbl_no_source_notes,
            use_longtable=True,
        )
        == "\\begin{longtable}{rr}"
    )

    assert (
        create_table_start_l(
            data=gt_tbl_source_notes,
            use_longtable=True,
        )
        == "\\setlength{\\LTpost}{0mm}\n\\begin{longtable}{rr}"
    )


def test_create_table_start_l_float_tbl_pct(gt_tbl: GT):
    gt_tbl_new = gt_tbl.tab_options(table_width="50%")

    assert (
        create_table_start_l(
            data=gt_tbl_new,
            use_longtable=False,
        )
        == "\\begin{tabular*}{0.5\\linewidth}{@{\\extracolsep{\\fill}}rr}"
    )


def test_create_table_start_l_float_tbl_px(gt_tbl: GT):
    gt_tbl_new = gt_tbl.tab_options(table_width="500px")

    assert (
        create_table_start_l(
            data=gt_tbl_new,
            use_longtable=False,
        )
        == "\\begin{tabular*}{375.0pt}{@{\\extracolsep{\\fill}}rr}"
    )


@pytest.mark.parametrize(
    "table_width, width_in_pt",
    [("300pt", "300.0pt"), ("10cm", "283.464567pt"), ("4in", "288.0pt"), ("30em", "360.0pt")],
)
def test_create_table_start_l_float_tbl_other_units(gt_tbl: GT, table_width: str, width_in_pt: str):
    # Only widths in pixels used to be used, though a longtable has always taken the other units
    gt_tbl_new = gt_tbl.tab_options(table_width=table_width)

    assert (
        create_table_start_l(
            data=gt_tbl_new,
            use_longtable=False,
        )
        == f"\\begin{{tabular*}}{{{width_in_pt}}}{{@{{\\extracolsep{{\\fill}}}}rr}}"
    )


def test_create_table_start_l_float_tbl_auto(gt_tbl: GT):
    gt_tbl_new = gt_tbl.tab_options(table_width="auto")

    assert (
        create_table_start_l(
            data=gt_tbl_new,
            use_longtable=False,
        )
        == "\\begin{tabular*}{\\linewidth}{@{\\extracolsep{\\fill}}rr}"
    )


def test_snap_render_as_latex_longtable(snapshot):
    gt_tbl = (
        GT(
            gtcars[["mfr", "model", "hp", "trq", "msrp"]].head(5),
        )
        .tab_header(title="The _title_", subtitle="The subtitle")
        .tab_spanner(label="Make _and_ Model", columns=["mfr", "model"])
        .tab_spanner(label="Performance", columns=["hp", "trq"])
        .fmt_currency(columns="msrp")
        .tab_source_note("Note 1")
        .tab_source_note("Note 2")
        .tab_options(table_width="600px", table_font_size="12px")
    )

    latex_str = _render_as_latex(
        data=gt_tbl._build_data(context="latex"), use_longtable=True, tbl_pos=None
    )

    assert snapshot == latex_str


def test_snap_render_as_latex_floating_table(snapshot):
    gt_tbl = (
        GT(
            gtcars[["mfr", "model", "hp", "trq", "msrp"]].head(5),
        )
        .tab_header(title="The _title_", subtitle="The subtitle")
        .tab_spanner(label="Make _and_ Model", columns=["mfr", "model"])
        .tab_spanner(label="Performance", columns=["hp", "trq"])
        .fmt_currency(columns="msrp")
        .tab_source_note("Note 1")
        .tab_source_note("Note 2")
        .tab_options(table_width="600px", table_font_size="12px")
    )

    latex_str = _render_as_latex(
        data=gt_tbl._build_data(context="latex"), use_longtable=False, tbl_pos=None
    )

    assert snapshot == latex_str


class _Separator(str, Enum):
    PIPE = " | "


@pytest.mark.parametrize(
    "sep, footer",
    [
        (None, "One \\& two. {}[3]\\\\"),
        (" | ", "One \\& two. \\textbar{} {}[3]\\\\"),
        ("&nbsp;&middot; ", "One \\& two.\xa0\u00b7 {}[3]\\\\"),
        (" |<br>", "One \\& two. \\textbar{}\\\\\n{}[3]\\\\"),
        ("<br>[x] ", "One \\& two.\\\\\n{}[x] {}[3]\\\\"),
        (" <b>&lt;i&gt;</b> ", "One \\& two. \\textless{}i\\textgreater{} {}[3]\\\\"),
        (" <-> ", "One \\& two. \\textless{}-\\textgreater{} {}[3]\\\\"),
        ('<span title="A > B">|</span>', "One \\& two.\\textbar{}{}[3]\\\\"),
        ("<!-- <br> --> | ", "One \\& two. \\textbar{} {}[3]\\\\"),
        (_Separator.PIPE, "One \\& two. \\textbar{} {}[3]\\\\"),
    ],
)
def test_source_notes_on_one_line(sep: str | None, footer: str):
    gt_tbl = (
        GT(exibble[["num"]].head(1))
        .tab_source_note("One & two.")
        .tab_source_note("[3]")
        .tab_options(source_notes_multiline=False, source_notes_sep=sep)
    )
    start, end = "\\begin{minipage}{\\linewidth}\n", "\n\\end{minipage}"
    assert f"{start}{footer}{end}" in gt_tbl.as_latex()


def test_render_as_latex_with_stub():
    gt_tbl = GT(exibble, rowname_col="row")
    latex_str = _render_as_latex(data=gt_tbl._build_data(context="latex"))

    # Check that stub column is present
    assert "l|" in latex_str

    # Check that row names are present
    assert "row\\_1" in latex_str

    # Check proper structuring with top and bottom rules
    assert "\\toprule" in latex_str
    assert "\\bottomrule" in latex_str


def test_render_as_latex_with_rowgroups():
    gt_tbl = GT(exibble, groupname_col="group")
    latex_str = _render_as_latex(data=gt_tbl._build_data(context="latex"))

    # Row group headers should be present
    assert "\\multicolumn" in latex_str

    # Check that row group names are present
    assert "grp\\_a" in latex_str
    assert "grp\\_b" in latex_str

    # Check for midrule associated with group headers
    assert "\\midrule\\addlinespace[2.5pt]" in latex_str


def test_render_as_latex_with_stub_and_rowgroups():
    gt_tbl = GT(exibble, rowname_col="row", groupname_col="group")
    latex_str = _render_as_latex(data=gt_tbl._build_data(context="latex"))

    # Check that stub column is present
    assert "l|" in latex_str

    # Row group headers should be present
    assert "\\multicolumn" in latex_str

    # Check that both row names and groups are present
    assert "row\\_1" in latex_str
    assert "grp\\_a" in latex_str


def test_render_as_latex_no_stub_no_groups():
    gt_tbl = GT(exibble)
    latex_str = _render_as_latex(data=gt_tbl._build_data(context="latex"))

    # There should be no stub separator
    assert "l|" not in latex_str

    # There should be no multicolumn command for row groups
    assert "\\multicolumn" not in latex_str


def test_render_as_latex_groups_as_column():
    gt_tbl = GT(exibble, groupname_col="group").tab_options(row_group_as_column=True)
    latex_str = _render_as_latex(data=gt_tbl._build_data(context="latex"))

    # There should be a stub separator for the group column
    assert "l|" in latex_str

    # There should not be a multicolumn command
    assert "\\multicolumn" not in latex_str

    # Group labels should appear in cells
    assert "grp\\_a" in latex_str
    assert "grp\\_b" in latex_str


def test_render_as_latex_stub_and_groups_as_column():
    gt_tbl = GT(exibble, rowname_col="row", groupname_col="group").tab_options(
        row_group_as_column=True
    )
    latex_str = _render_as_latex(data=gt_tbl._build_data(context="latex"))

    # Should have two stub columns (group and rowname)
    assert "ll|" in latex_str

    # There should not be a multicolumn command
    assert "\\multicolumn" not in latex_str

    # Both row names and groups should be present
    assert "row\\_1" in latex_str
    assert "grp\\_a" in latex_str


def test_create_body_component_l_groups_as_column_midrule():
    gt_tbl = GT(exibble[["num", "group"]].iloc[2:6], groupname_col="group").tab_options(
        row_group_as_column=True
    )
    result = create_body_component_l(gt_tbl._build_data(context="latex"))

    # Row groups are separated by a midrule, as when the group labels are shown as heading rows
    assert result.splitlines() == [
        "grp\\_a & 33.33 \\\\",
        " & 444.4 \\\\",
        "\\midrule\\addlinespace[2.5pt]",
        "grp\\_b & 5550.0 \\\\",
        " & None \\\\",
    ]


def test_render_as_latex_footnotes_raises():
    gt_tbl = GT(exibble).tab_footnote("A footnote", locations=loc.body(columns="num", rows=[0]))

    with pytest.raises(NotImplementedError) as exc_info:
        _render_as_latex(data=gt_tbl._build_data(context="latex"))

    assert "Footnotes are not yet supported in LaTeX output." in exc_info.value.args[0]


def test_snap_render_as_latex_stub_only(snapshot):
    gt_tbl = GT(exibble, rowname_col="row")
    latex_str = _render_as_latex(data=gt_tbl._build_data(context="latex"))

    assert snapshot == latex_str


def test_snap_render_as_latex_groups_only(snapshot):
    gt_tbl = GT(exibble, groupname_col="group")
    latex_str = _render_as_latex(data=gt_tbl._build_data(context="latex"))

    assert snapshot == latex_str


def test_snap_render_as_latex_stub_and_groups(snapshot):
    gt_tbl = GT(exibble, rowname_col="row", groupname_col="group")
    latex_str = _render_as_latex(data=gt_tbl._build_data(context="latex"))

    assert snapshot == latex_str


def test_snap_render_as_latex_no_stub_no_groups(snapshot):
    gt_tbl = GT(exibble)
    latex_str = _render_as_latex(data=gt_tbl._build_data(context="latex"))

    assert snapshot == latex_str


def test_snap_render_as_latex_groups_as_column(snapshot):
    gt_tbl = GT(exibble, groupname_col="group").tab_options(row_group_as_column=True)
    latex_str = _render_as_latex(data=gt_tbl._build_data(context="latex"))

    assert snapshot == latex_str


def test_snap_render_as_latex_stub_and_groups_as_column(snapshot):
    gt_tbl = GT(exibble, rowname_col="row", groupname_col="group").tab_options(
        row_group_as_column=True
    )
    latex_str = _render_as_latex(data=gt_tbl._build_data(context="latex"))

    assert snapshot == latex_str


def test_create_columns_component_l_with_stub_and_spanner():
    gt_tbl = GT(exibble.head(3), rowname_col="row").tab_spanner(
        label="Numbers", columns=["num", "currency"]
    )
    built = gt_tbl._build_data("latex")
    result = create_columns_component_l(built)

    assert "Numbers" in result


def test_create_columns_component_l_with_stubhead():
    gt_tbl = GT(exibble[["num", "char", "row"]].head(2), rowname_col="row").tab_stubhead(
        label="Row & name"
    )
    result = create_columns_component_l(gt_tbl._build_data("latex"))

    assert result == "\\toprule\nRow \\& name & num & char \\\\ \n\\midrule\\addlinespace[2.5pt]"


def test_create_columns_component_l_with_stubhead_spanning_stub_columns():
    gt_tbl = (
        GT(exibble[["num", "row", "group"]].head(2), rowname_col="row", groupname_col="group")
        .tab_stubhead(label="Stub")
        .tab_options(row_group_as_column=True)
    )
    result = create_columns_component_l(gt_tbl._build_data("latex"))

    assert (
        result
        == "\\toprule\n\\multicolumn{2}{l|}{Stub} & num \\\\ \n\\midrule\\addlinespace[2.5pt]"
    )


def test_create_columns_component_l_with_stubhead_and_spanner():
    gt_tbl = (
        GT(exibble[["num", "currency", "row"]].head(2), rowname_col="row")
        .tab_stubhead(label="Stub")
        .tab_spanner(label="Numbers", columns=["num", "currency"])
    )
    result = create_columns_component_l(gt_tbl._build_data("latex"))

    # The spanner row has a blank stub cell, so its `\\cmidrule` starts after the stub column
    assert result == (
        "\\toprule\n"
        "  & \\multicolumn{2}{c}{Numbers} \\\\ \n"
        "\\cmidrule(lr){2-3}\n"
        "Stub & num & currency \\\\ \n"
        "\\midrule\\addlinespace[2.5pt]"
    )


def test_create_columns_component_l_with_md_stubhead():
    gt_tbl = GT(exibble[["num", "row"]].head(2), rowname_col="row").tab_stubhead(
        label=md("**Bold** _x_")
    )
    result = create_columns_component_l(gt_tbl._build_data("latex"))

    assert (
        result == "\\toprule\n\\textbf{Bold} \\emph{x} & num \\\\ \n\\midrule\\addlinespace[2.5pt]"
    )


def test_create_columns_component_l_with_empty_stubhead():
    # An empty label gives one blank cell per stub column, as with no stubhead at all
    gt_tbl = (
        GT(exibble[["num", "row", "group"]].head(2), rowname_col="row", groupname_col="group")
        .tab_stubhead(label="")
        .tab_options(row_group_as_column=True)
    )
    result = create_columns_component_l(gt_tbl._build_data("latex"))

    assert result == "\\toprule\n  &   & num \\\\ \n\\midrule\\addlinespace[2.5pt]"


@pytest.mark.filterwarnings("ignore:Styles are not yet supported:UserWarning")
def test_render_as_latex_stubhead_footnote_raises():
    # Footnotes aren't supported in LaTeX output, including on the stubhead
    gt_tbl = (
        GT(exibble[["num", "row"]].head(2), rowname_col="row")
        .tab_stubhead(label="Stub")
        .tab_footnote("A footnote", locations=loc.stubhead())
    )

    with pytest.raises(NotImplementedError, match="Footnotes are not yet supported"):
        _render_as_latex(data=gt_tbl._build_data(context="latex"))


def test_render_as_latex_grand_summary_no_stub():
    import polars as pl

    # grand_summary_rows with no stub/group column triggers the else branch in _create_summary_row_l
    df = pl.DataFrame({"a": [1, 2, 3], "b": [4, 5, 6]})
    gt = GT(df).grand_summary_rows(fns={"Total": pl.col("a", "b").sum()})
    built = gt._build_data("latex")
    result = _render_as_latex(built)

    assert "Total" in result


def test_create_summary_row_l_both_stubs():
    # Both group and row stub column present with summary rows.
    # Use exibble (has 'row' and 'group' columns) with grand_summary_rows.
    gt_tbl = GT(exibble.head(4), rowname_col="row", groupname_col="group").grand_summary_rows(
        fns={"Total": lambda df: df.sum(numeric_only=True)}
    )
    built = gt_tbl._build_data("latex")
    result = _render_as_latex(built)

    assert "Total" in result


@pytest.mark.parametrize(
    "stub_args", [{}, {"rowname_col": "row"}, {"rowname_col": "row", "groupname_col": "group"}]
)
def test_render_as_latex_summary_row_label_escaped(stub_args: dict):
    gt_tbl = GT(exibble[["num", "row", "group"]].head(2), **stub_args).grand_summary_rows(
        fns={"Total & 50%": lambda df: df.sum(numeric_only=True)}
    )
    result = _render_as_latex(gt_tbl._build_data(context="latex"))

    assert "Total \\& 50\\%" in result
    assert "Total & 50%" not in result


def test_create_body_component_l_group_summary_rows_side():
    gt_tbl = (
        GT(exibble[["num", "row", "group"]].head(2), rowname_col="row", groupname_col="group")
        .summary_rows(fns={"Min": lambda df: df.min(numeric_only=True)}, side="top")
        .summary_rows(fns={"Max": lambda df: df.max(numeric_only=True)}, side="bottom")
    )
    result = create_body_component_l(gt_tbl._build_data(context="latex"))

    # The `side="top"` summary row comes before the group's rows, the `side="bottom"` one after
    assert result.splitlines() == [
        "\\multicolumn{2}{l}{grp\\_a} \\\\[2.5pt] ",
        "\\midrule\\addlinespace[2.5pt]",
        "Min & 0.1111 \\\\",
        "\\midrule\\addlinespace[2.5pt]",
        "row\\_1 & 0.1111 \\\\",
        "row\\_2 & 2.222 \\\\",
        "\\midrule\\addlinespace[2.5pt]",
        "Max & 2.222 \\\\",
    ]


def test_create_body_component_l_stub_indent():
    gt_tbl = GT(exibble[["num", "row"]].head(3), rowname_col="row").tab_stub_indent(
        rows=[1, 2], indent=2
    )
    result = create_body_component_l(gt_tbl._build_data(context="latex"))

    # Each indentation level is `stub_indent_length` wide (5px by default, or 3.75pt)
    assert result.splitlines() == [
        "row\\_1 & 0.1111 \\\\",
        "\\hspace*{7.5pt}row\\_2 & 2.222 \\\\",
        "\\hspace*{7.5pt}row\\_3 & 33.33 \\\\",
    ]


def test_create_body_component_l_stub_indent_hierarchical_stub():
    gt_tbl = (
        GT(exibble[["num", "group", "row"]].head(2), rowname_col=["group", "row"])
        .tab_stub_indent(rows=[1], indent=1)
        .tab_options(stub_indent_length="8px")
    )
    result = create_body_component_l(gt_tbl._build_data(context="latex"))

    # Only the primary (last) stub column is indented
    assert result.splitlines() == [
        "grp\\_a & row\\_1 & 0.1111 \\\\",
        " & \\hspace*{6pt}row\\_2 & 2.222 \\\\",
    ]


@pytest.mark.parametrize(
    "stub_indent_length,x_out",
    [
        # Absolute lengths are converted to points (exactly, not through whole pixels)
        ("8pt", ["\\hspace*{8pt}b", "\\hspace*{16pt}c"]),
        ("12px", ["\\hspace*{9pt}b", "\\hspace*{18pt}c"]),
        ("0.1in", ["\\hspace*{7.2pt}b", "\\hspace*{14.4pt}c"]),
        ("3mm", ["\\hspace*{8.50394pt}b", "\\hspace*{17.0079pt}c"]),
        ("7", ["\\hspace*{5.25pt}b", "\\hspace*{10.5pt}c"]),
        # Font-relative lengths are kept relative to the font size
        ("1.5em", ["\\hspace*{1.5em}b", "\\hspace*{3em}c"]),
        ("2rem", ["\\hspace*{2em}b", "\\hspace*{4em}c"]),
    ],
)
def test_stub_indent_length_units(stub_indent_length: str, x_out: list[str]):
    df = pl.DataFrame({"r": ["a", "b", "c"], "x": [1, 2, 3]})
    gt = (
        GT(df, rowname_col="r")
        .tab_stub_indent(rows=[1], indent=1)
        .tab_stub_indent(rows=[2], indent=2)
        .tab_options(stub_indent_length=stub_indent_length)
    )
    assert re.findall(r"\\hspace\*\{[^}]*\}\w+", gt.as_latex()) == x_out


def test_stub_indent_length_without_fixed_size_warns_once():
    # A percentage has no fixed size, so the default indent is used (with one warning per table)
    df = pl.DataFrame({"r": ["a", "b", "c"], "x": [1, 2, 3]})
    gt = (
        GT(df, rowname_col="r")
        .tab_stub_indent(rows=[1, 2], indent=1)
        .tab_options(stub_indent_length="10%")
    )

    with pytest.warns(UserWarning, match="can't be used in LaTeX output") as record:
        latex = gt.as_latex()

    assert len([w for w in record if "stub_indent_length" in str(w.message)]) == 1
    assert re.findall(r"\\hspace\*\{[^}]*\}\w+", latex) == [
        "\\hspace*{3.75pt}b",
        "\\hspace*{3.75pt}c",
    ]


def test_convert_to_pt_is_exact():
    assert convert_to_pt("8pt") == 8.0
    assert convert_to_pt("12.5pt") == 12.5
    assert convert_to_pt("1in") == 72.0


def test_cols_align_decimal_latex_uses_phantoms():
    # Unicode spaces (U+2007, U+00A0) aren't available in pdfLaTeX, so the padding uses
    # `\hphantom{}`; escape sequences such as `\%` are measured as one character
    df = pl.DataFrame({"num": [1.5, 22.25, 3.0], "pct": [0.015, 0.2, 1.0]})
    gt = (
        GT(df)
        .fmt_number(columns="num", decimals=3, drop_trailing_zeros=True)
        .fmt_percent(columns="pct", decimals=1, drop_trailing_zeros=True)
        .cols_align_decimal()
    )
    latex = gt.as_latex()

    assert " " not in latex and " " not in latex
    assert "\\hphantom{0}1.5\\hphantom{0} &" in latex
    assert "\\hphantom{0}3\\hphantom{.}\\hphantom{0}\\hphantom{0} &" in latex
    assert "\\hphantom{0}\\hphantom{0}1.5\\%" in latex


def test_cols_align_decimal_latex_measures_the_text_shown():
    # The commands and braces of ` $\times$ 10\textsuperscript{3}` take no space
    df = pl.DataFrame({"num": [1.5, 1000.0]})
    latex = GT(df).fmt_scientific(columns="num").cols_align_decimal().as_latex()

    assert "\n1.50" + "\\hphantom{0}" * 6 + " \\\\\n" in latex
    assert "\n1.00 $\\times$ 10\\textsuperscript{3} \\\\\n" in latex


def test_summary_row_values_latex():
    from functools import partial

    from great_tables import vals

    df = pl.DataFrame({"g": ["a", "a"], "r": ["x", "y"], "p": [0.25, -0.75], "c": [1.5, -2.0]})
    gt = (
        GT(df, rowname_col="r", groupname_col="g")
        .summary_rows(fns={"Mean": pl.col("p").mean()}, fmt=vals.fmt_percent)
        .grand_summary_rows(
            fns={"Total": pl.col("c").sum()}, fmt=partial(vals.fmt_currency, currency="USD")
        )
        .grand_summary_rows(
            fns={"Max": pl.col("c").max()}, fmt=lambda xs: [f"{x} & up" for x in xs]
        )
        .grand_summary_rows(fns={"Min": pl.col("p").min()})
    )
    latex = gt.as_latex()

    # `vals` formatters are run for LaTeX (escaped `%` and `$`, an ASCII minus sign); other
    # formatters and unformatted values are escaped as plain text
    assert "Mean & -25.00\\% & --- \\\\" in latex
    assert "Total & --- & -\\$0.50 \\\\" in latex
    assert "Max & --- & 1.5 \\& up \\\\" in latex
    assert "Min & -0.75 & --- \\\\" in latex

    # HTML output is unchanged
    assert "−25.00%" in gt.as_raw_html()


@pytest.mark.parametrize(
    "side,x_out",
    [
        ("top", ["A & Top & 3 \\\\", " & x & 1 \\\\", " & y & 2 \\\\"]),
        ("bottom", ["A & x & 1 \\\\", " & y & 2 \\\\", " & Bottom & 3 \\\\"]),
    ],
)
def test_summary_rows_group_as_column_latex(side: str, x_out: list[str]):
    # With the group as a column, the group label is in the group's first row (a top summary row,
    # if any), and group summary labels span only the row name column, as in HTML
    df = pl.DataFrame({"g": ["A", "A"], "r": ["x", "y"], "n": [1, 2]})
    gt = (
        GT(df, rowname_col="r", groupname_col="g")
        .summary_rows(fns={side.title(): pl.col("n").sum()}, side=side)
        .tab_options(row_group_as_column=True)
    )
    rows = [line for line in gt.as_latex().splitlines() if line.endswith("\\\\") and "&" in line]

    assert rows == x_out


@pytest.mark.parametrize(
    "side,x_out",
    [
        ("top", ["Top & 4 \\\\", "A & 1 \\\\", " & 3 \\\\", "Top & 2 \\\\", "B & 2 \\\\"]),
        ("bottom", ["A & 1 \\\\", " & 3 \\\\", "Bottom & 4 \\\\", "B & 2 \\\\", "Bottom & 2 \\\\"]),
    ],
)
def test_summary_rows_group_as_column_no_rowname_latex(side: str, x_out: list[str]):
    # Without row labels, the summary labels are in the group column, so the group label is in the
    # group's first data row
    df = pl.DataFrame({"g": ["A", "A", "B"], "n": [1, 3, 2]})
    gt = (
        GT(df, groupname_col="g")
        .summary_rows(fns={side.title(): pl.col("n").sum()}, side=side)
        .tab_options(row_group_as_column=True)
    )
    rows = [line for line in gt.as_latex().splitlines() if line.endswith("\\\\") and "&" in line]

    assert rows == x_out


@pytest.mark.parametrize(
    "text, x_out",
    [
        ("[1] note", "{}[1] note"),
        (" [1]", "{} [1]"),
        ("note [1]", "note [1]"),
        ("* note", "{}* note"),
        (" ** note", "{} ** note"),
        ("note *", "note *"),
        ("", ""),
    ],
)
def test_protect_row_start(text: str, x_out: str):
    from great_tables._utils_render_latex import _protect_row_start

    assert _protect_row_start(text) == x_out


@pytest.mark.parametrize("use_longtable", [False, True])
def test_rows_starting_with_bracket_are_protected(use_longtable: bool):
    # `\\` and `\toprule` take an optional `[...]` argument (looked for past the line break), so
    # every kind of row that can start with `[` gets an empty group first
    df = pl.DataFrame(
        {
            "g": ["[G1]", "[G1]", "[G2]"],
            "r": ["[r1]", "[r2]", "[r3]"],
            "a": ["[1] x", "[2] y", "[3] z"],
        }
    )
    gt = (
        GT(df, rowname_col="r", groupname_col="g")
        .tab_stubhead("[stub]")
        .tab_spanner("[S]", columns="a")
        .summary_rows(fns={"[Total]": pl.len()})
        .grand_summary_rows(fns={"[All]": pl.len()})
        .tab_source_note("[1] first")
        .tab_source_note("[2] second")
    )
    lines = gt.as_latex(use_longtable=use_longtable).splitlines()

    assert not [line for line in lines if line.lstrip().startswith("[")]
    for row_start in [
        "{}[stub]",
        "{}[r1]",
        "{}[r3]",
        "{}[Total]",
        "{}[All]",
        "{}[2] second",
    ]:
        assert any(line.lstrip().startswith(row_start) for line in lines), row_start


@pytest.mark.parametrize("use_longtable", [False, True])
def test_rows_starting_with_asterisk_are_protected(use_longtable: bool):
    # `\\*` is a form of `\\` (the `*` is looked for past the line break), so every kind of row that
    # can start with `*` gets an empty group first, or its first asterisk isn't shown
    df = pl.DataFrame({"r": ["*r1", "**r2"], "a": [1, 2]})
    gt = (
        GT(df, rowname_col="r")
        .tab_stubhead("*stub")
        .grand_summary_rows(fns={"*All": pl.len()})
        .tab_source_note("* p < 0.05")
        .tab_source_note("** p < 0.01")
    )
    lines = gt.as_latex(use_longtable=use_longtable).splitlines()

    assert not [line for line in lines if line.lstrip().startswith("*")]
    for row_start in ["{}*stub", "{}*r1", "{}**r2", "{}*All", "{}* p", "{}** p"]:
        assert any(line.startswith(row_start) for line in lines), row_start


def test_render_latex_null_group_key_has_empty_heading():
    # A missing group key has no label, so its heading row renders empty
    gt = GT(pl.DataFrame({"g": ["a", None], "x": [1, 2]}), groupname_col="g")

    lines = gt.as_latex().splitlines()

    assert "\\multicolumn{1}{l}{a} \\\\[2.5pt] " in lines
    assert "\\multicolumn{1}{l}{} \\\\[2.5pt] " in lines


@pytest.mark.parametrize("br", ["  \n", "<br>"])
def test_render_latex_md_line_breaks_stay_in_cell(br: str):
    # `\\\\` in a cell ends the table's row, so a cell with line breaks has a table of its own
    def cell(text: str, align: str, valign: str) -> str:
        lines = f"{text}\\\\\n{text} 2"
        return f"\\begin{{tabular}}[{valign}]{{@{{}}{align}@{{}}}}{lines}\\end{{tabular}}"

    df = pl.DataFrame(
        {"g": ["g"], "r": [f"row{br}row 2"], "a": [f"left{br}left 2"], "b": [f"right{br}right 2"]}
    )
    latex = (
        GT(df, rowname_col="r", groupname_col="g")
        .tab_header(md(f"title{br}title 2"))
        .tab_stubhead(md(f"stub{br}stub 2"))
        .tab_spanner(md(f"span{br}span 2"), columns=["a", "b"])
        .cols_label(a=md(f"A{br}A 2"))
        .cols_align("left", columns="a")
        .cols_align("right", columns="b")
        .fmt_markdown(columns=["r", "a", "b"])
        .tab_stub_indent(rows=[0], indent=1)
        .tab_source_note(md(f"note{br}note 2"))
        .as_latex()
    )

    assert f"\\multicolumn{{2}}{{c}}{{{cell('span', 'c', 'b')}}}" in latex
    assert f"{cell('stub', 'l', 'b')} & {cell('A', 'l', 'b')} & b \\\\" in latex
    assert (
        f"\\hspace*{{3.75pt}}{cell('row', 'l', 'c')} & {cell('left', 'l', 'c')}"
        f" & {cell('right', 'r', 'c')} \\\\"
    ) in latex

    # Text that isn't in a cell can have line breaks as it is
    assert "{\\large title\\\\\ntitle 2}" in latex
    assert "{\\linewidth}\nnote\\\\\nnote 2\\\\\n" in latex


def test_render_latex_html_line_breaks_as_in_md():
    def latex(text) -> str:
        df = pl.DataFrame({"r": ["r"], "a": [None], "b": ["https://posit.co"]})
        return (
            GT(df, rowname_col="r")
            .tab_header(text("title<br>title 2"), subtitle=text("sub<br>sub 2"))
            .tab_stubhead(text("stub<br>stub 2"))
            .tab_spanner(text("span<br>span 2"), columns=["a", "b"])
            .cols_label(a=text("Price<br>(USD)"))
            .sub_missing(missing_text=text("not<br>known"))
            .fmt_url("b", label=text("link<br>link 2"))
            .tab_source_note(text("note<br>note 2"))
            .as_latex()
        )

    assert "Price\\\\\n(USD)\\end{tabular}" in latex(html)
    assert latex(html) == latex(md)


def test_render_latex_line_break_in_link_label():
    # A break isn't left in the link's group
    gt = GT(pl.DataFrame({"x": ["https://posit.co"]})).fmt_url("x", label=html("a<br>b"))

    assert (
        "\\begin{tabular}[c]{@{}l@{}}\\href{https://posit.co}{a}\\\\\n"
        "\\href{https://posit.co}{b}\\end{tabular} \\\\"
    ) in gt.as_latex()


def test_render_latex_line_breaks_in_math_or_group_kept():
    # These breaks don't end the table's row, so the cell is left as it is
    text = r"\makecell{a\\" + "\n" + r"b} \(\begin{matrix}a\\" + "\n" + r"b\end{matrix}\)"
    gt = GT(pl.DataFrame({"x": ["a"]})).fmt(lambda _: text, columns="x")

    assert f"\n{text} \\\\\n" in gt.as_latex()


def test_render_latex_column_labels_hidden():
    df = pl.DataFrame({"r": ["row"], "a": [1], "b": [2]})
    latex = (
        GT(df, rowname_col="r")
        .tab_stubhead("stubhead")
        .tab_spanner("spanner", columns=["a", "b"])
        .tab_options(column_labels_hidden=True)
        .as_latex()
    )

    assert "stubhead" not in latex
    assert "spanner" not in latex
    assert "\\toprule\nrow & 1 & 2 \\\\" in latex


def test_render_latex_narrow_no_break_space():
    # French locales group digits with U+202F, and French text has it before `:` or `?`
    df = pl.DataFrame({"x": [1234567.5]})
    gt = GT(df, locale="fr").fmt_number("x", pattern="{x}\u202f€").cols_label(x="Prix\u202f:")
    latex = gt.as_latex()

    assert "\nPrix\\,: \\\\" in latex
    assert "\n1\\,234\\,567,50\\,€ \\\\" in latex


def test_render_latex_narrow_no_break_space_in_time():
    df = pl.DataFrame({"x": ["14:35"]})
    latex = GT(df, locale="de").fmt_time("x", time_style="hm").as_latex()

    assert "\n2:35\\,PM \\\\" in latex


def test_render_latex_narrow_no_break_space_in_link():
    # The address keeps the character, as `\,` would change it
    df = pl.DataFrame({"x": ["https://example.com/a\u202fb"]})
    latex = GT(df).fmt_url("x").as_latex()

    assert "\\href{https://example.com/a\u202fb}{https://example.com/a\\,b}" in latex

    df = pl.DataFrame({"x": ["[m](https://example.com/a&#8239;b)"]})
    latex = GT(df).fmt_units("x").as_latex()

    assert "\\href{https://example.com/a\u202fb}{m}" in latex


def test_render_latex_narrow_no_break_space_in_raw_latex():
    # LaTeX from the user is kept as it is (macOS writes the time like this in names of screenshots)
    x = "\\includegraphics{at 2.35\u202fPM.png}"
    gt = GT(pl.DataFrame({"x": [x]}))

    assert x in gt.fmt_passthrough("x", escape=False).as_latex()
    assert x in gt.fmt(lambda x: x, columns="x").as_latex()


def test_render_latex_dashes_and_quotes_print_as_written():
    df = pl.DataFrame({"r": ["--a"], "x": ["--no-cache"], "y": ["2020--2021"], "z": ["5''"]})
    latex = GT(df, rowname_col="r").cols_label(x="x--y").as_latex()

    assert "& x-{}-y & y & z \\\\" in latex
    assert "-{}-a & -{}-no-cache & 2020-{}-2021 & 5'{}' \\\\" in latex


@pytest.mark.parametrize(
    "missing_text,dst", [("---", "---"), ("--", "--"), ("----", "-{}-{}-{}-"), ("a--b", "a-{}-b")]
)
def test_summary_row_missing_text_dash_latex(missing_text: str, dst: str):
    # The default `---` still prints as an em dash
    df = pl.DataFrame({"r": ["a"], "x": [1], "y": ["b"]})
    gt = GT(df, rowname_col="r").grand_summary_rows(
        fns={"Sum": pl.col("x").sum()}, missing_text=missing_text
    )

    assert f"Sum & 1 & {dst} \\\\" in gt.as_latex()


def test_render_latex_auto_align_false_defaults_to_center():
    df = pd.DataFrame({"a": [1], "b": [2]})
    latex = GT(df, auto_align=False).as_latex()

    assert "\\begin{tabular*}{\\linewidth}{@{\\extracolsep{\\fill}}cc}" in latex
    assert "NN" not in latex


def test_render_latex_auto_align_false_with_cols_align():
    df = pd.DataFrame({"a": [1], "b": [2], "c": [3]})
    latex = GT(df, auto_align=False).cols_align("left", columns=["a"]).as_latex()

    assert "\\begin{tabular*}{\\linewidth}{@{\\extracolsep{\\fill}}lcc}" in latex
    assert "NN" not in latex


def test_latex_cols_width():
    gt = GT(pd.DataFrame({"a": [1], "b": ["x"], "c": [2]})).cols_width({"a": "100px", "b": "30%"})

    latex = gt.as_latex()

    assert r">{\raggedleft\arraybackslash}p{\dimexpr 75.0pt-2\tabcolsep\relax}" in latex
    assert r">{\raggedright\arraybackslash}p{\dimexpr 0.3\linewidth-2\tabcolsep\relax}r}" in latex


@pytest.mark.parametrize(
    "table_width, expected",
    [
        ("auto", r"p{\dimexpr 0.8\linewidth-2\tabcolsep\relax}"),
        ("50%", r"p{\dimexpr 0.4\linewidth-2\tabcolsep\relax}"),
        ("400px", r"p{\dimexpr 240.0pt-2\tabcolsep\relax}"),
    ],
)
def test_latex_cols_width_pct_of_table_width(table_width: str, expected: str):
    gt = GT(pd.DataFrame({"a": ["x"]})).cols_width({"a": "80%"})

    latex = gt.tab_options(table_width=table_width).as_latex()

    assert expected in latex


def test_latex_cols_width_stub():
    df = pd.DataFrame({"row": ["r1"], "grp": ["g"], "a": [1]})
    gt = GT(df, rowname_col="row", groupname_col="grp").cols_width({"row": "20%", "a": "10%"})

    latex = gt.as_latex()

    assert (
        r"{\raggedright\arraybackslash}p{\dimexpr 0.2\linewidth-2\tabcolsep\relax}|"
        r">{\raggedleft\arraybackslash}p{\dimexpr 0.1\linewidth-2\tabcolsep\relax}}"
    ) in latex

    # With the row groups as a column, the group column comes first and has no width
    latex = gt.tab_options(row_group_as_column=True).as_latex()

    assert r"\extracolsep{\fill}}l>{\raggedright\arraybackslash}p{\dimexpr 0.2" in latex


def test_latex_cols_width_unusable_unit_warns():
    gt = GT(pd.DataFrame({"a": [1]})).cols_width({"a": "3rem"})

    with pytest.warns(UserWarning, match="can't be used in LaTeX"):
        latex = gt.as_latex()

    assert r"\extracolsep{\fill}}r}" in latex
