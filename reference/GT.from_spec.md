# GT.from\_spec()

Make a table from a spec.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_spec.py#L136-L287)

```python
GT.from_spec(
    spec,
    *,
    data=None,
    paths=False,
    unsafe=False,
)
```

A spec describes a table in JSON: its data, the arguments for [GT()](GT.md#great_tables.GT), and the GT methods to
call, in order. The [GT.from\_spec()](GT.from_spec.md#great_tables.GT.from_spec) constructor makes the table a spec describes, so that a
table can be made from a spec that a model writes (or one kept in a file) without running any
code. A spec that can't be followed raises an error that says which part of it is wrong, and
for a misspelled name, what was likely meant, so that a model can correct it.

A spec is a JSON object with these keys, all but `"spec"` optional:

* `"spec"`: the version of the spec's format, `"great_tables/1"`
* `"data"`: the table's data, as `{"columns": {name: [values]}}`, as `{"records": [{name: value}]}`, as `{"dataset": name}` for one of the datasets in `great_tables.data`, or as
  `{"path": file}` for a CSV, TSV, Parquet, JSON or NDJSON file (read only with `paths=True`).
  It can be left out when `data=` gives the data.
* `"gt"`: the arguments for [GT()](GT.md#great_tables.GT), like `"rowname_col"` and `"groupname_col"`
* `"calls"`: the GT methods to call, each one as `[method, arguments]`

A call can be any of the GT methods that build a table (not those that make something of it,
like [as\_raw\_html()](GT.as_raw_html.md#great_tables.GT.as_raw_html)), with its arguments named as they are in Python. Arguments that take
functions (like the `fns=` of [fmt()](GT.fmt.md#great_tables.GT.fmt)) can't be given, since JSON can't hold functions. In the
arguments:

* `{"md": "..."}` is Markdown text (as with [`md()`](md.md#great_tables.md)), and
  `{"html": "..."}` is HTML (read only with `unsafe=True`)
* `{"px": 2}` and `{"pct": 50}` are lengths, `{"google_font": name}` is a font from Google
  Fonts, and `{"from_column": column}` takes a style's values from a column
* a location is given by its name and arguments (`{"body": {"columns": ["price"]}}` is
  `loc.body(columns=["price"])`), and so is a style (`{"text": {"weight": "bold"}}`)
* columns can be chosen by their names, with `{"starts_with": text}`, `{"ends_with": text}`,
  `{"contains": text}` or `{"matches": regex}`
* rows can be chosen by their values, with `{"where": [column, operator, value]}` (or a list
  of these conditions, which must all hold), where the operator is `"=="`, `"!="`, `"<"`,
  `"<="`, `">"`, `">="`, `"in"` or `"not in"`. A missing value never matches, and in a column
  of dates, a date in ISO 8601 form (like `"2024-05-01"`) is compared as a date. The rows with
  a column's highest or lowest values are chosen with `{"top_n": [column, n]}` and
  `{"bottom_n": [column, n]}`.
* `"stub()"` is the stub (and `"stub(1)"` a level of it), as with [`stub`](stub.md#great_tables.stub)

Data given in the spec (or read from a dataset or a file) are made a Polars DataFrame, or a
Pandas DataFrame if Polars isn't installed. Any table can be written as a spec with
[`to_spec()`](GT.to_spec.md#great_tables.GT.to_spec), and a spec can be written as the Python code that
makes its table with [`spec_to_python()`](spec_to_python.md#great_tables.spec_to_python).

## Parameters

::: {.definition-list}

* `spec: dict[str, Any] | str`
  - The spec, as a dictionary or as JSON text.
* `data: Any = None`
  - The table's data, as a DataFrame. It takes the place of the spec's `"data"`.
* `paths: bool = False`
  - Whether to read a file named by the spec's `{"path": ...}` data. By default, this is
    `False`, so that a spec can't read files.
* `unsafe: bool = False`
  - Whether the spec can put HTML and CSS in the table as they're written. By default, this is
    `False`, so that a table can be made from a spec that isn't trusted (like one a model
    wrote): the spec's `{"html": "..."}` text isn't read, its Markdown (and the Markdown in a
    column given to `fmt_markdown()`) has no raw HTML, a link can't run a script (as with
    `javascript:`), `fmt_image()` doesn't read files, and the text given to arguments that
    aren't for text (like the `pattern=` of formatters) can't have a `"` or a `<` that starts a
    tag. The calls that put CSS or HTML in the table as it's written ([opt\_css()](GT.opt_css.md#great_tables.GT.opt_css),
    [style.css()](style.css.md#great_tables.style.css), `tab_options(table_additional_css=)` and `fmt_passthrough(escape=False)`)
    can't be made.

:::

## Returns

::: {.definition-list}

* `GT`
  - A GT object.

:::

## Examples

Here, a spec gives a table's data, a title, the formatting of its values and a style for the
row with the highest sales.

```{.python .cell-code}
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

*\[Rich HTML output --- view on the documentation site\]*

A spec with a mistake in it raises an error that says where the mistake is.

```{.python .cell-code}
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

```
The spec's `calls[0][0]` has an unknown method: 'fmt_numbr'. Did you mean 'fmt_number'? It can be any GT method that builds a table, like `tab_header()` or `fmt_number()`.
```
