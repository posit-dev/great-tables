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
| `cols_label(x="Label", y=md("**Y**"))` or `cols_label({"x": "Label"})` | Column labels; units in `{{...}}` |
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
