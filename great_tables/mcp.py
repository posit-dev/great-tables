"""The Great Tables MCP server, which makes tables from specs for an agent. Run it with
`great-tables-mcp` (or `python -m great_tables.mcp`): it talks to the client on stdin and stdout.

It needs the mcp package: `pip install "great_tables[mcp]"`.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import threading
from collections.abc import AsyncGenerator, Generator, Sequence
from contextlib import asynccontextmanager, contextmanager
from dataclasses import dataclass
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import TYPE_CHECKING, Annotated, Any, Literal, cast
from urllib.parse import urlsplit
from urllib.request import url2pathname

import anyio
import anyio.to_thread

try:
    from mcp.server.apps import Apps, client_supports_apps
except ImportError as e:  # pragma: no cover
    raise ImportError(
        'The Great Tables MCP server needs the mcp package: pip install "great_tables[mcp]"'
    ) from e
from mcp.server.extension import Extension, MethodBinding, ResourceBinding
from mcp.server.mcpserver import Context, ListRoots, MCPServer, Resolve
from mcp.server.mcpserver.exceptions import ToolError
from mcp.server.mcpserver.resources import TextResource
from mcp.shared.exceptions import MCPError
from mcp.types import (
    CallToolResult,
    Completion,
    CompletionArgument,
    CompletionContext,
    ImageContent,
    ListRootsResult,
    PaginatedRequestParams,
    PromptReference,
    RequestParams,
    ResourceTemplateReference,
    TextContent,
    ToolAnnotations,
)
from pydantic import Field

from . import _mcp
from ._export import _BROWSER_FORMATS, _gridwell_png_problem
from ._mcp import MAX_ROWS, MAX_SIZE, SPEC_BRIEF, Output
from ._spec import SPEC
from ._spec_schema import spec_schema as _spec_schema

if TYPE_CHECKING:
    from mcp.server.context import ServerRequestContext
    from nokap import Renderer


@dataclass(frozen=True)
class _Settings:
    """What the server was started with."""

    # The directories files may be read from and written to, instead of the client's roots
    allow_files: tuple[Path, ...] | None = None
    # Whether a table drawn by the browser may load what it links to (like images and fonts)
    allow_network: bool = False


_settings = _Settings()


# The browser ----

# The browser that draws tables: started by the first table, kept for the ones after, and
# replaced if it stops
_renderer: Renderer | None = None
_renderer_lock = threading.Lock()


def _get_renderer() -> Renderer:
    global _renderer
    from nokap import Renderer

    with _renderer_lock:
        if _renderer is not None and not _renderer.browser.is_alive():
            _renderer.close()
            _renderer = None
        if _renderer is None:
            _renderer = Renderer()
        return _renderer


def _close_renderer() -> None:
    global _renderer
    with _renderer_lock:
        renderer, _renderer = _renderer, None
    if renderer is not None:
        renderer.close()


@asynccontextmanager
async def _lifespan(_: MCPServer[Any]) -> AsyncGenerator[dict[str, Any]]:
    """Close the browser when the server stops."""
    try:
        yield {}
    finally:
        # (even when the server is stopped by cancellation)
        with anyio.CancelScope(shield=True):
            await anyio.to_thread.run_sync(_close_renderer)


# The skills, as SEP-2640 serves them ----


class _ListSkillsParams(PaginatedRequestParams):
    pass


class _GetSkillParams(RequestParams):
    uri: str


async def _list_skills(_: ServerRequestContext[Any, Any], params: _ListSkillsParams) -> Any:
    return {"skills": [_mcp.skill_entry(name) for name in _mcp.skill_names()]}


async def _get_skill(_: ServerRequestContext[Any, Any], params: _GetSkillParams) -> Any:
    for name in _mcp.skill_names():
        if params.uri == _mcp.skill_uri(name):
            return {"skill": _mcp.skill_entry(name)}
    raise MCPError(-32602, f"This server has no skill at {params.uri!r}.")


class _Skills(Extension):
    """The Great Tables skills (the repository's `skills/`), as resources."""

    identifier = "io.modelcontextprotocol/skills"

    def resources(self) -> Sequence[ResourceBinding]:
        found: list[ResourceBinding] = []
        for name in _mcp.skill_names():
            about = _mcp.skill_entry(name)["frontmatter"]
            for path, content in _mcp.skill_files(name).items():
                skill = path == "SKILL.md"
                resource = TextResource(
                    uri=_mcp.skill_uri(name, path),
                    name=about["name"] if skill else f"{name}/{path}",
                    description=about["description"] if skill else None,
                    mime_type="text/markdown",
                    text=content.decode("utf-8"),
                )
                found.append(ResourceBinding(resource=resource))
        return found

    def methods(self) -> Sequence[MethodBinding]:
        return [
            MethodBinding("skills/list", _ListSkillsParams, _list_skills),
            MethodBinding("skills/get", _GetSkillParams, _get_skill),
        ]


# The view (MCP Apps) ----

VIEW_URI = "ui://great-tables/table.html"

# The table's HTML, in a tool result's `_meta`, for the view (and not the model)
HTML_META = "great-tables/html"

_VIEW = """\
<!doctype html>
<html>
<head>
<meta charset="utf-8">
<style>
body { margin: 0; padding: 8px; font-family: system-ui, sans-serif; }
#table { overflow-x: auto; }
pre { white-space: pre-wrap; }
</style>
</head>
<body>
<div id="table"></div>
<script>
(() => {
  const target = document.getElementById("table");
  const send = (message) => window.parent.postMessage({ jsonrpc: "2.0", ...message }, "*");

  const show = (result) => {
    const html = result && result._meta && result._meta["great-tables/html"];
    if (typeof html !== "string") {
      const text = ((result && result.content) || [])
        .filter((item) => item.type === "text")
        .map((item) => item.text)
        .join("\\n\\n");
      const pre = document.createElement("pre");
      pre.textContent = text;
      target.replaceChildren(pre);
      return;
    }
    target.innerHTML = html;
    // (a script set with innerHTML doesn't run, so each is made again)
    for (const old of target.querySelectorAll("script")) {
      const script = document.createElement("script");
      for (const attr of old.attributes) script.setAttribute(attr.name, attr.value);
      script.textContent = old.textContent;
      old.replaceWith(script);
    }
  };

  window.addEventListener("message", (event) => {
    const message = event.data;
    if (event.source !== window.parent || !message || message.jsonrpc !== "2.0") return;
    if (message.id === 1 && message.method === undefined) {
      send({ method: "ui/notifications/initialized" });
    } else if (message.method === "ui/notifications/tool-result") {
      show(message.params);
    } else if (message.method === "ui/resource-teardown") {
      send({ id: message.id, result: {} });
    } else if (message.id !== undefined && message.method !== undefined) {
      send({ id: message.id, error: { code: -32601, message: "Method not found" } });
    }
  });

  send({
    id: 1,
    method: "ui/initialize",
    params: {
      appInfo: { name: "great-tables", version: "__VERSION__" },
      appCapabilities: {},
      protocolVersion: "2026-01-26",
    },
  });

  new ResizeObserver(() => {
    const page = document.documentElement;
    send({
      method: "ui/notifications/size-changed",
      params: { width: page.scrollWidth, height: page.scrollHeight },
    });
  }).observe(document.body);
})();
</script>
</body>
</html>
"""


def _version(package: str) -> str | None:
    try:
        return version(package)
    except PackageNotFoundError:
        return None


apps = Apps()
apps.add_html_resource(
    VIEW_URI,
    _VIEW.replace("__VERSION__", _version("great_tables") or "0"),
    name="Table",
    description="The table a tool made, as it looks on a web page.",
    prefers_border=False,
)


# The server ----

INSTRUCTIONS = f"""\
This server makes display tables with Great Tables from a spec: a JSON object with a table's data \
and the GT methods to call on it ({SPEC}). Read the skills at skill://great-tables-mcp/SKILL.md \
(writing specs and using these tools) and skill://great-tables/SKILL.md (making a good table).

- `render_table` makes a table from a spec, and shows it to you as an image (with the table as \
Markdown), or as Markdown, text or HTML.
- `table_from_file` makes one from a CSV, TSV, Parquet, JSON or NDJSON file, and \
`markdown_to_table` from a Markdown table.
- `validate_spec` checks a spec and gives the Python code that makes its table.
- `export_table` writes a table to a file: HTML, an image, a PDF, Word, Excel, PowerPoint, RTF, \
Typst, SVG or LaTeX.
- `spec_schema` gives the JSON Schema of the methods you'll call; great-tables://methods lists \
them, and great-tables://datasets the datasets a spec can name.

A table shows at most `max_rows` rows of its data (50, unless you ask for more). Formats are \
chosen for the data's columns (with `fmt_auto()`) before the spec's calls, unless \
`auto_format` is false. A spec can't put HTML or CSS in its table.\
"""


# Files ----


def _root_path(uri: str) -> Path | None:
    """The directory a root's `file:` URI names (or None, for another kind of URI)."""
    parts = urlsplit(uri)
    if parts.scheme != "file" or parts.netloc not in ("", "localhost"):
        return None
    return Path(url2pathname(parts.path))


def _asks_roots(ctx: Context) -> ListRoots | None:
    """The request for the client's roots, if they're needed and it has them."""
    if _settings.allow_files is not None:
        return None
    capabilities = ctx.client_capabilities
    return ListRoots() if capabilities is not None and capabilities.roots is not None else None


def _roots(ctx: Context) -> ListRoots | None:
    return _asks_roots(ctx)


def _roots_for_spec(ctx: Context, spec: Any) -> ListRoots | None:
    return _asks_roots(ctx) if _mcp.names_file(_parsed(spec)) else None


# (A tool's `roots` is keyword-only, with no default: on Python 3.10, a `None` default makes
# `get_type_hints()` wrap its annotation in `Optional[...]`, which the SDK refuses)


def _dirs(roots: ListRootsResult | None) -> tuple[Path, ...]:
    """The directories files may be read from and written to: those the server was started
    with, or else the client's roots, or else the working directory (unless it's a drive's
    root, as when a client starts the server in `/`)."""
    if _settings.allow_files is not None:
        return _settings.allow_files
    if roots is not None:
        found = tuple(path for root in roots.roots if (path := _root_path(str(root.uri))))
        if found:
            return found
    cwd = Path.cwd()
    return () if cwd == Path(cwd.anchor) else (cwd,)


def _parsed(spec: Any) -> Any:
    if isinstance(spec, str):
        try:
            return json.loads(spec)
        except json.JSONDecodeError:
            return spec
    return spec


@contextmanager
def _tool_errors() -> Generator[None]:
    """Give an error to the model (which sees only a generic message for an exception that
    isn't a `ToolError`)."""
    try:
        yield
    except ToolError:
        raise
    except Exception as e:
        raise ToolError(_mcp._message(e)) from e


def _result(rendered: _mcp.Rendered, ctx: Context, *extra: str) -> CallToolResult:
    content: list[Any] = [TextContent(type="text", text=rendered.text)]
    content += [TextContent(type="text", text=text) for text in extra]
    if rendered.image is not None:
        import base64

        data = base64.b64encode(rendered.image).decode("ascii")
        content.append(
            ImageContent(type="image", data=data, mime_type=cast(str, rendered.mime_type))
        )
    result = CallToolResult(content=content)
    if rendered.html is not None:
        result.meta = {HTML_META: rendered.html}
    return result


def _render(table: _mcp.Table, ctx: Context, output: Output, **options: Any) -> _mcp.Rendered:
    return _mcp.render(
        table,
        output,
        renderer=_get_renderer if output == "png" else None,
        block_network=not _settings.allow_network,
        view=client_supports_apps(ctx),
        **options,
    )


# Tools ----

_READS = ToolAnnotations(read_only_hint=True, idempotent_hint=True, open_world_hint=False)

SpecArg = Annotated[dict[str, Any], Field(description="The table's spec.")]
OutputArg = Annotated[
    Output,
    Field(
        description=(
            "How you're shown the table: `png` (an image, with the table as Markdown and in "
            "words), `markdown`, `text` (as a terminal shows it) or `html`."
        )
    ),
]
MaxRowsArg = Annotated[
    int,
    Field(
        ge=1,
        le=1000,
        description="The most rows of the data to show (a source note says if it has more).",
    ),
]
AutoFormatArg = Annotated[
    bool,
    Field(description="Format the columns for their data (`fmt_auto()`) before the spec's calls."),
]
MaxSizeArg = Annotated[
    int, Field(ge=100, le=8000, description="The longest the image's width or height may be.")
]
ColorSchemeArg = Annotated[
    Literal["light", "dark"],
    Field(description="The color scheme the browser draws the image in (gridwell draws light)."),
]


@apps.tool(
    resource_uri=VIEW_URI,
    name="render_table",
    title="Make a table",
    description=f"Make a table from a spec, and see it.\n\n{SPEC_BRIEF}",
    annotations=_READS,
    structured_output=False,
)
def render_table(
    ctx: Context,
    spec: SpecArg,
    output: OutputArg = "png",
    auto_format: AutoFormatArg = True,
    max_rows: MaxRowsArg = MAX_ROWS,
    max_size: MaxSizeArg = MAX_SIZE,
    color_scheme: ColorSchemeArg = "light",
    *,
    roots: Annotated[ListRootsResult | None, Resolve(_roots_for_spec)],
) -> CallToolResult:
    with _tool_errors():
        table = _mcp.build(spec, dirs=_dirs(roots), auto_format=auto_format, max_rows=max_rows)
        rendered = _render(table, ctx, output, max_size=max_size, color_scheme=color_scheme)
        return _result(rendered, ctx)


@apps.tool(
    resource_uri=VIEW_URI,
    name="table_from_file",
    title="Make a table from a file",
    description=(
        "Make a table from a CSV, TSV, Parquet, JSON or NDJSON file (in a directory this server "
        "may read), and see it. `calls` and `gt` are a spec's (see `render_table`)."
    ),
    annotations=_READS,
    structured_output=False,
)
def table_from_file(
    ctx: Context,
    path: Annotated[str, Field(description="The file (a relative path is in the first root).")],
    calls: Annotated[
        list[Any] | None, Field(description="GT methods to call, each [method, {argument: value}].")
    ] = None,
    gt: Annotated[
        dict[str, Any] | None,
        Field(description='The arguments for GT(), like "rowname_col" and "groupname_col".'),
    ] = None,
    output: OutputArg = "png",
    auto_format: AutoFormatArg = True,
    max_rows: MaxRowsArg = MAX_ROWS,
    *,
    roots: Annotated[ListRootsResult | None, Resolve(_roots)],
) -> CallToolResult:
    spec: dict[str, Any] = {"spec": SPEC, "data": {"path": path}}
    if gt is not None:
        spec["gt"] = gt
    spec["calls"] = calls or []
    with _tool_errors():
        table = _mcp.build(spec, dirs=_dirs(roots), auto_format=auto_format, max_rows=max_rows)
        return _result(_render(table, ctx, output), ctx)


@apps.tool(
    resource_uri=VIEW_URI,
    name="markdown_to_table",
    title="Make a table from Markdown",
    description=(
        "Make a table from a Markdown table (its alignment, the Markdown in its cells and a "
        "`<!-- gt: -->` directive before it are kept), and see it. Gives the table's spec too, "
        "to change it with `render_table`."
    ),
    annotations=_READS,
    structured_output=False,
)
def markdown_to_table(
    ctx: Context,
    markdown: Annotated[str, Field(description="Markdown with a pipe table in it.")],
    calls: Annotated[
        list[Any] | None,
        Field(description="GT methods to call after, each [method, {argument: value}]."),
    ] = None,
    index: Annotated[int, Field(ge=0, description="Which of the tables to use, from 0.")] = 0,
    output: OutputArg = "png",
    max_rows: MaxRowsArg = MAX_ROWS,
) -> CallToolResult:
    with _tool_errors():
        spec = _mcp.from_markdown(markdown, calls=calls, index=index)
        table = _mcp.build(spec, auto_format=False, max_rows=max_rows)
        rendered = _render(table, ctx, output)
        return _result(rendered, ctx, f"The table's spec: {json.dumps(spec)}")


# (made after the tools for the view, which it takes from `apps`)
server = MCPServer(
    "great-tables",
    title="Great Tables",
    instructions=INSTRUCTIONS,
    website_url="https://posit-dev.github.io/great-tables/",
    version=_version("great_tables") or "0",
    extensions=[apps, _Skills()],
    lifespan=_lifespan,
)


@server.tool(
    name="export_table",
    title="Save a table",
    description=(
        "Write a table (with all its data's rows) to a file, in the format of its extension: "
        + ", ".join(f"{suffix} ({name})" for suffix, name in _mcp.EXPORTS.items())
        + ". The file is overwritten if it exists, and must be in a directory this server may "
        "write to."
    ),
    annotations=ToolAnnotations(
        read_only_hint=False, destructive_hint=True, idempotent_hint=True, open_world_hint=False
    ),
    structured_output=False,
)
def export_table(
    spec: SpecArg,
    path: Annotated[str, Field(description="The file (a relative path is in the first root).")],
    auto_format: AutoFormatArg = True,
    *,
    roots: Annotated[ListRootsResult | None, Resolve(_roots)],
) -> str:
    with _tool_errors():
        dirs = _dirs(roots)
        file = _mcp.local_path(path, dirs)
        table = _mcp.build(spec, dirs=dirs, auto_format=auto_format, max_rows=None)
        renderer = _get_renderer if file.suffix.lower() in _BROWSER_FORMATS else None
        found = _mcp.export(
            table, file, renderer=renderer, block_network=not _settings.allow_network
        )
        return json.dumps(found)


@server.tool(
    name="validate_spec",
    title="Check a spec",
    description=(
        "Check that a table can be made from a spec, without drawing it. Gives the first "
        "problem found, or the Python code that makes the table."
    ),
    annotations=_READS,
    structured_output=False,
)
def validate_spec(
    spec: SpecArg,
    auto_format: AutoFormatArg = True,
    *,
    roots: Annotated[ListRootsResult | None, Resolve(_roots_for_spec)],
) -> str:
    return json.dumps(_mcp.validate(spec, dirs=_dirs(roots), auto_format=auto_format))


@server.tool(
    name="spec_schema",
    title="Get the spec's JSON Schema",
    description=(
        "The JSON Schema of a spec that calls the given GT methods, with their arguments and "
        "what each does (great-tables://methods lists the methods)."
    ),
    annotations=_READS,
    structured_output=False,
)
def spec_schema(
    methods: Annotated[
        list[str],
        Field(min_length=1, description='The methods, like ["tab_header", "fmt_number"].'),
    ],
) -> str:
    with _tool_errors():
        return json.dumps(_spec_schema(methods))


@server.tool(
    name="doctor",
    title="Check the server",
    description=(
        "Check what this server can do: the versions of the packages it uses, whether a browser "
        "for images and PDFs is found and works (and whether a PNG can be drawn without one), and "
        "the directories it may use."
    ),
    annotations=_READS,
    structured_output=False,
)
def doctor(*, roots: Annotated[ListRootsResult | None, Resolve(_roots)]) -> str:
    from nokap._browser import find_chrome, is_headless_shell

    found: dict[str, Any] = {
        "python": sys.version.split()[0],
        "platform": sys.platform,
        "packages": {
            name: _version(name)
            for name in ("great_tables", "mcp", "nokap", "gridwell", "polars", "pandas")
        },
    }
    try:
        chrome = find_chrome()
    except Exception as e:  # noqa: BLE001
        found["browser"] = {
            "found": False,
            "error": str(e),
            "hint": "Install Chrome, run `nokap install-chrome`, or set CHROME_PATH.",
        }
    else:
        browser: dict[str, Any] = {
            "found": True,
            "path": str(chrome),
            "headless_shell": is_headless_shell(chrome),
        }
        try:
            run = subprocess.run(
                [str(chrome), "--version"], check=False, capture_output=True, text=True, timeout=5
            )
            browser["version"] = run.stdout.strip()
        except Exception:  # noqa: BLE001
            browser["version"] = None
        try:
            table = _mcp.build({"spec": SPEC, "data": {"columns": {"x": [1]}}})
            _mcp.capture(table.gt, _get_renderer, engine="browser")
            browser["test"] = "passed"
        except Exception as e:  # noqa: BLE001
            browser["test"] = f"failed: {e}"
        found["browser"] = browser
    # (A PNG image is drawn by gridwell when no browser starts)
    problem = _gridwell_png_problem()
    found["png_without_a_browser"] = (
        {"available": True, "engine": "gridwell"}
        if problem is None
        else {"available": False, "why": problem}
    )
    found["files"] = [str(path) for path in _dirs(roots)]
    found["network"] = _settings.allow_network
    found["limits"] = {"max_rows": MAX_ROWS, "max_size": MAX_SIZE}
    return json.dumps(found, indent=2)


# Resources ----


@server.resource(
    "great-tables://spec/schema",
    name="spec-schema",
    title="The spec's JSON Schema",
    description="The JSON Schema of a spec, with every method it can call (about 140 KB).",
    mime_type="application/schema+json",
)
def schema_resource() -> str:
    return _mcp.schema_text()


@server.resource(
    "great-tables://methods",
    name="methods",
    title="Methods",
    description="The GT methods a spec can call, each with what it does.",
    mime_type="text/markdown",
)
def methods_resource() -> str:
    return _mcp.methods_page()


@server.resource(
    "great-tables://methods/{name}",
    name="method",
    title="A method",
    description="A GT method's documentation: what it does, and its arguments.",
    mime_type="text/markdown",
)
def method_resource(name: str) -> str:
    return _mcp.method_page(name)


@server.resource(
    "great-tables://themes",
    name="themes",
    title="Premade looks",
    description="The styles and colors of `opt_stylize()`, and the other `opt_*()` methods.",
    mime_type="text/markdown",
)
def themes_resource() -> str:
    return _mcp.themes_page()


@server.resource(
    "great-tables://datasets",
    name="datasets",
    title="Datasets",
    description='The datasets a spec can name (`{"dataset": name}`), with their columns.',
    mime_type="application/json",
)
def datasets_resource() -> str:
    return json.dumps(_mcp.datasets())


@server.completion()
async def complete(
    ref: PromptReference | ResourceTemplateReference,
    argument: CompletionArgument,
    context: CompletionContext | None,
) -> Completion | None:
    if not isinstance(ref, ResourceTemplateReference) or argument.name != "name":
        return None
    found = [name for name in _mcp.method_names() if name.startswith(argument.value)]
    return Completion(values=found[:100], total=len(found), has_more=len(found) > 100)


# Prompts ----


@server.prompt(
    name="make_table",
    title="Make a table",
    description="Make a display table, from a file or from data you describe.",
)
def make_table(
    request: Annotated[str, Field(description="The table to make.")],
    path: Annotated[str, Field(description="The data's file, if it's in one.")] = "",
) -> str:
    parts = [f"Make this table with the Great Tables server: {request}"]
    if path:
        parts.append(f"The data is in `{path}`: use `table_from_file`.")
    parts.append(
        "First read skill://great-tables-mcp/SKILL.md and skill://great-tables/SKILL.md. Look at "
        "the table as an image, and fix what doesn't read well, before you say it's done."
    )
    return "\n\n".join(parts)


# Running the server ----


def _arguments(argv: Sequence[str] | None) -> _Settings:
    parser = argparse.ArgumentParser(
        prog="great-tables-mcp",
        description=(
            "The Great Tables MCP server, which talks to an MCP client on stdin and stdout. Files "
            "are read and written only in the client's roots (or the working directory, if it "
            "has none)."
        ),
    )
    parser.add_argument(
        "--allow-files",
        action="append",
        metavar="DIR",
        help="A directory files may be read from and written to, instead of the client's roots. "
        "Repeat for more.",
    )
    parser.add_argument(
        "--allow-network",
        action="store_true",
        help="Let the browser that draws images load what a table links to (like images).",
    )
    given = parser.parse_args(argv)
    files = given.allow_files
    return _Settings(
        allow_files=None if files is None else tuple(Path(p).expanduser() for p in files),
        allow_network=given.allow_network,
    )


def main(argv: Sequence[str] | None = None) -> None:
    """Run the server on stdin and stdout, as an MCP client starts it."""
    global _settings
    _settings = _arguments(argv)
    server.run("stdio")


if __name__ == "__main__":
    main()
