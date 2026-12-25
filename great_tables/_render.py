from __future__ import annotations

import os
from typing import TYPE_CHECKING

from .quarto import is_quarto_render

if TYPE_CHECKING:
    from collections.abc import Mapping
    from typing import Literal, TypeAlias, TypedDict

    RenderEnv: TypeAlias = Literal[
        "quarto", "databricks", "ipython_terminal", "vscode", "positron", "default"
    ]

    class EnvFlags(TypedDict):
        make_page: bool
        all_important: bool


IDE_ENV_FLAGS: Mapping[RenderEnv, EnvFlags] = {
    "default": {"make_page": False, "all_important": False},
    "quarto": {"make_page": False, "all_important": False},
    "databricks": {"make_page": False, "all_important": False},
    "ipython_terminal": {"make_page": False, "all_important": False},
    "vscode": {"make_page": False, "all_important": True},
    "positron": {"make_page": True, "all_important": True},
}


def infer_render_env() -> RenderEnv:
    # Check if we are rendering in the Quarto environment
    _env = os.environ
    if is_quarto_render():
        return "quarto"
    elif "DATABRICKS_RUNTIME_VERSION" in _env:
        return "databricks"
    elif "POSITRON_VERSION" in _env:
        return "positron"
    elif "VSCODE_PID" in _env:
        return "vscode"
    else:
        try:
            import IPython

            shell = IPython.get_ipython()
            if shell.__class__.__name__ == "TerminalInteractiveShell":
                return "ipython_terminal"
        except ImportError:
            pass

    return "default"


def infer_render_env_defaults() -> EnvFlags:
    env = infer_render_env()
    return IDE_ENV_FLAGS[env]
