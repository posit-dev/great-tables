from __future__ import annotations

from dataclasses import dataclass, fields
from typing import Any

from nokap import Capture


@dataclass(frozen=True)
class TableImage(Capture):
    """
    An image or PDF of a table, with its alternative text.

    This is what [`as_image()`](`great_tables.GT.as_image`) returns: a nokap `Capture` (so it has
    the `data`, `format`, `mime_type`, `width`, `height`, `timing` and `diagnostics` of the
    capture, and its `base64()`, `data_url()` and `save()` methods), with the table's description
    added as `alt_text`.

    Attributes
    ----------
    alt_text
        The table's alternative text: the description from
        [`describe()`](`great_tables.GT.describe`), unless another was given to `as_image()`. It's
        plain text, so escape it (with `html.escape()`) when putting it in HTML.
    """

    alt_text: str = ""

    @classmethod
    def _from_capture(cls, capture: Capture, alt_text: str) -> TableImage:
        return cls(
            **{f.name: getattr(capture, f.name) for f in fields(Capture)},
            alt_text=alt_text,
        )

    def to_dict(self, *, data: bool = False) -> dict[str, Any]:
        """
        A JSON-ready description of the image, with its alternative text.

        `data` (as base64) is only included with `data=True`.
        """
        return {**super().to_dict(data=data), "alt_text": self.alt_text}
