from __future__ import annotations

import importlib
import itertools
import re
from collections.abc import Generator, Iterable, Iterator
from collections.abc import Set as AbstractSet
from numbers import Real
from typing import TYPE_CHECKING, Any

from ._tbl_data import _get_cell, _set_cells, _to_nw, get_column_names, is_na, n_rows
from ._text import BaseText, _process_text

if TYPE_CHECKING:
    from types import ModuleType

    from ._gt_data import GTData
    from ._tbl_data import TblData


def _try_import(name: str, pip_install_line: str | None = None) -> ModuleType:
    try:
        return importlib.import_module(name)
    except ImportError:
        if pip_install_line is not None:
            raise ImportError(
                f"Module {name} not found. Run the following to install.\n\n`{pip_install_line}`"
            ) from None
        else:
            raise ImportError(f"Module {name} not found.")


def heading_has_title(title: str | BaseText | None) -> bool:
    return title is not None


def heading_has_subtitle(subtitle: str | BaseText | None) -> bool:
    return subtitle is not None


def _match_arg(x: str, lst: list[str]) -> str:
    # Ensure that `lst` has at least one element
    if not lst:
        raise ValueError("The `lst` object must contain at least one element.")

    # Ensure that all elements in `lst` are strings
    if not all(isinstance(el, str) for el in lst):
        raise ValueError("All elements in the `lst` object must be strings.")

    # Ensure that `lst` does not have duplicates by comparing against
    # a set based on `lst` (using `set()` will remove duplicates)
    if len(lst) != len(set(lst)):
        raise ValueError("The `lst` object must contain unique elements.")

    # Options may be abbreviated by a prefix, as with match.arg() in R
    matched = [el for el in lst if el.startswith(x)]

    # Raise error if there is no match
    if not matched:
        raise ValueError(f"The supplied value (`{x}`) is not an allowed option.")

    # An exact match wins over a prefix shared with longer options
    if x in matched:
        return x

    if len(matched) > 1:
        raise ValueError(
            f"The supplied value (`{x}`) is ambiguous; it matches {', '.join(matched)}."
        )

    return matched[0]


def _assert_list_is_subset(x: list[Any], set_list: list[Any]) -> None:
    if not set(x).issubset(set(set_list)):
        raise AssertionError("The columns provided are not present in the table.")


class OrderedSet(AbstractSet[Any]):
    def __init__(self, d: Iterable[Any] = ()) -> None:
        self._d = self._create(d)

    def _create(self, d: Iterable[Any]) -> dict[Any, bool]:
        return dict.fromkeys(d, True)

    def as_set(self) -> set[Any]:
        return set(self._d)

    def as_list(self) -> list[Any]:
        return list(self._d)

    def as_dict(self) -> dict[Any, bool]:
        return dict(self._d)

    def __contains__(self, k: Any) -> bool:
        return k in self._d

    def __iter__(self) -> Iterator[Any]:
        return iter(self._d)

    def __len__(self) -> int:
        return len(self._d)

    def __repr__(self) -> str:
        cls_name = type(self).__name__
        lst = self.as_list()
        return f"{cls_name}({lst!r})"


def _css_font_name(name: str) -> str:
    """A font name for a CSS `font-family` list: quoted when it has a space or a quote (escaping any
    `\\` and `'` in it), and kept as it is when it's quoted already."""
    if len(name) > 1 and name[0] == name[-1] and name[0] in "'\"":
        return name
    if not any(c in name for c in " '\\"):
        return name
    escaped = name.replace("\\", "\\\\").replace("'", "\\'")
    return f"'{escaped}'"


def _as_css_font_family_attr(fonts: list[str], value_only: bool = False) -> str:
    fonts_w_spaces: list[str] = [_css_font_name(x) for x in fonts]

    fonts_str = ", ".join(fonts_w_spaces)

    if value_only:
        return fonts_str

    return f"font-family: {fonts_str};"


def _collapse_list_elements(lst: list[Any], separator: str = "") -> str:
    """
    Concatenates all elements of a list into a single string, separated by a given separator.

    Args:
        lst (list): The list to be collapsed.
        separator (str, optional): The separator to be used. Defaults to "".

    Returns:
        str: The collapsed string.
    """
    return separator.join(lst)


def _insert_into_list(lst: list[Any], el: Any) -> list[Any]:
    """
    Inserts an element into the beginning of a list and returns the updated list.

    Args:
        lst (list[Any]): The list to insert the element into.
        el (Any): The element to insert.

    Returns:
        list[Any]: The updated list with the element inserted at the beginning.
    """
    lst.insert(0, el)
    return lst


def _str_replace(string: str, pattern: str, replace: str) -> str:
    return string.replace(pattern, replace)


def _str_detect(string: str, pattern: str) -> bool:
    return bool(re.match(pattern, string))


def pairwise(iterable: Iterable[Any]) -> Generator[tuple[Any, Any], None, None]:
    """
    https://docs.python.org/3/library/itertools.html#itertools.pairwise
    pairwise('ABCDEFG') → AB BC CD DE EF FG
    """
    # This function can be replaced by `itertools.pairwise` if we only plan to support
    # Python 3.10+ in the future.
    iterator = iter(iterable)
    a = next(iterator, None)
    for b in iterator:
        yield a, b
        a = b


def seq_groups(seq: Iterable[Any]) -> Generator[tuple[Any, int], None, None]:
    iterator = iter(seq)

    # TODO: 0-length sequence
    a = next(iterator)  # will raise StopIteration if `seq` is empty

    try:
        b = next(iterator)
    except StopIteration:
        yield a, 1
        return

    # We can confirm that we have two elements and both are not `None`,
    # so we can chain them back together as the original seq.
    seq = itertools.chain([a, b], iterator)

    crnt_ttl = 1
    for crnt_el, next_el in pairwise(seq):
        if is_equal(crnt_el, next_el):
            crnt_ttl += 1
        else:
            yield crnt_el, crnt_ttl
            crnt_ttl = 1

    # final step has same elements, so we need to yield one last time
    if is_equal(crnt_el, next_el):
        yield crnt_el, crnt_ttl
    else:
        yield next_el, 1


def is_equal(x: Any, y: Any) -> bool:
    return x is not None and x == y


def _flatten_list(x: Any) -> list[Any]:
    """
    Flatten a list of values.
    """

    flat_list: list[Any] = []
    for element in x:
        if isinstance(element, list):
            flat_list.extend(_flatten_list(element))
        else:
            flat_list.append(element)
    return flat_list


# TODO: type annotations for `data`, `data_tbl`, `formats`, and the return value are not included
# yet since that would result in a circular import. This will be fixed in the future (when HTML
# escaping is implemented).
def _migrate_unformatted_to_output(
    data: GTData,
    data_tbl: TblData,
    formatted_cells: set[tuple[str, int]],
    context: str,
    condense_floats: bool = False,
) -> GTData:
    """
    Escape unformatted cells so they are safe for a specific output context.

    A cell only counts as formatted if a formatter produced a value for it, so cells that every
    formatter skipped (e.g., non-missing cells targeted by `sub_missing()`) are escaped too. With
    `condense_floats=`, an unformatted float is shown as `_condensed_float()` has it.
    """

    # Get all visible cells in the table
    all_visible_cells = _get_visible_cells(data=data_tbl)

    # Get the difference between the visible cells and the formatted cells
    all_unformatted_cells = list(set(all_visible_cells) - formatted_cells)

    # The escaped values of each column, which are set one column at a time
    new_values: dict[str, dict[int, str]] = {}

    for col, row in all_unformatted_cells:
        cell_value = _get_cell(data_tbl, row, col)

        # Missing cells stay null. `_fill_null_cells()` fills the NaNs that polars and pyarrow hold
        # as values
        if cell_value is None or is_na(data_tbl, cell_value):
            continue

        new_values.setdefault(col, {})[row] = _unformatted_text(
            cell_value, context, condense_floats
        )

    for col, values in new_values.items():
        data._body.body = _set_cells(data._body.body, col, values)

    return data


def _unformatted_text(value: Any, context: str, condense_floats: bool) -> str:
    """The text of an unformatted cell, escaped for the output context."""
    if isinstance(value, Real) and value != value:
        # Any float type's NaN, spelled as polars spells it (Python and NumPy spell it `nan`)
        text = "NaN"
    elif condense_floats and isinstance(value, float):
        text = _condensed_float(value)
    else:
        text = str(value)
    return _process_text(text, context=context)


def _fill_null_cells(
    body: TblData, data_tbl: TblData, context: str, condense_floats: bool = False
) -> TblData:
    """
    Give each null body cell whose value isn't missing the text of an unformatted cell.

    These are the cells a formatter or a text transform returned `None` for, and the NaN cells of
    polars and pyarrow, which hold NaN as a value. A missing cell stays null.
    """
    nw_body, nw_data = _to_nw(body), _to_nw(data_tbl)

    for col in nw_body.columns:
        body_col = nw_body.get_column(col)
        if not body_col.null_count():
            continue
        to_fill = body_col.is_null() & ~nw_data.get_column(col).is_null()
        values = {
            row: _unformatted_text(_get_cell(data_tbl, row, col), context, condense_floats)
            for row in to_fill.arg_true().to_list()
        }
        if values:
            body = _set_cells(body, col, values)

    return body


# (Longer than this, a float's shortest text is condensed)
CONDENSED_FLOAT_LENGTH = 12


def _condensed_float(value: float) -> str:
    """
    A float as text: its shortest text that reads back as the float, unless that's longer than
    `CONDENSED_FLOAT_LENGTH`, when it's rounded to 6 significant digits (which drops the noise of
    floating point, as in `0.00015800000000000002`), or for a whole number that's short enough
    without it, shown without its `.0` (`10617809600`). Either way, in scientific notation the
    exponent is marked with an `E` (as in `1.52079E-21`).
    """
    text = str(value)
    if len(text) > CONDENSED_FLOAT_LENGTH:
        whole = f"{value:.0f}"
        if value.is_integer() and len(whole) <= CONDENSED_FLOAT_LENGTH:
            return whole
        return format(value, ".6G")
    return text.replace("e", "E")


# Get a list of tuples for all visible cells in the table
# Define the type of `data` as `TblData` when doing so won't result in a circular import
def _get_visible_cells(data: TblData) -> list[tuple[str, int]]:
    return [(col, row) for col in get_column_names(data) for row in range(n_rows(data))]


def is_valid_http_schema(url: str) -> bool:
    # URI schemes are case-insensitive (RFC 3986, Section 3.1), so `HTTPS://x.com/a.png`
    # names the same remote resource as `https://x.com/a.png`
    return url.lower().startswith(("http://", "https://"))
