import re
from pathlib import Path

import pytest

from great_tables._options import _dict_styles_colors_params
from great_tables._theme import DARK, LIGHT

SWATCHES = Path(__file__).parent.parent / "assets" / "swatches"


def read_swatches(name: str) -> dict[str, str]:
    """The colors of a docs swatch file (a YAML list of `name` and `hex` pairs), by name."""
    text = (SWATCHES / name).read_text(encoding="utf-8")
    pairs = re.findall(r'^- name: (\S+)\n  hex: "(#[0-9A-Fa-f]{6})"$', text, flags=re.MULTILINE)
    # (Every entry is read: none is skipped by a change of layout)
    assert len(pairs) == text.count("\n- name:") + text.startswith("- name:")
    return dict(pairs)


def test_swatches_of_opt_stylize_colors_match_source():
    colors = read_swatches("stylize-colors.yml")
    families = sorted({key.split("-")[0] for key in _dict_styles_colors_params})
    assert sorted(colors) == families
    for color, hex in colors.items():
        assert hex == _dict_styles_colors_params[f"{color}-1"]["location_hlines_color"]


@pytest.mark.parametrize(("name", "tokens"), [("theme-light.yml", LIGHT), ("theme-dark.yml", DARK)])
def test_swatches_of_theme_colors_match_source(name: str, tokens: dict[str, str]):
    assert read_swatches(name) == tokens
