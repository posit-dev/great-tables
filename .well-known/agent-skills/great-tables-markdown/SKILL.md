---
name: great-tables-markdown
description: Write tables in Markdown that read like finished display tables (a title, human labels, units, aligned and formatted numbers, notes), and turn Markdown tables into Great Tables tables. Use when a chat reply, a Markdown file or a GitHub issue needs a table, or when a table in Markdown (a model's reply, a README) should become a GT table, an image or a file.
---

# Tables in Markdown

A Markdown table is a display table too: people read it, so it gets the same care as any other
(a title, human labels, units, formatted numbers, notes). This skill is about writing one well,
and about turning one into a Great Tables (GT) table. Do what the request asks first; the
conventions below fill the gaps it leaves.

## Writing a table

Prepare the numbers before you write: compute, sort and round them, and check every total and
count the table claims. Then write the table in this form, which is the one GT's
`as_markdown()` writes, so that GT can read it back:

```markdown
**The largest cities and towns**

*Ontario, 1996 to 2021*

| Municipality¹ | Population: 1996 | Population: 2021 | Change |
| :------------ | ---------------: | ---------------: | -----: |
| **Cities**    |                  |                  |        |
| Toronto       |        2,385,421 |        2,794,356 | +17.1% |
| Ottawa        |          721,136 |        1,017,449 | +41.1% |
| **Towns**     |                  |                  |        |
| Oakville      |          128,405 |          213,759 | +66.5% |
| Whitby        |           73,794 |          138,501 | +87.7% |

¹ Census subdivisions of the type city or town.

Source: Statistics Canada, census of population.
```

- **Title and subtitle**: a bold line above the table says what it shows; an italic line under
  it gives the scope (place, period, units, a filter). Keep both short.
- **The first column names the rows** (the stub), and its header says what they are
  (`Municipality`).
- **Labels are for people**: no `snake_case` or raw codes. Units go in the label, once
  (`Speed (m/s)`, `Price (USD)`), not in every cell.
- **Spanners**: columns that belong together share a prefix, joined with a colon
  (`Population: 1996`, `Population: 2021`).
- **Row groups**: a row with only a bold label in its first cell starts each group. Use groups
  instead of a column that repeats the same value down the table.
- **Totals**: a last row with `**Total**` in the first column and the totals in bold.
- **Numbers**: right-aligned (`---:`), text left-aligned (`:---`); center only short codes or
  symbols (`:---:`). Format every number as it should read: digit separators, the same number
  of decimals down a column, a sign for changes, and no false precision. Years and IDs have no
  separators (2017, not 2,017).
- **Missing values**: an em dash (`—`), or the field's convention (`n/a`, `<dl`). Say what it
  means in a note if that isn't obvious.
- **Notes**: a footnote mark (`¹`, `²`) on the value or label it's about, with the note in a
  line after the table; then the source notes, starting with `Source:`. GFM footnotes
  (`[^1]`) also work where the Markdown is rendered with them, as on GitHub.
- **Order the rows** by what the table is for: a ranking by its measure, a time series by date,
  a lookup table alphabetically.
- **Keep it in view**: a long table shows its first rows and says how many were left out (a
  line after it: `… and 27 more rows.`); a wide one drops or abbreviates columns, or is turned
  from wide to long.
- **Escape a `|` in a cell** as `\|`. Bold and italics are for emphasis that a note explains,
  not for meaning carried by the look alone.

## A directive, for a table that GT will read

When a GT-aware app (or code calling `GT.from_markdown()`) will read the reply, put a
`<!-- gt: ... -->` comment right before the table. It isn't shown when the Markdown is
rendered, and it says what the Markdown alone can't: which column is the stub, which rows are
groups, and the GT methods that give the table its title, spanners, labels and notes. Leave it
out when nothing will read it.

```markdown
**Plans**

*Monthly, in USD*

<!-- gt: {"spec": "great_tables/1", "columns": ["plan", "price", "storage", "users"],
  "gt": {"rowname_col": "plan"}, "groups": "bold-rows",
  "calls": [["tab_header", {"title": "Plans", "subtitle": "Monthly, in USD"}],
    ["tab_stubhead", {"label": "Plan"}],
    ["cols_label", {"cases": {"price": "Price", "storage": "Storage", "users": "Users"}}],
    ["tab_spanner", {"label": "Limits", "columns": ["storage", "users"]}],
    ["tab_source_note", {"source_note": "Source: Prices as of December 2026"}]]} -->
| Plan         |  Price | Limits: Storage | Limits: Users |
| :----------- | -----: | --------------: | ------------: |
| **Personal** |        |                 |               |
| Free         |  $0.00 |            5 GB |             1 |
| Pro          | $12.00 |          100 GB |             5 |
| **Business** |        |                 |               |
| Team         | $30.50 |            1 TB |            20 |

Source: Prices as of December 2026
```

- The comment holds one JSON object: `"spec"` is `"great_tables/1"`, and the rest is optional.
- `"columns"` gives an id for each column, in order, and the calls name columns by these ids.
  Without it, the ids are the header labels (`"Price"`). With it, give the labels with
  `cols_label` (or the labels become the ids).
- `"gt"` holds the arguments for `GT()`: `"rowname_col"` for the stub, `"groupname_col"`.
- `"groups"`: `"bold-rows"` makes each row with only a bold first cell a group heading (or a
  list of the rows, by position from 0, that start groups).
- `"calls"` are GT methods in order, each `[method, {argument: value}]`, with Python's
  argument names: `tab_header`, `tab_stubhead`, `cols_label`, `tab_spanner`, `tab_footnote`
  (with `"locations": {"body": {"columns": ["price"], "rows": [1]}}`), `tab_source_note`.
- The visible title and notes aren't read: the directive's calls give them to the GT table.
- Write the cells as they should read. GT keeps their text, so the directive needs no
  formatting calls.
- No HTML or CSS: Markdown text is `{"md": "*text*"}`.

## Reading a Markdown table into GT

```python
from great_tables import GT

gt_tbl = GT.from_markdown(reply)  # the first table in the text; `index=` picks another
gt_tbl = GT.from_markdown(reply, rowname_col="Plan").tab_stubhead(label="Plan")
```

- The columns are named by their header labels (or by the directive's `"columns"`), and the
  table keeps each column's alignment and the cells' bold, italics, code and links. A
  directive before the table is followed.
- A column of plain numbers holds numbers, shown as they were written; `fmt_*` calls on it
  format them anew. A cell like `$12.00` or `5 GB` is text, so to reformat such a column, take
  the data out first: `extract_tables(reply)[0].to_polars()` (from multimark, which GT
  installs), clean the column in Polars, and make the table with `GT(df)`.
- The title and notes around the table are read only from a directive. Without one, add them
  with `tab_header()`, `tab_footnote()` and `tab_source_note()`.
- Raw HTML in the cells, and links that run scripts, are left out. Pass `unsafe=True` only for
  Markdown you trust.
- `multimark.extract_tables(text)` finds every table in a text, also in lists and block quotes,
  with `partial=True` for a reply that's still arriving (each table says if it's `complete`).
  Each one has `.to_polars()`, `.to_pandas()`, `.to_csv()`, `.to_gt()` and its `.directive`.
- `gt_tbl.as_markdown(directives=True)` writes a GT table in the form above, with a directive
  that reads back as the same table, so a table can pass through a chat or a file and come back.

Then give the table in the form its venue shows (the great-tables skill has the table of
venues): `as_markdown()` for a reply, `gtsave("table.png")` for an image, and so on. With the
Great Tables MCP server, the `markdown_to_table` tool does the reading.

## Before you reply

Check: a title; the first column's header; human labels with units; every number formatted,
right-aligned and with the same decimals down its column; missing values shown and explained;
notes that agree with the values; a long table cut, with a count of what was left out; a
directive only if GT will read the table, with valid JSON.
