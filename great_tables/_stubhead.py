from __future__ import annotations

from typing import TYPE_CHECKING

from ._text import BaseText, Text

if TYPE_CHECKING:
    from ._types import GTSelf


def tab_stubhead(self: GTSelf, label: str | Text | list[str | Text]) -> GTSelf:
    """
    Add label text to the stubhead.

    When a table has a stub (the row labels set with `rowname_col=` in `GT()`), the stub column
    gets no column label of its own: the cell above it, the stubhead, is empty. That's often fine,
    but a label there tells the reader what the row labels are, like `"Car"` above a column of car
    models. The `tab_stubhead()` method sets that label.

    The label can be plain text (with markup characters escaped), or Markdown or HTML through
    [`md()`](`great_tables.md`) and [`html()`](`great_tables.html`). With a hierarchical stub
    (where `rowname_col=` is a list of columns), a single label spans all of the stub columns,
    while a list of labels gives each stub column its own: with `rowname_col=["mfr", "model"]`,
    `tab_stubhead(["Maker", "Model"])` labels both. A later call replaces the label set before.
    Without a stub there's no stubhead, so the label isn't shown.

    The stubhead can be styled with [`tab_style()`](`great_tables.GT.tab_style`) and
    [`loc.stubhead()`](`great_tables.loc.stubhead`), and the label is removed with
    [`rm_stubhead()`](`great_tables.GT.rm_stubhead`). The User Guide has more on this in [The Stub:
    Row Labels](../user-guide/header-footer-stub.qmd#the-stub-row-labels).

    Parameters
    ----------
    label
        The text to be used as the stubhead label. We can optionally use the
        [`md()`](`great_tables.md`) and [`html()`](`great_tables.html`) helper functions to style
        the text as Markdown or to retain HTML elements in the text. With a hierarchical stub
        (where `rowname_col=` is a list of columns), a single label spans all of the stub columns;
        alternatively, a list of labels can be provided, one per stub column (outermost first).

    Returns
    -------
    GT
        The GT object is returned. This is the same object that the method is called on so that we
        can facilitate method chaining.

    Examples
    --------
    Using a small subset of the `gtcars` dataset, we can create a table with row labels. Since
    we have row labels in the stub (via use of `rowname_col="model"` in the `GT()` call) we have
    a stubhead, so, let's add a stubhead label (`"car"`) with the `tab_stubhead()` method to
    describe what's in the stub.

    ```{python}
    from great_tables import GT
    from great_tables.data import gtcars

    gtcars_mini = gtcars[["model", "year", "hp", "trq"]].head(5)

    (
        GT(gtcars_mini, rowname_col="model")
        .tab_stubhead(label="car")
    )
    ```

    We can also use Markdown formatting for the stubhead label. In this example, we'll use
    `md("*Car*")` to make the label italicized.

    ```{python}
    from great_tables import GT, md
    from great_tables.data import gtcars

    (
        GT(gtcars_mini, rowname_col="model")
        .tab_stubhead(label=md("*Car*"))
    )
    ```
    """

    # The number of labels in a list is checked against the stub when the table is rendered, since
    # the stub can still be changed (e.g., with `tab_stub()`) after the labels are set
    if isinstance(label, list):
        if not label:
            raise ValueError("`label=` must not be an empty list.")
        if not all(isinstance(x, (str, BaseText)) for x in label):
            raise TypeError("Each item in a `label=` list must be a string, `md()` or `html()`.")

    return self._replace(_stubhead=label)
