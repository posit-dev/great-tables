"""The chatlas tool (`great_tables.chatlas`)."""

from __future__ import annotations

import base64
import json
import sys
from types import SimpleNamespace
from typing import Any

import pytest

pytest.importorskip("chatlas")

import nokap  # noqa: E402
import pandas as pd  # noqa: E402
from chatlas.types import ContentImageInline, ContentToolResult  # noqa: E402

from great_tables import _mcp  # noqa: E402
from great_tables.chatlas import table_tool  # noqa: E402

SALES = pd.DataFrame(
    {"region": ["North", "South", "East"], "revenue": [1200.5, 980.0, 1500.25], "units": [3, 4, 5]}
)

PNG = b"\x89PNG\r\n\x1a\n"


def spec(*calls: list, data: Any = None, **gt: Any) -> dict:
    found: dict[str, Any] = {"spec": "great_tables/1", "data": data or {"dataset": "sales"}}
    if gt:
        found["gt"] = gt
    return {**found, "calls": list(calls)}


def description(tool: Any) -> str:
    return tool.schema["function"]["description"]


@pytest.fixture
def no_browser(monkeypatch):
    """A capture that gives a made-up PNG, without a browser."""

    def capture(gt, renderer, **options):
        return SimpleNamespace(
            data=PNG, mime_type="image/png", width=200, height=100, diagnostics=[]
        )

    monkeypatch.setattr(_mcp, "capture", capture)


def test_the_tool_has_its_name_description_and_parameter():
    tool = table_tool(data={"sales": SALES})
    function = tool.schema["function"]
    assert function["name"] == "make_table"
    assert function["parameters"]["required"] == ["spec"]
    assert function["parameters"]["properties"]["spec"]["type"] == "object"
    assert tool.annotations == {
        "title": "Making a table",
        "readOnlyHint": True,
        "idempotentHint": True,
        "openWorldHint": False,
    }
    assert table_tool(name="table").schema["function"]["name"] == "table"


def test_the_description_lists_the_apps_datasets():
    found = description(table_tool(data={"sales": SALES, "one": SALES.head(1)}))
    assert 'which a spec names with {"dataset": name}:' in found
    assert '- "sales" (3 rows): region (str), revenue (f64), units (i64)' in found
    assert '- "one" (1 row):' in found
    assert "great-tables://" not in found and '"path"' not in found
    assert "fmt_currency, fmt_date" in found


def test_the_description_without_datasets_names_the_example_datasets():
    found = description(table_tool())
    assert "The app's datasets" not in found
    assert 'one of Great Tables\' example datasets (like "gtcars"' in found


def test_the_description_says_what_the_model_is_given_back():
    assert "you're given it back (as Markdown)" in description(table_tool(output="markdown"))
    assert "don't write it out again" in description(table_tool())
    found = description(table_tool(display=False))
    assert "doesn't see it, so give them the table in your reply" in found
    assert "first 10 of them" in description(table_tool(max_rows=10))
    assert "fmt_auto()" not in description(table_tool(auto_format=False))


def test_a_registered_tool_keeps_its_description_and_parameter():
    import chatlas

    tool = table_tool(data={"sales": SALES})
    chat = chatlas.ChatOpenAI(api_key="none")
    chat.register_tool(tool)
    registered = chat.get_tools()[0]
    assert registered.schema == tool.schema
    assert registered.annotations == tool.annotations


def test_a_table_of_an_apps_dataset_as_markdown():
    tool = table_tool(data={"sales": SALES}, output="markdown")
    found = tool.func(spec=spec(["tab_header", {"title": "Q3 Sales"}]))
    assert isinstance(found, ContentToolResult)
    assert isinstance(found.value, str)
    assert found.value.startswith("**Q3 Sales**") and "| North  |" in found.value
    assert "1,500.25" in found.value


def test_an_apps_dataset_is_used_over_a_packaged_one():
    tool = table_tool(data={"exibble": SALES}, output="markdown")
    assert "| North  |" in tool.func(spec=spec(data={"dataset": "exibble"})).value


def test_packaged_datasets_and_data_in_the_spec_still_work():
    tool = table_tool(data={"sales": SALES}, output="markdown")
    assert "apricot" in tool.func(spec=spec(data={"dataset": "exibble"})).value
    found = tool.func(spec=spec(data={"records": [{"a": 1, "b": "x"}]})).value
    assert "|   1 | x   |" in found


def test_a_spec_can_be_a_json_string():
    tool = table_tool(data={"sales": SALES}, output="text")
    found = tool.func(spec=json.dumps(spec(["tab_header", {"title": "Q3 Sales"}])))
    assert "Q3 Sales" in found.value and "North" in found.value


def test_a_long_dataset_is_cut_to_max_rows():
    tool = table_tool(data={"sales": pd.concat([SALES] * 10)}, output="markdown", max_rows=4)
    found = tool.func(spec=spec()).value
    assert "The first 4 of 30 rows." in found


def test_an_image_comes_with_the_table_as_markdown_and_in_words(no_browser):
    found = table_tool(data={"sales": SALES}).func(spec=spec(["tab_header", {"title": "T"}]))
    text, image = found.value
    assert text.startswith("**T**")
    assert "Alt text: T. A table with 3 rows and 3 columns" in text
    assert "The image is 200 by 100 pixels." in text
    assert isinstance(image, ContentImageInline)
    assert image.image_content_type == "image/png"
    assert base64.b64decode(image.data or "") == PNG


def test_without_chrome_the_model_is_given_markdown(monkeypatch):
    def capture(gt, renderer, **options):
        raise nokap.ChromeNotFoundError()

    monkeypatch.setattr(_mcp, "capture", capture)
    found = table_tool(data={"sales": SALES}).func(spec=spec()).value
    assert isinstance(found, str) and "| North  |" in found
    assert "Chrome or Chromium wasn't found to draw the table" in found


def test_the_result_shows_the_table_in_shinychat(no_browser):
    pytest.importorskip("htmltools")
    found = table_tool(data={"sales": SALES}).func(spec=spec(["tab_header", {"title": "Q3"}]))
    display = found.extra["display"]
    assert display["title"] == "Made a table"
    assert display["label"] == "Q3"
    assert 'class="gt_table"' in str(display["html"])
    assert display["open"] and display["full_screen"] and not display["show_request"]
    assert display["open_style"] == "framed"


def test_without_htmltools_the_result_has_no_display(monkeypatch):
    monkeypatch.setitem(sys.modules, "htmltools", None)
    found = table_tool(data={"sales": SALES}, output="markdown").func(spec=spec())
    assert "| North  |" in found.value and found.extra is None


def test_a_result_without_display():
    found = table_tool(data={"sales": SALES}, output="markdown", display=False).func(spec=spec())
    assert found.extra is None


@pytest.mark.parametrize(
    "bad, message",
    [
        (
            spec(data={"dataset": "salez"}),
            "unknown dataset: 'salez'. It can be one of 'sales'.",
        ),
        (spec(data={"path": "sales.csv"}), "This tool doesn't read files."),
        ('{"spec": ', "The spec isn't valid JSON"),
        (spec(["fmt_numbr", {}]), "Did you mean 'fmt_number'?"),
        (spec(["fmt_number", {"columns": "price"}]), "price"),
    ],
)
def test_a_mistake_in_a_spec_is_an_error_for_the_model(bad, message):
    with pytest.raises(ValueError) as found:
        table_tool(data={"sales": SALES}, output="markdown").func(spec=bad)
    assert message in str(found.value)


def test_an_unknown_dataset_without_app_datasets_lists_the_packaged_ones():
    with pytest.raises(ValueError, match="'gtcars'"):
        table_tool(output="markdown").func(spec=spec(data={"dataset": "salez"}))


@pytest.mark.parametrize(
    "data, message",
    [
        (SALES, "`data` must be a dictionary of DataFrames by name"),
        ({"sales": [1, 2]}, "`data['sales']` must be a DataFrame, not a list."),
        ({1: SALES}, "`data`'s names must be strings"),
    ],
)
def test_the_data_must_be_dataframes_by_name(data, message):
    with pytest.raises(TypeError) as found:
        table_tool(data=data)
    assert message in str(found.value)


def test_the_tools_options_are_checked():
    with pytest.raises(ValueError, match="`output` must be one of"):
        table_tool(output="jpeg")  # pyright: ignore[reportArgumentType]
    with pytest.raises(ValueError, match="`max_rows` must be at least 1"):
        table_tool(max_rows=0)


@pytest.mark.integration
def test_a_table_as_an_image():
    found = table_tool(data={"sales": SALES}).func(spec=spec(["tab_header", {"title": "T"}]))
    text, image = found.value
    assert "Alt text: T." in text
    assert base64.b64decode(image.data).startswith(PNG)
