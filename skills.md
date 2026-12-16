# Skills

A skill is a package of structured files that teaches an AI coding agent how to work with a specific tool or framework. Install it in your agent and it will be able to run commands, edit configuration, write content, and troubleshoot problems without step-by-step guidance from you.

**Any agent** --- install with [npx](https://github.com/vercel-labs/skills):

**Codex / OpenCode**

**Manual** --- download the skill file:

````markdown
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
| An image in memory (for a vision model, an email, a web app) | `gt_tbl.as_image(max_size=1568)` |
| A web page | `gt_tbl.as_raw_html()`, or `gt_tbl.write_raw_html("table.html")` |

- Markdown and text keep the values, labels, spanners, stub, row groups and notes, and drop
  colors, borders and fonts. In these, don't let a color or a highlight carry the meaning alone.
- An image needs alternative text: `as_image()` gives it as `.alt_text` (from
  `gt_tbl.describe()`). Its `.data` are the bytes and `.save("table.png")` writes them.
- To look at the render yourself: save a PNG and look at it, if you can read images. Otherwise
  `print(gt_tbl)` shows the layout as text, but not widths, colors or fonts.
- A long table in a reply: `as_markdown(max_rows=20)` writes the first rows and says how many
  were left out.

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
"decimals": 1}]`). The advice above holds as it is. The server calls `fmt_auto()` before your
calls and shows the first 50 rows. A spec can't hold Python, so rows are chosen with
`{"where": ["x", ">", 0]}`, `{"top_n": ["x", 3]}` or indices, and the methods that need a
function (`summary_rows()`, `grand_summary_rows()`, `fmt()`) can't be called. HTML and CSS
can't be given either: use `{"md": "..."}` for markup. Read `great-tables://methods/{name}` for a
method's arguments.

## Before you reply

Look at the render and check: a title; a stub header; every label human; units shown once;
every number formatted and missing values handled; numbers right-aligned; no wrapped labels or
wide empty columns; highlights explained; every part of the request present; the table in the
form its venue shows.
````

````markdown
# Great Tables API by task

Every method returns a new GT, so chain them. `columns=` takes a name, a list of names or a
Polars selector (`cs.starts_with("pop_")`, with `import polars.selectors as cs`); always the
original column names. `rows=` takes a row index, a list of indices, a list of stub labels, a
Polars expression (`pl.col("x") > 0`) or, for Pandas, a function returning a boolean Series
(not a NumPy array or a list).

```python
import polars as pl
import polars.selectors as cs
from great_tables import GT, Theme, loc, style, md, html, vals
```

## Structure

| Method | Use |
|---|---|
| `GT(df, rowname_col="name", groupname_col="group", locale="de")` | Stub, row groups, locale |
| `tab_header(title=..., subtitle=...)` | Title and subtitle; `md("...")` or `html("...")` for markup |
| `tab_stubhead(label="Country")` | Header over the stub |
| `tab_spanner(label="Population", columns=[...])` | Label over a set of columns; `level=` stacks them |
| `tab_spanner_delim(delim="_")` | Spanners from column names like `pop_1996` |
| `tab_spanner_label_with(fn=str.title, spanners=None)` | Relabel spanners (ids kept) |
| `tab_source_note("Source: ...")` | Note under the table |
| `tab_footnote("...", locations=loc.body(columns="x", rows=[2]))` | Marked footnote on cells |
| `tab_stub_indent(rows=[1, 2], indent=2)` | Indent stub labels (sub-items) |
| `row_group_order(groups=["b", "a"])` | Order of row groups (a list of names) |
| `tab_stub(rowname_col=..., groupname_col=...)` | Set the stub after creating the GT |

## Columns

| Method | Use |
|---|---|
| `cols_label(x="Label", y=md("**Y**"))` or `cols_label({"x": "Label"})` | Column labels; units in `{...}` |
| `cols_label_with(fn=str.title)` | Label every column with a function |
| `cols_move(columns=[...], after="x")` | Reorder (`after=` can't be a stub or group column) |
| `cols_move_to_start(columns=[...])` | Also puts columns right after the stub |
| `cols_move_to_end(columns=[...])` | Reorder |
| `cols_reorder(columns=[...])` | Set the whole order |
| `cols_hide(columns=[...])`, `cols_unhide(columns=[...])` | Hide columns still used for styling |
| `cols_width({"name": "160px", "x": "80px"})` | Widths in px (or %) |
| `cols_align(align="center", columns=[...])` | `"left"`, `"center"`, `"right"` |
| `cols_align_decimal(columns=[...])` | Line numbers up on the decimal mark |
| `cols_label_rotate(columns=[...])` | Rotated labels for many narrow columns |
| `cols_merge(columns=["a", "b"], pattern="{0} ({1})")` | Merge into the first column; 0-based |
| `cols_merge_uncert("value", "unc")` | `value +/- unc` (plus-minus sign); value alone if unc missing |
| `cols_merge_range("lo", "hi")` | `lo-hi` with an en dash |
| `cols_merge_n_pct("n", "pct")` | `n (pct)`; format `pct` with `fmt_percent()` first |

## Formatting cells

All take `columns=` and `rows=`. Most take `decimals=`, `use_seps=`, `pattern="{x}"`,
`force_sign=`, `locale=`.

| Method | Use |
|---|---|
| `fmt_auto(columns=None, lg_num_pref="sci")` | Every numeric column, to suit its values; `"suf"` for 25M |
| `fmt_number(decimals=2, n_sigfig=None, compact=False, scale_by=1)` | Numbers |
| `fmt_integer(use_seps=True)` | Whole numbers; `use_seps=False` for years and IDs |
| `fmt_percent(decimals=1, scale_values=True)` | 0.12 -> 12.0%; `scale_values=False` if already in % |
| `fmt_currency(currency="USD", decimals=None, use_subunits=True, compact=False)` | Money |
| `fmt_scientific(decimals=2)`, `fmt_engineering(decimals=2)` | Very large or small values |
| `fmt_number_si(unit="g")` | SI prefixes: 1.2 kg |
| `fmt_partsper(to_units="ppm")` | Parts per thousand, million, ... |
| `fmt_bytes()` | File sizes |
| `fmt_fraction(accuracy=...)`, `fmt_roman()`, `fmt_index()` | Fractions, Roman numerals, letters |
| `fmt_date(date_style="day_m_year")` | Dates; see `date_style` values below |
| `fmt_time(time_style="h_m_p")`, `fmt_datetime(date_style=..., time_style=...)` | Times |
| `fmt_duration(input_units="seconds")` | Durations |
| `fmt_tf(tf_style="check-mark")` | Booleans as words or symbols |
| `fmt_chem()` | Chemical formulas and reactions: `"CH3O2"`, `"2 NO2 -> N2O4"` |
| `fmt_units()` | Units text: `"m s^-1"`, `"kg m^-3"` |
| `fmt_markdown()` | Cells written in Markdown |
| `fmt_flag(height="1em")` | Country flags from 2- or 3-letter codes |
| `fmt_icon(height="1em", fill_color=...)` | Font Awesome icon named by the cell's text |
| `fmt_image(path="img", height=20)` | Images: cells hold file names, found under `path` |
| `fmt_url(label=...)`, `fmt_email()` | Links |
| `fmt_nanoplot(columns="values", plot_type="line")` | Small plot from a list or `"1 2 3"` text per cell |
| `fmt(fns=lambda x: f"{x:.1f} kg")` | Any Python function of the cell value |

Some `date_style` values, for 2021-03-07: `"iso"` (2021-03-07), `"day_m_year"` (7 Mar 2021),
`"day_month_year"` (7 March 2021), `"m_day_year"` (Mar 7, 2021), `"month_day_year"`
(March 7, 2021), `"wd_m_day_year"` (Sun, Mar 7, 2021), `"yMMM"` (Mar 2021), `"yMMMM"`
(March 2021), `"MMMd"` (Mar 7), `"day_m"` (7 Mar), `"year_quarter"` (2021-Q1), `"yQQQ"`
(Q1 2021), `"year"` (2021), `"month"` (March), `"MMM"` (Mar).

There is no `"long"`, `"short"`, `"full"`, `"year_mon"`, `"mon_day"`, `"md"` or
`"month_day"`. `date_style` fixes the
order of the parts in every locale, so with a day-first locale (`"de"`, `"fr"`, ...) use a
day-first style (`"day_month_year"`, `"day_m_year"`, `"wday_day_month_year"`).

Locale: `GT(df, locale="de")`, or `locale=` on one `fmt_*` call, gives that locale's marks and
month names, for example `1.234,5` and `12,3%`.

Some `time_style` values: `"iso"` (14:35:00), `"iso-short"` (14:35), `"h_m_p"` (2:35 PM).

## Substitutions and text

| Method | Use |
|---|---|
| `sub_missing()` | Missing values (an em dash by default); otherwise they print `None` |
| `sub_zero(zero_text="nil")` | Zeros |
| `sub_small_vals(threshold=0.01)`, `sub_large_vals(threshold=1e12)` | `<0.01`-style text |
| `sub_values(values=[-99], replacement="n/a")` | Specific values |
| `text_case_match(("M", "Manual"), ("A", "Automatic"), locations=loc.body(columns="trsmn"))` | Recode displayed text |
| `text_replace(pattern=r"_", replacement=" ", locations=loc.body(columns="x"))` | Regex on displayed text |
| `text_transform(locations=loc.body(columns="x"), fn=str.upper)` | Function on displayed text |

## Summary rows

```python
GT(df, rowname_col="name", groupname_col="region").summary_rows(
    fns={"Total": pl.col("sales").sum(), "Mean": pl.col("sales").mean()},
    fmt=vals.fmt_integer,
    missing_text="\u2014",  # an em dash
)
GT(df).grand_summary_rows(fns={"Total": pl.col("sales").sum()}, fmt=vals.fmt_integer)
```

`groups=` takes a list of group names (all groups if left out; there is no `groups=True`).
`summary_rows(fns=...)` needs row groups (`groupname_col=`); for the whole table use
`grand_summary_rows(fns=...)`. There is no `columns=`: columns without an expression
are left empty (`missing_text`). With Pandas, use functions that return a Series by column:
`fns={"Total": lambda d: d[["sales"]].sum()}`. `fmt=` takes one function, used for every
summarized column; it is called with a list of values and must return a list of strings, as
the `vals` functions do. For a custom format wrap one:
`fmt=lambda x: vals.fmt_number(x, scale_by=1e-9, decimals=1, pattern="{x}B")` (4.0B).

## Styling

```python
gt.tab_style(
    style=[style.fill(color="#FFF3E0"), style.text(weight="bold")],
    locations=loc.body(columns="p99", rows=pl.col("p99") > 1000),
)
```

- `style.text(color=, size=, weight="bold", style="italic", align=, decorate=, transform=,
  whitespace="nowrap")`
- `style.fill(color=)`
- `style.borders(sides="bottom", color="#999999", style="solid", weight="2px")`
- `style.css(rule="...")`

Locations: `loc.body(columns=, rows=)`, `loc.stub(rows=)`, `loc.row_groups(rows=)`,
`loc.column_labels(columns=)`, `loc.spanner_labels(ids=["Spanner label"])` (a list),
`loc.stubhead()`, `loc.header()`, `loc.title()`, `loc.subtitle()`, `loc.summary(groups=,
columns=, rows=)`, `loc.grand_summary(columns=, rows=)`, `loc.footnotes()`,
`loc.source_notes()`.

`tab_style_body(style, columns=, values=, pattern=, fn=, targets="row")` styles cells by
their values, and with `targets="row"` their whole row.

`data_color(columns=, palette=, domain=[lo, hi], na_color=, reverse=, truncate=)`: colors cells
by value. `palette` is a list of colors (`["white", "#2E7D32"]`) or a ColorBrewer or viridis
name (`"Blues"`, `"Greens"`, `"RdBu"`, `"viridis"`). For a diverging scale give a 3-color
palette and a domain symmetric about the midpoint. Text color adapts to the fill.

## Options and themes

- `tab_options(...)`: many settings, for example `table_font_size="14px"`,
  `heading_title_font_size="18px"`, `heading_align="left"`, `column_labels_font_weight="bold"`,
  `data_row_padding="4px"`, `row_group_font_weight="bold"`, `source_notes_font_size="12px"`,
  `stub_font_weight="bold"`, `row_striping_background_color=`,
  `table_border_top_style="hidden"`. There is no `stub_width` (use `cols_width()` on the stub
  column).
- `opt_theme(Theme(font="Georgia", border="#9AA5B1"), mode="light")`: colors and fonts through a
  `Theme` (also `background=`, `foreground=`, `border_strong=`, `stripe=`, `accent=`, `font_size=`,
  and `dark=Theme(background="#101418")` for dark mode); `mode=` is `"auto"`, `"light"` or `"dark"`.
- `opt_stylize(style=1, color="gray")`: a preset theme (styles 1 to 6; colors "blue", "cyan",
  "pink", "green", "red", "gray").
- `opt_row_striping()`, `opt_align_table_header(align="left")`, `opt_all_caps()`,
  `opt_vertical_padding(scale=0.6)`, `opt_horizontal_padding(scale=1.5)`,
  `opt_table_outline()`, `opt_table_font(font=..., stack="humanist")`,
  `opt_footnote_marks(marks="letters")`.

## Output

| Method | Use |
|---|---|
| `gtsave("table.png", zoom=2, expand=5, max_size=None)` | A file: `.png`, `.jpg`, `.webp`, `.pdf` (Chrome); `.docx`, `.xlsx`, `.pptx`, `.rtf`, `.typ`, `.svg` (gridwell) |
| `as_image(format="png", max_size=None)` | A `TableImage`: `.data` (bytes), `.mime_type`, `.alt_text`, `.base64()`, `.save(path)`; `max_size=1568` for a model |
| `as_markdown(max_rows=None, group_style="row")` | GFM Markdown; `group_style="heading"` for a table per group |
| `as_text(width=None, color=None)` | Text for a terminal; `print(gt_tbl)` shows it |
| `describe()` | The table in a few sentences, for alt text |
| `show()` | In a notebook, a browser, or as text when an agent runs the code |
| `as_raw_html()`, `write_raw_html("table.html", make_page=True)` | HTML |
| `as_latex()` | LaTeX |

## From Markdown or a spec

`GT.from_markdown(text)` makes a GT of a Markdown table (as in a model's reply), and
`as_markdown(directives=True)` writes one that `from_markdown()` reads back as the same table.
`gt_tbl.to_spec()` writes the table as a spec (JSON), `GT.from_spec(spec, data=df)` makes it again,
and `spec_to_python(spec)` (from `great_tables`) writes it as Python code.

## Not in this version

a `row_labels` location (use `loc.stub()`), `tab_options(stub_width=)`, `fmt_icon(mapping=)`,
`gtsave(web_driver=)`, `summary_rows(columns=)`, `groups=True`, `date_style="long"`, a Series passed
as `rows=` (pass a function of the frame), imports from `great_tables._*`.
````

````markdown
# Worked examples

Complete scripts for common kinds of table. The data is made up and inline; in a real task,
load the data and do the same preparation. Each one shows the preparation upstream (in
Polars or Pandas) and then a single GT chain. The scripts are plain ASCII, so non-ASCII text is
written with escapes: an em dash is `"\u2014"` and a degree sign `"\u00b0"`.

## 1. A ranking (top N)

The rank is a narrow first column and the column the ranking is by is emphasized with a light
color scale. The titles are an ordinary column, not the stub: the stub is always leftmost, so a
stub would push the rank to the second place.

```python
import polars as pl
from great_tables import GT

sales = pl.DataFrame(
    {
        "title": [
            "The Long Field",
            "Night Ferry",
            "Salt and Iron",
            "A Quiet Census",
            "Winter Orchard",
            "Glass Harbor",
            "The Cartographer",
            "Small Hours",
        ],
        "author": [
            "M. Okafor",
            "L. Brandt",
            "R. Sato",
            "E. Lindqvist",
            "J. Moreau",
            "K. Ahmed",
            "P. Novak",
            "S. Rivera",
        ],
        "copies": [48210, 41875, 39020, 35110, 30260, 28840, 27315, 26990],
        "copies_prev": [40100, 44200, 21050, 35900, 29000, None, 25010, 27600],
    }
)

top = (
    sales.sort("copies", descending=True)
    .head(6)
    .with_columns(
        rank=pl.int_range(1, pl.len() + 1),
        change=pl.col("copies") / pl.col("copies_prev") - 1,
    )
    .select("rank", "title", "author", "copies", "change")
)

gt_tbl = (
    GT(top)
    .tab_header(title="Best-selling novels of 2025", subtitle="Top 6 by copies sold")
    .cols_label(rank="#", title="Title", author="Author", copies="Copies sold", change="vs. 2024")
    .fmt_integer(columns="copies")
    .fmt_percent(columns="change", decimals=1, force_sign=True)
    .sub_missing(missing_text="\u2014")
    .data_color(columns="copies", palette=["white", "#9ECAE1"], domain=[0, 50000])
    .cols_width({"rank": "36px"})
    .tab_source_note("A dash marks a title not published in 2024.")
)
gt_tbl.gtsave("table.png")
```

## 2. A grouped summary with subtotals and a total

Rows are grouped by a column of the data; each group gets a subtotal row and the table a grand
total. Money is formatted the same way in the body and in the summary rows.

```python
import polars as pl
from great_tables import GT, vals

spend = pl.DataFrame(
    {
        "region": ["North", "North", "North", "South", "South", "West", "West"],
        "office": ["Leeds", "York", "Durham", "Bristol", "Exeter", "Cardiff", "Swansea"],
        "q1": [182000, 95500, 61200, 154300, 70100, 120900, 58300],
        "q2": [176500, 99800, 63400, 160200, 68800, 118400, 60900],
    }
)
spend = spend.with_columns(total=pl.col("q1") + pl.col("q2"))

gt_tbl = (
    GT(spend, rowname_col="office", groupname_col="region")
    .tab_header(title="Office spending, first half of 2025", subtitle="British pounds")
    .tab_stubhead(label="Office")
    .tab_spanner(label="Quarter", columns=["q1", "q2"])
    .cols_label(q1="Q1", q2="Q2", total="Half-year")
    .fmt_currency(columns=["q1", "q2", "total"], currency="GBP", decimals=0)
    .summary_rows(
        fns={"Subtotal": pl.col("q1", "q2", "total").sum()},
        fmt=lambda x: vals.fmt_currency(x, currency="GBP", decimals=0),
    )
    .grand_summary_rows(
        fns={"Total": pl.col("q1", "q2", "total").sum()},
        fmt=lambda x: vals.fmt_currency(x, currency="GBP", decimals=0),
    )
    .tab_options(row_group_font_weight="bold")
)
gt_tbl.gtsave("table.png")
```

## 3. Values by year, from long data

Long data is pivoted upstream so that each year is a column; the years sit under a spanner and
keep their plain labels. The change column uses a diverging scale centered on zero.

```python
import polars as pl
from great_tables import GT

long = pl.DataFrame(
    {
        "city": ["Avondale"] * 3 + ["Brookfield"] * 3 + ["Cedar Falls"] * 3 + ["Dunmore"] * 3,
        "year": [2000, 2010, 2020] * 4,
        "population": [
            52310,
            58920,
            66105,
            120450,
            118300,
            113920,
            8740,
            9915,
            12480,
            30500,
            30210,
            30880,
        ],
    }
)

wide = (
    long.pivot(on="year", index="city", values="population")
    .rename({"2000": "y2000", "2010": "y2010", "2020": "y2020"})
    .with_columns(change=pl.col("y2020") / pl.col("y2000") - 1)
    .sort("change", descending=True)
)

gt_tbl = (
    GT(wide, rowname_col="city")
    .tab_header(title="Population of four towns", subtitle="Census counts, 2000 to 2020")
    .tab_stubhead(label="Town")
    .tab_spanner(label="Population", columns=["y2000", "y2010", "y2020"])
    .cols_label(y2000="2000", y2010="2010", y2020="2020", change="Change, 2000-20")
    .fmt_integer(columns=["y2000", "y2010", "y2020"])
    .fmt_percent(columns="change", decimals=1, force_sign=True)
    .data_color(columns="change", palette=["#D6604D", "white", "#4393C3"], domain=[-0.5, 0.5])
)
gt_tbl.gtsave("table.png")
```

## 4. Measurements with uncertainties, units and formulas

Each value is shown with its uncertainty, to the uncertainty's decimals. The units are in the
column labels, the formulas are typeset, and a missing uncertainty is explained in a footnote.

```python
import polars as pl
from great_tables import GT, loc

liquids = pl.DataFrame(
    {
        "name": ["Water", "Ethanol", "Glycerol", "Acetone", "Hexane"],
        "formula": ["H2O", "C2H5OH", "C3H8O3", "C3H6O", "C6H14"],
        "density": [0.99705, 0.78509, 1.2580, 0.7845, 0.6548],
        "density_u": [0.00002, 0.00005, 0.0012, 0.0004, None],
        "viscosity": [0.890, 1.074, 934.0, 0.306, 0.300],
    }
)

gt_tbl = (
    GT(liquids, rowname_col="name")
    .tab_header(title="Properties of common liquids", subtitle="At 25 \u00b0C and 1 atm")
    .tab_stubhead(label="Liquid")
    .cols_label(
        formula="Formula",
        density="Density ({{g cm^-3}})",
        viscosity="Viscosity ({{mPa s}})",
    )
    .fmt_chem(columns="formula")
    .fmt_number(columns="density", rows=[0, 1], decimals=5)
    .fmt_number(columns="density_u", rows=[0, 1], decimals=5)
    .fmt_number(columns=["density", "density_u"], rows=[2, 3, 4], decimals=4)
    .cols_merge_uncert(col_val="density", col_uncert="density_u")
    .fmt_number(columns="viscosity", n_sigfig=3)
    .tab_footnote(
        "No uncertainty reported.",
        locations=loc.body(columns="density", rows=[4]),
    )
    .tab_source_note("Values are illustrative.")
)
gt_tbl.gtsave("table.png")
```

## 5. Flagging rows that cross a threshold (Pandas)

The flag is styling plus a note saying what it means. With Pandas, `rows=` takes a function
that returns a boolean Series. Codes in the data are expanded before display.

```python
import pandas as pd
from great_tables import GT, loc, style

latency = pd.DataFrame(
    {
        "endpoint": ["/login", "/search", "/upload", "/feed", "/profile"],
        "method": ["P", "G", "P", "G", "G"],
        "p50_ms": [48, 120, 310, 95, 40],
        "p99_ms": [410, 1380, 2950, 870, 260],
        "requests": [182340, 95210, 12880, 240115, 66020],
    }
)
latency["method"] = latency["method"].map({"G": "GET", "P": "POST"})
latency = latency.sort_values("p99_ms", ascending=False)

slow = lambda d: d["p99_ms"] > 1000

gt_tbl = (
    GT(latency, rowname_col="endpoint")
    .tab_header(title="API latency, last 7 days")
    .tab_stubhead(label="Endpoint")
    .cols_label(method="Method", p50_ms="Median (ms)", p99_ms="p99 (ms)", requests="Requests")
    .fmt_integer(columns=["p50_ms", "p99_ms", "requests"])
    .cols_align(align="center", columns="method")
    .tab_style(
        style=[style.fill(color="#FDE0DD"), style.text(weight="bold")],
        locations=loc.body(columns="p99_ms", rows=slow),
    )
    .tab_source_note("Highlighted: p99 latency above 1,000 ms.")
)
gt_tbl.gtsave("table.png")
```

## 6. Dates and missing values

Dates are formatted for reading, a missing reading is a dash, and the stub labels are short
so that no row wraps.

```python
import datetime as dt
import polars as pl
from great_tables import GT

days = pl.DataFrame(
    {
        "date": [dt.date(2025, 7, d) for d in range(1, 8)],
        "t_max": [24.1, 26.3, None, 29.8, 27.2, 22.5, 21.9],
        "t_min": [13.0, 14.2, 15.1, 17.4, 16.0, 12.8, 11.5],
        "rain_mm": [0.0, 0.0, 4.2, 12.6, 0.4, 0.0, 1.8],
    }
)

gt_tbl = (
    GT(days, rowname_col="date")
    .tab_header(title="Weather at Kew, first week of July 2025")
    .tab_stubhead(label="Day")
    .tab_spanner(label="Temperature ({{degC}})", columns=["t_max", "t_min"])
    .cols_label(t_max="High", t_min="Low", rain_mm="Rain (mm)")
    .fmt_date(columns="date", date_style="wd_m_day_year")
    .fmt_number(columns=["t_max", "t_min", "rain_mm"], decimals=1)
    .sub_missing(missing_text="\u2014")
    .tab_source_note("A dash marks a missing reading.")
)
gt_tbl.gtsave("table.png")
```

## 7. A localized table

`GT(df, locale="de")` sets the decimal and thousands marks, month names and currency style for
every `fmt_*` call. The labels are written in the same language, and the date style is a
day-first one, since `date_style` fixes the order of the parts.

```python
import datetime as dt
import polars as pl
from great_tables import GT

stores = pl.DataFrame(
    {
        "store": ["Berlin Mitte", "Hamburg Altona", "K\u00f6ln Ehrenfeld", "Leipzig Zentrum"],
        "opened": [
            dt.date(2012, 4, 2),
            dt.date(2015, 9, 14),
            dt.date(2019, 6, 1),
            dt.date(2021, 11, 20),
        ],
        "revenue": [1284530.5, 963210.0, 712045.25, 455980.0],
        "margin": [0.184, 0.162, 0.141, 0.097],
    }
).sort("revenue", descending=True)

gt_tbl = (
    GT(stores, rowname_col="store", locale="de")
    .tab_header(title="Umsatz nach Filiale", subtitle="Gesch\u00e4ftsjahr 2025")
    .tab_stubhead(label="Filiale")
    .cols_label(opened="Er\u00f6ffnet", revenue="Umsatz", margin="Marge")
    .fmt_date(columns="opened", date_style="day_month_year")
    .fmt_currency(columns="revenue", currency="EUR", decimals=0)
    .fmt_percent(columns="margin", decimals=1)
    .tab_source_note("Umsatz ohne Mehrwertsteuer.")
)
gt_tbl.gtsave("table.png")
```
````
