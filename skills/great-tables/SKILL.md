---
name: great-tables
description: Build display tables in Python with Great Tables (GT), the presentation layer for Polars and Pandas DataFrames. Use when asked to make, format, style, show or save a table for people to read (a report, a summary, a ranking, a publication table, a table in a chat reply).
---

# Great Tables

Great Tables is for building display tables, and these are tables meant for people (not for
computation). The end goal is communication: convey the data with clarity, hierarchy and visual
polish. Think of it as typesetting for tabular data.

Do what the request asks first; the advice below fills the gaps it leaves. Don't add columns,
rows, colors or notes that weren't asked for unless they make the requested table easier to
read.

## Workflow

1. **Look at the data**: `df.head()`, the dtypes, the nulls, what one row stands for.
2. **Read `references/api.md`** (in this skill's directory) before you write any GT code. It
   lists every method by task, with the arguments this version accepts. Print the whole file,
   not a slice of it: the rules for dates, summary rows and styling come after the first
   screen. If the table is like one of the kinds in `references/examples.md` (a ranking, a
   grouped summary with totals, values by year, measurements with uncertainties, flagged rows,
   dates and missing values, a localized table), read that example too and start from it.
3. **Prepare the DataFrame first.** It should already be in presentation shape before it goes to
   `GT(df)`: filter, aggregate, pivot, rank, compute, sort, and put the columns in display order
   in Polars or Pandas. Great Tables is the presentation layer, not a wrangling tool. Check every
   number the table will claim (what is a count counting? does a total add up?).
4. **Build the table in one chain, look at the render, and fix what you see.** Then give it in
   the form its venue shows (see "Where the table goes").

```python
import polars as pl
from great_tables import GT

gt_tbl = (
    GT(towns, rowname_col="name", groupname_col="region")
    .tab_header(title="Population of the largest towns", subtitle="Ontario, 1996 to 2021")
    .tab_stubhead(label="Town")
    .tab_spanner(label="Population", columns=["pop_1996", "pop_2021"])
    .cols_label(pop_1996="1996", pop_2021="2021", growth="Change", density="Density ({{km^-2}})")
    .fmt_integer(columns=["pop_1996", "pop_2021"])
    .fmt_percent(columns="growth", decimals=1, force_sign=True)
    .fmt_number(columns="density", decimals=1)
    .sub_missing()
    .tab_source_note("Source: Statistics Canada, census of population.")
)
gt_tbl.gtsave("table.png")
```

## Design

### Structure communicates meaning

- **A stub** gives each row a clear identity and anchors the reader: `GT(df, rowname_col="name")`.
  Name what the rows are with `tab_stubhead(label=...)`.
- **Row groups** for natural divisions among the rows: `GT(df, groupname_col="region")`. They add
  visual breaks and hierarchy, and replace a column that would repeat the same value down the table.
- **Spanners** over columns that belong together: `tab_spanner(label=..., columns=...)`. The
  labels underneath can then be short (`"1996"` and `"2021"` under `"Population"`).
- **Order rows by what the table is for**: a ranking by the measure (largest first), a time
  series chronologically, a lookup table alphabetically. Put the measure the table is about next
  to the stub, and related columns side by side.

### Context

- **A title** saying what the table shows, and a subtitle for its scope (place, period, units, a
  filter): `tab_header(title=..., subtitle=...)`. Keep both short.
- **Source notes** for the source of the data and for definitions: `tab_source_note(...)` (call
  it again for each further note). **Footnotes** for a remark about particular cells or labels:
  `tab_footnote(..., locations=loc.body(columns=..., rows=...))`.
- Notes must agree with the values shown. Don't state a finding you haven't checked.

### Formatting

Raw numbers make a table look unfinished. Format every numeric and date column:

- **`fmt_auto()` first** when the numbers are raw: it formats each numeric column to suit its
  values (digit separators, up to three decimals, scientific notation for very large or small
  values, and currency for a name like `price_usd`). Then format the columns that need more
  care with their own `fmt_*` call, which replaces `fmt_auto()`'s format. It formats years and
  IDs as numbers (2,017), so leave those out with `columns=` or follow it with
  `fmt_integer(columns="year", use_seps=False)`.
- `fmt_number(decimals=)`, `fmt_integer()`, `fmt_currency(currency="EUR")`, `fmt_percent()`,
  `fmt_scientific()`, `fmt_date(date_style=)`, `fmt_datetime()`.
- **Precision fits the measurement**: enough decimals that the values differ, no false
  precision, and the same number of decimals down a column so the digits line up. A value with an
  uncertainty takes the uncertainty's decimals.
- **Compact formats** (`compact=True`, "1.4B") only when they keep the differences that matter:
  1.4B and 1.6B must not both become "1B" and "2B".
- **Years and IDs aren't quantities**: leave them unformatted or use
  `fmt_integer(use_seps=False)` (else 2017 shows as 2,017). Take care that a selector such as
  `cs.numeric()` doesn't catch them.
- **Missing values print as `None`** unless you call `sub_missing()` (an em dash by default; or
  `missing_text="n/a"`, `"<dl"`, ... where that's the convention). Say what a dash means in a note
  if it isn't obvious.
- **Locale**: `GT(df, locale="de")` (or `locale=` on one `fmt_*` call) gives the separators, month
  names and currency style of that locale. `date_style` fixes the order of the date parts, so for
  a day-first locale use a day-first style (`"day_month_year"`: 7 März 2021).

### Labels and units

- Every column gets a human label with `cols_label()`: no `snake_case`, no raw codes. Expand
  codes in the data (`"M"` to `"Manual"`) or explain them in a note.
- Put units in the label, once, not in every cell. GT's units notation works in labels and
  spanners: `"Speed ({{m s^-1}})"`, `"Density ({{kg m^-3}})"`, `"Temperature ({{degC}})"`.
- Chemistry: `fmt_chem()` subscripts formulas in cells (`"NO3"`, `"2 NO2 -> N2O4"`); in a label
  write `"{{%NO2%}}"`. Units and chemistry notation don't work in the title; there use
  `html("NO<sub>3</sub>")`.

### Alignment and space

- Numbers are right-aligned and text left-aligned, and GT does this already; don't center
  numbers with `cols_align()`. Center only short categorical values (codes, symbols, flags).
  `cols_align_decimal()` lines up numbers with different decimals.
- Keep the table compact: no wrapped labels or stub entries, no wide empty columns. Shorten long
  labels (abbreviate consistently, move detail to a footnote). A rank column is narrow
  (`cols_width({"rank": "40px"})`). Use `cols_width()` to even out awkward gaps the browser leaves;
  don't set `table_width="100%"`.
- Respect the reader's viewport. A long table needs a reason: summarize it, show the top N or
  split it. A wide table can drop columns, abbreviate or be pivoted from wide to long.

### Emphasis and styling, broad then fine

- Start broad: the default look is good; `opt_stylize(style=1, color="gray")` or
  `opt_theme(Theme(font="Georgia", border="#9AA5B1"))` for a preset look, `tab_options(...)` for
  table-wide settings (fonts, padding, borders).
- Then fine: `tab_style(style=..., locations=loc.body(columns=..., rows=...))` for particular
  cells, rows or labels. Highlight what the request singles out, and say in a note what the
  highlight means.
- `data_color(columns=, palette=, domain=[lo, hi])` heat-maps a measure the reader compares
  across rows. Use a light sequential palette for one direction (`["white", "#2E7D32"]`) and a
  diverging one centered on a meaningful midpoint (zero, a target) for signed values. Color one
  or two columns, not the whole table.

## Where the table goes

Give the table in the form the place it's going can show:

| Venue | Call |
|---|---|
| A chat reply, a Markdown file, a GitHub issue | `gt_tbl.as_markdown()` |
| A terminal, a log, a script's output | `print(gt_tbl)`, or `gt_tbl.as_text()` as a string |
| A notebook | the table as the cell's last value; `gt_tbl.show()` for several in a cell |
| A file to share | `gt_tbl.gtsave("table.png")`; also `.pdf`, `.docx`, `.xlsx`, `.pptx`, `.rtf` |
| An image in memory (for a vision model, a web app) | `gt_tbl.as_image(max_size=1568)` |
| A web page | `gt_tbl.as_raw_html()`, or `gt_tbl.write_raw_html("table.html")` |
| An email | `gt_tbl.write_raw_html("table.html", inline_css=True)`, or `as_raw_html(inline_css=True)` for a string: Gmail and Outlook drop a `<style>` block |

- Markdown and text keep the values, labels, spanners, stub, row groups and notes, and drop
  colors, borders and fonts. In these, don't let a color or a highlight carry the meaning alone.
- An image needs alternative text: `as_image()` gives it as `.alt_text` (from
  `gt_tbl.describe()`). Its `.data` are the bytes and `.save("table.png")` writes them.
- To look at the render yourself: save a PNG and look at it, if you can read images. Otherwise
  `print(gt_tbl)` shows the layout as text, but not widths, colors or fonts.
- A long table in a reply: `as_markdown(max_rows=20)` writes the first rows and says how many
  were left out.
- `references/output.md` has the options of these calls (email, sandboxed HTML, images for a
  vision model, the file formats, interactive tables) and how to check a table before you hand
  it over. For a table written in Markdown by hand, or a Markdown table to read into GT, see the
  great-tables-markdown skill.

## API rules for this version

These are the mistakes that break GT code most often. Each one is a real error or a silently
wrong table.

- **Original column names everywhere.** `fmt_*`, `cols_label`, `tab_spanner`, `data_color` and
  `loc.*` all take the DataFrame's column names, also after relabeling. Methods are on the GT,
  so chain them: `gt_tbl.fmt_number(columns=["a", "b"])`, never on a list of columns.
- **`rows=`** takes a row index, a list of indices, a list of stub labels, a Polars expression
  (`pl.col("p99") > 1000`) or a function of the DataFrame returning a boolean Series (Pandas:
  `lambda d: d["p99"] > 1000`, `lambda d: d["x"].isna()`). Not a NumPy array or a list, not a
  Series computed outside the call, and not a string expression.
- **`groups=`** (in `summary_rows()`, `loc.summary()`, `row_group_order()`) takes a list of
  group names. Leave it out for all groups; there is no `groups=True`.
- **Summary rows**: `summary_rows(fns=...)` needs row groups (`groupname_col=`); for the whole
  table use `grand_summary_rows(fns=...)`. There is no `columns=`: say which columns inside
  `fns`. With Polars data the values are expressions (`{"Total": pl.col("sales").sum()}`); with
  Pandas, functions returning a Series (`{"Total": lambda d: d[["sales"]].sum()}`). `fmt=` is
  called with a list of values and must return a list of strings, as the `vals` functions do
  (`fmt=vals.fmt_integer`, or
  `fmt=lambda x: vals.fmt_number(x, scale_by=1e-9, decimals=1, pattern="{x}B")`); it is not a
  GT method. Columns with no expression show `missing_text`, which defaults to `"---"`; pass
  `missing_text=""` to leave them blank.
- **`cols_merge(columns=["value", "unc"], pattern="{0} +/- {1}")`**: placeholders are 0-based
  over `columns`. Format the columns first; the merge uses the formatted text. For the common
  cases use `cols_merge_uncert("value", "unc")`, `cols_merge_range("lo", "hi")` or
  `cols_merge_n_pct("n", "pct")`.
- **The stub and group columns are placed by `GT(rowname_col=, groupname_col=)`.**
  `tab_spanner(label=..., columns=...)` leaves them out silently, and `cols_move(after=)` raises
  if it names one; `cols_move_to_start(columns=[...])` puts columns right after the stub. If a
  column must sit under a spanner or be moved, keep it as an ordinary column.
- **Locations**: the stub is `loc.stub()`, row group headings `loc.row_groups()`, column labels
  `loc.column_labels()`; there is no `row_labels`. `loc.spanner_labels(ids=["Population"])` takes
  a list.
- **`date_style`** takes exact names (`"iso"`, `"day_month_year"`, `"month_day_year"`,
  `"wd_m_day_year"`, ...; the list is in `references/api.md`) or a CLDR skeleton such as
  `"yMMM"` (Mar 2021) or `"MMMd"` (Mar 7, for a date without the year). There is no `"long"`,
  `"short"`, `"md"` or `"month_day"`.
- **`fmt_percent()`** multiplies by 100; for values already in percent use
  `scale_values=False`.
- **`fmt_icon()`** takes the Font Awesome icon name from the cell's text; there is no mapping
  argument, so put icon names in the data first.
- **Imports** come from `great_tables` only (`GT`, `loc`, `style`, `md`, `html`, `vals`,
  `Theme`), never from its private `great_tables._*` modules.
- **Saving**: `gt_tbl.gtsave("table.png")`, called on the GT. There's no browser or driver
  option. The format comes from the extension; for HTML use `write_raw_html()`, not `gtsave()`.

## Without running code

With the Great Tables MCP server's tools instead of Python, write the table as a spec: the same
methods, in order, in `calls`, with the same argument names (`["fmt_number", {"columns": "x",
"decimals": 1}]`). The advice above holds as it is. The great-tables-mcp skill
(`skill://great-tables-mcp/SKILL.md` on the server) has how to write a spec, what it can't do
(Python functions, HTML and CSS) and how the server builds the table.

## Before you reply

Look at the render and check: a title; a stub header; every label human; units shown once;
every number formatted and missing values handled; numbers right-aligned; no wrapped labels or
wide empty columns; highlights explained; every part of the request present; the table in the
form its venue shows.
