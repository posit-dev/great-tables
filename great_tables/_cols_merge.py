from __future__ import annotations

import re
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, Any

from ._tbl_data import Agnostic, _get_cells, _set_cells, is_na
from ._text import _latex_escape, process_string

if TYPE_CHECKING:
    from ._gt_data import Body, GTData
    from ._tbl_data import TblData


@dataclass(frozen=True)
class ColMergeInfo:
    """Information about a column merge operation.

    This class stores the configuration for a column merge and provides methods
    to validate the pattern and perform the actual value merging.

    Attributes
    ----------
    vars
        List of column names to merge. The first column is the target column.
    rows
        List of row indices to apply the merge to.
    type
        Type of merge operation (currently only 'merge' is used).
    pattern
        The pattern string for merging, using {0}, {1}, etc. for column references.
        Supports conditional sections with <<...>> for handling missing values.

    Notes
    -----
    The pattern uses 0-based indexing (e.g., {0} for the first column), consistent
    with standard Python indexing conventions.

    Examples
    --------
    >>> info = ColMergeInfo(
    ...     vars=["first", "last"],
    ...     rows=[0, 1, 2],
    ...     type="merge",
    ...     pattern="{0} {1}"
    ... )
    >>> info.merge("John", "Doe")
    'John Doe'
    """

    vars: list[str]
    rows: list[int]
    type: str
    pattern: str
    sep: str = ""

    @property
    def pattern_columns(self) -> list[str]:
        """Extract unique column references from the pattern string.

        Returns
        -------
        list[str]
            Unique column reference numbers as strings (e.g., ["0", "1"]),
            in the order they first appear in the pattern.
        """
        matches = re.findall(r"\{(\d+)\}", self.pattern)

        seen: set[str] = set()
        result: list[str] = []

        for match in matches:
            if match not in seen:
                result.append(match)
                seen.add(match)

        return result

    def validate_pattern(self) -> None:
        """Validate that pattern references are valid for the provided columns.

        Raises
        ------
        ValueError
            If the pattern references a column index greater than or equal to
            the number of columns.
        """
        for col_ref in self.pattern_columns:
            col_idx = int(col_ref)

            if col_idx >= len(self.vars):
                raise ValueError(
                    f"Pattern references column {{{col_ref}}} but only {len(self.vars)} "
                    f"columns were provided (valid indices are 0 to {len(self.vars) - 1})."
                )

    @staticmethod
    def replace_na(*values: Any, tbl_data: TblData | None = None) -> tuple[Any, ...]:
        """Replace NA values with None for uniform missing value handling.

        This method normalizes various NA representations (NaN, pd.NA, None, etc.)
        to Python's None, making it easy to check for missing values with `is None`.

        Parameters
        ----------
        *values
            Values to check for NA.
        tbl_data
            Optional table data for backend-specific NA detection.
            If not provided, uses generic NA detection.

        Returns
        -------
        tuple
            Values with NA values replaced by None.

        Examples
        --------
        >>> import math
        >>> ColMergeInfo.replace_na("hello", math.nan, "world")
        ('hello', None, 'world')

        >>> ColMergeInfo.replace_na("a", None, "b")
        ('a', None, 'b')
        """
        check_data = tbl_data if tbl_data is not None else Agnostic()
        return tuple(None if is_na(check_data, v) else v for v in values)

    def merge(self, *values: Any) -> str:
        """Merge values according to pattern.

        This method provides a simple interface for merging values. Values that
        are None are treated as missing and will cause conditional sections
        (<<...>>) referencing them to be omitted.

        Parameters
        ----------
        *values
            Values to merge (positional, corresponding to {0}, {1}, etc.).
            Pass None for missing values. Use `replace_na()` first if you need
            to convert NA values from table data.

        Returns
        -------
        str
            The merged string result.

        Examples
        --------
        >>> info = ColMergeInfo(vars=["a", "b"], rows=[0], type="merge", pattern="{0} {1}")
        >>> info.merge("John", "Doe")
        'John Doe'

        >>> info = ColMergeInfo(vars=["a", "b"], rows=[0], type="merge", pattern="{0}<< ({1})>>")
        >>> info.merge("John", None)
        'John'
        """
        col_values = {str(i): str(v) if v is not None else "" for i, v in enumerate(values)}
        col_is_missing = {str(i): v is None for i, v in enumerate(values)}

        return _process_col_merge_pattern(self.pattern, col_values, col_is_missing)


ColMerges = list[ColMergeInfo]


# -- Pattern processing utilities -------------------------------------------------------


def _process_col_merge_pattern(
    pattern: str,
    col_values: dict[str, str],
    col_is_missing: dict[str, bool],
) -> str:
    """Process a column merge pattern by substituting values and handling missing data."""

    # Process conditional sections (`<<...>>`) before the values are put in, so that any `<<`,
    # `>>` or `{n}` within a value is kept as text
    if "<<" in pattern and ">>" in pattern:
        pattern = _resolve_conditional_sections(pattern, col_is_missing)

    # Substitute `{n}` placeholders with values (or "NA" if they are truly missing) in one pass
    def _substitute(match: re.Match[str]) -> str:
        key = match.group(1)
        if key not in col_values:
            return match.group(0)
        return "NA" if col_is_missing.get(key, False) else col_values[key]

    return re.sub(r"\{(\d+)\}", _substitute, pattern)


def _resolve_conditional_sections(text: str, col_is_missing: dict[str, bool]) -> str:
    """Resolve conditional sections marked with <<...>> in a pattern."""
    missing_refs = [f"{{{key}}}" for key, is_missing in col_is_missing.items() if is_missing]

    max_iterations = 100
    iteration = 0

    while "<<" in text and ">>" in text and iteration < max_iterations:
        iteration += 1

        # Find the last occurrence of `<<` (innermost section start)
        last_open = text.rfind("<<")
        if last_open == -1:  # pragma: no cover
            break

        # Find the first `>>` after that `<<`
        first_close = text.find(">>", last_open)
        if first_close == -1:  # pragma: no cover
            break

        # Extract the content between << and >>
        section_content = text[last_open + 2 : first_close]

        # Check if the section references a missing value
        is_dropped = any(ref in section_content for ref in missing_refs)
        replacement = "" if is_dropped else section_content

        text = text[:last_open] + replacement + text[first_close + 2 :]

    return text


def _escape_merge_pattern_latex(pattern: str) -> str:
    """Escape the literal parts of a merge pattern for LaTeX.

    The `{n}` placeholders and the `<<`/`>>` markers of conditional sections are left untouched.
    The markers are found as `_resolve_conditional_sections()` finds them (the last `<<`, then the
    first `>>` after it), so a `<` or `>` that isn't part of one (as in `"{0} >> {1}"`, or the first
    `<` of `<<<`) is escaped like any other text.
    """
    # Mark each section's `<<` and `>>` with characters a pattern doesn't have, so they're kept
    text = pattern
    while True:
        open_idx = text.rfind("<<")
        close_idx = text.find(">>", open_idx) if open_idx != -1 else -1
        if close_idx == -1:
            break
        text = (
            text[:open_idx]
            + "\x00\x00"
            + text[open_idx + 2 : close_idx]
            + "\x01\x01"
            + text[close_idx + 2 :]
        )

    escaped = process_string(text, r"(\{\d+\}|\x00|\x01)", _latex_escape)

    return escaped.replace("\x00", "<").replace("\x01", ">")


def merge_pattern(pattern: str, *values: Any) -> str:
    """Merge values into a pattern string.

    This is a convenience function for quick experimentation with merge patterns
    outside of a GT table context.

    Parameters
    ----------
    pattern
        Pattern with {0}, {1}, etc. for positional values.
        Use <<...>> for conditional sections that are omitted
        if any referenced value inside is missing (None, NaN, etc.).
    *values
        Values to substitute (0-indexed in pattern).

    Returns
    -------
    str
        The merged string result.

    Examples
    --------
    >>> merge_pattern("{0} {1}", "John", "Doe")
    'John Doe'

    >>> merge_pattern("{0}<< ({1})>>", "John", None)
    'John'

    >>> merge_pattern("{0}—{1}", 10, 20)
    '10—20'

    >>> merge_pattern("{0}<< to {1}<< to {2}>>>>", 10, 20, None)
    '10 to 20'
    """
    normalized = ColMergeInfo.replace_na(*values)
    info = ColMergeInfo(pattern=pattern, vars=[], rows=[], type="merge")
    return info.merge(*normalized)


def perform_col_merge(data: GTData, context: str) -> GTData:
    """Perform all column merge operations on the table data.

    This function processes all column merge operations registered on the GT object,
    modifying the body data to contain the merged values.

    Parameters
    ----------
    data
        The GTData object containing the table data and merge operations.

    Returns
    -------
    GTData
        The modified GTData object with merged columns.
    """
    if not data._col_merge:
        return data

    new_body = data._body.copy()

    for col_merge in data._col_merge:
        new_body = _apply_single_col_merge(
            col_merge=col_merge,
            body=new_body,
            tbl_data=data._tbl_data,
            context=context,
        )

    return data._replace(_body=new_body)


def _apply_single_col_merge(
    col_merge: ColMergeInfo,
    body: Body,
    tbl_data: TblData,
    context: str,
) -> Body:
    """Apply a single column merge operation to the body.

    Parameters
    ----------
    col_merge
        The column merge specification.
    body
        The body data to modify.
    tbl_data
        The original table data (for checking missing values).
    context
        The output context (e.g., "html" or "latex").

    Returns
    -------
    Body
        The modified body data.
    """
    supported_types = ("merge", "merge_uncert", "merge_range", "merge_n_pct")
    if col_merge.type not in supported_types:  # pragma: no cover
        raise NotImplementedError(
            f"Column merge type {col_merge.type!r} is not supported. "
            f"Supported types are: {supported_types}."
        )

    if col_merge.type == "merge":
        col_merge.validate_pattern()

        # The literal parts of the pattern are plain text, so special characters in them are
        # escaped for LaTeX (the `{n}` placeholders and `<<`/`>>` markers are left as is)
        if context == "latex":
            col_merge = replace(col_merge, pattern=_escape_merge_pattern_latex(col_merge.pattern))

    target_column = col_merge.vars[0]

    # The separator is plain text, so special characters in it are escaped for LaTeX (as is done
    # for the literal parts of a formatter's `pattern=`)
    sep = _latex_escape(col_merge.sep) if context == "latex" else col_merge.sep

    # Each column is looked up once, and not for every cell
    rows = col_merge.rows
    columns = [_get_column_values(body, tbl_data, col_merge, name) for name in col_merge.vars]
    display_columns, original_columns = zip(*columns)

    # The merged values, set in one go once every row is merged (each row only reads its own cells)
    merged_values: dict[int, str] = {}

    for row_idx, texts, originals in zip(rows, zip(*display_columns), zip(*original_columns)):
        values = list(texts)

        if col_merge.type in ("merge_uncert", "merge_range", "merge_n_pct"):
            # These merges look for missing values in the original data, so text from
            # sub_missing() is never merged in as a value
            is_missing = [is_na(tbl_data, original_value) for original_value in originals]

            # A missing base value (or both ends of a range missing) leaves the cell as it is
            # (empty, or the sub_missing() text)
            keep_cell = all(is_missing) if col_merge.type == "merge_range" else is_missing[0]
            if keep_cell:
                merged_values[row_idx] = values[0] or ""
                continue

            values = [None if missing else value for value, missing in zip(values, is_missing)]

        # Dispatch to the appropriate merge strategy
        if col_merge.type == "merge":
            merged_value = col_merge.merge(*values)
        elif col_merge.type == "merge_uncert":
            merged_value = _merge_uncert(values, sep, context, originals)
        elif col_merge.type == "merge_range":
            merged_value = _merge_range(values, sep)
        else:  # "merge_n_pct"
            merged_value = _merge_n_pct(values, originals[0])

        merged_values[row_idx] = merged_value

    body.body = _set_cells(body.body, target_column, merged_values)

    return body


def _get_column_values(
    body: Body, tbl_data: TblData, col_merge: ColMergeInfo, col_name: str
) -> tuple[list[str | None], list[Any]]:
    """Get the text of a column's cells to use in a merge, and the original values that were read.

    The formatted (body) value is preferred, falling back to the original value. A cell's text is
    only None (missing) if BOTH are NA, so cols_merge() keeps sub_missing() replacements (e.g.,
    "--") as values. The uncertainty, range and n/pct merges check the original data for missing
    values as well, so they need all the original values. Reading those can be slow (e.g., PyArrow
    timestamps with a time zone), so cols_merge() only reads the ones it falls back to, and the
    others are given as None.
    """
    rows = col_merge.rows
    texts = [
        None if is_na(body.body, value) else str(value)
        for value in _get_cells(body.body, col_name, rows)
    ]
    originals: list[Any] = [None] * len(rows)

    missing = [i for i, text in enumerate(texts) if text is None]
    to_read = missing if col_merge.type == "merge" else range(len(rows))
    if to_read:
        cells = _get_cells(tbl_data, col_name, [rows[i] for i in to_read])
        for i, value in zip(to_read, cells):
            originals[i] = value

    for i in missing:
        if not is_na(tbl_data, originals[i]):
            texts[i] = str(originals[i])

    return texts, originals


def _merge_uncert(
    values: list[Any],
    sep: str,
    context: str,
    originals: tuple[Any, ...],
) -> str:
    """Apply uncertainty merge semantics.

    NA handling (an NA in col_val is handled before this is called):
    - NA in col_uncert -> show only col_val
    - For asymmetric (3 columns): val (+upper/−lower)
    """
    col_val = values[0]

    if len(values) == 2:
        # Symmetric uncertainty: val ± uncert
        col_uncert = values[1]
        if col_uncert is None:
            return str(col_val)
        return f"{col_val}{sep}{col_uncert}"
    else:
        # Asymmetric uncertainty: val (+upper/−lower)
        col_lower = values[1]
        col_upper = values[2] if len(values) > 2 else None

        # LaTeX output gets a plain hyphen-minus rather than the Unicode minus sign
        minus_mark = "-" if context == "latex" else "\u2212"

        if col_lower is None and col_upper is None:
            return str(col_val)
        elif col_lower is None:
            return f"{col_val} (+{col_upper})"
        elif col_upper is None:
            return f"{col_val} ({minus_mark}{col_lower})"
        elif originals[1] == originals[2]:
            # When lower == upper, use symmetric format (comparing the original values, as gt
            # does, rather than the formatted ones)
            return f"{col_val}{sep}{col_lower}"
        else:
            return f"{col_val} (+{col_upper}/{minus_mark}{col_lower})"


def _merge_range(values: list[Any], sep: str) -> str:
    """Apply range merge semantics.

    NA handling (an NA in both columns is handled before this is called):
    - NA in col_begin -> show only col_end
    - NA in col_end -> show only col_begin
    """
    col_begin = values[0]
    col_end = values[1]

    if col_begin is None:
        return str(col_end)
    elif col_end is None:
        return str(col_begin)
    else:
        return f"{col_begin}{sep}{col_end}"


def _merge_n_pct(values: list[Any], original_n: Any) -> str:
    """Apply count-and-percentage merge semantics.

    NA handling (an NA in col_n is handled before this is called):
    - NA in col_pct -> show only col_n
    - Zero in col_n (original value) -> show only "0" (no percentage)
    """
    col_n = values[0]
    col_pct = values[1]

    # Check if the original value of col_n is zero
    try:
        if float(original_n) == 0:
            return str(col_n)
    except (TypeError, ValueError):
        pass

    if col_pct is None:
        return str(col_n)

    return f"{col_n} ({col_pct})"
