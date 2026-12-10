"""
Locations in a table, for targeting with `GT.tab_style()` and `GT.tab_footnote()`.

Each one (e.g., `loc.body()`, `loc.column_labels()`, `loc.stub()`) names a part of the table,
and some narrow it to columns or rows. Pass them as the `locations=` of those methods.
"""

from __future__ import annotations

from ._locations import (
    #
    # Body ----
    LocBody as body,
)
from ._locations import (
    #
    # Column Labels ----
    LocColumnHeader as column_header,
)
from ._locations import (
    LocColumnLabels as column_labels,
)
from ._locations import (
    #
    # Footer ----
    LocFooter as footer,
)
from ._locations import (
    LocFootnotes as footnotes,
)
from ._locations import (
    LocGrandSummary as grand_summary,
)
from ._locations import (
    LocGrandSummaryStub as grand_summary_stub,
)
from ._locations import (
    # Header ----
    LocHeader as header,
)
from ._locations import (
    LocRowGroups as row_group,
)
from ._locations import (
    LocRowGroups as row_groups,
)
from ._locations import (
    LocSourceNotes as source_notes,
)
from ._locations import (
    LocSpannerLabels as spanner_labels,
)
from ._locations import (
    #
    # Stub ----
    LocStub as stub,
)
from ._locations import (
    #
    # Stubhead ----
    LocStubhead as stubhead,
)
from ._locations import (
    LocSubTitle as subtitle,
)
from ._locations import (
    #
    # Summary ----
    LocSummary as summary,
)
from ._locations import (
    LocSummaryStub as summary_stub,
)
from ._locations import (
    LocTitle as title,
)

__all__ = (
    "body",
    "column_header",
    "column_labels",
    "footer",
    "footnotes",
    "grand_summary",
    "grand_summary_stub",
    "header",
    "row_group",
    "row_groups",
    "source_notes",
    "spanner_labels",
    "stub",
    "stubhead",
    "subtitle",
    "summary",
    "summary_stub",
    "title",
)
