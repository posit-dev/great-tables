"""The JSON Schema of a spec: `spec_schema()`."""

from __future__ import annotations

import json
import re

import pytest

from great_tables import GT, exibble, loc, md, px, spec_schema, style
from great_tables._spec import _METHODS
from tests.test_spec import SPECS, spec

jsonschema = pytest.importorskip("jsonschema")


def errors_of(found: dict, schema: dict | None = None) -> list[str]:
    checker = jsonschema.Draft202012Validator(schema or spec_schema())
    return [error.message for error in checker.iter_errors(found)]


def calls_of(schema: dict) -> set[str]:
    return {name.removeprefix("call.") for name in schema["$defs"] if name.startswith("call.")}


# (the methods that need a function, which JSON can't hold)
NEEDS_A_FUNCTION = {
    "fmt",
    "summary_rows",
    "grand_summary_rows",
    "tab_spanner_label_with",
    "text_case_when",
    "text_transform",
}


@pytest.mark.parametrize(
    "options",
    [{}, {"descriptions": False}, {"unsafe": True}, {"methods": ["tab_header", "tab_style"]}],
)
def test_the_schema_is_a_json_schema(options):
    schema = spec_schema(**options)
    jsonschema.Draft202012Validator.check_schema(schema)
    assert schema["$schema"] == "https://json-schema.org/draft/2020-12/schema"
    # (every definition is used, and every one used is there)
    refs = re.findall(r'"#/\$defs/([^"]+)"', json.dumps(schema))
    assert set(refs) == set(schema["$defs"])


def test_the_schema_has_the_methods_that_build_a_table():
    assert calls_of(spec_schema(unsafe=True)) == set(_METHODS) - NEEDS_A_FUNCTION
    # (without `unsafe=True`, a spec can't call `opt_css()`, as `from_spec()` refuses it)
    assert calls_of(spec_schema()) == set(_METHODS) - NEEDS_A_FUNCTION - {"opt_css"}


@pytest.mark.parametrize("found", SPECS)
def test_the_specs_follow_the_schema(found):
    assert errors_of(found) == []


@pytest.mark.parametrize(
    "make",
    [
        lambda: GT(exibble).tab_header(title=md("**Title**"), subtitle="Sub"),
        lambda: (
            GT(exibble, rowname_col="row", groupname_col="group")
            .fmt_number(columns=["num", "currency"], decimals=1)
            .fmt_date(columns="date", date_style="iso")
            .tab_spanner(label="Values", columns=["num", "currency"])
        ),
        lambda: (
            GT(exibble)
            .tab_style(
                style=[style.fill(color="lightblue"), style.text(weight="bold", size=px(14))],
                locations=[loc.body(columns="num", rows=[0, 2]), loc.column_labels()],
            )
            .tab_footnote("A note.", locations=loc.body(columns="char", rows=[1]))
            .opt_all_caps(locations=[loc.column_labels, loc.stub])
            .cols_width(cases={"num": px(80)})
            .tab_options(table_width="90%", heading_title_font_size=px(20))
        ),
    ],
)
def test_the_specs_of_tables_follow_the_schema(make):
    found = make().to_spec()
    assert errors_of({**found, "data": {"dataset": "exibble"}}) == []


def test_a_spec_with_one_value_to_find_follows_the_schema():
    gt = GT(exibble).tab_style_body(style=style.fill(color="lightblue"), values="apricot")
    found = gt.to_spec()
    assert [name for name, _ in found["calls"]] == ["tab_style_body"]
    assert errors_of({**found, "data": {"dataset": "exibble"}}) == []


@pytest.mark.parametrize(
    "calls",
    [
        [["fmt_numbr", {}]],
        [["fmt", {"columns": "num", "fns": "str"}]],
        [["fmt_number", {"decimal": 2}]],
        [["fmt_date", {"date_style": "isoo"}]],
        [["tab_header", {}]],
        [["tab_header"]],
        [["tab_header", {"title": "T"}, {}]],
        [["tab_style", {"style": "text", "locations": "bodyy"}]],
        [["tab_style", {"style": "borderz", "locations": "body"}]],
        [["tab_style", {"style": {"text": {"wieght": "bold"}}, "locations": "body"}]],
        [["tab_style", {"style": "text"}]],
        [["cols_hide", {"columns": {"begins_with": "s"}}]],
        [["fmt_number", {"rows": {"where": ["num", "=>", 1]}}]],
        [["fmt_number", {"rows": {"top_n": ["num", -1]}}]],
        [["tab_options", {"table_width": {"px": "10"}}]],
    ],
)
def test_the_schema_rejects_calls_that_cant_be_followed(calls):
    found = spec(*calls, data={"dataset": "exibble"})
    # (as `from_spec()` does)
    with pytest.raises(ValueError):
        GT.from_spec(found)
    assert errors_of(found) != []


def test_the_schema_checks_the_types_of_values():
    # (`from_spec()` leaves these to the method, which fails as the table is rendered: BUGS.md)
    found = spec(["fmt_number", {"columns": "num", "decimals": "two"}])
    assert errors_of(found) == ["'two' is not of type 'integer'"]


@pytest.mark.parametrize(
    ("call", "path", "message"),
    [
        (["fmt_numbr", {}], [0], r"'fmt_numbr' is not one of \['cols_align', "),
        (["tab_header", {}], [1], r"'title' is a required property"),
        (["fmt_number", {"decimal": 2}], [1], r"\('decimal' was unexpected\)"),
        (["fmt_date", {"date_style": "isoo"}], [1, "date_style"], r"'isoo' is not one of"),
        (["tab_header", {"title": {"mdd": "T"}}], [1, "title"], r"'mdd' is not one of"),
        (["tab_header", {"title": {"md": 1}}], [1, "title", "md"], r"1 is not of type"),
        (
            ["tab_style", {"style": "borderz", "locations": "body"}],
            [1, "style"],
            r"'borderz' is not one of \['borders', 'text'\]",
        ),
        (
            ["tab_style", {"style": [{"fill": {}}], "locations": "body"}],
            [1, "style", 0, "fill"],
            r"'color' is a required property",
        ),
        (
            ["tab_style", {"style": "text", "locations": [{"bodyy": {}}]}],
            [1, "locations", 0],
            r"'bodyy' is not one of \['body', ",
        ),
        (
            ["fmt_number", {"rows": {"first": 2}}],
            [1, "rows"],
            r"\('first' was unexpected\)",
        ),
        (["tab_options", {"table_width": {"px": "1"}}], [1, "table_width", "px"], r"of type"),
    ],
)
def test_the_schema_says_whats_wrong_with_a_call(call, path, message):
    # (a call's method says which arguments it has, so the error is about them)
    checker = jsonschema.Draft202012Validator(spec_schema())
    error = jsonschema.exceptions.best_match(checker.iter_errors(spec(call)))
    assert list(error.absolute_path) == ["calls", 0, *path]
    assert re.search(message, error.message)
    assert len(list(checker.iter_errors(spec(call)))) == 1


@pytest.mark.parametrize(
    "found",
    [
        [],
        {"calls": []},
        {"spec": "great_tables/9"},
        {"spec": "great_tables/1", "cals": []},
        {"spec": "great_tables/1", "gt": {"rowname": "region"}},
        {"spec": "great_tables/1", "data": {"rows": []}},
        {"spec": "great_tables/1", "data": {"dataset": "exible"}},
        {"spec": "great_tables/1", "data": {"path": "x.xlsx"}},
        {"spec": "great_tables/1", "data": {"dataset": "exibble", "records": []}},
    ],
)
def test_the_schema_rejects_specs_with_the_wrong_shape(found):
    assert errors_of(found) != []


def test_a_spec_can_read_a_data_file_in_any_case():
    assert errors_of({"spec": "great_tables/1", "data": {"path": "sales.CSV"}}) == []


def test_html_follows_the_schema_only_when_unsafe():
    found = spec(["tab_header", {"title": {"html": "<b>T</b>"}}])
    assert errors_of(found) != []
    assert errors_of(found, spec_schema(unsafe=True)) == []
    assert '"html"' not in json.dumps(spec_schema())


@pytest.mark.parametrize(
    "call",
    [
        ["opt_css", {"css": "p {}"}],
        ["tab_style", {"style": {"css": {"rule": "color: red;"}}, "locations": "body"}],
        ["tab_options", {"table_additional_css": ["p {}"]}],
        ["fmt_passthrough", {"columns": "num", "escape": False}],
    ],
)
def test_css_and_html_as_written_follow_the_schema_only_when_unsafe(call):
    # (as `from_spec()` refuses them unless `unsafe=True`)
    found = spec(call)
    assert errors_of(found) != []
    assert errors_of(found, spec_schema(unsafe=True)) == []


def test_a_schema_with_opt_css_must_be_unsafe():
    with pytest.raises(ValueError, match=r"`opt_css\(\)` can't be in a spec unless"):
        spec_schema(["opt_css"])
    assert calls_of(spec_schema(["opt_css"], unsafe=True)) == {"opt_css"}


def test_a_schema_for_some_of_the_methods():
    schema = spec_schema(["tab_header", "fmt_number", "tab_header"])
    assert calls_of(schema) == {"tab_header", "fmt_number"}
    # (it has only the definitions that those methods use)
    assert "style" not in schema["$defs"] and "location" not in schema["$defs"]
    assert {"columns", "rows", "text"} <= set(schema["$defs"])
    assert len(json.dumps(schema)) < len(json.dumps(spec_schema())) / 10
    assert errors_of(spec(["tab_header", {"title": "T"}]), schema) == []
    assert errors_of(spec(["cols_hide", {"columns": "units"}]), schema) != []


@pytest.mark.parametrize(
    ("methods", "error", "match"),
    [
        ("tab_header", TypeError, r"`methods=` must be a list of the names of GT methods"),
        (("tab_header",), TypeError, r"`methods=` must be a list"),
        (["tab_hedaer"], ValueError, r"has 'tab_hedaer', .* Did you mean 'tab_header'\?"),
        (["as_raw_html"], ValueError, r"has 'as_raw_html', which isn't a GT method that builds"),
        (["fmt"], ValueError, r"`fmt\(\)` can't be in a spec, since it needs a function"),
    ],
)
def test_methods_that_cant_be_in_a_schema_say_why(methods, error, match):
    with pytest.raises(error, match=match):
        spec_schema(methods)


def test_the_schema_describes_the_methods_and_their_arguments():
    found = spec_schema()["$defs"]["call.tab_header"]
    assert found["description"] == "Add a table header."
    title = found["prefixItems"][1]["properties"]["title"]
    assert title["description"] == "Text to be used in the table title."
    # (every method and argument is described, and links are made plain text)
    for name, found in spec_schema()["$defs"].items():
        if name.startswith("call."):
            assert found["description"]
            for argument in found["prefixItems"][1]["properties"].values():
                assert argument["description"] and "](" not in argument["description"]


def test_a_schema_without_descriptions():
    schema = spec_schema(descriptions=False)
    calls = {name: found for name, found in schema["$defs"].items() if name.startswith("call.")}
    assert '"description"' not in json.dumps(calls)
    assert len(json.dumps(schema)) < len(json.dumps(spec_schema())) * 0.6


def test_the_schema_of_a_call():
    found = spec_schema(descriptions=False)["$defs"]["call.tab_header"]
    assert found["prefixItems"][0] == {"const": "tab_header"}
    assert found["minItems"] == 2 and found["items"] is False
    args = found["prefixItems"][1]
    assert args["required"] == ["title"] and args["additionalProperties"] is False
    # (`str | Text` is text, which can be any string)
    assert args["properties"]["title"] == {"$ref": "#/$defs/text"}
    # (a call with no required arguments can leave them out)
    assert spec_schema(descriptions=False)["$defs"]["call.opt_stylize"]["minItems"] == 1
    assert errors_of(spec(["opt_stylize"])) == []
    # (`**kwargs` are any other arguments)
    label = spec_schema(descriptions=False)["$defs"]["call.cols_label"]["prefixItems"][1]
    assert label["additionalProperties"] != False  # noqa: E712


def test_typed_columns_follow_the_schema():
    data = {"typed_columns": {"x": [{"$decimal": "2.675"}, None]}}
    assert errors_of(spec(data=data)) == []
