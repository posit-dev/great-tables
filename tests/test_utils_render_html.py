import re

import pandas as pd
import polars as pl
import pytest
from great_tables import GT, _utils_render_html, exibble, html, loc, md, style
from great_tables._gt_data import Boxhead, StyleInfo
from great_tables._utils_render_html import (
    create_body_component_h,
    create_columns_component_h,
    create_source_notes_component_h,
)
from tests.utils import (
    DataFrameConstructor,
    assert_rendered_body,
    assert_rendered_columns,
    assert_rendered_source_notes,
)

small_exibble = exibble[["num", "char"]].head(3)


def test_source_notes_snap(snapshot):
    new_gt = (
        GT(exibble)
        .tab_source_note(md("An **important** note."))
        .tab_source_note(md("Another *important* note."))
        .tab_source_note("A plain note.")
        .tab_source_note(html("An <strong>HTML heavy</strong> note."))
    )

    assert_rendered_source_notes(snapshot, new_gt)


def test_render_groups_reordered(snapshot):
    df = pd.DataFrame(
        {"row": [0, 1, 2, 3], "g": ["A", "B", "A", "B"], "x": ["00", "11", "22", "33"]}
    )

    new_gt = GT(df, rowname_col="row", groupname_col="g")

    assert_rendered_body(snapshot, new_gt)


def test_row_group_as_column_with_rowname(snapshot):
    df = pd.DataFrame({"g": ["A", "A", "B"], "x": ["0", "1", "2"], "y": [22, 33, 44]})

    new_gt = GT(df, groupname_col="g", rowname_col="x").tab_options(
        row_group_as_column=True,
    )

    assert_rendered_body(snapshot, new_gt)


def test_row_group_as_column_without_rowname(snapshot):
    df = pd.DataFrame({"g": ["A", "A", "B"], "x": ["0", "1", "2"], "y": [22, 33, 44]})

    new_gt = GT(df, groupname_col="g").tab_options(
        row_group_as_column=True,
    )

    assert_rendered_body(snapshot, new_gt)


def test_groupname_with_no_rowname(snapshot):
    df = pd.DataFrame({"g": ["A", "B"], "x": ["0", "1"], "y": ["22", "33"]})

    new_gt = GT(df, groupname_col="g")

    assert_rendered_body(snapshot, new_gt)


def test_body_multiple_locations(snapshot):
    new_gt = GT(small_exibble).tab_style(
        style=style.fill(color="red"),
        locations=[
            loc.body(columns="num", rows=[0, 2]),
            loc.body(columns="char", rows=[1]),
        ],
    )

    assert_rendered_body(snapshot, new_gt)


def test_body_multiple_styles(snapshot):
    new_gt = GT(small_exibble).tab_style(
        style=[style.fill(color="red"), style.borders("left")],
        locations=loc.body(columns="num", rows=[0]),
    )

    assert_rendered_body(snapshot, new_gt)


def test_styling_data_01(snapshot):
    new_gt = GT(small_exibble).tab_style(
        style=style.text(color="red"),
        locations=loc.body(),
    )

    assert_rendered_body(snapshot, new_gt)


def test_styling_data_02(snapshot):
    new_gt = GT(small_exibble).tab_style(
        style=style.text(color="red"),
        locations=loc.body(columns=["char"]),
    )

    assert_rendered_body(snapshot, new_gt)


def test_styling_data_03(snapshot):
    new_gt = GT(small_exibble).tab_style(
        style=style.text(color="red"),
        locations=loc.body(columns="char", rows=[0, 2]),
    )

    assert_rendered_body(snapshot, new_gt)


def test_styling_data_04(snapshot):
    new_gt = GT(small_exibble).tab_style(
        style=style.text(color="red"),
        locations=loc.body(columns=[], rows=[0, 2]),
    )

    assert_rendered_body(snapshot, new_gt)


def test_styling_data_05(snapshot):
    new_gt = GT(small_exibble).tab_style(
        style=style.text(color="red"),
        locations=loc.body(columns="char", rows=[]),
    )

    assert_rendered_body(snapshot, new_gt)


def test_styling_data_06(snapshot):
    new_gt = GT(small_exibble).tab_style(
        style=style.text(color="red"),
        locations=loc.body(columns=[], rows=[]),
    )

    assert_rendered_body(snapshot, new_gt)


def test_styling_data_07(snapshot):
    new_gt = GT(small_exibble).tab_style(
        style=style.borders(sides="left"),
        locations=loc.body(columns="char", rows=[0, 2]),
    )

    assert_rendered_body(snapshot, new_gt)


def test_styling_data_08(snapshot):
    new_gt = GT(small_exibble).tab_style(
        style=style.borders(sides=["left"]),
        locations=loc.body(columns="char", rows=[0, 2]),
    )

    assert_rendered_body(snapshot, new_gt)


def test_styling_data_09(snapshot):
    new_gt = GT(small_exibble).tab_style(
        style=style.borders(sides=["left", "right"]),
        locations=loc.body(columns="char", rows=[0, 2]),
    )

    assert_rendered_body(snapshot, new_gt)


def test_styling_data_10(snapshot):
    new_gt = GT(small_exibble).tab_style(
        style=style.borders(sides="all"),
        locations=loc.body(columns="char", rows=[0, 2]),
    )

    assert_rendered_body(snapshot, new_gt)


def test_body_cells_only_look_through_their_own_styles(monkeypatch):
    """Rendering time shouldn't grow with the square of the number of columns."""
    n_reads = 0

    def count_reads(self, name):
        nonlocal n_reads
        n_reads += name == "colname"
        return object.__getattribute__(self, name)

    df = pl.DataFrame({f"c{i}": [1, 2] for i in range(30)})
    gt = GT(df).tab_style(style.fill("red"), loc.body()).tab_style(style.borders(), loc.body())
    monkeypatch.setattr(StyleInfo, "__getattribute__", count_reads)
    gt.as_raw_html(css="lean")

    # Each of the styles is read about once, not once for each column
    assert 0 < n_reads <= 4 * len(gt._styles)


def test_render_polars_list_col(snapshot):
    gt = GT(pl.DataFrame({"x": [[1, 2]]}))

    assert_rendered_body(snapshot, gt)


def test_multiple_spanners_pads_for_stubhead_label(snapshot):
    # NOTE: see test_spanners.test_multiple_spanners_above_one
    gt = (
        GT(exibble, rowname_col="row", groupname_col="group")
        .tab_spanner("A", ["num", "char", "fctr"])
        .tab_spanner("B", ["fctr"])
        .tab_spanner("C", ["num", "char"])
        .tab_spanner("D", ["fctr", "date", "time"])
        .tab_spanner("E", spanners=["B", "C"])
        .tab_stubhead(label="Group")
    )

    assert_rendered_columns(snapshot, gt)


# Location style rendering -------------------------------------------------------------------------
# these tests focus on location classes being correctly picked up
def test_loc_column_labels():
    gt = GT(pl.DataFrame({"x": [1], "y": [2]}))

    new_gt = gt.tab_style(style.fill("yellow"), loc.column_labels(columns=["x"]))
    el = create_columns_component_h(new_gt._build_data("html"))

    assert el.name == "tr"
    assert el.children[0].attrs["style"] == (
        "color: var(--_gt-text-dark); background-color: yellow;"
    )
    assert "style" not in el.children[1].attrs


def test_loc_kitchen_sink(snapshot):
    gt = (
        GT(exibble.loc[[0], ["num", "char", "fctr", "row", "group"]])
        .tab_header("title", "subtitle")
        .tab_stub(rowname_col="row", groupname_col="group")
        .tab_source_note("yo")
        .tab_spanner("spanner", ["char", "fctr"])
        .tab_stubhead("stubhead")
    )

    new_gt = (
        gt.tab_style(style.css("BODY"), loc.body())
        # Columns -----------
        .tab_style(style.css("COLUMN_LABEL"), loc.column_labels(columns="num"))
        .tab_style(style.css("COLUMN_HEADER"), loc.column_header())
        .tab_style(style.css("SPANNER_LABEL"), loc.spanner_labels(ids=["spanner"]))
        # Header -----------
        .tab_style(style.css("HEADER"), loc.header())
        .tab_style(style.css("SUBTITLE"), loc.subtitle())
        .tab_style(style.css("TITLE"), loc.title())
        # Footer -----------
        .tab_style(style.css("FOOTER"), loc.footer())
        .tab_style(style.css("SOURCE_NOTES"), loc.source_notes())
        # .tab_style(style.css("AAA"), loc.footnotes())
        # Stub --------------
        .tab_style(style.css("GROUP_LABEL"), loc.row_groups())
        .tab_style(style.css("STUB"), loc.stub())
        .tab_style(style.css("ROW_LABEL"), loc.stub(rows=[0]))
        .tab_style(style.css("STUBHEAD"), loc.stubhead())
    )

    html = new_gt.as_raw_html()
    cleaned = html[html.index("<table") :]
    assert cleaned == snapshot


def test_table_id_used_in_headers(snapshot):
    new_gt = GT(
        pl.DataFrame(
            {
                "Count": [1, 2, 3, 4],
                "Group Label": ["label a", "label b", "label c", "label d"],
            }
        )
    ).with_id("test_id")

    assert_rendered_columns(snapshot, new_gt)


def test_source_notes_non_multiline():
    gt = (
        GT(small_exibble)
        .tab_source_note("Note A")
        .tab_source_note("Note B")
        .tab_options(source_notes_multiline=False, source_notes_sep=" | ")
    )
    built = gt._build_data("html")
    html_out = create_source_notes_component_h(built)

    assert "Note A" in html_out
    assert "Note B" in html_out
    assert " | " in html_out
    assert "<tfoot>" in html_out
    assert "<tr class=" not in html_out.replace('<tr class="gt_sourcenotes">', "")


def test_generate_footnote_mark_numbers():
    from great_tables._utils_render_html import _generate_footnote_mark

    assert _generate_footnote_mark(1, "numbers") == "1"
    assert _generate_footnote_mark(5, "numbers") == "5"


def test_generate_footnote_mark_letters():
    from great_tables._utils_render_html import _generate_footnote_mark

    result = _generate_footnote_mark(1, "letters")

    assert len(result) >= 1


def test_generate_footnote_mark_standard_symbols():
    from great_tables._utils_render_html import _generate_footnote_mark

    result = _generate_footnote_mark(1, "standard")

    assert result == "*"

    result2 = _generate_footnote_mark(2, "standard")

    assert result2 == "†"


def test_generate_footnote_mark_unknown_type_returns_number():
    from great_tables._utils_render_html import _generate_footnote_mark

    result = _generate_footnote_mark(3, "bogus_type")

    assert result == "3"


def test_generate_footnote_mark_list_type():
    from great_tables._utils_render_html import _generate_footnote_mark

    result = _generate_footnote_mark(1, ["A", "B", "C"])

    assert result == "A"

    result2 = _generate_footnote_mark(4, ["A", "B", "C"])

    assert result2 == "AA"


def test_create_footnote_mark_html_empty_mark():
    from great_tables._utils_render_html import _create_footnote_mark_html

    result = _create_footnote_mark_html("")

    assert result == ""


def test_create_footnote_mark_html_with_mark():
    from great_tables._utils_render_html import _create_footnote_mark_html

    result = _create_footnote_mark_html("*")

    assert "gt_footnote_marks" in result
    assert "*" in result


def test_apply_footnote_placement_left():
    from great_tables._utils_render_html import _apply_footnote_placement
    from great_tables._gt_data import FootnotePlacement

    result = _apply_footnote_placement("text", "<mark>", FootnotePlacement.left)

    assert result == "<mark> text"


def test_apply_footnote_placement_right():
    from great_tables._utils_render_html import _apply_footnote_placement
    from great_tables._gt_data import FootnotePlacement

    result = _apply_footnote_placement("text", "<mark>", FootnotePlacement.right)

    assert result == "text<mark>"


def test_apply_footnote_placement_auto_numeric():
    from great_tables._utils_render_html import _apply_footnote_placement

    result = _apply_footnote_placement("42.5", "<mark>", None)

    assert result.startswith("<mark>")


def test_apply_footnote_placement_auto_text():
    from great_tables._utils_render_html import _apply_footnote_placement

    result = _apply_footnote_placement("hello world", "<mark>", None)

    assert result.endswith("<mark>")


def test_is_numeric_content_number():
    from great_tables._utils_render_html import _is_numeric_content

    assert _is_numeric_content("23") is True
    assert _is_numeric_content("3.14") is True


def test_is_numeric_content_text():
    from great_tables._utils_render_html import _is_numeric_content

    assert _is_numeric_content("hello") is False


def test_is_numeric_content_empty():
    from great_tables._utils_render_html import _is_numeric_content

    assert _is_numeric_content("") is False
    assert _is_numeric_content("   ") is False


def test_get_footnote_marks_option_default():
    from great_tables._utils_render_html import _get_footnote_marks_option

    gt = GT(small_exibble)
    built = gt._build_data("html")
    result = _get_footnote_marks_option(built)
    assert result is not None


def test_get_spanners_matrix_height():
    from great_tables._utils_render_html import _get_spanners_matrix_height

    gt = GT(small_exibble)
    built = gt._build_data("html")
    height = _get_spanners_matrix_height(built)

    assert isinstance(height, int)
    assert height >= 1


def test_get_footnote_marks_option_fallback_no_options():
    from great_tables._utils_render_html import _get_footnote_marks_option

    # Test the fallback `return "numbers"` path when data has no _options attribute
    class FakeData:
        pass

    result = _get_footnote_marks_option(FakeData())

    assert result == "numbers"


def test_get_footnote_marks_option_fallback_none_value():
    from great_tables._utils_render_html import _get_footnote_marks_option
    from unittest.mock import MagicMock

    # Test the fallback when marks_value is None
    mock_option = MagicMock()
    mock_option.value = None
    mock_options = MagicMock()
    mock_options.footnotes_marks = mock_option
    mock_data = MagicMock()
    mock_data._options = mock_options
    result = _get_footnote_marks_option(mock_data)

    assert result == "numbers"


def test_source_notes_empty_returns_empty_string():
    from great_tables._utils_render_html import create_source_notes_component_h

    gt = GT(small_exibble)  # no source notes
    built = gt._build_data("html")
    result = create_source_notes_component_h(built)

    assert result == ""


def test_footer_empty_returns_empty_string():
    from great_tables._utils_render_html import create_footer_component_h

    gt = GT(small_exibble)  # no source notes or footnotes
    built = gt._build_data("html")
    result = create_footer_component_h(built)

    assert result == ""


def test_get_table_defs_percentage_widths():
    from great_tables._utils_render_html import _get_table_defs

    gt = GT(small_exibble).cols_width(cases={"num": "50%", "char": "50%"})
    built = gt._build_data("html")
    result = _get_table_defs(built)

    # table_width should be set to "100%" when all columns use % widths and table_width is "auto"
    assert result["table_style"] is not None
    assert "100%" in result["table_style"]


def test_heading_subtitle_without_title_raises():
    # ValueError when subtitle is provided without a title
    from great_tables._utils_render_html import create_heading_component_h
    import great_tables._gt_data as gt_data

    gt = GT(small_exibble)
    built = gt._build_data("html")

    # Use GTData._replace() helper to swap in a heading that has subtitle but no title
    heading_no_title = gt_data.Heading(title=None, subtitle="a subtitle")
    built_modified = built._replace(_heading=heading_no_title)
    with pytest.raises(ValueError, match="subtitle was provided without a title"):
        create_heading_component_h(built_modified)


def test_column_labels_hidden_returns_empty_string():
    # Return "" when column_labels_hidden option is True
    from great_tables._utils_render_html import create_columns_component_h

    gt = GT(small_exibble).tab_options(column_labels_hidden=True)
    built = gt._build_data("html")
    result = create_columns_component_h(built)

    assert result == ""


def test_spanner_covering_all_columns_else_branch():
    from great_tables._utils_render_html import create_columns_component_h
    import polars as pl

    df = pl.DataFrame({"a": [1, 2], "b": [3, 4]})
    gt = GT(df).tab_spanner("All", ["a", "b"])
    built = gt._build_data("html")
    result = create_columns_component_h(built)

    assert result is not None
    assert "All" in str(result)


def _get_body_html(gt: GT) -> str:
    built = gt._build_data("html")
    return create_body_component_h(built)


def _get_columns_html(gt: GT) -> str:
    built = gt._build_data("html")
    return str(create_columns_component_h(built))


def _stub_cells(body: str) -> list[tuple[str, str]]:
    """Get the (rowspan, text) of each stub cell in the table body; rowspan is "" when unset."""
    import re

    return re.findall(r'<th (?:rowspan="(\d+)" )?scope="row(?:group)?"[^>]*gt_stub">([^<]*)<', body)


def test_multi_col_stub_data_model_two_levels():
    """A rowname_col list sets the stub levels; the last column is the primary row identifier."""
    df = pd.DataFrame({"ticker": ["AAPL"], "sector": ["Tech"], "price": [150]})
    gt = GT(df, rowname_col=["sector", "ticker"])

    stub_cols = gt._boxhead._get_stub_columns()
    assert [c.var for c in stub_cols] == ["sector", "ticker"]
    assert [c.stub_level for c in stub_cols] == [0, 1]
    assert gt._boxhead._get_stub_column().var == "ticker"
    assert [row.rowname for row in gt._stub.rows] == ["AAPL"]


def test_multi_col_stub_layout_length():
    """_get_stub_layout returns one entry per stub column."""
    df = pd.DataFrame({"sector": ["Tech"], "ticker": ["AAPL"], "price": [150]})
    gt = GT(df, rowname_col=["sector", "ticker"])
    built = gt._build_data("html")
    layout = built._stub._get_stub_layout(
        has_summary_rows=False, options=built._options, boxhead=built._boxhead
    )
    assert len(layout) == 2
    assert all(e == "rowname" for e in layout)


def test_multi_col_stub_header_colspan():
    """Column header emits colspan=2 for a two-column stub."""
    df = pd.DataFrame({"sector": ["Tech"], "ticker": ["AAPL"], "price": [150]})
    gt = GT(df, rowname_col=["sector", "ticker"])
    col_html = _get_columns_html(gt)
    assert 'colspan="2"' in col_html


def test_multi_col_stub_three_levels_header_colspan():
    """Column header emits colspan=3 for a three-column stub."""
    df = pd.DataFrame({"a": ["x"], "b": ["y"], "c": ["z"], "val": [1]})
    gt = GT(df, rowname_col=["a", "b", "c"])
    col_html = _get_columns_html(gt)
    assert 'colspan="3"' in col_html


def test_multi_col_stub_renders_all_columns_in_body():
    """All stub column values appear in the body HTML."""
    df = pd.DataFrame({"sector": ["Tech"], "ticker": ["AAPL"], "price": [150]})
    gt = GT(df, rowname_col=["sector", "ticker"])
    body = _get_body_html(gt)
    assert "Tech" in body
    assert "AAPL" in body
    assert "150" in body


def test_multi_col_stub_rowspan_collapse():
    """Repeated outer-level values get rowspan > 1; inner values are not collapsed."""
    df = pd.DataFrame(
        {
            "sector": ["Tech", "Tech", "Finance"],
            "ticker": ["AAPL", "MSFT", "JPM"],
            "price": [150, 280, 140],
        }
    )
    gt = GT(df, rowname_col=["sector", "ticker"])
    body = _get_body_html(gt)

    # "Tech" should appear with rowspan="2"
    assert 'rowspan="2"' in body
    # The second Tech row should NOT repeat the sector cell
    # (it is omitted because covered by the rowspan)
    tech_count = body.count(">Tech<")
    assert tech_count == 1

    # All ticker values still appear
    assert "AAPL" in body
    assert "MSFT" in body
    assert "JPM" in body


def test_multi_col_stub_no_spurious_collapse_when_values_differ():
    """Non-repeating outer values each get their own cell (rowspan=1)."""
    df = pd.DataFrame(
        {
            "sector": ["Tech", "Finance", "Healthcare"],
            "ticker": ["AAPL", "JPM", "JNJ"],
            "price": [150, 140, 90],
        }
    )
    gt = GT(df, rowname_col=["sector", "ticker"])
    body = _get_body_html(gt)

    # No rowspan attribute should appear
    assert 'rowspan="' not in body


def test_multi_col_stub_group_boundary_resets_rowspan():
    """The same outer value in different groups is NOT collapsed across the boundary."""
    df = pd.DataFrame(
        {
            "region": ["North", "North", "South", "South"],
            "sector": ["Tech", "Finance", "Tech", "Finance"],
            "ticker": ["AAPL", "JPM", "NVDA", "BAC"],
            "price": [150, 140, 430, 33],
        }
    )
    gt = GT(df, rowname_col=["sector", "ticker"], groupname_col="region")
    body = _get_body_html(gt)

    # "Tech" appears in both groups — should NOT have rowspan="2" across groups
    # Each group's Tech gets its own cell (rowspan=1, no attribute)
    assert 'rowspan="2"' not in body
    # Both Tech and Finance appear (once per group)
    assert body.count(">Tech<") == 2
    assert body.count(">Finance<") == 2


def test_multi_col_stub_rowspan_within_group(frame_constructor: DataFrameConstructor):
    """When using row_group_as_column, rowspan collapsing still works within each group."""
    df = frame_constructor(
        {
            "region": ["North", "North", "South"],
            "sector": ["Tech", "Tech", "Tech"],
            "ticker": ["AAPL", "MSFT", "NVDA"],
            "price": [150, 280, 430],
        }
    )
    gt = GT(df, rowname_col=["sector", "ticker"], groupname_col="region")
    body = _get_body_html(gt)

    # South's Tech row follows North's two, but the group boundary keeps it out of their rowspan
    assert _stub_cells(body) == [
        ("2", "Tech"),
        ("", "AAPL"),
        ("", "MSFT"),
        ("", "Tech"),
        ("", "NVDA"),
    ]


def test_multi_col_stub_single_col_unchanged():
    """Single string rowname_col behaves exactly as before."""
    df = pd.DataFrame({"ticker": ["AAPL", "MSFT"], "price": [150, 280]})
    gt = GT(df, rowname_col="ticker")

    assert [c.var for c in gt._boxhead._get_stub_columns()] == ["ticker"]
    body = _get_body_html(gt)
    # No rowspan attributes for single-column stub
    assert 'rowspan="' not in body


def test_multi_col_stub_list_with_one_element_same_as_string():
    """A list with one column gives the same table as a string."""
    df = pd.DataFrame({"ticker": ["AAPL"], "price": [150]})
    assert (
        GT(df, rowname_col=["ticker"], id="t").as_raw_html()
        == GT(df, rowname_col="ticker", id="t").as_raw_html()
    )


def test_multi_col_stub_overlap_with_groupname_col_raises():
    """A column name cannot appear in both rowname_col list and groupname_col."""
    df = pd.DataFrame({"sector": ["Tech"], "ticker": ["AAPL"], "price": [150]})
    with pytest.raises(ValueError):
        GT(df, rowname_col=["sector", "ticker"], groupname_col="sector")


def test_text_transform_stub_applies_to_all_stub_cols():
    """text_transform(loc.stub()) must transform every stub column, not just the first."""
    from great_tables import loc

    df = pd.DataFrame(
        {
            "sector": ["Tech", "Finance"],
            "ticker": ["AAPL", "JPM"],
            "price": [150, 140],
        }
    )
    gt = GT(df, rowname_col=["sector", "ticker"]).text_transform(
        locations=loc.stub(),
        fn=lambda x: x.upper(),
    )
    body = _get_body_html(gt)

    # Both stub columns should be upper-cased
    assert "TECH" in body
    assert "FINANCE" in body
    assert "AAPL" in body
    assert "JPM" in body
    # Original casing should not appear
    assert ">Tech<" not in body
    assert ">Finance<" not in body


def test_text_transform_stub_no_stub_is_noop():
    """text_transform(loc.stub()) on a table with no stub should not error."""
    from great_tables import loc

    df = pd.DataFrame({"x": [1, 2], "y": [3, 4]})
    gt = GT(df).text_transform(locations=loc.stub(), fn=str.upper)
    assert gt.as_raw_html()  # should render without error


def test_text_transform_stub_skips_na_values(frame_constructor: DataFrameConstructor):
    """text_transform(loc.stub()) must skip cells that are NA in both body and source data."""
    from great_tables import loc

    df = frame_constructor({"name": ["Alice", None, "Bob"], "value": [1, 2, 3]})
    gt = GT(df, rowname_col="name").text_transform(locations=loc.stub(), fn=str.upper)
    body = _get_body_html(gt)
    assert [text for _, text in _stub_cells(body)] == ["ALICE", "None", "BOB"]


def test_cols_width_stub_sentinel_no_stub_is_noop():
    """cols_width({stub: ...}) on a table with no stub should not error."""
    from great_tables import stub

    df = pd.DataFrame({"x": [1, 2], "y": [3, 4]})
    gt = GT(df).cols_width({stub: "120px"})
    assert gt.as_raw_html()  # should render without error


def test_cols_width_stub_sentinel_applies_to_all_stub_cols():
    """cols_width(stub) must set width on every stub column for multi-col stubs."""
    from great_tables import stub

    df = pd.DataFrame(
        {
            "sector": ["Tech"],
            "ticker": ["AAPL"],
            "price": [150],
        }
    )
    gt = GT(df, rowname_col=["sector", "ticker"]).cols_width({stub: "120px"})

    # Both stub columns should have the width recorded in the boxhead
    stub_cols = gt._boxhead._get_stub_columns()
    assert len(stub_cols) == 2
    assert all(c.column_width == "120px" for c in stub_cols)


def test_list_stubhead_with_spanner_renders_separate_th_cells():
    """tab_stubhead(list) + tab_spanner: each stub column gets its own <th> in the spanner row."""
    df = pd.DataFrame(
        {
            "sector": ["Tech", "Finance"],
            "ticker": ["AAPL", "JPM"],
            "price": [150.0, 140.0],
            "mkt_cap": [2.94, 0.57],
        }
    )
    gt = (
        GT(df, rowname_col=["sector", "ticker"])
        .tab_stubhead(label=["Sector", "Ticker"])
        .tab_spanner(label="Financials", columns=["price", "mkt_cap"])
    )
    col_html = _get_columns_html(gt)
    assert "Sector" in col_html
    assert "Ticker" in col_html


def test_list_stubhead_with_nested_spanners_renders_placeholders():
    """tab_stubhead(list) + 2 spanner levels: blank placeholders emitted for higher rows."""
    df = pd.DataFrame(
        {
            "sector": ["Tech", "Finance"],
            "ticker": ["AAPL", "JPM"],
            "price": [150.0, 140.0],
            "mkt_cap": [2.94, 0.57],
        }
    )
    gt = (
        GT(df, rowname_col=["sector", "ticker"])
        .tab_stubhead(label=["Sector", "Ticker"])
        .tab_spanner(label="Inner", columns=["price", "mkt_cap"])
        .tab_spanner(label="Outer", spanners=["Inner"])
    )
    col_html = _get_columns_html(gt)
    assert "Sector" in col_html
    assert "Ticker" in col_html


def test_grand_summary_colspan_correct_for_multi_col_stub_with_group():
    """Grand summary row colspan must cover group col + all row stub cols."""
    df = pd.DataFrame(
        {
            "region": ["North", "North"],
            "sector": ["Tech", "Finance"],
            "ticker": ["AAPL", "JPM"],
            "price": [150.0, 140.0],
        }
    )
    gt = (
        GT(df, rowname_col=["sector", "ticker"], groupname_col="region")
        .tab_options(row_group_as_column=True)
        .grand_summary_rows(
            fns={"Total": lambda x: x.sum()},
        )
    )
    body = _get_body_html(gt)

    # With row_group_as_column=True: 1 group col + 2 row stub cols = colspan 3
    assert 'colspan="3"' in body
    # The old hardcoded colspan="2" must NOT appear in the grand summary row
    assert 'colspan="2"' not in body


def _header_cells(html_str: str) -> list[tuple[str, str]]:
    """Get the (class, scope) of each stub and group heading `<th>` in the table body."""
    import re

    body = html_str.split('class="gt_table_body"')[1]
    cells = re.findall(r"<th\b([^>]*)>", body)
    out = []
    for attrs in cells:
        classes = re.search(r'class="([^"]*)"', attrs).group(1).split()
        kind = next(
            k
            for k in ("gt_summary_row", "gt_stub_row_group", "gt_group_heading", "gt_stub")
            if k in classes
        )
        scope = re.search(r'scope="([^"]*)"', attrs)
        out.append((kind, scope.group(1) if scope else ""))
    return out


def test_stub_cells_scope_hierarchical_stub():
    # Stub cells are row headers; a merged outer cell is the header of the rows it spans
    df = pl.DataFrame(
        {"a": ["A", "A", "B"], "b": ["x", "y", "z"], "g": ["G", "G", "H"], "n": [1, 2, 3]}
    )
    html_str = GT(df, rowname_col=["a", "b"], groupname_col="g").as_raw_html()

    assert _header_cells(html_str) == [
        ("gt_group_heading", "colgroup"),
        ("gt_stub", "rowgroup"),
        ("gt_stub", "row"),
        ("gt_stub", "row"),
        ("gt_group_heading", "colgroup"),
        ("gt_stub", "row"),
        ("gt_stub", "row"),
    ]


def test_stub_cells_scope_row_group_as_column_and_summary():
    df = pl.DataFrame({"b": ["x", "y", "z"], "g": ["G", "G", "H"], "n": [1, 2, 3]})
    html_str = (
        GT(df, rowname_col="b", groupname_col="g")
        .summary_rows(fns={"Sum": pl.col("n").sum()})
        .tab_options(row_group_as_column=True)
        .as_raw_html()
    )

    assert _header_cells(html_str) == [
        ("gt_stub_row_group", "rowgroup"),
        ("gt_stub", "row"),
        ("gt_stub", "row"),
        ("gt_summary_row", "row"),
        ("gt_stub_row_group", "rowgroup"),
        ("gt_stub", "row"),
        ("gt_summary_row", "row"),
    ]


@pytest.mark.parametrize(
    "side,x_rows",
    [
        ("bottom", [["A", "1"], ["2"], ["Total", "3"], ["B", "3"], ["Total", "3"]]),
        ("top", [["Total", "3"], ["A", "1"], ["2"], ["Total", "3"], ["B", "3"]]),
    ],
)
def test_row_group_as_column_summary_rows_without_rowname(side: str, x_rows: list[list[str]]):
    import re

    df = pl.DataFrame({"g": ["A", "A", "B"], "n": [1, 2, 3]})
    gt = (
        GT(df, groupname_col="g")
        .tab_options(row_group_as_column=True)
        .summary_rows(fns={"Total": pl.col("n").sum()}, side=side)
    )
    body = _get_body_html(gt)
    trs = body.split("<tr")[1:]

    # The summary labels are in the group column, so a group's label spans its data rows only (or
    # it would push the summary values a column to the right, away from their column labels)
    assert [re.findall(r"<t[hd]\b[^>]*>([^<]*)<", tr) for tr in trs] == x_rows
    assert re.findall(r'rowspan="(\d+)"', body) == ["2", "1"]

    # The line between groups is above the first row of each one
    assert [i for i, tr in enumerate(trs) if "gt_row_group_first" in tr] == [0, 3]


def test_group_heading_scope_single_column():
    # A group heading over a single column is a column header (as in R gt)
    html_str = GT(pl.DataFrame({"g": ["G"], "n": [1]}), groupname_col="g").as_raw_html()
    assert _header_cells(html_str) == [("gt_group_heading", "col")]


# Header ids and `headers` attributes ---------------------------------------------------------


def _header_attrs(html_str: str) -> tuple[list[str], list[list[str]]]:
    """Get the ids in the table, and the `headers` (split) of each body data cell."""
    import re

    table = html_str.split("<table", 1)[1]
    body = table.split('class="gt_table_body"', 1)[1]
    ids = re.findall(r'\bid="([^"]*)"', table)
    headers = [m.split() for m in re.findall(r'<td\b[^>]*\bheaders="([^"]*)"', body)]
    return ids, headers


_HEADER_DF = pl.DataFrame(
    {
        "a": ["A", "A", "B", "B"],
        "b": ["x", "y", "z", "w"],
        "g": ["G 1", "G 1", "H", "H"],
        "num": [1.0, 2.0, 3.0, 4.0],
        "n2": [5, 6, 7, 8],
    }
)


@pytest.mark.parametrize(
    "make_gt",
    [
        lambda df: GT(df.select("num", "n2")),
        lambda df: GT(df, rowname_col=["a", "b"], groupname_col="g"),
        lambda df: GT(df, rowname_col="b", groupname_col="g").tab_options(row_group_as_column=True),
        lambda df: GT(df.select("g", "num"), groupname_col="g"),
        lambda df: (
            GT(df, rowname_col="b")
            .tab_spanner("Inner", ["num", "n2"])
            .tab_spanner("Outer", ["num", "n2"], level=2)
        ),
        lambda df: (
            GT(df, rowname_col=["a", "b"], groupname_col="g")
            .summary_rows(fns={"Sum": pl.col("num").sum()}, side="top")
            .grand_summary_rows(fns={"Total": pl.col("num").sum()})
            .tab_options(row_group_as_column=True)
        ),
        lambda df: GT(df, rowname_col="b", groupname_col="g", id="my table"),
    ],
)
def test_body_cell_headers_refer_to_unique_ids(make_gt):
    # Every data cell lists its headers, and each of those is the id of a cell in the table
    ids, headers = _header_attrs(make_gt(_HEADER_DF).as_raw_html())

    assert len(ids) == len(set(ids))
    assert headers and all(cell_headers for cell_headers in headers)
    assert all(h in ids for cell_headers in headers for h in cell_headers)


def test_body_cell_headers_list_group_stub_spanners_and_column():
    gt = GT(_HEADER_DF, rowname_col=["a", "b"], groupname_col="g").tab_spanner("S", ["num", "n2"])
    _, headers = _header_attrs(gt.as_raw_html())

    # The second row's outer stub cell is merged with the first row's, which heads both rows
    assert headers[0] == ["G-1", "stub-1-1", "stub-1-2", "S", "num"]
    assert headers[2] == ["G-1", "stub-1-1", "stub-2-2", "S", "num"]


def test_summary_cell_headers_refer_to_summary_label():
    gt = GT(_HEADER_DF, rowname_col="b", groupname_col="g").summary_rows(
        fns={"Sum": pl.col("num").sum()}
    )
    _, headers = _header_attrs(gt.as_raw_html())

    assert ["G-1", "summary-G-1-Sum", "num"] in headers


def test_header_ids_are_sanitized_and_deduplicated():
    gt = (
        GT(_HEADER_DF.select("num", "n2"), id="t 1")
        .tab_spanner(md("**num**"), ["num", "n2"])
        .tab_spanner("A & B", ["num"], level=2)
    )
    ids, _ = _header_attrs(gt.as_raw_html())

    # Ids have no spaces or markup, are prefixed by the (sanitized) table id, and a spanner
    # labeled like a column gets a suffix
    assert set(ids) == {"t-1-num", "t-1-n2", "t-1-num-2", "t-1-A-B"}


def test_split_spanner_cells_have_their_own_ids():
    df = pl.DataFrame({"a": [1], "b": [2], "c": [3]})

    # A column moved into a spanner splits it into two cells
    gt = GT(df).tab_spanner("S", ["a", "b"]).cols_move("c", after="a")
    ids, headers = _header_attrs(gt.as_raw_html())
    assert sorted(ids) == ["S", "S-2", "a", "b", "c"]
    assert headers == [["S", "a"], ["c"], ["S-2", "b"]]

    # The same goes for a spanner that's above other spanners
    gt = GT(df).tab_spanner("In", ["a", "b"]).tab_spanner("Out", ["a", "c"], gather=False)
    ids, headers = _header_attrs(gt.as_raw_html())
    assert sorted(ids) == ["In", "Out", "Out-2", "a", "b", "c"]
    assert headers == [["Out", "In", "a"], ["In", "b"], ["Out-2", "c"]]


def test_numeric_group_ids(frame_constructor: DataFrameConstructor):
    df = frame_constructor({"g": [0, 0, 1], "n": [1, 2, 3]})
    ids, headers = _header_attrs(GT(df, groupname_col="g").as_raw_html())

    assert {"0", "1"} <= set(ids)
    assert headers[0] == ["0", "n"]


def test_hidden_column_labels_have_no_header_ids():
    # Without column labels, body cells are headed by their row headers only
    gt = GT(_HEADER_DF, rowname_col="b", groupname_col="g").tab_options(column_labels_hidden=True)
    _, headers = _header_attrs(gt.as_raw_html())

    assert headers[0] == ["G-1", "stub-1"]


# The table's accessible name (title) and description (subtitle) ------------------------------


def _table_aria(html_str: str) -> dict[str, str]:
    import re

    table_tag = re.search(r"<table\b[^>]*>", html_str).group(0)
    return dict(re.findall(r'(aria-labelledby|aria-describedby)="([^"]*)"', table_tag))


def _heading_ids(html_str: str) -> dict[str, str]:
    import re

    return {
        kind: id_
        for kind, id_ in re.findall(r'<td\b[^>]*gt_(title|subtitle)\b[^>]*\bid="([^"]*)"', html_str)
    }


def test_table_named_by_title_and_described_by_subtitle():
    html_str = GT(pl.DataFrame({"x": [1]})).tab_header("Title", "Subtitle").as_raw_html()

    assert _heading_ids(html_str) == {"title": "title", "subtitle": "subtitle"}
    assert _table_aria(html_str) == {"aria-labelledby": "title", "aria-describedby": "subtitle"}


def test_table_title_id_avoids_column_ids():
    # A column named `title` keeps its id; the title cell's id gets a suffix
    gt = GT(pl.DataFrame({"title": [1]}), id="t 1").tab_header(md("**Title**"))
    html_str = gt.as_raw_html()

    assert _heading_ids(html_str) == {"title": "t-1-title-2"}
    assert _table_aria(html_str) == {"aria-labelledby": "t-1-title-2"}
    assert 'id="t-1-title"' in html_str


def test_table_without_title_has_no_name():
    assert _table_aria(GT(pl.DataFrame({"x": [1]})).as_raw_html()) == {}


def test_table_named_by_title_with_column_labels_hidden():
    gt = GT(pl.DataFrame({"x": [1]})).tab_header("Title").tab_options(column_labels_hidden=True)
    assert _table_aria(gt.as_raw_html()) == {"aria-labelledby": "title"}


def test_body_rows_only_look_through_their_own_styles(monkeypatch):
    """Rendering time shouldn't grow with the number of styles in other rows."""
    n_rows = 20
    seen = []
    create_row = _utils_render_html._create_row_component_h

    def spy(*args, **kwargs):
        seen.append((kwargs["row_index"], kwargs["styles_cells"], kwargs["styles_labels"]))
        return create_row(*args, **kwargs)

    monkeypatch.setattr(_utils_render_html, "_create_row_component_h", spy)

    df = pd.DataFrame({"row": [f"r{i}" for i in range(n_rows)], "x": range(n_rows)})
    GT(df, rowname_col="row").data_color("x").tab_style(style.fill("red"), loc.stub()).as_raw_html()

    assert len(seen) == n_rows
    for row_index, styles_cells, styles_labels in seen:
        assert [x.rownum for x in styles_cells] == [row_index]
        assert [x.rownum for x in styles_labels] == [row_index]


def test_body_styles_apply_in_order_when_indexed_by_row():
    """Later styles of a cell still come after earlier ones."""
    df = pd.DataFrame({"x": [1, 2], "y": [3, 4]})
    body = _get_body_html(
        GT(df)
        .tab_style(style.text(size="1px"), loc.body())
        .tab_style(style.text(size="2px"), loc.body("x", [1]))
    )
    assert re.findall(r'<td style="([^"]*)"', body) == [
        "font-size: 1px;",
        "font-size: 1px;",
        "font-size: 1px; font-size: 2px;",
        "font-size: 1px;",
    ]


def test_group_heading_width_is_worked_out_once(monkeypatch):
    """Rendering time shouldn't grow with the square of the number of row groups."""
    n_calls = []
    for n_groups in (3, 30):
        calls = []
        count_columns = Boxhead._get_effective_number_of_columns

        def spy(self, *args, calls=calls, count_columns=count_columns, **kwargs):
            calls.append(1)
            return count_columns(self, *args, **kwargs)

        with monkeypatch.context() as m:
            m.setattr(Boxhead, "_get_effective_number_of_columns", spy)
            df = pl.DataFrame(
                {"g": [f"g{i}" for i in range(n_groups)], "row": "r", "x": range(n_groups)}
            )
            rendered = GT(df, rowname_col="row", groupname_col="g").as_raw_html()
        # (the headings span the stub and the one data column)
        assert rendered.count('<th class="gt_group_heading" colspan="2"') == n_groups
        n_calls.append(len(calls))

    assert n_calls[0] == n_calls[1]


def test_spanned_column_labels_auto_align_false_default_center():
    df = pd.DataFrame({"a": [1], "b": [2]})
    gt = GT(df, auto_align=False).tab_spanner("Group", columns=["a", "b"])
    html_out = gt.as_raw_html()

    assert "gt_None" not in html_out

    cols_el = create_columns_component_h(gt._build_data("html"))
    spanned_row = cols_el.children[1]
    assert [th.attrs["class"] for th in spanned_row.children] == [
        "gt_col_heading gt_columns_bottom_border gt_center",
        "gt_col_heading gt_columns_bottom_border gt_center",
    ]


def test_spanned_column_labels_auto_align_false_with_cols_align():
    df = pd.DataFrame({"a": [1], "b": [2], "c": [3]})
    gt = (
        GT(df, auto_align=False)
        .cols_align("left", columns=["a"])
        .tab_spanner("Group", columns=["a", "b"])
    )
    html_out = gt.as_raw_html()

    assert "gt_None" not in html_out

    cols_el = create_columns_component_h(gt._build_data("html"))
    unspanned_row = cols_el.children[0]
    spanned_row = cols_el.children[1]
    assert unspanned_row.children[1].attrs["class"] == (
        "gt_col_heading gt_columns_bottom_border gt_center"
    )
    assert [th.attrs["class"] for th in spanned_row.children] == [
        "gt_col_heading gt_columns_bottom_border gt_left",
        "gt_col_heading gt_columns_bottom_border gt_center",
    ]
