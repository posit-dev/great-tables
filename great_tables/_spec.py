"""Tables as specs: `GT.from_spec()`, `GT.to_spec()` and `spec_to_python()`.

A spec is JSON that says how a table is made: its data, the arguments of `GT()`, and the GT methods
to call, each one as `[method, arguments]`. Every GT table records the methods called on it (see
`record_calls()`), so that `to_spec()` can write a spec for any table, and the calls of a Table
Markdown directive (`GT.from_markdown()`) are followed here as a spec's are.
"""

from __future__ import annotations

import ast
import contextvars
import copy
import dataclasses
import datetime
import decimal
import difflib
import functools
import importlib.util
import inspect
import json
import keyword
import math
import operator
import re
import typing
from collections.abc import Callable, Iterable
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal, NamedTuple, TypeAlias, cast

from . import loc, style
from ._gt_data import GTData, _Call
from ._helpers import GoogleFont, _StubSentinel, google_font, html, md, pct, px, stub
from ._styles import FromColumn
from ._tbl_data import (
    NwExpr,
    _get_column_kind,
    _get_column_values,
    frame_from_dict,
    frame_from_file,
    get_column_names,
    is_na,
)
from ._text import Html, Md, SandboxedMd, Text, _sandboxed
from ._utils import is_dict, is_list

if TYPE_CHECKING:
    from .gt import GT

SPEC = "great_tables/1"

_SelectorKind: TypeAlias = Literal["starts_with", "ends_with", "contains", "matches"]
_RuleKind: TypeAlias = Literal["where", "top_n", "bottom_n"]
_Operator: TypeAlias = Literal["==", "!=", "<", "<=", ">", ">=", "in", "not in"]
_Module: TypeAlias = Literal["loc", "style"]
_ParamKind: TypeAlias = Literal[
    "locations", "names or locations", "styles", "rows", "columns", "mapping", "value"
]

_KEYS = ("spec", "data", "gt", "calls")
_DATA = ("columns", "typed_columns", "records", "dataset", "path")
_TAGS = ("md", "html", "px", "pct", "google_font", "from_column")
_SELECTORS: tuple[_SelectorKind, ...] = ("starts_with", "ends_with", "contains", "matches")
_RULES: tuple[_RuleKind, ...] = ("where", "top_n", "bottom_n")
_COMPARE = {
    "==": operator.eq,
    "!=": operator.ne,
    "<": operator.lt,
    "<=": operator.le,
    ">": operator.gt,
    ">=": operator.ge,
}
_OPERATORS: tuple[_Operator, ...] = ("==", "!=", "<", "<=", ">", ">=", "in", "not in")

# The GT methods that build a table (filled by `record_calls()`, with their functions)
_METHODS: dict[str, Callable[..., Any]] = {}

# How deep the calls of GT methods are, so that only the outermost one is recorded (and not the
# methods it calls itself)
_depth = contextvars.ContextVar("great_tables_call_depth", default=0)


@dataclasses.dataclass(frozen=True)
class _Context:
    """What's being read (a spec or a directive), for its errors, and whether HTML is read."""

    noun: str
    whole: str
    unsafe: bool = False

    def at(self, path: str) -> str:
        return f"The {self.noun}'s `{path}`" if path else self.whole


class _Condition(NamedTuple):
    """A condition for rows. For `top_n` and `bottom_n`, `target` is the number of rows."""

    column: str
    op: _Operator | Literal["top_n", "bottom_n"]
    target: Any
    at: str


# Recording calls ----


def record_calls(cls: type[GT]) -> None:
    """Have each of the GT methods that build a table record its calls in the table's recipe."""
    for name, method in list(vars(cls).items()):
        if (
            inspect.isfunction(method)
            and not name.startswith("_")
            and name != "save"
            and method.__annotations__.get("return") == "GTSelf"
        ):
            _METHODS[name] = method
            setattr(cls, name, _recorded(name, method))


def _recorded(name: str, method: Callable[..., Any]) -> Callable[..., Any]:
    signature = inspect.signature(method)
    params = signature.parameters

    @functools.wraps(method)
    def recorded(self: Any, *args: Any, **kwargs: Any) -> Any:
        depth = _depth.get()
        token = _depth.set(depth + 1)
        try:
            result = method(self, *args, **kwargs)
        finally:
            _depth.reset(token)
        recipe = getattr(result, "_recipe", None)
        # (A call that leaves the table as it was, giving back the same table, isn't recorded)
        if depth or recipe is None or result is self or not isinstance(result, GTData):
            return result
        found: dict[str, Any] = {}
        for key, value in list(signature.bind(self, *args, **kwargs).arguments.items())[1:]:
            kind = params[key].kind
            if kind is inspect.Parameter.VAR_KEYWORD:
                found.update(value)
            elif kind is inspect.Parameter.VAR_POSITIONAL:
                found[key] = list(value)
            else:
                found[key] = value
        calls = (*recipe.calls, _Call(name, found))
        return result._replace(_recipe=dataclasses.replace(recipe, calls=calls))

    return recorded


# Reading a spec ----


def from_spec(
    cls: type[GT],
    spec: dict[str, Any] | str,
    *,
    data: Any = None,
    paths: bool = False,
    unsafe: bool = False,
) -> GT:
    """
    Make a table from a spec.

    A spec describes a table in JSON: its data, the arguments for `GT()`, and the GT methods to
    call, in order. The `GT.from_spec()` constructor makes the table a spec describes, so that a
    table can be made from a spec that a model writes (or one kept in a file) without running any
    code. A spec that can't be followed raises an error that says which part of it is wrong, and
    for a misspelled name, what was likely meant, so that a model can correct it.

    A spec is a JSON object with these keys, all but `"spec"` optional:

    - `"spec"`: the version of the spec's format, `"great_tables/1"`
    - `"data"`: the table's data, as `{"columns": {name: [values]}}`, as `{"records": [{name:
      value}]}`, as `{"dataset": name}` for one of the datasets in `great_tables.data`, or as
      `{"path": file}` for a CSV, TSV, Parquet, JSON or NDJSON file (read only with `paths=True`).
      It can be left out when `data=` gives the data. Columns with decimals are given as
      `{"typed_columns": {name: [values]}}`, where `{"$decimal": "2.675"}` is a decimal. (In
      `"columns"` and `"records"`, that object is a value like any other.)
    - `"gt"`: the arguments for `GT()`, like `"rowname_col"` and `"groupname_col"`
    - `"calls"`: the GT methods to call, each one as `[method, arguments]`

    A call can be any of the GT methods that build a table (not those that make something of it,
    like `as_raw_html()`), with its arguments named as they are in Python. Arguments that take
    functions (like the `fns=` of `fmt()`) can't be given, since JSON can't hold functions. In the
    arguments:

    - `{"md": "..."}` is Markdown text (as with [`md()`](`great_tables.md`)), and
      `{"html": "..."}` is HTML (read only with `unsafe=True`)
    - `{"px": 2}` and `{"pct": 50}` are lengths, `{"google_font": name}` is a font from Google
      Fonts, and `{"from_column": column}` takes a style's values from a column
    - a location is given by its name and arguments (`{"body": {"columns": ["price"]}}` is
      `loc.body(columns=["price"])`), and so is a style (`{"text": {"weight": "bold"}}`)
    - columns can be chosen by their names, with `{"starts_with": text}`, `{"ends_with": text}`,
      `{"contains": text}` or `{"matches": regex}`
    - rows can be chosen by their values, with `{"where": [column, operator, value]}` (or a list
      of these conditions, which must all hold), where the operator is `"=="`, `"!="`, `"<"`,
      `"<="`, `">"`, `">="`, `"in"` or `"not in"`. A missing value never matches, and in a column
      of dates, a date in ISO 8601 form (like `"2024-05-01"`) is compared as a date. The rows with
      a column's highest or lowest values are chosen with `{"top_n": [column, n]}` and
      `{"bottom_n": [column, n]}`.
    - `"stub()"` is the stub (and `"stub(1)"` a level of it), as with [`stub`](`great_tables.stub`)

    Data given in the spec (or read from a dataset or a file) are made a Polars DataFrame, or a
    Pandas DataFrame if Polars isn't installed. Any table can be written as a spec with
    [`to_spec()`](`great_tables.GT.to_spec`), and a spec can be written as the Python code that
    makes its table with [`spec_to_python()`](`great_tables.spec_to_python`).

    Parameters
    ----------
    spec
        The spec, as a dictionary or as JSON text.
    data
        The table's data, as a DataFrame. It takes the place of the spec's `"data"`.
    paths
        Whether to read a file named by the spec's `{"path": ...}` data. By default, this is
        `False`, so that a spec can't read files.
    unsafe
        Whether the spec can put HTML and CSS in the table as they're written. By default, this is
        `False`, so that a table can be made from a spec that isn't trusted (like one a model
        wrote): the spec's `{"html": "..."}` text isn't read, its Markdown (and the Markdown in a
        column given to `fmt_markdown()`) has no raw HTML, a link can't run a script (as with
        `javascript:`), `fmt_image()` doesn't read files, and the text given to arguments that
        aren't for text (like the `pattern=` of formatters) can't have a `"` or a `<` that starts a
        tag. The calls that put CSS or HTML in the table as it's written (`opt_css()`,
        `style.css()`, `tab_options(table_additional_css=)` and `fmt_passthrough(escape=False)`)
        can't be made.

    Returns
    -------
    GT
        A GT object.

    Examples
    --------
    Here, a spec gives a table's data, a title, the formatting of its values and a style for the
    row with the highest sales.

    ```{python}
    from great_tables import GT

    spec = {
        "spec": "great_tables/1",
        "data": {
            "columns": {
                "region": ["North", "South", "East", "West"],
                "sales": [18450.5, 12980.0, 355.25, 66210.75],
                "change": [0.042, -0.013, 0.0, 0.087],
            }
        },
        "gt": {"rowname_col": "region"},
        "calls": [
            ["tab_header", {"title": "Sales by Region", "subtitle": {"md": "*Fourth quarter*"}}],
            ["fmt_currency", {"columns": "sales", "decimals": 0}],
            ["fmt_percent", {"columns": "change", "decimals": 1, "force_sign": True}],
            [
                "tab_style",
                {
                    "style": {"text": {"weight": "bold"}},
                    "locations": {"body": {"rows": {"top_n": ["sales", 1]}}},
                },
            ],
        ],
    }

    GT.from_spec(spec)
    ```

    A spec with a mistake in it raises an error that says where the mistake is.

    ```{python}
    spec = {
        "spec": "great_tables/1",
        "data": {"dataset": "exibble"},
        "calls": [["fmt_numbr", {"columns": "num"}]],
    }

    try:
        GT.from_spec(spec)
    except ValueError as e:
        print(e)
    ```
    """
    ctx = _Context("spec", "The spec", unsafe)
    if isinstance(spec, str):
        try:
            spec = json.loads(spec)
        except json.JSONDecodeError as e:
            raise ValueError(f"The spec isn't valid JSON: {e}.") from e
    found = read_body(spec, _KEYS, ctx)
    gt_args = check_gt_args(cls, found.get("gt", {}), ctx)
    if data is None:
        if "data" not in found:
            raise ValueError(
                "The spec has no `data`, so the table's data must be given with `data=`."
            )
        data = _read_data(found["data"], paths, ctx)
    try:
        gt = cls(data, **gt_args)
    except Exception as e:
        raise ValueError(f"The spec's `gt` (`GT()`) failed: {e}") from e
    if "data" in found and gt._recipe is not None:
        recipe = dataclasses.replace(gt._recipe, data=copy.deepcopy(found["data"]))
        gt = gt._replace(_recipe=recipe)
    for i, call in enumerate(found.get("calls", [])):
        gt = apply_call(gt, call, f"calls[{i}]", ctx)
    return gt


def read_body(body: Any, keys: tuple[str, ...], ctx: _Context) -> dict[str, Any]:
    """The spec (or directive), with its keys and its version checked."""
    if not is_dict(body):
        raise ValueError(f"{ctx.whole} must be a JSON object (`{{...}}`).")
    for key in body:
        if key not in keys:
            raise _unknown("key", key, keys, "", ctx)
    if "spec" not in body:
        raise ValueError(f'{ctx.whole} needs a `"spec": "{SPEC}"` key.')
    if body["spec"] != SPEC:
        raise ValueError(
            f"{ctx.whole} is for {body['spec']!r}, but this version of Great Tables reads {SPEC!r}."
        )
    if not isinstance(body.get("calls", []), list):
        raise ValueError(f"{ctx.at('calls')} must be a list of `[method, arguments]` lists.")
    return body


def check_gt_args(cls: type[GT], args: Any, ctx: _Context) -> dict[str, Any]:
    """The arguments for `GT()` (or for `cls()`), with their names checked."""
    if not is_dict(args):
        raise ValueError(f"{ctx.at('gt')} must be an object of arguments for `GT()`.")
    names = [name for name in inspect.signature(cls.__init__).parameters if name != "self"][1:]
    for key in args:
        if key not in names:
            raise _unknown("argument", key, names, "gt", ctx)
    # (The table's `id` is written in its HTML and its CSS)
    if not ctx.unsafe and "id" in args:
        _check_plain(args["id"], "gt.id", ctx)
    return dict(args)


_FILES = (".csv", ".tsv", ".parquet", ".json", ".ndjson", ".jsonl")


def _data_parts(found: Any, ctx: _Context) -> tuple[str, Any]:
    """The kind of the spec's data and its value (with records made columns), checked."""
    shapes = (
        '`{"columns": {name: [values]}}`, `{"records": [{name: value}]}`, `{"dataset": name}` '
        'or `{"path": file}`'
    )
    if not is_dict(found) or len(found) != 1:
        raise ValueError(f"{ctx.at('data')} must be one of {shapes}.")
    key, value = next(iter(found.items()))
    at = f"data.{key}"
    if key not in _DATA:
        raise _unknown("kind of data", key, _DATA, "data", ctx)
    if key == "dataset":
        from .data import _DatasetNames

        names = typing.get_args(_DatasetNames)
        if value not in names:
            raise _unknown("dataset", value, names, at, ctx)
        return key, value
    if key == "path":
        if not isinstance(value, str):
            raise ValueError(f"{ctx.at(at)} must be the path of a file, as a string.")
        if Path(value).suffix.lower() not in _FILES:
            listed = ", ".join(f"`{kind}`" for kind in _FILES)
            raise ValueError(f"{ctx.at(at)} must be a file ending in one of {listed}.")
        return key, value
    if key == "records":
        if not is_list(value) or not all(isinstance(record, dict) for record in value):
            raise ValueError(f"{ctx.at(at)} must be a list of rows, each one `{{name: value}}`.")
        records = cast(list[dict[str, Any]], value)
        keys = dict.fromkeys(name for record in records for name in record)
        value = {name: [record.get(name) for record in records] for name in keys}
    elif not is_dict(value) or not all(isinstance(values, list) for values in value.values()):
        raise ValueError(f"{ctx.at(at)} must be an object of columns, each one `name: [values]`.")
    columns = cast(dict[str, list[Any]], value)
    if len({len(values) for values in columns.values()}) > 1:
        raise ValueError(f"{ctx.at(at)} has columns of different lengths.")
    if key == "typed_columns":
        columns = {name: _read_decimals(name, x, at, ctx) for name, x in columns.items()}
    return "columns", {name: _alike(values) for name, values in columns.items()}


# The key of a decimal in a spec's data, as `{"$decimal": "2.675"}` (JSON only has floats)
_DECIMAL = "$decimal"


def _fits_decimal(values: list[Any]) -> bool:
    """Polars uses a single scale for the whole column, with up to 38 digits."""
    whole = scale = 0
    for x in values:
        if x is None:
            continue
        if not isinstance(x, decimal.Decimal) or not x.is_finite():
            return False
        scale = max(scale, -cast(int, x.as_tuple().exponent))
        whole = max(whole, x.adjusted() + 1)
    return whole + scale <= 38


def _write_decimals(values: list[Any]) -> list[Any]:
    """Tag decimal columns, retaining the float fallback for unsupported columns."""
    if not any(isinstance(x, decimal.Decimal) for x in values):
        return values
    if _fits_decimal(values):
        return [None if x is None else {_DECIMAL: str(x)} for x in values]
    return [float(x) if isinstance(x, decimal.Decimal) else x for x in values]


def _read_decimals(name: str, values: list[Any], at: str, ctx: _Context) -> list[Any]:
    """The values, with decimals for the tagged ones."""
    if not any(isinstance(x, dict) and list(x) == [_DECIMAL] for x in values):
        return values
    found: list[decimal.Decimal | None] = []
    for i, x in enumerate(values):
        if x is None:
            found.append(None)
            continue
        text = x[_DECIMAL] if isinstance(x, dict) and list(x) == [_DECIMAL] else None
        try:
            number = decimal.Decimal(text) if isinstance(text, str) else None
        except decimal.InvalidOperation:
            number = None
        if number is None or not number.is_finite():
            raise ValueError(
                f"{ctx.at(f'{at}.{name}[{i}]')} must be a decimal of at most 38 digits, like "
                f'`{{"{_DECIMAL}": "2.675"}}`, as the column has other decimals.'
            )
        found.append(number)
    if not _fits_decimal(found):
        raise ValueError(f"{ctx.at(at)} column {name!r} needs more than 38 decimal digits.")
    return found


def _alike(values: list[Any]) -> list[Any]:
    """The values, with whole numbers as floats where there are floats too.

    JSON has one kind of number, but Polars makes a column of the kind it finds first: it refuses
    `[1, 2.5]`, and cuts the `2.5` of `[[1], [2.5]]` to `2`.
    """
    present = [x for x in values if x is not None]
    if not present:
        return values
    if all(isinstance(x, list) for x in present):
        items = iter(_alike([item for x in present for item in x]))
        return [None if x is None else [next(items) for _ in x] for x in values]
    if all(isinstance(x, dict) for x in present):
        names = dict.fromkeys(name for x in present for name in x)
        fields = {name: iter(_alike([x[name] for x in present if name in x])) for name in names}
        return [None if x is None else {name: next(fields[name]) for name in x} for x in values]
    if {type(x) for x in present} == {int, float}:
        try:
            return [None if x is None else float(x) for x in values]
        except OverflowError:
            # (a whole number too large for a float is left for Polars to refuse)
            return values
    return values


def _read_data(found: Any, paths: bool, ctx: _Context) -> Any:
    key, value = _data_parts(found, ctx)
    at = f"data.{next(iter(found))}"
    if key == "dataset":
        from .data import load_dataset

        return load_dataset(value, tbl_type="polars" if _has_polars() else "pandas")
    if key == "path":
        if not paths:
            raise ValueError(f"{ctx.at(at)} names a file, which is only read with `paths=True`.")
        return _read_file(value, at, ctx)
    try:
        return frame_from_dict(value)
    except Exception as e:
        raise ValueError(f"{ctx.at(at)} can't be made a DataFrame: {e}") from e


def _read_file(path: str, at: str, ctx: _Context) -> Any:
    try:
        return frame_from_file(path)
    except Exception as e:
        raise ValueError(f"{ctx.at(at)} couldn't be read: {e}") from e


def _has_polars() -> bool:
    return importlib.util.find_spec("polars") is not None


def apply_call(gt: GT, call: Any, path: str, ctx: _Context) -> GT:
    """The table, after one of the spec's (or directive's) calls."""
    name, found = _call_parts(call, path, ctx)
    method = _METHODS[name]
    pos, kwargs = _arguments(gt, name, method, found, f"{path}[1]", ctx)
    before = gt._recipe
    # (The formatters that the method sets up keep HTML out of the table, unless `unsafe=True`)
    token = _sandboxed.set(not ctx.unsafe)
    try:
        result = cast("GT", getattr(gt, name)(*pos, **kwargs))
    except Exception as e:
        raise ValueError(f"{ctx.at(path)} (`{name}()`) failed: {e}") from e
    finally:
        _sandboxed.reset(token)
    # (The call keeps the spec's arguments, which `to_spec()` writes as they were)
    recipe = result._recipe
    if before is not None and recipe is not None and len(recipe.calls) == len(before.calls) + 1:
        last = dataclasses.replace(recipe.calls[-1], spec=copy.deepcopy(found))
        result = result._replace(_recipe=dataclasses.replace(recipe, calls=(*before.calls, last)))
    return result


def _call_parts(call: Any, path: str, ctx: _Context) -> tuple[str, dict[str, Any]]:
    parts = call if is_list(call) else []
    if not 1 <= len(parts) <= 2:
        raise ValueError(f"{ctx.at(path)} must be a `[method, arguments]` list.")
    name: Any = parts[0]
    found: Any = parts[1] if len(parts) == 2 else {}
    if name not in _METHODS:
        from .gt import GT

        if isinstance(name, str) and not name.startswith("_") and hasattr(GT, name):
            raise ValueError(
                f"{ctx.at(f'{path}[0]')} is `{name}()`, which isn't a method that builds a "
                f"table, so a {ctx.noun} can't call it."
            )
        others = "any GT method that builds a table, like `tab_header()` or `fmt_number()`"
        raise _unknown("method", name, list(_METHODS), f"{path}[0]", ctx, others)
    if not is_dict(found):
        raise ValueError(f"{ctx.at(f'{path}[1]')} must be an object of arguments.")
    return name, found


# The arguments of a call ----


def _params(
    fn: Callable[..., Any],
) -> tuple[dict[str, inspect.Parameter], inspect.Parameter | None]:
    """A function's parameters (but `self` and `**kwargs`), and its `**kwargs` (if it has it)."""
    named: dict[str, inspect.Parameter] = {}
    any_name = None
    for key, param in inspect.signature(fn).parameters.items():
        if param.kind is inspect.Parameter.VAR_KEYWORD:
            any_name = param
        elif key != "self":
            named[key] = param
    return named, any_name


def _check_args(
    owner: str, fn: Callable[..., Any], found: dict[str, Any], path: str, ctx: _Context
) -> dict[str, inspect.Parameter]:
    """The parameter for each of the arguments (with their names and their values checked)."""
    named, any_name = _params(fn)
    params: dict[str, inspect.Parameter] = {}
    for key, value in found.items():
        at = f"{path}.{key}"
        param = named.get(key, any_name)
        if param is None:
            raise _unknown(f"argument of `{owner}()`", key, list(named), at, ctx)
        annotation = str(param.annotation)
        if _takes_functions(annotation):
            raise ValueError(
                f"{ctx.at(at)} is for {_function(annotation)} (`{owner}({key}=)` takes one), "
                f"which a {ctx.noun} can't hold."
            )
        if param.kind is inspect.Parameter.VAR_POSITIONAL and not isinstance(value, list):
            raise ValueError(f"{ctx.at(at)} must be a list (of `{owner}()`'s `*{key}`).")
        _check_choices(annotation, value, at, ctx)
        params[key] = param
    for key, param in named.items():
        if key in found or param.default is not inspect.Parameter.empty:
            continue
        if param.kind is inspect.Parameter.VAR_POSITIONAL:
            if _takes_functions(str(param.annotation)):
                raise ValueError(
                    f"{ctx.at(path)} can't be followed: `{owner}()` needs functions (for its "
                    f"`*{key}`), which a {ctx.noun} can't hold."
                )
            continue
        if _takes_functions(str(param.annotation)):
            raise ValueError(
                f"{ctx.at(path)} can't be followed: `{owner}()` needs a function (for its "
                f"`{key}=`), which a {ctx.noun} can't hold."
            )
        raise ValueError(f"{ctx.at(path)} needs a `{key}` argument for `{owner}()`.")
    return params


def _arguments(
    gt: GT, owner: str, fn: Callable[..., Any], found: dict[str, Any], path: str, ctx: _Context
) -> tuple[list[Any], dict[str, Any]]:
    """The positional and keyword arguments for a call, from the spec's arguments."""
    pos: list[Any] = []
    kwargs: dict[str, Any] = {}
    if not ctx.unsafe:
        _check_safe(owner, found, path, ctx)
    for key, param in _check_args(owner, fn, found, path, ctx).items():
        at = f"{path}.{key}"
        value = _convert(gt, owner, key, str(param.annotation), found[key], at, ctx)
        if param.kind is inspect.Parameter.VAR_POSITIONAL:
            pos.extend(tuple(v) if is_list(v) else v for v in cast(list[Any], value))
        else:
            kwargs[key] = value
    return pos, kwargs


# The calls (and the arguments of calls) that put CSS or HTML in the table as it's written, which a
# spec can only make when it's read with `unsafe=True` (as can `fmt_passthrough(escape=False)`)
_UNSAFE_CALLS = ("opt_css", "style.css")
_UNSAFE_ARGS = {"tab_options": "table_additional_css"}


def _check_safe(owner: str, found: dict[str, Any], path: str, ctx: _Context) -> None:
    """Refuse the calls (and arguments) that put CSS or HTML in the table as it's written."""
    if owner in _UNSAFE_CALLS:
        what, at = f"`{owner}()`", path
    elif _UNSAFE_ARGS.get(owner) in found:
        key = _UNSAFE_ARGS[owner]
        what, at = f"`{owner}({key}=)`", f"{path}.{key}"
    elif owner == "fmt_passthrough" and found.get("escape") is False:
        what, at = "`fmt_passthrough(escape=False)`", f"{path}.escape"
    else:
        return
    puts = "HTML" if owner == "fmt_passthrough" else "CSS"
    raise ValueError(
        f"{ctx.at(at)} can't be followed: {what} puts {puts} in the table as it's written, which "
        f"a {ctx.noun} can only do when it's read with `unsafe=True`."
    )


# Text in HTML that could start a tag (or a comment), or end an attribute's value (a list or an
# object given where a string is taken is written as Python writes it, which puts a string with `'`
# in `"`)
_UNSAFE_TEXT = re.compile(r'<[A-Za-z/!?]|"')
_UNSAFE_NESTED_TEXT = re.compile(r"<[A-Za-z/!?]|[\"']")

# An annotation that takes text, where a string is escaped as it's written (and `md()` can be given)
_TEXT_ANNOTATION = re.compile(r"\b(?:Base)?Text\b")


def _check_plain(value: Any, at: str, ctx: _Context, nested: bool = False) -> None:
    """Refuse the strings (in a value, or in its lists and objects) that could put HTML in the
    table, as a string given to an argument that isn't for text is written as it is."""
    if isinstance(value, str):
        if (_UNSAFE_NESTED_TEXT if nested else _UNSAFE_TEXT).search(value):
            marks = "quotation marks" if nested else 'a `"`'
            raise ValueError(
                f"{ctx.at(at)} can't have {marks} or a `<` that starts a tag, since it's written "
                f"in the table as it is (a {ctx.noun} can only have them here when it's read with "
                "`unsafe=True`)."
            )
    elif is_list(value):
        for i, item in enumerate(value):
            _check_plain(item, f"{at}[{i}]", ctx, nested=True)
    elif is_dict(value):
        if not _is_tag(value):
            for k, item in value.items():
                _check_plain(k, at, ctx, nested=True)
                _check_plain(item, f"{at}.{k}", ctx, nested=True)
        else:
            # (Markdown given where text isn't taken is written as Python writes it, too)
            tag, arg = next(iter(value.items()))
            if tag in ("md", "google_font"):
                _check_plain(arg, f"{at}.{tag}", ctx, nested=True)


def _kind(owner: str, key: str, annotation: str) -> _ParamKind:
    """What a parameter takes, as far as a spec is concerned."""
    if re.search(r"\bLoc\b|type\[Loc", annotation):
        return "names or locations" if "type[" in annotation else "locations"
    if "CellStyle" in annotation and key == "style":
        return "styles"
    if "RowLiteral" in annotation:
        return "value"
    if "RowSelectExpr" in annotation:
        return "rows"
    if "SelectExpr" in annotation:
        return "columns"
    if "dict[" in annotation:
        return "mapping"
    return "value"


def _is_none(value: Any, annotation: str, item: bool = False) -> bool:
    """Whether a value is `None` where a parameter (or an item of its list) takes `None`."""
    branches = _branches(annotation)
    if item:
        branches = [b for part in branches if part[:5] == "list[" for b in _branches(part[5:-1])]
    return value is None and "None" in branches


def _convert(
    gt: GT, owner: str, key: str, annotation: str, value: Any, at: str, ctx: _Context
) -> Any:
    if _is_none(value, annotation):
        return None
    kind = _kind(owner, key, annotation)
    if kind in ("locations", "names or locations"):
        kinds = kind == "names or locations"
        if is_list(value):
            return [
                None
                if _is_none(v, annotation, item=True)
                else _place(gt, v, f"{at}[{k}]", ctx, kinds)
                for k, v in enumerate(value)
            ]
        return _place(gt, value, at, ctx, kinds)
    if kind == "styles":
        if is_list(value):
            return [_named(gt, "style", v, f"{at}[{k}]", ctx) for k, v in enumerate(value)]
        return _named(gt, "style", value, at, ctx)
    if kind == "rows":
        return _rows(gt, owner, value, at, ctx)
    if kind == "columns":
        return _columns(value, at, ctx)
    if not ctx.unsafe and not _TEXT_ANNOTATION.search(annotation):
        _check_plain(value, at, ctx)
    if kind == "mapping" and is_dict(value) and not _is_tag(value):
        return {_stub_ref(k): _value(v, f"{at}.{k}", ctx) for k, v in value.items()}
    return _value(value, at, ctx)


def _value(value: Any, at: str, ctx: _Context) -> Any:
    if is_dict(value):
        if _is_tag(value):
            tag, arg = next(iter(value.items()))
            return _tag(tag, arg, at, ctx)
        return {k: _value(v, f"{at}.{k}", ctx) for k, v in value.items()}
    if is_list(value):
        return [_value(v, f"{at}[{k}]", ctx) for k, v in enumerate(value)]
    return value


def _is_tag(value: dict[str, Any]) -> bool:
    """Whether a value is `{"md": ...}` or one of the other tags."""
    return len(value) == 1 and next(iter(value)) in _TAGS


def _tag(tag: str, arg: Any, at: str, ctx: _Context) -> Any:
    """The value of `{"md": ...}` and the other tags."""
    if tag in ("md", "html", "google_font"):
        if not isinstance(arg, str):
            raise ValueError(f'{ctx.at(at)} must be `{{"{tag}": text}}`, with text as a string.')
        if tag == "md":
            # (Markdown from a spec that isn't trusted can't have HTML, or links to scripts)
            return md(arg) if ctx.unsafe else SandboxedMd(arg)
        if tag == "google_font":
            return google_font(arg)
        if not ctx.unsafe:
            raise ValueError(
                f'{ctx.at(at)} is HTML (`{{"html": ...}}`), which is only read with `unsafe=True`.'
            )
        return html(arg)
    if tag in ("px", "pct"):
        if isinstance(arg, bool) or not isinstance(arg, (int, float)):
            raise ValueError(f'{ctx.at(at)} must be `{{"{tag}": number}}`.')
        return px(arg) if tag == "px" else pct(arg)
    args: Any = {"column": arg} if isinstance(arg, str) else arg
    if (
        not is_dict(args)
        or not isinstance(args.get("column"), str)
        or set(args) - {"column", "na_value"}
    ):
        raise ValueError(
            f'{ctx.at(at)} must be `{{"from_column": column}}`, or `{{"from_column": {{"column": '
            'column, "na_value": value}}`.'
        )
    return FromColumn(column=args["column"], na_value=args.get("na_value"))


def _stub_ref(value: Any) -> Any:
    """`stub` for `"stub()"`, and `stub(n)` for `"stub(n)"`."""
    found = re.fullmatch(r"stub\((\d*)\)", value) if isinstance(value, str) else None
    if found is None:
        return value
    return stub(int(found[1])) if found[1] else stub


# Locations and styles ----


def _place(gt: GT, value: Any, at: str, ctx: _Context, kinds: bool) -> Any:
    if kinds:
        return _place_kind(value, at, ctx)[1]
    return _named(gt, "loc", value, at, ctx)


def _place_kind(value: Any, at: str, ctx: _Context) -> tuple[str, Any]:
    """A kind of location (as `loc.stub`, not `loc.stub()`), for `opt_all_caps()`."""
    name, make, found = _named_parts("loc", value, at, ctx)
    if found:
        raise ValueError(
            f'{ctx.at(at)} must be a kind of location, given by its name alone (like `"stub"`).'
        )
    return name, make


def _named_parts(
    module: _Module, value: Any, at: str, ctx: _Context
) -> tuple[str, Callable[..., Any], dict[str, Any]]:
    """A location's (or a style's) name, its class and its arguments."""
    what = "location" if module == "loc" else "style"
    names = list((loc if module == "loc" else style).__all__)
    if isinstance(value, str):
        value = {value: dict[str, Any]()}
    if not is_dict(value) or len(value) != 1:
        example = (
            '{"body": {"columns": ["x"]}}' if what == "location" else '{"fill": {"color": "gray"}}'
        )
        raise ValueError(
            f"{ctx.at(at)} must be a {what} given as `{{name: arguments}}`, like `{example}`."
        )
    name, found = next(iter(value.items()))
    if name not in names:
        raise _unknown(what, name, names, at, ctx)
    if not is_dict(found):
        raise ValueError(f"{ctx.at(f'{at}.{name}')} must be an object of arguments.")
    make = getattr(loc if module == "loc" else style, name)
    return name, make, found


def _named(gt: GT, module: _Module, value: Any, at: str, ctx: _Context) -> Any:
    name, make, found = _named_parts(module, value, at, ctx)
    owner = f"{module}.{name}"
    pos, kwargs = _arguments(gt, owner, make, found, f"{at}.{name}", ctx)
    try:
        return make(*pos, **kwargs)
    except Exception as e:
        raise ValueError(f"{ctx.at(f'{at}.{name}')} (`{owner}()`) failed: {e}") from e


# Columns and rows ----


@dataclasses.dataclass(frozen=True)
class _Selector:
    """A spec's `{"starts_with": ...}` (or the like), as a test of a column's name."""

    kind: _SelectorKind
    texts: tuple[str, ...]

    def __call__(self, name: str) -> bool:
        if self.kind == "matches":
            return re.search(self.texts[0], name) is not None
        if self.kind == "starts_with":
            return name.startswith(self.texts)
        if self.kind == "ends_with":
            return name.endswith(self.texts)
        return any(text in name for text in self.texts)


def _selector(value: dict[str, Any], at: str, ctx: _Context) -> _Selector:
    key = next(iter(value)) if len(value) == 1 else None
    if key not in _SELECTORS:
        raise ValueError(
            f"{ctx.at(at)} must be column names, or columns chosen by their names, with "
            '`{"starts_with": text}`, `{"ends_with": text}`, `{"contains": text}` or '
            '`{"matches": regex}`.'
        )
    arg = value[key]
    texts: Any = [arg] if isinstance(arg, str) else arg
    if key == "matches":
        if not isinstance(arg, str):
            raise ValueError(f"{ctx.at(f'{at}.{key}')} must be a regular expression, as text.")
        try:
            re.compile(arg)
        except re.error as e:
            raise ValueError(f"{ctx.at(f'{at}.{key}')} isn't a regular expression: {e}.") from e
    elif not is_list(texts) or not texts or not all(isinstance(t, str) for t in texts):
        raise ValueError(f"{ctx.at(f'{at}.{key}')} must be text, or a list of texts.")
    return _Selector(key, tuple(cast(list[str], texts)))


def _columns(value: Any, at: str, ctx: _Context) -> Any:
    if is_dict(value):
        return _selector(value, at, ctx)
    if is_list(value):
        return [_stub_ref(v) for v in value]
    return _stub_ref(value)


def _rule(
    value: dict[str, Any], owner: str, at: str, ctx: _Context
) -> tuple[_RuleKind, list[_Condition]]:
    """A spec's `{"where": ...}` (or `top_n`, or `bottom_n`) rule for rows, as its kind and its
    conditions (with `top_n` and `bottom_n` having one)."""
    key = next(iter(value)) if len(value) == 1 else None
    if key not in _RULES:
        raise ValueError(
            f"{ctx.at(at)} must be row positions (from 0), or rows chosen by their values, with "
            '`{"where": [column, operator, value]}`, `{"top_n": [column, n]}` or '
            '`{"bottom_n": [column, n]}`.'
        )
    if owner in ("loc.row_groups", "loc.row_group"):
        raise ValueError(
            f"{ctx.at(at)} chooses rows by their values, but `{owner}(rows=)` takes row groups "
            "(their labels or their positions)."
        )
    arg: Any = value[key]
    at = f"{at}.{key}"
    if key != "where":
        parts = arg if is_list(arg) else []
        n: Any = parts[1] if len(parts) == 2 else None
        if not isinstance(parts[0] if n is not None else None, str) or not _is_count(n):
            raise ValueError(
                f"{ctx.at(at)} must be `[column, n]`, with n a number of rows (like "
                '`["sales", 3]`).'
            )
        return key, [_Condition(parts[0], key, n, at)]
    items = arg if is_list(arg) else []
    many = bool(items) and all(isinstance(item, list) for item in items)
    conditions = items if many else [arg]
    found: list[_Condition] = []
    for k, condition in enumerate(conditions):
        where = f"{at}[{k}]" if many else at
        parts = condition if is_list(condition) else []
        if len(parts) != 3 or not isinstance(parts[0], str) or not isinstance(parts[1], str):
            raise ValueError(
                f"{ctx.at(where)} must be a condition, `[column, operator, value]` (like "
                '`["sales", ">", 1000]`), or a list of them.'
            )
        column, op, target = parts
        if op not in _OPERATORS:
            raise _unknown("operator", op, _OPERATORS, f"{where}[1]", ctx)
        if op in ("in", "not in") and not is_list(target):
            raise ValueError(f"{ctx.at(f'{where}[2]')} must be a list of values, for `{op}`.")
        found.append(_Condition(column, op, target, where))
    return key, found


def _is_count(n: Any) -> bool:
    return isinstance(n, int) and not isinstance(n, bool) and n >= 0


def _rows(gt: GT, owner: str, value: Any, at: str, ctx: _Context) -> Any:
    if not is_dict(value):
        return _value(value, at, ctx)
    key, conditions = _rule(value, owner, at, ctx)
    data = gt._tbl_data
    names = get_column_names(data)
    chosen: set[int] | None = None
    for column, op, target, where in conditions:
        if column not in names:
            raise _unknown("column", column, names, f"{where}[0]", ctx)
        values = _get_column_values(data, column)
        kind = _get_column_kind(data, column)
        if key == "where":
            rows = _where(data, values, kind, column, op, target, where, ctx)
        else:
            present = [(x, i) for i, x in enumerate(values) if not is_na(data, x)]
            try:
                # (A stable sort, so that of equal values, the first rows are chosen)
                ordered = sorted(present, key=lambda pair: pair[0], reverse=key == "top_n")
            except TypeError:
                raise ValueError(
                    f"{ctx.at(where)} chooses rows by the `{column}` column, whose values can't "
                    "be ordered."
                ) from None
            rows = {i for _, i in ordered[:target]}
        chosen = rows if chosen is None else chosen & rows
    return sorted(chosen or ())


def _where(
    data: Any,
    values: list[Any],
    kind: str,
    column: str,
    op: str,
    target: Any,
    at: str,
    ctx: _Context,
) -> set[int]:
    if op in ("in", "not in"):
        items = cast(list[Any], target)
        targets = [_comparable(t, kind, column, f"{at}[2][{k}]", ctx) for k, t in enumerate(items)]
    else:
        targets = [_comparable(target, kind, column, f"{at}[2]", ctx)]
    # (For a decimal, the numbers as they're written, since `Decimal("19.99") == 19.99` is `False`)
    decimals = [decimal.Decimal(str(t)) if isinstance(t, float) else t for t in targets]
    found: set[int] = set()
    for i, x in enumerate(values):
        if is_na(data, x):
            continue
        wanted = decimals if isinstance(x, decimal.Decimal) else targets
        if op in ("in", "not in"):
            hit = any(_same(x, t) for t in wanted) == (op == "in")
        else:
            try:
                hit = bool(_COMPARE[op](x, wanted[0]))
            except TypeError:
                raise ValueError(
                    f"{ctx.at(f'{at}[2]')} ({target!r}) can't be compared with the values of "
                    f"the `{column}` column."
                ) from None
        if hit:
            found.add(i)
    return found


def _same(x: object, target: object) -> bool:
    # (So that `True` isn't the same as `1`)
    return x == target and isinstance(x, bool) == isinstance(target, bool)


def _comparable(target: Any, kind: str, column: str, at: str, ctx: _Context) -> Any:
    """A value of a condition, as one that can be compared with the column's values."""
    expected = {
        "number": "a number",
        "string": "text",
        "category": "text",
        "boolean": "`true` or `false`",
        "date": 'a date (like `"2024-05-01"`)',
        "datetime": 'a date and time (like `"2024-05-01T09:30:00"`)',
    }.get(kind)
    found = target
    if kind in ("date", "datetime") and isinstance(target, str):
        try:
            found = (
                datetime.date.fromisoformat(target)
                if kind == "date"
                else datetime.datetime.fromisoformat(target)
            )
        except ValueError:
            found = None
    fits = {
        "number": isinstance(found, (int, float)) and not isinstance(found, bool),
        "string": isinstance(found, str),
        "category": isinstance(found, str),
        "boolean": isinstance(found, bool),
        "date": isinstance(found, datetime.date) and not isinstance(found, datetime.datetime),
        "datetime": isinstance(found, datetime.datetime),
    }.get(kind, True)
    if expected is not None and not fits:
        raise ValueError(
            f"{ctx.at(at)} must be {expected}, as the values of the `{column}` column are, not "
            f"{target!r}."
        )
    return found


# Checking the values of arguments ----


def _branches(annotation: str) -> list[str]:
    """The parts of a union, in a type annotation written as a string."""
    parts: list[str] = []
    depth = 0
    start = 0
    for i, char in enumerate(annotation):
        if char == "[":
            depth += 1
        elif char == "]":
            depth -= 1
        elif char == "|" and depth == 0:
            parts.append(annotation[start:i].strip())
            start = i + 1
    parts.append(annotation[start:].strip())
    return parts


def _takes_functions(annotation: str) -> bool:
    """Whether a parameter takes only functions (or Polars or Narwhals expressions)."""
    branches = [branch for branch in _branches(annotation) if branch != "None"]
    return bool(branches) and all(
        any(name in branch for name in ("Callable", "PlExpr", "NwExpr"))
        or branch in ("FormatFn", "FormatFns", "SummaryFormatFn")
        for branch in branches
    )


def _function(annotation: str) -> str:
    branches = [branch for branch in _branches(annotation) if branch != "None"]
    expressions = all(branch in ("PlExpr", "NwExpr") for branch in branches)
    return "a Polars or Narwhals expression" if expressions else "a function"


# (The parts of annotations whose values can't be strings)
_NOT_TEXT = (
    "None",
    "int",
    "float",
    "bool",
    "ColumnExpr",
    "GoogleFont",
    "Theme",
    "PlExpr",
    "NwExpr",
)


@functools.cache
def _choices(annotation: str) -> tuple[str, ...] | None:
    """The strings that a parameter can be given (`None` if it can be given any)."""
    from . import types

    choices: list[str] = []
    for branch in _branches(annotation):
        inner = branch[5:-1] if branch.startswith("list[") else branch
        if inner.startswith("Literal["):
            items = ast.literal_eval(f"[{inner[8:-1]}]")
        elif typing.get_origin(getattr(types, inner, None)) is typing.Literal:
            items = typing.get_args(getattr(types, inner))
        elif inner in _NOT_TEXT or inner.startswith(("type[", "dict[", "tuple[", "Callable")):
            continue
        else:
            return None
        choices.extend(item for item in items if isinstance(item, str))
    return tuple(choices) or None


def _check_choices(annotation: str, value: Any, at: str, ctx: _Context) -> None:
    choices = _choices(annotation)
    if choices is None:
        return
    items = value if is_list(value) else [value]
    for k, item in enumerate(items):
        if isinstance(item, str) and item not in choices:
            raise _unknown("value", item, choices, f"{at}[{k}]" if items is value else at, ctx)


def _unknown(
    what: str, name: Any, options: Any, path: str, ctx: _Context, others: str = ""
) -> ValueError:
    choices = [str(choice) for choice in options]
    close = difflib.get_close_matches(str(name), choices, n=1)
    hint = f" Did you mean {close[0]!r}?" if close else ""
    if len(choices) > 20:
        listed = f" It can be {others}." if others else ""
    else:
        listed = f" It can be one of {', '.join(map(repr, choices)) if choices else 'none'}."
    return ValueError(f"{ctx.at(path)} has an unknown {what}: {name!r}.{hint}{listed}")


# Writing a spec ----


def to_spec(self: GT, data: bool = False) -> dict[str, Any]:
    """
    Write the table as a spec.

    Every GT table keeps a record of how it was made: the arguments it was given in `GT()` and the
    methods called on it since. The `to_spec()` method writes that record as a spec, the JSON
    description of a table that [`GT.from_spec()`](`great_tables.GT.from_spec`) reads. A spec can
    be kept (as text, with `json.dumps()`), given to a model as the table to change, or written
    as Python code with [`spec_to_python()`](`great_tables.spec_to_python`).

    A spec can't hold functions, so a table made with one (like the `fns=` of `fmt()`) can't be
    written as a spec, and neither can one made with Narwhals or Polars expressions or selectors
    (like `rows=pl.col("x") > 0`). For these, `to_spec()` raises an error that names the call.
    Methods called by other code (like those of an add-on, or of a function given to `pipe()`) are
    in the spec as well.

    Parameters
    ----------
    data
        Whether to put the table's data in the spec. By default, this is `False`, so that the spec
        says how the table is made from its data (and `GT.from_spec(spec, data=df)` makes it
        again). With `True`, the data are written as `{"columns": ...}`, with dates and times in
        ISO 8601 form, or as `{"typed_columns": ...}` if there are decimals to keep, each one
        written as `{"$decimal": "2.675"}` (a table made by `GT.from_spec()` has its data written
        as the spec gave them).

    Returns
    -------
    dict[str, Any]
        The spec, which `json.dumps()` writes as JSON.

    Examples
    --------
    Here's a table, written as a spec.

    ```{python}
    import json
    from great_tables import GT, exibble

    gt_tbl = (
        GT(exibble[["num", "char", "currency"]].head(3), rowname_col="char")
        .tab_header(title="Three Rows of exibble")
        .fmt_currency(columns="currency")
    )

    print(json.dumps(gt_tbl.to_spec(), indent=2))
    ```

    With `data=True`, the spec has the data too, so it makes the same table on its own.

    ```{python}
    GT.from_spec(gt_tbl.to_spec(data=True))
    ```
    """
    from .gti import GTI

    if isinstance(self, GTI):
        raise ValueError(
            "`to_spec()` writes GT tables, and a GTI table's interactive settings can't be in a "
            "spec yet."
        )
    recipe = self._recipe
    if recipe is None:
        raise ValueError("The table has no record of how it was made, so it has no spec.")
    spec: dict[str, Any] = {"spec": SPEC}
    if data:
        if recipe.data is not None:
            spec["data"] = copy.deepcopy(recipe.data)
        else:
            columns = _frame(self._tbl_data)
            # (`_frame()` writes an object only for a decimal)
            typed = any(isinstance(x, dict) for values in columns.values() for x in values)
            spec["data"] = {"typed_columns" if typed else "columns": columns}
    if recipe.gt_args:
        spec["gt"] = {key: _json(v, f"The `{key}` of `GT()`") for key, v in recipe.gt_args.items()}
    calls: list[list[Any]] = []
    for i, call in enumerate(recipe.calls):
        if call.spec is not None:
            calls.append([call.name, copy.deepcopy(call.spec)])
            continue
        args = {
            key: _json(value, f"The `{key}` of `{call.name}()` (call {i})")
            for key, value in call.args.items()
        }
        calls.append([call.name, args])
    spec["calls"] = calls
    return spec


def _json(value: Any, at: str) -> Any:
    """An argument's value, as a spec has it."""
    # (NumPy first, since its float64 is a `float` too, though not one that Python code can have)
    if type(value).__module__ == "numpy" and hasattr(value, "tolist"):
        return _json(value.tolist(), at)
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    if isinstance(value, Md):
        return {"md": value.text}
    if isinstance(value, Html):
        return {"html": value.text}
    if type(value) is Text:
        return value.text
    if isinstance(value, GoogleFont):
        return {"google_font": value.font}
    if isinstance(value, FromColumn):
        if value.fn is not None:
            raise ValueError(f"{at} has a `fn=` function, which a spec can't hold.")
        if value.na_value is None:
            return {"from_column": value.column}
        return {"from_column": {"column": value.column, "na_value": _json(value.na_value, at)}}
    if isinstance(value, _StubSentinel):
        return repr(value) if value._level is not None else "stub()"
    if isinstance(value, _Selector):
        return {value.kind: value.texts[0] if len(value.texts) == 1 else list(value.texts)}
    named = _names().get(value if isinstance(value, type) else type(value))
    if named is not None and isinstance(value, type):
        return named.split(".")[1]
    if named is not None:
        args: dict[str, Any] = {}
        for field in dataclasses.fields(value):
            found = getattr(value, field.name)
            # (types first, since comparing an expression makes another expression, not a bool)
            if type(found) is not type(field.default) or found != field.default:
                args[field.name] = _json(found, at)
        return {named.split(".")[1]: args}
    if isinstance(value, (list, tuple)):
        return [_json(v, at) for v in cast(list[Any], value)]
    if is_dict(value):
        keys = [_json(k, at) for k in value]
        if not all(isinstance(k, str) for k in keys):
            raise ValueError(f"{at} has keys that aren't strings, which a spec can't hold.")
        return {k: _json(v, at) for k, v in zip(keys, value.values())}
    if isinstance(value, (datetime.date, datetime.time)):
        return value.isoformat()
    raise ValueError(f"{at} is {_described(value)}, which a spec can't hold.")


@functools.cache
def _names() -> dict[type, str]:
    """The `loc` and `style` classes, with their names (as `loc.body`)."""
    found: dict[type, str] = {}
    for module, members in (("loc", loc), ("style", style)):
        for name in members.__all__:
            if name != "row_group":  # (the same as `row_groups`)
                found.setdefault(getattr(members, name), f"{module}.{name}")
    return found


def _described(value: Any) -> str:
    module = type(value).__module__
    if module.startswith("polars"):
        kind = "selector" if "selector" in type(value).__name__.lower() else "expression"
        return f"a Polars {kind}"
    if isinstance(value, NwExpr):
        return f"a Narwhals {'selector' if type(value).__name__ == 'Selector' else 'expression'}"
    if callable(value):
        return "a function"
    return f"a `{type(value).__name__}`"


def _frame(data: Any) -> dict[str, list[Any]]:
    """The table's data, as columns of JSON values."""
    columns: dict[str, list[Any]] = {}
    for column in get_column_names(data):
        values: list[Any] = []
        for x in _get_column_values(data, column):
            if is_na(data, x):
                values.append(None)
            elif type(x).__module__ == "numpy" and hasattr(x, "item"):
                values.append(x.item())
            elif isinstance(x, (bool, int, float, str, decimal.Decimal)):
                values.append(x)
            elif isinstance(x, (datetime.date, datetime.time)):
                values.append(x.isoformat())
            else:
                raise ValueError(
                    f"The data's `{column}` column has values that a spec can't hold, like {x!r}."
                )
        columns[column] = _write_decimals(values)
    return columns


# Writing a spec as Python ----


def spec_to_python(spec: dict[str, Any] | str) -> str:
    """
    Write a spec as the Python code that makes its table.

    A spec (as one that [`to_spec()`](`great_tables.GT.to_spec`) writes, or one that a model
    writes) says how a table is made, and the `spec_to_python()` function writes the same table
    as Python code, with the GT methods of the spec's calls chained one after the other. The code
    is for Polars: the spec's data are a `pl.DataFrame()`, and rows chosen by their values (with
    `{"where": ...}`) are a Polars expression. A spec without data gets the code for its table,
    for a `data` that has to be filled in.

    If a `{"where": ...}` rule uses a column of decimals in the spec's data, its rows are written
    as fixed row indices (like `rows=[1]`) instead. They are worked out from the data in the spec,
    so they have to be worked out again if the data in the code are changed.

    The spec is checked as [`GT.from_spec()`](`great_tables.GT.from_spec`) checks it, and one that
    can't be followed raises the same errors. (The columns of rows chosen by their values are
    checked only for a spec with its data in it, or with a dataset. For one whose data are read
    from a file, or are left out, a date compared with a column's values is written as text, which
    Polars compares only with a column of text.)

    Parameters
    ----------
    spec
        The spec, as a dictionary or as JSON text.

    Returns
    -------
    str
        The Python code.

    Examples
    --------
    ```{python}
    from great_tables import spec_to_python

    spec = {
        "spec": "great_tables/1",
        "data": {"columns": {"region": ["North", "South"], "sales": [18450.5, 12980.0]}},
        "gt": {"rowname_col": "region"},
        "calls": [
            ["tab_header", {"title": {"md": "**Sales**"}}],
            ["fmt_currency", {"columns": "sales", "rows": {"where": ["sales", ">", 15000]}}],
        ],
    }

    print(spec_to_python(spec))
    ```
    """
    from .gt import GT

    ctx = _Context("spec", "The spec", unsafe=True)
    if isinstance(spec, str):
        try:
            spec = json.loads(spec)
        except json.JSONDecodeError as e:
            raise ValueError(f"The spec isn't valid JSON: {e}.") from e
    found = read_body(spec, _KEYS, ctx)
    gt_args = check_gt_args(GT, found.get("gt", {}), ctx)
    code = _Python(ctx)
    data = code.data(found.get("data"))
    args = ["data", *(f"{k}={code.value(v, f'gt.{k}')}" for k, v in gt_args.items())]
    head = code.line("GT", args, 4)
    chained = [code.call(call, f"calls[{i}]") for i, call in enumerate(found.get("calls", []))]
    if chained:
        table = "gt_tbl = (\n    " + head + "".join(f"\n    {call}" for call in chained) + "\n)"
    else:
        table = f"gt_tbl = {head}"
    imports: list[str] = []
    if code.dates:
        imports.append("import datetime")
    if code.decimals:
        imports.append("from decimal import Decimal")
    if imports:
        imports.append("")
    if code.polars:
        imports.append("import polars as pl")
    if code.selectors:
        imports.append("import polars.selectors as cs")
    imports.append(f"from great_tables import {', '.join(sorted(code.names, key=str.lower))}")
    if code.datasets:
        imports.append("from great_tables.data import load_dataset")
    return "\n".join(imports) + "\n\n" + data + "\n\n" + table + "\n\ngt_tbl\n"


class _Python:
    """The Python code for the parts of a spec (and what the code needs imported)."""

    def __init__(self, ctx: _Context) -> None:
        self.ctx = ctx
        self.names: set[str] = {"GT"}
        self.polars = False
        self.selectors = False
        self.datasets = False
        self.dates = False
        self.decimals = False
        # (The spec's data, if they're in it or are a dataset, for checking its rows)
        self.frame: Any = None

    def data(self, found: Any) -> str:
        if found is None:
            return "data = ...  # (the spec has no data, so the table's data go here)"
        key, value = _data_parts(found, self.ctx)
        if key != "path":
            self.frame = _read_data(found, False, self.ctx)
        if key == "dataset":
            self.datasets = True
            return f'data = load_dataset({_text(value)}, tbl_type="polars")'
        self.polars = True
        if key == "path":
            suffix = Path(value).suffix.lower()
            read = {".csv": "read_csv", ".tsv": "read_csv", ".parquet": "read_parquet"}.get(
                suffix, "read_json" if suffix == ".json" else "read_ndjson"
            )
            tab = ', separator="\\t"' if suffix == ".tsv" else ""
            return f"data = pl.{read}({_text(value)}{tab})"
        self.decimals = any(
            isinstance(x, decimal.Decimal) for values in value.values() for x in values
        )
        lines = "".join(
            f"        {_text(name)}: {_literal(values)},\n" for name, values in value.items()
        )
        return "data = pl.DataFrame(\n    {\n" + lines + "    }\n)"

    def line(self, name: str, args: list[str], indent: int) -> str:
        """A call, on one line, or with an argument on each line if it's too long for one."""
        one = f"{name}({', '.join(args)})"
        if not args or indent + 1 + len(one) <= 99:
            return one
        inner = " " * (indent + 4)
        return f"{name}(\n" + "".join(f"{inner}{arg},\n" for arg in args) + " " * indent + ")"

    def call(self, call: Any, path: str) -> str:
        name, found = _call_parts(call, path, self.ctx)
        return "." + self.line(name, self.arguments(name, _METHODS[name], found, f"{path}[1]"), 4)

    def arguments(
        self, owner: str, fn: Callable[..., Any], found: dict[str, Any], path: str
    ) -> list[str]:
        pos: list[str] = []
        named: list[str] = []
        others: list[str] = []
        for key, param in _check_args(owner, fn, found, path, self.ctx).items():
            at = f"{path}.{key}"
            if param.kind is inspect.Parameter.VAR_POSITIONAL:
                items = cast(list[Any], found[key])
                pos.extend(self.item(v, f"{at}[{k}]") for k, v in enumerate(items))
                continue
            code = self.convert(owner, key, str(param.annotation), found[key], at)
            if key.isidentifier() and not keyword.iskeyword(key):
                named.append(f"{key}={code}")
            else:
                others.append(f"{_text(key)}: {code}")
        if others:
            named.append("**{" + ", ".join(others) + "}")
        return pos + named

    def item(self, value: Any, at: str) -> str:
        """A value of `*args`, with a list as a tuple."""
        if not is_list(value):
            return self.value(value, at)
        items = [self.value(v, f"{at}[{k}]") for k, v in enumerate(value)]
        return "(" + ", ".join(items) + ("," if len(items) == 1 else "") + ")"

    def convert(self, owner: str, key: str, annotation: str, value: Any, at: str) -> str:
        if _is_none(value, annotation):
            return "None"
        kind = _kind(owner, key, annotation)
        if kind in ("locations", "names or locations", "styles"):
            module: _Module = "style" if kind == "styles" else "loc"
            kinds = kind == "names or locations"
            if is_list(value):
                return _list(
                    "None"
                    if _is_none(v, annotation, item=True)
                    else self.named(module, v, f"{at}[{k}]", kinds)
                    for k, v in enumerate(value)
                )
            return self.named(module, value, at, kinds)
        if kind == "rows" and is_dict(value):
            return self.rows(owner, value, at)
        if kind == "columns":
            if is_dict(value):
                selector = _selector(value, at, self.ctx)
                self.selectors = True
                return f"cs.{selector.kind}({', '.join(map(_text, selector.texts))})"
            if is_list(value):
                return _list(self.column(v, f"{at}[{k}]") for k, v in enumerate(value))
            return self.column(value, at)
        if kind == "mapping" and is_dict(value) and not _is_tag(value):
            items = (
                f"{self.column(k, at)}: {self.value(v, f'{at}.{k}')}" for k, v in value.items()
            )
            return "{" + ", ".join(items) + "}"
        return self.value(value, at)

    def column(self, value: Any, at: str) -> str:
        ref = _stub_ref(value)
        if isinstance(ref, _StubSentinel):
            self.names.add("stub")
            return repr(ref)
        return self.value(value, at)

    def named(self, module: _Module, value: Any, at: str, kinds: bool = False) -> str:
        if kinds:
            self.names.add(module)
            return f"{module}.{_place_kind(value, at, self.ctx)[0]}"
        name, make, found = _named_parts(module, value, at, self.ctx)
        args = self.arguments(f"{module}.{name}", make, found, f"{at}.{name}")
        self.names.add(module)
        return f"{module}.{name}({', '.join(args)})"

    def rows(self, owner: str, value: dict[str, Any], at: str) -> str:
        key, conditions = _rule(value, owner, at, self.ctx)
        self.polars = True
        kinds: dict[str, str] = {}
        if self.frame is not None:
            names = get_column_names(self.frame)
            for column, _, _, where in conditions:
                if column not in names:
                    raise _unknown("column", column, names, f"{where}[0]", self.ctx)
                kinds[column] = _get_column_kind(self.frame, column)
        if key != "where":
            column, _, n, _ = conditions[0]
            descending = ", descending=True" if key == "top_n" else ""
            return f'pl.col({_text(column)}).rank("ordinal"{descending}) <= {n}'
        if self.decimals and any(
            any(isinstance(x, decimal.Decimal) for x in _get_column_values(self.frame, column))
            for column in kinds
        ):
            # Older Polars cannot compare Decimal literals. Resolve against the embedded data.
            from .gt import GT

            return _literal(_rows(GT(self.frame), owner, value, at, self.ctx))
        parts: list[str] = []
        for column, op, target, where in conditions:
            col = f"pl.col({_text(column)})"
            kind = kinds.get(column)
            if op in ("in", "not in"):
                items = list(enumerate(_alike(cast(list[Any], target))))
                if kind == "number":
                    # (`is_in()` takes only floats for a column of floats, and only whole numbers
                    # for a column of them, which no fraction can match)
                    values = _get_column_values(self.frame, column)
                    if any(isinstance(x, float) for x in values):
                        items = [(k, float(t) if type(t) is int else t) for k, t in items]
                    elif any(type(t) is float for _, t in items):
                        items = [
                            (k, int(t) if type(t) is float else t)
                            for k, t in items
                            if type(t) is not float or t.is_integer()
                        ]
                found = _list(self.target(t, kind, column, f"{where}[2][{k}]") for k, t in items)
                parts.append(f"{'~' if op == 'not in' else ''}{col}.is_in({found})")
            else:
                parts.append(f"{col} {op} {self.target(target, kind, column, f'{where}[2]')}")
        if len(parts) == 1:
            return parts[0]
        return " & ".join(f"({part})" for part in parts)

    def target(self, value: Any, kind: str | None, column: str, at: str) -> str:
        """A value of a condition (with a date as a `datetime` value, in a column of dates)."""
        if kind is None:
            return self.value(value, at)
        found = _comparable(value, kind, column, at, self.ctx)
        if isinstance(found, datetime.date):
            self.dates = True
            return repr(found)
        return self.value(value, at)

    def value(self, value: Any, at: str) -> str:
        if is_dict(value):
            if _is_tag(value):
                tag, arg = next(iter(value.items()))
                made = _tag(tag, arg, at, self.ctx)
                self.names.add(tag)
                if isinstance(made, FromColumn):
                    na_value = ""
                    if made.na_value is not None:
                        na_value = f", na_value={self.value(made.na_value, at)}"
                    return f"from_column({_text(made.column)}{na_value})"
                return f"{tag}({_literal(arg)})"
            items = (f"{_text(k)}: {self.value(v, f'{at}.{k}')}" for k, v in value.items())
            return "{" + ", ".join(items) + "}"
        if is_list(value):
            return _list(self.value(v, f"{at}[{k}]") for k, v in enumerate(value))
        return _literal(value)


def _text(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def _list(items: Iterable[str]) -> str:
    return "[" + ", ".join(items) + "]"


def _literal(value: Any) -> str:
    """A JSON value, as Python."""
    if isinstance(value, str):
        return _text(value)
    if isinstance(value, decimal.Decimal):
        return f'Decimal("{value}")'
    if isinstance(value, float) and not math.isfinite(value):
        return f'float("{value}")'
    if is_list(value):
        return _list(_literal(v) for v in value)
    if is_dict(value):
        return "{" + ", ".join(f"{_text(k)}: {_literal(v)}" for k, v in value.items()) + "}"
    return repr(value)
