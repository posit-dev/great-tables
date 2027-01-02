"""`GT.from_markdown()`: a table from Markdown, following its `<!-- gt: ... -->` directive."""

from __future__ import annotations

import json

import polars as pl
import pytest
from multimark import extract_tables

from great_tables import GT, exibble, loc, md, style
from tests.test_markdown import plans

PLANS = """\
The two plans compare like this:

| Plan    | Price | Storage |
|:--------|------:|--------:|
| Free    |     0 |    5 GB |
| **Pro** |    12 |  100 GB |
"""

TEAMS = """\
| Team     | W | L |
|----------|--:|--:|
| **East** |   |   |
| Ants     | 3 | 1 |
| Bees     | 2 | 2 |
| **West** |   |   |
| Cats     | 1 | 3 |
"""


def with_directive(text: str, **directive: object) -> str:
    return f"<!-- gt: {json.dumps({'spec': 'great_tables/1', **directive})} -->\n{text}"


def test_a_table_without_a_directive_is_read_as_it_is():
    tbl = GT.from_markdown(PLANS)
    (table,) = extract_tables(PLANS)
    assert tbl.as_markdown() == table.to_gt().as_markdown()
    assert tbl._tbl_data.columns == ["Plan", "Price", "Storage"]
    assert tbl._tbl_data["Price"].to_list() == [0, 12]


def test_a_model_written_directive():
    text = with_directive(
        PLANS.split("\n\n")[1],
        columns=["plan", "price", "storage"],
        gt={"rowname_col": "plan"},
        calls=[
            ["tab_header", {"title": "Our Plans", "subtitle": {"md": "Prices are *monthly*"}}],
            ["tab_stubhead", {"label": "Plan"}],
            ["cols_label", {"cases": {"price": "Price", "storage": {"md": "**Storage**"}}}],
            ["fmt_currency", {"columns": "price"}],
            [
                "tab_footnote",
                {
                    "footnote": "For a year's plan.",
                    "locations": {"body": {"columns": ["price"], "rows": [1]}},
                },
            ],
            ["tab_style", {"style": [{"text": {"weight": "bold"}}], "locations": "title"}],
            ["tab_source_note", {"source_note": "Source: our site"}],
        ],
    )
    assert GT.from_markdown(text).as_markdown() == (
        "**Our Plans**\n"
        "\n"
        "*Prices are monthly*\n"
        "\n"
        "| Plan    |   Price | **Storage** |\n"
        "| :------ | ------: | ----------: |\n"
        "| Free    |   $0.00 |        5 GB |\n"
        "| **Pro** | ¹$12.00 |      100 GB |\n"
        "\n"
        "¹ For a year's plan.\n"
        "\n"
        "Source: our site"
    )


def test_a_directive_after_the_table():
    text = (
        PLANS
        + '\n<!-- gt: {"spec": "great_tables/1", "calls": [["tab_header", {"title": "T"}]]} -->\n'
    )
    assert GT.from_markdown(text)._heading.title == "T"


def test_groups_from_bold_rows_and_positions():
    for groups in ["bold-rows", [0, 3]]:
        tbl = GT.from_markdown(with_directive(TEAMS, groups=groups, gt={"rowname_col": "Team"}))
        assert tbl._tbl_data.columns == ["group", "Team", "W", "L"]
        assert tbl._tbl_data["group"].to_list() == ["East", "East", "West"]
        assert tbl._boxhead._get_row_group_column().var == "group"  # type: ignore[union-attr]
        assert tbl.as_markdown() == (
            "|          |   W |   L |\n"
            "| :------- | --: | --: |\n"
            "| **East** |     |     |\n"
            "| Ants     |   3 |   1 |\n"
            "| Bees     |   2 |   2 |\n"
            "| **West** |     |     |\n"
            "| Cats     |   1 |   3 |"
        )


def test_groups_are_named_by_groupname_col():
    text = with_directive(TEAMS, groups="bold-rows", gt={"groupname_col": "region"})
    assert GT.from_markdown(text)._tbl_data.columns == ["region", "Team", "W", "L"]
    # (A column named "group" leaves the name to the group column)
    text = with_directive(TEAMS, columns=["group", "w", "l"], groups="bold-rows")
    assert GT.from_markdown(text)._tbl_data.columns == ["group_1", "group", "w", "l"]


def test_rows_before_the_first_group_are_in_none():
    text = with_directive(TEAMS, groups=[3])
    assert GT.from_markdown(text)._tbl_data["group"].to_list() == [None, None, None, "West"]


def test_a_group_column_is_filled_down():
    text = with_directive(
        "| Region | City   |  Pop |\n"
        "|--------|--------|-----:|\n"
        "| North  | Oslo   |  700 |\n"
        "|        | Bergen |  290 |\n"
        "| South  | Rome   | 2800 |\n",
        gt={"groupname_col": "Region", "rowname_col": "City"},
    )
    tbl = GT.from_markdown(text)
    assert tbl._tbl_data["Region"].to_list() == ["North", "North", "South"]
    assert tbl.as_markdown() == (
        "|           |  Pop |\n"
        "| :-------- | ---: |\n"
        "| **North** |      |\n"
        "| Oslo      |  700 |\n"
        "| Bergen    |  290 |\n"
        "| **South** |      |\n"
        "| Rome      | 2800 |"
    )


def test_the_outer_columns_of_a_stub_are_filled_down():
    text = with_directive(
        "| Region | Country | City   |  Pop |\n"
        "|--------|---------|--------|-----:|\n"
        "| North  | Norway  | Oslo   |  700 |\n"
        "|        |         | Bergen |  290 |\n"
        "|        | Sweden  | Malmo  |  350 |\n"
        "| South  |         | Rome   | 2800 |\n",
        gt={"rowname_col": ["Region", "Country", "City"]},
    )
    tbl = GT.from_markdown(text)
    assert tbl._tbl_data["Region"].to_list() == ["North", "North", "North", "South"]
    # (A label ends at the next one to the left of it, so Rome isn't in Sweden)
    assert tbl._tbl_data["Country"].to_list() == ["Norway", "Norway", "Sweden", None]
    assert tbl._tbl_data["City"].to_list() == ["Oslo", "Bergen", "Malmo", "Rome"]


@pytest.mark.parametrize(
    ("table", "directive"),
    [
        (
            "| r | s | v |\n|---|---|---|\n"
            + "| **East** | | |\n| a | x | 1 |\n| | y | 2 |\n| **West** | | |\n| | z | 3 |\n",
            {"groups": "bold-rows"},
        ),
        (
            "| g | r | s | v |\n|---|---|---|---|\n"
            + "| East | a | x | 1 |\n| | | y | 2 |\n| West | | z | 3 |\n",
            {},
        ),
    ],
)
def test_a_stub_is_filled_down_within_each_group(table: str, directive: dict[str, str]):
    gt = {"groupname_col": "g", "rowname_col": ["r", "s"]}
    tbl = GT.from_markdown(with_directive(table, gt=gt, **directive))
    assert tbl._tbl_data["g"].to_list() == ["East", "East", "West"]
    assert tbl._tbl_data["r"].to_list() == ["a", "a", None]


def test_arguments_take_the_place_of_the_directives():
    text = with_directive(TEAMS, gt={"rowname_col": "W"})
    tbl = GT.from_markdown(text, rowname_col="Team", id="teams")
    assert tbl._boxhead._get_stub_column().var == "Team"  # type: ignore[union-attr]
    assert tbl._options.table_id.value == "teams"


def test_html_is_read_only_when_unsafe():
    text = with_directive(TEAMS, calls=[["tab_header", {"title": {"html": "<b>T</b>"}}]])
    with pytest.raises(ValueError, match=r"`calls\[0\]\[1\].title` is HTML"):
        GT.from_markdown(text)
    assert GT.from_markdown(text, unsafe=True)._heading.title.text == "<b>T</b>"  # type: ignore


def test_which_table_is_read():
    text = PLANS + "\n" + TEAMS
    assert GT.from_markdown(text)._tbl_data.columns[0] == "Plan"
    assert GT.from_markdown(text, index=1)._tbl_data.columns[0] == "Team"
    assert GT.from_markdown(text, index=-1)._tbl_data.columns[0] == "Team"
    with pytest.raises(ValueError, match=r"`index=2` is out of range: the Markdown has 2 tables"):
        GT.from_markdown(text, index=2)
    with pytest.raises(TypeError, match="`index=` must be a whole number"):
        GT.from_markdown(text, index=True)
    with pytest.raises(ValueError, match="There's no Markdown table"):
        GT.from_markdown("No table here.")
    with pytest.raises(TypeError, match="`markdown=` must be Markdown text or a multimark"):
        GT.from_markdown(["| a |"])  # type: ignore[arg-type]


def test_a_found_table_is_read():
    text = with_directive(TEAMS, calls=[["tab_header", {"title": "Teams"}]])
    (table,) = extract_tables(text)
    for tbl in [GT.from_markdown(table), table.to_gt()]:
        assert tbl._heading.title == "Teams"


def round_trip_tables() -> list[GT]:
    data = pl.DataFrame(
        {"g": ["A", "A", "B"], "n": ["x", "y", "z"], "v": [1, 2, 3], "w": [1.5, 2.25, 3.0]}
    )
    full = (
        GT(data, rowname_col="n", groupname_col="g")
        .tab_header("T", md("*sub*"))
        .tab_stubhead("Name")
        .tab_spanner("S", ["v", "w"])
        .tab_spanner("Top", ["w"], level=2)
        .cols_label(v="Vee", w=md("**W**"))
        .fmt_number("w", decimals=2)
        .tab_footnote("on title", loc.title())
        .tab_footnote("on v", [loc.body(columns="v", rows=[2]), loc.column_labels(columns="v")])
        .tab_footnote("on group", loc.row_groups(rows=["B"]))
        .tab_footnote("on stub", loc.stub(rows=[1]))
        .tab_footnote("on S", loc.spanner_labels(ids=["S"]))
        .tab_footnote("on stubhead", loc.stubhead())
        .tab_footnote("without a mark")
        .tab_source_note(md("Source: [x](https://x.org)"))
    )
    odd = pl.DataFrame({"yr": [2021, 2021, 2022], "a b": ["p|q", "*r*", "s\\"], "x*y": [1, 2, 3]})
    nested = pl.DataFrame(
        {
            "a": ["A", "A", "A", "B"],
            "b": [1, 1, 2, 2],
            "c": ["w", "x", "y", "z"],
            "v": [1, 2, 3, 4],
        }
    )
    stubs = GT(nested, rowname_col=["a", "b", "c"]).tab_stubhead(["A", md("*B*"), ""])
    grouped_stubs = GT(nested, rowname_col=["b", "c"], groupname_col="a").tab_stubhead(["B", "C"])
    return [
        plans(),
        full,
        full.tab_options(row_group_as_column=True),
        full.tab_options(column_labels_hidden=True),
        full.opt_footnote_marks("letters"),
        full.opt_footnote_marks(["*", "†"]).opt_footnote_order("marks_first"),
        full.opt_footnote_order("preserve_order"),
        GT(exibble).tab_spanner("A", ["num", "char"]).tab_spanner("A", ["fctr"], id="a2"),
        GT(exibble[["num", "char"]].head(2))
        .tab_spanner(md("*S*"), "num")
        .tab_spanner(md("*S*"), "char", id="s2"),
        GT(exibble, rowname_col="row", groupname_col="group"),
        GT(exibble[["num", "char"]]).tab_header("x --> y"),
        GT(odd, groupname_col="yr"),
        GT(pl.DataFrame({"a": [], "b": []})).tab_header("Empty"),
        stubs,
        stubs.tab_stubhead("Stub").tab_footnote("on stubhead", loc.stubhead()),
        stubs.tab_footnote("on A", loc.stub(rows=[0], columns="a"))
        .tab_footnote("on 1", loc.stub(rows=[0], columns="b"))
        .tab_footnote("on x", loc.stub(rows=[1], columns="c")),
        grouped_stubs,
        grouped_stubs.tab_options(row_group_as_column=True),
    ]


@pytest.mark.parametrize("tbl", round_trip_tables())
def test_markdown_with_directives_reads_back_as_the_same_table(tbl: GT):
    text = tbl.as_markdown(directives=True)
    again = GT.from_markdown(text)
    assert again.as_markdown(directives=True) == text
    assert again.as_markdown() == tbl.as_markdown()


def test_summary_labels_without_row_names_are_read_back():
    # The labels are in a stub that's added for them, which is a column of the table read back
    data = pl.DataFrame({"g": ["A", "A", "B"], "v": [1, 2, 3]})
    tbl = (
        GT(data, groupname_col="g")
        .summary_rows(fns={"Sum": pl.col("v").sum()})
        .grand_summary_rows(fns={"Total": pl.col("v").sum()})
    )
    text = tbl.as_markdown(directives=True)
    again = GT.from_markdown(text)
    assert "| **Sum**   | **3** |" in again.as_markdown()
    assert "| **Total** | **6** |" in again.as_markdown()
    assert again.as_markdown(directives=True) == text


def test_the_read_back_table_has_the_parts():
    tbl = GT.from_markdown(plans().as_markdown(directives=True))
    assert tbl._tbl_data.columns == ["tier", "plan", "price", "storage", "users"]
    assert tbl._boxhead._get_stub_column().var == "plan"  # type: ignore[union-attr]
    assert tbl._boxhead._get_row_group_column().var == "tier"  # type: ignore[union-attr]
    assert [(span.spanner_label, span.vars) for span in tbl._spanners] == [
        ("Limits", ["storage", "users"])
    ]
    assert tbl._stubhead == "Plan"
    assert [note.footnotes for note in tbl._footnotes] == [["Billed yearly."]]
    assert tbl._source_notes == ["Source: Prices as of December 2026"]


@pytest.mark.parametrize(
    ("directive", "match"),
    [
        ("{bad", "directive isn't valid JSON"),
        ("[1]", r"must be a JSON object"),
        ('{"calls": []}', 'needs a `"spec": "great_tables/1"` key'),
        ('{"spec": "great_tables/9"}', "is for 'great_tables/9', but this version"),
        ('{"spec": "great_tables/1", "cals": []}', "unknown key: 'cals'. Did you mean 'calls'?"),
        ('{"spec": "great_tables/1", "gt": {"rowname": "a"}}', r"`gt` has an unknown argument"),
        ('{"spec": "great_tables/1", "gt": []}', "`gt` must be an object"),
        ('{"spec": "great_tables/1", "columns": ["a"]}', "has 1 id, but the Markdown table has 2"),
        ('{"spec": "great_tables/1", "columns": ["a", "a"]}', "list of different column ids"),
        ('{"spec": "great_tables/1", "columns": "ab"}', "list of different column ids"),
        ('{"spec": "great_tables/1", "columns": ["a", ""]}', "list of different column ids"),
        ('{"spec": "great_tables/1", "columns": ["a", ["b"]]}', "list of different column ids"),
        ('{"spec": "great_tables/1", "groups": [5]}', r"`groups\[0\]` \(5\) isn't the position"),
        ('{"spec": "great_tables/1", "groups": "bold"}', "must be a list of row positions"),
        (
            '{"spec": "great_tables/1", "columns": ["a", "b"], "gt": {"groupname_col": "a"}, '
            '"groups": [0]}',
            "can't have `groups` as well",
        ),
        ('{"spec": "great_tables/1", "calls": {}}', "`calls` must be a list"),
        ('{"spec": "great_tables/1", "calls": ["x"]}', r"`calls\[0\]` must be a `\[method"),
        (
            '{"spec": "great_tables/1", "calls": [["tab_heder", {}]]}',
            r"`calls\[0\]\[0\]` has an unknown method: 'tab_heder'. Did you mean 'tab_header'?",
        ),
        ('{"spec": "great_tables/1", "calls": [["tab_header", []]]}', r"must be an object of"),
        (
            '{"spec": "great_tables/1", "calls": [["tab_header", {"titel": "x"}]]}',
            r"`calls\[0\]\[1\].titel` has an unknown argument of `tab_header\(\)`: 'titel'",
        ),
        (
            '{"spec": "great_tables/1", "calls": [["tab_footnote", {"footnote": "x", '
            '"locations": {"bdy": {}}}]]}',
            r"`calls\[0\]\[1\].locations` has an unknown location: 'bdy'. Did you mean 'body'?",
        ),
        (
            '{"spec": "great_tables/1", "calls": [["tab_footnote", {"footnote": "x", '
            '"locations": [{"body": {"colums": ["a"]}}]}]]}',
            r"`calls\[0\]\[1\].locations\[0\].body.colums` has an unknown argument of "
            r"`loc.body\(\)`",
        ),
        (
            '{"spec": "great_tables/1", "calls": [["tab_style", {"style": {"text": 1}, '
            '"locations": "body"}]]}',
            r"`calls\[0\]\[1\].style.text` must be an object of arguments",
        ),
        (
            '{"spec": "great_tables/1", "calls": [["tab_style", {"style": {"fill": {}, '
            '"text": {}}, "locations": "body"}]]}',
            r"must be a style given as `\{name: arguments\}`",
        ),
        (
            '{"spec": "great_tables/1", "calls": [["tab_spanner", {"label": "x", '
            '"columns": ["zz"]}]]}',
            r"`calls\[0\]` \(`tab_spanner\(\)`\) failed: .*'zz'",
        ),
    ],
)
def test_a_directive_that_cant_be_followed_says_why(directive: str, match: str):
    with pytest.raises(ValueError, match=match):
        GT.from_markdown(f"<!-- gt: {directive} -->\n| a | b |\n|---|---|\n| 1 | 2 |\n")


def test_as_markdown_writes_a_directive_before_the_table():
    tbl = GT(pl.DataFrame({"x": [1]}), id="t").tab_header("T").cols_label(x=md("*X*"))
    assert tbl.as_markdown(directives=True) == (
        "**T**\n"
        "\n"
        '<!-- gt: {"spec": "great_tables/1", "columns": ["x"], "calls": [["tab_header", '
        '{"title": "T"}], ["cols_label", {"cases": {"x": {"md": "*X*"}}}]]} -->\n'
        "| *X* |\n"
        "| --: |\n"
        "|   1 |"
    )
    # (A table without columns has no directive, as it isn't written)
    assert "gt:" not in GT(pl.DataFrame()).as_markdown(directives=True)


def test_the_directive_has_the_footnote_options():
    data = pl.DataFrame({"x": [1, 2]})
    tbl = GT(data).tab_footnote("a", loc.body(columns="x", rows=[0])).tab_footnote("b")
    assert "tab_options" not in tbl.as_markdown(directives=True)

    tbl = tbl.opt_footnote_marks("letters").opt_footnote_order("marks_first")
    text = tbl.as_markdown(directives=True)
    assert (
        '["tab_options", {"footnotes_marks": "letters", "footnotes_order": "marks_first"}]' in text
    )
    assert GT.from_markdown(text).as_markdown() == (
        "|   x |\n| --: |\n|  ᵃ1 |\n|   2 |\n\nᵃ a\n\nb"
    )
    # (Without footnotes, the options don't matter)
    tbl = GT(data).opt_footnote_marks("letters")
    assert "tab_options" not in tbl.as_markdown(directives=True)


def test_directives_need_rows_and_footnotes():
    tbl = plans()
    assert "[^1]: Billed yearly." in tbl.as_markdown(directives=True)
    with pytest.raises(ValueError, match='needs `group_style="row"`'):
        tbl.as_markdown(directives=True, group_style="heading")
    with pytest.raises(ValueError, match='needs `notes="footnotes"`'):
        tbl.as_markdown(directives=True, notes="text")


def test_styles_and_locations_by_name():
    text = with_directive(
        TEAMS,
        calls=[
            ["tab_header", {"title": "T"}],
            ["tab_style", {"style": {"fill": {"color": "gray"}}, "locations": "title"}],
            ["tab_style", {"style": [{"borders": {"sides": "top"}}], "locations": ["subtitle"]}],
        ],
    )
    # (The bold cells are styled first)
    *_, fill, borders = GT.from_markdown(text)._styles
    assert (fill.locname, fill.styles) == (loc.title(), [style.fill(color="gray")])
    assert (borders.locname, borders.styles) == (loc.subtitle(), [style.borders(sides="top")])
