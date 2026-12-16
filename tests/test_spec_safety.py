"""A spec read without `unsafe=True` can't put HTML or scripts in its table."""

from __future__ import annotations

import inspect
import re
from html.parser import HTMLParser

import pytest

from great_tables import GT, md, spec_schema, style
from great_tables._spec import _Context, apply_call
from great_tables._text import _md_html

# Text that, if it were written in the table as it is, would start a tag, end an attribute's value
# (with `"` or `'`) or link to a script, as it is and in units, math and Markdown links
PAYLOADS = [
    '"><x-evil></style></script><x-evil>',
    "x' onmouseover='alert(1)' {{m^2}}",
    "javascript:alert(1)",
    "<x-evil> {{<x-evil>}} $\\text{<x-evil>}$ $\\href{javascript:alert(1)}{x}$ [a](javascript:x)",
]

DATA = {
    "columns": {
        "s": ["plain", PAYLOADS[0], PAYLOADS[2], PAYLOADS[3]],
        "q": ["https://example.com", PAYLOADS[1], "data:text/html,<x-evil>", "red;}</style>"],
        "n": [1.5, 2.25, -3.0, 4.0],
        "n2": [0.1, 0.2, 0.3, 0.4],
        "d": ["2024-01-01", "2024-02-01", "2024-03-01", "2024-04-01"],
        "b": [True, False, True, False],
        "g": ["A", "A", "B", PAYLOADS[0]],
        "t": ["10:00", "11:30", "12:15", "13:45"],
        "i": ["star", "heart", "star", "check"],
        "w": [
            "https://x.org/a.png",
            'https://x.org/a.png" onerror="alert(1)',
            "https://x.org/<x-evil>.png",
            "https://x.org/a.png' onerror='alert(1)",
        ],
    }
}

# The arguments that each method needs (for the methods that need some)
NEEDS = {
    "cols_hide": {"columns": "n"},
    "cols_unhide": {"columns": "n"},
    "cols_merge": {"columns": ["s", "n"]},
    "cols_merge_n_pct": {"col_n": "n", "col_pct": "n2"},
    "cols_merge_range": {"col_begin": "n", "col_end": "n2"},
    "cols_merge_uncert": {"col_val": "n", "col_uncert": "n2"},
    "cols_move": {"columns": ["s"], "after": "n"},
    "cols_move_to_end": {"columns": "s"},
    "cols_move_to_start": {"columns": "n"},
    "cols_reorder": {"columns": ["n", "s", "q", "n2", "d", "b", "g", "t", "i", "w"]},
    "fmt_date": {"columns": "d"},
    "fmt_datetime": {"columns": "d"},
    "fmt_duration": {"columns": "n", "input_units": "hours"},
    "fmt_icon": {"columns": "i"},
    "fmt_image": {"columns": "w"},
    "fmt_nanoplot": {"columns": "n"},
    "fmt_time": {"columns": "t"},
    "fmt_url": {"as_button": True},
    "opt_table_font": {"font": "Arial"},
    "row_group_order": {"groups": ["B", "A"]},
    "tab_footnote": {"footnote": "note", "locations": {"body": {"columns": "n", "rows": [0]}}},
    "tab_header": {"title": "T"},
    "tab_source_note": {"source_note": "src"},
    "tab_spanner": {"label": "sp", "columns": ["n", "n2"]},
    "tab_stub_indent": {"rows": [0]},
    "tab_stubhead": {"label": "stub"},
    "tab_style": {"style": "text", "locations": "body"},
    "tab_style_body": {"style": {"text": {"weight": "bold"}}, "values": ["plain"]},
    "sub_values": {"values": ["plain"], "replacement": "x"},
    "text_replace": {"pattern": "plain", "replacement": "x"},
}

# (`opt_css()` is refused, `cols_label_with()` needs a function, and a GTI's HTML is checked with a
# smaller table, below)
LEFT_OUT = {"opt_css", "cols_label_with", "opt_interactive"}

SCHEMA = spec_schema(descriptions=False)
METHODS = sorted(
    name[5:] for name in SCHEMA["$defs"] if name.startswith("call.") and name[5:] not in LEFT_OUT
)


class _Finder(HTMLParser):
    """The HTML that a payload put in a table: its tags, attributes and links to scripts."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.found: set[str] = set()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.startswith("x-evil"):
            self.found.add("a tag")
        for key, value in attrs:
            if key.startswith("on") or key.startswith(("'", '"')):
                self.found.add(f"a {key} attribute")
            if key in ("href", "src", "xlink:href") and value:
                url = re.sub(r"[\x00-\x20]", "", value).lower()
                if url.startswith(("javascript:", "data:text", "vbscript:")):
                    self.found.add(f"a {url.split(':')[0]}: {key}")


def found_in(gt: GT, *outputs: str) -> set[str]:
    finder = _Finder()
    for output in outputs or ("html",):
        if output == "html":
            finder.feed(gt.as_raw_html())
        elif output == "inline":
            finder.feed(gt.as_raw_html(inline_css=True))
        else:
            finder.feed(gt.as_raw_html(css="lean"))
    return finder.found


def spec(*calls: list, data: dict | None = None, **gt) -> dict:
    found = {"spec": "great_tables/1", "data": data or DATA}
    if gt:
        found["gt"] = gt
    return {**found, "calls": list(calls)}


def gt_args(name: str) -> dict:
    if name == "row_group_order":
        return {"groupname_col": "g"}
    if name in ("tab_stubhead", "tab_stub_indent"):
        return {"rowname_col": "g"}
    return {}


def found_in_spec(found: dict, *outputs: str) -> set[str]:
    """What the payloads put in the table (nothing, if the spec is refused, or if the table can't
    be made, as when a value of the wrong type is given: BUGS.md)."""
    try:
        return found_in(GT.from_spec(found), *outputs)
    except Exception:  # noqa: BLE001
        return set()


def forms(payload: str) -> list:
    return [payload, {"md": payload}, [payload], {"s": payload}, {"s": {"md": payload}}]


def found_after_call(gt: GT, call: list) -> set[str]:
    """What the payloads put in the table after a spec's call (a quicker `found_in_spec()`, for a
    table that's made once)."""
    try:
        return found_in(apply_call(gt, call, "calls[0]", _Context("spec", "The spec")))
    except Exception:  # noqa: BLE001
        return set()


@pytest.mark.parametrize("name", METHODS)
def test_a_spec_cant_put_html_in_a_table_through_a_methods_arguments(name):
    needs = NEEDS.get(name, {})
    gt = GT.from_spec(spec(**gt_args(name)))
    # (the method can be followed with the arguments it needs, so its arguments are tried)
    GT.from_spec(spec([name, needs], **gt_args(name))).as_raw_html()
    args = SCHEMA["$defs"][f"call.{name}"]["prefixItems"]
    found = {}
    for arg in args[1].get("properties", {}) if len(args) > 1 else []:
        for payload in PAYLOADS:
            for value in forms(payload):
                call = [name, {**needs, arg: value}]
                for kind in found_after_call(gt, call):
                    found.setdefault(kind, call)
    assert found == {}


@pytest.mark.parametrize("name", METHODS)
def test_a_spec_cant_put_html_in_a_table_through_its_data(name):
    needs = NEEDS.get(name, {})
    for gt in (gt_args(name), {"rowname_col": "s", "groupname_col": "g"}):
        assert found_in_spec(spec([name, needs], **gt)) == set()


@pytest.mark.parametrize("name", style.__all__)
def test_a_spec_cant_put_html_in_a_table_through_a_style(name):
    found = {}
    for field in inspect.signature(getattr(style, name)).parameters:
        values = [*(f for p in PAYLOADS for f in forms(p)[:3]), {"from_column": "q"}]
        for value in [*values, {"from_column": "s"}]:
            args = {field: value}
            if name == "borders" and field != "sides":
                args["sides"] = "all"
            calls = [
                ["tab_header", {"title": "T"}],
                ["tab_style", {"style": {name: args}, "locations": ["body", "title"]}],
            ]
            for kind in found_in_spec(spec(*calls), "html", "inline", "lean"):
                found.setdefault(kind, args)
    assert found == {}


@pytest.mark.parametrize("payload", PAYLOADS)
def test_a_spec_cant_put_html_in_a_table_through_its_gt_args(payload):
    for key in ["id", "rowname_col", "groupname_col", "locale"]:
        assert found_in_spec(spec(**{key: payload})) == set()
    names = {"columns": {payload: [1, 2], "x": [3, 4]}}
    assert found_in_spec(spec(["tab_header", {"title": "T"}], data=names)) == set()


def test_a_spec_cant_put_html_in_a_gti():
    calls = [["opt_interactive", {}], ["fmt_markdown", {"columns": "s"}], ["fmt_url", {}]]
    assert found_in_spec(spec(*calls)) == set()


@pytest.mark.parametrize(
    ("call", "match"),
    [
        (["opt_css", {"css": "p {}"}], r"`opt_css\(\)` puts CSS in the table"),
        (
            ["tab_style", {"style": {"css": {"rule": "color: red;"}}, "locations": "body"}],
            r"`calls\[0\]\[1\].style.css` can't be followed: `style.css\(\)` puts CSS",
        ),
        (
            ["tab_options", {"table_additional_css": ["p {}"]}],
            r"`calls\[0\]\[1\].table_additional_css` can't be followed",
        ),
        (
            ["fmt_passthrough", {"columns": "s", "escape": False}],
            r"`fmt_passthrough\(escape=False\)` puts HTML in the table",
        ),
        (
            ["fmt_number", {"columns": "n", "pattern": "<b>{x}</b>"}],
            r"`calls\[0\]\[1\].pattern` can't have a `\"` or a `<` that starts a tag",
        ),
        (
            ["opt_footnote_marks", {"marks": ["*", "x' onclick='y"]}],
            r"`calls\[0\]\[1\].marks\[1\]` can't have quotation marks",
        ),
    ],
)
def test_what_a_spec_cant_do_unless_unsafe(call, match):
    found = spec(call)
    with pytest.raises(ValueError, match=match):
        GT.from_spec(found)
    GT.from_spec(found, unsafe=True).as_raw_html()


def test_a_specs_gt_id_cant_have_html():
    with pytest.raises(ValueError, match=r"The spec's `gt.id` can't have a `\"`"):
        GT.from_spec(spec(id='t"><x-evil>'))
    assert 'id="my-table"' in GT.from_spec(spec(id="my-table")).as_raw_html()


def test_markdown_from_a_spec_has_no_html():
    title = "**Bold** <b>raw</b> [web](https://example.com) [js](javascript:alert(1)) {{m^2}}"
    found = spec(["tab_header", {"title": {"md": title}}])
    header = GT.from_spec(found).as_raw_html()
    assert "<strong>Bold</strong> raw" in header and "<b>" not in header
    assert '<a href="https://example.com">web</a>' in header
    assert '<a href="">js</a>' in header
    assert '<sup style="line-height:0;">2</sup>' in header
    # (with `unsafe=True`, Markdown is read as `md()` reads it)
    assert "<b>raw</b>" in GT.from_spec(found, unsafe=True).as_raw_html()


def test_math_from_a_spec_is_drawn_if_its_safe():
    found = spec(
        ["tab_header", {"title": {"md": "$x^2$"}, "subtitle": {"md": "$\\text{<i>}$"}}],
        ["tab_source_note", {"source_note": {"md": "$\\href{javascript:alert(1)}{x}$"}}],
    )
    header = GT.from_spec(found).as_raw_html()
    assert "<msup><mi>x</mi><mn>2</mn></msup>" in header
    assert "$\\text{&lt;i&gt;}$" in header and "$\\href{javascript:alert(1)}{x}$" in header


def test_data_from_a_spec_has_no_html():
    data = {
        "columns": {
            "m": ["**b** <i>raw</i>", "[js](javascript:x)"],
            "u": ["https://example.com", " JavaScript:alert(1)"],
            "c": ["H2O <i>", "CO2"],
        }
    }
    calls = [
        ["fmt_markdown", {"columns": "m"}],
        ["fmt_url", {"columns": "u"}],
        ["fmt_chem", {"columns": "c"}],
    ]
    out = GT.from_spec(spec(*calls, data=data)).as_raw_html()
    assert "<strong>b</strong> raw" in out and "<i>" not in out
    assert '<a href="https://example.com"' in out
    # (a URL that isn't a web or email address is written as text)
    assert "JavaScript:alert(1)" in out and 'href=" JavaScript' not in out
    assert "&lt;i&gt;" in out
    # (with `unsafe=True`, the data are formatted as by the methods themselves)
    out = GT.from_spec(spec(*calls, data=data), unsafe=True).as_raw_html()
    assert "<i>raw</i>" in out and 'href="JavaScript:alert(1)"' in out


def test_a_spec_cant_read_image_files(tmp_path):
    (tmp_path / "a.png").write_bytes(b"\x89PNG")
    found = spec(
        ["fmt_image", {"columns": "f", "path": str(tmp_path)}],
        data={"columns": {"f": ["a.png"]}},
    )
    with pytest.raises(ValueError, match=r"The image 'a.png' isn't a web address"):
        GT.from_spec(found).as_raw_html()
    assert "data:image/png;base64," in GT.from_spec(found, unsafe=True).as_raw_html()
    web = spec(["fmt_image", {"columns": "f"}], data={"columns": {"f": ["https://x.org/a.png"]}})
    assert 'src="https://x.org/a.png"' in GT.from_spec(web).as_raw_html()


def test_methods_called_directly_are_as_they_were():
    # (only a spec's calls are made safe)
    assert _md_html("<b>raw</b>") == "<b>raw</b>"
    gt = GT.from_spec(spec(["tab_header", {"title": "T"}])).fmt_markdown(columns="s")
    assert "<x-evil>" in gt.as_raw_html()
    assert "<i>x</i>" in GT.from_spec(spec()).tab_header(title=md("<i>x</i>")).as_raw_html()


def test_text_around_units_in_a_plain_label_is_escaped():
    found = GT.from_spec(spec(["cols_label", {"cases": {"n": "<b> {{m^2}}"}}])).as_raw_html()
    assert "&lt;b&gt; m<span" in found
