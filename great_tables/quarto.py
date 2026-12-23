from __future__ import annotations

import json
import os
from contextlib import suppress
from typing import Any, cast


def is_quarto_render() -> bool:
    """
    Check if the current environment is a Quarto environment.

    This environment variable check is used to determine if there is currently a Quarto
    render occurring. This is useful for determining if certain rendering options should be
    enabled or disabled for this specific environment. Quarto 1 sets `QUARTO_BIN_PATH` for its
    kernels, while Quarto 2 only sets `QUARTO_EXECUTE_INFO` (as do recent versions of Quarto 1).
    """

    return "QUARTO_BIN_PATH" in os.environ or "QUARTO_EXECUTE_INFO" in os.environ


# The format of the render in progress, as Quarto last sent it to this kernel ({} if that message
# had none). Quarto can keep a kernel running between renders of a document (`quarto preview`, or
# `quarto render` in a terminal), and that kernel's `QUARTO_EXECUTE_INFO` is still the first
# render's, whose file is gone by the next one (or is another format's).
_kernel_format: dict[str, Any] | None = None


def _on_kernel_setup(comm: Any, msg: dict[str, Any]) -> None:
    global _kernel_format
    try:
        fmt: Any = msg["content"]["data"]["options"]["format"]
    except (KeyError, TypeError):
        fmt = None
    _kernel_format = cast("dict[str, Any]", fmt) if isinstance(fmt, dict) else {}
    # (As the kernel does for a comm with no handler)
    comm.close()


def _watch_kernel_setup() -> None:
    """
    Before it runs a document's cells, Quarto opens a `quarto_kernel_setup` comm with the kernel,
    whose message has the render's format: keep it, for each render after this one.
    """

    # (Not in an IPython kernel, there's nothing to watch)
    with suppress(ImportError, AttributeError):
        from IPython import get_ipython

        get_ipython().kernel.comm_manager.register_target("quarto_kernel_setup", _on_kernel_setup)


def _quarto_format() -> dict[str, Any]:
    """
    The format of the Quarto render in progress.

    Takes the format Quarto last sent to the kernel, if it has since `great_tables` was imported
    (from the second render on, in a kernel Quarto keeps running), or else reads it from the file
    named by `QUARTO_EXECUTE_INFO` (which only Quarto 2 and recent versions of Quarto 1 set).
    Anything unknown (no variable, an unreadable file, or missing keys) gives `{}`.
    """

    if _kernel_format is not None:
        return _kernel_format
    try:
        with open(os.environ["QUARTO_EXECUTE_INFO"], encoding="utf-8") as f:
            fmt: Any = json.load(f)["format"]
    except (OSError, ValueError, KeyError, TypeError):
        return {}
    return cast("dict[str, Any]", fmt) if isinstance(fmt, dict) else {}


def quarto_format_is_html() -> bool:
    """
    Check if the Quarto render in progress targets an HTML-based format (an unknown format
    doesn't count as HTML).
    """

    try:
        base_format = _quarto_format()["identifier"]["base-format"]
    except (KeyError, TypeError):
        return False
    return base_format in ("html", "revealjs", "dashboard")


def quarto_table_processing_disabled() -> bool:
    """
    Check if the Quarto render in progress has `html-table-processing: none`, so that Quarto leaves
    the HTML tables of every cell's output alone (as `quarto_disable_processing=` does for one).
    """

    try:
        return bool(_quarto_format()["render"]["html-table-processing"] == "none")
    except (KeyError, TypeError):
        return False


if is_quarto_render():
    _watch_kernel_setup()
