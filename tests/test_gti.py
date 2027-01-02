from __future__ import annotations

import datetime as dt
import json
import math
import re
import warnings
from decimal import Decimal
from pathlib import Path
from typing import Literal

import numpy as np
import pandas as pd
import polars as pl
import pyarrow as pa
import pytest

from great_tables import GT, GTI, exibble, google_font, loc, style
from great_tables._gti import SPEC_VERSION, build_spec, render_gti_html, spec_to_script_json
from great_tables._gti import _render
from great_tables._gti._render import render_gti_asset
from great_tables._gti._render import (
    KEY,
    MAX_CELLS,
    MAX_ROWS,
    MAX_SHOWN,
    GTISizeWarning,
    _load_runtime,
)
from great_tables._render_checks import RenderWarning
from great_tables._tbl_data import _get_column_kind, _get_column_ranks
from tests.utils import cast_to_categorical, older_than


def spec_of(gt: GT) -> dict:
    return build_spec(gt._build_data(context="html"))


def split_gti_html(html: str) -> tuple[dict, list[str]]:
    """The spec embedded in `render_gti_html()` output, and the `<tr>`s of its table body."""
    spec_text = re.search(r"<script type=\"application/json\" data-gti-spec>(.*?)</script>", html)
    assert spec_text is not None
    tbody = re.search(r'<tbody class="gt_table_body">(.*?)</tbody>', html, re.DOTALL)
    assert tbody is not None
    trs = re.findall(r"<tr[ >].*?</tr>", tbody.group(1), re.DOTALL)
    return json.loads(spec_text.group(1)), trs


# body ----

# Every data row has a unique `id` value ("r0", "r1", ...) shown somewhere in its <tr>
DF = pd.DataFrame(
    {
        "id": [f"r{i}" for i in range(6)],
        "grp": ["b", "a", "b", "c", "a", "b"],
        "x": [1.5, 2.0, None, 4.0, 5.0, 6.0],
        "y": [10, 20, 30, 40, 50, 60],
    }
)

SUM = {"Total": lambda df: df[["x", "y"]].sum()}
MAX = {"Max": lambda df: df[["x", "y"]].max()}


def assert_body_matches_html(gt: GT, row_label: str = "r", first: int = 0) -> list:
    """Check the spec's body row map against the rendered table body, <tr> by <tr>.

    Data row `i` must show the text `{row_label}{first + i}` in one of its cells.
    """
    spec, trs = split_gti_html(render_gti_html(gt, runtime="none"))
    body = spec["body"]
    assert len(body) == len(trs)

    for entry, tr in zip(body, trs):
        ids = [int(n) - first for n in re.findall(rf">{row_label}(\d+)<", tr)]
        if isinstance(entry, int):
            assert ids == [entry], tr
        elif "grand_summary" in entry:
            assert "gt_grand_summary_row" in tr and f">{entry['grand_summary']}<" in tr
            assert ids == []
        elif "summary" in entry:
            assert "gt_summary_row" in tr and f">{entry['summary']}<" in tr
            assert entry["side"] in ("top", "bottom")
            assert ids == []
        else:
            assert "gt_group_heading_row" in tr or "gt_empty_group_heading" in tr
            assert ids == []

    # Each data row is shown exactly once
    assert sorted(e for e in body if isinstance(e, int)) == list(range(spec["nrows"]))
    return body


@pytest.mark.parametrize(
    "gt",
    [
        pytest.param(GT(DF), id="plain"),
        pytest.param(GT(DF, rowname_col="id"), id="stub"),
        pytest.param(GT(DF, groupname_col="grp"), id="groups"),
        pytest.param(GT(DF, rowname_col="id", groupname_col="grp"), id="stub-groups"),
        pytest.param(
            GT(DF, rowname_col="id", groupname_col="grp").tab_options(row_group_as_column=True),
            id="groups-as-column",
        ),
        pytest.param(
            GT(DF, rowname_col="id", groupname_col="grp").summary_rows(fns=SUM, side="bottom"),
            id="summary-bottom",
        ),
        pytest.param(
            GT(DF, rowname_col="id", groupname_col="grp").summary_rows(fns=SUM, side="top"),
            id="summary-top",
        ),
        pytest.param(
            GT(DF, rowname_col="id", groupname_col="grp").summary_rows(fns=SUM, groups=["b"]),
            id="summary-one-group",
        ),
        pytest.param(
            GT(DF, rowname_col="id", groupname_col="grp")
            .tab_options(row_group_as_column=True)
            .summary_rows(fns=SUM),
            id="groups-as-column-summary",
        ),
        pytest.param(
            GT(DF, rowname_col="id").grand_summary_rows(fns={**SUM, **MAX}, side="top"),
            id="grand-top",
        ),
        pytest.param(
            GT(DF, rowname_col="id").grand_summary_rows(fns=MAX, side="bottom"),
            id="grand-bottom",
        ),
        pytest.param(
            GT(DF, rowname_col="id", groupname_col="grp")
            .summary_rows(fns=SUM, side="top")
            .summary_rows(fns=MAX, side="bottom")
            .grand_summary_rows(fns=SUM, side="top")
            .grand_summary_rows(fns=MAX, side="bottom"),
            id="all-summaries",
        ),
        pytest.param(GT(DF, groupname_col="grp").cols_hide("x"), id="hidden-column"),
        pytest.param(GT(DF, rowname_col=["grp", "id"]), id="multi-column-stub"),
        pytest.param(
            GT(DF, rowname_col="id", groupname_col="grp").row_group_order(["c", "a", "b"]),
            id="row-group-order",
        ),
        pytest.param(
            GT(
                DF.assign(grp=["b", None, "b", None, "a", "b"]),
                rowname_col="id",
                groupname_col="grp",
            ).grand_summary_rows(fns=SUM),
            id="null-group",
        ),
    ],
)
def test_body_matches_html(gt: GT):
    assert_body_matches_html(gt)


def test_body_order_and_groups():
    gt = (
        GT(DF, rowname_col="id", groupname_col="grp")
        .row_group_order(["c", "a", "b"])
        .summary_rows(fns=SUM, side="top")
        .grand_summary_rows(fns=MAX)
    )
    body = assert_body_matches_html(gt)
    total = {"summary": "Total", "side": "top"}

    assert body == [
        {"group": "c"},
        {**total, "group": "c"},
        3,
        {"group": "a"},
        {**total, "group": "a"},
        1,
        4,
        {"group": "b"},
        {**total, "group": "b"},
        0,
        2,
        5,
        {"grand_summary": "Max", "side": "bottom"},
    ]
    assert spec_of(gt)["groups"] == [
        {"id": "c", "rows": [3]},
        {"id": "a", "rows": [1, 4]},
        {"id": "b", "rows": [0, 2, 5]},
    ]


def test_body_groups_as_column_has_no_headings():
    gt = GT(DF, rowname_col="id", groupname_col="grp").tab_options(row_group_as_column=True)
    spec = spec_of(gt)

    assert spec["stub"]["groups_as_column"] is True
    assert all(isinstance(entry, int) for entry in spec["body"])


def test_body_null_group():
    gt = GT(
        DF.assign(grp=["b", None, "b", None, "a", "b"]), rowname_col="id", groupname_col="grp"
    ).grand_summary_rows(fns=SUM)
    body = assert_body_matches_html(gt)
    structural = [entry for entry in body if not isinstance(entry, int)]

    # A grand summary row isn't mistaken for a summary of the null group
    assert {"group": None} in structural
    assert {"grand_summary": "Total", "side": "bottom"} in structural
    assert {"id": None, "rows": [1, 3]} in spec_of(gt)["groups"]


def test_body_row_indices_are_python_ints():
    # pandas gives numpy integers, which `json` can't serialize
    spec = spec_of(GT(DF, groupname_col="grp"))

    assert all(type(entry) is int for entry in spec["body"] if not isinstance(entry, dict))
    assert all(type(i) is int for group in spec["groups"] for i in group["rows"])


# columns, spanners, stub ----


def test_spec_columns_spanners_and_stub():
    gt = (
        GT(DF, rowname_col="id", groupname_col="grp", id="t")
        .tab_stubhead(label="ID")
        .tab_spanner(label="Values", columns=["x", "y"])
        .cols_align(align="center", columns="y")
    )
    spec = spec_of(gt)

    assert spec["version"] == SPEC_VERSION
    assert spec["nrows"] == 6
    assert [(c["id"], c["role"], c["kind"], c["align"]) for c in spec["columns"]] == [
        ("id", "stub", "string", "left"),
        ("x", "data", "number", "right"),
        ("y", "data", "number", "center"),
    ]
    assert [c["header"] for c in spec["columns"]] == ["t-ID", "t-x", "t-y"]
    assert spec["spanners"] == [
        {"id": "Values", "level": 0, "columns": ["x", "y"], "header": "t-Values"}
    ]
    assert spec["stub"] == {"columns": ["id"], "groups_as_column": False}


def test_spec_headers_are_ids_in_the_table():
    gt = (
        GT(DF, rowname_col="id")
        .tab_stubhead(label="ID")
        .tab_spanner(label="Values", columns=["x", "y"])
    )
    html = render_gti_html(gt, runtime="none")
    spec, _ = split_gti_html(html)
    headers = [c["header"] for c in spec["columns"]] + [s["header"] for s in spec["spanners"]]

    for header in headers:
        assert header is not None and f'id="{header}"' in html


def test_spec_hidden_columns_are_left_out():
    spec = spec_of(GT(DF).cols_hide(["grp", "y"]))

    assert [c["id"] for c in spec["columns"]] == ["id", "x"]
    assert set(spec["ranks"]) == {"id", "x"}


def test_spec_stub_for_summary_labels_only():
    # Summary rows need a stub column for their labels, even without a `rowname_col`
    spec = spec_of(GT(DF).grand_summary_rows(fns=SUM))
    first = spec["columns"][0]

    assert first == {
        "id": None,
        "role": "stub",
        "kind": "other",
        "align": "left",
        "header": None,
        "sortable": True,
        "searchable": True,
        "resizable": True,
        "pin": None,
        "hideable": False,
        "reorderable": False,
        "groupable": False,
        "priority": None,
        "dtype": None,
        "missing": None,
    }
    assert spec["stub"]["columns"] == []
    assert None not in spec["ranks"]


def test_spec_multi_column_stub():
    spec = spec_of(GT(DF, rowname_col=["grp", "id"]))

    assert spec["stub"]["columns"] == ["grp", "id"]
    assert [(c["id"], c["role"]) for c in spec["columns"]][:2] == [("grp", "stub"), ("id", "stub")]


def test_spec_ranks_skip_unsortable_columns():
    df = pd.DataFrame({"ok": [2, 1], "mixed": [1, "a"], "obj": [{"a": 1}, {"b": 2}]})
    spec = spec_of(GT(df))

    assert spec["ranks"] == {"ok": [1, 0]}


def test_spec_with_exibble():
    gt = GT(exibble, rowname_col="row", groupname_col="group").tab_style(
        style.fill("red"), loc.body(columns="num")
    )
    spec = spec_of(gt)

    assert spec["nrows"] == len(exibble)
    assert {c["id"]: c["kind"] for c in spec["columns"]} == {
        "row": "string",
        "num": "number",
        "char": "string",
        "fctr": "string",
        "date": "string",
        "time": "string",
        "datetime": "string",
        "currency": "number",
    }
    assert_body_matches_html(gt, row_label="row_", first=1)


def test_spec_stub_without_stubhead_has_no_header():
    spec = spec_of(GT(DF, rowname_col="id"))

    assert spec["columns"][0]["id"] == "id"
    assert spec["columns"][0]["header"] is None


@pytest.mark.parametrize(
    "options, expected",
    [
        ({}, {"stub": False, "body": False}),
        ({"row_striping_include_table_body": True}, {"stub": False, "body": True}),
        ({"row_striping_include_stub": True}, {"stub": True, "body": False}),
        (
            {"row_striping_include_stub": True, "row_striping_include_table_body": True},
            {"stub": True, "body": True},
        ),
    ],
)
def test_spec_striping(options: dict, expected: dict):
    gt = GT(DF, rowname_col="id").tab_options(**options)
    spec = spec_of(gt)

    assert spec["striping"] == expected

    # The runtime restripes the cells GT striped: the stub cells, the body cells, or both
    html = gt.as_raw_html()
    assert ('class="gt_row gt_left gt_stub gt_striped"' in html) is expected["stub"]
    assert bool(re.search(r'<td [^>]*class="[^"]*gt_striped', html)) is expected["body"]


def test_spec_striping_with_opt_row_striping():
    assert spec_of(GT(DF).opt_row_striping())["striping"] == {"stub": False, "body": True}
    assert spec_of(GT(DF).opt_row_striping(False))["striping"] == {"stub": False, "body": False}


def test_spec_controls_default():
    assert spec_of(GT(DF))["controls"] == {
        "sorting": True,
        "search": False,
        "resizing": False,
        "selection": None,
        "bar": False,
    }


@pytest.mark.parametrize("use_sorting", [True, False])
@pytest.mark.parametrize("use_search", [True, False])
@pytest.mark.parametrize("use_resizers", [True, False])
def test_spec_controls_from_opt_interactive(
    use_sorting: bool, use_search: bool, use_resizers: bool
):
    gt = GT(DF).opt_interactive(
        use_sorting=use_sorting, use_search=use_search, use_resizers=use_resizers
    )
    assert spec_of(gt)["controls"] == {
        "sorting": use_sorting,
        "search": use_search,
        "resizing": use_resizers,
        "selection": None,
        "bar": False,
    }


@pytest.mark.parametrize("mode", ["single", "multiple", None])
def test_spec_controls_selection(mode: str | None):
    gt = GT(DF).opt_interactive(selection_mode=mode)
    assert spec_of(gt)["controls"]["selection"] == mode
    assert spec_of(GT(DF).tab_options(ihtml_selection_mode=mode))["controls"]["selection"] == mode


@pytest.mark.parametrize("mode", ["Single", "many", ""])
def test_selection_mode_must_be_single_or_multiple(mode: str):
    with pytest.raises(ValueError, match="ihtml_selection_mode"):
        GT(DF).opt_interactive(selection_mode=mode)
    with pytest.raises(ValueError, match="ihtml_selection_mode"):
        GT(DF).tab_options(ihtml_selection_mode=mode)


def test_opt_interactive_turns_selection_off():
    # (As it sets every other option to the value given; `tab_options()` leaves one given as `None`)
    gt = GT(DF).opt_interactive(selection_mode="multiple")
    assert spec_of(gt.opt_interactive())["controls"]["selection"] is None
    assert spec_of(gt.opt_interactive(selection_mode=None))["controls"]["selection"] is None
    assert spec_of(gt.tab_options(ihtml_selection_mode=None))["controls"]["selection"] == "multiple"


def test_spec_pagination_default():
    assert spec_of(GT(DF))["pagination"] == {
        "enabled": True,
        "page_size": 10,
        "page_sizes": [10, 25, 50, 100],
        "size_select": False,
        "info": True,
        "type": "numbers",
    }


def test_spec_pagination_from_opt_interactive():
    gt = GT(DF).opt_interactive(
        use_pagination=False,
        use_pagination_info=False,
        use_page_size_select=True,
        page_size_default=5,
        page_size_values=[5, 20],
        pagination_type="jump",
    )
    assert spec_of(gt)["pagination"] == {
        "enabled": False,
        "page_size": 5,
        "page_sizes": [5, 20],
        "size_select": True,
        "info": False,
        "type": "jump",
    }


@pytest.mark.parametrize("pagination_type", ["numbers", "simple", "full", "jump"])
def test_spec_pagination_types(pagination_type: str):
    gt = GT(DF).opt_interactive(pagination_type=pagination_type)
    assert spec_of(gt)["pagination"]["type"] == pagination_type


@pytest.mark.parametrize("pagination_type", ["pages", "Numbers", ""])
def test_pagination_type_must_be_known(pagination_type: str):
    with pytest.raises(ValueError, match="ihtml_pagination_type"):
        GT(DF).opt_interactive(pagination_type=pagination_type)
    with pytest.raises(ValueError, match="ihtml_pagination_type"):
        GT(DF).tab_options(ihtml_pagination_type=pagination_type)


def test_spec_display_default():
    assert spec_of(GT(DF))["display"] == {
        "highlight": False,
        "compact": False,
        "wrap": "auto",
        "monospace": False,
        "parts": False,
        "row_numbers": False,
        "row_start": 0,
        "dimensions": False,
        "data_kind": None,
    }


def test_spec_display_from_opt_interactive():
    gt = GT(DF).opt_interactive(use_highlight=True, use_compact_mode=True, use_text_wrapping=False)
    assert spec_of(gt)["display"] == {
        "highlight": True,
        "compact": True,
        "wrap": False,
        "monospace": False,
        "parts": False,
        "row_numbers": False,
        "row_start": 0,
        "dimensions": False,
        "data_kind": None,
    }


def row_padding(html: str, selector: str) -> str:
    rule = re.search(rf"{selector} {{[^}}]*?padding-top: ([^;]+);", html)
    assert rule is not None
    # The rule reads `var(--gt-<option>, <default>)`: the declaration of that property, if any
    var = re.fullmatch(r"var\((--[\w-]+), ([^)]+)\)", rule.group(1))
    assert var is not None
    declared = re.search(rf"{var.group(1)}: ([^;]+);", html)
    return declared.group(1) if declared else var.group(2)


def test_render_compact_halves_row_padding():
    gt = GT(DF, rowname_col="id", groupname_col="grp", id="t").summary_rows(fns=SUM)
    normal = render_gti_html(gt, runtime="none")
    compact = render_gti_html(gt.opt_interactive(use_compact_mode=True), runtime="none")

    for selector in [r"#t \.gt_row", r"#t \.gt_summary_row", r"#t \.gt_group_heading"]:
        assert row_padding(normal, selector) == "8px"
        assert row_padding(compact, selector) == "4px"
    # Not the column labels
    assert row_padding(compact, r"#t \.gt_col_heading") == row_padding(
        normal, r"#t \.gt_col_heading"
    )


def test_render_compact_keeps_the_authors_padding():
    gt = GT(DF, id="t").tab_options(data_row_padding="12px").opt_interactive(use_compact_mode=True)
    html = render_gti_html(gt, runtime="none")

    assert row_padding(html, r"#t \.gt_row") == "12px"
    # (The table's own options are unchanged)
    assert gt._options.data_row_padding.value == "12px"
    assert gt._options.summary_row_padding.value == "8px"


def test_render_condenses_long_floats(frame_constructor):
    df = frame_constructor({"x": [1.5207923835712901e-21, 13135.722895, 0.1 + 0.2], "y": [1, 2, 3]})
    _, trs = split_gti_html(render_gti_html(GT(df), runtime="none"))

    cells = [re.findall(r"<td[^>]*>(.*?)</td>", tr)[0] for tr in trs]
    assert cells == ["1.52079E-21", "13135.722895", "0.3"]
    # (But not in the static table, nor where a formatter set the text)
    assert "1.5207923835712901e-21" in GT(df).as_raw_html()
    formatted = render_gti_html(GT(df).fmt_scientific("x", decimals=3), runtime="none")
    assert "1.521" in formatted and "1.52079E-21" not in formatted


def test_render_nowrap_marks_the_element():
    gt = GT(DF)
    assert render_gti_html(gt, runtime="none").startswith("<gt-table>\n")
    nowrap = render_gti_html(gt.opt_interactive(use_text_wrapping=False), runtime="none")
    assert nowrap.startswith("<gt-table data-gti-nowrap>\n")


def test_spec_layout_default():
    assert spec_of(GT(DF))["layout"] == {"height": None, "responsive": "scroll", "stack_below": 420}
    assert spec_of(GT(DF).opt_interactive(height="auto"))["layout"] == {
        "height": None,
        "responsive": "scroll",
        "stack_below": 420,
    }


@pytest.mark.parametrize(
    "height, expected",
    [
        ("400px", "400px"),
        ("60vh", "60vh"),
        ("12.5em", "12.5em"),
        ("50%", "50%"),
        ("min(60vh, 600px)", "min(60vh, 600px)"),
        (400, "400px"),
        (250.5, "250.5px"),
    ],
)
def test_spec_layout_height(height, expected: str):
    layout = {"height": expected, "responsive": "scroll", "stack_below": 420}
    assert spec_of(GT(DF).opt_interactive(height=height))["layout"] == layout
    assert spec_of(GT(DF).tab_options(ihtml_height=height))["layout"] == layout


@pytest.mark.parametrize("height", ["400", "-5px", "red", "", "400px;color:red", True, -1])
def test_height_must_be_a_length(height):
    with pytest.raises(ValueError, match="ihtml_height"):
        GT(DF).opt_interactive(height=height)
    with pytest.raises(ValueError, match="ihtml_height"):
        GT(DF).tab_options(ihtml_height=height)


def test_render_height_marks_the_element():
    gt = GT(DF)
    assert render_gti_html(gt.opt_interactive(height="auto"), runtime="none").startswith(
        "<gt-table>\n"
    )
    scroll = render_gti_html(gt.opt_interactive(height="min(60vh, 600px)"), runtime="none")
    assert scroll.startswith('<gt-table data-gti-scroll style="--gt-i-height: min(60vh, 600px)">\n')


def gt_table_tag(html: str) -> str:
    return html[html.index("<gt-table") : html.index(">", html.index("<gt-table"))]


def test_theme_accent_is_set_on_gt_table():
    from great_tables import Theme

    gt = GT(pd.DataFrame({"x": [1, 2]})).opt_theme(Theme(accent="#FF0000")).opt_interactive()
    assert "--gt-i-accent: #FF0000" in gt_table_tag(gt.as_raw_html())

    tall = gt.tab_options(ihtml_height="300px")
    tag = gt_table_tag(tall.as_raw_html())
    assert tag.count(" style=") == 1
    assert "--gt-i-height: 300px" in tag and "--gt-i-accent: #FF0000" in tag
    assert "data-gti-scroll" in tag


def test_no_accent_without_theme():
    gt = GT(pd.DataFrame({"x": [1, 2]})).opt_interactive()
    assert "--gt-i-accent" not in gt_table_tag(gt.as_raw_html())


# ranks ----

NAN = float("nan")


def ranks_of(frame_constructor, values, **cast) -> list[int | None] | None:
    df = frame_constructor({"x": values})
    if cast:
        df = cast_to_categorical(df, "x", **cast)
    return _get_column_ranks(df, "x")


def is_pandas(frame_constructor) -> bool:
    return "pandas_" in frame_constructor.__name__


@pytest.mark.parametrize(
    "values, expected",
    [
        pytest.param([3, 1, 3, 2, -5], [3, 1, 3, 2, 0], id="ints"),
        pytest.param([2.5, None, -1.0, 2.5, 0.0], [2, None, 0, 2, 1], id="floats-null"),
        pytest.param(["b", None, "a", "b", "C"], [2, None, 1, 2, 0], id="strings"),
        pytest.param([True, False, True], [1, 0, 1], id="booleans"),
        pytest.param([True, None, True], [0, None, 0], id="booleans-null"),
        pytest.param(
            [dt.date(2024, 1, 2), dt.date(2023, 5, 1), None, dt.date(2024, 1, 2)],
            [1, 0, None, 1],
            id="dates",
        ),
        pytest.param(
            [dt.datetime(2024, 1, 1, 12), dt.datetime(2024, 1, 1, 9), dt.datetime(2025, 1, 1)],
            [1, 0, 2],
            id="datetimes",
        ),
        pytest.param(
            [
                dt.datetime(2024, 1, 1, 12, tzinfo=dt.timezone.utc),
                None,
                dt.datetime(2024, 1, 1, 9, tzinfo=dt.timezone.utc),
            ],
            [1, None, 0],
            id="datetimes-tz",
        ),
        pytest.param([dt.time(12, 30), None, dt.time(9)], [1, None, 0], id="times"),
        pytest.param(
            [dt.timedelta(days=2), dt.timedelta(hours=1), None], [1, 0, None], id="durations"
        ),
        pytest.param([Decimal("2.5"), None, Decimal("-1")], [1, None, 0], id="decimals"),
        pytest.param([None, 2.0, None], [None, 0, None], id="mostly-null"),
        pytest.param([[2], None, [1]], None, id="lists"),
    ],
)
def test_ranks(frame_constructor, values, expected):
    assert ranks_of(frame_constructor, values) == expected


def test_ranks_nan_in_pandas_nullable_floats():
    # Pandas 2 keeps 0 / 0 as `NaN` (not missing), which sorts after all numbers
    x = pd.array([0.0, 1.0, 2.0, None, -1.0], dtype="Float64")
    df = pd.DataFrame({"x": x / pd.array([0.0, 1.0, 1.0, 1.0, 1.0], dtype="Float64")})

    nan_rank = None if df["x"].isna()[0] else 3
    assert _get_column_ranks(df, "x") == [nan_rank, 1, 2, None, 0]


def test_ranks_of_pyarrow_backed_pandas_dont_warn():
    df = pd.DataFrame({"x": [3, 1, 3, None]}).convert_dtypes(dtype_backend="pyarrow")

    with warnings.catch_warnings():
        warnings.simplefilter("error")
        assert _get_column_ranks(df, "x") == [1, 0, 1, None]


def test_ranks_empty():
    assert _get_column_ranks(pd.DataFrame({"x": pd.Series([], dtype="int64")}), "x") == []
    assert _get_column_ranks(pl.DataFrame({"x": pl.Series([], dtype=pl.Int64)}), "x") == []


def test_ranks_nan(frame_constructor):
    ranks = ranks_of(frame_constructor, [1.0, NAN, 0.0, NAN, None])

    if is_pandas(frame_constructor):
        # pandas counts NaN as missing
        assert ranks == [1, None, 0, None, None]
    else:
        # Polars and PyArrow sort NaN after all numbers
        assert ranks == [1, 2, 0, 2, None]


def test_ranks_ordered_categorical(frame_constructor):
    # Levels are in order of first appearance: lo, hi, mid
    ranks = ranks_of(frame_constructor, ["lo", "hi", None, "mid", "hi"], ordered=True)

    assert ranks == [0, 1, None, 2, 1]


def test_ranks_unordered_categorical(frame_constructor):
    if "polars_" in frame_constructor.__name__ and older_than("polars", "1.32.0"):
        pytest.skip("polars < 1.32 sorts unordered categoricals by their physical order")
    ranks = ranks_of(frame_constructor, ["lo", "hi", None, "mid", "hi"], ordered=False)

    if is_pandas(frame_constructor):
        # pandas sorts by category order, even when the categories are unordered
        assert ranks == [0, 1, None, 2, 1]
    else:
        assert ranks == [1, 0, None, 2, 0]


def test_ranks_follow_the_backend_sort(frame_constructor):
    values = [5.0, None, -2.0, 5.0, 3.25, None, -2.0, 0.0]
    ranks = ranks_of(frame_constructor, values)
    assert ranks is not None

    # Sorting rows by (rank, row) gives the data sorted, missing values last
    order = sorted(range(len(values)), key=lambda i: (ranks[i] is None, ranks[i] or 0, i))
    assert [values[i] for i in order] == [-2.0, -2.0, 0.0, 3.25, 5.0, 5.0, None, None]
    # Dense: 0, 1, ... with no gaps
    assert sorted({r for r in ranks if r is not None}) == list(range(4))


def test_ranks_ignore_the_pandas_index():
    df = pd.DataFrame({"x": [3, 1, 2]}, index=[10, 5, 7])

    assert _get_column_ranks(df, "x") == [2, 0, 1]


def test_object_kinds():
    # An object column's kind is that of its values, but Polars panics sorting objects
    dates = [dt.date(2024, 1, 2), None, dt.date(2024, 1, 1)]

    assert _get_column_kind(pd.DataFrame({"x": dates}), "x") == "date"
    assert _get_column_kind(pl.DataFrame({"x": pl.Series(dates, dtype=pl.Object)}), "x") == "other"


@pytest.mark.parametrize(
    "values, kind",
    [
        pytest.param([np.True_, None, np.False_], "boolean", id="numpy-bools"),
        pytest.param(
            [np.timedelta64(2, "D"), np.timedelta64(1, "D")], "duration", id="numpy-durations"
        ),
        pytest.param([1 + 1j, 2 + 0j], "other", id="complex"),
        # (Of all their values, not only the first 100)
        pytest.param([None] * 101 + [3, 1], "number", id="leading-nulls"),
        pytest.param(["a"] * 100 + [3], "other", id="strings-then-a-number"),
        pytest.param([None, None], "other", id="all-null"),
    ],
)
def test_pandas_object_kinds(values: list, kind: str):
    assert _get_column_kind(pd.DataFrame({"x": pd.Series(values, dtype=object)}), "x") == kind


def test_ranks_unsortable():
    assert _get_column_ranks(pd.DataFrame({"x": [1, "a", 2.0]}), "x") is None
    assert _get_column_ranks(pl.DataFrame({"x": [object(), object()]}), "x") is None
    # Naive and aware datetimes can't be compared
    naive_and_aware = [dt.datetime(2024, 1, 1), dt.datetime(2024, 1, 2, tzinfo=dt.timezone.utc)]
    assert _get_column_ranks(pd.DataFrame({"x": naive_and_aware}), "x") is None


def test_column_kinds(frame_constructor):
    df = frame_constructor(
        {
            "num": [1.5, None],
            "int": [1, 2],
            "str": ["a", None],
            "bool": [True, False],
            "date": [dt.date(2024, 1, 1), None],
            "datetime": [dt.datetime(2024, 1, 1), None],
            "time": [dt.time(12, 30), None],
            "duration": [dt.timedelta(days=1), None],
            "list": [[1, 2], None],
        }
    )
    expected = {
        "num": "number",
        "int": "number",
        "str": "string",
        "bool": "boolean",
        "date": "date",
        "datetime": "datetime",
        "time": "time",
        "duration": "duration",
        "list": "other",
    }
    assert {column: _get_column_kind(df, column) for column in expected} == expected


def test_column_kind_categorical(frame_constructor):
    df = cast_to_categorical(frame_constructor({"x": ["a", "b"]}), "x", ordered=False)

    assert _get_column_kind(df, "x") == "category"


def test_column_kind_pandas_period():
    df = pd.DataFrame({"x": pd.period_range("2024-01", periods=2, freq="M")})

    assert _get_column_kind(df, "x") == "other"


@pytest.mark.parametrize(
    "arrow_type",
    [
        "string",
        "large_string",
        pytest.param(
            "string_view",
            marks=pytest.mark.skipif(not hasattr(pa, "string_view"), reason="requires pyarrow>=16"),
        ),
    ],
)
def test_arrow_string_kind_and_ranks(arrow_type: str):
    df = pa.table({"x": pa.array(["b", None, "a", "b"], type=getattr(pa, arrow_type)())})

    assert _get_column_kind(df, "x") == "string"
    assert _get_column_ranks(df, "x") == [1, None, 0, 1]


@pytest.mark.skipif(not hasattr(pa, "string_view"), reason="requires pyarrow>=16")
def test_arrow_string_view_dictionary_ranks():
    # Polars exports an unordered categorical this way at its newest compat level
    values = pa.array(["b", None, "a", "b"], type=pa.string_view()).dictionary_encode()
    df = pa.table({"x": values})

    assert _get_column_ranks(df, "x") == [1, None, 0, 1]


@pytest.mark.parametrize("ordered", [False, True])
@pytest.mark.parametrize(
    "value_type",
    [
        "string",
        pytest.param(
            "string_view",
            marks=pytest.mark.skipif(not hasattr(pa, "string_view"), reason="requires pyarrow>=16"),
        ),
    ],
)
def test_pandas_arrow_dictionary_ranks(value_type: str, ordered: bool):
    # pandas sorts these with PyArrow, which has no sort kernel for dictionaries
    values = pa.array(["lo", "hi", None, "mid", "hi"], type=getattr(pa, value_type)())
    values = values.dictionary_encode()
    values = pa.DictionaryArray.from_arrays(values.indices, values.dictionary, ordered=ordered)
    df = pd.DataFrame({"x": pd.array(values, dtype=pd.ArrowDtype(values.type))})

    # (By value even when ordered: Narwhals reads the column as unordered, and the levels are lost)
    assert _get_column_ranks(df, "x") == [1, 0, None, 2, 0]


def test_pandas_arrow_dictionary_renders():
    dtype = pd.ArrowDtype(pa.dictionary(pa.int32(), pa.string()))
    df = pd.DataFrame({"x": pd.array(["b", "a", None], dtype=dtype)})

    spec, trs = split_gti_html(GTI(df).as_raw_html())

    assert len(trs) == 3
    assert spec["ranks"] == {"x": [1, 0, None]}


# filters ----


def test_filter_values(frame_constructor):
    df = frame_constructor(
        {
            "num": [2.5, None, -1.0, 2.5],
            "int": [3, 1, 3, 2],
            "str": ["b", None, "a", "b"],
            "bool": [True, False, True, True],
            "date": [dt.date(2024, 1, 2), dt.date(2023, 5, 1), None, dt.date(2024, 1, 2)],
        }
    )
    spec = spec_of(GTI(df).i_cols_filter(type="facet"))

    # A facet's values, in the order of the column's ranks (so that `values[rank]` is a row's)
    assert {f["column"]: f["values"] for f in spec["filters"]} == {
        "num": [-1.0, 2.5],
        "int": [1, 2, 3],
        "str": ["a", "b"],
        "bool": [False, True],
        "date": ["2023-05-01", "2024-01-02"],
    }
    for f in spec["filters"]:
        ranks = spec["ranks"][f["column"]]
        assert len(f["values"]) == max(rank for rank in ranks if rank is not None) + 1
    assert all(type(value) is int for value in spec["filters"][1]["values"])


def test_filter_values_nan(frame_constructor):
    df = frame_constructor({"x": [1.0, NAN, 0.0, None]})
    spec = spec_of(GTI(df).i_cols_filter())
    html = render_gti_html(GTI(df).i_cols_filter(), runtime="none")

    if is_pandas(frame_constructor):
        # pandas counts NaN as missing
        assert spec["filters"][0]["values"] == [0.0, 1.0]
    else:
        # Polars and PyArrow rank NaN (after all numbers), which JSON holds as null
        assert spec["filters"][0]["values"] == [0.0, 1.0, None]
    assert split_gti_html(html)[0]["filters"] == spec["filters"]


def test_filter_missing_rows(frame_constructor):
    # (Missing values, and a float's NaN, of every backend: of every type of filter)
    df = frame_constructor(
        {"x": [1.0, NAN, 0.0, None], "s": ["a", None, "b", "a"], "n": [1, 2, 3, 4]}
    )
    gti = GTI(df).i_cols_filter(columns="x").i_cols_filter(columns=["s", "n"], type="text")
    assert [f["missing"] for f in spec_of(gti)["filters"]] == [[1, 3], [1], []]


# rendering ----


def test_spec_json_escapes_markup():
    spec = spec_of(GT(pd.DataFrame({"</script><!--&": [1]})))
    text = spec_to_script_json(spec)

    assert "<" not in text and ">" not in text and "&" not in text
    assert json.loads(text) == spec


def test_spec_json_has_no_nan():
    df = pd.DataFrame({"x": [NAN, 1.0]})
    text = spec_to_script_json(spec_of(GT(pl.from_pandas(df, nan_to_null=False))))

    assert "NaN" not in text
    assert not any(isinstance(v, float) and math.isnan(v) for v in json.loads(text)["ranks"]["x"])


def test_render_wraps_gt_html():
    gt = GT(exibble, id="t").tab_header(title="A title")
    html = render_gti_html(gt, runtime="none")

    assert html.startswith("<gt-table>\n")
    assert html.endswith("</gt-table>\n")
    assert gt.as_raw_html() in html
    assert html.count("data-gti-spec") == 1


def test_render_runtime_inline():
    js, css = _load_runtime()
    gt = GT(exibble, id="t")
    inline = render_gti_html(gt)
    none = render_gti_html(gt, runtime="none")

    assert inline.startswith(none)
    assert js in inline and css in inline
    assert js not in none and css not in none


def test_render_runtime_invalid():
    with pytest.raises(ValueError, match="runtime="):
        render_gti_html(GT(exibble), runtime="cdn")  # type: ignore[arg-type]


# size warnings ----


def size_warnings(
    gt: GT, runtime: Literal["inline", "none"] = "none", rows_src: str | None = None
) -> list[str]:
    """The size warnings rendering the table raises (with its rows past its first page in a file at
    `rows_src`, if given)."""
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        if rows_src is None:
            render_gti_html(gt, runtime=runtime)
        else:
            render_gti_asset(gt, rows_src, runtime=runtime)
    return [str(w.message) for w in caught if issubclass(w.category, GTISizeWarning)]


def numbers(n: int, frame: type = pl.DataFrame) -> pl.DataFrame | pd.DataFrame:
    return frame({"x": range(n)})


def test_size_warning_is_a_render_warning():
    assert issubclass(GTISizeWarning, RenderWarning)


def test_size_warning_rows():
    # (A table that collapses its columns on a narrow screen keeps every row in its HTML)
    assert size_warnings(GTI(numbers(MAX_ROWS)).i_responsive("collapse")) == []
    [message] = size_warnings(GTI(numbers(MAX_ROWS + 1)).i_responsive("collapse"))

    assert "it has 3,001 rows (more than 3,000)." in message
    assert "quicker to load with fewer rows" in message
    assert "on a page" not in message and "one page" not in message


@pytest.mark.parametrize("frame", [pd.DataFrame, pl.DataFrame])
def test_size_warning_rows_as_data(frame: type, monkeypatch: pytest.MonkeyPatch):
    # A table of pages has its rows past its first page as data, which cost far less than rows in
    # its HTML, so it can have more before it's warned about
    assert size_warnings(GT(numbers(MAX_ROWS + 1, frame)).opt_interactive()) == []
    assert size_warnings(GTI(numbers(MAX_ROWS + 1, frame)).i_pagination(page_size=50)) == []

    monkeypatch.setattr(_render, "MAX_DATA_ROWS", MAX_ROWS + 10)
    assert size_warnings(GT(numbers(MAX_ROWS + 10, frame)).opt_interactive()) == []
    [message] = size_warnings(GT(numbers(MAX_ROWS + 11, frame)).opt_interactive())
    assert "it has 3,011 rows (more than 3,010)." in message
    assert "quicker to load with fewer rows" in message


def test_size_warning_rows_as_data_by_the_rows_kept_in_the_html():
    # (Those with details stay `<tr>`s, so a table with more than `MAX_ROWS` of them is warned
    # about by those)
    df = pl.DataFrame({"x": range(MAX_ROWS + 20), "y": ["y"] * (MAX_ROWS + 20)})
    detailed = GTI(df).i_pagination(page_size=10).i_row_details("y")
    [message] = size_warnings(detailed)
    assert "it has 3,020 rows (more than 3,000)." in message


def test_size_warning_rows_shown_on_one_page():
    assert size_warnings(GT(numbers(MAX_SHOWN)).opt_interactive(use_pagination=False)) == []
    [message] = size_warnings(GT(numbers(MAX_SHOWN + 1)).opt_interactive(use_pagination=False))

    assert "it shows all 1,001 rows on one page (more than 1,000)." in message
    assert "fewer rows on a page (`opt_interactive(use_pagination=True)`)" in message
    assert "quicker to load" not in message


def test_size_warning_rows_shown_on_a_page():
    # (A page as large as the table is all of its rows)
    big_page = GT(numbers(MAX_SHOWN)).opt_interactive(page_size_default=MAX_SHOWN + 1)
    assert size_warnings(big_page) == []
    [message] = size_warnings(GT(numbers(1500)).opt_interactive(page_size_default=MAX_SHOWN + 1))

    assert "it shows 1,001 rows on a page (more than 1,000)." in message
    assert "(a smaller `page_size_default=` in `opt_interactive()`)" in message


def test_size_warning_gti_pagination():
    [one_page] = size_warnings(GTI(numbers(MAX_SHOWN + 1)).i_pagination(False))
    [big_page] = size_warnings(GTI(numbers(1500)).i_pagination(page_size=MAX_SHOWN + 1))

    assert "fewer rows on a page (`i_pagination()`)" in one_page
    assert "(a smaller `page_size=` in `i_pagination()`)" in big_page
    assert "opt_interactive" not in one_page + big_page


def test_size_warning_bytes(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(_render, "MAX_BYTES", 2**20)
    [message] = size_warnings(GT(pl.DataFrame({"x": ["x" * 11_000] * 100})).opt_interactive())

    assert re.search(r"it has \d\.\d MB of HTML \(more than 1 MB\)\.", message)
    assert "quicker to load with fewer rows, or fewer columns" in message


def test_size_warning_bytes_leave_out_the_runtime(monkeypatch: pytest.MonkeyPatch):
    gt = GT(exibble).opt_interactive()
    size = len(render_gti_html(gt, runtime="none").encode("utf-8"))

    monkeypatch.setattr(_render, "MAX_BYTES", size)
    assert size_warnings(gt, runtime="inline") == []
    monkeypatch.setattr(_render, "MAX_BYTES", size - 1)
    assert len(size_warnings(gt, runtime="inline")) == 1


def test_size_warning_bytes_count_the_rows_in_a_file_beside_the_page(
    monkeypatch: pytest.MonkeyPatch,
):
    gt = GTI(numbers(MAX_ROWS + 1)).i_pagination(page_size=10)
    html, asset = render_gti_asset(gt, "rows.gti.json", runtime="none")
    assert asset is not None
    size = len(html.encode("utf-8")) + len(asset.encode("utf-8"))

    monkeypatch.setattr(_render, "MAX_BYTES", size)
    assert size_warnings(gt, rows_src="rows.gti.json") == []
    monkeypatch.setattr(_render, "MAX_BYTES", size - 1)
    [message] = size_warnings(gt, rows_src="rows.gti.json")
    assert "MB of HTML" in message


def test_size_warning_combined(monkeypatch: pytest.MonkeyPatch):
    gt = GT(numbers(MAX_ROWS + 1)).opt_interactive(use_pagination=False)
    [message] = size_warnings(gt)

    assert (
        "it has 3,001 rows (more than 3,000), and shows them all on one page (more than 1,000)."
        in message
    )
    assert "quicker to load" in message and "fewer rows on a page" in message

    monkeypatch.setattr(_render, "MAX_BYTES", 2**20 // 8)
    [message] = size_warnings(gt)
    assert re.search(
        r"it has 3,001 rows \(more than 3,000\), has \d\.\d MB of HTML \(more than 0\.125 MB\), and "
        r"shows them all on one page \(more than 1,000\)\.",
        message,
    )


def test_size_warning_not_for_static_tables():
    with warnings.catch_warnings():
        warnings.simplefilter("error", GTISizeWarning)
        GT(numbers(MAX_ROWS + 1)).as_raw_html()


# rows past the first page ----


def unpack_rows(payload: dict) -> dict[int, str]:
    """Each row of a payload's HTML, by its index in the data, as the runtime builds it (without
    the space between cells)."""

    def at(column: dict, i: int) -> str:
        values = column["v"]
        return values[column["i"][i] if "i" in column else 0 if len(values) == 1 else i]

    runs = payload["rows"]
    data = [
        row for first, count in zip(runs[::2], runs[1::2]) for row in range(first, first + count)
    ]
    key = payload["key"]
    html: dict[int, str] = {}
    for i, row in enumerate(data):
        if key is None:
            name = ""
        elif "prefix" in key:
            name = f"{key['prefix']}{row + key['offset']}"
        else:
            name = at(key, i)
        cells = []
        for cell in payload["cells"]:
            tag = at(cell["tag"], i).replace(KEY, name)
            cells.append(f"{tag}{at(cell['html'], i)}</{tag[1:3]}>")
        html[row] = at(payload["tr"], i) + "".join(cells) + "</tr>"
    return html


def payload_of(html: str) -> dict | None:
    """The rows left out of a table's HTML, as data, if it has any."""
    found = re.search(r'<script type="application/json" data-gti-rows>(.*?)</script>', html)
    return None if found is None else json.loads(found.group(1))


def body_rows(gt: GT) -> list[tuple[str, str]]:
    """Each of the table body's rows, as the spec lists them, in the static HTML: whether it's
    shown, `hidden` or left out as data, and its HTML (as the runtime builds it, if it's data)."""
    html = render_gti_html(gt, runtime="none")
    spec, trs = split_gti_html(html)
    payload = payload_of(html)
    data = {} if payload is None else unpack_rows(payload)
    left = iter(trs)
    rows = []
    for entry in spec["body"]:
        if isinstance(entry, int) and entry in data:
            rows.append(("data", data[entry]))
        else:
            tr = next(left)
            rows.append(("hidden" if tr.startswith("<tr hidden") else "shown", tr))
    assert next(left, None) is None
    assert len(data) == sum(state == "data" for state, _ in rows)
    return rows


def hidden_rows(gt: GT) -> list[bool]:
    """Whether each of the table body's rows is past its first page in the static HTML (`hidden`,
    or left out as data)."""
    return [state != "shown" for state, _ in body_rows(gt)]


def row_states(gt: GT) -> list[str]:
    return [state for state, _ in body_rows(gt)]


def frames(df: pd.DataFrame) -> list[pd.DataFrame | pl.DataFrame]:
    return [df, pl.from_pandas(df)]


def test_rows_past_the_first_page_hidden_in_large_tables():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", GTISizeWarning)
        small = hidden_rows(GTI(numbers(MAX_ROWS)).i_pagination(page_size=10))
        large = hidden_rows(GTI(numbers(MAX_ROWS + 1)).i_pagination(page_size=10))
        interactive = hidden_rows(GT(numbers(MAX_ROWS + 1)).opt_interactive(page_size_default=25))

    assert not any(small)
    assert large == [False] * 10 + [True] * (MAX_ROWS + 1 - 10)
    assert interactive == [False] * 25 + [True] * (MAX_ROWS + 1 - 25)


@pytest.mark.parametrize("frame", [pd.DataFrame, pl.DataFrame])
def test_rows_past_the_first_page_hidden_in_wide_tables(frame: type):
    # (More than `MAX_CELLS` cells, in no more than `MAX_ROWS` rows; the columns shown count)
    def wide(nrows: int, ncols: int = 10) -> GTI:
        df = frame({f"x{k}": range(nrows) for k in range(ncols)})
        return GTI(df).i_pagination(page_size=10)

    most = MAX_CELLS // 10
    assert not any(hidden_rows(wide(most)))
    assert hidden_rows(wide(most + 1)) == [False] * 10 + [True] * (most + 1 - 10)
    assert not any(hidden_rows(wide(most + 1, 11).cols_hide(["x9", "x10"])))
    assert not any(hidden_rows(wide(most // 2 + 1, 20).i_pagination(False)))


@pytest.mark.parametrize("df", frames(DF))
def test_rows_past_the_first_page_hidden_only_in_tables_of_pages(
    df, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setattr(_render, "MAX_ROWS", 2)

    assert hidden_rows(GTI(df).i_pagination(page_size=4)) == [False] * 4 + [True] * 2
    assert not any(hidden_rows(GTI(df).i_pagination(False)))
    # (A page as large as the table is all of its rows)
    assert not any(hidden_rows(GTI(df).i_pagination(page_size=6)))


@pytest.mark.parametrize(
    "df, total, most",
    [
        (DF, SUM, MAX),
        (pl.from_pandas(DF), {"Total": pl.col("x", "y").sum()}, {"Max": pl.col("x", "y").max()}),
    ],
)
def test_rows_past_the_first_page_hidden_with_groups_and_summaries(
    df, total, most, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setattr(_render, "MAX_ROWS", 2)
    gti = (
        GTI(df, rowname_col="id", groupname_col="grp")
        .summary_rows(fns=total, side="bottom")
        .summary_rows(fns=most, side="top")
        .grand_summary_rows(fns=total, side="top")
        .grand_summary_rows(fns=most, side="bottom")
    )
    assert_body_matches_html(gti)

    # The top grand summary, then group b's heading, top summary, rows 0, 2 and 5 and bottom
    # summary, then groups a and c, then the bottom grand summary. A group's heading and top
    # summaries are on the page with its first row, its bottom ones with its last, and the grand
    # summary rows always are
    b, a, c = 6, 5, 4
    page_of_2 = [False] + [False] * 4 + [True] * (b - 4) + [True] * (a + c) + [False]
    page_of_3 = [False] + [False] * b + [True] * (a + c) + [False]
    assert hidden_rows(gti.i_pagination(page_size=2)) == page_of_2
    assert hidden_rows(gti.i_pagination(page_size=3)) == page_of_3
    # (Groups as a column have no headings)
    as_column = gti.tab_options(row_group_as_column=True).i_pagination(page_size=3)
    assert hidden_rows(as_column) == [False] + [False] * (b - 1) + [True] * (a + c - 2) + [False]


@pytest.mark.parametrize("df", frames(DF))
def test_rows_past_the_first_page_not_hidden_when_the_runtime_shows_them(
    df, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setattr(_render, "MAX_ROWS", 2)
    paged = GTI(df, rowname_col="id").i_pagination(page_size=2)
    pairs = DF.assign(a=["x", "x", "y", "y", "z", "z"])
    merged = GTI(
        pairs if isinstance(df, pd.DataFrame) else pl.from_pandas(pairs), rowname_col=["a", "id"]
    )
    nested = paged.fmt(lambda x: f"<table><tr><td>{x}</td></tr></table>", columns="y")

    # A table that drops columns, which the runtime fits with every row shown
    assert not any(hidden_rows(paged.i_responsive("collapse")))
    assert not any(hidden_rows(paged.i_cols_priority("y")))
    assert any(hidden_rows(paged.i_cols_priority("y").i_responsive("scroll")))
    # One whose stub merges cells across rows, which isn't paged
    assert 'rowspan="2"' in render_gti_html(merged, runtime="none")
    assert not any(hidden_rows(merged.i_pagination(page_size=2)))
    # One with tables in its cells, whose rows aren't the body's
    assert "<tr hidden" not in render_gti_html(nested, runtime="none")


@pytest.mark.parametrize("df", frames(DF))
def test_rows_past_the_first_page_left_out_as_data(df, monkeypatch: pytest.MonkeyPatch):
    gti = GTI(df, rowname_col="id").i_pagination(page_size=2)
    whole = [tr for _, tr in body_rows(gti)]
    monkeypatch.setattr(_render, "MAX_ROWS", 2)
    rows = body_rows(gti)

    assert [state for state, _ in rows] == ["shown"] * 2 + ["data"] * 4
    # (Each row's HTML, as the runtime builds it from the data, is its own, without the space
    # between its cells)
    assert [html for _, html in rows] == [whole[0], whole[1]] + [
        re.sub(r">\n\s*<", "><", tr) for tr in whole[2:]
    ]
    payload = payload_of(render_gti_html(gti, runtime="none"))
    assert payload is not None
    assert payload["rows"] == [2, 4]
    # (The stub's IDs, by the row's index; one `<tr>` tag for every row; each column's own values)
    assert set(payload["key"]) == {"prefix", "offset"}
    assert payload["tr"] == {"v": ["<tr>"]}
    assert payload["cells"][0]["html"] == {"v": ["r2", "r3", "r4", "r5"]}
    # (Without a stub, rows without IDs)
    plain = payload_of(render_gti_html(GTI(df).i_pagination(page_size=2), runtime="none"))
    assert plain is not None and plain["key"] is None
    assert len(plain["cells"]) == len(spec_of(GTI(df))["columns"])


@pytest.mark.parametrize("df", frames(DF))
def test_rows_past_the_first_page_hidden_if_the_data_cant_have_them(
    df, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setattr(_render, "MAX_ROWS", 2)
    paged = GTI(df, rowname_col="id").i_pagination(page_size=2)

    # Rows with details
    detailed = paged.i_row_details(lambda row: "More" if row["id"] in ("r3", "r5") else None)
    assert row_states(detailed) == ["shown"] * 2 + ["data", "hidden", "data", "hidden"]
    # Every row of a table with colors made again from the rows kept, which the runtime changes
    colored = paged.data_color(columns="y")
    assert row_states(colored) == ["shown"] * 2 + ["data"] * 4
    recolored = colored.i_cols_controls(columns="y", data_color="recompute")
    assert row_states(recolored) == ["shown"] * 2 + ["hidden"] * 4
    assert payload_of(render_gti_html(recolored, runtime="none")) is None
    # Rows with a group's label cell, as a column: its first row (b's rows are first)
    grouped = (
        GTI(df, rowname_col="id", groupname_col="grp")
        .tab_options(row_group_as_column=True)
        .i_pagination(page_size=3)
    )
    assert row_states(grouped) == ["shown"] * 3 + ["hidden", "data", "hidden"]


@pytest.mark.parametrize("df", frames(DF))
def test_rows_past_the_first_page_written_beside_the_page(
    df, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setattr(_render, "MAX_ROWS", 2)
    paged = GTI(df, rowname_col="id").i_pagination(page_size=2)
    inline = payload_of(render_gti_html(paged, runtime="none"))
    asset = paged.i_scale(rows="asset")

    asset.write_raw_html(tmp_path / "my table.html", make_page=True)
    assert sorted(path.name for path in tmp_path.iterdir()) == [
        "my table.gti.json",
        "my table.html",
    ]
    html = (tmp_path / "my table.html").read_text(encoding="utf-8")
    # (The element has only which rows they are, and where the rest is, by its URL)
    found = re.search(r'<script type="application/json" data-gti-rows ([^>]*)>(.*?)</script>', html)
    assert found is not None
    assert found.group(1) == 'data-gti-rows-src="my%20table.gti.json"'
    assert json.loads(found.group(2)) == {"rows": [2, 4]}
    assert json.loads((tmp_path / "my table.gti.json").read_text(encoding="utf-8")) == inline
    # (Its rows past the first page left out, as they are inline)
    assert html.count("<tr") == render_gti_html(paged).count("<tr")

    # Anywhere else, inline
    assert payload_of(asset.as_raw_html()) == inline
    # Without rows as data, the page alone
    small = GTI(df).i_pagination(page_size=10).i_scale(rows="asset")
    small.write_raw_html(tmp_path / "small.html")
    assert not (tmp_path / "small.gti.json").exists()
    assert payload_of((tmp_path / "small.html").read_text(encoding="utf-8")) is None
    assert "data-gti-rows-src=" not in (tmp_path / "small.html").read_text(encoding="utf-8")


def test_i_scale_rows_rejects_other_values():
    with pytest.raises(ValueError, match='`rows=` must be "inline" or "asset"'):
        GTI(DF).i_scale(rows="file")  # type: ignore[arg-type]


def test_polars_lazyframe_needs_polars_1_20(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(pl, "__version__", "1.19.0")
    with pytest.raises(ImportError, match="needs Polars 1.20 or later, not 1.19.0"):
        GTI(pl.DataFrame({"x": [1]}).lazy())


def test_polars_lazyframe_order_by_needs_polars_1_30(monkeypatch: pytest.MonkeyPatch):
    lf = pl.DataFrame({"x": [1]}).lazy()
    monkeypatch.setattr(pl, "__version__", "1.29.0")
    with pytest.raises(ImportError, match="`order_by=` .* needs Polars 1.30 or later, not 1.29.0"):
        GTI(lf, order_by="x")
    # (Without `order_by=`, Polars 1.20 does)
    GTI(lf)


@pytest.mark.parametrize("frame", [pd.DataFrame, pl.DataFrame, pa.Table.from_pydict])
@pytest.mark.parametrize("rowname_col", [None, "id"])
@pytest.mark.parametrize("page_size", [2, 3])
def test_off_page_rows_renders_only_first_page_and_template_rows(
    frame, rowname_col: str | None, page_size: int, monkeypatch: pytest.MonkeyPatch
):
    from great_tables import _utils_render_html

    data = frame(
        {
            "id": [f"r{i}" for i in range(10)],
            "x": [float(i) * 1.5 for i in range(10)],
            "g": ["a", "b", "c", "a", "b", "c", "a", "b", "c", "a"],
        }
    )
    gti = (
        GTI(data, id="t", rowname_col=rowname_col)
        .opt_row_striping()
        .i_pagination(page_size=page_size)
    )
    monkeypatch.setattr(_render, "MAX_ROWS", 2)

    rendered_rows = []
    orig_create_row = _utils_render_html._create_row_component_h

    def counted_row(*args, **kwargs):
        rendered_rows.append(1)
        return orig_create_row(*args, **kwargs)

    monkeypatch.setattr(_utils_render_html, "_create_row_component_h", counted_row)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", GTISizeWarning)
        direct_html = gti.as_raw_html(runtime="none")

    assert len(rendered_rows) == page_size + 2

    # Output must match the full-render + off_page_rows() fallback byte-for-byte
    monkeypatch.setattr(_render, "_direct_off_page_rows", lambda *a, **kw: None)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", GTISizeWarning)
        fallback_html = gti.as_raw_html(runtime="none")
    assert direct_html == fallback_html


def _render_with_row_count(gti: GTI, monkeypatch: pytest.MonkeyPatch) -> tuple[str, int]:
    from great_tables import _utils_render_html

    rendered_rows: list[int] = []
    orig_create_row = _utils_render_html._create_row_component_h

    def counted_row(*args, **kwargs):
        rendered_rows.append(1)
        return orig_create_row(*args, **kwargs)

    monkeypatch.setattr(_utils_render_html, "_create_row_component_h", counted_row)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", GTISizeWarning)
        html = gti.as_raw_html(runtime="none")
    monkeypatch.setattr(_utils_render_html, "_create_row_component_h", orig_create_row)
    return html, len(rendered_rows)


def _assert_same_as_full_render(gti: GTI, html: str, monkeypatch: pytest.MonkeyPatch) -> None:
    with monkeypatch.context() as m:
        m.setattr(_render, "_direct_off_page_rows", lambda *a, **kw: None)
        full, _ = _render_with_row_count(gti, m)
    assert html == full


@pytest.mark.parametrize("frame", [pd.DataFrame, pl.DataFrame, pa.Table.from_pydict])
@pytest.mark.parametrize("rowname_col", [None, "id"])
def test_off_page_rows_with_styles_are_not_rendered(
    frame, rowname_col: str | None, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setattr(_render, "MAX_ROWS", 2)
    data = frame(
        {
            "id": [f"r{i}" for i in range(12)],
            "x": [float(i % 5) for i in range(12)],
            "g": [f"g{i % 3}" for i in range(12)],
            "hidden": list(range(12)),
        }
    )
    gti = (
        GTI(data, id="t", rowname_col=rowname_col)
        .opt_row_striping()
        .cols_hide("hidden")
        .data_color(columns="x", palette=["white", "red"])
        .tab_style(style.text(weight="bold"), locations=loc.body(["x", "g"], rows=[1, 3, 8]))
        .tab_style(style.css('--note: "a&b"'), locations=loc.body(["g", "hidden"], rows=[7]))
        .i_pagination(page_size=3)
    )
    if rowname_col is not None:
        gti = gti.tab_style(style.fill("blue"), locations=loc.stub(rows=[0, 4])).tab_style(
            style.fill("gray"), locations=loc.stub(rows=[5], columns="id")
        )
    html, n_rows = _render_with_row_count(gti, monkeypatch)

    # (The first page, and two rows that the others' tags are made from)
    assert n_rows == 3 + 2
    _assert_same_as_full_render(gti, html, monkeypatch)
    payload = payload_of(html)
    assert payload is not None
    assert payload["rows"] == [3, 9]


def test_off_page_rows_leave_out_the_styles_of_a_former_stub(monkeypatch: pytest.MonkeyPatch):
    # (A style of the stub isn't its column's, once that's not the stub)
    monkeypatch.setattr(_render, "MAX_ROWS", 2)
    data = pd.DataFrame({"a": list("abcdef"), "b": list("uvwxyz")})
    gti = (
        GTI(data, id="t", rowname_col="a")
        .tab_style(style.fill("red"), locations=loc.stub(rows=[4], columns="a"))
        .tab_stub(rowname_col="b")
        .i_pagination(page_size=2)
    )
    html, n_rows = _render_with_row_count(gti, monkeypatch)
    assert n_rows == 2 + 2
    assert "background-color: red" not in html
    _assert_same_as_full_render(gti, html, monkeypatch)


def test_off_page_rows_fall_back_only_for_a_style_unsafe_in_a_tag(monkeypatch: pytest.MonkeyPatch):
    # (A `>` in a style ends its tag, as the payload's rows are read)
    monkeypatch.setattr(_render, "MAX_ROWS", 2)
    for css, expected in (("--a: 1", 2 + 2), ("--a: 1>0", 6)):
        gti = (
            GTI(pd.DataFrame({"x": list(range(6))}), id="t")
            .tab_style(style.css(css), locations=loc.body("x", rows=[4]))
            .i_pagination(page_size=2)
        )
        html, n_rows = _render_with_row_count(gti, monkeypatch)
        assert n_rows == expected
        _assert_same_as_full_render(gti, html, monkeypatch)


@pytest.mark.parametrize("rule", ["--a: 1", "--a: 1>0"])
def test_off_page_rows_make_a_stateful_style_value_once_per_cell_in_row_order(rule: str):
    class CountedFont(str):
        calls = 0

        def __format__(self, spec: str) -> str:
            self.calls += 1
            return f"Font{self.calls}"

    font = CountedFont("Font")
    gti = (
        GTI(pd.DataFrame({"x": list(range(3001))}), id="t")
        .tab_style(style.text(font=font), locations=loc.body("x"))
        .tab_style(style.css(rule), locations=loc.body("x", rows=[3000]))
        .i_pagination(page_size=2)
    )
    html = gti.as_raw_html(runtime="none")
    page = html[html.index("<tbody") : html.index("</tbody>")]
    assert re.findall(r"font-family: (\w+);", page)[:2] == ["Font1", "Font2"]
    assert font.calls == 3001


def test_off_page_rows_make_a_custom_style_once_per_cell_in_row_order(
    monkeypatch: pytest.MonkeyPatch,
):
    # (A class can't be assumed to be hashable)
    class Unhashable(type):
        __hash__ = None  # type: ignore[assignment]

    class CountedCss(style.css, metaclass=Unhashable):
        calls = 0

        def _to_html_style(self) -> str:
            self.calls += 1
            return f"--n: {self.calls};"

    def render() -> tuple[str, int]:
        css = CountedCss("")
        gti = (
            GTI(pd.DataFrame({"x": list(range(6)), "y": list(range(6))}), id="t")
            .tab_style(css, locations=loc.body(["x", "y"]))
            .i_pagination(page_size=2)
        )
        return gti.as_raw_html(runtime="none"), css.calls

    monkeypatch.setattr(_render, "MAX_ROWS", 2)
    html, calls = render()
    assert calls == 12
    monkeypatch.setattr(_render, "_direct_off_page_rows", lambda *a, **kw: None)
    assert (html, calls) == render()


@pytest.mark.parametrize(
    ("cell_style", "is_direct"),
    [
        (style.text(font=google_font("Fira Sans"), size="10px"), True),
        (style.text(font=["Fira Sans", google_font("Lato")], weight="bold"), True),
        (style.borders(sides=["top", "left"], color="red", weight=2), True),
        (style.borders(sides="all"), True),
        (style.fill(np.str_("red")), False),
        (style.text(font=google_font("a>b")), False),
        (style.borders(sides=np.str_("top")), False),
    ],
)
def test_off_page_rows_are_direct_only_for_plain_style_values(
    cell_style, is_direct: bool, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setattr(_render, "MAX_ROWS", 2)
    gti = (
        GTI(pd.DataFrame({"x": list(range(6))}), id="t")
        .tab_style(cell_style, locations=loc.body("x", rows=[1, 4]))
        .i_pagination(page_size=2)
    )
    html, n_rows = _render_with_row_count(gti, monkeypatch)
    assert n_rows == (2 + 2 if is_direct else 6)
    _assert_same_as_full_render(gti, html, monkeypatch)


def test_off_page_rows_falls_back_for_svg_ids_and_stub_id_collisions(
    monkeypatch: pytest.MonkeyPatch,
):
    from great_tables import gt as gt_mod

    monkeypatch.setattr(_render, "MAX_ROWS", 2)

    # Unescaped SVG with an id must trigger fallback so per-row SVG id rewriting runs
    svg_df = pd.DataFrame(
        {
            "id": [f"r{i}" for i in range(6)],
            "icon": ['<svg><defs><clipPath id="c"/></defs></svg>'] * 6,
        }
    )
    gti_svg = (
        GTI(svg_df, id="t", rowname_col="id")
        .fmt_passthrough(columns="icon", escape=False)
        .i_pagination(page_size=2)
    )
    html_svg_fast, n_svg_rows = _render_with_row_count(gti_svg, monkeypatch)
    assert n_svg_rows == 6
    svg_payload = payload_of(html_svg_fast)
    assert svg_payload is not None
    assert any('id="t-icon-2-c"' in cell for cell in svg_payload["cells"][1]["html"]["v"])
    with monkeypatch.context() as m:
        m.setattr(_render, "_direct_off_page_rows", lambda *a, **kw: None)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", GTISizeWarning)
            html_svg_fallback = gti_svg.as_raw_html(runtime="none")
    assert html_svg_fast == html_svg_fallback

    # Column colliding with stub row id (`t-stub-4`) must fall back and match byte-for-byte
    col_df = pd.DataFrame({"id": [f"r{i}" for i in range(6)], "stub-4": list(range(6))})
    gti_col = GTI(col_df, id="t", rowname_col="id").i_pagination(page_size=2)
    html_col_fast, n_col_rows = _render_with_row_count(gti_col, monkeypatch)
    assert n_col_rows == 6
    with monkeypatch.context() as m:
        m.setattr(_render, "_direct_off_page_rows", lambda *a, **kw: None)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", GTISizeWarning)
            html_col_fallback = gti_col.as_raw_html(runtime="none")
    assert html_col_fast == html_col_fallback

    # Substring collision on non-stub column id (`foo-stub-11`) must fall back so `headers`
    # on later rows (`stub-13 foo-stub-11`) is never corrupted to `stub-13 foo-stub-13`
    sub_df = pd.DataFrame({"id": [f"r{i}" for i in range(15)], "foo-stub-11": list(range(15))})
    gti_sub = GTI(sub_df, rowname_col="id").i_pagination(page_size=10)
    monkeypatch.setattr(gt_mod, "random_id", lambda: "fixed")
    html_sub_fast, n_sub_rows = _render_with_row_count(gti_sub, monkeypatch)
    assert n_sub_rows == 15
    with monkeypatch.context() as m:
        m.setattr(_render, "_direct_off_page_rows", lambda *a, **kw: None)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", GTISizeWarning)
            html_sub_fallback = gti_sub.as_raw_html(runtime="none")
    assert html_sub_fast == html_sub_fallback
    payload = payload_of(html_sub_fast)
    assert payload is not None
    col_tags = payload["cells"][1]["tag"]
    row_12_tag = col_tags["v"][col_tags["i"][2]] if "i" in col_tags else col_tags["v"][2]
    assert 'headers="\x00 foo-stub-11"' in row_12_tag


def test_off_page_rows_falls_back_for_nested_table_in_first_page(
    monkeypatch: pytest.MonkeyPatch,
):
    monkeypatch.setattr(_render, "MAX_ROWS", 2)
    nested = GT(pd.DataFrame({"a": list(range(10))}), id="inner").as_raw_html()
    df = pd.DataFrame(
        {
            "id": [f"r{i}" for i in range(15)],
            "content": [nested] + [f"row-{i}" for i in range(1, 15)],
        }
    )
    gti = (
        GTI(df, id="outer", rowname_col="id")
        .fmt_passthrough(columns="content", escape=False)
        .i_pagination(page_size=10)
    )
    html_fast, n_rows = _render_with_row_count(gti, monkeypatch)
    assert n_rows == 15
    with monkeypatch.context() as m:
        m.setattr(_render, "_direct_off_page_rows", lambda *a, **kw: None)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", GTISizeWarning)
            html_fallback = gti.as_raw_html(runtime="none")
    assert html_fast == html_fallback
    assert payload_of(html_fast) is None


def test_off_page_rows_falls_back_when_css_variables_disabled(
    monkeypatch: pytest.MonkeyPatch,
):
    from great_tables import quarto

    monkeypatch.setattr(_render, "MAX_ROWS", 2)
    monkeypatch.setenv("QUARTO_BIN_PATH", "/usr/bin/quarto")
    monkeypatch.delenv("QUARTO_EXECUTE_INFO", raising=False)
    monkeypatch.setattr(quarto, "_kernel_format", None)

    df = pd.DataFrame(
        {
            "id": [f"r{i}" for i in range(6)],
            "swatch": ['<span style="color: var(--_gt-text-dark);">hi</span>'] * 6,
        }
    )
    gti = (
        GTI(df, id="t", rowname_col="id")
        .fmt_passthrough(columns="swatch", escape=False)
        .i_pagination(page_size=2)
    )
    html_fast, n_rows = _render_with_row_count(gti, monkeypatch)
    assert n_rows == 6
    with monkeypatch.context() as m:
        m.setattr(_render, "_direct_off_page_rows", lambda *a, **kw: None)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", GTISizeWarning)
            html_fallback = gti.as_raw_html(runtime="none")
    assert html_fast == html_fallback
    payload = payload_of(html_fast)
    assert payload is not None
    off_page_html = payload["cells"][1]["html"]["v"]
    assert all("#333333" in cell and "var(--_gt-text-dark)" not in cell for cell in off_page_html)


@pytest.mark.parametrize(
    "slice_html",
    [
        "<table><tbody><tr><td>a</td></tr></tbody></table>",
        '<table><tbody class="gt_table_body"><tr><td>0</td></tr></tbody></table>',
        (
            '<table><tbody class="gt_table_body">'
            "<tr><td>0</td></tr><tr><td>1</td></tr>"
            '<tr><td>2</td></tr><tr class="alt"><td>3</td></tr>'
            "</tbody></table>"
        ),
        (
            '<table><tbody class="gt_table_body">\n'
            '  <tr>\n    <th id="a">0</th>\n    <td>0</td>\n  </tr>\n'
            '  <tr>\n    <th id="b">1</th>\n    <td>1</td>\n  </tr>\n'
            '  <tr>\n    <th id="alpha">2</th>\n    <td>2</td>\n  </tr>\n'
            '  <tr>\n    <th id="beta">3</th>\n    <td>3</td>\n  </tr>\n'
            "</tbody></table>"
        ),
    ],
)
def test_direct_off_page_rows_returns_none_on_unexpected_slice_html(
    monkeypatch: pytest.MonkeyPatch, slice_html: str
):
    from great_tables import GT
    from great_tables._gti._render import _build
    from great_tables._gti._spec import build_spec

    monkeypatch.setattr(_render, "MAX_ROWS", 2)
    df = pd.DataFrame({"id": [f"r{i}" for i in range(6)], "x": list(range(6))})
    gti = GTI(df, id="t", rowname_col="id").i_pagination(page_size=2)
    built = _build(gti)
    spec = build_spec(built)
    monkeypatch.setattr(GT, "_render_as_html", lambda self, *a, **kw: slice_html)
    assert _render._direct_off_page_rows(built, spec, all_important=False) is None
