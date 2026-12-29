import numpy as np
import polars as pl
import pandas as pd
import re
import pytest
from datetime import date

from great_tables import GT, _utils_render_html, loc, md, html, style
from great_tables._gt_data import FootnotePlacement, FootnoteInfo
from great_tables._text import Text
from great_tables._utils_render_html import (
    _apply_footnote_placement,
    _create_footnote_mark_html,
    _generate_footnote_mark,
    _get_column_index,
    _get_footnote_mark_string,
    _get_locnum_for_footnote_location,
    _get_spanner_leftmost_column_index,
    _is_numeric_content,
    _process_footnotes_for_display,
    _should_display_footnote,
)

from great_tables._locations import (
    LocTitle,
    LocSubTitle,
    LocStubhead,
    LocStubheadLabel,
    LocColumnHeader,
    LocSpannerLabels,
    LocColumnLabels,
    LocRowGroups,
    LocSummaryStub,
    LocSummary,
    LocGrandSummaryStub,
    LocGrandSummary,
    LocBody,
    LocStub,
    LocFooter,
    LocSourceNotes,
)
from tests.utils import assert_rendered_body


def assert_complete_html_without_style(snapshot, gt):
    html = gt.as_raw_html()
    html_without_style = re.sub(r"<style>.*?</style>", "", html, flags=re.DOTALL)

    assert snapshot == html_without_style


def _create_test_data():
    return pl.DataFrame(
        {
            "group": ["A", "A", "A", "B", "B", "B"],
            "row_id": ["r1", "r2", "r3", "r4", "r5", "r6"],
            "col1": [10, 20, 30, 40, 50, 60],
            "col2": [100, 200, 300, 400, 500, 600],
            "col3": [1000, 2000, 3000, 4000, 5000, 6000],
        }
    )


def _create_base_gt():
    df = _create_test_data()
    return (
        GT(df, rowname_col="row_id", groupname_col="group")
        .tab_header(title="Test Title", subtitle="Test Subtitle")
        .tab_spanner(label="Spanner", columns=["col1", "col2"])
    )


def test_tab_footnote_basic():
    gt_table = _create_base_gt().tab_footnote(
        footnote="Test footnote", locations=loc.body(columns="col1", rows=[0])
    )

    html = gt_table.render("html")

    # Check that footnote appears in footer
    assert "Test footnote" in html
    # Check that footnote mark appears in cell (left placement for numbers with auto)
    assert re.search(r"<span[^>]*>1</span> 10", html)


def test_tab_footnote_numeric_marks():
    gt_table = (
        _create_base_gt()
        .tab_footnote(footnote="First note", locations=loc.body(columns="col1", rows=[0]))
        .tab_footnote(footnote="Second note", locations=loc.body(columns="col2", rows=[1]))
        .tab_footnote(footnote="Third note", locations=loc.body(columns="col3", rows=[2]))
    )

    html = gt_table.render("html")

    # Check that marks appear in the correct order (left placement for numbers with auto)
    assert re.search(r"<span[^>]*>1</span> 10", html)  # First cell
    assert re.search(r"<span[^>]*>2</span> 200", html)  # Second cell
    assert re.search(r"<span[^>]*>3</span> 3000", html)  # Third cell


def test_tab_footnote_mark_coalescing():
    gt_table = (
        _create_base_gt()
        .tab_footnote(footnote="First note", locations=loc.body(columns="col1", rows=[0]))
        .tab_footnote(footnote="Second note", locations=loc.body(columns="col1", rows=[0]))
        .tab_footnote(footnote="Third note", locations=loc.body(columns="col2", rows=[1]))
    )

    html = gt_table.render("html")

    # First cell should have coalesced marks "1,2" (left placement for numbers with auto)
    assert re.search(r"<span[^>]*>1,2</span> 10", html)
    # Second cell should have single mark "3" (left placement for numbers with auto)
    assert re.search(r"<span[^>]*>3</span> 200", html)


def test_tab_footnote_ordering():
    gt_table = (
        _create_base_gt()
        .tab_footnote(footnote="Body note", locations=loc.body(columns="col1", rows=[0]))
        .tab_footnote(footnote="Header note", locations=loc.column_labels(columns="col1"))
        .tab_footnote(footnote="Later body note", locations=loc.body(columns="col2", rows=[1]))
    )

    html = gt_table.render("html")

    # Header should get mark 1 (comes before body); text gets right placement
    assert re.search(r">col1<span[^>]*>1</span>", html)
    # First body cell should get mark 2; numbers get left placement with auto
    assert re.search(r"<span[^>]*>2</span> 10", html)
    # Later body cell should get mark 3; numbers get left placement with auto
    assert re.search(r"<span[^>]*>3</span> 200", html)


def test_tab_footnote_all_locations():
    gt_table = (
        _create_base_gt()
        .tab_footnote(footnote="Title note", locations=loc.title())
        .tab_footnote(footnote="Subtitle note", locations=loc.subtitle())
        .tab_footnote(footnote="Spanner note", locations=loc.spanner_labels(ids=["Spanner"]))
        .tab_footnote(footnote="Column note", locations=loc.column_labels(columns="col1"))
        .tab_footnote(footnote="Body note", locations=loc.body(columns="col1", rows=[0]))
        .tab_footnote(footnote="Stub note", locations=loc.stub(rows=[0]))
        .tab_footnote(footnote="Row group note", locations=loc.row_groups(rows=[0]))
    )

    html = gt_table.render("html")

    # All footnotes should appear in footer
    for note in [
        "Title note",
        "Subtitle note",
        "Spanner note",
        "Column note",
        "Body note",
        "Stub note",
        "Row group note",
    ]:
        assert note in html

    # Check that the footnote marks in the title and subtitle appear
    assert re.search(r"Test Title<span[^>]*>1</span>", html)  # Title
    assert re.search(r"Test Subtitle<span[^>]*>2</span>", html)  # Subtitle


def test_tab_footnote_symbol_marks_standard():
    gt_table = (
        _create_base_gt()
        .tab_footnote(footnote="First note", locations=loc.body(columns="col1", rows=[0]))
        .tab_footnote(footnote="Second note", locations=loc.body(columns="col2", rows=[1]))
        .tab_footnote(footnote="Third note", locations=loc.body(columns="col3", rows=[2]))
        .tab_footnote(footnote="Fourth note", locations=loc.body(columns="col1", rows=[1]))
        .opt_footnote_marks("standard")
    )

    html = gt_table.render("html")

    # Check standard symbols appear in visual reading order (left placement for numbers with auto)
    assert re.search(r"<span[^>]*>\*</span> 10", html)
    assert re.search(r"<span[^>]*>†</span> 20", html)
    assert re.search(r"<span[^>]*>‡</span> 200", html)
    assert re.search(r"<span[^>]*>§</span> 3000", html)


def test_tab_footnote_symbol_marks_extended():
    gt_table = (
        _create_base_gt()
        .tab_footnote(footnote="Note 1", locations=loc.body(columns="col1", rows=[0]))
        .tab_footnote(footnote="Note 2", locations=loc.body(columns="col2", rows=[0]))
        .tab_footnote(footnote="Note 3", locations=loc.body(columns="col3", rows=[0]))
        .tab_footnote(footnote="Note 4", locations=loc.body(columns="col1", rows=[1]))
        .tab_footnote(footnote="Note 5", locations=loc.body(columns="col2", rows=[1]))
        .tab_footnote(footnote="Note 6", locations=loc.body(columns="col3", rows=[1]))
        .opt_footnote_marks("extended")
    )

    html = gt_table.render("html")

    # Check extended symbols appear in reading order (left-to-right, top-to-bottom)
    # Numbers get left placement with auto
    symbols = ["*", "†", "‡", "§", "‖", "¶"]
    values = [10, 100, 1000, 20, 200, 2000]

    for symbol, value in zip(symbols, values):
        escaped_symbol = re.escape(symbol)
        assert re.search(f"<span[^>]*>{escaped_symbol}</span> {value}", html)


def test_tab_footnote_symbol_marks_letters():
    gt_table = (
        _create_base_gt()
        .tab_footnote(footnote="Note A", locations=loc.body(columns="col1", rows=[0]))
        .tab_footnote(footnote="Note B", locations=loc.body(columns="col2", rows=[0]))
        .tab_footnote(footnote="Note C", locations=loc.body(columns="col3", rows=[0]))
        .opt_footnote_marks("letters")
    )

    html = gt_table.render("html")

    # Check that the letter marks appear (left placement for numbers with auto)
    assert re.search(r"<span[^>]*>a</span> 10", html)
    assert re.search(r"<span[^>]*>b</span> 100", html)
    assert re.search(r"<span[^>]*>c</span> 1000", html)


def test_tab_footnote_symbol_marks_uppercase_letters():
    gt_table = (
        _create_base_gt()
        .tab_footnote(footnote="Note A", locations=loc.body(columns="col1", rows=[0]))
        .tab_footnote(footnote="Note B", locations=loc.body(columns="col2", rows=[0]))
        .tab_footnote(footnote="Note C", locations=loc.body(columns="col3", rows=[0]))
        .opt_footnote_marks("LETTERS")
    )

    html = gt_table.render("html")

    # Check that the uppercase letter marks appear (left placement for numbers with auto)
    assert re.search(r"<span[^>]*>A</span> 10", html)
    assert re.search(r"<span[^>]*>B</span> 100", html)
    assert re.search(r"<span[^>]*>C</span> 1000", html)


def test_tab_footnote_custom_symbol_marks():
    custom_marks = ["❶", "❷", "❸", "❹"]  # using circled numbers
    gt_table = (
        _create_base_gt()
        .tab_footnote(footnote="Note 3", locations=loc.body(columns="col3", rows=[0]))
        .tab_footnote(footnote="Note 2", locations=loc.body(columns="col2", rows=[0]))
        .tab_footnote(footnote="Note 1", locations=loc.body(columns="col1", rows=[0]))
        .opt_footnote_marks(custom_marks)
    )

    html = gt_table.render("html")

    # Check that the custom marks appear (in the right order, left placement for numbers with auto)
    assert re.search(r"<span[^>]*>❶</span> 10", html)
    assert re.search(r"<span[^>]*>❷</span> 100", html)
    assert re.search(r"<span[^>]*>❸</span> 1000", html)


def test_tab_footnote_symbol_cycling():
    gt_table = (
        _create_base_gt()
        .tab_footnote(footnote="Note 1", locations=loc.body(columns="col1", rows=[0]))
        .tab_footnote(footnote="Note 2", locations=loc.body(columns="col2", rows=[0]))
        .tab_footnote(footnote="Note 3", locations=loc.body(columns="col3", rows=[0]))
        .tab_footnote(
            footnote="Note 4", locations=loc.body(columns="col1", rows=[1])
        )  # Should cycle to **
        .tab_footnote(
            footnote="Note 5", locations=loc.body(columns="col2", rows=[1])
        )  # Should cycle to ††
        .opt_footnote_marks("standard")
    )

    html = gt_table.render("html")

    # Check the cycling behavior (left placement for numbers with auto)
    assert re.search(r"<span[^>]*>\*</span> 10", html)
    assert re.search(r"<span[^>]*>†</span> 100", html)
    assert re.search(r"<span[^>]*>‡</span> 1000", html)
    assert re.search(r"<span[^>]*>§</span> 20", html)
    assert re.search(r"<span[^>]*>\*\*</span> 200", html)


def test_tab_footnote_symbol_coalescing():
    gt_table = (
        _create_base_gt()
        .tab_footnote(footnote="First note", locations=loc.body(columns="col1", rows=[0]))
        .tab_footnote(footnote="Second note", locations=loc.body(columns="col1", rows=[0]))
        .tab_footnote(footnote="Third note", locations=loc.body(columns="col2", rows=[0]))
        .opt_footnote_marks("standard")
    )

    html = gt_table.render("html")

    # The first cell should have a coalesced symbol marks (left placement for numbers with auto)
    assert re.search(r"<span[^>]*>\*,†</span> 10", html)

    # The second cell should have a single symbol mark (left placement for numbers with auto)
    assert re.search(r"<span[^>]*>‡</span> 100", html)


def test_tab_footnote_multiple_rows():
    gt_table = _create_base_gt().tab_footnote(
        footnote="Multiple rows note", locations=loc.body(columns="col1", rows=[0, 1, 2])
    )

    html = gt_table.render("html")

    # All three cells should have the same footnote mark (left placement for numbers with auto)
    assert re.search(r"<span[^>]*>1</span> 10", html)
    assert re.search(r"<span[^>]*>1</span> 20", html)
    assert re.search(r"<span[^>]*>1</span> 30", html)


def test_tab_footnote_multiple_columns():
    gt_table = _create_base_gt().tab_footnote(
        footnote="Multiple columns note", locations=loc.body(columns=["col1", "col2"], rows=[0])
    )

    html = gt_table.render("html")

    # Both cells in the first row should have the same footnote mark (left placement for numbers with auto)
    assert re.search(r"<span[^>]*>1</span> 10", html)
    assert re.search(r"<span[^>]*>1</span> 100", html)


def test_tab_footnote_footer_rendering():
    gt_table = (
        _create_base_gt()
        .tab_footnote(footnote="First footnote text", locations=loc.body(columns="col1", rows=[0]))
        .tab_footnote(footnote="Second footnote text", locations=loc.body(columns="col2", rows=[1]))
        .opt_footnote_marks("standard")
    )

    html = gt_table.render("html")

    # Check footnotes appear in footer with correct marks
    footer_match = re.search(r"<tfoot[^>]*>.*?</tfoot>", html, re.DOTALL)
    assert footer_match is not None

    footer_html = footer_match.group(0)
    assert re.search(r"<span[^>]*>\*</span>\s*First footnote text", footer_html)
    assert re.search(r"<span[^>]*>†</span>\s*Second footnote text", footer_html)


def test_tab_footnote_spanner_id_differs_from_label():
    # Test that a footnote targeting a spanner by its `id` should render a mark on the spanner
    # header cell, even when the `id` differs from the displayed `label`.
    df = pl.DataFrame({"a": [1], "b": [2]})
    gt_table = (
        GT(df)
        .tab_spanner(label="Displayed Group", id="internal_id", columns=["a", "b"])
        .tab_footnote(footnote="Spanner note", locations=loc.spanner_labels(ids=["internal_id"]))
    )

    html = gt_table.render("html")

    # The footnote mark should appear directly after the displayed spanner label
    assert re.search(r"Displayed Group<span[^>]*gt_footnote_marks", html)
    # And the footnote text should appear in the footer
    assert "Spanner note" in html


def test_tab_footnote_multilevel_spanner_id_differs_from_label():
    df = pl.DataFrame({"a": [1], "b": [2]})
    gt_table = (
        GT(df)
        .tab_spanner(label="Inner", id="inner_id", columns=["a", "b"])
        .tab_spanner(label="Outer", id="outer_id", columns=["a", "b"])
        .tab_footnote(footnote="Outer note", locations=loc.spanner_labels(ids=["outer_id"]))
    )

    html = gt_table.render("html")

    assert re.search(r"Outer<span[^>]*gt_footnote_marks", html)
    assert "Outer note" in html


@pytest.mark.parametrize(
    "ids, marks, expected",
    [
        (["Left", "Right"], "letters", ["a", "b"]),
        (["left_id", "right_id"], "numbers", ["1", "2"]),
        (["left_id", "right_id"], "letters", ["a", "b"]),
    ],
)
def test_tab_footnote_spanner_marks_follow_column_order(ids, marks, expected):
    # Footnotes are added right to left, but marks and the footer should still follow the
    # visual reading order (left spanner first), including when the spanner `id` differs
    # from its `label`
    df = pl.DataFrame({"a": [1], "b": [2], "c": [3], "d": [4]})
    gt_table = (
        GT(df)
        .tab_spanner(label="Left", id=ids[0], columns=["a", "b"])
        .tab_spanner(label="Right", id=ids[1], columns=["c", "d"])
        .tab_footnote(footnote="Right note", locations=loc.spanner_labels(ids=[ids[1]]))
        .tab_footnote(footnote="Left note", locations=loc.spanner_labels(ids=[ids[0]]))
        .opt_footnote_marks(marks)
    )

    html = gt_table.as_raw_html()

    left_mark = re.search(r"Left<span[^>]*gt_footnote_marks[^>]*>([^<]*)<", html)
    right_mark = re.search(r"Right<span[^>]*gt_footnote_marks[^>]*>([^<]*)<", html)
    assert left_mark is not None and right_mark is not None
    assert [left_mark.group(1), right_mark.group(1)] == expected

    footer = [" ".join(re.sub(r"<[^>]+>", "", cell).split()) for cell in _footnote_cells(html)]
    assert footer == [f"{expected[0]} Left note", f"{expected[1]} Right note"]


@pytest.mark.parametrize("ids", [["low", "top"], ["top", "low"]])
def test_tab_footnote_spanner_marks_go_from_the_top_level_down(ids):
    # The top spanner row is read before the one under it, even where the lower spanner starts
    # further left, so the order of the `tab_footnote()` calls doesn't matter
    df = pl.DataFrame({"a": [1], "b": [2], "c": [3]})
    gt_table = (
        GT(df)
        .tab_spanner(label="low", columns=["a", "b"])
        .tab_spanner(label="top", columns=["b", "c"], level=1)
    )
    for id in ids:
        gt_table = gt_table.tab_footnote(footnote=f"{id} note", locations=loc.spanner_labels([id]))

    assert _footer_notes(gt_table.as_raw_html()) == [("1", "top note"), ("2", "low note")]


def test_get_spanner_leftmost_column_index_uses_spanner_id():
    df = pl.DataFrame({"a": [1], "b": [2], "c": [3]})
    gt_table = GT(df).tab_spanner(label="Shown Label", id="spanner_id", columns=["b", "c"])
    data = gt_table._build_data("test")

    assert _get_spanner_leftmost_column_index(data, "spanner_id") == 1


def test_tab_footnote_with_text_object():
    # Test a footnote with the Text object
    gt_table = _create_base_gt().tab_footnote(
        footnote=Text("Bold text"), locations=loc.body(columns="col1", rows=[0])
    )

    html = gt_table.render("html")

    # Check that the footnote mark appears (left placement for numbers with auto)
    assert re.search(r"<span[^>]*>1</span> 10", html)

    # Check that the text object content should appear in the footer
    assert "Bold text" in html


def test_tab_footnote_hidden_columns():
    df = pl.DataFrame(
        {
            "col1": [10],
            "col2": [100],  # Will be hidden
            "col3": [1000],
            "col4": [10000],  # Will be hidden
        }
    )

    gt_table = (
        GT(df)
        .tab_footnote(footnote="Note A", locations=loc.column_labels(columns="col1"))
        .tab_footnote(footnote="Note A", locations=loc.column_labels(columns="col2"))
        .tab_footnote(footnote="Note A", locations=loc.column_labels(columns="col3"))
        .tab_footnote(footnote="Note B", locations=loc.column_labels(columns="col2"))
        .tab_footnote(footnote="Note B", locations=loc.column_labels(columns="col4"))
        .tab_footnote(footnote="Note C", locations=loc.column_labels(columns="col1"))
        .cols_hide(columns=["col2", "col4"])
    )

    html = gt_table.render("html")

    # Extract footnote marks from visible column headers
    col1_match = re.search(r'id="col1"[^>]*>([^<]*(?:<[^>]*>[^<]*)*)</th>', html)
    col3_match = re.search(r'id="col3"[^>]*>([^<]*(?:<[^>]*>[^<]*)*)</th>', html)

    assert col1_match is not None
    assert col3_match is not None

    col1_marks_match = re.search(
        r'<span class="gt_footnote_marks"[^>]*>([^<]*)</span>', col1_match.group(1)
    )
    col3_marks_match = re.search(
        r'<span class="gt_footnote_marks"[^>]*>([^<]*)</span>', col3_match.group(1)
    )

    # col1 should have marks 1,2 (Note A and Note C)
    assert col1_marks_match is not None
    assert col1_marks_match.group(1) == "1,2"

    # col3 should have mark 1 only (Note A)
    assert col3_marks_match is not None
    assert col3_marks_match.group(1) == "1"

    # Extract footer footnotes
    footer_matches = re.findall(
        r'<span class="gt_footnote_marks"[^>]*>([^<]*)</span>\s*([^<]+?)(?=</td>)', html
    )

    # Should only show 2 footnotes in footer (Note A and Note C)
    # Note B should not appear because it only targets hidden columns
    assert len(footer_matches) == 2

    # Check footnote text and marks
    footnote_dict = {mark.rstrip("."): text.strip() for mark, text in footer_matches}
    assert footnote_dict["1"] == "Note A"  # Appears on visible columns
    assert footnote_dict["2"] == "Note C"  # Appears on visible column
    assert "Note B" not in html  # Should not appear anywhere since only targets hidden columns


def test_tab_footnote_mixed_locations_hidden():
    df = pl.DataFrame({"visible_col": [10], "hidden_col": [100]})

    gt_table = (
        GT(df)
        .tab_footnote(
            footnote="Mixed location note",
            locations=[
                loc.column_labels(columns="visible_col"),
                loc.column_labels(columns="hidden_col"),
            ],
        )
        .cols_hide(columns="hidden_col")
    )

    html = gt_table.render("html")

    # Footnote should appear because it targets at least one visible location
    assert "Mixed location note" in html

    # Mark should appear on visible column
    visible_match = re.search(r'id="visible_col"[^>]*>([^<]*(?:<[^>]*>[^<]*)*)</th>', html)
    assert visible_match is not None

    marks_match = re.search(
        r'<span class="gt_footnote_marks"[^>]*>([^<]*)</span>', visible_match.group(1)
    )
    assert marks_match is not None
    assert marks_match.group(1) == "1"


def _column_heading_mark(html: str, column: str) -> str | None:
    match = re.search(rf'<th[^>]*id="{re.escape(column)}"[^>]*>(.*?)</th>', html)
    if match is None:
        return None
    mark = re.search(r'<span class="gt_footnote_marks"[^>]*>([^<]*)</span>', match.group(1))
    return mark.group(1) if mark else None


def _footer_notes(html: str) -> list[tuple[str, str]]:
    tfoot = re.search(r"<tfoot>.*</tfoot>", html, re.DOTALL)
    if tfoot is None:
        return []
    return [
        (mark, text.strip())
        for mark, text in re.findall(
            r'<span class="gt_footnote_marks"[^>]*>([^<]*)</span>\s*([^<]+?)(?=</td>)',
            tfoot.group(0),
        )
    ]


@pytest.mark.parametrize("remove_header", [False, True])
def test_footnote_on_missing_title_does_not_consume_mark(remove_header):
    """A title footnote is left out when the table has no title, or the header was removed."""
    df = pl.DataFrame({"a": [1], "b": [2]})

    gt_table = GT(df)
    if remove_header:
        gt_table = gt_table.tab_header(title="Title")

    gt_table = gt_table.tab_footnote("Note on the title.", locations=loc.title()).tab_footnote(
        "Note on column a.", locations=loc.column_labels(columns="a")
    )

    if remove_header:
        gt_table = gt_table.rm_header()

    html = gt_table.as_raw_html()

    assert _column_heading_mark(html, "a") == "1"
    assert _footer_notes(html) == [("1", "Note on column a.")]
    assert "Note on the title." not in html


def test_footnote_on_missing_subtitle_does_not_consume_mark():
    """A subtitle footnote is left out when the header has a title and no subtitle."""
    df = pl.DataFrame({"a": [1], "b": [2]})

    gt_table = (
        GT(df)
        .tab_header(title="Title")
        .tab_footnote("Note on the subtitle.", locations=loc.subtitle())
        .tab_footnote("Note on column a.", locations=loc.column_labels(columns="a"))
    )

    html = gt_table.as_raw_html()

    assert "Title" in html
    assert _column_heading_mark(html, "a") == "1"
    assert _footer_notes(html) == [("1", "Note on column a.")]
    assert "Note on the subtitle." not in html


@pytest.mark.parametrize("how", ["hide", "remove"])
def test_footnote_on_missing_spanner_does_not_consume_mark(how):
    """A spanner footnote is left out when the spanner is removed or its columns are all hidden."""
    df = pl.DataFrame({"a": [1], "b": [2]})

    gt_table = (
        GT(df)
        .tab_spanner("Spanner", columns="b")
        .tab_footnote("Note on the spanner.", locations=loc.spanner_labels(ids=["Spanner"]))
        .tab_footnote("Note on column a.", locations=loc.column_labels(columns="a"))
    )
    if how == "hide":
        gt_table = gt_table.cols_hide(columns="b")
    else:
        gt_table = gt_table.rm_spanners()

    html = gt_table.as_raw_html()

    assert _column_heading_mark(html, "a") == "1"
    assert _footer_notes(html) == [("1", "Note on column a.")]
    assert "Note on the spanner." not in html


def test_footnote_on_partially_hidden_spanner_is_kept():
    """Hiding one column under a spanner leaves the spanner, so its footnote still shows."""
    df = pl.DataFrame({"a": [1], "b": [2]})

    gt_table = (
        GT(df)
        .tab_spanner("Spanner", columns=["a", "b"])
        .tab_footnote("Note on the spanner.", locations=loc.spanner_labels(ids=["Spanner"]))
        .tab_footnote("Note on column a.", locations=loc.column_labels(columns="a"))
        .cols_hide(columns="b")
    )

    html = gt_table.as_raw_html()

    assert "Spanner" in html
    assert _footer_notes(html) == [
        ("1", "Note on the spanner."),
        ("2", "Note on column a."),
    ]


def test_tab_footnote_stub_body_ordering_snapshot(snapshot):
    df = pl.DataFrame(
        {
            "name": ["A", "B"],
            "value": ["Y", "Z"],
        }
    )

    gt_table = (
        GT(df, rowname_col="name", id="test_stub_body_footnotes")
        .tab_footnote(
            footnote="Body note.",
            locations=loc.body(columns="value", rows=[1]),
        )
        .tab_footnote(
            footnote="Stub note.",
            locations=loc.stub(rows=[0]),
        )
    )

    # Use assert_rendered_body to create a smaller, focused snapshot
    assert_rendered_body(snapshot, gt_table)


def test_tab_footnote_complete_ordering_snapshot(snapshot):
    df = pl.DataFrame(
        {
            "name": ["Row1"],
            "col1": [10],
            "col2": [20],
        }
    )

    gt_table = (
        GT(df, rowname_col="name", id="test_complete_footnote_ordering")
        .tab_header(title="Title", subtitle="Subtitle")
        .tab_stubhead(label="Stubhead")
        .tab_spanner(label="Spanner A", columns=["col1"])
        .tab_spanner(label="Spanner B", columns=["col2"])
        .tab_footnote(footnote="Subtitle note", locations=loc.subtitle())
        .tab_footnote(footnote="Spanner B note", locations=loc.spanner_labels(ids=["Spanner B"]))
        .tab_footnote(footnote="Spanner A note", locations=loc.spanner_labels(ids=["Spanner A"]))
        .tab_footnote(footnote="Title note", locations=loc.title())
        .tab_footnote(footnote="Col2 note", locations=loc.column_labels(columns="col2"))
        .tab_footnote(footnote="Col1 note", locations=loc.column_labels(columns="col1"))
        .tab_footnote(footnote="Body note", locations=loc.body(columns="col1", rows=[0]))
        .tab_footnote(footnote="Stub note", locations=loc.stub(rows=[0]))
        .tab_footnote(footnote="Stubhead note", locations=loc.stubhead())
    )

    # Use `assert_complete_html_without_style()` to capture all footnote marks in the table (and
    # the footnotes in the footer section)
    assert_complete_html_without_style(snapshot, gt_table)


def test_tab_footnote_md_with_unit_notation():
    df = pl.DataFrame({"area": [100, 200], "value": [10, 20]})

    gt_table = GT(df).tab_footnote(
        footnote=md("**Area** is measured in {{km^2}}."),
        locations=loc.body(columns="area", rows=[0]),
    )

    html_output = gt_table.render("html")

    assert (
        '<strong>Area</strong> is measured in km<span style="white-space:nowrap;"><sup style="line-height:0;">2</sup></span>'
        in html_output
    )


def test_tab_footnote_html_with_unit_notation():
    # Test that html() footnotes also support unit notation like {{km^2}}
    df = pl.DataFrame({"area": [100, 200], "value": [10, 20]})

    gt_table = GT(df).tab_footnote(
        footnote=html("<strong>Area</strong> is measured in {{km^2}}."),
        locations=loc.body(columns="area", rows=[0]),
    )

    html_output = gt_table.render("html")

    assert (
        '<strong>Area</strong> is measured in km<span style="white-space:nowrap;"><sup style="line-height:0;">2</sup></span>'
        in html_output
    )


def test_footer_structure_combined():
    df = pl.DataFrame({"area": [100, 200], "value": [10, 20]})

    gt_table = (
        GT(df)
        .tab_source_note("Source: Test data.")
        .tab_footnote(
            footnote="Area footnote.",
            locations=loc.body(columns="area", rows=[0]),
        )
        .tab_footnote(
            footnote="Value footnote.",
            locations=loc.body(columns="value", rows=[1]),
        )
    )

    html_output = gt_table.render("html")

    # Check that there is only a single <tfoot> container
    assert html_output.count("<tfoot") == 1
    assert html_output.count("</tfoot>") == 1

    # Check that both source notes and footnotes are present
    assert "gt_sourcenote" in html_output
    assert html_output.count("gt_footnote") >= 2

    # Check proper class structure (should use the `gt_footnotes` class)
    assert 'class="gt_footnotes"' in html_output

    # Check that footnote marks are present
    assert "gt_footnote_marks" in html_output


def test_tab_footnote_complex_spanner_ordering():
    df = pl.DataFrame(
        {
            "region": ["North", "South", "East", "West"],
            "q1_sales": [100, 110, 95, 105],
            "q1_profit": [20, 25, 18, 22],
            "q2_sales": [120, 130, 115, 125],
            "q2_profit": [25, 30, 22, 28],
            "q3_sales": [140, 150, 135, 145],
            "q3_profit": [30, 35, 27, 32],
        }
    )

    gt_table = (
        GT(df, rowname_col="region")
        .tab_header(title="Quarterly Performance", subtitle="By Region")
        .tab_stubhead(label="Region")
        .tab_spanner(label="Q1 Performance", columns=["q1_sales", "q1_profit"])
        .tab_spanner(label="Q2 Performance", columns=["q2_sales", "q2_profit"])
        .tab_spanner(label="Q3 Performance", columns=["q3_sales", "q3_profit"])
        .tab_spanner(label="Sales Data", columns=["q1_sales", "q2_sales", "q3_sales"])
        .tab_spanner(label="Profit Data", columns=["q1_profit", "q2_profit", "q3_profit"])
        .cols_label(
            q1_sales="Sales",
            q1_profit="Profit",
            q2_sales="Sales",
            q2_profit="Profit",
            q3_sales="Sales",
            q3_profit="Profit",
        )
        .tab_footnote(footnote="Title footnote", locations=loc.title())
        .tab_footnote(footnote="Subtitle footnote", locations=loc.subtitle())
        .tab_footnote(footnote="Stubhead footnote", locations=loc.stubhead())
        .tab_footnote(
            footnote="Sales Data spanner footnote", locations=loc.spanner_labels(ids=["Sales Data"])
        )
        .tab_footnote(
            footnote="Profit Data spanner footnote",
            locations=loc.spanner_labels(ids=["Profit Data"]),
        )
        .tab_footnote(
            footnote="Q1 Performance spanner footnote",
            locations=loc.spanner_labels(ids=["Q1 Performance"]),
        )
        .tab_footnote(
            footnote="Q2 Performance spanner footnote",
            locations=loc.spanner_labels(ids=["Q2 Performance"]),
        )
        .tab_footnote(
            footnote="Q3 Performance spanner footnote",
            locations=loc.spanner_labels(ids=["Q3 Performance"]),
        )
        .tab_footnote(
            footnote="Q1 Sales column footnote", locations=loc.column_labels(columns="q1_sales")
        )
        .tab_footnote(
            footnote="Q1 Profit column footnote", locations=loc.column_labels(columns="q1_profit")
        )
        .tab_footnote(footnote="North region footnote", locations=loc.stub(rows=[0]))
        .tab_footnote(footnote="South region footnote", locations=loc.stub(rows=[1]))
        .tab_footnote(
            footnote="Cell footnote (North Q1 Sales)",
            locations=loc.body(columns="q1_sales", rows=[0]),
        )
        .tab_footnote(
            footnote="Cell footnote (South Q2 Profit)",
            locations=loc.body(columns="q2_profit", rows=[1]),
        )
    )

    html = gt_table.render("html")

    # Check that all footnotes appear in footer
    expected_footnotes = [
        "Title footnote",
        "Subtitle footnote",
        "Stubhead footnote",
        "Sales Data spanner footnote",
        "Profit Data spanner footnote",
        "Q1 Performance spanner footnote",
        "Q2 Performance spanner footnote",
        "Q3 Performance spanner footnote",
        "Q1 Sales column footnote",
        "Q1 Profit column footnote",
        "North region footnote",
        "South region footnote",
        "Cell footnote (North Q1 Sales)",
        "Cell footnote (South Q2 Profit)",
    ]

    for footnote in expected_footnotes:
        assert footnote in html

    #
    # Check that footnote marks appear in the expected locations
    #

    # Title should have mark 1
    assert re.search(r"Quarterly Performance<span[^>]*>1</span>", html)

    # Subtitle should have mark 2
    assert re.search(r"By Region<span[^>]*>2</span>", html)

    # Stubhead should have mark 3
    assert re.search(r"Region<span[^>]*>3</span>", html)

    # Test that spanner marks are present by looking for any spanner with footnote marks
    spanner_marks = re.findall(
        r'<span class="gt_column_spanner">[^<]*<span[^>]*class="gt_footnote_marks"[^>]*>([^<]+)</span>',
        html,
    )
    assert len(spanner_marks) > 0

    #
    # Test that marks are ordered sequentially (1, 2, 3, ...)
    #

    # Extract all footnote marks from the HTML
    mark_pattern = r'<span[^>]*class="gt_footnote_marks"[^>]*>([^<]+)</span>'
    all_marks = re.findall(mark_pattern, html)

    # Convert marks to individual numbers (handle comma-separated marks like "1,2")
    mark_numbers = []
    for mark in all_marks:
        for single_mark in mark.split(","):
            if single_mark.strip().isdigit():
                mark_numbers.append(int(single_mark.strip()))

    # Check they include sequential numbers starting from 1
    if mark_numbers:
        unique_marks = sorted(list(set(mark_numbers)))
        assert 1 in unique_marks
        assert len(unique_marks) >= 3


def test_tab_footnote_spanner_specific_functionality():
    df = pl.DataFrame({"col1": [1, 2], "col2": [3, 4], "col3": [5, 6], "col4": [7, 8]})

    gt_table = (
        GT(df)
        .tab_spanner(label="Group A", columns=["col1", "col2"])
        .tab_spanner(label="Group B", columns=["col3", "col4"])
        .tab_footnote(footnote="First spanner note", locations=loc.spanner_labels(ids=["Group A"]))
        .tab_footnote(footnote="Second spanner note", locations=loc.spanner_labels(ids=["Group A"]))
        .tab_footnote(footnote="Group B note", locations=loc.spanner_labels(ids=["Group B"]))
    )

    html = gt_table.render("html")

    # Check that all spanner footnotes appear
    assert "First spanner note" in html
    assert "Second spanner note" in html
    assert "Group B note" in html

    #
    # Check that spanner labels get footnote marks
    #

    # Group A should have marks for both footnotes
    group_a_marks = re.findall(
        r'Group A<span[^>]*class="gt_footnote_marks"[^>]*>([^<]+)</span>', html
    )
    assert len(group_a_marks) >= 1

    # Group B should have its own mark
    group_b_marks = re.findall(
        r'Group B<span[^>]*class="gt_footnote_marks"[^>]*>([^<]+)</span>', html
    )
    assert len(group_b_marks) >= 1


# ===========================================================================================
# Tests for utility functions
# ===========================================================================================


def test_is_numeric_content():
    # Test basic numbers
    assert _is_numeric_content("123") == True
    assert _is_numeric_content("123.45") == True
    assert _is_numeric_content("0") == True
    assert _is_numeric_content("0.0") == True

    # Test formatted numbers
    assert _is_numeric_content("1,234") == True
    assert _is_numeric_content("1,234.56") == True
    assert _is_numeric_content("$123") == True
    assert _is_numeric_content("$1,234.56") == True
    assert _is_numeric_content("123%") == True
    assert _is_numeric_content("(123)") == True
    assert _is_numeric_content("€1,234.56") == True
    assert _is_numeric_content("£1,234.56") == True
    assert _is_numeric_content("¥1,234") == True

    # Test numbers with various formatting
    assert _is_numeric_content("  123  ") == True
    assert _is_numeric_content("+123") == True
    assert _is_numeric_content("-123") == True
    assert _is_numeric_content("−123") == True

    # Test with HTML tags
    assert _is_numeric_content("<span>123</span>") == True
    assert _is_numeric_content("<b>$1,234.56</b>") == True
    assert _is_numeric_content('<div class="number">123.45</div>') == True

    # Test non-numeric content
    assert _is_numeric_content("Hello") == False
    assert _is_numeric_content("Text123") == False
    assert _is_numeric_content("123Text") == False
    assert _is_numeric_content("A") == False
    assert _is_numeric_content("NA") == False
    assert _is_numeric_content("NULL") == False
    assert _is_numeric_content("") == False
    assert _is_numeric_content("   ") == False

    # Test mixed content with HTML
    assert _is_numeric_content("<span>Hello</span>") == False
    assert _is_numeric_content("<b>Text Content</b>") == False

    # Test edge cases
    assert _is_numeric_content("$") == False
    assert _is_numeric_content("%") == False
    assert _is_numeric_content("()") == False
    assert _is_numeric_content(",") == False
    assert _is_numeric_content(".") == False
    assert _is_numeric_content("..") == False


@pytest.mark.parametrize(
    "text, expected",
    [
        ("&#8364;1,234.50", True),
        ("&#163;1,234.50", True),
        ("&#165;1,234", True),
        ("&#8377;1,234.50", True),
        ("&#8378;1,234.50", True),
        ("&#3647;1,234.50", True),
        ("1,234&#8363;", True),
        ("(&#8364;12.34)", True),
        ("<span>&#8364;12.34</span>", True),
        ("&minus;12.34", True),
        ("&#8722;12.34", True),
        ("12.34&nbsp;%", True),
        ("12.34&#160;%", True),
        # Tags are removed before entities are decoded, so an escaped tag is still text
        ("&lt;b&gt;123&lt;/b&gt;", False),
        ("&nbsp;", False),
        ("&#8364;", False),
        ("R&amp;D", False),
        ("Hello", False),
    ],
)
def test_is_numeric_content_html_entities(text: str, expected: bool):
    assert _is_numeric_content(text) is expected


@pytest.mark.parametrize(
    "currency, html_value, md_value, auto_side",
    [
        ("EUR", "&#8364;1,234.50", "€1,234.50", "left"),
        ("GBP", "&#163;1,234.50", "£1,234.50", "left"),
        ("JPY", "&#165;1,234", "¥1,234", "left"),
        ("INR", "&#8377;1,234.50", "₹1,234.50", "left"),
        ("USD", "$1,234.50", "$1,234.50", "left"),
        ("TRY", "&#8378;1,234.50", "₺1,234.50", "left"),
        ("THB", "&#3647;1,234.50", "฿1,234.50", "left"),
        # Letters in the currency symbol make the value text
        ("CHF", "SFr.1,234.50", "SFr.1,234.50", "right"),
    ],
)
@pytest.mark.parametrize("placement", ["auto", "left", "right"])
def test_footnote_placement_fmt_currency(
    currency: str, html_value: str, md_value: str, auto_side: str, placement: str
):
    gt = (
        GT(pl.DataFrame({"x": [1234.5]}))
        .fmt_currency("x", currency=currency)
        .tab_footnote("Note", locations=loc.body("x", rows=[0]), placement=placement)
    )
    side = auto_side if placement == "auto" else placement

    cell = re.search(r"<td[^>]*>(.*?)</td>", gt.as_raw_html())
    assert cell is not None
    html_cell = re.sub(r"<span[^>]*>1</span>", "[1]", cell.group(1))
    assert html_cell == (f"[1] {html_value}" if side == "left" else f"{html_value}[1]")

    md_cell = f"¹{md_value}" if side == "left" else f"{md_value}¹"
    assert f"| {md_cell} |" in gt.as_markdown()


def test_apply_footnote_placement():
    text = "123"
    marks_html = '<span class="gt_footnote_marks">1</span>'

    # Test left placement
    result = _apply_footnote_placement(text, marks_html, FootnotePlacement.left)
    expected = '<span class="gt_footnote_marks">1</span> 123'
    assert result == expected

    # Test right placement
    result = _apply_footnote_placement(text, marks_html, FootnotePlacement.right)
    expected = '123<span class="gt_footnote_marks">1</span>'
    assert result == expected

    # Test auto placement with numeric content
    result = _apply_footnote_placement("123", marks_html, FootnotePlacement.auto)
    expected = '<span class="gt_footnote_marks">1</span> 123'  # Should go left for numbers
    assert result == expected

    # Test auto placement with text content
    result = _apply_footnote_placement("Hello", marks_html, FootnotePlacement.auto)
    expected = 'Hello<span class="gt_footnote_marks">1</span>'  # Should go right for text
    assert result == expected

    # Test auto placement with formatted numbers
    result = _apply_footnote_placement("$1,234.56", marks_html, FootnotePlacement.auto)
    expected = (
        '<span class="gt_footnote_marks">1</span> $1,234.56'  # Should go left for formatted numbers
    )
    assert result == expected

    # Test None placement (should default to auto)
    result = _apply_footnote_placement("123", marks_html, None)
    expected = '<span class="gt_footnote_marks">1</span> 123'  # Should go left for numbers
    assert result == expected

    # Test with HTML content
    html_text = "<b>456</b>"
    result = _apply_footnote_placement(html_text, marks_html, FootnotePlacement.auto)
    expected = (
        '<span class="gt_footnote_marks">1</span> <b>456</b>'  # Should go left for numbers in HTML
    )
    assert result == expected

    html_text = "<b>Hello</b>"
    result = _apply_footnote_placement(html_text, marks_html, FootnotePlacement.auto)
    expected = (
        '<b>Hello</b><span class="gt_footnote_marks">1</span>'  # Should go right for text in HTML
    )
    assert result == expected


def test_footnote_placement_snapshot_different_types(snapshot):
    # Create test data with different value types
    df = pd.DataFrame(
        {
            "integers": [42],
            "floats": [123.45],
            "currency": ["$1,234.56"],
            "percentages": ["85.5%"],
            "text": ["Hello"],
            "mixed": ["ABC123"],
            "formatted_num": ["(1,000)"],
            "scientific": ["1.23e-4"],
        }
    )

    # Test with auto placement (default)
    gt_auto = (
        GT(df, id="test_auto_placement")
        .tab_header(title="Auto Placement Test")
        .tab_footnote("Integer footnote", locations=loc.body(columns="integers", rows=[0]))
        .tab_footnote("Float footnote", locations=loc.body(columns="floats", rows=[0]))
        .tab_footnote("Currency footnote", locations=loc.body(columns="currency", rows=[0]))
        .tab_footnote("Percentage footnote", locations=loc.body(columns="percentages", rows=[0]))
        .tab_footnote("Text footnote", locations=loc.body(columns="text", rows=[0]))
        .tab_footnote("Mixed footnote", locations=loc.body(columns="mixed", rows=[0]))
        .tab_footnote(
            "Formatted number footnote", locations=loc.body(columns="formatted_num", rows=[0])
        )
        .tab_footnote("Scientific footnote", locations=loc.body(columns="scientific", rows=[0]))
    )

    assert_complete_html_without_style(snapshot, gt_auto)


def test_footnote_placement_snapshot_left_placement(snapshot):
    df = pd.DataFrame({"integers": [42], "text": ["Hello"], "currency": ["$1,234.56"]})

    # Test with explicit left placement
    gt_left = (
        GT(df, id="test_left_placement")
        .tab_header(title="Left Placement Test")
        .tab_footnote(
            "Integer footnote", locations=loc.body(columns="integers", rows=[0]), placement="left"
        )
        .tab_footnote(
            "Text footnote", locations=loc.body(columns="text", rows=[0]), placement="left"
        )
        .tab_footnote(
            "Currency footnote", locations=loc.body(columns="currency", rows=[0]), placement="left"
        )
    )

    assert_complete_html_without_style(snapshot, gt_left)


def test_footnote_placement_snapshot_right_placement(snapshot):
    df = pd.DataFrame({"integers": [42], "text": ["Hello"], "currency": ["$1,234.56"]})

    # Test with explicit right placement
    gt_right = (
        GT(df, id="test_right_placement")
        .tab_header(title="Right Placement Test")
        .tab_footnote(
            "Integer footnote", locations=loc.body(columns="integers", rows=[0]), placement="right"
        )
        .tab_footnote(
            "Text footnote", locations=loc.body(columns="text", rows=[0]), placement="right"
        )
        .tab_footnote(
            "Currency footnote", locations=loc.body(columns="currency", rows=[0]), placement="right"
        )
    )

    assert_complete_html_without_style(snapshot, gt_right)


def test_source_notes_single_line_with_footnotes():
    df = pd.DataFrame({"values": [42, 123]})

    # Create a table with source notes in single-line mode and footnotes
    gt_table = (
        GT(df)
        .tab_header(title="Table with Source Notes and Footnotes")
        .tab_source_note("First source note")
        .tab_source_note("Second source note")
        .tab_source_note("Third source note")
        .tab_footnote("Value footnote", locations=loc.body(columns="values", rows=[0]))
        .tab_options(source_notes_multiline=False)
    )

    html = gt_table.render("html")

    # Check that source notes are in single line (joined by separator)
    # The default separator should be used to join the notes
    assert "First source note" in html
    assert "Second source note" in html
    assert "Third source note" in html

    # Check that footnotes are also present
    assert "Value footnote" in html

    # Look for source notes in a single <td> with the `gt_sourcenote` class
    source_note_pattern = r'<tr class="gt_sourcenotes"><td class="gt_sourcenote"[^>]*><span class="gt_from_md">[^<]*First source note[^<]*Second source note[^<]*Third source note[^<]*</span></td></tr>'

    assert re.search(source_note_pattern, html)


def test_source_notes_multiline_with_footnotes():
    df = pd.DataFrame({"values": [42, 123]})

    # Create a table with source notes in multiline mode and footnotes
    gt_table = (
        GT(df)
        .tab_header(title="Table with Multiline Source Notes and Footnotes")
        .tab_source_note("First source note")
        .tab_source_note("Second source note")
        .tab_source_note("Third source note")
        .tab_footnote("Value footnote", locations=loc.body(columns="values", rows=[0]))
        .tab_options(source_notes_multiline=True)
    )

    html = gt_table.render("html")

    # Check that source notes are present
    assert "First source note" in html
    assert "Second source note" in html
    assert "Third source note" in html

    # Check that footnotes are also present
    assert "Value footnote" in html

    # Look for multiple source note rows
    source_note_rows = re.findall(
        r'<tr class="gt_sourcenotes"><td class="gt_sourcenote"[^>]*>', html
    )
    assert len(source_note_rows) >= 3


@pytest.mark.parametrize("multiline", [True, False])
def test_footnotes_come_before_source_notes(multiline: bool):
    # gt puts the footnotes above the source notes in the footer
    gt_table = (
        GT(pd.DataFrame({"values": [42, 123]}))
        .tab_source_note("First source note")
        .tab_footnote("Value footnote", locations=loc.body(columns="values", rows=[0]))
        .tab_source_note("Second source note")
        .tab_options(source_notes_multiline=multiline)
    )

    footer = re.search(r"<tfoot>(.*?)</tfoot>", gt_table.render("html"), re.DOTALL)
    assert footer

    row_classes = re.findall(r'<tr class="(gt_footnotes|gt_sourcenotes)">', footer.group(1))
    n_source_note_rows = 2 if multiline else 1
    assert row_classes == ["gt_footnotes"] + ["gt_sourcenotes"] * n_source_note_rows


@pytest.mark.parametrize("multiline", [True, False])
@pytest.mark.parametrize("location", [loc.source_notes(), loc.footer()])
def test_source_note_styles_kept_in_both_modes(multiline: bool, location):
    gt_table = (
        GT(pd.DataFrame({"values": [42, 123]}))
        .tab_source_note("First source note")
        .tab_source_note("Second source note")
        .tab_style(style.text(color="red"), location)
        .tab_options(source_notes_multiline=multiline)
    )

    source_note_cells = re.findall(r'<td class="gt_sourcenote"[^>]*>', gt_table.render("html"))
    assert len(source_note_cells) == (2 if multiline else 1)
    assert all('style="color: red; ' in cell for cell in source_note_cells)


def test_footnote_and_source_note_integration():
    df = pd.DataFrame({"numbers": [100, 200], "text": ["Alpha", "Beta"]})

    # Create a comprehensive table with both footnotes and source notes
    gt_table = (
        GT(df)
        .tab_header(title="Integration Test: Footnotes and Source Notes")
        .tab_footnote("Number footnote", locations=loc.body(columns="numbers", rows=[0]))
        .tab_footnote("Text footnote", locations=loc.body(columns="text", rows=[1]))
        .tab_source_note("Data source: Example dataset")
        .tab_source_note("Analysis performed in 2025")
        .tab_options(source_notes_multiline=False)
    )

    html = gt_table.render("html")

    # Numbers should get left placement, text should get right placement
    assert re.search(r"<span[^>]*>1</span> 100", html), "Number footnote should be left-placed"
    assert re.search(r"Beta<span[^>]*>2</span>", html), "Text footnote should be right-placed"

    # Verify footnotes appear in footer
    assert "Number footnote" in html
    assert "Text footnote" in html

    # Verify source notes appear in footer in single line
    assert "Data source: Example dataset" in html
    assert "Analysis performed in 2025" in html

    # Check that both footnotes and source notes are in the footer section
    footer_match = re.search(r"<tfoot>(.*?)</tfoot>", html, re.DOTALL)
    assert footer_match

    # Footer should contain both source notes and footnotes
    footer_content = footer_match.group(1)
    assert "Data source: Example dataset" in footer_content
    assert "Number footnote" in footer_content
    assert "Text footnote" in footer_content


def test_create_footnote_mark_html_edge_cases():
    # Test that empty mark should return an empty string
    result = _create_footnote_mark_html(mark="")
    assert result == ""


def test_footnote_mark_string_edge_cases():
    # Test with empty GTData (no footnotes)
    empty_gt = GT(pl.DataFrame({"col": [1]}))
    footnote_info = FootnoteInfo(locname="body", rownum=0, colname="col", footnotes=["test"])

    # Should return mark "1" when no existing footnotes
    result = _get_footnote_mark_string(empty_gt._build_data("footnote_test"), footnote_info)
    assert result == "1"

    # Test with footnote_info having no footnotes
    footnote_info_empty = FootnoteInfo(locname="body", rownum=0, colname="col", footnotes=[])
    result = _get_footnote_mark_string(empty_gt._build_data("footnote_test"), footnote_info_empty)
    assert result == "1"


def test_get_column_index_edge_cases():
    df = pl.DataFrame({"col1": [1], "col2": [2], "col3": [3]})
    gt_table = GT(df)
    data = gt_table._build_data("test")

    # Test situation where colname is None or empty
    result = _get_column_index(data, None)
    assert result == 0

    result = _get_column_index(data, "")
    assert result == 0

    # Test situation where the column name is not found
    result = _get_column_index(data, "nonexistent_column")
    assert result == 0

    # Tests of normal cases where the column provided exists
    result = _get_column_index(data, "col1")
    assert result == 0

    result = _get_column_index(data, "col2")
    assert result == 1

    result = _get_column_index(data, "col3")
    assert result == 2


def test_get_spanner_leftmost_column_index_edge_cases():
    df = pl.DataFrame({"col1": [1], "col2": [2], "col3": [3]})
    gt_table = GT(df).tab_spanner(label="Test Spanner", columns=["col2", "col3"])
    data = gt_table._build_data("test")

    # Test case 1: `spanner_grpname` is None
    result = _get_spanner_leftmost_column_index(data, None)
    assert result == 0

    # Test case 2: `spanner_grpname` is empty string
    result = _get_spanner_leftmost_column_index(data, "")
    assert result == 0

    # Test case 3: `spanner_grpname` doesn't exist
    result = _get_spanner_leftmost_column_index(data, "Nonexistent Spanner")
    assert result == 0

    # Test normal case: existing spanner should return leftmost column index;
    # col2 is at index 1, col3 at index 2, so leftmost is 1
    result = _get_spanner_leftmost_column_index(data, "Test Spanner")
    assert result == 1


def test_tab_footnote_row_group_target_gets_mark():
    df = pl.DataFrame(
        {
            "group": ["A", "A", "B", "B"],
            "row_id": ["r1", "r2", "r3", "r4"],
            "col1": [10, 20, 30, 40],
        }
    )
    gt_table = GT(df, rowname_col="row_id", groupname_col="group").tab_footnote(
        footnote="Row group note", locations=loc.row_groups(rows=["A"])
    )

    html_str = gt_table.as_raw_html()

    # Footnote text appears in footer
    assert "Row group note" in html_str

    # Mark appears on the group heading cell
    assert re.search(
        r'<th class="gt_group_heading"[^>]*>A'
        r'<span[^>]*class="gt_footnote_marks"[^>]*>1</span></th>',
        html_str,
    )


def test_tab_footnote_row_group_multiple_groups():
    df = pl.DataFrame(
        {
            "group": ["A", "A", "B", "B"],
            "row_id": ["r1", "r2", "r3", "r4"],
            "col1": [10, 20, 30, 40],
        }
    )
    gt_table = (
        GT(df, rowname_col="row_id", groupname_col="group")
        .tab_footnote(footnote="Note for A", locations=loc.row_groups(rows=["A"]))
        .tab_footnote(footnote="Note for B", locations=loc.row_groups(rows=["B"]))
    )

    html_str = gt_table.as_raw_html()

    # Both group headings should have marks
    group_headings = re.findall(r'<th class="gt_group_heading"[^>]*>.*?</th>', html_str)
    marks_in_headings = [h for h in group_headings if "gt_footnote_marks" in h]

    assert len(marks_in_headings) == 2


@pytest.mark.parametrize(
    "groups, order, notes",
    [
        # a row group's label is shown after the rows of the groups above it
        (["A", "A", "B"], None, [("note B", loc.row_groups("B")), ("note 0", loc.body("x", [0]))]),
        # groups shown in another order than in the data
        (["A", "A", "B"], ["B", "A"], [("note 0", loc.body("x", [0])), ("note 2", loc.stub([2]))]),
        # a group's rows that aren't together in the data
        (["B", "A", "B"], None, [("note 1", loc.body("x", [1])), ("note 2", loc.body("x", [2]))]),
    ],
)
def test_tab_footnote_marks_follow_the_rows_as_shown(groups, order, notes):
    df = pl.DataFrame({"group": groups, "row": ["r0", "r1", "r2"], "x": [10, 20, 30]})
    gt = GT(df, rowname_col="row", groupname_col="group")
    if order is not None:
        gt = gt.row_group_order(order)
    for text, location in notes:
        gt = gt.tab_footnote(text, locations=location)

    # The second note's target is shown first, so it gets the first mark
    assert _footer_notes(gt.as_raw_html()) == [("1", notes[1][0]), ("2", notes[0][0])]


def test_tab_footnote_summary_marks_follow_the_groups_as_shown():
    df = pl.DataFrame({"group": ["A", "A", "B"], "row": ["r0", "r1", "r2"], "x": [1, 2, 3]})

    def notes(side: str, *targets: str) -> list[tuple[str, str]]:
        gt = GT(df, rowname_col="row", groupname_col="group").summary_rows(
            fns={"Sum": pl.col("x").sum()}, side=side
        )
        for target in targets:
            group, part = target.split()
            location = (
                loc.row_groups(group) if part == "label" else loc.summary(columns="x", groups=group)
            )
            gt = gt.tab_footnote(target, locations=location)
        return _footer_notes(gt.as_raw_html())

    # Group A's summary rows are shown before group B's, and a group's label is above its own
    assert notes("bottom", "B sum", "A sum") == [("1", "A sum"), ("2", "B sum")]
    assert notes("top", "B sum", "B label", "A sum") == [
        ("1", "A sum"),
        ("2", "B label"),
        ("3", "B sum"),
    ]


def _marks_in_reading_order(html: str) -> tuple[list[str], list[str]]:
    """The table's marks (each once, in the order they're first read), and the footer's marks."""
    table, _, footer = html.partition("<tfoot")
    mark_pattern = r'<span class="gt_footnote_marks"[^>]*>([^<]*)</span>'
    read: list[str] = []
    for marks in re.findall(mark_pattern, table):
        read.extend(mark for mark in marks.split(",") if mark not in read)
    return read, re.findall(mark_pattern, footer)


def _reading_order_table(data: str, order, summary: str, grand: str, as_column: bool) -> GT:
    """A grouped table with a note on every kind of target in it, added out of reading order."""
    groups = ["A", "A", "B", "B", "C"] if data == "together" else ["B", "A", "B", "A", "C"]
    df = pl.DataFrame(
        {
            "g": groups,
            "r": ["r0", "r1", "r2", "r3", "r4"],
            "x": [1, 2, 3, 4, 5],
            "y": [5, 4, 3, 2, 1],
        }
    )

    gt = (
        GT(df, rowname_col="r", groupname_col="g", id="reading_order")
        .tab_header(title="Title")
        .tab_spanner("Values", columns=["x", "y"])
        .tab_options(row_group_as_column=as_column)
    )
    if order is not None:
        gt = gt.row_group_order(order)
    for side in ["top", "bottom"]:
        if summary in (side, "both"):
            gt = gt.summary_rows(fns={f"Sum ({side})": pl.col("x", "y").sum()}, side=side)
        if grand in (side, "both"):
            gt = gt.grand_summary_rows(fns={f"Total ({side})": pl.col("x", "y").sum()}, side=side)

    notes = [
        ("title", loc.title()),
        ("spanner", loc.spanner_labels("Values")),
        ("label y", loc.column_labels("y")),
        ("label x", loc.column_labels("x")),
        ("group A", loc.row_groups("A")),
        ("group B", loc.row_groups("B")),
        ("group C", loc.row_groups("C")),
        ("row 0 y", loc.body("y", [0])),
        ("row 0 x", loc.body("x", [0])),
        ("row 2 stub", loc.stub([2])),
        ("row 3 x", loc.body("x", [3])),
        ("row 4 y", loc.body("y", [4])),
    ]
    if summary is not None:
        notes += [
            ("A first sum x", loc.summary(groups="A", columns="x", rows=[0])),
            ("A last sum y", loc.summary(groups="A", columns="y", rows=[-1])),
            ("B first sum stub", loc.summary_stub(groups="B", rows=[0])),
            ("C last sum x", loc.summary(groups="C", columns="x", rows=[-1])),
        ]
    if grand is not None:
        notes += [
            ("first total y", loc.grand_summary(columns="y", rows=[0])),
            ("last total stub", loc.grand_summary_stub(rows=[-1])),
        ]

    for text, location in reversed(notes):
        gt = gt.tab_footnote(text, locations=location)

    return gt


@pytest.mark.parametrize("as_column", [False, True], ids=["group_rows", "group_column"])
@pytest.mark.parametrize("grand", [None, "top", "bottom", "both"], ids=lambda x: f"grand_{x}")
@pytest.mark.parametrize("summary", [None, "top", "bottom", "both"], ids=lambda x: f"summary_{x}")
@pytest.mark.parametrize("order", [None, ["C", "B", "A"]], ids=["data_order", "reordered"])
@pytest.mark.parametrize("data", ["together", "apart"])
def test_tab_footnote_marks_are_in_reading_order(data, order, summary, grand, as_column):
    """Read from the top of the table down (and left to right), the marks go 1, 2, 3, ..., and the
    footer lists the notes in that order, wherever the groups and summary rows are shown."""
    gt = _reading_order_table(data, order, summary, grand, as_column)

    read, footer = _marks_in_reading_order(gt.as_raw_html())

    expected = [str(i) for i in range(1, len(gt._footnotes) + 1)]
    assert read == expected
    assert footer == expected


def test_tab_footnote_marks_follow_summary_rows_as_shown():
    df = pl.DataFrame({"g": ["A", "B", "A"], "r": ["r0", "r1", "r2"], "x": [1, 2, 3]})

    gt = (
        GT(df, rowname_col="r", groupname_col="g")
        .row_group_order(["B", "A"])
        .summary_rows(fns={"Top": pl.col("x").sum()}, side="top")
        .summary_rows(fns={"Bottom": pl.col("x").max()}, side="bottom")
        .grand_summary_rows(fns={"First": pl.col("x").sum()}, side="top")
        .grand_summary_rows(fns={"Last": pl.col("x").sum()}, side="bottom")
        .tab_footnote("last total", locations=loc.grand_summary(columns="x", rows="Last"))
        .tab_footnote("A bottom", locations=loc.summary(groups="A", columns="x", rows="Bottom"))
        .tab_footnote("r2", locations=loc.body("x", [2]))
        .tab_footnote("A top", locations=loc.summary(groups="A", columns="x", rows="Top"))
        .tab_footnote("A label", locations=loc.row_groups("A"))
        .tab_footnote("B bottom", locations=loc.summary_stub(groups="B", rows="Bottom"))
        .tab_footnote("r1", locations=loc.stub([1]))
        .tab_footnote("B top", locations=loc.summary(groups="B", columns="x", rows="Top"))
        .tab_footnote("first total", locations=loc.grand_summary(columns="x", rows="First"))
    )

    # The first grand summary row, group B (label, top summary row, r1, bottom summary row), then
    # group A (with r0 and r2), then the last grand summary row
    assert _footer_notes(gt.as_raw_html()) == [
        ("1", "first total"),
        ("2", "B top"),
        ("3", "r1"),
        ("4", "B bottom"),
        ("5", "A label"),
        ("6", "A top"),
        ("7", "r2"),
        ("8", "A bottom"),
        ("9", "last total"),
    ]


def test_tab_footnote_marks_group_label_below_top_summary_row():
    """In a group column without row labels, a group's label is below its top summary rows."""
    gt = (
        GT(pl.DataFrame({"g": ["A", "A"], "x": [1, 2]}), groupname_col="g")
        .tab_options(row_group_as_column=True)
        .summary_rows(fns={"Top": pl.col("x").sum()}, side="top")
        .tab_footnote("label", locations=loc.row_groups("A"))
        .tab_footnote("top", locations=loc.summary_stub(groups="A", rows=[0]))
    )
    html_str = gt.as_raw_html()

    assert _marks_in_reading_order(html_str) == (["1", "2"], ["1", "2"])
    assert _footer_notes(html_str) == [("1", "top"), ("2", "label")]


def test_bottom_summary_row_gets_its_own_notes_and_styles():
    """With summary rows on both sides of a group, a note or style on a bottom summary row is put
    on that row, not on the top summary row in the same place among its side's rows."""
    df = pl.DataFrame({"g": ["A", "A"], "r": ["r0", "r1"], "x": [1, 2]})

    gt = (
        GT(df, rowname_col="r", groupname_col="g", id="t")
        .summary_rows(fns={"Top": pl.col("x").sum()}, side="top")
        .summary_rows(fns={"Bottom": pl.col("x").max()}, side="bottom")
        .tab_footnote("on top", locations=loc.summary(groups="A", columns="x", rows="Top"))
        .tab_footnote("on bottom", locations=loc.summary(groups="A", columns="x", rows="Bottom"))
        .tab_footnote("on bottom stub", locations=loc.summary_stub(groups="A", rows="Bottom"))
        .tab_style(style.fill("red"), locations=loc.summary(groups="A", columns="x", rows="Bottom"))
    )
    html_str = gt.as_raw_html()

    def summary_row(row_id: str) -> str:
        return re.search(rf'<tr>\s*<th[^>]*id="t-summary-A-{row_id}".*?</tr>', html_str, re.S)[0]

    def marks(row_html: str) -> list[str]:
        return re.findall(r'<span class="gt_footnote_marks"[^>]*>([^<]*)</span>', row_html)

    top, bottom = summary_row("Top"), summary_row("Bottom")
    assert marks(top) == ["1"]
    assert marks(bottom) == ["2", "3"]
    assert "background-color: red" not in top
    assert "background-color: red" in bottom


def test_tab_footnote_marks_follow_rows_as_shown_with_group_column():
    """With the row group labels in a column, a label is read before the rest of its first row."""
    df = pl.DataFrame({"g": ["A", "B", "A"], "r": ["r0", "r1", "r2"], "x": [1, 2, 3]})

    gt = (
        GT(df, rowname_col="r", groupname_col="g")
        .tab_options(row_group_as_column=True)
        .summary_rows(fns={"Top": pl.col("x").sum()}, side="top")
        .tab_footnote("B top", locations=loc.summary_stub(groups="B"))
        .tab_footnote("B label", locations=loc.row_groups("B"))
        .tab_footnote("r2", locations=loc.body("x", [2]))
        .tab_footnote("A top", locations=loc.summary(groups="A", columns="x"))
        .tab_footnote("A label", locations=loc.row_groups("A"))
    )

    assert _footer_notes(gt.as_raw_html()) == [
        ("1", "A label"),
        ("2", "A top"),
        ("3", "r2"),
        ("4", "B label"),
        ("5", "B top"),
    ]


def test_tab_footnote_marks_follow_rows_as_shown_pandas():
    df = pd.DataFrame({"g": ["A", "A", "B"], "r": ["r0", "r1", "r2"], "x": [1, 2, 3]})

    gt = (
        GT(df, rowname_col="r", groupname_col="g")
        .summary_rows(fns={"Sum": lambda df: df.sum(numeric_only=True)})
        .tab_footnote("B label", locations=loc.row_groups("B"))
        .tab_footnote("A sum", locations=loc.summary(groups="A", columns="x"))
        .tab_footnote("r1", locations=loc.body("x", [1]))
    )

    assert _footer_notes(gt.as_raw_html()) == [("1", "r1"), ("2", "A sum"), ("3", "B label")]


def test_tab_footnote_marks_are_in_reading_order_preserve_order_unchanged():
    """`footnotes_order="preserve_order"` still gives the marks in the order the notes were added."""
    gt = _reading_order_table("apart", ["C", "B", "A"], "both", "both", False).tab_options(
        footnotes_order="preserve_order"
    )

    notes = [fn.footnotes[0] for fn in gt._footnotes]
    assert [text for _, text in _footer_notes(gt.as_raw_html())] == notes


@pytest.mark.parametrize("as_column", [False, True], ids=["group_rows", "group_column"])
def test_tab_footnote_reading_order_snapshot(snapshot, as_column):
    """Snapshot: reordered groups with their rows apart in the data, and top and bottom summary
    and grand summary rows, with notes on each added out of reading order."""
    gt = _reading_order_table("apart", ["C", "B", "A"], "both", "both", as_column)

    assert_complete_html_without_style(snapshot, gt)


def test_tab_footnote_grand_summary_target_gets_mark():
    df = pl.DataFrame({"a": [1, 2], "b": [3, 4]})
    gt_table = (
        GT(df)
        .grand_summary_rows(fns={"Average": pl.mean("a")})
        .tab_footnote(
            footnote="Grand summary note",
            locations=loc.grand_summary(columns="a", rows=[0]),
        )
    )

    html_str = gt_table.as_raw_html()

    # Footnote text appears in footer
    assert "Grand summary note" in html_str

    # Mark appears on the grand summary cell
    grand_cells = re.findall(
        r'<td[^>]*class="[^"]*gt_grand_summary_row[^"]*"[^>]*>.*?</td>', html_str
    )
    marks_in_cells = [c for c in grand_cells if "gt_footnote_marks" in c]

    assert len(marks_in_cells) == 1
    assert "1.5" in marks_in_cells[0]


def test_tab_footnote_grand_summary_stub_target_gets_mark():
    df = pl.DataFrame({"a": [1, 2], "b": [3, 4]})
    gt_table = (
        GT(df, rowname_col="a")
        .grand_summary_rows(fns={"Average": pl.mean("b")})
        .tab_footnote(
            footnote="Grand summary stub note",
            locations=loc.grand_summary_stub(rows=[0]),
        )
    )

    html_str = gt_table.as_raw_html()

    # Footnote text appears in footer
    assert "Grand summary stub note" in html_str

    # Mark appears on the grand summary stub cell
    grand_stubs = re.findall(
        r'<th[^>]*class="[^"]*gt_grand_summary_row[^"]*"[^>]*>.*?</th>', html_str
    )
    marks_in_stubs = [s for s in grand_stubs if "gt_footnote_marks" in s]

    assert len(marks_in_stubs) == 1


def test_get_locnum_for_all_location_types():
    # Hierarchy: Title(1) < SubTitle(2) < Stubhead/StubheadLabel(3) <
    # ColumnHeader/SpannerLabels(4) < ColumnLabels(5) <
    # Body/Stub/RowGroups(6) < SummaryStub/Summary(7) < GrandSummaryStub/GrandSummary(8) < unknown(999)

    assert _get_locnum_for_footnote_location(LocTitle()) == 1
    assert _get_locnum_for_footnote_location(LocSubTitle()) == 2
    assert _get_locnum_for_footnote_location(LocStubhead()) == 3
    assert _get_locnum_for_footnote_location(LocStubheadLabel()) == 3
    assert _get_locnum_for_footnote_location(LocColumnHeader()) == 4
    assert _get_locnum_for_footnote_location(LocSpannerLabels(ids=["x"])) == 4
    assert _get_locnum_for_footnote_location(LocColumnLabels(columns="col1")) == 5
    assert _get_locnum_for_footnote_location(LocRowGroups(rows=None)) == 6
    assert _get_locnum_for_footnote_location(LocBody(columns="col1")) == 6
    assert _get_locnum_for_footnote_location(LocStub(rows=None)) == 6
    assert _get_locnum_for_footnote_location(LocSummaryStub()) == 7
    assert _get_locnum_for_footnote_location(LocSummary(columns="col1")) == 7
    assert _get_locnum_for_footnote_location(LocGrandSummaryStub()) == 8
    assert _get_locnum_for_footnote_location(LocGrandSummary(columns="col1")) == 8

    # None returns 999
    assert _get_locnum_for_footnote_location(None) == 999

    # Unknown location types return 999
    assert _get_locnum_for_footnote_location(LocFooter()) == 999
    assert _get_locnum_for_footnote_location(LocSourceNotes()) == 999


def test_get_locnum_ordering_is_monotonic():
    locs_in_order = [
        LocTitle(),
        LocSubTitle(),
        LocStubhead(),
        LocSpannerLabels(ids=["x"]),
        LocColumnLabels(columns="c"),
        LocBody(columns="c"),
        LocSummary(columns="c"),
        LocGrandSummary(columns="c"),
    ]

    locnums = [_get_locnum_for_footnote_location(l) for l in locs_in_order]

    assert locnums == sorted(locnums), "locnum values must increase top-to-bottom"


def test_as_latex_raises_with_footnotes():
    df = pl.DataFrame({"col1": [1, 2], "col2": [3, 4]})
    gt_table = GT(df).tab_footnote(footnote="A note", locations=loc.body(columns="col1", rows=[0]))

    with pytest.raises(NotImplementedError, match="Footnotes are not yet supported in LaTeX"):
        gt_table.as_latex()


def test_tab_footnote_markless():
    df = pl.DataFrame({"col1": [1, 2], "col2": [3, 4]})
    gt_table = GT(df).tab_footnote(footnote="Markless note", locations=None)

    html_str = gt_table.render("html")

    # The footnote text must appear in the rendered HTML
    assert "Markless note" in html_str

    # There should be no superscript mark for this footnote in the body
    # (the note only lives in the footer)
    built = gt_table._build_data("html")

    footer = _process_footnotes_for_display(built, built._footnotes)

    assert len(footer) == 1
    assert footer[0]["mark"] == ""
    assert footer[0]["text"] == "Markless note"


def test_tab_footnote_markless_mixed_with_marked():
    df = pl.DataFrame({"col1": [1, 2], "col2": [3, 4]})
    gt_table = (
        GT(df)
        .tab_footnote(footnote="Marked note", locations=loc.body(columns="col1", rows=[0]))
        .tab_footnote(footnote="Markless note", locations=None)
    )

    built = gt_table._build_data("html")
    footer = _process_footnotes_for_display(built, built._footnotes)

    # Markless footnotes appear first in the footer
    assert len(footer) == 2
    assert footer[0]["mark"] == ""
    assert footer[0]["text"] == "Markless note"
    assert footer[1]["mark"] != ""
    assert footer[1]["text"] == "Marked note"


def test_footnote_deduplication_across_locations():
    df = pl.DataFrame({"col1": [1, 2], "col2": [3, 4]})
    gt_table = (
        GT(df)
        .tab_header(title="Title", subtitle="Subtitle")
        .tab_footnote(footnote="Shared note", locations=loc.title())
        .tab_footnote(footnote="Shared note", locations=loc.body(columns="col1", rows=[0]))
    )

    built = gt_table._build_data("html")

    footer = _process_footnotes_for_display(built, built._footnotes)

    # Deduplication: only one entry in the footer
    assert len(footer) == 1
    assert footer[0]["text"] == "Shared note"

    # Both locations should get the same mark
    marks = [_get_footnote_mark_string(built, fn) for fn in built._footnotes]

    assert len(marks) == 2
    assert marks[0] == marks[1], "Same text in different locations must share a mark"


def test_footnote_deduplication_different_text():
    df = pl.DataFrame({"col1": [1, 2], "col2": [3, 4]})
    gt_table = (
        GT(df)
        .tab_header(title="Title")
        .tab_footnote(footnote="Note A", locations=loc.title())
        .tab_footnote(footnote="Note B", locations=loc.body(columns="col1", rows=[0]))
    )

    built = gt_table._build_data("html")

    footer = _process_footnotes_for_display(built, built._footnotes)

    assert len(footer) == 2
    assert footer[0]["mark"] != footer[1]["mark"]


def test_generate_footnote_mark_numbers():
    assert _generate_footnote_mark(1, "numbers") == "1"
    assert _generate_footnote_mark(100, "numbers") == "100"


def test_generate_footnote_mark_unknown_type_falls_back_to_numbers():
    assert _generate_footnote_mark(3, "nonexistent_type") == "3"


def test_generate_footnote_mark_empty_symbol_list():
    # Empty custom list falls back to numbers
    assert _generate_footnote_mark(1, []) == "1"
    assert _generate_footnote_mark(5, []) == "5"


def test_generate_footnote_mark_cycling_large_index():
    # standard set has 4 symbols: *, †, ‡, §
    # Index 5 should cycle back to * doubled
    assert _generate_footnote_mark(5, "standard") == "**"

    # Index 8 should be § doubled
    assert _generate_footnote_mark(8, "standard") == "§§"

    # Index 9 should be * tripled
    assert _generate_footnote_mark(9, "standard") == "***"


def test_should_display_footnote_no_colname():
    df = pl.DataFrame({"col1": [1], "col2": [2]})
    gt_table = GT(df).cols_hide(columns="col1")
    built = gt_table._build_data("html")

    # A footnote targeting the title (colname=None) should display
    fn = FootnoteInfo(locname=None, footnotes=["Note"])

    assert _should_display_footnote(built, fn) is True


def test_should_display_footnote_unknown_column():
    df = pl.DataFrame({"col1": [1]})
    built = GT(df)._build_data("html")

    fn = FootnoteInfo(colname="nonexistent_col", footnotes=["Note"])

    assert _should_display_footnote(built, fn) is True


def test_process_footnotes_for_display_empty():
    df = pl.DataFrame({"col1": [1]})
    built = GT(df)._build_data("html")

    assert _process_footnotes_for_display(built, []) == []


# --- Tests for footnotes on summary rows ---


def test_footnote_on_summary_cell():
    """Footnote can be applied to a group summary cell via loc.summary()."""
    df = pd.DataFrame({"group": ["A", "A"], "row": ["r1", "r2"], "x": [1, 2]})

    gt = (
        GT(df, rowname_col="row", groupname_col="group")
        .summary_rows(fns={"Sum": lambda df: df.sum(numeric_only=True)})
        .tab_footnote("Summary note", locations=loc.summary(columns="x", groups="A", rows=[0]))
    )
    html_str = gt.as_raw_html()

    # The footnote mark should appear in the rendered HTML
    assert "Summary note" in html_str
    # Summary footnotes use superscript marks
    assert '<span class="gt_footnote_marks"' in html_str


def test_footnote_on_summary_stub():
    """Footnote can be applied to a group summary stub via loc.summary_stub()."""
    df = pd.DataFrame({"group": ["A", "A"], "row": ["r1", "r2"], "x": [1, 2]})

    gt = (
        GT(df, rowname_col="row", groupname_col="group")
        .summary_rows(fns={"Sum": lambda df: df.sum(numeric_only=True)})
        .tab_footnote("Stub note", locations=loc.summary_stub(groups="A", rows=[0]))
    )
    html_str = gt.as_raw_html()

    assert "Stub note" in html_str


def test_footnote_ordering_body_before_summary():
    """Body footnotes appear before summary footnotes in the footnote list."""
    df = pd.DataFrame({"group": ["A", "A"], "row": ["r1", "r2"], "x": [1, 2]})

    gt = (
        GT(df, rowname_col="row", groupname_col="group")
        .summary_rows(fns={"Sum": lambda df: df.sum(numeric_only=True)})
        .tab_footnote("Body note", locations=loc.body(columns="x", rows=[0]))
        .tab_footnote("Summary note", locations=loc.summary(columns="x", groups="A", rows=[0]))
    )
    html_str = gt.as_raw_html()

    # Extract footnote marks from the tfoot section
    tfoot_match = re.search(r"<tfoot.*?</tfoot>", html_str, re.DOTALL)
    assert tfoot_match is not None

    marks = re.findall(
        r'<span class="gt_footnote_marks"[^>]*>(\d+)</span>\s*([^<]+)',
        tfoot_match.group(),
    )
    # Body note should be mark 1, Summary note should be mark 2
    assert len(marks) >= 2
    assert marks[0][1].strip() == "Body note"
    assert marks[1][1].strip() == "Summary note"


@pytest.mark.parametrize("group", ["A", None])
def test_footnote_ordering_consistent_with_side(group):
    """Footnote ordering reflects visual position: top summaries before body, bottom after."""
    df = pd.DataFrame({"group": [group, group], "row": ["r1", "r2"], "x": [1, 2]})

    def _get_marks(side):
        gt = (
            GT(df, rowname_col="row", groupname_col="group")
            .summary_rows(fns={"Sum": lambda df: df.sum(numeric_only=True)}, side=side)
            .tab_footnote("Body note", locations=loc.body(columns="x", rows=[0]))
            .tab_footnote(
                "Summary note", locations=loc.summary(columns="x", groups=[group], rows=[0])
            )
        )
        html_str = gt.as_raw_html()
        tfoot_match = re.search(r"<tfoot.*?</tfoot>", html_str, re.DOTALL)
        return re.findall(
            r'<span class="gt_footnote_marks"[^>]*>(\d+)</span>\s*([^<]+)',
            tfoot_match.group(),
        )

    top_marks = _get_marks("top")
    bottom_marks = _get_marks("bottom")

    # side="top": summary appears before body visually, so summary=1, body=2
    assert top_marks[0][1].strip() == "Summary note"
    assert top_marks[0][0] == "1"
    assert top_marks[1][1].strip() == "Body note"
    assert top_marks[1][0] == "2"

    # side="bottom": body appears before summary visually, so body=1, summary=2
    assert bottom_marks[0][1].strip() == "Body note"
    assert bottom_marks[0][0] == "1"
    assert bottom_marks[1][1].strip() == "Summary note"
    assert bottom_marks[1][0] == "2"


def test_footnote_ordering_body_summary_grand_summary():
    """Footnotes ordered: body < summary < grand summary."""
    df = pd.DataFrame({"group": ["A", "A"], "row": ["r1", "r2"], "x": [1, 2]})

    gt = (
        GT(df, rowname_col="row", groupname_col="group")
        .summary_rows(fns={"Sum": lambda df: df.sum(numeric_only=True)})
        .grand_summary_rows(fns={"Grand": lambda df: df.sum(numeric_only=True)})
        .tab_footnote("Body note", locations=loc.body(columns="x", rows=[0]))
        .tab_footnote("Summary note", locations=loc.summary(columns="x", groups="A", rows=[0]))
        .tab_footnote("Grand summary note", locations=loc.grand_summary(columns="x", rows=[0]))
    )
    html_str = gt.as_raw_html()

    tfoot_match = re.search(r"<tfoot.*?</tfoot>", html_str, re.DOTALL)
    assert tfoot_match is not None

    marks = re.findall(
        r'<span class="gt_footnote_marks"[^>]*>(\d+)</span>\s*([^<]+)',
        tfoot_match.group(),
    )
    assert len(marks) >= 3
    assert marks[0][1].strip() == "Body note"
    assert marks[1][1].strip() == "Summary note"
    assert marks[2][1].strip() == "Grand summary note"


def test_grand_summary_side_top_with_footnotes_snap(snapshot):
    """Snapshot: grand_summary_rows(side='top') with footnotes on grand summary and body."""
    df = pd.DataFrame(
        {
            "group": ["A", "A", "B", "B"],
            "row": ["r1", "r2", "r3", "r4"],
            "x": [1, 2, 3, 4],
            "y": [10, 20, 30, 40],
        }
    )

    gt = (
        GT(df, rowname_col="row", groupname_col="group", id="test_grand_summary_top_footnotes")
        .grand_summary_rows(
            fns={"Total": lambda df: df.sum(numeric_only=True)},
            side="top",
        )
        .tab_footnote("Grand summary note", locations=loc.grand_summary(columns="x", rows=[0]))
        .tab_footnote("Body note", locations=loc.body(columns="x", rows=[0]))
    )

    assert_complete_html_without_style(snapshot, gt)


def test_kitchen_sink_footnote_ordering_snap(snapshot):
    """Snapshot: kitchen-sink table with footnotes in every location type."""
    df = pd.DataFrame(
        {
            "group": ["Alpha", "Alpha", "Beta", "Beta", "", ""],
            "row": ["a1", "a2", "b1", "b2", "c1", "c2"],
            "x": [10, 20, 30, 40, 50, 60],
            "y": [100, 200, 300, 400, 500, 600],
        }
    )

    gt = (
        GT(df, rowname_col="row", groupname_col="group", id="test_kitchen_sink_footnotes")
        .tab_header(title="Kitchen Sink Table", subtitle="Footnote ordering diagnostic")
        .tab_stubhead(label="ID")
        .tab_spanner(label="Metrics", columns=["x", "y"])
        .tab_source_note(source_note="Source: synthetic data")
        .tab_options(row_group_as_column=True)
        .summary_rows(
            fns={"Sum": lambda df: df.sum(numeric_only=True)},
            side="bottom",
        )
        .grand_summary_rows(
            fns={"Grand Total": lambda df: df.sum(numeric_only=True)},
            side="top",
        )
        .tab_footnote("Title note", locations=loc.title())
        .tab_footnote("Subtitle note", locations=loc.subtitle())
        .tab_footnote("Stubhead note", locations=loc.stubhead())
        .tab_footnote("Spanner note", locations=loc.spanner_labels(ids=["Metrics"]))
        .tab_footnote("Column x label note", locations=loc.column_labels(columns="x"))
        .tab_footnote("Column y label note", locations=loc.column_labels(columns="y"))
        .tab_footnote("Grand summary note", locations=loc.grand_summary(columns="x", rows=[0]))
        .tab_footnote("Body cell note", locations=loc.body(columns="x", rows=[0]))
        .tab_footnote("Stub note", locations=loc.stub(rows=[0]))
        .tab_footnote("Row group note", locations=loc.row_groups(rows="Alpha"))
        .tab_footnote("Summary note", locations=loc.summary(columns="x", groups="Alpha", rows=[0]))
        .tab_footnote("Summary stub note", locations=loc.summary_stub(groups="Alpha", rows=[0]))
    )

    assert_complete_html_without_style(snapshot, gt)


def test_kitchen_sink_footnote_ordering_polars_snap(snapshot):
    """Snapshot: kitchen-sink footnotes using a Polars DataFrame backend."""
    df = pl.DataFrame(
        {
            "group": ["Alpha", "Alpha", "Beta", "Beta", "", ""],
            "row": ["a1", "a2", "b1", "b2", "c1", "c2"],
            "x": [10, 20, 30, 40, 50, 60],
            "y": [100, 200, 300, 400, 500, 600],
        }
    )

    gt = (
        GT(df, rowname_col="row", groupname_col="group", id="test_kitchen_sink_polars")
        .tab_header(title="Kitchen Sink Table", subtitle="Footnote ordering diagnostic")
        .tab_stubhead(label="ID")
        .tab_spanner(label="Metrics", columns=["x", "y"])
        .tab_source_note(source_note="Source: synthetic data")
        .tab_options(row_group_as_column=True)
        .summary_rows(
            fns={"Sum": pl.sum("x")},
            side="bottom",
        )
        .grand_summary_rows(
            fns={"Grand Total": pl.sum("x")},
            side="top",
        )
        .tab_footnote("Title note", locations=loc.title())
        .tab_footnote("Subtitle note", locations=loc.subtitle())
        .tab_footnote("Stubhead note", locations=loc.stubhead())
        .tab_footnote("Spanner note", locations=loc.spanner_labels(ids=["Metrics"]))
        .tab_footnote("Column x label note", locations=loc.column_labels(columns="x"))
        .tab_footnote("Column y label note", locations=loc.column_labels(columns="y"))
        .tab_footnote("Grand summary note", locations=loc.grand_summary(columns="x", rows=[0]))
        .tab_footnote("Body cell note", locations=loc.body(columns="x", rows=[0]))
        .tab_footnote("Stub note", locations=loc.stub(rows=[0]))
        .tab_footnote("Row group note", locations=loc.row_groups(rows="Alpha"))
        .tab_footnote("Summary note", locations=loc.summary(columns="x", groups="Alpha", rows=[0]))
        .tab_footnote("Summary stub note", locations=loc.summary_stub(groups="Alpha", rows=[0]))
    )

    assert_complete_html_without_style(snapshot, gt)


@pytest.mark.parametrize(
    "summary_side,grand_summary_side",
    [
        ("bottom", "bottom"),
        ("top", "top"),
        ("top", "bottom"),
        ("bottom", "top"),
    ],
)
def test_kitchen_sink_footnote_all_sides_snap(snapshot, summary_side, grand_summary_side):
    """Snapshot: kitchen-sink footnotes with all side combinations."""
    df = pd.DataFrame(
        {
            "group": ["Alpha", "Alpha", "Beta", "Beta", "", ""],
            "row": ["a1", "a2", "b1", "b2", "c1", "c2"],
            "x": [10, 20, 30, 40, 50, 60],
            "y": [100, 200, 300, 400, 500, 600],
        }
    )

    table_id = f"test_kitchen_sink_sum_{summary_side}_grand_{grand_summary_side}"

    gt = (
        GT(df, rowname_col="row", groupname_col="group", id=table_id)
        .tab_header(title="Kitchen Sink Table", subtitle="Footnote ordering diagnostic")
        .tab_stubhead(label="ID")
        .tab_spanner(label="Metrics", columns=["x", "y"])
        .tab_source_note(source_note="Source: synthetic data")
        .tab_options(row_group_as_column=True)
        .summary_rows(
            fns={"Sum": lambda df: df.sum(numeric_only=True)},
            side=summary_side,
        )
        .grand_summary_rows(
            fns={"Grand Total": lambda df: df.sum(numeric_only=True)},
            side=grand_summary_side,
        )
        .tab_footnote("Title note", locations=loc.title())
        .tab_footnote("Subtitle note", locations=loc.subtitle())
        .tab_footnote("Stubhead note", locations=loc.stubhead())
        .tab_footnote("Spanner note", locations=loc.spanner_labels(ids=["Metrics"]))
        .tab_footnote("Column x label note", locations=loc.column_labels(columns="x"))
        .tab_footnote("Column y label note", locations=loc.column_labels(columns="y"))
        .tab_footnote("Grand summary note", locations=loc.grand_summary(columns="x", rows=[0]))
        .tab_footnote("Body cell note", locations=loc.body(columns="x", rows=[0]))
        .tab_footnote("Stub note", locations=loc.stub(rows=[0]))
        .tab_footnote("Row group note", locations=loc.row_groups(rows="Alpha"))
        .tab_footnote("Summary note", locations=loc.summary(columns="x", groups="Alpha", rows=[0]))
        .tab_footnote("Summary stub note", locations=loc.summary_stub(groups="Alpha", rows=[0]))
    )

    assert_complete_html_without_style(snapshot, gt)


@pytest.mark.parametrize(
    "summary_side,grand_summary_side",
    [
        ("bottom", "bottom"),
        ("top", "top"),
        ("top", "bottom"),
        ("bottom", "top"),
    ],
)
def test_kitchen_sink_footnote_no_row_group_col_snap(snapshot, summary_side, grand_summary_side):
    """Snapshot: kitchen-sink footnotes without row_group_as_column option."""
    df = pd.DataFrame(
        {
            "group": ["Alpha", "Alpha", "Beta", "Beta", "", ""],
            "row": ["a1", "a2", "b1", "b2", "c1", "c2"],
            "x": [10, 20, 30, 40, 50, 60],
            "y": [100, 200, 300, 400, 500, 600],
        }
    )

    table_id = f"test_kitchen_sink_no_rgcol_sum_{summary_side}_grand_{grand_summary_side}"

    gt = (
        GT(df, rowname_col="row", groupname_col="group", id=table_id)
        .tab_header(title="Kitchen Sink Table", subtitle="Footnote ordering diagnostic")
        .tab_stubhead(label="ID")
        .tab_spanner(label="Metrics", columns=["x", "y"])
        .tab_source_note(source_note="Source: synthetic data")
        .summary_rows(
            fns={"Sum": lambda df: df.sum(numeric_only=True)},
            side=summary_side,
        )
        .grand_summary_rows(
            fns={"Grand Total": lambda df: df.sum(numeric_only=True)},
            side=grand_summary_side,
        )
        .tab_footnote("Title note", locations=loc.title())
        .tab_footnote("Subtitle note", locations=loc.subtitle())
        .tab_footnote("Stubhead note", locations=loc.stubhead())
        .tab_footnote("Spanner note", locations=loc.spanner_labels(ids=["Metrics"]))
        .tab_footnote("Column x label note", locations=loc.column_labels(columns="x"))
        .tab_footnote("Column y label note", locations=loc.column_labels(columns="y"))
        .tab_footnote("Grand summary note", locations=loc.grand_summary(columns="x", rows=[0]))
        .tab_footnote("Body cell note", locations=loc.body(columns="x", rows=[0]))
        .tab_footnote("Stub note", locations=loc.stub(rows=[0]))
        .tab_footnote("Row group note", locations=loc.row_groups(rows="Alpha"))
        .tab_footnote("Summary note", locations=loc.summary(columns="x", groups="Alpha", rows=[0]))
        .tab_footnote("Summary stub note", locations=loc.summary_stub(groups="Alpha", rows=[0]))
    )

    assert_complete_html_without_style(snapshot, gt)


@pytest.mark.parametrize(
    "fn_info",
    [
        FootnoteInfo(locname=LocSummary(columns="x"), grpname=None),
        FootnoteInfo(locname=LocSummary(columns="x"), grpname="nonexistent_group", rownum=0),
        FootnoteInfo(locname=LocGrandSummary(columns="x"), rownum=0),
        FootnoteInfo(locname=LocRowGroups(rows=None), grpname="nonexistent_group"),
    ],
)
def test_get_footnote_place_target_not_shown(fn_info):
    """A footnote whose target isn't in the table (no such group or summary row) is put in the
    table body, after all of its rows."""
    from great_tables._utils_render_html import _get_footnote_place, _get_row_places

    df = pd.DataFrame({"g": ["A", "A"], "x": [1, 2], "y": [3, 4]})
    built = (
        GT(df, groupname_col="g")
        .summary_rows(fns={"Sum": lambda df: df.sum(numeric_only=True)})
        ._build_data("html")
    )
    row_places = _get_row_places(built)

    # (the group's label, its two rows and its summary row)
    assert len(row_places) == 4
    assert _get_footnote_place(fn_info, row_places) == (6, 4)


def test_tab_footnote_none_in_locations_list():
    """A None entry inside a locations list adds an unanchored footnote."""
    df = pl.DataFrame({"col1": [10, 20], "col2": [30, 40]})
    gt_table = GT(df).tab_footnote(
        footnote="General note",
        locations=[None, loc.column_labels(columns="col1")],
    )

    html = gt_table.render("html")

    assert "General note" in html


# ---------------------------------------------------------------------------
# loc.footnotes() — styling and interactions with loc.footer / loc.source_notes
# ---------------------------------------------------------------------------


def _build_styled_footer_table(**style_kwargs):
    """Helper that builds a table with both footnotes and source notes."""
    df = pd.DataFrame({"x": [1, 2], "y": ["a", "b"]})
    gt = (
        GT(df)
        .tab_footnote("A footnote", locations=loc.body(columns="x", rows=[0]))
        .tab_footnote("General note", locations=None)
        .tab_source_note("A source note.")
    )
    for location, sty in style_kwargs.items():
        if location == "footnotes":
            gt = gt.tab_style(style=sty, locations=loc.footnotes())
        elif location == "source_notes":
            gt = gt.tab_style(style=sty, locations=loc.source_notes())
        elif location == "footer":
            gt = gt.tab_style(style=sty, locations=loc.footer())
    return gt.as_raw_html()


def _footnote_cells(html_str: str) -> list[str]:
    tfoot = re.search(r"<tfoot>(.*)</tfoot>", html_str, re.DOTALL)
    if not tfoot:
        return []
    return re.findall(r'<td class="gt_footnote"[^>]*>.*?</td>', tfoot.group(1))


def _source_note_cells(html_str: str) -> list[str]:
    tfoot = re.search(r"<tfoot>(.*)</tfoot>", html_str, re.DOTALL)
    if not tfoot:
        return []
    return re.findall(r'<td class="gt_sourcenote"[^>]*>.*?</td>', tfoot.group(1))


def test_loc_footnotes_applies_style():
    rendered = _build_styled_footer_table(footnotes=style.fill(color="lightyellow"))
    for cell in _footnote_cells(rendered):
        assert "lightyellow" in cell
    for cell in _source_note_cells(rendered):
        assert "lightyellow" not in cell


def test_loc_source_notes_applies_style():
    rendered = _build_styled_footer_table(source_notes=style.fill(color="lightblue"))
    for cell in _source_note_cells(rendered):
        assert "lightblue" in cell
    for cell in _footnote_cells(rendered):
        assert "lightblue" not in cell


def test_loc_footnotes_does_not_bleed_to_source_notes():
    rendered = _build_styled_footer_table(
        footnotes=style.fill(color="lightyellow"),
        source_notes=style.fill(color="lightblue"),
    )
    for cell in _footnote_cells(rendered):
        assert "lightyellow" in cell
        assert "lightblue" not in cell
    for cell in _source_note_cells(rendered):
        assert "lightblue" in cell
        assert "lightyellow" not in cell


def test_loc_footer_applies_to_both():
    rendered = _build_styled_footer_table(footer=style.fill(color="lightgreen"))
    for cell in _footnote_cells(rendered):
        assert "lightgreen" in cell
    for cell in _source_note_cells(rendered):
        assert "lightgreen" in cell


def test_loc_footer_plus_loc_footnotes():
    """loc.footnotes() style adds to loc.footer() style on footnote rows."""
    rendered = _build_styled_footer_table(
        footer=style.fill(color="lightgreen"),
        footnotes=style.fill(color="lightyellow"),
    )
    for cell in _footnote_cells(rendered):
        assert "lightyellow" in cell
    for cell in _source_note_cells(rendered):
        assert "lightgreen" in cell
        assert "lightyellow" not in cell


def test_loc_footer_plus_loc_source_notes():
    """loc.source_notes() style adds to loc.footer() style on source note rows."""
    rendered = _build_styled_footer_table(
        footer=style.fill(color="lightgreen"),
        source_notes=style.fill(color="lightblue"),
    )
    for cell in _source_note_cells(rendered):
        assert "lightblue" in cell
    for cell in _footnote_cells(rendered):
        assert "lightgreen" in cell
        assert "lightblue" not in cell


def test_all_three_footer_locations():
    """loc.footer(), loc.footnotes(), loc.source_notes() all applied independently."""
    rendered = _build_styled_footer_table(
        footer=style.css("color: red"),
        footnotes=style.fill(color="lightyellow"),
        source_notes=style.fill(color="lightblue"),
    )
    for cell in _footnote_cells(rendered):
        assert "lightyellow" in cell
        assert "color: red" in cell
        assert "lightblue" not in cell
    for cell in _source_note_cells(rendered):
        assert "lightblue" in cell
        assert "color: red" in cell
        assert "lightyellow" not in cell


def test_loc_footnotes_with_no_footnotes():
    """Styling loc.footnotes() when there are no footnotes doesn't error."""
    df = pd.DataFrame({"x": [1]})
    gt = (
        GT(df)
        .tab_source_note("A source note.")
        .tab_style(style=style.fill(color="lightyellow"), locations=loc.footnotes())
    )
    rendered = gt.as_raw_html()
    assert len(_footnote_cells(rendered)) == 0
    for cell in _source_note_cells(rendered):
        assert "lightyellow" not in cell


def test_loc_footnotes_with_no_source_notes():
    """Styling loc.footnotes() when there are no source notes doesn't error."""
    df = pd.DataFrame({"x": [1]})
    gt = (
        GT(df)
        .tab_footnote("A footnote", locations=loc.body(columns="x", rows=[0]))
        .tab_style(style=style.fill(color="lightyellow"), locations=loc.footnotes())
    )
    rendered = gt.as_raw_html()
    assert len(_source_note_cells(rendered)) == 0
    for cell in _footnote_cells(rendered):
        assert "lightyellow" in cell


def test_footnotes_are_numbered_once_for_all_body_rows(monkeypatch):
    """Rendering time shouldn't grow with the square of the number of marked cells."""
    n_calls = []
    for n_rows in (5, 50):
        calls = []
        number_footnotes = _utils_render_html._get_footnote_mark_numbers

        def spy(data, calls=calls, number_footnotes=number_footnotes):
            calls.append(1)
            return number_footnotes(data)

        with monkeypatch.context() as m:
            m.setattr(_utils_render_html, "_get_footnote_mark_numbers", spy)
            df = pl.DataFrame({"row": [f"r{i}" for i in range(n_rows)], "x": range(n_rows)})
            rendered = (
                GT(df, rowname_col="row")
                .tab_footnote("in the body", loc.body("x"))
                .tab_footnote("in the stub", loc.stub())
                .as_raw_html()
            )
        # (a mark in each cell, and one for each footnote in the footer)
        assert rendered.count('class="gt_footnote_marks"') == 2 * n_rows + 2
        n_calls.append(len(calls))

    assert n_calls[0] == n_calls[1]


def _gt_with_noted_and_styled_summaries(n_groups: int) -> GT:
    df = pl.DataFrame(
        {
            "g": [f"g{i // 2}" for i in range(2 * n_groups)],
            "row": [f"r{i}" for i in range(2 * n_groups)],
            "x": range(2 * n_groups),
        }
    )
    return (
        GT(df, rowname_col="row", groupname_col="g")
        .summary_rows(fns={"Min": pl.col("x").min()}, side="top")
        .summary_rows(fns={"Max": pl.col("x").max()}, side="bottom")
        .tab_footnote("body", loc.body("x"))
        .tab_footnote("other", [loc.row_groups(), loc.summary(columns="x"), loc.summary_stub()])
        .tab_style(style.fill("red"), [loc.summary(columns="x"), loc.summary_stub()])
    )


def test_summary_rows_only_look_through_their_groups_styles_and_footnotes(monkeypatch):
    """Rendering time shouldn't grow with the styles and footnotes of other groups."""
    seen = []
    create_row = _utils_render_html._create_row_component_h

    def spy(*args, **kwargs):
        if kwargs.get("summary_row") is not None:
            for infos in ("styles_cells", "styles_labels", "row_footnotes"):
                assert {x.grpname for x in kwargs[infos]} == {kwargs["summary_group_id"]}
            seen.append(kwargs["summary_group_id"])
        return create_row(*args, **kwargs)

    monkeypatch.setattr(_utils_render_html, "_create_row_component_h", spy)
    _gt_with_noted_and_styled_summaries(5).as_raw_html()

    # (each group has a top and a bottom summary row)
    assert seen == [f"g{i // 2}" for i in range(10)]


def test_groups_do_not_each_look_through_all_footnotes():
    """Rendering time shouldn't grow with the square of the number of groups."""

    class CountedList(list):
        n_iters = 0

        def __iter__(self):
            type(self).n_iters += 1
            return super().__iter__()

    n_iters = []
    for n_groups in (2, 20):
        CountedList.n_iters = 0
        data = _gt_with_noted_and_styled_summaries(n_groups)._build_data("html")
        rows = "".join(
            _utils_render_html.create_body_rows_h(
                data._replace(_footnotes=CountedList(data._footnotes))
            )
        )
        # (for each group: 2 body cells, its heading, and 2 summary rows' labels and cells)
        assert rows.count('class="gt_footnote_marks"') == 7 * n_groups
        n_iters.append(CountedList.n_iters)

    assert n_iters[0] == n_iters[1]


def test_group_marks_and_styles_are_found_by_an_equal_id():
    # (The ids are equal, but their hashes aren't, so they can't be looked up)
    ids = {"a": np.datetime64("2026-01-01"), "b": date(2026, 1, 1)}
    df = pd.DataFrame({**{k: pd.Series([v], dtype=object) for k, v in ids.items()}, "x": [1]})
    fns = {"Total": lambda d: d[["x"]].sum()}
    cells = [loc.summary(columns="x"), loc.summary_stub()]
    gt = (
        GT(df, groupname_col="a")
        .summary_rows(fns=fns)
        .tab_footnote("note", [loc.row_groups([0]), *cells])
        .tab_style(style.fill("red"), cells)
        .tab_stub(groupname_col="b")
        .summary_rows(fns=fns)
    )
    body = gt.as_raw_html().split("<tbody", 1)[1].split("</tbody>", 1)[0]
    assert body.count('class="gt_footnote_marks"') == 3
    assert body.count("background-color: red") == 2


def test_merged_stub_cell_keeps_footnotes_of_covered_rows():
    df = pl.DataFrame({"g": ["a", "a", "b"], "row": ["r1", "r2", "r3"], "x": [1, 2, 3]})
    rendered = (
        GT(df, rowname_col=["g", "row"])
        .tab_footnote("second row", loc.stub(rows=[1], columns=["g"]))
        .as_raw_html()
    )
    cell = re.search(r'<th[^>]*rowspan="2"[^>]*>(.*?)</th>', rendered)
    assert cell is not None
    assert "gt_footnote_marks" in cell.group(1)


def test_merged_stub_cell_keeps_the_order_of_its_footnotes():
    # (In the order given, not that of the rows the cell covers)
    df = pl.DataFrame({"g": ["a", "a"], "row": ["r1", "r2"], "x": [1, 2]})
    rendered = (
        GT(df, rowname_col=["g", "row"])
        .opt_footnote_marks("letters")
        .tab_footnote("second row", loc.stub(rows=[1], columns="g"))
        .tab_footnote("first row", loc.stub(rows=[0], columns="g"))
        .as_raw_html()
    )
    cell = re.search(r'<th[^>]*rowspan="2"[^>]*>(.*?)</th>', rendered)
    assert cell is not None
    assert re.sub(r"<[^>]*>", "", cell.group(1)) == "ab,a"


def test_footnotes_are_numbered_once_for_all_column_labels(monkeypatch):
    n_calls = []
    for n_cols in (4, 40):
        calls = []
        number_footnotes = _utils_render_html._get_footnote_mark_numbers

        def spy(data, calls=calls, number_footnotes=number_footnotes):
            calls.append(1)
            return number_footnotes(data)

        with monkeypatch.context() as m:
            m.setattr(_utils_render_html, "_get_footnote_mark_numbers", spy)
            df = pl.DataFrame({f"c{i}": [1] for i in range(n_cols)})
            rendered = (
                GT(df)
                .tab_spanner("first", ["c0", "c1"])
                .tab_spanner("second", ["c2", "c3"])
                .tab_footnote("on the labels", loc.column_labels())
                .tab_footnote("on the spanners", loc.spanner_labels(["first", "second"]))
                .as_raw_html()
            )
        # (a mark on each label and spanner, and one for each footnote in the footer)
        assert rendered.count('class="gt_footnote_marks"') == n_cols + 2 + 2
        n_calls.append(len(calls))

    assert n_calls[0] == n_calls[1]


def test_body_footnotes_do_not_rescan_boxhead_per_footnote(monkeypatch):
    from great_tables._gt_data import Boxhead

    n_calls: list[int] = []
    for n_rows in (5, 50):
        calls = 0
        orig_default_cols = Boxhead._get_default_columns

        def spy(self, _orig=orig_default_cols):
            nonlocal calls
            calls += 1
            return _orig(self)

        df = pl.DataFrame({f"c{i}": list(range(n_rows)) for i in range(6)})
        gt = GT(df, id="t").tab_footnote("note", locations=loc.body())
        with monkeypatch.context() as m:
            m.setattr(Boxhead, "_get_default_columns", spy)
            rendered = gt.as_raw_html()
        assert rendered.count('class="gt_footnote_marks"') == n_rows * 6 + 1
        n_calls.append(calls)

    assert n_calls[0] == n_calls[1]


def test_footnote_layout_respects_hidden_columns_spanners_and_preserve_order():
    from great_tables._helpers import UnitStr

    df = pl.DataFrame(
        {
            "g": ["A", "B"],
            "r": ["r1", "r2"],
            "x": [1, 2],
            "y": [3, 4],
            "z": [5, 6],
        }
    )
    gt = (
        GT(df, rowname_col="r", groupname_col="g", id="t")
        .tab_spanner("HiddenSpan", columns=["z"])
        .tab_spanner("VisibleSpan", columns=["x", "y"])
        .cols_hide(columns=["z"])
        .tab_footnote("hidden col", locations=loc.body(columns="z"))
        .tab_footnote("hidden spanner", locations=loc.spanner_labels("HiddenSpan"))
        .tab_footnote("second col", locations=loc.column_labels("y"))
        .tab_footnote("visible spanner", locations=loc.spanner_labels("VisibleSpan"))
        .tab_footnote("body x", locations=loc.body(columns="x", rows=[0]))
    )
    html_visual = gt.as_raw_html()
    assert "hidden col" not in html_visual
    assert "hidden spanner" not in html_visual
    assert _footer_notes(html_visual) == [
        ("1", "visible spanner"),
        ("2", "second col"),
        ("3", "body x"),
    ]

    html_preserve = gt.tab_options(footnotes_order="preserve_order").as_raw_html()
    assert "hidden col" not in html_preserve
    assert "hidden spanner" not in html_preserve
    assert _footer_notes(html_preserve) == [
        ("1", "second col"),
        ("2", "visible spanner"),
        ("3", "body x"),
    ]

    # Non-string BaseText spanner IDs (such as UnitStr) keep visibility and visual order
    gt_units = (
        GT(pl.DataFrame({"x": [1], "y": [2]}), id="u")
        .tab_spanner(UnitStr.from_str("Mass {{kg}}"), columns=["x"])
        .tab_spanner(UnitStr.from_str("Speed {{m/s}}"), columns=["y"])
        .tab_footnote("Speed note", loc.spanner_labels(1))
        .tab_footnote("Mass note", loc.spanner_labels(0))
        .tab_footnote("Body note", loc.body("x"))
    )
    assert _footer_notes(gt_units.as_raw_html()) == [
        ("1", "Mass note"),
        ("2", "Speed note"),
        ("3", "Body note"),
    ]
