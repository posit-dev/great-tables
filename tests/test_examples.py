"""The pages of the Examples gallery (examples/<discipline>/<slug>/).

Each example's `table.py` is run as its page runs it (in the page's directory), so that a change to
the API that breaks an example fails here rather than in the docs build. Each page's front matter is
checked against what the gallery's listings and cards need.
"""

from __future__ import annotations

import ast
import re
from pathlib import Path

import pytest

from great_tables import GT
from tests.utils import ROOT

yaml = pytest.importorskip("yaml")

EXAMPLES = ROOT / "examples"
PAGES = sorted(EXAMPLES.glob("*/*/index.qmd"))
CODES = sorted(EXAMPLES.glob("*/*/table.py"))


def front_matter(page: Path) -> dict:
    return yaml.safe_load(page.read_text(encoding="utf-8").split("---\n")[1])


def disciplines() -> dict[str, str]:
    """The heading of each discipline's section in the gallery, by the directory it lists."""
    index = (EXAMPLES / "index.qmd").read_text(encoding="utf-8")
    sections = dict(re.findall(r"^## (.+)\n\n::: \{#(\w+)\}", index, flags=re.MULTILINE))
    listings = {
        listing["id"]: listing["contents"]
        for listing in front_matter(EXAMPLES / "index.qmd")["listing"]
    }
    return {listings[key].split("/")[0]: heading for heading, key in sections.items()}


def test_every_discipline_has_a_section():
    assert sorted(disciplines()) == sorted(
        path.name for path in EXAMPLES.glob("*/") if path.is_dir()
    )


@pytest.mark.parametrize("page", PAGES, ids=lambda page: page.parent.name)
def test_front_matter(page: Path):
    meta = front_matter(page)
    assert meta["title"] and meta["description"] and meta["dataset"]
    assert isinstance(meta["order"], int)
    assert (page.parent / meta["image"]).is_file()
    if (page.parent / "table.py").exists():
        # (Made from the table by scripts/make_example_thumbnails.py)
        assert meta["image"] == "thumbnail.webp"

    # The page's discipline comes first, and it's the only one in its categories
    headings = disciplines()
    assert meta["categories"][0] == headings[page.parent.parent.name]
    assert not set(meta["categories"][1:]) & set(headings.values())


@pytest.mark.parametrize("page", PAGES, ids=lambda page: page.parent.name)
def test_page_shows_its_code(page: Path):
    text = page.read_text(encoding="utf-8")
    code = page.parent / "table.py"
    if not code.exists():
        assert "{python}" not in text
        return

    assert "{{< include table.py >}}" in text
    # Each page says which DataFrame library its table uses
    library = "Pandas" if "data.pd." in code.read_text(encoding="utf-8") else "Polars"
    assert f"The table uses {library}." in text


@pytest.mark.parametrize("code", CODES, ids=lambda code: code.parent.name)
def test_example_runs(code: Path, monkeypatch: pytest.MonkeyPatch):
    # The examples use the Polars of today (`pivot(on=)`, `replace_strict()`, ...)
    pytest.importorskip("polars", minversion="1.0")
    pytest.importorskip("pandas")

    source = code.read_text(encoding="utf-8")
    # The page shows the table that the code's last line names
    last = ast.parse(source).body[-1]
    assert isinstance(last, ast.Expr) and isinstance(last.value, ast.Name)

    monkeypatch.chdir(code.parent)
    namespace: dict = {}
    exec(compile(source, str(code), "exec"), namespace)
    table = namespace[last.value.id]
    assert isinstance(table, GT)
    table.as_raw_html()
