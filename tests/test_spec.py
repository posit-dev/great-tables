"""Tables as specs: `GT.from_spec()`, `GT.to_spec()` and `spec_to_python()`."""

from __future__ import annotations

import datetime
import json
from decimal import Decimal

import narwhals as nw
import narwhals.selectors as ncs
import numpy as np
import pandas as pd
import polars as pl
import polars.selectors as cs
import pytest

from great_tables import (
    GT,
    GTI,
    exibble,
    from_column,
    google_font,
    html,
    loc,
    md,
    px,
    spec_to_python,
    stub,
    style,
)
from great_tables._spec import _METHODS, _described
from tests.utils import DataFrameConstructor

SALES = {
    "region": ["North", "South", "East", "West", "Central"],
    "zone": ["a", "a", "b", "b", "b"],
    "sales": [18450.5, 12980.0, None, 66210.75, 12980.0],
    "units": [120, 85, 23, 431, 85],
}


def spec(*calls: list, data: dict | None = None, **gt) -> dict:
    found = {"spec": "great_tables/1", "data": data or {"columns": SALES}}
    if gt:
        found["gt"] = gt
    return {**found, "calls": list(calls)}


def html_of(gt: GT) -> str:
    return gt.with_id("t").as_raw_html()


def test_the_methods_that_build_a_table():
    public = {name for name in dir(GT) if not name.startswith("_")}
    # (the methods that make something of a table, or that take a function, aren't calls)
    assert public - set(_METHODS) >= {
        "as_raw_html",
        "as_markdown",
        "from_markdown",
        "from_spec",
        "to_spec",
        "gtsave",
        "save",
        "pipe",
        "show",
    }
    assert {"tab_header", "fmt_number", "fmt_auto", "tab_style", "opt_stylize"} <= set(_METHODS)
    # (the methods keep their names, signatures and docstrings)
    assert GT.fmt_number.__name__ == "fmt_number"
    assert GT.fmt_number.__doc__ == _METHODS["fmt_number"].__doc__


def test_every_table_records_its_calls():
    gt = GT(exibble, rowname_col="row", locale="de").tab_header(title="T").fmt_number("num")
    recipe = gt._recipe
    assert recipe is not None
    assert recipe.gt_args == {"rowname_col": "row", "locale": "de"}
    assert [(call.name, call.args) for call in recipe.calls] == [
        ("tab_header", {"title": "T"}),
        ("fmt_number", {"columns": "num"}),
    ]
    assert repr(recipe) == "<Recipe (2 calls)>"
    # (a table's recipe isn't changed by the calls on the tables made from it)
    gt.cols_hide("char")
    assert len(gt._recipe.calls) == 2


def test_the_calls_a_method_makes_itself_arent_recorded():
    gt = GT(exibble).opt_stylize(style=2).cols_label(num="Number", char="Char")
    assert [call.name for call in gt._recipe.calls] == ["opt_stylize", "cols_label"]
    # (`**kwargs` are recorded as arguments)
    assert gt._recipe.calls[1].args == {"num": "Number", "char": "Char"}


def test_a_rotated_label_is_one_call_in_a_spec():
    # (`cols_label_rotate()` also styles the labels, which isn't a call of its own)
    gt = GT(exibble[["num"]]).cols_label_rotate(columns="num", dir="vertical-lr")
    assert gt.to_spec()["calls"] == [
        ["cols_label_rotate", {"columns": "num", "dir": "vertical-lr"}]
    ]


@pytest.mark.parametrize(
    "make",
    [
        lambda df: GT(df).tab_header(title=md("**Title**"), subtitle="Sub"),
        lambda df: (
            GT(df, rowname_col="row", groupname_col="group")
            .fmt_number(columns=["num", "currency"], decimals=1)
            .fmt_date(columns="date", date_style="iso")
            .tab_spanner(label="Values", columns=["num", "currency"])
            .tab_stubhead(label="Row")
        ),
        lambda df: (
            GT(df)
            .tab_style(
                style=[style.fill(color="lightblue"), style.text(weight="bold", size=px(14))],
                locations=[loc.body(columns="num", rows=[0, 2]), loc.column_labels()],
            )
            .tab_footnote("A note.", locations=loc.body(columns="char", rows=[1]))
            .tab_source_note(source_note=html("<b>Source</b>"))
            .opt_table_font(font=google_font("Lato"))
        ),
        lambda df: (
            GT(df, rowname_col="char")
            .cols_width(cases={stub: "100px", "num": px(80)})
            .opt_all_caps(locations=[loc.column_labels, loc.stub])
            .text_case_match(("apricot", "APRICOT"), locations=loc.stub())
            .data_color(columns="currency", palette=["white", "red"])
        ),
        lambda df: GT(df).tab_style(
            style=style.text(color=from_column("fctr", na_value="gray")), locations=loc.body()
        ),
        lambda df: (
            GT(df)
            .tab_footnote("No mark.", locations=None)
            .tab_footnote("With and without a mark.", locations=[None, loc.body("num", [0])])
            .text_case_match(("apricot", "APRICOT"), locations=None)
        ),
    ],
)
@pytest.mark.parametrize("df", [exibble, pl.from_pandas(exibble)], ids=["pandas", "polars"])
def test_a_table_reads_back_from_its_spec(make, df):
    gt = make(df)
    found = gt.to_spec(data=True)
    json.dumps(found)
    assert html_of(GT.from_spec(found, unsafe=True)) == html_of(gt)
    # (without its data, the spec makes the table from the same data)
    assert html_of(GT.from_spec(gt.to_spec(), data=df, unsafe=True)) == html_of(gt)
    # (and the Python code for the spec makes the same table)
    names: dict = {}
    exec(spec_to_python(gt.to_spec()).replace("data = ...", "data = df"), {"df": df}, names)
    assert html_of(names["gt_tbl"]) == html_of(gt)


def test_to_spec_writes_values_as_a_spec_has_them():
    gt = (
        GT(exibble, rowname_col="char", auto_align=False)
        .tab_header(title=md("**T**"), subtitle=html("<i>s</i>"))
        .cols_width(cases={stub(1): px(100)})
        .tab_style(style=style.fill(color=from_column("fctr")), locations=loc.body())
        .tab_options(table_width="80%")
    )
    assert gt.to_spec() == {
        "spec": "great_tables/1",
        "gt": {"rowname_col": "char", "auto_align": False},
        "calls": [
            ["tab_header", {"title": {"md": "**T**"}, "subtitle": {"html": "<i>s</i>"}}],
            ["cols_width", {"cases": {"stub(1)": "100px"}}],
            [
                "tab_style",
                {
                    "style": {"fill": {"color": {"from_column": "fctr"}}},
                    "locations": {"body": {}},
                },
            ],
            ["tab_options", {"table_width": "80%"}],
        ],
    }


def test_to_spec_writes_the_data_as_json():
    data = pl.DataFrame(
        {
            "d": [datetime.date(2024, 5, 1), None],
            "t": [datetime.datetime(2024, 5, 1, 9, 30), None],
            "x": [1.5, float("nan")],
            "n": [1, None],
        }
    )
    assert GT(data).to_spec(data=True)["data"] == {
        "columns": {
            "d": ["2024-05-01", None],
            "t": ["2024-05-01T09:30:00", None],
            "x": [1.5, None],
            "n": [1, None],
        }
    }
    # (a table made from a spec has its data written as the spec gave them)
    found = spec(data={"dataset": "exibble"})
    assert GT.from_spec(found).to_spec(data=True)["data"] == {"dataset": "exibble"}


@pytest.mark.parametrize("where", [["x", "in", [2.675]], ["x", "==", 2.675]])
def test_decimals_stay_decimals(where: list):
    values = [Decimal("1.005"), Decimal("2.675"), None]
    labels = ["A", "B", "C"]
    df = pl.DataFrame({"item": labels, "x": values})
    found = GT(df).to_spec(data=True)
    tagged = [{"$decimal": "1.005"}, {"$decimal": "2.675"}, None]
    assert found["data"] == {"typed_columns": {"item": labels, "x": tagged}}
    found["calls"] = [["fmt_number", {"columns": "x", "rows": {"where": where}}]]
    found = json.loads(json.dumps(found))
    names: dict = {}
    code = spec_to_python(found)
    assert "rows=[1]" in code
    exec(code, names)
    expected = html_of(GT(df).fmt_number("x", rows=[1]))
    for gt in (GT.from_spec(found), names["gt_tbl"]):
        # (`repr()`, since a float can be equal to a decimal)
        assert repr(gt._tbl_data["x"].to_list()) == repr(values)
        assert html_of(gt) == expected
    assert GT.from_spec(found).to_spec(data=True) == found


def test_decimal_membership_keeps_neighboring_integers_distinct():
    n = 2**53
    df = pl.DataFrame({"x": [Decimal(n), Decimal(n + 1)]})
    found = GT(df).to_spec(data=True)
    found["calls"] = [["fmt_number", {"columns": "x", "rows": {"where": ["x", "in", [n + 1]]}}]]
    names: dict = {}
    exec(spec_to_python(found), names)
    assert (
        html_of(names["gt_tbl"])
        == html_of(GT.from_spec(found))
        == html_of(GT(df).fmt_number("x", rows=[1]))
    )


def test_decimal_column_needs_room_for_the_shared_scale():
    values = [Decimal("9" * 38), Decimal("0.1")]
    found = GT(pd.DataFrame({"x": values})).to_spec(data=True)
    assert found["data"]["columns"]["x"] == list(map(float, values))
    with pytest.raises(ValueError, match="more than 38"):
        GT.from_spec(spec(data={"typed_columns": {"x": [{"$decimal": str(x)} for x in values]}}))


@pytest.mark.parametrize(
    "values", [[Decimal("1.5"), 2.25], [Decimal("Infinity")], [Decimal("1E+50")]]
)
def test_decimals_that_polars_cant_hold_are_written_as_floats(values: list):
    df = pd.DataFrame({"x": pd.Series(values, dtype="object")})
    found = GT(df).to_spec(data=True)
    assert repr(found["data"]["columns"]["x"]) == repr([float(x) for x in values])
    GT.from_spec(found)


@pytest.mark.parametrize("value", [{"$decimal": "abc"}, {"$decimal": "NaN"}, {"$decimal": 1.5}])
def test_a_decimal_that_cant_be_read_says_why(value: dict):
    with pytest.raises(ValueError, match=r"`data.typed_columns.x\[0\]` must be a decimal"):
        GT.from_spec(spec(data={"typed_columns": {"x": [value]}}))


@pytest.mark.parametrize(
    "data",
    [
        {"columns": {"x": [{"$decimal": "2.675"}]}},
        {"records": [{"x": {"$decimal": "2.675"}}]},
    ],
)
def test_untyped_data_keeps_objects_that_look_like_decimals(data: dict):
    found = spec(data=data)
    names: dict = {}
    exec(spec_to_python(found), names)
    for gt in (GT.from_spec(found), names["gt_tbl"]):
        assert gt._tbl_data["x"].to_list() == [{"$decimal": "2.675"}]
    assert GT.from_spec(found).to_spec(data=True)["data"] == data


def test_data_color_dates():
    # (A spec has dates as text, which `data_color()` reads)
    df = pl.DataFrame({"d": [datetime.date(2024, 1, 1), None, datetime.date(2024, 6, 1)]})
    gt = GT(df).data_color(
        domain=[datetime.date(2024, 1, 1), datetime.date(2025, 1, 1)],
        midpoint=datetime.date(2024, 3, 1),
    )
    found = json.loads(json.dumps(gt.to_spec()))
    assert found["calls"] == [
        ["data_color", {"domain": ["2024-01-01", "2025-01-01"], "midpoint": "2024-03-01"}]
    ]
    assert html_of(GT.from_spec(found, data=df)) == html_of(gt)


def test_to_spec_writes_numpy_values_as_python_has_them():
    df = pd.DataFrame({"x": [1.5, 2.5], "o": pd.Series([np.float64(0.5), "a"], dtype="object")})
    gt = (
        GT(df)
        .data_color(columns="x", palette=["white", "red"], domain=[df["x"].min(), df["x"].max()])
        .fmt_number(columns="x", rows=np.array([0, 1]))
        .tab_style(style=style.fill("gray"), locations=loc.body("x", rows=[np.int64(1)]))
    )
    found = gt.to_spec(data=True)
    # (`repr()`, since a NumPy float is equal to the Python one)
    assert repr(found["data"]) == "{'columns': {'x': [1.5, 2.5], 'o': [0.5, 'a']}}"
    assert repr(found["calls"][0][1]["domain"]) == "[1.5, 2.5]"
    assert repr(found["calls"][1][1]["rows"]) == "[0, 1]"
    assert html_of(GT.from_spec(found, data=df)) == html_of(gt)
    names: dict = {}
    exec(spec_to_python(gt.to_spec()).replace("data = ...", "data = df"), {"df": df}, names)
    assert html_of(names["gt_tbl"]) == html_of(gt)


def test_a_spec_reads_back_as_it_was():
    found = spec(
        ["fmt_number", {"columns": {"starts_with": "s"}, "rows": {"top_n": ["sales", 2]}}],
        ["tab_style", {"style": {"fill": {"color": "gray"}}, "locations": "body"}],
        rowname_col="region",
    )
    assert GT.from_spec(found).to_spec(data=True) == found
    assert GT.from_spec(json.dumps(found)).to_spec(data=True) == found


@pytest.mark.parametrize(
    ("make", "match"),
    [
        (lambda gt: gt.fmt(columns="num", fns=str), r"`fns` of `fmt\(\)` \(call 0\) is a function"),
        (
            lambda gt: gt.fmt_number(columns="num", rows=pl.col("num") > 1),
            r"`rows` of `fmt_number\(\)` \(call 0\) is a Polars expression",
        ),
        (lambda gt: gt.fmt_number(columns=cs.numeric()), "is a Polars selector"),
        (lambda gt: gt.fmt_number(columns=ncs.numeric()), "is a Narwhals selector"),
        (
            lambda gt: gt.fmt_number(columns="num", rows=nw.col("num") > 1),
            r"`rows` of `fmt_number\(\)` \(call 0\) is a Narwhals expression",
        ),
        (
            lambda gt: gt.tab_style(style.fill("red"), loc.body(rows=pl.col("num") > 1)),
            r"`locations` of `tab_style\(\)` \(call 0\) is a Polars expression",
        ),
        (
            lambda gt: gt.tab_style(style.fill("red"), loc.body(rows=nw.col("num") > 1)),
            r"`locations` of `tab_style\(\)` \(call 0\) is a Narwhals expression",
        ),
        (
            lambda gt: gt.tab_footnote("a", loc.column_labels(columns=cs.numeric())),
            r"`locations` of `tab_footnote\(\)` \(call 0\) is a Polars selector",
        ),
        (
            lambda gt: gt.tab_style(
                style=style.fill(color=from_column("fctr", fn=str.upper)), locations=loc.body()
            ),
            "has a `fn=` function",
        ),
    ],
)
def test_a_spec_cant_hold_functions(make, match):
    with pytest.raises(ValueError, match=match):
        make(GT(pl.from_pandas(exibble))).to_spec()


def test_narwhals_values_are_described_by_kind():
    import narwhals.stable.v2 as nw2
    import narwhals.stable.v2.selectors as ncs2

    assert _described(nw.col("x") > 1) == _described(nw2.col("x")) == "a Narwhals expression"
    assert _described(ncs.numeric()) == _described(ncs2.numeric()) == "a Narwhals selector"


def test_a_gti_has_no_spec():
    with pytest.raises(ValueError, match="GTI table's interactive settings"):
        GTI(exibble).to_spec()


def test_the_kinds_of_data():
    by_columns = GT.from_spec(spec())
    assert by_columns._tbl_data["sales"].to_list() == SALES["sales"]

    records = [{"a": 1, "b": "x"}, {"a": 2}, {"b": "z", "c": True}]
    by_records = GT.from_spec(spec(data={"records": records}))._tbl_data
    assert by_records.columns == ["a", "b", "c"]
    assert by_records["b"].to_list() == ["x", None, "z"]

    assert GT.from_spec(spec(data={"dataset": "towny"}))._tbl_data.shape[0] == 414

    df = pd.DataFrame({"q": [1, 2]})
    assert GT.from_spec(spec(), data=df)._tbl_data is df
    with pytest.raises(ValueError, match=r"has no `data`, so the table's data must be given"):
        GT.from_spec({"spec": "great_tables/1"})


@pytest.mark.parametrize(
    ("values", "expected"),
    [
        ([1, 2.5, None], [1.0, 2.5, None]),
        ([[1, 2], None, [2.5], []], [[1.0, 2.0], None, [2.5], []]),
        (
            [{"x": [1, 2], "y": [3, 4]}, {"x": [3, 4], "y": [0.5, None]}],
            [{"x": [1, 2], "y": [3.0, 4.0]}, {"x": [3, 4], "y": [0.5, None]}],
        ),
        ([1, 2, None], [1, 2, None]),
        ([True, None], [True, None]),
        ([None, None], [None, None]),
        ([[], None], [[], None]),
        ([], []),
    ],
)
def test_whole_numbers_and_floats_in_a_column(values, expected):
    found = spec(data={"columns": {"v": values}})
    gt = GT.from_spec(found)
    assert repr(gt._tbl_data["v"].to_list()) == repr(expected)
    # (`to_spec()` writes the data as they were given)
    assert repr(gt.to_spec(data=True)["data"]) == repr(found["data"])
    names: dict = {}
    exec(spec_to_python(found), names)
    assert repr(names["data"]["v"].to_list()) == repr(expected)


@pytest.mark.parametrize("op", ["in", "not in"])
@pytest.mark.parametrize("targets", [[12980, 66210.75], [12980, 1], [12980.0], []])
def test_whole_numbers_among_the_values_of_a_condition(op, targets):
    found = spec(["fmt_integer", {"columns": "sales", "rows": {"where": ["sales", op, targets]}}])
    names: dict = {}
    exec(spec_to_python(found), names)
    assert html_of(names["gt_tbl"]) == html_of(GT.from_spec(found))


@pytest.mark.parametrize("op", ["in", "not in"])
@pytest.mark.parametrize("targets", [[85, 120.5], [85.0], [120.5], [85, 120.0, "x"]])
def test_floats_among_the_values_of_a_condition_on_whole_numbers(op, targets):
    found = spec(["fmt_integer", {"columns": "units", "rows": {"where": ["units", op, targets]}}])
    if "x" in targets:
        # (the error names the value where it was given)
        with pytest.raises(ValueError, match=r"where\[2\]\[2\]"):
            spec_to_python(found)
        return
    names: dict = {}
    exec(spec_to_python(found), names)
    assert html_of(names["gt_tbl"]) == html_of(GT.from_spec(found))


def test_a_whole_number_too_large_for_a_float():
    found = spec(data={"columns": {"v": [10**400, 1.5]}})
    with pytest.raises(ValueError, match=r"`data.columns` can't be made a DataFrame"):
        GT.from_spec(found)


def test_files_are_read_only_with_paths(tmp_path):
    path = tmp_path / "sales.csv"
    pl.DataFrame(SALES).write_csv(path)
    found = spec(data={"path": str(path)})
    with pytest.raises(ValueError, match=r"`data.path` names a file, which is only read with"):
        GT.from_spec(found)
    assert GT.from_spec(found, paths=True)._tbl_data["units"].to_list() == SALES["units"]

    path = tmp_path / "sales.parquet"
    pl.DataFrame(SALES).write_parquet(path)
    gt = GT.from_spec(spec(data={"path": str(path)}), paths=True)
    assert gt._tbl_data["region"].to_list() == SALES["region"]


@pytest.mark.parametrize(
    ("rows", "expected"),
    [
        ({"where": ["sales", ">", 13000]}, [0, 3]),
        # (a missing value never matches, not even `!=`)
        ({"where": ["sales", "!=", 18450.5]}, [1, 3, 4]),
        ({"where": [["units", ">=", 85], ["zone", "==", "b"]]}, [3, 4]),
        ({"where": ["region", "in", ["East", "West"]]}, [2, 3]),
        ({"where": ["region", "not in", ["East", "West"]]}, [0, 1, 4]),
        # (of equal values, the first rows are chosen)
        ({"top_n": ["units", 2]}, [0, 3]),
        ({"bottom_n": ["sales", 2]}, [1, 4]),
        ({"bottom_n": ["units", 3]}, [1, 2, 4]),
        ({"top_n": ["sales", 10]}, [0, 1, 3, 4]),
    ],
)
@pytest.mark.parametrize("frame", [pd.DataFrame, pl.DataFrame])
def test_rows_chosen_by_their_values(rows, expected, frame):
    fill = {"fill": {"color": "gray"}}
    found = spec(["tab_style", {"style": fill, "locations": {"body": {"rows": rows}}}])
    gt = GT.from_spec(found, data=frame(SALES))
    assert sorted({info.rownum for info in gt._styles}) == expected


@pytest.mark.parametrize(
    ("op", "target", "rows"),
    [
        ("==", 19.99, [0]),
        ("!=", 19.99, [1, 2]),
        ("<=", 19.99, [0, 1]),
        (">", 19.99, [2]),
        ("in", [19.99, 25], [0, 2]),
        ("not in", [19.99], [1, 2]),
    ],
)
def test_where_compares_decimals_with_numbers_as_written(
    frame_constructor: DataFrameConstructor, op: str, target: object, rows: list[int]
):
    df = frame_constructor({"price": [Decimal("19.99"), Decimal("4.50"), Decimal("25.00"), None]})
    where = {"where": ["price", op, target]}
    found = spec(["fmt_number", {"columns": "price", "rows": where}])
    assert GT.from_spec(found, data=df)._formats[0].cells.rows == rows


def test_dates_are_compared_as_dates(monkeypatch):
    data = pl.DataFrame(
        {
            "d": [datetime.date(2024, m, 1) for m in (1, 5, 9)],
            "t": [datetime.datetime(2024, m, 1, 9) for m in (1, 5, 9)],
        }
    )
    found = spec(["fmt_date", {"columns": "d", "rows": {"where": ["d", ">=", "2024-05-01"]}}])
    assert GT.from_spec(found, data=data)._formats[0].cells.rows == [1, 2]

    # Supply a dataset with typed dates so the generated code needs the datetime import.
    monkeypatch.setattr("great_tables.data.load_dataset", lambda name, tbl_type: data)
    names: dict = {}
    exec(spec_to_python({**found, "data": {"dataset": "exibble"}}), names)
    assert names["gt_tbl"]._formats[0].cells.rows == [1, 2]

    found = spec(["fmt_date", {"columns": "d", "rows": {"where": ["t", "<", "2024-05-01T09"]}}])
    assert GT.from_spec(found, data=data)._formats[0].cells.rows == [0]
    with pytest.raises(ValueError, match=r"where\[2\]` must be a date \(like"):
        found = spec(["fmt_date", {"columns": "d", "rows": {"where": ["d", ">", "May"]}}])
        GT.from_spec(found, data=data)


def test_columns_chosen_by_their_names():
    data = pl.DataFrame({"a_x": [1.5], "a_y": [2.5], "b_x": [3.5], "stub_col": [4.5]})
    for columns, expected in [
        ({"starts_with": "a_"}, ["a_x", "a_y"]),
        ({"ends_with": ["_x", "_col"]}, ["a_x", "b_x", "stub_col"]),
        ({"contains": "_y"}, ["a_y"]),
        ({"matches": "^[ab]_[xy]$"}, ["a_x", "a_y", "b_x"]),
    ]:
        found = spec(["cols_hide", {"columns": columns}])
        gt = GT.from_spec(found, data=data)
        assert [col.var for col in gt._boxhead if not col.visible] == expected


@pytest.mark.parametrize(
    ("calls", "match"),
    [
        (
            [["fmt_numbr", {}]],
            r"`calls\[0\]\[0\]` has an unknown method: 'fmt_numbr'. Did you mean 'fmt_number'\? "
            r"It can be any GT method that builds a table",
        ),
        (
            [["as_raw_html", {}]],
            r"`calls\[0\]\[0\]` is `as_raw_html\(\)`, which isn't a method that builds a table",
        ),
        (
            [["fmt", {"columns": "sales", "fns": "str"}]],
            r"`calls\[0\]\[1\].fns` is for a function \(`fmt\(fns=\)` takes one\)",
        ),
        (
            [["summary_rows", {"fmt": "str"}]],
            r"`calls\[0\]\[1\].fmt` is for a function \(`summary_rows\(fmt=\)` takes one\)",
        ),
        (
            [["grand_summary_rows", {"fmt": "str"}]],
            r"`calls\[0\]\[1\].fmt` is for a function \(`grand_summary_rows\(fmt=\)` takes one\)",
        ),
        (
            [["tab_style", {"style": "text", "locations": {"body": {"mask": "x"}}}]],
            r"`calls\[0\]\[1\].locations.body.mask` is for a Polars or Narwhals expression",
        ),
        ([["summary_rows", {}]], r"`summary_rows\(\)` needs a function \(for its `fns=`\)"),
        ([["text_case_when", {}]], r"`text_case_when\(\)` needs functions \(for its `\*cases`\)"),
        ([["tab_header", {}]], r"`calls\[0\]\[1\]` needs a `title` argument for `tab_header\(\)`"),
        (
            [["fmt_date", {"columns": "sales", "date_style": "isoo"}]],
            r"`calls\[0\]\[1\].date_style` has an unknown value: 'isoo'. Did you mean 'iso'\?",
        ),
        (
            [
                [
                    "tab_style",
                    {"style": {"borders": {"sides": ["top", "botom"]}}, "locations": "body"},
                ]
            ],
            r"`calls\[0\]\[1\].style.borders.sides\[1\]` has an unknown value: 'botom'",
        ),
        (
            [["fmt_number", {"columns": "sales", "rows": {"where": ["sale", ">", 1]}}]],
            r"`calls\[0\]\[1\].rows.where\[0\]` has an unknown column: 'sale'. Did you mean",
        ),
        (
            [["fmt_number", {"columns": "sales", "rows": {"where": ["sales", "=>", 1]}}]],
            r"rows.where\[1\]` has an unknown operator: '=>'. Did you mean '>'\?",
        ),
        (
            [["fmt_number", {"columns": "sales", "rows": {"where": ["sales", ">", "1"]}}]],
            r"rows.where\[2\]` must be a number, as the values of the `sales` column are",
        ),
        (
            [["fmt_number", {"columns": "sales", "rows": {"where": ["region", "in", "East"]}}]],
            r"rows.where\[2\]` must be a list of values, for `in`",
        ),
        (
            [["fmt_number", {"columns": "sales", "rows": {"where": ["sales"]}}]],
            r"rows.where` must be a condition, `\[column, operator, value\]`",
        ),
        (
            [["fmt_number", {"columns": "sales", "rows": {"top_n": ["sales", -1]}}]],
            r"rows.top_n` must be `\[column, n\]`",
        ),
        (
            [["fmt_number", {"columns": "sales", "rows": {"first": 2}}]],
            r"rows` must be row positions \(from 0\), or rows chosen by their values, with",
        ),
        (
            [
                [
                    "tab_style",
                    {"style": "text", "locations": {"row_groups": {"rows": {"top_n": ["s", 1]}}}},
                ]
            ],
            r"chooses rows by their values, but `loc.row_groups\(rows=\)` takes row groups",
        ),
        (
            [["cols_hide", {"columns": {"begins_with": "s"}}]],
            r"`calls\[0\]\[1\].columns` must be column names, or columns chosen by their names",
        ),
        ([["cols_hide", {"columns": {"matches": "("}}]], r"isn't a regular expression"),
        (
            [["tab_header", {"title": {"md": 1}}]],
            r'`calls\[0\]\[1\].title` must be `{"md": text}`, with text as a string',
        ),
        (
            [["tab_options", {"table_width": {"px": "10"}}]],
            r'`calls\[0\]\[1\].table_width` must be `{"px": number}`',
        ),
        (
            [["opt_all_caps", {"locations": {"stub": {"rows": [0]}}}]],
            r"must be a kind of location, given by its name alone",
        ),
        (
            [["tab_spanner", {"label": "S", "columns": ["zz"]}]],
            r"`calls\[0\]` \(`tab_spanner\(\)`\) failed: .*'zz'",
        ),
    ],
)
def test_a_spec_that_cant_be_followed_says_why(calls, match):
    with pytest.raises(ValueError, match=match):
        GT.from_spec(spec(*calls))
    # (`spec_to_python()` checks the spec the same way, but for what only the table can check)
    if "failed" not in match:
        with pytest.raises(ValueError, match=match):
            spec_to_python(spec(*calls))


@pytest.mark.parametrize(
    ("found", "match"),
    [
        ([], r"The spec must be a JSON object"),
        ({"spec": "great_tables/1", "cals": []}, r"unknown key: 'cals'. Did you mean 'calls'\?"),
        ({"calls": []}, r'The spec needs a `"spec": "great_tables/1"` key'),
        ({"spec": "great_tables/9"}, r"is for 'great_tables/9', but this version"),
        ({**spec(), "gt": {"rowname": "region"}}, r"`gt` has an unknown argument: 'rowname'"),
        ({**spec(), "data": {"rows": []}}, r"`data` has an unknown kind of data: 'rows'"),
        ({**spec(), "data": {"dataset": "exible"}}, r"unknown dataset: 'exible'. Did you mean"),
        ({**spec(), "data": {"columns": {"a": [1], "b": [1, 2]}}}, r"columns of different lengths"),
        ({**spec(), "data": {"path": "x.xlsx"}}, r"must be a file ending in one of `.csv`"),
        ({**spec(), "gt": {"rowname_col": "nope"}}, r"The spec's `gt` \(`GT\(\)`\) failed"),
        ('{"spec": ', r"The spec isn't valid JSON"),
    ],
)
def test_a_spec_with_the_wrong_shape_says_why(found, match):
    with pytest.raises(ValueError, match=match):
        GT.from_spec(found)


def test_html_is_read_only_when_unsafe():
    found = spec(["tab_header", {"title": {"html": "<b>T</b>"}}])
    with pytest.raises(ValueError, match=r"`calls\[0\]\[1\].title` is HTML"):
        GT.from_spec(found)
    assert "<b>T</b>" in GT.from_spec(found, unsafe=True).as_raw_html()


SPECS = [
    spec(),
    spec(
        ["tab_header", {"title": {"md": "**Sales**"}, "subtitle": "By region"}],
        ["fmt_currency", {"columns": "sales", "rows": {"where": ["sales", ">", 13000]}}],
        ["fmt_integer", {"columns": {"ends_with": "its"}, "rows": {"bottom_n": ["units", 2]}}],
        [
            "tab_style",
            {
                "style": [{"text": {"weight": "bold"}}, {"fill": {"color": "lightyellow"}}],
                "locations": [
                    {"body": {"rows": {"top_n": ["units", 1]}}},
                    {"body": {"rows": {"where": [["zone", "in", ["b"]], ["units", "<", 100]]}}},
                ],
            },
        ],
        ["cols_label", {"sales": {"md": "*Sales*"}, "units": "Units"}],
        ["cols_width", {"cases": {"stub()": {"px": 120}}}],
        ["tab_options", {"table_width": {"pct": 90}}],
        ["opt_table_font", {"font": {"google_font": "Lato"}}],
        rowname_col="region",
        groupname_col="zone",
    ),
    spec(
        ["fmt_number", {"columns": "num", "rows": {"where": ["char", "not in", ["banana"]]}}],
        ["text_case_match", {"cases": [[["apricot", "banana"], "fruit"]], "replace": "all"}],
        ["opt_all_caps", {"locations": ["column_labels", "stub"]}],
        ["data_color", {"columns": "currency", "palette": ["white", "orange"]}],
        data={"dataset": "exibble"},
        rowname_col="char",
    ),
]


@pytest.mark.parametrize("found", SPECS)
def test_spec_to_python_makes_the_same_table(found):
    code = spec_to_python(found)
    assert all(len(line) <= 99 for line in code.splitlines() if not line.startswith("        "))
    names: dict = {}
    exec(code, names)
    assert html_of(names["gt_tbl"]) == html_of(GT.from_spec(found))


def test_spec_to_python():
    found = spec(
        ["tab_header", {"title": {"md": "**Sales**"}}],
        ["fmt_number", {"columns": {"starts_with": ["s", "u"]}, "rows": {"top_n": ["sales", 2]}}],
        ["cols_label", {"sales": "Sales", "my units": "Units"}],
        rowname_col="region",
    )
    assert spec_to_python(found) == (
        "import polars as pl\n"
        "import polars.selectors as cs\n"
        "from great_tables import GT, md\n"
        "\n"
        "data = pl.DataFrame(\n"
        "    {\n"
        '        "region": ["North", "South", "East", "West", "Central"],\n'
        '        "zone": ["a", "a", "b", "b", "b"],\n'
        '        "sales": [18450.5, 12980.0, None, 66210.75, 12980.0],\n'
        '        "units": [120, 85, 23, 431, 85],\n'
        "    }\n"
        ")\n"
        "\n"
        "gt_tbl = (\n"
        '    GT(data, rowname_col="region")\n'
        '    .tab_header(title=md("**Sales**"))\n'
        "    .fmt_number(\n"
        '        columns=cs.starts_with("s", "u"),\n'
        '        rows=pl.col("sales").rank("ordinal", descending=True) <= 2,\n'
        "    )\n"
        '    .cols_label(sales="Sales", **{"my units": "Units"})\n'
        ")\n"
        "\n"
        "gt_tbl\n"
    )


def test_spec_to_python_without_data():
    code = spec_to_python({"spec": "great_tables/1", "data": {"path": "s.tsv"}})
    assert 'data = pl.read_csv("s.tsv", separator="\\t")' in code
    code = spec_to_python({"spec": "great_tables/1", "calls": [["tab_header", {"title": "T"}]]})
    assert "data = ...  # (the spec has no data" in code
    assert 'gt_tbl = (\n    GT(data)\n    .tab_header(title="T")\n)' in code


def test_a_directive_can_make_any_call():
    directive = {
        "spec": "great_tables/1",
        "calls": [
            [
                "fmt_number",
                {"columns": "Price", "decimals": 1, "rows": {"where": ["Price", ">", 5]}},
            ],
            ["opt_stylize", {"style": 3}],
        ],
    }
    table = "| Plan | Price |\n|---|--:|\n| A | 0 |\n| B | 12 |\n"
    text = f"<!-- gt: {json.dumps(directive)} -->\n{table}"
    gt = GT.from_markdown(text)
    assert gt._formats[-1].cells.rows == [1]
    directive["calls"][1][1]["colour"] = "pink"
    with pytest.raises(ValueError, match=r"`calls\[1\]\[1\].colour` has an unknown argument of"):
        GT.from_markdown(f"<!-- gt: {json.dumps(directive)} -->\n{table}")
