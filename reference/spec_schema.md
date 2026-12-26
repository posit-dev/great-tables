# spec\_schema()

The JSON Schema of a spec.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_spec_schema.py#L61-L140)

```python
spec_schema(
    methods=None,
    *,
    descriptions=True,
    unsafe=False,
)
```

A spec describes a table in JSON (see [`GT.from_spec()`](GT.from_spec.md#great_tables.GT.from_spec)), and
[spec\_schema()](spec_schema.md#great_tables.spec_schema) gives the [JSON Schema](https://json-schema.org) that a spec follows: its keys,
the GT methods it can call, and each method's arguments, with the values they can have. The
schema is made from the signatures and docstrings of the GT methods, so it's always the one
for the installed version of Great Tables.

A schema suits a tool that writes specs, such as a model given a tool whose input is a spec,
or an editor that checks a spec as it's written. A spec that follows the schema can still fail
in [GT.from\_spec()](GT.from_spec.md#great_tables.GT.from_spec) for reasons a schema can't know, such as naming a column the data doesn't
have, and then [from\_spec()](GT.from_spec.md#great_tables.GT.from_spec) says why.

The whole schema is large (most of it for the many arguments of
[`tab_options()`](GT.tab_options.md#great_tables.GT.tab_options)), so `methods=` can give a schema for a spec
that calls only some of the methods, which is far smaller.

## Parameters

::: {.definition-list}

* `methods: list[str] | None = None`
  - The methods a spec can call, by name (like `["tab_header", "fmt_number"]`). By default, a
    spec can call any of the methods that build a table, except those that need a function (like
    [fmt()](GT.fmt.md#great_tables.GT.fmt), whose `fns=` takes one).
* `descriptions: bool = True`
  - Whether to describe each method and argument, with the first sentence of its
    documentation. Without them, the schema is a little over half the size.
* `unsafe: bool = False`
  - Whether a spec can do what it can only do when it's read with `GT.from_spec(unsafe=True)`:
    have HTML as its text (`{"html": ...}`), and put CSS or HTML in the table as it's written,
    with [opt\_css()](GT.opt_css.md#great_tables.GT.opt_css), [style.css()](style.css.md#great_tables.style.css), `tab_options(table_additional_css=)` and
    `fmt_passthrough(escape=False)`. By default it can't, as in [from\_spec()](GT.from_spec.md#great_tables.GT.from_spec).

:::

## Returns

::: {.definition-list}

* `dict[str, Any]`
  - The schema, as a dictionary (ready for `json.dumps()`), in the 2020-12 draft of JSON
    Schema.

:::

## Examples

The schema lists the methods a spec can call, each one as `[method, arguments]`.

```{.python .cell-code}
import json
from great_tables import spec_schema

schema = spec_schema()

print(json.dumps(schema["$defs"]["call.tab_header"], indent=2))
```

```
{
  "description": "Add a table header.",
  "type": "array",
  "prefixItems": [
    {
      "const": "tab_header"
    },
    {
      "type": "object",
      "properties": {
        "title": {
          "description": "Text to be used in the table title.",
          "$ref": "#/$defs/text"
        },
        "subtitle": {
          "description": "Text to be used in the table subtitle.",
          "anyOf": [
            {
              "$ref": "#/$defs/text"
            },
            {
              "type": "null"
            }
          ]
        },
        "preheader": {
          "description": "Optional preheader content, supplied as a string or a list of strings.",
          "anyOf": [
            {
              "$ref": "#/$defs/string"
            },
            {
              "type": "array",
              "items": {
                "$ref": "#/$defs/string"
              }
            },
            {
              "type": "null"
            }
          ]
        }
      },
      "required": [
        "title"
      ],
      "additionalProperties": false
    }
  ],
  "minItems": 2,
  "items": false
}
```

A spec can be checked against the schema with a JSON Schema validator, like the `jsonschema`
package, which says what's wrong with a call that doesn't follow it.

```{.python .cell-code}
import jsonschema

spec = {
    "spec": "great_tables/1",
    "data": {"dataset": "exibble"},
    "calls": [["fmt_number", {"columns": "num", "decimals": "two"}]],
}

for error in jsonschema.Draft202012Validator(schema).iter_errors(spec):
    print(list(error.absolute_path), error.message)
```

```
['calls', 0, 1, 'decimals'] 'two' is not of type 'integer'
```

A schema for a spec that calls only a few methods is a small part of the whole.

```{.python .cell-code}
small = spec_schema(["tab_header", "fmt_number", "tab_source_note"])

print(len(json.dumps(small)) / len(json.dumps(schema)))
```

```
0.06716515616589808
```
