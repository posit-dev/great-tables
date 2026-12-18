"""What the tools and resources of the MCP server (`great_tables.mcp`) do, apart from the MCP SDK,
so that they can be tested without it."""

from __future__ import annotations

import hashlib
import inspect
import json
import re
from dataclasses import dataclass, field
from functools import cache
from importlib import resources
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal, cast, get_args

from . import _tbl_data
from ._export import _BROWSER_FORMATS, _GRIDWELL_FORMATS, _capture
from ._spec import (
    _KEYS,
    SPEC,
    _Context,
    _has_polars,
    _read_data,
    apply_call,
    read_body,
    spec_to_python,
)
from ._spec_schema import spec_schema
from ._tbl_data import _get_column_dtype_name, get_column_names, n_rows
from .gt import GT

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence

    from nokap import Capture, Renderer

    from ._export import Engine

Output = Literal["png", "markdown", "text", "html"]

# The rows a table shows, unless the tool is asked for more (the rest are left out, and a source
# note says so)
MAX_ROWS = 50

# The long edge of an image for a model (vision models scale down a bigger one)
MAX_SIZE = 1568

# The formats a table can be exported to, by file extension (AVIF is left out, as it needs Pillow)
EXPORTS = {
    ".html": "HTML",
    ".png": "PNG",
    ".jpg": "JPEG",
    ".jpeg": "JPEG",
    ".webp": "WebP",
    ".pdf": "PDF",
    ".svg": "SVG",
    ".docx": "Word",
    ".xlsx": "Excel",
    ".pptx": "PowerPoint",
    ".rtf": "RTF",
    ".typ": "Typst",
    ".tex": "LaTeX",
}

# What's read in a spec: a spec, not trusted (as one a model wrote), so HTML isn't read
_CTX = _Context("spec", "The spec")


# Files ----


def local_path(path: str, dirs: Sequence[Path]) -> Path:
    """The file at `path` (relative to the first of `dirs`), if it's in one of `dirs`."""
    if not dirs:
        raise ValueError(
            "This server can't read or write files: no directory was allowed. Start it with "
            "`--allow-files DIR`, or from a client that lists its roots."
        )
    found = Path(path).expanduser()
    if not found.is_absolute():
        found = dirs[0] / found
    found = found.resolve()
    if any(found.is_relative_to(d.resolve()) for d in dirs):
        return found
    listed = ", ".join(f"`{d}`" for d in dirs)
    raise ValueError(f"`{path}` isn't in a directory this server may use: {listed}.")


def names_file(spec: Any) -> bool:
    """Whether a spec's data is a file (`{"path": ...}`)."""
    if not isinstance(spec, dict):
        return False
    data = cast("dict[str, Any]", spec).get("data")
    return isinstance(data, dict) and "path" in data


# Tables ----


@dataclass(frozen=True)
class Table:
    """A table made from a spec, with the number of rows its data has and the rows it shows."""

    gt: GT
    spec: dict[str, Any]
    rows: int
    shown: int


def build(
    spec: Any,
    *,
    data: Any = None,
    dirs: Sequence[Path] = (),
    auto_format: bool = True,
    max_rows: int | None = MAX_ROWS,
) -> Table:
    """The table that a spec describes, with `fmt_auto()` called before the spec's calls (if
    `auto_format=True`) and its first `max_rows` rows.

    The spec's data is read from a file only if the file is in one of `dirs`. Formats and styles
    that depend on the data's values (as with `fmt_auto()` and `data_color()`) are worked out from
    the rows the table shows.
    """
    if isinstance(spec, str):
        try:
            spec = json.loads(spec)
        except json.JSONDecodeError as e:
            raise ValueError(f"The spec isn't valid JSON: {e}.") from e
    found = read_body(spec, _KEYS, _CTX)
    if data is None:
        if "data" not in found:
            raise ValueError('The spec has no `data` (like `{"columns": {name: [values]}}`).')
        if names_file(found):
            path = local_path(found["data"]["path"], dirs)
            data = _read_data({"path": str(path)}, True, _CTX)
        else:
            data = _read_data(found["data"], False, _CTX)
    rows = n_rows(data)
    if max_rows is not None and rows > max_rows:
        data = cast(Any, _tbl_data).reorder(data, list(range(max_rows)), get_column_names(data))
    gt = GT.from_spec({**found, "calls": []}, data=data)
    if auto_format:
        gt = apply_call(gt, ["fmt_auto", {}], "auto_format", _CTX)
    for i, call in enumerate(found.get("calls", [])):
        gt = apply_call(gt, call, f"calls[{i}]", _CTX)
    shown = min(rows, max_rows) if max_rows is not None else rows
    if shown < rows:
        gt = gt.tab_source_note(f"The first {shown:,} of {rows:,} rows.")
    return Table(gt, found, rows, shown)


def is_interactive(gt: GT) -> bool:
    return bool(gt._options.ihtml_active.value)


@dataclass
class Rendered:
    """A table as a tool gives it: text for the model, an image, and HTML for an MCP Apps view."""

    text: str
    image: bytes | None = None
    mime_type: str | None = None
    html: str | None = None
    diagnostics: list[dict[str, Any]] = field(default_factory=list[dict[str, Any]])


def render(
    table: Table,
    output: Output,
    *,
    renderer: Renderer | Callable[[], Renderer] | None = None,
    max_size: int = MAX_SIZE,
    color_scheme: Literal["light", "dark"] = "light",
    block_network: bool = True,
    view: bool = False,
) -> Rendered:
    """The table as the tool's `output`, with the table's HTML for a view if `view=True`.

    An image is always given with text: the table as Markdown and in words (its alternative text),
    for a model that can't see images, and the problems the browser noticed (or that gridwell
    drew it, if no browser started).
    """
    gt = table.gt
    if output not in get_args(Output):
        raise ValueError(f"`output` must be one of {', '.join(get_args(Output))}, not {output!r}.")
    rendered = Rendered("")
    if output == "png":
        found = capture(
            gt, renderer, max_size=max_size, color_scheme=color_scheme, block_network=block_network
        )
        rendered.image, rendered.mime_type = found.data, found.mime_type
        rendered.diagnostics = [_diagnostic(d.to_dict()) for d in found.diagnostics]
        parts = [gt.as_markdown(), f"Alt text: {gt.describe()}"]
        parts.append(f"The image is {found.width} by {found.height} pixels.")
        if rendered.diagnostics:
            parts.append(f"Diagnostics: {json.dumps(rendered.diagnostics)}")
        rendered.text = "\n\n".join(parts)
    elif output == "markdown":
        rendered.text = gt.as_markdown()
    elif output == "text":
        rendered.text = gt.as_text(color=False)
    else:
        rendered.text = static_html(gt)
    if view:
        rendered.html = gt.as_raw_html()
    return rendered


def static_html(gt: GT) -> str:
    """The table's HTML for a model: with lean CSS, and with no script (an interactive table is
    given as the static table it starts as)."""
    if is_interactive(gt):
        return gt.opt_interactive(active=False).as_raw_html(css="lean")
    return gt.as_raw_html(css="lean")


def capture(
    gt: GT,
    renderer: Renderer | Callable[[], Renderer] | None,
    *,
    format: str = "png",
    zoom: float = 1,
    max_size: int | None = MAX_SIZE,
    color_scheme: Literal["light", "dark"] = "light",
    block_network: bool = True,
    engine: Engine = "auto",
) -> Capture:
    """The table captured by a browser that loads nothing from the web (unless
    `block_network=False`), at its natural size for a model, or drawn by gridwell if no browser
    starts (with `engine="auto"`).

    `renderer` is the browser, or a function that starts it (which is called only when it's
    needed, so that a browser that doesn't start is drawn without too). The page has no base URL,
    so it can't load local files (as an image's relative path would be) even when the web is
    allowed.
    """
    # (A Renderer can't be called)
    start = renderer if callable(renderer) else None
    return _capture(
        gt,
        engine=engine,
        start_renderer=start,
        format=format,
        selector="table",
        expand=5,
        zoom=zoom,
        max_size=max_size if format != "pdf" else None,
        color_scheme=color_scheme,
        block_network=block_network,
        base_url=None,
        renderer=None if start is not None else cast("Renderer | None", renderer),
    )


def _diagnostic(found: dict[str, Any]) -> dict[str, Any]:
    return {key: value for key, value in found.items() if value is not None}


def export(
    table: Table,
    path: Path,
    *,
    renderer: Renderer | Callable[[], Renderer] | None = None,
    block_network: bool = True,
) -> dict[str, Any]:
    """Write the table to `path`, in the format of its extension, and say what was written."""
    suffix = path.suffix.lower()
    if suffix not in EXPORTS:
        listed = ", ".join(f"`{s}`" for s in EXPORTS)
        raise ValueError(f"`{path.name}` must end in one of {listed}.")
    if not path.parent.is_dir():
        raise ValueError(f"The directory `{path.parent}` doesn't exist.")
    gt = table.gt
    diagnostics: list[dict[str, Any]] = []
    if is_interactive(gt) and suffix != ".html":
        raise ValueError(
            "An interactive table (from `opt_interactive()`) can only be exported to HTML. "
            "Leave out `opt_interactive()` to export it to another format."
        )
    if suffix == ".html":
        gt.write_raw_html(path, make_page=True)
    elif suffix == ".tex":
        path.write_text(gt.as_latex(), encoding="utf-8")
    elif suffix in _GRIDWELL_FORMATS:
        gt.gtsave(path)
    elif suffix in _BROWSER_FORMATS:
        format = "jpeg" if suffix == ".jpg" else suffix[1:]
        found = capture(
            gt, renderer, format=format, zoom=2, max_size=None, block_network=block_network
        )
        path.write_bytes(found.data)
        diagnostics = [_diagnostic(d.to_dict()) for d in found.diagnostics]
    result: dict[str, Any] = {
        "path": str(path),
        "format": EXPORTS[suffix],
        "bytes": path.stat().st_size,
        "rows": table.rows,
    }
    if diagnostics:
        result["diagnostics"] = diagnostics
    return result


def validate(
    spec: Any, *, dirs: Sequence[Path] = (), auto_format: bool = True, max_rows: int = MAX_ROWS
) -> dict[str, Any]:
    """Whether a table can be made from a spec, and if it can, the Python code that makes it."""
    try:
        table = build(spec, dirs=dirs, auto_format=auto_format, max_rows=max_rows)
        # (Some mistakes are only found when the table is drawn)
        table.gt.as_raw_html()
    except Exception as e:  # noqa: BLE001 (any error is the spec's to fix)
        return {"valid": False, "error": _message(e)}
    calls: list[Any] = [["fmt_auto", {}]] if auto_format else []
    python = spec_to_python({**table.spec, "calls": [*calls, *table.spec.get("calls", [])]})
    return {
        "valid": True,
        "rows": table.rows,
        "columns": [column.var for column in table.gt._boxhead],
        "python": python,
    }


def _message(e: Exception) -> str:
    return str(e) if isinstance(e, ValueError) else f"{type(e).__name__}: {e}"


def from_markdown(
    markdown: str, *, calls: list[Any] | None = None, index: int = 0
) -> dict[str, Any]:
    """The spec of the table in a Markdown document (with `calls` after its own)."""
    spec = GT.from_markdown(markdown, index=index).to_spec(data=True)
    return {**spec, "calls": [*spec.get("calls", []), *(calls or [])]}


# Resources ----


@cache
def schema_text() -> str:
    return json.dumps(spec_schema(), indent=1)


@cache
def method_names() -> tuple[str, ...]:
    """The GT methods that a spec can call."""
    names = spec_schema(descriptions=False)["$defs"]
    return tuple(sorted(name[5:] for name in names if name.startswith("call.")))


def _summary(name: str) -> str:
    doc = inspect.getdoc(getattr(GT, name)) or ""
    return doc.split("\n\n")[0].replace("\n", " ")


def methods_page() -> str:
    lines = [
        "# The GT methods a spec can call",
        "",
        (
            "Each is called in a spec's `calls` as `[method, {argument: value}]`. Read "
            "`great-tables://methods/{name}` for a method's arguments, or call the `spec_schema` "
            "tool for their JSON Schema."
        ),
        "",
    ]
    lines += [f"- `{name}()`: {_summary(name)}" for name in method_names()]
    return "\n".join(lines) + "\n"


def method_page(name: str) -> str:
    """A method's docstring, up to its examples (which are Python, not specs)."""
    if name not in method_names():
        raise ValueError(f"`{name}` isn't a GT method that a spec can call.")
    doc = inspect.getdoc(getattr(GT, name)) or ""
    doc = re.split(r"\n(?:Examples|See Also)\n-+\n", doc)[0].rstrip()
    return f'# {name}()\n\nIn a spec: `["{name}", {{argument: value}}]`\n\n{doc}\n'


_STYLE_COLORS = ("blue", "cyan", "pink", "green", "red", "gray")


def themes_page() -> str:
    options = [
        f"- `{name}()`: {_summary(name)}" for name in method_names() if name.startswith("opt_")
    ]
    colors = ", ".join(f'`"{color}"`' for color in _STYLE_COLORS)
    return "\n".join(
        [
            "# Premade looks",
            "",
            (
                "`opt_stylize()` gives a table a complete, coordinated look in one call: "
                '`["opt_stylize", {"style": 1, "color": "blue"}]`.'
            ),
            "",
            (
                "- `style`: `1` to `6`, which differ mostly in how much of the table they color. "
                "Styles `2`, `4` and `5` put a 3px outline around the table and vertical lines "
                "between the body columns."
            ),
            f"- `color`: {colors}",
            "- `add_row_striping`: `true` (the default) or `false`",
            "",
            "Options set after `opt_stylize()` change its look. The other `opt_*()` methods:",
            "",
            *options,
            "",
        ]
    )


@cache
def datasets() -> list[dict[str, Any]]:
    """The datasets a spec can name (`{"dataset": name}`), with their columns' types."""
    from .data import _DatasetNames, load_dataset

    found: list[dict[str, Any]] = []
    for name in get_args(_DatasetNames):
        data = load_dataset(name, tbl_type="polars" if _has_polars() else "pandas")
        columns = {col: _get_column_dtype_name(data, col) for col in get_column_names(data)}
        found.append({"name": name, "rows": n_rows(data), "columns": columns})
    return found


# The skills (served as SEP-2640 describes) ----


def _skills_dir() -> Any:
    """The skills' directory: the repository's `skills/`, which a wheel has as
    `great_tables/_skills/` (copied there by `setup.py`)."""
    packaged = resources.files("great_tables") / "_skills"
    if packaged.is_dir():
        return packaged
    return Path(__file__).parents[1] / "skills"


@cache
def skill_names() -> tuple[str, ...]:
    """The names of the skills, in order (which puts `great-tables` first)."""
    folder = _skills_dir()
    names = (
        sorted(item.name for item in folder.iterdir() if (item / "SKILL.md").is_file())
        if folder.is_dir()
        else []
    )
    if "great-tables" not in names:
        raise RuntimeError(
            "The Great Tables skill wasn't found (it's packaged from the repository)."
        )
    return tuple(names)


@cache
def skill_files(name: str) -> dict[str, bytes]:
    """A skill's files, by path."""
    found: dict[str, bytes] = {}

    def walk(folder: Any, prefix: str) -> None:
        for item in sorted(folder.iterdir(), key=lambda item: item.name):
            if item.is_dir():
                walk(item, f"{prefix}{item.name}/")
            elif item.name.endswith(".md"):
                # (with `\n` line endings, as a Windows checkout may have `\r\n`)
                found[f"{prefix}{item.name}"] = item.read_bytes().replace(b"\r\n", b"\n")

    walk(_skills_dir() / name, "")
    return found


def skill_uri(name: str, path: str = "SKILL.md") -> str:
    return f"skill://{name}/{path}"


def frontmatter(text: str) -> dict[str, str]:
    """The YAML frontmatter of a SKILL.md, whose values are plain one-line strings."""
    m = re.match(r"---\n(.*?)\n---\n", text, re.DOTALL)
    if m is None:
        raise ValueError("The skill has no frontmatter.")
    found: dict[str, str] = {}
    for line in m[1].splitlines():
        key, sep, value = line.partition(": ")
        if not sep or ": " in value or " #" in value or value[:1] in "\"'[{|>&*!%@`#":
            raise ValueError(f"The skill's frontmatter has a line that isn't plain: {line!r}")
        found[key] = value.strip()
    return found


@cache
def skill_entry(name: str) -> dict[str, Any]:
    """A skill's entry for `skills/list` and `skills/get`."""
    files = skill_files(name)
    return {
        "uri": skill_uri(name),
        "frontmatter": frontmatter(files["SKILL.md"].decode("utf-8")),
        "resources": [
            {
                "uri": skill_uri(name, path),
                "digest": f"sha256:{hashlib.sha256(content).hexdigest()}",
                "size": len(content),
            }
            for path, content in files.items()
        ],
    }


# The spec in brief, for the tools' descriptions ----


def spec_brief(data: str, more: str) -> str:
    """What a model needs to know to write a spec, given what its `"data"` can be (`data`) and
    where it can learn more (`more`)."""
    return f"""\
A spec is a JSON object: {{"spec": "{SPEC}", "data": ..., "gt": {{...}}, "calls": [...]}}.

- "data": {data}
- "gt": the arguments for GT(), like "rowname_col", "groupname_col" and "locale".
- "calls": GT methods in order, each [method, {{argument: value}}] with Python's argument names, \
like ["tab_header", {{"title": "Sales"}}] or ["fmt_currency", {{"columns": "price"}}].

In arguments, {{"md": "..."}} is Markdown, {{"px": 2}} and {{"pct": 50}} are lengths, a \
location is {{"body": {{"columns": [...], "rows": [...]}}}} and a style is \
{{"text": {{"weight": "bold"}}}}. \
Columns are chosen by name or with {{"starts_with": text}}, {{"ends_with": text}}, \
{{"contains": text}} or {{"matches": regex}}; rows by index or with {{"where": [column, operator, \
value]}}, {{"top_n": [column, n]}} or {{"bottom_n": [column, n]}}. HTML and CSS can't be given.

{more}"""


SPEC_BRIEF = spec_brief(
    '{"columns": {name: [values]}}, {"records": [{name: value}]}, {"dataset": name} for a '
    'packaged dataset (great-tables://datasets), or {"path": file} for a CSV, TSV, Parquet, JSON '
    "or NDJSON file in a directory this server may read.",
    "Call `spec_schema` with the methods you'll use for their arguments, or read "
    "great-tables://methods/{name}.",
)
