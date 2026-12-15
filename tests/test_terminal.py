"""`GT.as_text()`, `print(gt)` and `show(target="text")`: a table as text, for a terminal."""

from __future__ import annotations

import importlib.util
import os
import sys

import polars as pl
import pytest

from great_tables import GT, GTI, loc
from great_tables import _export, _terminal

needs_gridwell = pytest.mark.skipif(
    importlib.util.find_spec("gridwell") is None, reason="gridwell isn't installed"
)

DF = pl.DataFrame({"plan": ["Free", "Pro"], "storage": [5, 100]})


def plans() -> GT:
    return (
        GT(DF, rowname_col="plan")
        .tab_header(title="Plans", subtitle="Monthly")
        .tab_footnote("Billed yearly.", locations=loc.body(columns="storage", rows=[1]))
        .tab_source_note("Source: Prices")
    )


@pytest.fixture
def no_agent(monkeypatch: pytest.MonkeyPatch):
    """No agent's variables, and no `GT_SHOW_TARGET`, as when someone runs the code."""
    for name in list(os.environ):
        if name in ("CLAUDECODE", "GT_SHOW_TARGET", "NO_COLOR") or name.startswith("CODEX_"):
            monkeypatch.delenv(name)


@needs_gridwell
def test_table_as_text():
    assert plans().as_text(width=80, color=False) == (
        "Plans\n"
        "Monthly\n"
        "┌────────────┬────────────┐\n"
        "│            │    storage │\n"
        "├────────────┼────────────┤\n"
        "│ Free       │          5 │\n"
        "│ Pro        │       ¹100 │\n"
        "└────────────┴────────────┘\n"
        "  ¹ Billed yearly.\n"
        "  Source: Prices"
    )


@needs_gridwell
def test_ascii_lines_keep_the_marks():
    # (The marks stay superscript characters, so that the mark isn't read as part of the value)
    assert plans().as_text(width=80, color=False, box=False).splitlines()[2:7] == [
        "+------------+------------+",
        "|            |    storage |",
        "+------------+------------+",
        "| Free       |          5 |",
        "| Pro        |       ¹100 |",
    ]


@needs_gridwell
def test_width():
    wide = GT(pl.DataFrame({f"column_{i}": [f"value_{i}"] for i in range(10)}))
    assert max(len(line) for line in wide.as_text(width=60, color=False).splitlines()) <= 60
    assert max(len(line) for line in wide.as_text(width=200, color=False).splitlines()) > 60
    assert "…" in wide.as_text(width=60, color=False)


@needs_gridwell
def test_width_of_the_terminal(monkeypatch: pytest.MonkeyPatch):
    wide = GT(pl.DataFrame({f"column_{i}": [f"value_{i}"] for i in range(12)}))
    monkeypatch.delenv("COLUMNS", raising=False)
    monkeypatch.setattr(_terminal, "_stdout_is_terminal", lambda: False)
    # (Without a terminal, the text is 100 characters wide at most)
    assert wide.as_text(color=False) == wide.as_text(width=100, color=False)

    monkeypatch.setenv("COLUMNS", "50")
    assert wide.as_text(color=False) == wide.as_text(width=50, color=False)


@needs_gridwell
def test_color(monkeypatch: pytest.MonkeyPatch, no_agent: None):
    assert "\x1b[1mPlans\x1b[0m" in plans().as_text(color=True)
    assert "\x1b[" not in plans().as_text(color=False)

    # (By default, there's color only in a terminal, unless `NO_COLOR` is set)
    monkeypatch.setattr(_terminal, "_stdout_is_terminal", lambda: False)
    assert "\x1b[" not in plans().as_text()
    monkeypatch.setattr(_terminal, "_stdout_is_terminal", lambda: True)
    assert "\x1b[" in plans().as_text()
    monkeypatch.setenv("NO_COLOR", "1")
    assert "\x1b[" not in plans().as_text()


@needs_gridwell
def test_nanoplots_and_images():
    data = pl.DataFrame({"img": ["a"], "plot": ["1 2 3"]})
    tbl = (
        GT(data)
        .fmt_image("img", path="https://x.org", file_pattern="{}.png", alt="Logo {x}")
        .fmt_nanoplot("plot")
    )
    text = tbl.as_text(width=100, color=False)
    assert "Logo a" in text
    assert "Line plot of 3 values from 1.00 to 3.00, ending at 3.00" in text


def test_markdown_without_gridwell(monkeypatch: pytest.MonkeyPatch):
    # (A module that's `None` in `sys.modules` can't be imported)
    monkeypatch.setitem(sys.modules, "gridwell", None)
    assert plans().as_text() == plans().as_markdown()
    assert str(plans()) == plans().as_markdown()


def test_options_are_checked():
    for kwargs, match in [
        ({"width": 0}, "`width=` must be a positive whole number"),
        ({"width": 80.0}, "`width=` must be a positive whole number"),
        ({"width": True}, "`width=` must be a positive whole number"),
        ({"color": "yes"}, "`color=` must be `True`, `False` or `None`"),
        ({"box": None}, "`box=` must be `True` or `False`"),
    ]:
        with pytest.raises(ValueError, match=match):
            plans().as_text(**kwargs)  # type: ignore[arg-type]


@needs_gridwell
def test_print_draws_the_table(capsys: pytest.CaptureFixture[str]):
    assert str(plans()) == plans().as_text(color=False)
    print(plans())
    assert capsys.readouterr().out == plans().as_text(color=False) + "\n"
    # (The repr is still the summary of the table's parts)
    assert repr(plans()).startswith("GT(")


def test_interactive_tables_have_no_text():
    with pytest.raises(TypeError, match="as_text"):
        GTI(DF).as_text()
    assert str(GTI(DF)) == repr(GTI(DF))


def test_show_as_text(capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(_terminal, "_stdout_is_terminal", lambda: False)
    plans().show(target="text")
    assert capsys.readouterr().out == plans().as_text() + "\n"


@pytest.mark.parametrize(
    "inferred, env, terminal, expected",
    [
        ("browser", {}, True, "browser"),
        ("browser", {}, False, "text"),
        ("browser", {"CLAUDECODE": "1"}, True, "text"),
        ("browser", {"CODEX_SANDBOX": "seatbelt"}, True, "text"),
        ("notebook", {"CLAUDECODE": "1"}, False, "notebook"),
        ("notebook", {"GT_SHOW_TARGET": "text"}, True, "text"),
        ("browser", {"GT_SHOW_TARGET": "Browser", "CLAUDECODE": "1"}, False, "browser"),
        ("browser", {"GT_SHOW_TARGET": ""}, False, "text"),
    ],
)
def test_auto_target(
    monkeypatch: pytest.MonkeyPatch,
    no_agent: None,
    inferred: str,
    env: dict[str, str],
    terminal: bool,
    expected: str,
):
    monkeypatch.setattr(_export, "_infer_render_target", lambda: inferred)
    monkeypatch.setattr(_export, "_stdout_is_terminal", lambda: terminal)
    for name, value in env.items():
        monkeypatch.setenv(name, value)
    assert _export._choose_target() == expected


def test_auto_target_of_interactive_tables(monkeypatch: pytest.MonkeyPatch, no_agent: None):
    # (An interactive table has no text, so it goes to the browser)
    monkeypatch.setattr(_export, "_infer_render_target", lambda: "browser")
    monkeypatch.setattr(_export, "_stdout_is_terminal", lambda: False)
    assert _export._choose_target(interactive=True) == "browser"
    monkeypatch.setenv("GT_SHOW_TARGET", "text")
    assert _export._choose_target(interactive=True) == "browser"
    monkeypatch.setenv("GT_SHOW_TARGET", "notebook")
    assert _export._choose_target(interactive=True) == "notebook"


def test_show_target_variable_is_checked(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("GT_SHOW_TARGET", "terminal")
    with pytest.raises(ValueError, match="`GT_SHOW_TARGET` environment variable must be"):
        plans().show()


def test_show_prints_for_an_agent(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch, no_agent: None
):
    monkeypatch.setattr(_export, "_infer_render_target", lambda: "browser")
    monkeypatch.setenv("CLAUDECODE", "1")
    plans().show()
    assert capsys.readouterr().out == plans().as_text() + "\n"
