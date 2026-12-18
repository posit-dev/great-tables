"""The MCP server (`great_tables.mcp`), and what its tools do (`great_tables._mcp`)."""

from __future__ import annotations

import base64
import hashlib
import json
from pathlib import Path
from typing import Any

import pytest

pytest.importorskip("mcp")

import anyio  # noqa: E402
import mcp.types as types  # noqa: E402
from mcp import Client  # noqa: E402
from mcp.client.extension import ClientExtension  # noqa: E402
from mcp.shared.exceptions import MCPError  # noqa: E402
from pydantic import TypeAdapter  # noqa: E402

import great_tables.mcp as gt_mcp  # noqa: E402
from great_tables import _mcp  # noqa: E402
from great_tables._export import _gridwell_png_problem  # noqa: E402

SKILLS_DIR = Path(__file__).parents[1] / "skills"


def spec(*calls: list, data: dict | None = None, **gt: Any) -> dict:
    found: dict[str, Any] = {"spec": "great_tables/1", "data": data or {"dataset": "exibble"}}
    if gt:
        found["gt"] = gt
    return {**found, "calls": list(calls)}


class _Apps(ClientExtension):
    """A client that can show an MCP Apps view."""

    identifier = "io.modelcontextprotocol/ui"

    def settings(self) -> dict[str, Any]:
        return {"mimeTypes": ["text/html;profile=mcp-app"]}


def run(test, *, roots: list[Path] | None = None, apps: bool = False, mode: str = "auto"):
    """Run `test(client)` with a client of the server (that lists `roots`, if given)."""

    async def list_roots(_: Any) -> types.ListRootsResult:
        return types.ListRootsResult(roots=[types.Root(uri=root.as_uri()) for root in roots or []])

    async def main() -> Any:
        async with Client(
            gt_mcp.server,
            list_roots_callback=list_roots if roots is not None else None,
            extensions=[_Apps()] if apps else None,
            mode=mode,  # pyright: ignore[reportArgumentType]
        ) as client:
            return await test(client)

    return anyio.run(main)


def call(name: str, arguments: dict[str, Any], **options: Any) -> types.CallToolResult:
    async def test(client: Client) -> types.CallToolResult:
        return await client.call_tool(name, arguments)

    return run(test, **options)


async def request(client: Client, method: str, params: dict[str, Any]) -> dict[str, Any]:
    found = types.Request[Any, Any](method=method, params=params)
    return await client.session.send_request(found, TypeAdapter(dict[str, Any]))


def text(result: types.CallToolResult, index: int = 0) -> str:
    content = result.content[index]
    assert isinstance(content, types.TextContent)
    return content.text


# The skill ----


def test_the_skills_are_the_repositorys():
    # (a wheel has `skills/` as `great_tables/_skills/`, which `setup.py` copies there)
    names = sorted(path.parent.name for path in SKILLS_DIR.glob("*/SKILL.md"))
    assert _mcp.skill_names() == ("great-tables", "great-tables-markdown", "great-tables-mcp")
    assert list(_mcp.skill_names()) == names
    for name in names:
        folder = SKILLS_DIR / name
        repo = {
            path.relative_to(folder).as_posix(): path.read_bytes().replace(b"\r\n", b"\n")
            for path in folder.rglob("*.md")
        }
        assert _mcp.skill_files(name) == repo


def test_the_skills_frontmatter():
    for name in _mcp.skill_names():
        found = _mcp.frontmatter(_mcp.skill_files(name)["SKILL.md"].decode())
        assert found["name"] == name
        assert found["description"]
    found = _mcp.frontmatter(_mcp.skill_files("great-tables")["SKILL.md"].decode())
    assert found["description"].startswith("Build display tables in Python")
    with pytest.raises(ValueError, match="isn't plain"):
        _mcp.frontmatter('---\nname: "quoted"\n---\n')
    with pytest.raises(ValueError, match="no frontmatter"):
        _mcp.frontmatter("# A skill\n")


def test_skills_list_and_get():
    async def test(client: Client) -> None:
        listed = await request(client, "skills/list", {})
        assert listed["skills"] == [_mcp.skill_entry(name) for name in _mcp.skill_names()]
        assert [entry["uri"] for entry in listed["skills"]] == [
            "skill://great-tables/SKILL.md",
            "skill://great-tables-markdown/SKILL.md",
            "skill://great-tables-mcp/SKILL.md",
        ]
        assert [r["uri"] for r in listed["skills"][0]["resources"]] == [
            "skill://great-tables/SKILL.md",
            "skill://great-tables/references/api.md",
            "skill://great-tables/references/examples.md",
            "skill://great-tables/references/output.md",
        ]
        # (each file's digest and size are those of what `resources/read` gives)
        for entry in listed["skills"]:
            for resource in entry["resources"]:
                read = await client.read_resource(resource["uri"])
                content = read.contents[0]
                assert isinstance(content, types.TextResourceContents)
                assert content.mime_type == "text/markdown"
                data = content.text.encode("utf-8")
                assert resource["digest"] == f"sha256:{hashlib.sha256(data).hexdigest()}"
                assert resource["size"] == len(data)

            got = await request(client, "skills/get", {"uri": entry["uri"]})
            assert got["skill"] == entry
        with pytest.raises(MCPError) as e:
            await request(client, "skills/get", {"uri": "skill://other/SKILL.md"})
        assert e.value.error.code == -32602

        capabilities = client.server_capabilities
        assert capabilities is not None and capabilities.extensions is not None
        assert capabilities.extensions["io.modelcontextprotocol/skills"] == {}

    run(test)


def test_the_skills_point_to_each_other():
    assert "skill://great-tables/SKILL.md" in gt_mcp.INSTRUCTIONS
    assert "skill://great-tables-mcp/SKILL.md" in gt_mcp.INSTRUCTIONS
    mcp_skill = _mcp.skill_files("great-tables-mcp")["SKILL.md"].decode()
    assert "skill://great-tables/SKILL.md" in mcp_skill
    main_skill = _mcp.skill_files("great-tables")["SKILL.md"].decode()
    assert "great-tables-mcp" in main_skill and "great-tables-markdown" in main_skill
    assert "references/output.md" in main_skill


# Tables ----


def test_build_shows_the_first_rows():
    table = _mcp.build(spec(), max_rows=3)
    assert (table.rows, table.shown) == (8, 3)
    found = _mcp.render(table, "markdown").text
    assert "durian" not in found and "The first 3 of 8 rows." in found
    assert "first" not in _mcp.render(_mcp.build(spec(), max_rows=8), "markdown").text
    assert _mcp.build(spec(), max_rows=None).shown == 8


def test_build_formats_columns_unless_asked_not_to():
    data = {"columns": {"x": [1234567.5, 2.25]}}
    assert "1.235\u00a0×\u00a010⁶" in _mcp.render(_mcp.build(spec(data=data)), "markdown").text
    found = _mcp.render(_mcp.build(spec(data=data), auto_format=False), "markdown").text
    assert "1234567.5" in found


def test_build_reads_a_spec_as_json_text():
    found = _mcp.build(json.dumps(spec(["tab_header", {"title": "T"}])))
    assert "**T**" in _mcp.render(found, "markdown").text
    with pytest.raises(ValueError, match="isn't valid JSON"):
        _mcp.build("{")
    with pytest.raises(ValueError, match="has no `data`"):
        _mcp.build({"spec": "great_tables/1"})


def test_a_calls_error_says_which_call():
    with pytest.raises(ValueError, match=r"`calls\[1\]` \(`fmt_number\(\)`\) failed"):
        _mcp.build(spec(["tab_header", {"title": "T"}], ["fmt_number", {"columns": "nope"}]))


def test_build_is_sandboxed():
    found = _mcp.build(spec(["tab_header", {"title": {"md": "<b>x</b>"}}]))
    assert "<b>" not in found.gt.as_raw_html()
    with pytest.raises(ValueError, match="puts CSS in the table"):
        _mcp.build(spec(["opt_css", {"css": "p {}"}]))


def test_outputs():
    table = _mcp.build(spec(["tab_header", {"title": "T"}]), max_rows=2)
    assert _mcp.render(table, "markdown").text.startswith("**T**")
    assert _mcp.render(table, "text").text.startswith("T\n┌")
    found = _mcp.render(table, "html", view=True)
    assert "<table" in found.text and found.html is not None and "<table" in found.html
    assert _mcp.render(table, "markdown").html is None
    with pytest.raises(ValueError, match="`output` must be one of"):
        _mcp.render(table, "svg")  # pyright: ignore[reportArgumentType]


def test_an_interactive_tables_html_for_the_model_has_no_script():
    table = _mcp.build(spec(["opt_interactive", {}]))
    found = _mcp.render(table, "html", view=True)
    assert "<script" not in found.text
    assert found.html is not None and "<script" in found.html


def test_local_paths(tmp_path: Path):
    (tmp_path / "a").mkdir()
    assert _mcp.local_path("a/b.csv", [tmp_path]) == (tmp_path / "a" / "b.csv").resolve()
    assert _mcp.local_path(str(tmp_path / "b.csv"), [tmp_path / "a", tmp_path]).name == "b.csv"
    with pytest.raises(ValueError, match="isn't in a directory this server may use"):
        _mcp.local_path("../b.csv", [tmp_path / "a"])
    with pytest.raises(ValueError, match="no directory was allowed"):
        _mcp.local_path("b.csv", [])


def test_a_specs_file_is_read_only_in_the_directories(tmp_path: Path):
    (tmp_path / "d.csv").write_text("a,b\n1,2\n")
    found = spec(data={"path": "d.csv"})
    assert _mcp.build(found, dirs=[tmp_path]).rows == 1
    with pytest.raises(ValueError, match="isn't in a directory"):
        _mcp.build(spec(data={"path": str(tmp_path / "d.csv")}), dirs=[tmp_path / "x"])


def test_export(tmp_path: Path):
    table = _mcp.build(spec(), max_rows=None)
    found = _mcp.export(table, tmp_path / "t.html")
    assert found == {
        "path": str(tmp_path / "t.html"),
        "format": "HTML",
        "bytes": (tmp_path / "t.html").stat().st_size,
        "rows": 8,
    }
    assert (tmp_path / "t.html").read_text().startswith("<!DOCTYPE html>")
    _mcp.export(table, tmp_path / "t.tex")
    assert "\\begin{" in (tmp_path / "t.tex").read_text()
    with pytest.raises(ValueError, match="must end in one of"):
        _mcp.export(table, tmp_path / "t.txt")
    with pytest.raises(ValueError, match="doesn't exist"):
        _mcp.export(table, tmp_path / "x" / "t.html")
    with pytest.raises(ValueError, match="can only be exported to HTML"):
        _mcp.export(_mcp.build(spec(["opt_interactive", {}])), tmp_path / "t.tex")


def test_validate():
    found = _mcp.validate(spec(["fmt_number", {"columns": "num"}]))
    assert found["valid"] and found["rows"] == 8 and "num" in found["columns"]
    assert '.fmt_auto()\n    .fmt_number(columns="num")' in found["python"]
    assert ".fmt_auto()" not in _mcp.validate(spec(), auto_format=False)["python"]
    found = _mcp.validate(spec(["fmt_number", {"columns": "nope"}]))
    assert found == {
        "valid": False,
        "error": (
            "The spec's `calls[0]` (`fmt_number()`) failed: The table has no column named 'nope'."
        ),
    }


def test_from_markdown():
    found = _mcp.from_markdown(
        "| a | b |\n|---|--:|\n| x | 2 |", calls=[["tab_header", {"title": "T"}]]
    )
    assert found["data"] == {"columns": {"a": ["x"], "b": [2]}}
    assert found["calls"][-1] == ["tab_header", {"title": "T"}]


# Resources ----


def test_methods_pages():
    # (`opt_css()` puts CSS in the table, which a spec can't)
    assert "tab_header" in _mcp.method_names() and "opt_css" not in _mcp.method_names()
    assert "- `tab_header()`: Add a table header." in _mcp.methods_page()
    found = _mcp.method_page("tab_header")
    assert found.startswith("# tab_header()") and "Parameters\n----------" in found
    assert "Examples\n--------" not in found
    with pytest.raises(ValueError, match="isn't a GT method that a spec can call"):
        _mcp.method_page("as_raw_html")


def test_themes_page():
    found = _mcp.themes_page()
    assert "`opt_stylize()`" in found and '`"gray"`' in found
    assert "- `opt_row_striping()`" in found


def test_datasets():
    found = {dataset["name"]: dataset for dataset in _mcp.datasets()}
    assert found["exibble"]["rows"] == 8
    assert list(found["exibble"]["columns"])[:2] == ["num", "char"]


def test_resources():
    async def test(client: Client) -> None:
        listed = {str(r.uri) for r in (await client.list_resources()).resources}
        assert {
            "great-tables://spec/schema",
            "great-tables://methods",
            "great-tables://themes",
            "great-tables://datasets",
            "ui://great-tables/table.html",
            "skill://great-tables/SKILL.md",
        } <= listed
        templates = (await client.list_resource_templates()).resource_templates
        assert [t.uri_template for t in templates] == ["great-tables://methods/{name}"]

        read = await client.read_resource("great-tables://methods/fmt_number")
        content = read.contents[0]
        assert isinstance(content, types.TextResourceContents)
        assert content.text.startswith("# fmt_number()")

        read = await client.read_resource("great-tables://spec/schema")
        content = read.contents[0]
        assert isinstance(content, types.TextResourceContents)
        assert json.loads(content.text)["$defs"]["call.tab_header"]

        ref = types.ResourceTemplateReference(
            type="ref/resource", uri="great-tables://methods/{name}"
        )
        found = await client.complete(ref, {"name": "name", "value": "tab_sp"})
        assert found.completion.values == ["tab_spanner", "tab_spanner_delim"]

        view = (await client.read_resource("ui://great-tables/table.html")).contents[0]
        assert isinstance(view, types.TextResourceContents)
        assert view.mime_type == "text/html;profile=mcp-app"
        assert "ui/initialize" in view.text

    run(test)


# Tools ----


def test_the_tools():
    async def test(client: Client) -> None:
        tools = {tool.name: tool for tool in (await client.list_tools()).tools}
        assert sorted(tools) == [
            "doctor",
            "export_table",
            "markdown_to_table",
            "render_table",
            "spec_schema",
            "table_from_file",
            "validate_spec",
        ]
        for name in ("render_table", "table_from_file", "markdown_to_table"):
            assert tools[name].meta == {"ui": {"resourceUri": "ui://great-tables/table.html"}}
        # (a tool's roots aren't one of its arguments)
        assert "roots" not in tools["render_table"].input_schema["properties"]
        assert tools["spec_schema"].input_schema["required"] == ["methods"]
        assert '"spec": "great_tables/1"' in (tools["render_table"].description or "")
        assert tools["render_table"].output_schema is None

    run(test)


def test_render_table():
    found = call("render_table", {"spec": spec(), "output": "markdown", "max_rows": 2})
    assert not found.is_error
    assert "| apricot" in text(found) and "The first 2 of 8 rows." in text(found)
    assert gt_mcp.HTML_META not in (found.meta or {})


def test_the_view_gets_the_tables_html():
    found = call("render_table", {"spec": spec(), "output": "markdown"}, apps=True)
    assert found.meta is not None and "<table" in found.meta[gt_mcp.HTML_META]


def test_a_tools_error_is_shown_to_the_model():
    found = call("render_table", {"spec": spec(["fmt_number", {"columns": "nope"}])})
    assert found.is_error
    assert "The table has no column named 'nope'." in text(found)
    found = call("render_table", {"spec": spec(), "output": "markdown", "max_rows": 0})
    assert found.is_error


@pytest.mark.parametrize("mode", ["auto", "legacy"])
def test_files_are_read_in_the_clients_roots(tmp_path: Path, mode: str):
    (tmp_path / "d.csv").write_text("a,b\n1,2\n3,4\n")
    found = call("table_from_file", {"path": "d.csv", "output": "markdown"}, roots=[tmp_path])
    assert not found.is_error and "|   3 |   4 |" in text(found)

    found = call(
        "table_from_file",
        {"path": str(tmp_path / "d.csv"), "output": "markdown"},
        roots=[tmp_path / "x"],
        mode=mode,
    )
    assert found.is_error and "isn't in a directory this server may use" in text(found)

    found = call(
        "render_table",
        {"spec": spec(data={"path": "d.csv"}), "output": "markdown"},
        roots=[tmp_path],
        mode=mode,
    )
    assert not found.is_error and "|   1 |   2 |" in text(found)


def test_the_allowed_files_take_the_place_of_the_roots(tmp_path: Path, monkeypatch):
    (tmp_path / "d.csv").write_text("a\n1\n")
    monkeypatch.setattr(gt_mcp, "_settings", gt_mcp._Settings(allow_files=(tmp_path,)))
    found = call("table_from_file", {"path": "d.csv", "output": "markdown"}, roots=[tmp_path / "x"])
    assert not found.is_error


def test_no_directory_is_allowed_if_the_server_runs_in_a_drives_root(monkeypatch):
    monkeypatch.chdir(Path.cwd().anchor)
    assert gt_mcp._dirs(None) == ()
    found = call("table_from_file", {"path": "d.csv", "output": "markdown"})
    assert found.is_error and "no directory was allowed" in text(found)


def test_export_table(tmp_path: Path):
    found = call("export_table", {"spec": spec(), "path": "t.html"}, roots=[tmp_path])
    assert not found.is_error
    assert json.loads(text(found))["path"] == str((tmp_path / "t.html").resolve())
    found = call("export_table", {"spec": spec(), "path": "../t.html"}, roots=[tmp_path])
    assert found.is_error and "isn't in a directory" in text(found)


def test_markdown_to_table():
    found = call(
        "markdown_to_table",
        {"markdown": "| a | b |\n|---|---|\n| 1 | 2 |", "output": "markdown"},
    )
    assert not found.is_error and "|   1 |   2 |" in text(found)
    spec_text = text(found, 1)
    assert spec_text.startswith("The table's spec: ")
    assert json.loads(spec_text.removeprefix("The table's spec: "))["spec"] == "great_tables/1"


def test_validate_spec_and_spec_schema():
    found = json.loads(text(call("validate_spec", {"spec": spec()})))
    assert found["valid"] and found["python"].startswith("from great_tables import GT")
    found = json.loads(text(call("spec_schema", {"methods": ["tab_header"]})))
    assert "call.tab_header" in found["$defs"] and "call.fmt_number" not in found["$defs"]
    assert call("spec_schema", {"methods": ["nope"]}).is_error


def test_make_table_prompt():
    async def test(client: Client) -> None:
        found = await client.get_prompt("make_table", {"request": "a table", "path": "d.csv"})
        message = found.messages[0].content
        assert isinstance(message, types.TextContent)
        assert "a table" in message.text and "`d.csv`" in message.text

    run(test)


def test_arguments(tmp_path: Path):
    assert gt_mcp._arguments([]) == gt_mcp._Settings()
    found = gt_mcp._arguments(["--allow-files", str(tmp_path), "--allow-network"])
    assert found == gt_mcp._Settings(allow_files=(tmp_path,), allow_network=True)


# With a browser ----


@pytest.mark.integration
def test_render_table_as_an_image():
    found = call("render_table", {"spec": spec(["tab_header", {"title": "T"}])})
    assert not found.is_error
    assert "**T**" in text(found) and "Alt text: T. A table with 8 rows" in text(found)
    image = found.content[1]
    assert isinstance(image, types.ImageContent) and image.mime_type == "image/png"
    assert base64.b64decode(image.data).startswith(b"\x89PNG")


@pytest.mark.integration
def test_export_table_as_an_image_and_a_pdf(tmp_path: Path):
    for name in ("t.png", "t.pdf"):
        found = call("export_table", {"spec": spec(), "path": name}, roots=[tmp_path])
        assert not found.is_error, text(found)
    assert (tmp_path / "t.png").read_bytes().startswith(b"\x89PNG")
    assert (tmp_path / "t.pdf").read_bytes().startswith(b"%PDF")


@pytest.mark.integration
def test_doctor(tmp_path: Path):
    found = json.loads(text(call("doctor", {}, roots=[tmp_path])))
    assert found["browser"]["test"] == "passed"
    problem = _gridwell_png_problem()
    if problem is None:
        assert found["png_without_a_browser"] == {"available": True, "engine": "gridwell"}
    else:
        assert found["png_without_a_browser"] == {"available": False, "why": problem}
    assert found["files"] == [str(tmp_path)]
    assert found["packages"]["mcp"]
