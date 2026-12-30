import tempfile
import time
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
import requests
from ipykernel.zmqshell import ZMQInteractiveShell
from IPython.terminal.interactiveshell import InteractiveShell, TerminalInteractiveShell

from great_tables import GT, exibble, md
from great_tables._export import _create_temp_file_server, _infer_render_target
from great_tables.data import gtcars


@pytest.fixture
def gt_tbl():
    gt_tbl = (
        GT(
            exibble[["num", "char", "currency", "row", "group"]],
            rowname_col="row",
            groupname_col="group",
            id="test_table",
        )
        .tab_header(
            title=md("Data listing from **exibble**"),
            subtitle=md("`exibble` is a **Great Tables** dataset."),
        )
        .fmt_number(columns="num")
        .fmt_currency(columns="currency")
        .tab_source_note(source_note="This is only a subset of the dataset.")
    )

    return gt_tbl


@pytest.fixture
def gt_tbl_small():
    gt_tbl_small = GT(
        exibble[["num", "char"]].head(2),
        id="test_table_small",
    ).fmt_number(columns="num")

    return gt_tbl_small


def test_html_string_generated(gt_tbl: GT, snapshot: str):
    assert snapshot == gt_tbl.as_raw_html()


def test_html_string_generated_inline_css(gt_tbl_small: GT, snapshot: str):
    assert snapshot == gt_tbl_small.as_raw_html(inline_css=True)


def test_html_string_generated_inline_css_make_page(gt_tbl_small: GT, snapshot: str):
    assert snapshot == gt_tbl_small.as_raw_html(inline_css=True, make_page=True)


@pytest.mark.parametrize(
    "locale, lang", [(None, "en"), ("fr", "fr"), ("ar_EG", "ar-EG"), ('x"y', "x&quot;y")]
)
@pytest.mark.parametrize("inline_css", [False, True])
def test_html_page_lang_is_the_table_locale(locale: str | None, lang: str, inline_css: bool):
    html = GT(exibble.head(2), locale=locale).as_raw_html(make_page=True, inline_css=inline_css)
    assert f'<html lang="{lang}"' in html
    assert "dir=" not in html


def test_html_string_generated_all_important(gt_tbl_small: GT):
    assert "!important;" in gt_tbl_small.as_raw_html(inline_css=False, all_important=True)
    assert "!important;" in gt_tbl_small.as_raw_html(inline_css=True, all_important=True)


@pytest.mark.parametrize(
    "src, dst",
    [
        (InteractiveShell, "notebook"),
        (TerminalInteractiveShell, "browser"),
        (ZMQInteractiveShell, "notebook"),
        (None, "browser"),
    ],
)
def test_infer_render_target(src, dst):
    shell = src() if src is not None else src
    assert _infer_render_target(shell) == dst


def test_create_temp_file_server():
    from threading import Thread

    with tempfile.TemporaryDirectory() as tmp_dir:
        p_file = Path(tmp_dir, "index.html")
        p_file.write_text("abc")
        server = _create_temp_file_server(p_file)
        thread = Thread(target=server.handle_request)
        thread.start()

        time.sleep(0.3)
        r = requests.get(f"http://127.0.0.1:{server.server_port}/{p_file.name}")
        r.raise_for_status()
        r.content.decode() == "abc"

        thread.join()


def test_write_raw_html_raises(gt_tbl):
    with pytest.raises(TypeError):
        gt_tbl.write_raw_html()  # `filename=` must be specified


def test_write_raw_html(gt_tbl):
    with tempfile.TemporaryDirectory() as tmp_dir:
        # pass the filename as a pathlib.Path() object
        p_file = Path(tmp_dir, "table1.html")
        gt_tbl.write_raw_html(p_file)
        assert p_file.exists()

        # Pass the filename as a string
        s_file = str(Path(tmp_dir, "table2.html"))
        gt_tbl.write_raw_html(s_file)
        assert Path(s_file).exists()


def test_snap_as_latex(snapshot):
    gt_tbl = (
        GT(
            gtcars[["mfr", "model", "hp", "trq", "msrp"]].head(5),
        )
        .tab_header(title="The _title_", subtitle="The subtitle")
        .tab_spanner(label="Make _and_ Model", columns=["mfr", "model"])
        .tab_spanner(label="Performance", columns=["hp", "trq"])
        .fmt_currency(columns="msrp")
        .tab_source_note("Note 1")
        .tab_source_note("Note 2")
        .tab_options(table_width="600px", table_font_size="12px")
    )

    latex_str_as_latex = gt_tbl.as_latex(use_longtable=True)

    assert snapshot == latex_str_as_latex


def test_as_raw_html_inline_css_without_explicit_id():
    # Test the path where table_id is None (uses random_id())
    gt = GT(exibble[["num", "char"]].head(2))  # no explicit id=
    html = gt.as_raw_html(inline_css=True)
    assert "<table" in html


def test_table_id_quote_is_escaped_in_html_and_css():
    html = GT(exibble[["num"]].head(1), id='a"b').as_raw_html()

    assert '<div id="a&quot;b"' in html
    assert '<div id="a"b"' not in html
    assert r"#a\"b" in html


def test_table_id_space_is_escaped_in_css():
    html = GT(exibble[["num"]].head(1), id="my table").as_raw_html()

    assert '<div id="my table"' in html
    assert r"#my\ table" in html
    # An unescaped space would make `#my table` two selectors, so the table's own rules
    # would not apply to the container
    assert "#my table" not in html


def test_table_id_leading_digit_does_not_break_css_scoping():
    html = GT(exibble[["num"]].head(1), id="1a").as_raw_html()

    assert '<div id="1a"' in html
    assert r"#\31 a" in html


def test_table_style_quote_is_escaped():
    html = (
        GT(exibble[["num"]].head(1), id="tbl")
        .cols_width(num="40px")
        .tab_options(table_width='100px"', table_layout='fixed"')
        .as_raw_html()
    )
    table_tag = next(line for line in html.splitlines() if line.startswith("<table"))

    assert 'width: 100px&quot;"' in table_tag
    assert "table-layout: fixed&quot;" in table_tag
    assert 'width: 100px""' not in table_tag
    assert table_tag.endswith(">")


def test_table_style_ordinary_width_is_unchanged():
    html = (
        GT(exibble[["num"]].head(1), id="tbl")
        .cols_width(num="40px")
        .tab_options(table_width="100px")
        .as_raw_html()
    )
    table_tag = next(line for line in html.splitlines() if line.startswith("<table"))

    assert 'style="table-layout: fixed;; width: 100px"' in table_tag


def test_option_value_cannot_close_the_style_element():
    html = (
        GT(exibble[["num"]].head(1), id="tbl")
        .tab_options(table_width="100px</style><b>x")
        .as_raw_html()
    )

    assert html.count("</style>") == 1
    assert "100px</style>" not in html
    assert r"100px\3c /style>" in html


def test_option_value_cannot_end_a_css_rule():
    html = GT(exibble[["num"]].head(1), id="tbl").tab_options(table_font_size="16px}").as_raw_html()

    assert "--gt-table-font-size: 16px};" not in html
    assert r"--gt-table-font-size: 16px\};" in html

    inline = (
        GT(exibble[["num"]].head(1), id="tbl")
        .tab_options(table_font_size="16px}")
        .as_raw_html(inline_css=True)
    )
    assert "16px}" not in inline
    assert r"16px\}" in inline


def test_escaped_option_value_stays_in_its_declaration():
    gt = GT(exibble[["num"]].head(1), id="tbl").tab_options(
        table_font_size="16px}", column_labels_border_top_style="solid; color: red"
    )

    # Lean CSS keeps the rule's other declarations, and its own stays whole
    lean = gt.as_raw_html(css="lean")
    assert r"font-size:16px\};font-weight:normal" in lean
    assert r"border-top-style:solid\; color: red;" in lean

    # `!important` goes at the end of the declaration, not at its escaped `;`
    for html in (
        gt.as_raw_html(css="lean", all_important=True),
        gt.as_raw_html(inline_css=True, all_important=True),
    ):
        assert r"solid\ !important" not in html
        assert r"solid\; color: red !important;" in html


def test_container_style_quote_is_escaped():
    html = (
        GT(exibble[["num"]].head(1), id="tbl")
        .tab_options(
            container_width='100px"',
            container_padding_x='0px"',
            container_overflow_x='auto"',
        )
        .as_raw_html()
    )
    opening = html.splitlines()[0]

    assert "width:100px&quot;" in opening
    assert "padding-left:0px&quot;" in opening
    assert "overflow-x:auto&quot;" in opening
    assert opening.endswith('">')
    assert opening.count('"') == 4


def test_show_unknown_target_raises(gt_tbl: GT):
    with pytest.raises(Exception, match="Unknown target display"):
        gt_tbl.show(target="unknown")  # type: ignore[arg-type]


def test_show_notebook_target(gt_tbl: GT):
    import sys

    mock_display_html = MagicMock()
    mock_display_module = MagicMock()
    mock_display_module.display_html = mock_display_html
    mock_ipython_core = MagicMock()
    mock_ipython_core.display = mock_display_module
    mock_ipython = MagicMock()
    mock_ipython.core = mock_ipython_core

    with patch.dict(
        sys.modules,
        {
            "IPython": mock_ipython,
            "IPython.core": mock_ipython_core,
            "IPython.core.display": mock_display_module,
        },
    ):
        gt_tbl.show(target="notebook")

    mock_display_html.assert_called_once()


def test_save_unsupported_selector(gt_tbl: GT):
    with pytest.raises(NotImplementedError, match="selector='table'"):
        with pytest.warns(FutureWarning):
            gt_tbl.save("output.png", selector="div")  # type: ignore[arg-type]


def test_pickle():
    import pickle

    import polars as pl
    from polars.testing import assert_frame_equal

    from great_tables.gt import _get_column_labels

    df = pl.DataFrame({"col": [1, 2, 3]})
    gt_tbl = GT(df).cols_label({"col": "new_col"})

    pickled = pickle.dumps(gt_tbl)
    gt_tbl2 = pickle.loads(pickled)

    # ensure the DataFrame remains unchanged after pickling
    assert_frame_equal(gt_tbl2._tbl_data, df)

    # verify that column label is preserved
    assert _get_column_labels(gt=gt_tbl2, context="html")[0] == "new_col"


def test_pickle_fmt_with_user_function():
    import pickle

    gt_tbl = GT(exibble, id="tbl").fmt(str, columns="char")

    assert pickle.loads(pickle.dumps(gt_tbl)).as_raw_html() == gt_tbl.as_raw_html()


def test_infer_render_target_no_args():
    result = _infer_render_target()
    assert result in ("browser", "notebook")


def test_infer_render_target_import_error():
    with patch.dict("sys.modules", {"IPython": None}):
        result = _infer_render_target()
    assert result == "browser"


@pytest.mark.parametrize("running, dst", [(True, "notebook"), (False, "browser")])
def test_infer_render_target_marimo(running: bool, dst: str):
    marimo = MagicMock()
    marimo.running_in_notebook.return_value = running

    with patch.dict("sys.modules", {"marimo": marimo}):
        assert _infer_render_target(None) == dst


def test_show_notebook_target_in_marimo(gt_tbl: GT):
    marimo = MagicMock()
    marimo.running_in_notebook.return_value = True

    with (
        patch.dict("sys.modules", {"marimo": marimo}),
        patch("IPython.core.display.display_html") as mock_display,
    ):
        gt_tbl.show()

    marimo.output.append.assert_called_once_with(gt_tbl)
    mock_display.assert_not_called()


def test_show_browser_target(gt_tbl: GT):
    with (
        patch("webbrowser.open"),
        patch("great_tables._export._create_temp_file_server") as mock_server,
    ):
        mock_srv = MagicMock()
        mock_srv.server_port = 9999
        mock_server.return_value = mock_srv
        gt_tbl.show(target="browser")
        mock_srv.handle_request.assert_called_once()


def test_infer_render_target_auto(gt_tbl: GT):
    with (
        patch("great_tables._export._infer_render_target", return_value="notebook") as mock_infer,
        patch("IPython.core.display.display_html") as mock_display,
    ):
        gt_tbl.show(target="auto")
        mock_infer.assert_called_once()


def test_gtsave_invalid_extension_raises(gt_tbl: GT):
    import sys

    mock_nokap = MagicMock()
    with patch.dict(sys.modules, {"nokap": mock_nokap}):
        with pytest.raises(ValueError, match="Unsupported file extension"):
            gt_tbl.gtsave("my_table.tiff")


def _skip_without_avif():
    pytest.importorskip("PIL")
    from PIL import features

    if not features.check("avif"):
        pytest.skip("Pillow has no AVIF support")


def test_gtsave_avif_converts_a_png_capture(gt_tbl: GT, tmp_path: Path):
    import sys

    _skip_without_avif()
    from PIL import Image

    # nokap is given a PNG file to capture to (Chrome can't make AVIF), which is converted
    def capture(file, **kwargs):
        assert Path(file).suffix == ".png"
        Image.new("RGB", (40, 20), "purple").save(file)

    mock_nokap = MagicMock()
    mock_nokap.from_html.side_effect = capture
    out = tmp_path / "table.AVIF"
    with patch.dict(sys.modules, {"nokap": mock_nokap}):
        result = gt_tbl.gtsave(out, zoom=3)

    assert result is gt_tbl
    mock_nokap.from_html.assert_called_once()
    assert mock_nokap.from_html.call_args.kwargs["zoom"] == 3
    with Image.open(out) as image:
        assert image.format == "AVIF"
        assert image.size == (40, 20)
    # The capture was made in a temporary directory, so only the AVIF image is left
    assert list(tmp_path.iterdir()) == [out]


def test_gtsave_avif_without_support_raises_before_capturing(gt_tbl: GT, tmp_path: Path):
    import sys

    _skip_without_avif()

    mock_nokap = MagicMock()
    with (
        patch.dict(sys.modules, {"nokap": mock_nokap}),
        patch("PIL.features.check", return_value=False),
    ):
        with pytest.raises(ImportError, match="Pillow with AVIF support"):
            gt_tbl.gtsave(tmp_path / "table.avif")

    mock_nokap.from_html.assert_not_called()
    assert not (tmp_path / "table.avif").exists()


def test_gtsave_passes_max_size_and_renderer(gt_tbl: GT, tmp_path: Path):
    import sys

    mock_nokap = MagicMock()
    renderer = MagicMock()
    with patch.dict(sys.modules, {"nokap": mock_nokap}):
        gt_tbl.gtsave(tmp_path / "table.png", max_size=800, renderer=renderer)

    kwargs = mock_nokap.from_html.call_args.kwargs
    assert kwargs["max_size"] == 800
    assert kwargs["renderer"] is renderer

    with patch.dict(sys.modules, {"nokap": mock_nokap}):
        gt_tbl.gtsave(tmp_path / "table.png")

    kwargs = mock_nokap.from_html.call_args.kwargs
    assert kwargs["max_size"] is None
    assert kwargs["renderer"] is None


def _capture():
    import nokap

    return nokap.Capture(data=b"PNG", format="png", width=40, height=20, timing={})


def test_as_image_returns_the_capture(gt_tbl: GT):
    from nokap import Capture

    from great_tables import TableImage

    renderer = MagicMock()
    with patch("nokap.capture", return_value=_capture()) as capture:
        result = gt_tbl.as_image(
            format="webp",
            selector="body",
            expand=(1, 2, 3, 4),
            zoom=1,
            delay=0.5,
            vwidth=500,
            vheight=400,
            max_size=1568,
            renderer=renderer,
        )

    # The capture, with the table's description as its alternative text
    assert isinstance(result, TableImage) and isinstance(result, Capture)
    assert (result.data, result.format, result.width, result.height) == (b"PNG", "png", 40, 20)
    assert result.alt_text == gt_tbl.describe()
    assert result.to_dict()["alt_text"] == gt_tbl.describe()
    assert result.to_dict(data=True)["data"] == result.base64()

    capture.assert_called_once()
    kwargs = capture.call_args.kwargs
    assert "<table" in kwargs.pop("html")
    # (Nothing is written to a file)
    assert kwargs == {
        "format": "webp",
        "selector": "body",
        "expand": (1, 2, 3, 4),
        "zoom": 1,
        "delay": 0.5,
        "vwidth": 500,
        "vheight": 400,
        "max_size": 1568,
        "renderer": renderer,
    }


def test_as_image_alt_text(gt_tbl: GT):
    with patch("nokap.capture", return_value=_capture()):
        assert gt_tbl.as_image(alt_text="A small table").alt_text == "A small table"
        assert gt_tbl.as_image(alt_text="").alt_text == ""


def test_as_image_defaults_match_gtsave(gt_tbl: GT, tmp_path: Path):
    with (
        patch("nokap.capture", return_value=_capture()) as capture,
        patch("nokap.from_html") as from_html,
    ):
        gt_tbl.as_image()
        gt_tbl.gtsave(tmp_path / "table.png")

    capture_kwargs = capture.call_args.kwargs
    save_kwargs = from_html.call_args.kwargs
    assert capture_kwargs.pop("format") == "png"
    save_kwargs.pop("file")
    assert capture_kwargs == save_kwargs


def test_write_raw_html_creates_file(gt_tbl: GT, tmp_path):
    from great_tables._export import write_raw_html

    out = tmp_path / "table.html"
    write_raw_html(gt_tbl, str(out))
    assert out.exists()
    assert "<table" in out.read_text()
