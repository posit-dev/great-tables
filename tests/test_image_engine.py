"""The engine that draws a table's image (`engine=` of `as_image()` and `gtsave()`): the browser
(nokap), or gridwell's PNG writer when no browser starts.

No browser is used: nokap's captures are replaced. The tests of gridwell's PNGs are skipped
without a gridwell that writes PNG images.
"""

import sys
import warnings
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import nokap
import pytest

from great_tables import GT, _export, _mcp, exibble
from great_tables._export import _gridwell_png_problem

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"

# The browser's errors when there isn't one to draw with
NO_BROWSER = {
    "not found": (nokap.ChromeNotFoundError(), "Chrome or Chromium wasn't found"),
    "didn't start": (nokap.ChromeStartError("It crashed"), "Chrome didn't start"),
}

needs_gridwell_png = pytest.mark.skipif(
    _gridwell_png_problem() is not None, reason="needs a gridwell that writes PNG images"
)


@pytest.fixture
def gt_tbl():
    return GT(exibble[["num", "char"]].head(3)).tab_header(title="Test Table")


def a_capture():
    return nokap.Capture(data=b"PNG", format="png", width=40, height=20, timing={})


def size(data: bytes) -> tuple[int, int]:
    """A PNG's width and height, from its header."""
    assert data.startswith(PNG_SIGNATURE)
    return int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")


@pytest.fixture
def no_gridwell_png(monkeypatch):
    """A gridwell that can't write PNG images (as before its PNG writer)."""
    problem = "the installed gridwell can't write PNG images (`pip install --upgrade gridwell`)"
    monkeypatch.setattr(_export, "_gridwell_png_problem", lambda: problem)
    return problem


@pytest.fixture
def no_gridwell_drawing(monkeypatch):
    """gridwell that fails the test if it's asked to draw."""

    def gridwell_capture(*args, **kwargs):
        raise AssertionError("gridwell drew the image")

    monkeypatch.setattr(_export, "_gridwell_capture", gridwell_capture)


# The engine ----


def test_an_unknown_engine_is_a_value_error(gt_tbl: GT, tmp_path: Path):
    message = "`engine` must be 'auto', 'browser' or 'gridwell', not 'chrome'"
    with patch("nokap.capture", return_value=a_capture()) as capture:
        with pytest.raises(ValueError, match=message):
            gt_tbl.as_image(engine="chrome")  # pyright: ignore[reportArgumentType]
    with patch("nokap.from_html") as from_html:
        with pytest.raises(ValueError, match=message):
            gt_tbl.gtsave(tmp_path / "table.png", engine="chrome")  # pyright: ignore
    capture.assert_not_called()
    from_html.assert_not_called()


def test_a_browser_that_draws_is_used(gt_tbl: GT, tmp_path: Path, no_gridwell_drawing):
    for engine in ("auto", "browser"):
        with patch("nokap.capture", return_value=a_capture()):
            assert gt_tbl.as_image(engine=engine).data == b"PNG"
        with patch("nokap.from_html") as from_html:
            gt_tbl.gtsave(tmp_path / "table.png", engine=engine)
        from_html.assert_called_once()


@pytest.mark.parametrize("case", list(NO_BROWSER))
def test_the_browser_engine_raises_without_a_browser(gt_tbl: GT, case: str, no_gridwell_drawing):
    error, _ = NO_BROWSER[case]
    with patch("nokap.capture", side_effect=error):
        with pytest.raises(type(error)) as raised:
            gt_tbl.as_image(engine="browser")
    assert not getattr(raised.value, "__notes__", None)


@pytest.mark.parametrize("format", ["jpeg", "webp", "pdf"])
def test_without_a_browser_only_a_png_is_drawn(gt_tbl: GT, format: str, no_gridwell_drawing):
    with patch("nokap.capture", side_effect=nokap.ChromeNotFoundError()):
        with pytest.raises(nokap.ChromeNotFoundError) as raised:
            gt_tbl.as_image(format=format)  # pyright: ignore[reportArgumentType]
    if sys.version_info >= (3, 11):
        (note,) = raised.value.__notes__
        assert note.startswith("Without a browser, Great Tables can draw only a PNG image")


def test_gridwell_draws_only_a_png(gt_tbl: GT, tmp_path: Path):
    with pytest.raises(ValueError, match="gridwell draws only PNG images, not a PDF"):
        gt_tbl.as_image(format="pdf", engine="gridwell")
    with pytest.raises(ValueError, match="gridwell draws only PNG images, not a JPEG"):
        gt_tbl.gtsave(tmp_path / "table.jpg", engine="gridwell")
    assert list(tmp_path.iterdir()) == []


def test_without_a_gridwell_png_the_browsers_error_is_raised(gt_tbl: GT, no_gridwell_png: str):
    with patch("nokap.capture", side_effect=nokap.ChromeNotFoundError()):
        with pytest.raises(nokap.ChromeNotFoundError) as raised:
            gt_tbl.as_image()
    if sys.version_info >= (3, 11):
        note = "Without a browser, Great Tables draws a PNG image with gridwell, but"
        assert raised.value.__notes__ == [f"{note} {no_gridwell_png}."]


def test_without_a_gridwell_png_the_gridwell_engine_raises(gt_tbl: GT, no_gridwell_png: str):
    with patch("nokap.capture") as capture:
        with pytest.raises(ImportError, match="needs a gridwell that draws PNG images, but the"):
            gt_tbl.as_image(engine="gridwell")
    capture.assert_not_called()


def test_why_gridwell_cant_draw_a_png():
    with patch.dict(sys.modules, {"gridwell": None}):
        assert _gridwell_png_problem() == (
            'gridwell isn\'t installed (`pip install "great_tables[gridwell]"`)'
        )
    old = SimpleNamespace(formats=lambda: [{"name": "svg"}, {"name": "docx"}])
    with patch.dict(sys.modules, {"gridwell": old}):
        assert _gridwell_png_problem() == (
            "the installed gridwell can't write PNG images (`pip install --upgrade gridwell`)"
        )
    new = SimpleNamespace(formats=lambda: [{"name": "svg"}, {"name": "png"}])
    with patch.dict(sys.modules, {"gridwell": new}):
        assert _gridwell_png_problem() is None


# The MCP server's browser, which is started when it's needed ----


def test_a_function_that_starts_the_browser_is_called_for_the_capture(gt_tbl: GT):
    renderer = object()
    with patch("nokap.capture", return_value=a_capture()) as capture:
        _mcp.capture(gt_tbl, lambda: renderer)
    assert capture.call_args.kwargs["renderer"] is renderer


def test_a_browser_that_doesnt_start_raises_without_a_gridwell_png(
    gt_tbl: GT, no_gridwell_png: str
):
    def start():
        raise nokap.ChromeStartError("It crashed")

    with patch("nokap.capture") as capture:
        with pytest.raises(nokap.ChromeStartError):
            _mcp.capture(gt_tbl, start)
    capture.assert_not_called()


# gridwell's PNG ----


@needs_gridwell_png
@pytest.mark.parametrize("case", list(NO_BROWSER))
def test_without_a_browser_gridwell_draws_the_png(gt_tbl: GT, case: str):
    import gridwell

    error, reason = NO_BROWSER[case]
    with patch("nokap.capture", side_effect=error):
        found = gt_tbl.as_image()

    expected = gridwell.Table(gt_tbl.as_gridwell()).render_png(zoom=2.0, margin=5)
    assert found.data == expected
    assert (found.format, found.mime_type) == ("png", "image/png")
    assert (found.width, found.height) == size(expected)
    assert set(found.timing) == {"capture"}
    assert found.alt_text == gt_tbl.describe()
    # It says that gridwell drew it, and why
    (diagnostic,) = found.diagnostics
    assert (diagnostic.kind, diagnostic.severity) == ("engine", "warning")
    assert diagnostic.message.startswith(f"No browser could draw the image ({reason}), so gridwell")
    assert "nokap install-chrome" in (diagnostic.hint or "")


@needs_gridwell_png
def test_the_gridwell_engine_uses_no_browser(gt_tbl: GT):
    with patch("nokap.capture") as capture:
        found = gt_tbl.as_image(engine="gridwell", zoom=1, expand=0)
    capture.assert_not_called()
    assert found.diagnostics == ()
    assert found.data.startswith(PNG_SIGNATURE)


@needs_gridwell_png
def test_gridwell_takes_zoom_and_expand(gt_tbl: GT):
    one = gt_tbl.as_image(engine="gridwell", zoom=1, expand=0)
    two = gt_tbl.as_image(engine="gridwell", zoom=2, expand=0)
    padded = gt_tbl.as_image(engine="gridwell", zoom=1, expand=10)
    # (Of four sides, the largest is used all round)
    sides = gt_tbl.as_image(engine="gridwell", zoom=1, expand=(1, 10, 2, 3))
    assert (two.width, two.height) == (2 * one.width, 2 * one.height)
    assert (padded.width, padded.height) == (one.width + 20, one.height + 20)
    assert sides.data == padded.data


@needs_gridwell_png
@pytest.mark.parametrize("max_size", [100, 333, 1000])
def test_gridwell_keeps_to_max_size(gt_tbl: GT, max_size: int):
    natural = gt_tbl.as_image(engine="gridwell")
    found = gt_tbl.as_image(engine="gridwell", max_size=max_size)
    assert size(found.data) == (found.width, found.height)
    if max(natural.width, natural.height) <= max_size:
        assert found.data == natural.data
    else:
        assert max(found.width, found.height) in (max_size - 1, max_size)
        assert found.width / found.height == pytest.approx(natural.width / natural.height, 0.02)


@needs_gridwell_png
def test_what_gridwell_cant_draw_is_in_the_diagnostics():
    import polars as pl

    gt = GT(pl.DataFrame({"img": ["https://example.com/a.png"]})).fmt_image("img")
    (diagnostic,) = gt.as_image(engine="gridwell").diagnostics
    assert (diagnostic.kind, diagnostic.severity) == ("unsupported_feature", "warning")
    assert diagnostic.message.startswith("png can't express image")


@needs_gridwell_png
def test_gridwell_draws_the_light_look_only(gt_tbl: GT):
    def start():
        raise nokap.ChromeNotFoundError()

    found = _mcp.capture(gt_tbl, start, color_scheme="dark")
    assert [d.kind for d in found.diagnostics] == ["engine", "color_scheme"]
    assert "light look" in found.diagnostics[1].message


@needs_gridwell_png
def test_the_mcp_servers_image_says_gridwell_drew_it():
    def start():
        raise nokap.ChromeStartError("It crashed")

    table = _mcp.build({"spec": "great_tables/1", "data": {"dataset": "exibble"}})
    rendered = _mcp.render(table, "png", renderer=start)
    assert rendered.image is not None and rendered.image.startswith(PNG_SIGNATURE)
    assert [d["kind"] for d in rendered.diagnostics] == ["engine"]
    assert "Chrome didn't start), so gridwell drew it" in rendered.text


@needs_gridwell_png
def test_gtsave_without_a_browser_warns_and_saves_gridwells_png(gt_tbl: GT, tmp_path: Path):
    out = tmp_path / "table.png"
    with patch("nokap.from_html", side_effect=nokap.ChromeNotFoundError()):
        with pytest.warns(UserWarning) as caught:
            result = gt_tbl.gtsave(out)

    assert result is gt_tbl
    assert out.read_bytes() == gt_tbl.as_image(engine="gridwell").data
    (warning,) = caught
    assert str(warning.message).startswith(
        "No browser could draw `table.png` (Chrome or Chromium wasn't found), so gridwell drew it"
    )
    assert 'pass `engine="gridwell"`' in str(warning.message)
    # (The warning points at the call of `gtsave()`)
    assert warning.filename == __file__


@needs_gridwell_png
def test_gtsave_with_the_gridwell_engine_doesnt_warn(gt_tbl: GT, tmp_path: Path):
    with patch("nokap.from_html") as from_html, warnings.catch_warnings():
        warnings.simplefilter("error")
        gt_tbl.gtsave(tmp_path / "table.png", engine="gridwell", zoom=1, max_size=200)
    from_html.assert_not_called()
    assert max(size((tmp_path / "table.png").read_bytes())) <= 200


@needs_gridwell_png
def test_gtsave_without_a_browser_saves_an_avif_from_gridwells_png(gt_tbl: GT, tmp_path: Path):
    pytest.importorskip("PIL")
    from PIL import Image, features

    if not features.check("avif"):
        pytest.skip("Pillow has no AVIF support")

    out = tmp_path / "table.avif"
    with patch("nokap.from_html", side_effect=nokap.ChromeNotFoundError()):
        with pytest.warns(UserWarning, match="No browser could draw `table.avif`"):
            gt_tbl.gtsave(out)
    with Image.open(out) as image:
        assert image.format == "AVIF"
        assert image.size == size(gt_tbl.as_image(engine="gridwell").data)
    assert list(tmp_path.iterdir()) == [out]


@needs_gridwell_png
def test_gtsave_without_a_browser_raises_for_a_jpeg(gt_tbl: GT, tmp_path: Path):
    with patch("nokap.from_html", side_effect=nokap.ChromeNotFoundError()):
        with pytest.raises(nokap.ChromeNotFoundError):
            gt_tbl.gtsave(tmp_path / "table.jpg")
    assert list(tmp_path.iterdir()) == []
