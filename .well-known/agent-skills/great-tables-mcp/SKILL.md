---
name: great-tables-mcp
description: Make display tables with the Great Tables MCP server, by writing a JSON spec of the data and the GT methods to call instead of Python. Use when the great-tables MCP server's tools (render_table, table_from_file, markdown_to_table, export_table) are available and a table is wanted for people to read, as an image, Markdown or a file.
---

# Great Tables with the MCP server

The Great Tables MCP server makes tables from specs: JSON that gives a table's data and the GT
methods to call on it, in order. A spec is the Python API written as data, so what makes a
good table is the same. Read the great-tables skill (`skill://great-tables/SKILL.md` on the
server) for that: its Design section and its checklist hold here as they are. This skill is
about writing specs and using the tools.

## Workflow

1. **Get the data in presentation shape.** A spec can't filter, aggregate, pivot, sort or
   compute: the table shows the data's rows as they are, in their order. Work out the rows the
   table needs yourself (a summary, a ranking, a total row), and give them in the spec. Use a
   file as it is only when its rows already are the table.
2. **Pick the tool**:
   - `render_table` for a spec with its data in it (`{"columns": {name: [values]}}` or
     `{"records": [{name: value}]}`), or a file or dataset it names.
   - `table_from_file` for a CSV, TSV, Parquet, JSON or NDJSON file, with the spec's `calls`
     and `gt`.
   - `markdown_to_table` for a table that's already Markdown. It gives back the table's spec,
     to change with `render_table`.
3. **Look at the image and fix what you see.** The tools show you the table as an image by
   default, with the table as Markdown and its alternative text. Change the spec and render
   again until the table reads well.
4. **Give it to the user** (see "What to give the user").

## The spec

```json
{
  "spec": "great_tables/1",
  "data": {"columns": {
    "region": ["West", "North", "South", "East"],
    "sales": [66210.75, 18450.5, 12980.0, 355.25],
    "change": [0.087, 0.042, -0.013, 0.0]
  }},
  "gt": {"rowname_col": "region"},
  "calls": [
    ["tab_header", {"title": "Sales by region", "subtitle": {"md": "Fourth quarter, *2026*"}}],
    ["tab_stubhead", {"label": "Region"}],
    ["cols_label", {"cases": {"sales": "Sales (USD)", "change": "Change"}}],
    ["fmt_currency", {"columns": "sales", "decimals": 0}],
    ["fmt_percent", {"columns": "change", "decimals": 1, "force_sign": true}],
    ["tab_style", {"style": {"text": {"weight": "bold"}},
                   "locations": {"body": {"rows": {"top_n": ["sales", 1]}}}}],
    ["tab_footnote", {"footnote": "The highest sales.",
                      "locations": {"body": {"columns": ["sales"], "rows": [0]}}}],
    ["tab_source_note", {"source_note": "Source: The sales ledger, December 2026."}]
  ]
}
```

- **`"data"`**: `{"columns": ...}`, `{"records": ...}`, `{"path": file}` (a file in a
  directory the server may read) or `{"dataset": name}` (great-tables://datasets).
- **`"gt"`**: the arguments for `GT()`: `"rowname_col"` (the stub), `"groupname_col"` (row
  groups), `"locale"`.
- **`"calls"`**: each `[method, {argument: value}]`, with the arguments named as in Python.
  Columns are named by the data's names, also after `cols_label`.
- **Text** is a string; `{"md": "**bold**"}` is Markdown. **Lengths** are `{"px": 40}` or
  `{"pct": 30}`.
- **Locations** are `{name: {arguments}}`: `{"body": {"columns": [...], "rows": [...]}}`,
  `"column_labels"`, `"stub"`, `"title"`, `{"spanner_labels": {"ids": ["Sales"]}}`. A list
  gives several. **Styles** are the same: `{"text": {"color": "#B91C1C", "weight": "bold"}}`,
  `{"fill": {"color": "#FEF3C7"}}`, `{"borders": {"sides": "bottom", "weight": "2px"}}`.
- **Columns** by name, or with `{"starts_with": "pop_"}`, `{"ends_with": ...}`,
  `{"contains": ...}`, `{"matches": regex}`.
- **Rows** by position (from 0), or by value: `{"where": ["sales", ">", 10000]}` (operators
  `==`, `!=`, `<`, `<=`, `>`, `>=`, `in`, `not in`; a list of conditions must all hold; a
  missing value never matches; an ISO date like `"2024-05-01"` compares as a date),
  `{"top_n": ["sales", 3]}`, `{"bottom_n": ["sales", 3]}`. `"stub()"` names the stub column.

### What a spec can't do

- Call the methods that take Python functions: `summary_rows()`, `grand_summary_rows()`,
  `fmt()`, `text_transform()`, `text_case_when()` and `tab_spanner_label_with()`. For totals,
  compute them and add a row to the data, then bold it with `tab_style` and a `where` on the
  stub.
- Put HTML or CSS in the table: no `{"html": ...}`, no `opt_css()` or `style.css()`, and
  Markdown text has no raw HTML. Use `{"md": ...}` and the style objects.
- Load images or fonts from the web (unless the server was started with `--allow-network`),
  or read files outside the directories it may use (the `doctor` tool lists them).

## How the server builds a table

- **`fmt_auto()` comes first**: each numeric column is formatted to suit its values. Your own
  `fmt_*` call on a column replaces that. It formats years and IDs as numbers (2,017), so give
  those `["fmt_integer", {"columns": "year", "use_seps": false}]`, or pass
  `"auto_format": false` to the tool to format every column yourself.
- **At most 50 rows are shown** (`max_rows`, up to 1,000), with a source note saying how many
  the data has. A table this long needs a reason: summarize it or show the top rows. Formats
  and colors that depend on the values (`fmt_auto()`, `data_color()`) are worked out from the
  rows shown.
- **`export_table` writes all of the rows**, to a file whose extension gives the format:
  `.png`, `.pdf`, `.svg`, `.docx`, `.xlsx`, `.pptx`, `.rtf`, `.typ`, `.tex` or `.html`. An
  interactive table (`opt_interactive`) can only be written as HTML.

## When a spec fails

The error names the part of the spec that's wrong, by its path, and what was likely meant:
"The spec's `calls[5][1].locations.body.rows.where[0]` has an unknown column: 'sale'. Did you
mean 'sales'? It can be one of 'region', 'sales', 'change'." Fix that part and try again. For
a method's arguments, read `great-tables://methods/{name}`, or call `spec_schema` with the
methods you'll use for their JSON Schema. `validate_spec` checks a spec without drawing it, and
gives the Python code that makes the table (for a user who wants the code).

## What to give the user

- **Hosts differ in what the user sees** of a tool's result: some show the image, some show an
  interactive view of the table (MCP Apps), and some show it only to you. When you aren't sure
  the user saw it, put the table's Markdown (from the tool's result) in your reply, or export a
  file and say where it is.
- In a text reply, give the Markdown as it is: it has the title, labels, notes and formatted
  values.
- For a file, call `export_table` and give its path.

## Before you reply

Look at the image and check, as the great-tables skill says: a title; a stub header; human
labels; units once; every number formatted and missing values handled; highlights explained;
every part of the request present. Then check that the user can see the table.
