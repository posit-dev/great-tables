import os
import warnings
from contextlib import contextmanager
from unittest.mock import patch

import pytest

from great_tables import GT, exibble
from great_tables._render import infer_render_env, infer_render_env_defaults
from great_tables._render_checks import RenderWarning, _render_check, _render_check_quarto


@contextmanager
def set_quarto_env():
    import os

    orig = os.environ.get("QUARTO_BIN_PATH", None)

    try:
        os.environ["QUARTO_BIN_PATH"] = "1"
        yield
    finally:
        if orig is not None:
            os.environ["QUARTO_BIN_PATH"] = orig
        else:
            del os.environ["QUARTO_BIN_PATH"]


def test_check_quarto_runs():
    gt = GT(exibble).cols_width({"num": "100px"})

    with set_quarto_env(), pytest.warns(RenderWarning):
        assert infer_render_env() == "quarto"
        gt.render("html")


def test_check_quarto_disable_processing():
    gt = GT(exibble).cols_width({"num": "100px"}).tab_options(quarto_disable_processing=True)

    # assert no warning issued
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        _render_check_quarto(gt)


def test_check_quarto_cols_width():
    gt = GT(exibble).cols_width({"num": "100px"})

    with pytest.warns(RenderWarning):
        _render_check_quarto(gt)


def test_infer_render_env_quarto_2(tmp_path):
    # (Quarto 2 doesn't set QUARTO_BIN_PATH for its kernels, only QUARTO_EXECUTE_INFO)
    with patch.dict(os.environ, {"QUARTO_EXECUTE_INFO": str(tmp_path / "info.json")}, clear=True):
        assert infer_render_env() == "quarto"


@pytest.mark.parametrize(
    "render, warns",
    [
        ({"html-table-processing": "none"}, False),
        ({"html-table-processing": "auto"}, True),
        ({}, True),
        (None, True),
    ],
)
def test_check_quarto_html_table_processing(monkeypatch, tmp_path, render, warns):
    import json

    from great_tables import quarto

    fmt = {"identifier": {"base-format": "html"}}
    if render is not None:
        fmt["render"] = render
    info = tmp_path / "info.json"
    info.write_text(json.dumps({"format": fmt}))
    monkeypatch.setattr(quarto, "_kernel_format", None)
    gt = GT(exibble).cols_width({"num": "100px"})

    with patch.dict(os.environ, {"QUARTO_EXECUTE_INFO": str(info)}, clear=True):
        with warnings.catch_warnings(record=True) as record:
            warnings.simplefilter("always")
            _render_check(gt)
    assert any(issubclass(w.category, RenderWarning) for w in record) is warns


def test_check_quarto_html_table_processing_from_kernel_setup(monkeypatch):
    from great_tables import quarto

    fmt = {"identifier": {"base-format": "html"}, "render": {"html-table-processing": "none"}}
    monkeypatch.setattr(quarto, "_kernel_format", fmt)
    gt = GT(exibble).cols_width({"num": "100px"})

    with set_quarto_env(), warnings.catch_warnings():
        warnings.simplefilter("error")
        _render_check(gt)


def test_infer_render_env_databricks():
    with patch.dict(os.environ, {"DATABRICKS_RUNTIME_VERSION": "1"}, clear=True):
        assert infer_render_env() == "databricks"


def test_infer_render_env_positron():
    with patch.dict(os.environ, {"POSITRON_VERSION": "1"}, clear=True):
        assert infer_render_env() == "positron"


def test_infer_render_env_vscode():
    with patch.dict(os.environ, {"VSCODE_PID": "123"}, clear=True):
        assert infer_render_env() == "vscode"


def test_infer_render_env_default():
    clean_env = {
        k: v
        for k, v in os.environ.items()
        if k
        not in {
            "QUARTO_BIN_PATH",
            "QUARTO_EXECUTE_INFO",
            "DATABRICKS_RUNTIME_VERSION",
            "POSITRON_VERSION",
            "VSCODE_PID",
        }
    }
    with patch.dict(os.environ, clean_env, clear=True):
        with patch("great_tables._render.IPython", create=True) as mock_ipython:
            mock_ipython.get_ipython.return_value = None
            result = infer_render_env()
    assert result == "default"


def test_infer_render_env_ipython_terminal():
    import sys
    from unittest.mock import MagicMock

    clean_env = {
        k: v
        for k, v in os.environ.items()
        if k
        not in {
            "QUARTO_BIN_PATH",
            "QUARTO_EXECUTE_INFO",
            "DATABRICKS_RUNTIME_VERSION",
            "POSITRON_VERSION",
            "VSCODE_PID",
        }
    }

    mock_shell = MagicMock()
    mock_shell.__class__.__name__ = "TerminalInteractiveShell"
    mock_ipython = MagicMock()
    mock_ipython.get_ipython.return_value = mock_shell

    with patch.dict(os.environ, clean_env, clear=True):
        with patch.dict(sys.modules, {"IPython": mock_ipython}):
            result = infer_render_env()
    assert result == "ipython_terminal"


def test_infer_render_env_defaults_returns_dict():
    result = infer_render_env_defaults()
    assert "make_page" in result
    assert "all_important" in result


def test_render_check_runs_quarto_check():
    gt = GT(exibble).cols_width({"num": "100px"})
    with set_quarto_env(), pytest.warns(RenderWarning):
        _render_check(gt)


def test_infer_render_env_no_ipython():
    """When IPython is not installed, infer_render_env falls back to 'default'."""
    import sys
    from unittest.mock import patch

    clean_env = {
        k: v
        for k, v in os.environ.items()
        if k
        not in {
            "QUARTO_BIN_PATH",
            "QUARTO_EXECUTE_INFO",
            "DATABRICKS_RUNTIME_VERSION",
            "POSITRON_VERSION",
            "VSCODE_PID",
        }
    }

    # Remove IPython from sys.modules and make the import fail
    with patch.dict(os.environ, clean_env, clear=True):
        with patch.dict(sys.modules, {"IPython": None}):
            result = infer_render_env()

    assert result == "default"
