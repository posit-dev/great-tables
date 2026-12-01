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
