# Introduction

The **Great Tables** package is all about making it simple to produce nice-looking display tables.
Display tables? Well yes, we are trying to distinguish between data tables (i.e., DataFrames) and
those tables you'd find in a web page, a journal article, or in a magazine. Such tables can likewise
be called presentation tables, summary tables, or just tables really. Here are some examples, ripped
straight from the web:

::: {}

![](../assets/tables_from_the_web.png){.img-fluid fig-alt="A collage of display tables taken from web pages, articles, and magazines."}

A collage of display tables taken from web pages, articles, and magazines.

:::

Display tables exist because raw DataFrames are working artifacts, not communication tools. When you
share findings with colleagues, stakeholders, or readers, the formatting of your table directly
affects how well your message lands. Good structure and styling reduce cognitive load, draw
attention to what matters, and help your audience reach the right conclusions faster. A well-built
table is an act of respect for your reader's time.

We can think of display tables as output only, where we'd not want to use them as input ever again.
Other features include annotations, table element styling, and text transformations that serve to
communicate the subject matter more clearly.

# Let's Install

The installation really couldn't be much easier. Use this:

```bash
pip install great_tables
```

Once installed, you are ready to build your first table.

Great Tables makes tables from Pandas and Polars DataFrames and PyArrow Tables, and installs
[Narwhals](https://narwhals-dev.github.io/narwhals/) to work with them. It doesn't install the
DataFrame libraries themselves. These are the oldest versions it supports:

| Library  | Minimum version |
| -------- | --------------- |
| Narwhals | 2.11.0          |
| Pandas   | 2.1.0           |
| Polars   | 0.20.31         |
| PyArrow  | 14.0.0          |

An interactive table ([GTI](../reference/GTI.md#great_tables.GTI)) of a Polars LazyFrame needs Polars 1.20, or Polars 1.30 if it's
given an `order_by=`. With Pandas 2, the Narwhals code that an interactive table exports for a
negated text filter needs Narwhals 2.25.

# A Basic Table using **Great Tables**

Let's use a subset of the [countrypops](../reference/data.countrypops.md#great_tables.data.countrypops) dataset available within `great_tables.data`, keeping the
ten most populous countries in 2025:

```{.python .cell-code}
import polars as pl
from great_tables import GT, data

countries_mini = (
    data.pl.countrypops.filter(pl.col("year") == 2025)
    .sort("population", descending=True)
    .head(10)
    .select("country_name", "population")
)
```

The `countries_mini` data is a simple **Polars** DataFrame with 2 columns and that'll serve as a
great start. Speaking of which, the main entry point into the **Great Tables** API is the [GT](../reference/GT.md#great_tables.GT) class.
Let's use that to make a presentable table:

```{.python .cell-code}
# Create a display table showing the ten most populous countries
gt_tbl = GT(countries_mini)

# Show the output table
gt_tbl
```

*\[Rich HTML output --- view on the documentation site\]*

That doesn't look too bad! Sure, it's basic but we really didn't ask for much. We did receive
a proper table with column labels and the data. Even this minimal output is an improvement over a raw
DataFrame: you get proper HTML rendering, consistent spacing, and a clean visual structure that works
in notebooks, reports, and web pages alike. But the real power of Great Tables comes from layering on
the structural components described next. Oftentimes, you'll want a bit more: a **Table Header**, a
**Stub**, and sometimes *source notes* in the **Table Footer** component.

`<i class="callout-icon"></i>`{=html}

Note

Typically we use Great Tables in a notebook environment or within a Quarto document. Tables won't
print to the console, but using the [show()](../reference/GT.show.md#great_tables.GT.show) method on a table object while in the console will
open the HTML table in your default browser. See
[Supported Environments](supported-environments.md) for how tables look in each place you
might use them.

# **Polars**, **Pandas**, and **PyArrow** support

[GT](../reference/GT.md#great_tables.GT) accepts **Polars** and **Pandas** DataFrames, as well as **PyArrow** tables, and none of these
libraries is a hard requirement: install whichever one you already use. Supporting several backends
matters because teams often have mixed workflows, and you shouldn't have to rewrite your table code
just because a project uses a different DataFrame library. This User Guide mostly uses **Polars**,
but the table-building code is the same whichever DataFrame you start from.

A **Polars** DataFrame can also be turned into a table through its `DataFrame.style` property:

```{.python .cell-code}
# Approach 1: call GT ----
GT(countries_mini)

# Approach 2: Polars style property ----
countries_mini.style
```

*\[Rich HTML output --- view on the documentation site\]*

`<i class="callout-icon"></i>`{=html}

Note

The `polars.DataFrame.style` property is currently considered
[unstable](https://docs.pola.rs/api/python/stable/reference/dataframe/style.html#polars.DataFrame.style),
and may change in the future. Using [GT](../reference/GT.md#great_tables.GT) on a **Polars** DataFrame will always work.

What `.style` gives you is a [GT](../reference/GT.md#great_tables.GT) table, so anything you'd do to a [GT](../reference/GT.md#great_tables.GT) table can follow it. That
includes making it interactive: [GTI.from\_gt()](../reference/GTI.from_gt.md#great_tables.GTI.from_gt) turns it into a [GTI](../reference/GTI.md#great_tables.GTI) table, which readers can sort,
search, and page through (see [Interactive Tables](interactive-tables.md)).

```{.python .cell-code}
from great_tables import GTI

GTI.from_gt(countries_mini.style.fmt_integer(columns="population"))
```

*\[Rich HTML output --- view on the documentation site\]*

## **Narwhals** DataFrames

[GT](../reference/GT.md#great_tables.GT) and [GTI](../reference/GTI.md#great_tables.GTI) also accept a DataFrame wrapped with [Narwhals](https://narwhals-dev.github.io/narwhals/),
so a library that works with Narwhals can hand its frames to **Great Tables** as they are. The table is
the same as the one made from the DataFrame it wraps:

```{.python .cell-code}
import narwhals as nw
from great_tables import loc, style

GT(nw.from_native(countries_mini)).tab_style(
    style=style.fill(color="lightyellow"),
    locations=loc.body(rows=lambda df: df["population"] > 300_000_000),
)
```

*\[Rich HTML output --- view on the documentation site\]*

With a Narwhals DataFrame:

* functions you pass (to select rows, to compute a style, or to make summary rows) get the Narwhals
  DataFrame, so write them with the Narwhals API;
* **Narwhals** expressions and selectors (`nw.col(...)`, `ncs.numeric()`) work, as with any other
  DataFrame (see [Column Selection](column-selection.md) and
  [Row Selection](row-selection.md));
* **Polars** expressions and selectors (`pl.col(...)`, `cs.numeric()`) need a **Polars** DataFrame;
* a Narwhals LazyFrame isn't supported: call `.collect()` on it first.

**Great Tables** is tested with Narwhals DataFrames of **Pandas**, **Polars**, and **PyArrow**. Other
DataFrame libraries that Narwhals supports should work too, but aren't tested.

# Some Beautiful Examples

In the following pages we'll use **Great Tables** to turn DataFrames into beautiful tables, like the
ones below.

`<details class="code-fold">
<summary>`{=html}Show the Code`</summary>`{=html}

```{.python .cell-code}

import polars as pl
from great_tables import GT, data, md

countries_mini = (
    data.pl.countrypops.filter(pl.col("year") == 2025)
    .sort("population", descending=True)
    .head(10)
    .select("country_name", "population")
)

(
    GT(countries_mini, rowname_col="country_name")
    .tab_header(
        title="The World's Most Populous Countries",
        subtitle="The top ten in 2025 are presented"
    )
    .fmt_integer(columns="population")
    .tab_source_note(
        source_note="Total population counts all residents regardless of legal status or citizenship."
    )
    .tab_source_note(
        source_note=md("Source: [The World Bank](https://data.worldbank.org/indicator/SP.POP.TOTL).")
    )
    .tab_stubhead(label="country")
)
```

*\[Rich HTML output --- view on the documentation site\]*

`<details class="code-fold">
<summary>`{=html}Show the Code`</summary>`{=html}

```{.python .cell-code}

from great_tables import GT, data, html

gibraltar_m = data.pl.gibraltar.head(10).select(
    "date", "time", "temp", "humidity", "wind_speed", "pressure"
)

gt_gibraltar = (
    GT(gibraltar_m)
    .tab_header(
        title="Weather at Gibraltar Airport",
        subtitle="Observations from the early hours of May 1, 2023",
    )
    .tab_spanner(label="Observed", columns=["date", "time"])
    .tab_spanner(label="Measurement", columns=["temp", "humidity", "wind_speed", "pressure"])
    .fmt_percent(columns="humidity", decimals=0)
    .cols_label(
        date="Date",
        time="Time",
        temp=html("Temp,<br>&deg;C"),
        humidity="Humidity",
        wind_speed=html("Wind,<br>m/s"),
        pressure=html("Pressure,<br>hPa"),
    )
)

gt_gibraltar
```

*\[Rich HTML output --- view on the documentation site\]*

These examples show just a glimpse of what's possible with **Great Tables**. The rest of this User
Guide will walk you through each capability in detail, from structuring your table with headers,
stubs, and column labels, to formatting values, adding visual styles, and embedding nanoplots
directly in your cells.

# The Anatomy of a Table

Every table produced by **Great Tables** is composed of a set of structural components.
Understanding these components and how they relate to each other is key to building effective
presentation tables.

The **Great Tables** package makes it relatively easy to add components so that the resulting output
table better conveys the information you want to present. These table components work well together
and the possible variations in arrangement can handle even the most demanding table presentation
needs. The previous output table we showed had only two components: the **Column Labels** and the
**Table Body**. The next few examples will show all of the other table parts that are available.

This is the way the main parts of a table (and their subparts) fit together:

::: {}

![](../assets/gt_parts_of_a_table.svg){.img-fluid fig-alt="A diagram of the parts of a table: the Table Header, the Stub and Stub Head, the Column Labels, the Table Body, and the Table Footer."}

A diagram of the parts of a table: the Table Header, the Stub and Stub Head, the Column Labels, the Table Body, and the Table Footer.

:::

The following list describes each major component of a **Great Tables** output, ordered from top to
bottom:

* the **Table Header** (optional, with a **title** and possibly a **subtitle**)
* the **Stub** and the **Stub Head** (optional, contains *row labels*, optionally within
  *row groups* having *row group labels*)
* the **Column Labels** (contains *column labels*, optionally under *spanner labels*)
* the **Table Body** (contains *columns* and *rows* of *cells*)
* the **Table Footer** (optional, possibly with one or more **source notes**)

Not every table needs every component. A simple table may only require column labels and a body, and
that is perfectly fine. The components listed above are opt-in: you add whichever ones help your
reader understand the data, and leave the rest out. A title might be essential for a published
report but unnecessary in an exploratory notebook. Source notes matter when provenance is important
but can be skipped for internal dashboards. Let the context guide your choices.

Each of these parts is covered in detail throughout the rest of this User Guide. The pages that
follow will show you how to add a header and footer, create a stub with row labels and groupings,
organize your column labels with spanners, format cell values, and apply styling to any part of the
table. The next page, [Working with Datasets](datasets.md), introduces the datasets that come
with the package, which the examples in this guide use.
