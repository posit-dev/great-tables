from __future__ import annotations

from typing import TYPE_CHECKING

from ._gridwell import _plain
from ._locations import LocRowGroups
from ._stub import reorder_stub_df
from ._tbl_data import n_rows

if TYPE_CHECKING:
    from ._gt_data import Boxhead, Stubhead
    from .gt import GT


# The most column labels or row groups named in a description; the rest are counted
_MAX_NAMED = 10


def describe(self: GT) -> str:
    """
    Describe a table in a few plain sentences.

    An image of a table can't be read by a screen reader, and a model that can't see images (or a
    chat app that drops them) gets nothing from it. The `describe()` method gives a short
    description of the table in words, for the alternative text of an image of it, or for the text
    around one. It says what the table is (its title and subtitle), how big it is, what its columns
    are, what labels its rows, and how its rows are grouped. It describes the table's structure,
    not its data: for summary statistics of the data, use the DataFrame's own `describe()`.

    The description is in English, and is plain text, so it should be escaped when it's put in
    HTML (with `html.escape()`, for an `alt=` attribute). An image made with
    [`as_image()`](`great_tables.GT.as_image`) comes with it, as its `alt_text` attribute.

    Returns
    -------
    str
        The description, as one to three sentences.

    Examples
    --------
    Let's make a table of some cars from the `gtcars` dataset, with a title and the models in the
    stub, and describe it.

    ```{python}
    from great_tables import GT, data

    gtcars_mini = data.pl.gtcars.select(["mfr", "model", "year", "msrp"]).head(5)

    gt_tbl = (
        GT(gtcars_mini, rowname_col="model")
        .tab_header(title="Some Cars from gtcars")
        .cols_label(mfr="Manufacturer", year="Year", msrp="MSRP")
        .fmt_currency(columns="msrp")
    )

    gt_tbl.describe()
    ```

    With row groups, the description names them too.

    ```{python}
    GT(gtcars_mini, rowname_col="model", groupname_col="mfr").describe()
    ```
    """
    from .gt import _apply_text_transforms_boxhead, _apply_text_transforms_stub

    # The column labels and row groups as the table is built with them, but without formatting
    # the cells, which a description doesn't need (and which takes long for a large table)
    boxhead = _apply_text_transforms_boxhead(self)
    group_transforms = [t for t in self._transforms if isinstance(t.loc, LocRowGroups)]
    group_rows = _apply_text_transforms_stub(
        self._replace(_transforms=group_transforms), reorder_stub_df(self._stub), self._body
    )[0].group_rows

    sentences = [
        _sentence(text)
        for text in [_plain(self._heading.title), _plain(self._heading.subtitle)]
        if text
    ]

    columns = [_plain(col.column_label) or col.var for col in boxhead._get_default_columns()]
    size = f"A table with {_count(n_rows(self._tbl_data), 'row')}"
    size += f" and {_count(len(columns), 'column')}"
    sentences.append(f"{size}: {_named(columns)}." if columns else f"{size}.")

    stub = _stub_labels(boxhead, self._stubhead)
    groups = [_plain(group.defaulted_label()) for group in group_rows]
    in_groups = f"{_count(len(groups), 'group')}: {_named(groups)}"
    if stub and groups:
        sentences.append(f"The rows are labeled by {_named(stub)}, in {in_groups}.")
    elif stub:
        sentences.append(f"The rows are labeled by {_named(stub)}.")
    elif groups:
        sentences.append(f"The rows are in {in_groups}.")

    return " ".join(sentences)


def _stub_labels(boxhead: Boxhead, stubhead: Stubhead) -> list[str]:
    stub = boxhead._get_stub_columns()
    labels = [_plain(col.column_label) or col.var for col in stub]
    # (The stubhead labels the whole stub, or with a list, each of a hierarchical stub's columns)
    if not stub or stubhead is None:
        return labels
    if isinstance(stubhead, list):
        heads = [_plain(head) for head in stubhead] + [""] * len(labels)
        return [head or label for head, label in zip(heads, labels)]
    head = _plain(stubhead)
    return [head] if head else labels


def _sentence(text: str) -> str:
    return text if text.endswith((".", "!", "?", ":")) else f"{text}."


def _count(n: int, noun: str) -> str:
    if n == 0:
        return f"no {noun}s"
    return f"{n:,} {noun}" if n == 1 else f"{n:,} {noun}s"


def _named(names: list[str]) -> str:
    """The names as a list in a sentence ("a, b, and c"), with only the first few named."""
    if len(names) > _MAX_NAMED:
        names = [*names[:_MAX_NAMED], f"{len(names) - _MAX_NAMED:,} more"]
    if len(names) <= 2:
        return " and ".join(names)
    return f"{', '.join(names[:-1])}, and {names[-1]}"
