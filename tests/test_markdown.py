"""`GT.as_markdown()`: a table as GitHub Flavored Markdown."""

from __future__ import annotations

import narwhals as nw
import pandas as pd
import polars as pl
import pytest
from multimark import extract_tables, markdown_to_html

from great_tables import GT, GTI, html, loc, md, style
from tests.utils import DataFrameConstructor

DF = pl.DataFrame({"plan": ["Free", "Pro", "Team"], "storage": [5, 100, 1000], "users": [1, 5, 20]})

PLANS = pl.DataFrame(
    {
        "plan": ["Free", "Pro", "Team"],
        "tier": ["A", "A", "B"],
        "price": [0.0, 12.5, None],
        "storage": [5, 100, 1000],
        "users": [1, 5, 20],
    }
)


def plans() -> GT:
    return (
        GT(PLANS, rowname_col="plan", groupname_col="tier")
        .tab_header(title="Plans", subtitle=md("Monthly, *in USD*"))
        .tab_stubhead("Plan")
        .tab_spanner("Limits", ["storage", "users"])
        .fmt_currency("price")
        .sub_missing()
        .tab_footnote("Billed yearly.", locations=loc.body(columns="price", rows=[1]))
        .tab_source_note("Source: Prices as of December 2026")
        .summary_rows(groups=["A"], fns={"Total": pl.col("users").sum()})
    )


def test_plain_table():
    assert GT(DF).as_markdown() == (
        "| plan | storage | users |\n"
        "| :--- | ------: | ----: |\n"
        "| Free |       5 |     1 |\n"
        "| Pro  |     100 |     5 |\n"
        "| Team |    1000 |    20 |"
    )


def test_plain_table_with_every_frame(frame_constructor: DataFrameConstructor):
    data = frame_constructor(DF.to_dict(as_series=False))
    assert GT(data).as_markdown() == GT(DF).as_markdown()


def test_all_of_the_parts():
    assert plans().as_markdown() == (
        "**Plans**\n"
        "\n"
        "*Monthly, in USD*\n"
        "\n"
        "| Plan      |   price | Limits: storage | Limits: users |\n"
        "| :-------- | ------: | --------------: | ------------: |\n"
        "| **A**     |         |                 |               |\n"
        "| Free      |   $0.00 |               5 |             1 |\n"
        "| Pro       | ¹$12.50 |             100 |             5 |\n"
        "| **Total** | **---** |         **---** |         **6** |\n"
        "| **B**     |         |                 |               |\n"
        "| Team      |       — |            1000 |            20 |\n"
        "\n"
        "¹ Billed yearly.\n"
        "\n"
        "Source: Prices as of December 2026"
    )


def test_groups_as_headings():
    assert plans().tab_header(title="Plans").as_markdown(group_style="heading") == (
        "**Plans**\n"
        "\n"
        "### A\n"
        "\n"
        "| Plan      |   price | Limits: storage | Limits: users |\n"
        "| :-------- | ------: | --------------: | ------------: |\n"
        "| Free      |   $0.00 |               5 |             1 |\n"
        "| Pro       | ¹$12.50 |             100 |             5 |\n"
        "| **Total** | **---** |         **---** |         **6** |\n"
        "\n"
        "### B\n"
        "\n"
        "| Plan | price | Limits: storage | Limits: users |\n"
        "| :--- | ----: | --------------: | ------------: |\n"
        "| Team |     — |            1000 |            20 |\n"
        "\n"
        "¹ Billed yearly.\n"
        "\n"
        "Source: Prices as of December 2026"
    )


@pytest.mark.parametrize("frame", [pl.DataFrame, pd.DataFrame])
def test_group_of_missing_values_keeps_its_heading(frame):
    # Without a heading of its own, the group's row would read as one of the "North" group's
    df = frame({"region": ["North", None, "North"], "sales": [10, 20, 30]})
    tbl = GT(df, groupname_col="region")
    text = (
        "|     sales |\n"
        "| --------: |\n"
        "| **North** |\n"
        "|        10 |\n"
        "|        30 |\n"
        "|           |\n"
        "|        20 |"
    )
    assert tbl.as_markdown() == text
    assert tbl.as_markdown(group_style="heading") == (
        "### North\n"
        "\n"
        "| sales |\n"
        "| ----: |\n"
        "|    10 |\n"
        "|    30 |\n"
        "\n"
        "###\n"
        "\n"
        "| sales |\n"
        "| ----: |\n"
        "|    20 |"
    )
    assert GT.from_markdown(tbl.as_markdown(directives=True)).as_markdown() == text


@pytest.mark.parametrize("frame", [pl.DataFrame, pd.DataFrame])
def test_summary_rows_of_group_of_missing_values(frame):
    # The group of a missing value has summary rows of its own, which aren't the grand summary's
    df = frame({"region": ["North", None, "North"], "sales": [10, 20, 30]})
    tbl = (
        GT(df, groupname_col="region")
        .summary_rows(fns={"Sum": nw.col("sales").sum()})
        .grand_summary_rows(fns={"All": nw.col("sales").sum()})
    )
    text = (
        "|           |  sales |\n"
        "| :-------- | -----: |\n"
        "| **North** |        |\n"
        "|           |     10 |\n"
        "|           |     30 |\n"
        "| **Sum**   | **40** |\n"
        "|           |        |\n"
        "|           |     20 |\n"
        "| **Sum**   | **20** |\n"
        "| **All**   | **60** |"
    )
    assert tbl.as_markdown() == text
    # (drawn with gridwell if it's installed, and as Markdown if not)
    assert tbl.as_text(color=False).count("Sum") == 2


def test_grand_summary_after_groups_as_headings():
    tbl = GT(PLANS.select("tier", "plan", "users"), groupname_col="tier").grand_summary_rows(
        fns={"Sum": pl.col("users").sum()}
    )
    # (The grand summary isn't in the last group, so it's a table of its own, without a heading)
    assert tbl.as_markdown(group_style="heading") == (
        "### A\n"
        "\n"
        "|     | plan | users |\n"
        "| :-- | :--- | ----: |\n"
        "|     | Free |     1 |\n"
        "|     | Pro  |     5 |\n"
        "\n"
        "### B\n"
        "\n"
        "|     | plan | users |\n"
        "| :-- | :--- | ----: |\n"
        "|     | Team |    20 |\n"
        "\n"
        "|         | plan    |  users |\n"
        "| :------ | :------ | -----: |\n"
        "| **Sum** | **---** | **26** |"
    )


def test_summary_rows_at_the_top_of_their_group():
    tbl = GT(PLANS.select("tier", "plan", "users"), rowname_col="plan", groupname_col="tier")
    tbl = tbl.summary_rows(fns={"Sum": pl.col("users").sum()}, side="top")
    assert tbl.as_markdown() == (
        "|         |  users |\n"
        "| :------ | -----: |\n"
        "| **A**   |        |\n"
        "| **Sum** |  **6** |\n"
        "| Free    |      1 |\n"
        "| Pro     |      5 |\n"
        "| **B**   |        |\n"
        "| **Sum** | **20** |\n"
        "| Team    |     20 |"
    )


def test_summary_rows_at_the_top_of_their_group_with_a_row_group_column():
    tbl = GT(PLANS.select("tier", "plan", "users"), rowname_col="plan", groupname_col="tier")
    tbl = tbl.summary_rows(fns={"Sum": pl.col("users").sum()}, side="top")
    tbl = tbl.tab_options(row_group_as_column=True)
    # The group's label is on its first row, the summary row, as in the HTML table (and it isn't
    # bold, as it isn't the summary's)
    text = tbl.as_markdown()
    assert text == (
        "|     |         |  users |\n"
        "| :-- | :------ | -----: |\n"
        "| A   | **Sum** |  **6** |\n"
        "|     | Free    |      1 |\n"
        "|     | Pro     |      5 |\n"
        "| B   | **Sum** | **20** |\n"
        "|     | Team    |     20 |"
    )
    assert GT.from_markdown(tbl.as_markdown(directives=True)).as_markdown() == text


def test_spanners():
    tbl = (
        GT(DF)
        .tab_spanner("Limits", ["storage", "users"], id="limits")
        .tab_spanner("All", ["plan"], spanners=["limits"])
        .cols_label(storage="Storage", users="Users")
    )
    header = tbl.as_markdown().splitlines()[0]
    assert header == "| All: plan | All: Limits: Storage | All: Limits: Users |"
    header = tbl.as_markdown(spanners="break").splitlines()[0]
    assert header == "| All<br>plan | All<br>Limits<br>Storage | All<br>Limits<br>Users |"


def test_footnotes_as_gfm_footnotes():
    tbl = plans().tab_footnote("Paid plans.", locations=loc.column_labels(columns="price"))
    text = tbl.as_markdown(notes="footnotes")
    assert " price[^1] |" in text.splitlines()[4]
    assert "| [^2]$12.50 |" in text
    assert text.endswith(
        "[^1]: Paid plans.\n\n[^2]: Billed yearly.\n\nSource: Prices as of December 2026"
    )

    # (Marks that aren't numbers are footnote labels too)
    text = tbl.opt_footnote_marks("standard").as_markdown(notes="footnotes")
    assert "[^*]: Paid plans." in text and "[^†]: Billed yearly." in text
    text = tbl.opt_footnote_marks("standard").as_markdown()
    assert "\\* Paid plans." in text and "† Billed yearly." in text


def test_max_rows():
    text = plans().as_markdown(max_rows=1)
    assert "| Free  | $0.00 |" in text
    assert "Pro" not in text and "Total" not in text and "**B**" not in text
    assert "… and 2 more rows." in text

    assert "… and 1 more row." in GT(DF).as_markdown(max_rows=2)
    assert "more" not in GT(DF).as_markdown(max_rows=3)
    assert GT(DF).as_markdown(max_rows=0) == (
        "| plan | storage | users |\n| :--- | ------: | ----: |\n\n… and 3 more rows."
    )

    # When every body row fits within max_rows, group and grand summaries are kept
    tbl = plans().summary_rows(fns={"Sum": pl.col("users").sum()}, side="bottom")
    assert tbl.as_markdown(max_rows=3) == tbl.as_markdown()
    assert tbl.as_markdown(max_rows=4) == tbl.as_markdown()
    assert "Sum" in tbl.as_markdown(max_rows=3) and "Total" in tbl.as_markdown(max_rows=3)


def test_zero_rows_and_hidden_labels():
    assert GT(DF.head(0)).as_markdown() == "| plan | storage | users |\n| :--- | ------: | ----: |"

    hidden = GT(DF.head(1)).tab_options(column_labels_hidden=True).cols_hide("storage")
    assert hidden.as_markdown() == "|      |     |\n| :--- | --: |\n| Free |   1 |"


def test_text_is_escaped():
    data = pl.DataFrame(
        {"a": ["x|y", "*star* _u_ snake_case", "<b>tag</b> & &amp;", "~5", "`tick`", "a\\b"]}
    )
    cells = [line.strip("| ").rstrip() for line in GT(data).as_markdown().splitlines()[2:]]
    assert cells == [
        "x\\|y",
        "\\*star\\* \\_u\\_ snake_case",
        "\\<b>tag\\</b> & \\&amp;",
        "\\~5",
        "\\`tick\\`",
        "a\\\\b",
    ]


def test_paragraphs_dont_start_blocks():
    tbl = GT(DF.head(0))
    for note, written in [
        ("1. first", "1\\. first"),
        ("2) second", "2\\) second"),
        ("- dash", "\\- dash"),
        ("+ plus", "\\+ plus"),
        ("# hash", "\\# hash"),
        ("> quote", "\\> quote"),
        ("---", "\\---"),
        ("2026 prices", "2026 prices"),
        ("-5 degrees", "-5 degrees"),
    ]:
        assert tbl.tab_source_note(note).as_markdown().endswith(f"\n\n{written}")


def test_text_styles():
    data = pl.DataFrame({"a": ["**bold** *it* `code|x`", "styled"], "b": [1, 2]})
    tbl = (
        GT(data)
        .fmt_markdown("a", rows=[0])
        .tab_style(style.text(weight="bold", style="italic"), loc.body("a", [1]))
        .tab_style(style.text(font="monospace"), loc.body("b", [0]))
        .tab_style(style.text(decorate="line-through"), loc.body("b", [1]))
    )
    rows = [line.split(" | ") for line in tbl.as_markdown().splitlines()[2:]]
    assert [cell.strip("| ") for cell in rows[0]] == ["**bold** *it* `code\\|x`", "`1`"]
    assert [cell.strip("| ") for cell in rows[1]] == ["***styled***", "~~2~~"]


@pytest.mark.parametrize(
    "label",
    [
        "***p*-value**",
        "***t*(9)**",
        "***a**-b*",
        "**`x`s**",
        "**`x|y`s**",
        "[***p*-value**](https://x.org)",
    ],
)
def test_touching_text_shares_its_emphasis(label: str):
    # (Markers that close and open again within a word, as in `***p*****-value**`, are shown as text)
    written = GT(DF[["plan"]]).cols_label(plan=md(label)).as_markdown()
    # (A table cell's `\|` is read as `|`)
    label_written = written.splitlines()[0].strip("| ").replace("\\|", "|")
    assert markdown_to_html(label_written, extensions=["strikethrough"]) == markdown_to_html(
        label, extensions=["strikethrough"]
    )


def test_text_with_a_space_between_has_emphasis_of_its_own():
    tbl = GT(DF[["plan"]]).cols_label(plan=md("**total *n*-1** *x*"))
    assert tbl.as_markdown().splitlines()[0] == "| **total** ***n*-1** *x* |"


def test_touching_letters_have_emphasis_of_their_own():
    # (`***a*b*c***` would be shown with its last markers as text)
    tbl = GT(DF[["plan"]]).cols_label(plan=md("*a*b*c*"))
    tbl = tbl.tab_style(style.text(weight="bold"), loc.column_labels())
    assert tbl.as_markdown().splitlines()[0] == "| ***a*****b*****c*** |"


def test_touching_text_that_cannot_share_keeps_its_emphasis():
    # (`**a*-b***c*d*` has no marker shown as text, but its "a" isn't bold)
    written = GT(DF[["plan"]]).cols_label(plan=md("__a__***-b***c*d*")).as_markdown()
    label_written = written.splitlines()[0].strip("| ")
    assert label_written == "**a*****-b***c*d*"
    assert "<strong>a</strong>" in markdown_to_html(label_written)


def test_touching_text_that_is_read_with_a_link():
    # (`<1@example.org>` is read as a link to the email address)
    tbl = GT(DF[["plan"]]).cols_label(plan=md("**&lt;1@example.org&gt; *p*-value**"))
    assert tbl.as_markdown().splitlines()[0] == "| **<1@example.org>** ***p*****-value** |"


def test_bold_label_shares_the_emphasis_of_its_text():
    tbl = GT(DF[["plan"]]).cols_label(plan=md("*p*-value"))
    tbl = tbl.tab_style(style.text(weight="bold"), loc.column_labels())
    assert tbl.as_markdown().splitlines()[0] == "| ***p*-value** |"


def test_links():
    data = pl.DataFrame(
        {
            "url": ["https://posit.co/a(b)", "mailto:me@x.org", "javascript:alert(1)"],
            "text": ["[**big** link](https://x.org)", "[docs](https://x.org/a b)", "plain"],
        }
    )
    tbl = GT(data).fmt_url("url").fmt_markdown("text")
    rows = [line.split(" | ") for line in tbl.as_markdown().splitlines()[2:]]
    assert rows[0][0] == "| [https://posit.co/a(b)](https://posit.co/a%28b%29)"
    assert rows[0][1].strip(" |") == "[**big** link](https://x.org)"
    assert rows[1][0].strip("| ") == "[mailto:me@x.org](mailto:me@x.org)"
    # (Only http, https and mailto links are kept)
    assert rows[2][0].strip("| ") == "javascript:alert(1)"


def test_images_and_nanoplots():
    data = pl.DataFrame({"img": ["a", "b"], "plot": ["1 2 3", "3 2 1"]})
    tbl = (
        GT(data)
        .fmt_image("img", path="https://x.org", file_pattern="{}.png", alt="Logo {x}")
        .fmt_nanoplot("plot")
    )
    rows = tbl.as_markdown().splitlines()[2:]
    assert rows[0].startswith("| Logo a | Line plot of 3 values from 1.00 to 3.00, ending at 3.00")
    # (An image without alternative text is decorative, so it's left out)
    empty = GT(data.select("img")).fmt_image("img", path="https://x.org", file_pattern="{}.png")
    assert empty.as_markdown().splitlines()[2] == "|     |"


def test_stubs():
    data = pl.DataFrame({"g": ["A", "A", "B"], "s": ["p", "p", "q"], "r": ["x", "y", "z"]})
    data = data.with_columns(v=pl.Series([1, 2, 3]))

    # (An outer stub column is written in the first of the rows it spans)
    hierarchical = GT(data.drop("g"), rowname_col=["s", "r"]).as_markdown()
    assert hierarchical.splitlines()[2:] == [
        "| p   | x   |   1 |",
        "|     | y   |   2 |",
        "| q   | z   |   3 |",
    ]

    # (And so is a row group in a column of its own)
    as_column = GT(data.drop("s"), rowname_col="r", groupname_col="g").tab_options(
        row_group_as_column=True
    )
    assert as_column.as_markdown().splitlines()[2:] == [
        "| A   | x   |   1 |",
        "|     | y   |   2 |",
        "| B   | z   |   3 |",
    ]


def test_labels_with_units_and_wide_characters():
    data = pl.DataFrame({"v": [1], "w": ["日本語"]})
    tbl = GT(data).cols_label(v=md("**Speed** ({{m s^-1}})"), w=html("<em>Word</em>"))
    assert tbl.as_markdown() == (
        "| **Speed** (m s⁻¹) | *Word* |\n"
        "| ----------------: | :----- |\n"
        "|                 1 | 日本語 |"
    )


def test_isotopes_and_stacked_units():
    data = pl.DataFrame(
        {"x": ["^{235}_{92}U", "^{14}C", "2 ^{14}C -> ^{14}_{7}N"], "u": ["h[_0^3]"] * 3}
    )
    lines = GT(data).fmt_chem("x").fmt_units("u").as_markdown().splitlines()
    assert [line.split(" | ")[0].strip("| ") for line in lines[2:]] == [
        "²³⁵₉₂U",
        "¹⁴C",
        "2\u2009¹⁴C → ¹⁴₇N",
    ]
    assert lines[2].endswith("| h³₀ |")


def test_options_are_checked():
    tbl = GT(DF)
    for kwargs, match in [
        ({"group_style": "rows"}, '`group_style=` must be `"row"` or `"heading"`'),
        ({"spanners": "joined"}, '`spanners=` must be `"join"` or `"break"`'),
        ({"notes": "plain"}, '`notes=` must be `"text"` or `"footnotes"`'),
        ({"max_rows": -1}, "`max_rows=` must be a whole number"),
        ({"max_rows": 2.0}, "`max_rows=` must be a whole number"),
        ({"max_rows": True}, "`max_rows=` must be a whole number"),
    ]:
        with pytest.raises(ValueError, match=match):
            tbl.as_markdown(**kwargs)  # type: ignore[arg-type]


def test_interactive_tables_have_no_markdown():
    with pytest.raises(TypeError, match="as_markdown"):
        GTI(DF).as_markdown()


def test_markdown_reads_back_as_the_table():
    data = pl.DataFrame(
        {"a": ["x|y", "*s* _u_", "<b>t</b>", "c|d"], "b": ["[l](https://x.org)", "1", "2", "3"]}
    )
    tbl = GT(data).fmt_markdown("b").tab_style(style.text(font="monospace"), loc.body("a", [3]))
    (found,) = extract_tables(tbl.as_markdown(), extensions=["strikethrough"])
    assert found.header == ("a", "b")
    assert found.align == ("left", "left")
    assert found.rows == (("x|y", "l"), ("*s* _u_", "1"), ("<b>t</b>", "2"), ("c|d", "3"))

    # (A table with groups, summaries and footnotes is one table with all of its rows)
    (found,) = extract_tables(plans().as_markdown(notes="footnotes"), footnotes=True)
    assert found.header == ("Plan", "price", "Limits: storage", "Limits: users")
    assert [row[0] for row in found.rows] == ["A", "Free", "Pro", "Total", "B", "Team"]
    assert found.rows[2][1] == "$12.50"


def test_empty_column_label_stays_empty():
    tbl = GT(pl.DataFrame({"icon": ["x"], "users": [1]})).cols_label(icon="")
    assert tbl.as_markdown() == "|     | users |\n| :-- | ----: |\n| x   |     1 |"


def test_directive_marks_deduplicates_without_scanning_prior_places():
    from great_tables._gridwell import build_ir
    from great_tables._markdown import _Directive, _Writer

    class CountingPlace(dict):
        comparisons = 0

        def __eq__(self, other: object) -> bool:
            CountingPlace.comparisons += 1
            return super().__eq__(other)

    gt = GT(DF)
    ir = build_ir(gt)
    directive = _Directive(gt, ir, _Writer(ir, notes="footnotes"))
    mark = [{"type": "footnote_mark", "ref": "fn1", "mark_text": "1"}]

    CountingPlace.comparisons = 0
    for i in range(40):
        directive._marks(mark, CountingPlace(body={"columns": ["plan"], "rows": [i]}))
    # Duplicate location must still be deduplicated
    directive._marks(mark, CountingPlace(body={"columns": ["plan"], "rows": [0]}))

    assert len(directive.places["fn1"]) == 40
    assert CountingPlace.comparisons == 0
