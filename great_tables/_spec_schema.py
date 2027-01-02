"""The JSON Schema of a spec, made from the signatures and docstrings of the GT methods.

The schema is made when it's asked for, from the same signatures that `GT.from_spec()` checks a
spec's calls against (and with the same readings of their annotations), so it can't drift from what
`from_spec()` reads.
"""

from __future__ import annotations

import ast
import difflib
import functools
import inspect
import json
import re
import typing
from collections.abc import Callable
from typing import Any, cast

from . import loc, style
from ._spec import (
    _FILES,
    _METHODS,
    _OPERATORS,
    _UNSAFE_ARGS,
    _UNSAFE_CALLS,
    SPEC,
    _branches,
    _params,
    _takes_functions,
)

# (The parts of annotations that a spec can't give, since they're objects made in Python)
_SKIPPED = ("PlExpr", "NwExpr", "PlSelectExpr", "Theme", "FormatFn", "FormatFns", "FromValues")

# (Dates and times, which a spec gives as text)
_TEMPORAL = ("date", "datetime", "time", "timedelta")

# (The parts of annotations that are one of the schema's definitions)
_REFS = {
    "Text": "text",
    "BaseText": "text",
    "Loc": "location",
    "CellStyle": "style",
    "SelectExpr": "columns",
    "RowSelectExpr": "rows",
    "RowLiteralSelectExpr": "row_values",
    "ColumnExpr": "from_column",
    "FromColumn": "from_column",
    "GoogleFont": "google_font",
    # (A string can also be a length, as `{"px": 2}` or `{"pct": 50}`)
    "str": "string",
}

_TYPES = {
    "Path": "string",
    "int": "integer",
    "float": "number",
    "ScaleBy": "number",
    "bool": "boolean",
    "None": "null",
}


def spec_schema(
    methods: list[str] | None = None, *, descriptions: bool = True, unsafe: bool = False
) -> dict[str, Any]:
    """
    The JSON Schema of a spec.

    A spec describes a table in JSON (see [`GT.from_spec()`](`great_tables.GT.from_spec`)), and
    `spec_schema()` gives the [JSON Schema](https://json-schema.org) that a spec follows: its keys,
    the GT methods it can call, and each method's arguments, with the values they can have. The
    schema is made from the signatures and docstrings of the GT methods, so it's always the one
    for the installed version of Great Tables.

    A schema suits a tool that writes specs, such as a model given a tool whose input is a spec,
    or an editor that checks a spec as it's written. A spec that follows the schema can still fail
    in `GT.from_spec()` for reasons a schema can't know, such as naming a column the data doesn't
    have, and then `from_spec()` says why.

    The whole schema is large (most of it for the many arguments of
    [`tab_options()`](`great_tables.GT.tab_options`)), so `methods=` can give a schema for a spec
    that calls only some of the methods, which is far smaller.

    Parameters
    ----------
    methods
        The methods a spec can call, by name (like `["tab_header", "fmt_number"]`). By default, a
        spec can call any of the methods that build a table, except those that need a function (like
        `fmt()`, whose `fns=` takes one).
    descriptions
        Whether to describe each method and argument, with the first sentence of its
        documentation. Without them, the schema is a little over half the size.
    unsafe
        Whether a spec can do what it can only do when it's read with `GT.from_spec(unsafe=True)`:
        have HTML as its text (`{"html": ...}`), and put CSS or HTML in the table as it's written,
        with `opt_css()`, `style.css()`, `tab_options(table_additional_css=)` and
        `fmt_passthrough(escape=False)`. By default it can't, as in `from_spec()`.

    Returns
    -------
    dict[str, Any]
        The schema, as a dictionary (ready for `json.dumps()`), in the 2020-12 draft of JSON
        Schema.

    Examples
    --------
    The schema lists the methods a spec can call, each one as `[method, arguments]`.

    ```{python}
    import json
    from great_tables import spec_schema

    schema = spec_schema()

    print(json.dumps(schema["$defs"]["call.tab_header"], indent=2))
    ```

    A spec can be checked against the schema with a JSON Schema validator, like the `jsonschema`
    package, which says what's wrong with a call that doesn't follow it.

    ```{python}
    import jsonschema

    spec = {
        "spec": "great_tables/1",
        "data": {"dataset": "exibble"},
        "calls": [["fmt_number", {"columns": "num", "decimals": "two"}]],
    }

    for error in jsonschema.Draft202012Validator(schema).iter_errors(spec):
        print(list(error.absolute_path), error.message)
    ```

    A schema for a spec that calls only a few methods is a small part of the whole.

    ```{python}
    small = spec_schema(["tab_header", "fmt_number", "tab_source_note"])

    print(len(json.dumps(small)) / len(json.dumps(schema)))
    ```
    """
    return _Schema(descriptions, unsafe).make(methods)


class _Schema:
    def __init__(self, descriptions: bool, unsafe: bool):
        self.descriptions = descriptions
        self.unsafe = unsafe
        self.defs: dict[str, Any] = {}

    def make(self, methods: list[str] | None) -> dict[str, Any]:
        from .gt import GT

        self.defs.update(_shared(self.unsafe))
        self.defs["location"] = self.named("loc", loc)
        self.defs["style"] = self.named("style", style)
        calls: list[str] = []
        for name in sorted(_METHODS) if methods is None else _checked(methods):
            found = self.call(name, _METHODS[name])
            if found is None and methods is not None:
                raise ValueError(
                    f"`{name}()` can't be in a spec, since it needs a function, which JSON can't "
                    "hold."
                )
            if name in _UNSAFE_CALLS and not self.unsafe:
                if methods is not None:
                    raise ValueError(
                        f"`{name}()` can't be in a spec unless it's read with `unsafe=True` (and "
                        "the schema made with `unsafe=True`), since it puts CSS in the table as "
                        "it's written."
                    )
                continue
            if found is not None:
                self.defs[f"call.{name}"] = found
                calls.append(name)
        # (A call's method says which arguments it has, so a validator says what's wrong with
        # them, rather than that the call is none of the calls)
        call = {
            "type": "array",
            "minItems": 1,
            "prefixItems": [{"enum": calls}],
            "if": {"type": "array", "minItems": 1},
            "then": {
                "allOf": [
                    {
                        "if": {"prefixItems": [{"const": name}]},
                        "then": {"$ref": f"#/$defs/call.{name}"},
                    }
                    for name in calls
                ]
            },
        }
        gt_args = self.arguments("GT", GT.__init__, skip=1)
        if self.descriptions:
            gt_args["description"] = "The arguments for `GT()`, other than the data."
        schema: dict[str, Any] = {
            "$schema": "https://json-schema.org/draft/2020-12/schema",
            "title": "Great Tables spec",
            "description": _ABOUT,
            "type": "object",
            "properties": {
                "spec": {"const": SPEC},
                "data": {"$ref": "#/$defs/data"},
                "gt": gt_args,
                "calls": {"type": "array", "items": {"$ref": "#/$defs/call"}},
            },
            "required": ["spec"],
            "additionalProperties": False,
            "$defs": {"call": call, **dict(sorted(self.defs.items()))},
        }
        # (Only the definitions that the schema uses are kept)
        used = _used(schema)
        schema["$defs"] = {name: found for name, found in schema["$defs"].items() if name in used}
        return schema

    def call(self, name: str, method: Callable[..., Any]) -> dict[str, Any] | None:
        """A method's `[method, arguments]`, or `None` if a spec can't call it."""
        named, _ = _params(method)
        for param in named.values():
            needed = param.default is inspect.Parameter.empty
            if needed and _takes_functions(str(param.annotation)):
                return None
        args = self.arguments(name, method)
        found: dict[str, Any] = {
            "type": "array",
            "prefixItems": [{"const": name}, args],
            "minItems": 2 if args.get("required") else 1,
            "items": False,
        }
        return self.described(found, _summary(method))

    def arguments(self, owner: str, fn: Callable[..., Any], skip: int = 0) -> dict[str, Any]:
        """The object of a function's arguments."""
        named, any_name = _params(fn)
        docs = _parameters(fn) if self.descriptions else {}
        properties: dict[str, Any] = {}
        required: list[str] = []
        for key, param in list(named.items())[skip:]:
            annotation = str(param.annotation)
            if _takes_functions(annotation):
                continue
            if not self.unsafe and _UNSAFE_ARGS.get(owner) == key:
                continue
            found = self.annotation(owner, key, annotation)
            if not self.unsafe and (owner, key) == ("fmt_passthrough", "escape"):
                found = {"const": True}
            if param.kind is inspect.Parameter.VAR_POSITIONAL:
                found = {"type": "array", "items": found}
            elif param.default is inspect.Parameter.empty:
                required.append(key)
            properties[key] = self.described(found, docs.get(key, ""))
        args: dict[str, Any] = {"type": "object", "properties": properties}
        if required:
            args["required"] = required
        if any_name is None:
            args["additionalProperties"] = False
        else:
            args["additionalProperties"] = self.annotation(
                owner, any_name.name, str(any_name.annotation)
            )
        return args

    def annotation(self, owner: str, key: str, annotation: str) -> dict[str, Any]:
        """The values a parameter can have, from its annotation."""
        if owner in ("loc.row_groups", "loc.row_group") and key == "rows":
            return {"$ref": "#/$defs/row_values"}
        found = [self.branch(branch) for branch in _branches(annotation)]
        return _union([part for part in found if part is not None])

    def branch(self, branch: str) -> dict[str, Any] | None:
        """The values of one part of a union, or `None` for a part that a spec can't give."""
        from . import types

        if branch in _TYPES:
            return {"type": _TYPES[branch]}
        if branch in _REFS:
            return {"$ref": f"#/$defs/{_REFS[branch]}"}
        if branch == "Any":
            return {}
        if branch == "RowGroups":
            return {"type": "array", "items": {"type": "string"}}
        if "Callable" in branch or branch in _SKIPPED:
            return None
        if branch.removeprefix("list[").removesuffix("]") in _TEMPORAL:
            return None
        if branch.startswith("Literal["):
            return _enum(ast.literal_eval(f"[{branch[8:-1]}]"))
        alias = getattr(types, branch, None)
        if typing.get_origin(alias) is typing.Literal:
            return _enum(list(typing.get_args(alias)))
        if branch.startswith("type["):
            return {"enum": [_LOC_NAMES[name] for name in _branches(branch[5:-1])]}
        if branch.startswith("list["):
            items = self.annotation("", "", branch[5:-1])
            return {"type": "array", "items": items}
        if branch.startswith("dict["):
            value = branch[5:-1].split(",", 1)[1].strip()
            return {"type": "object", "additionalProperties": self.annotation("", "", value)}
        if branch.startswith("tuple["):
            parts = _parts(branch[6:-1])
            return {
                "type": "array",
                "prefixItems": [self.annotation("", "", part) for part in parts],
                "minItems": len(parts),
                "items": False,
            }
        raise TypeError(f"The spec's schema doesn't know the annotation {branch!r}.")

    def named(self, module: str, found: Any) -> dict[str, Any]:
        """The locations (or the styles), each one as `{name: arguments}` (or as its name, if it
        needs no arguments)."""
        names: list[str] = []
        properties: dict[str, Any] = {}
        kinds = [
            name for name in found.__all__ if self.unsafe or f"{module}.{name}" not in _UNSAFE_CALLS
        ]
        for name in kinds:
            make = getattr(found, name)
            args = self.arguments(f"{module}.{name}", make)
            if not args.get("required"):
                names.append(name)
            properties[name] = self.described(args, _summary(make))
        # (One object, whose one key is the name, so a validator says what's wrong with the
        # arguments, rather than that the object is none of the kinds)
        return _by_type(
            {
                "type": "object",
                "minProperties": 1,
                "maxProperties": 1,
                "propertyNames": {"type": "string", "enum": kinds},
                "properties": properties,
            },
            {"type": "string", "enum": names},
        )

    def described(self, found: dict[str, Any], text: str) -> dict[str, Any]:
        if self.descriptions and text:
            return {"description": text, **found}
        return found


def _checked(methods: list[str]) -> list[str]:
    """The names of the methods, checked."""
    if isinstance(methods, str) or not isinstance(methods, list):
        raise TypeError("`methods=` must be a list of the names of GT methods.")
    for name in methods:
        if name not in _METHODS:
            close = difflib.get_close_matches(str(name), list(_METHODS), n=1)
            hint = f" Did you mean {close[0]!r}?" if close else ""
            raise ValueError(
                f"`methods=` has {name!r}, which isn't a GT method that builds a table.{hint}"
            )
    return list(dict.fromkeys(methods))


def _used(schema: dict[str, Any]) -> set[str]:
    """The names of the definitions that the schema refers to (and that they refer to)."""
    defs = schema["$defs"]
    used: set[str] = set()
    todo = [{key: value for key, value in schema.items() if key != "$defs"}]
    while todo:
        text = json.dumps(todo.pop())
        for name in re.findall(r'"#/\$defs/([^"]+)"', text):
            if name not in used:
                used.add(name)
                todo.append(defs[name])
    return used


def _union(parts: list[dict[str, Any]]) -> dict[str, Any]:
    """One schema for any of the parts (written as briefly as it can be)."""
    unique = list({json.dumps(part, sort_keys=True): part for part in parts}.values())
    # (Text can be any string)
    if {"$ref": "#/$defs/text"} in unique and {"$ref": "#/$defs/string"} in unique:
        unique.remove({"$ref": "#/$defs/string"})
    if any(part == {} for part in unique):
        return {}
    types = [part["type"] for part in unique if list(part) == ["type"]]
    if "number" in types and "integer" in types:
        unique.remove({"type": "integer"})
        types.remove("integer")
    if len(unique) == 1:
        return unique[0]
    if len(types) == len(unique):
        return {"type": types}
    enums = [part for part in unique if list(part) == ["enum"]]
    if "null" in types and enums:
        unique.remove({"type": "null"})
        enums[0]["enum"] = [*enums[0]["enum"], None]
        if len(unique) == 1:
            return unique[0]
    return {"anyOf": unique}


def _by_type(an_object: dict[str, Any], otherwise: dict[str, Any]) -> dict[str, Any]:
    """Values that are an object, or otherwise something else (rather than either one, so that a
    validator says what's wrong with a value, rather than that it's neither)."""
    return {"if": {"type": "object"}, "then": {"type": "object", **an_object}, "else": otherwise}


def _enum(items: list[Any]) -> dict[str, Any]:
    return {"const": items[0]} if len(items) == 1 else {"enum": items}


def _parts(text: str) -> list[str]:
    """The parts of a tuple's annotation (split at the top-level commas)."""
    parts: list[str] = []
    depth = 0
    start = 0
    for i, char in enumerate(text):
        depth += char == "["
        depth -= char == "]"
        if char == "," and depth == 0:
            parts.append(text[start:i].strip())
            start = i + 1
    parts.append(text[start:].strip())
    return parts


_LOC_NAMES = {getattr(loc, name).__name__: name for name in loc.__all__}


def _shared(unsafe: bool) -> dict[str, Any]:
    """The definitions that don't come from signatures (the data, tags, columns and rows)."""
    from .data import _DatasetNames

    def tag(name: str, value: dict[str, Any], about: str) -> dict[str, Any]:
        return {
            "description": about,
            "type": "object",
            "properties": {name: value},
            "required": [name],
            "additionalProperties": False,
        }

    def tags(**values: dict[str, Any]) -> dict[str, Any]:
        """An object with one of the keys (each one, a tag like `{"md": text}`)."""
        return {
            "minProperties": 1,
            "maxProperties": 1,
            "propertyNames": {"type": "string", "enum": list(values)},
            "properties": values,
        }

    text = {"type": "string"}
    number = {"type": "number"}
    lengths = {
        "px": {"description": 'A length in pixels (`{"px": 2}` is `"2px"`).', **number},
        "pct": {"description": 'A percentage (`{"pct": 50}` is `"50%"`).', **number},
    }
    texts_as = {"md": {"description": "Markdown text, as with `md()`.", **text}}
    if unsafe:
        texts_as["html"] = {"description": "HTML, as with `html()`.", **text}
    texts = {"anyOf": [text, {"type": "array", "items": text, "minItems": 1}]}
    suffixes = "|".join(
        "".join(f"[{c.lower()}{c.upper()}]" if c.isalpha() else c for c in suffix[1:])
        for suffix in _FILES
    )
    condition: dict[str, Any] = {
        "type": "array",
        "prefixItems": [text, {"enum": list(_OPERATORS)}, {}],
        "minItems": 3,
        "items": False,
    }
    count = {
        "type": "array",
        "prefixItems": [text, {"type": "integer", "minimum": 0}],
        "minItems": 2,
        "items": False,
    }
    position_or_name = {"type": ["integer", "string"]}
    return {
        "data": {
            "description": "The table's data.",
            "type": "object",
            "minProperties": 1,
            "maxProperties": 1,
            "properties": {
                "columns": {
                    "description": "The data as columns, each one `name: [values]`.",
                    "type": "object",
                    "additionalProperties": {"type": "array"},
                },
                "typed_columns": {
                    "description": "The data as columns, with each decimal as "
                    '`{"$decimal": "2.675"}`.',
                    "type": "object",
                    "additionalProperties": {"type": "array"},
                },
                "records": {
                    "description": "The data as rows, each one `{name: value}`.",
                    "type": "array",
                    "items": {"type": "object"},
                },
                "dataset": {
                    "description": "One of the datasets in `great_tables.data`.",
                    "enum": list(typing.get_args(_DatasetNames)),
                },
                "path": {
                    "description": "A data file, read only with `GT.from_spec(paths=True)`.",
                    "type": "string",
                    "pattern": f"\\.({suffixes})$",
                },
            },
            "additionalProperties": False,
        },
        "string": {
            "description": 'A string, or a length as `{"px": number}` or `{"pct": number}`.',
            **_by_type(tags(px=lengths["px"], pct=lengths["pct"]), text),
        },
        "text": {
            "description": (
                'Text, as a string, or Markdown text as `{"md": text}`'
                + (', or HTML as `{"html": text}`' if unsafe else "")
                + ' (or a length as `{"px": number}` or `{"pct": number}`).'
            ),
            **_by_type(tags(**lengths, **texts_as), text),
        },
        "google_font": tag("google_font", text, "A font from Google Fonts."),
        "from_column": tag(
            "from_column",
            {
                "anyOf": [
                    text,
                    {
                        "type": "object",
                        "properties": {"column": text, "na_value": {}},
                        "required": ["column"],
                        "additionalProperties": False,
                    },
                ]
            },
            "A style's values, taken from a column.",
        ),
        "columns": {
            "description": (
                'Columns, by name (`"stub()"` is the stub) or position, a list of them, or '
                "columns chosen by their names."
            ),
            **_by_type(
                {
                    "minProperties": 1,
                    "maxProperties": 1,
                    "properties": {
                        "starts_with": texts,
                        "ends_with": texts,
                        "contains": texts,
                        "matches": {"description": "A regular expression.", **text},
                    },
                    "additionalProperties": False,
                },
                {"anyOf": [position_or_name, {"type": "array", "items": position_or_name}]},
            ),
        },
        "row_values": {
            "description": "Rows, by position (from 0) or name, or a list of them.",
            "anyOf": [
                position_or_name,
                {"type": "array", "items": {"type": ["integer", "string", "boolean"]}},
            ],
        },
        "rows": {
            "description": (
                "Rows, by position (from 0) or name, a list of them, or rows chosen by their "
                "values: `where` (a condition `[column, operator, value]`, or a list of them "
                "that must all hold), or `top_n` or `bottom_n` (`[column, n]`)."
            ),
            **_by_type(
                {
                    "minProperties": 1,
                    "maxProperties": 1,
                    "properties": {
                        "where": {
                            "anyOf": [
                                condition,
                                {"type": "array", "items": condition, "minItems": 1},
                            ]
                        },
                        "top_n": count,
                        "bottom_n": count,
                    },
                    "additionalProperties": False,
                },
                {"$ref": "#/$defs/row_values"},
            ),
        },
    }


_ABOUT = (
    "A Great Tables spec: a table's data, the arguments for `GT()`, and the GT methods to call, in "
    "order, each one as `[method, arguments]`. `GT.from_spec()` makes the table."
)


# Docstrings ----


@functools.cache
def _documented(fn: Callable[..., Any]) -> tuple[str, dict[str, str]]:
    """The first sentence of a function's docstring, and of each of its parameters'."""
    doc = inspect.getdoc(fn) or ""
    summary = _sentence(doc.split("\n\n", 1)[0])
    params: dict[str, str] = {}
    found = re.search(
        r"^Parameters\n-+\n(.*?)(?=^\S[^\n]*\n-+\n|\Z)", doc, re.DOTALL | re.MULTILINE
    )
    if found:
        for name, text in re.findall(
            r"^(\*{0,2}\w+)[^\n]*\n((?:[ \t]+[^\n]*\n?|\n)+)", found[1], re.MULTILINE
        ):
            params[name.lstrip("*")] = _sentence(" ".join(text.split()))
    return summary, params


def _summary(fn: Callable[..., Any]) -> str:
    return _documented(fn)[0]


def _parameters(fn: Callable[..., Any]) -> dict[str, str]:
    return _documented(fn)[1]


def _sentence(text: str) -> str:
    """The first sentence of some documentation, with its links made plain text."""
    text = " ".join(text.split())
    text = re.sub(r"\[(`[^`]+`)\]\(`[^`]+`\)", r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    found = re.match(r"(.+?(?<!e\.g)(?<!i\.e)\.)(?:\s|$)", text)
    return cast("str", found[1]) if found else text
