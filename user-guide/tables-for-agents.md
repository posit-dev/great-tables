# Tables for Agents

More and more tables are made by agents: a coding agent such as Claude Code or Codex that writes
and runs Python for someone, or a chat app whose model answers with a table. An agent works in
text, but the people it makes a table for read it in many places: in a chat, in a terminal, in a
notebook, in a document, or as an image. **Great Tables** gives an agent the same table in each of
those forms, a way to look at the table before it's handed over, and a way to make a GT table from
the Markdown table that a model writes.

This page is about agents that run Python. An agent that can't (as in a chat app) can make the same
tables with the [Great Tables MCP server](mcp-server.md), which is on the next page, or,
in an app built with chatlas, with [a table tool](#a-table-tool-for-a-chat-app).

# The Table a Model Reads, and the Table People See

A model reads a table as text, and the text it reads best for the fewest tokens is Markdown.
[as\_markdown()](../reference/GT.as_markdown.md#great_tables.GT.as_markdown) writes the table as a GitHub Flavored Markdown table, with the title above
it, the spanners joined into the column labels, and the notes after it, so that nothing the table
says is lost. Here's a table an agent might make to answer a question about Ontario's largest
municipalities. It doesn't know the data well, so [fmt\_auto()](../reference/GT.fmt_auto.md#great_tables.GT.fmt_auto) formats each column to suit
its values:

```{.python .cell-code}
from great_tables import GT, data

towns = (
    data.pl.towny.select("name", "population_2021", "density_2021", "pop_change_2016_2021_pct")
    .sort("population_2021", descending=True)
    .head(5)
)

gt_tbl = (
    GT(towns, rowname_col="name")
    .tab_header(title="Ontario's Largest Municipalities", subtitle="By population, 2021")
    .tab_stubhead(label="Municipality")
    .cols_label(
        population_2021="Population",
        density_2021="Density (per km²)",
        pop_change_2016_2021_pct="Change since 2016",
    )
    .fmt_auto()
    .tab_source_note("Source: Statistics Canada, via the towny dataset.")
)

print(gt_tbl.as_markdown())
```

```
**Ontario's Largest Municipalities**

*By population, 2021*

| Municipality | Population | Density (per km²) | Change since 2016 |
| :----------- | ---------: | ----------------: | ----------------: |
| Toronto      |    3 × 10⁶ |          4,427.75 |             0.023 |
| Ottawa       |    1 × 10⁶ |            364.91 |             0.089 |
| Mississauga  |    717,961 |          2,452.56 |            −0.005 |
| Brampton     |    656,480 |          2,468.99 |             0.106 |
| Hamilton     |    569,353 |            509.12 |              0.06 |

Source: Statistics Canada, via the towny dataset.
```

The Markdown costs a little more than the bare pipe table that a model would write for the same
cells (from a fifth to a half more, for the title, the notes, and the padding that lines up the
columns), and much less than the other forms. The same table drawn as text with box-drawing lines
costs up to twice as much as the bare pipe table, and its HTML costs from 16 to 120 times as much,
since most of it is CSS. So an agent that reads its own tables should read their Markdown, and keep
the other forms for where the table goes:

*\[Rich HTML output --- view on the documentation site\]*

[Exporting and Saving Tables](exporting-and-saving.md) has the options of each of these. In
Markdown and in text, the table's colors, fills, and fonts are gone (bold, italics, and links are
kept), so a table that marks something with a color should say in a note what the color marks.

# When an Agent Runs the Code

A coding agent runs Python in a terminal of its own, where no one is looking at a browser. For that,
[show()](../reference/GT.show.md#great_tables.GT.show) prints the table as text, as `print(gt_tbl)` does, when it finds that Claude Code or
Codex is running the code (from the environment variables they set), or when the output isn't a
terminal. In a notebook it still shows the table in the cell's output, and in a terminal of your
own, in a browser. The `GT_SHOW_TARGET` environment variable sets where [show()](../reference/GT.show.md#great_tables.GT.show) goes instead
(`notebook`, `browser`, or [text](../reference/style.text.md#great_tables.style.text)), for an agent that isn't detected.

The text is drawn by gridwell (`pip install "great_tables[gridwell]"`), which also writes the Word,
Excel, and PowerPoint files that people ask an agent for. Without it, the text is the Markdown.

# Looking at the Table Before Handing It Over

A table can be right in every value and still read badly: a label that wraps, a column of numbers
that aren't formatted the way they should be, or a highlight with no note to say what it means. An
agent should look at a table as its reader will, and fix what it sees, before it says the table is
done. The table above, printed as the agent would see it in a terminal, has two such problems:

```{.python .cell-code}
print(gt_tbl)
```

```
Ontario's Largest Municipalities
By population, 2021
┌──────────────┬────────────┬───────────────────┬───────────────────┐
│ Municipality │ Population │ Density (per km²) │ Change since 2016 │
├──────────────┼────────────┼───────────────────┼───────────────────┤
│ Toronto      │    3 × 10⁶ │          4,427.75 │             0.023 │
│ Ottawa       │    1 × 10⁶ │            364.91 │             0.089 │
│ Mississauga  │    717,961 │          2,452.56 │            −0.005 │
│ Brampton     │    656,480 │          2,468.99 │             0.106 │
│ Hamilton     │    569,353 │            509.12 │             0.06  │
└──────────────┴────────────┴───────────────────┴───────────────────┘
  Source: Statistics Canada, via the towny dataset.
```

The populations of Toronto and Ottawa are in scientific notation ([fmt\_auto()](../reference/GT.fmt_auto.md#great_tables.GT.fmt_auto) puts values of
a million or more that way), and the changes are fractions rather than percentages. A format of the
agent's own replaces the one that [fmt\_auto()](../reference/GT.fmt_auto.md#great_tables.GT.fmt_auto) chose:

```{.python .cell-code}
gt_tbl = gt_tbl.fmt_integer(columns="population_2021").fmt_percent(
    columns="pop_change_2016_2021_pct", decimals=1, force_sign=True
)

print(gt_tbl)
```

```
Ontario's Largest Municipalities
By population, 2021
┌──────────────┬────────────┬───────────────────┬───────────────────┐
│ Municipality │ Population │ Density (per km²) │ Change since 2016 │
├──────────────┼────────────┼───────────────────┼───────────────────┤
│ Toronto      │  2,794,356 │          4,427.75 │             +2.3% │
│ Ottawa       │  1,017,449 │            364.91 │             +8.9% │
│ Mississauga  │    717,961 │          2,452.56 │             −0.5% │
│ Brampton     │    656,480 │          2,468.99 │            +10.6% │
│ Hamilton     │    569,353 │            509.12 │             +6.0% │
└──────────────┴────────────┴───────────────────┴───────────────────┘
  Source: Statistics Canada, via the towny dataset.
```

Text shows the values, the labels, and the layout. What only an image shows are the widths, the
wrapping, the colors, and the fonts, so an agent that can look at images (as Claude Code can) should
save the table as a PNG and look at it:

```python
gt_tbl.gtsave("check.png")
```

An app that has a model can send it the image instead, with [as\_image()](../reference/GT.as_image.md#great_tables.GT.as_image), which gives the
image's bytes with no file. At `zoom=1`, the image costs about as many tokens as the table's
Markdown, or fewer. Both methods draw the table with a headless Chrome, so they need Chrome or
Chromium on the machine. Where there's none, or where a sandbox stops full Chrome from starting (as
the ones that coding agents run in on macOS can), `nokap install-chrome` downloads Chrome's
headless shell, which starts there. Where no browser can run at all, a PNG is drawn by gridwell
instead, once it's installed (`pip install "great_tables[gridwell]"`): its layout and fonts can
differ from the browser's, so [gtsave()](../reference/GT.gtsave.md#great_tables.GT.gtsave) warns and [as\_image()](../reference/GT.as_image.md#great_tables.GT.as_image) says so in the image's
`diagnostics`.

An agent that can't read images can still be told what's in the table, in words, with
[describe()](../reference/GT.describe.md#great_tables.GT.describe). That's the image's alternative text, too:

```{.python .cell-code}
gt_tbl.describe()
```

```
"Ontario's Largest Municipalities. By population, 2021. A table with 5 rows and 3 columns: Population, Density (per km²), and Change since 2016. The rows are labeled by Municipality."
```

# Reading a Model's Markdown

The other way around, a model writes a table in Markdown, in a reply. [from\_markdown()](../reference/GT.from_markdown.md#great_tables.GT.from_markdown) makes
it a GT table, with its cells as the data (a column of numbers holds numbers), its columns\'
alignment, and the bold, italics, and links in its cells, so that an app can show the model's table
as a great table, or save it as a file:

```{.python .cell-code}
reply = """\
The two plans compare like this:

| Plan | Price | Storage |
|:-----|------:|--------:|
| Free |     0 |    5 GB |
| Pro  |    12 |  100 GB |

Both plans can be canceled at any time.
"""

GT.from_markdown(reply).tab_header(title="Our Plans").fmt_currency(columns="Price", decimals=0)
```

*\[Rich HTML output --- view on the documentation site\]*

A model can say more about its table than a Markdown table can hold (a title, spanners, row groups,
or footnotes) by writing a `<!-- gt: -->` directive before it: a comment holding the GT methods
to call, which isn't shown when the Markdown is rendered. The [from\_markdown()](../reference/GT.from_markdown.md#great_tables.GT.from_markdown) reference page
has what a directive can have, and the great-tables-markdown skill (below) teaches a model to
write one.

A reply streams in a few words at a time, and a table in it is drawn by most chat apps as it grows.
To swap the table for a GT table once it's done, find the tables with multimark's
`extract_tables()` (which comes with **Great Tables**): with `partial=True`, each one says whether
it's `complete`, which it is once something after it starts.

```{.python .cell-code}
from multimark import extract_tables

so_far = reply[:110]

[table.complete for table in extract_tables(so_far, partial=True)]
```

```
[False]
```

```{.python .cell-code}
tables = extract_tables(reply, partial=True)

[table.complete for table in tables]
```

```
[True]
```

A table that `extract_tables()` found can be given to [GT.from\_markdown()](../reference/GT.from_markdown.md#great_tables.GT.from_markdown) as it is. When the reply
is done, read it once more without `partial=True`. That finds the table at its very end, which
`partial=True` can't call complete (nothing comes after it), and leaves out what only started like
a table (a row with no line under it).

In a [shinychat](https://posit-dev.github.io/shinychat/) app, [gt\_tables()](../reference/shinychat.gt_tables.md#great_tables.shinychat.gt_tables) does all of
this. Give it the model's stream and the chat, and the reply streams in as before, with each table
swapped for a GT table once it's done:

```python
import chatlas
from shinychat.express import Chat

from great_tables.shinychat import gt_tables

client = chatlas.ChatAnthropic()

chat = Chat(id="chat")
chat.ui()

@chat.on_user_submit
async def _(user_input: str):
    stream = await client.stream_async(user_input, content="all")
    await chat.append_message_stream(gt_tables(stream, chat))
```

It needs `pip install "great_tables[shinychat]"`, and Polars or Pandas for the tables\' data. A
table's `<!-- gt: -->` directive is read too, and `fn=` is given each GT table to style it (as
with `fn=lambda gt: gt.opt_stylize(style=2)`). A table that can't be made into a GT table, or one
in a list or a quote, is left as the model wrote it.

# Tables as Data: Specs

A model can describe a table without writing code, as a spec: JSON that gives the table's data,
the arguments for [GT()](../reference/GT.md#great_tables.GT), and the GT methods to call on it, in order. A spec suits a tool that a
model calls to make a table, or a table kept in a file. [from\_spec()](../reference/GT.from_spec.md#great_tables.GT.from_spec) makes the table:

```{.python .cell-code}
spec = {
    "spec": "great_tables/1",
    "data": {
        "columns": {
            "region": ["West", "North", "South"],
            "sales": [66210.75, 18450.5, 12980.0],
        }
    },
    "gt": {"rowname_col": "region"},
    "calls": [
        ["tab_header", {"title": "Sales by Region"}],
        ["cols_label", {"cases": {"sales": "Sales (USD)"}}],
        ["fmt_currency", {"columns": "sales", "decimals": 0}],
    ],
}

GT.from_spec(spec)
```

*\[Rich HTML output --- view on the documentation site\]*

A spec can't run code, and by default it can't put HTML or CSS in the table or read files, so a
table can be made safely from a spec that a model wrote. One that can't be followed raises an error
that says which part of it is wrong, and what was likely meant, so that the model can fix it:

```{.python .cell-code}
bad_spec = {**spec, "calls": [["fmt_curency", {"columns": "sales"}]]}

try:
    GT.from_spec(bad_spec)
except ValueError as e:
    print(e)
```

```
The spec's `calls[0][0]` has an unknown method: 'fmt_curency'. Did you mean 'fmt_currency'? It can be any GT method that builds a table, like `tab_header()` or `fmt_number()`.
```

Every table can be written as a spec with [to\_spec()](../reference/GT.to_spec.md#great_tables.GT.to_spec) (to give a model a table to change),
[spec\_to\_python()](../reference/spec_to_python.md#great_tables.spec_to_python) writes a spec as the Python code that makes its table (for someone who wants
the code), and [spec\_schema()](../reference/spec_schema.md#great_tables.spec_schema) gives the JSON Schema of a spec that calls the methods you name,
for a tool's input. The [Table Specs](../reference/index.md#table-specs) reference has the rest.

# A Table Tool for a Chat App

A chat app that talks to a model with [chatlas](https://posit-dev.github.io/chatlas/) can give
the model a tool that makes tables from specs. [table\_tool()](../reference/chatlas.table_tool.md#great_tables.chatlas.table_tool) makes it (with
`pip install "great_tables[chatlas]"`), and the tool's description tells the model how to write a
spec. Give the tool the app's data, as DataFrames by name, and a spec names one with
`{"dataset": name}`:

```python
import chatlas
from great_tables.chatlas import table_tool

chat = chatlas.ChatAnthropic()
chat.register_tool(table_tool(data={"towns": towns}))

chat.chat("Make a table of these towns, with their populations and densities.")
```

The tool's description lists the datasets (their names, numbers of rows, and columns\' types), and
the model sees no more of the data than the tables it makes show. A spec can't filter, sort, or add
to a dataset's rows, though, so give the tool the data as its tables should show it. The model is
given each table back to check: as an image (drawn with Chrome, by nokap), with the table as
Markdown and in words. With `output="markdown"`, it's given only the Markdown, which needs no
browser. A spec with a mistake comes back as an error that says what to fix, and the model tries
again. The tool never reads a file, and the browser that draws a table loads nothing the table
links to.

In a [shinychat](https://posit-dev.github.io/shinychat/) app, the person sees the table itself, in
the tool's result. The app streams the chat with `content="all"`, so that the results are shown:

```python
from shiny.express import ui
from shinychat.express import Chat

chat = Chat(id="chat")
chat.ui()

@chat.on_user_submit
async def _(user_input: str):
    stream = await client.stream_async(user_input, content="all")
    await chat.append_message_stream(stream)
```

Here `client` is the chatlas chat that the tool is registered with. In a chat that can't show a
tool's result (one in a terminal, say), `table_tool(display=False)` tells the model that the person
doesn't see the table, so that it gives the table in its reply.

# Skills

A skill is a set of instructions that an agent reads when a task calls for it. **Great Tables** has
three:

*\[Rich HTML output --- view on the documentation site\]*

They're published with this site, and the [`skills`](https://github.com/vercel-labs/skills) tool
installs them for most agents (Claude Code, Codex, Cursor, and others):

```bash
npx skills add https://posit-dev.github.io/great-tables/
```

The site's [Skills](https://posit-dev.github.io/great-tables/skills.html) page has each one to read
or download. The MCP server serves the same skills, at the same version as the **Great Tables** it
runs, so an agent that uses the server has them already.

The next page, [The MCP Server](mcp-server.md), sets up the server, for agents that make
tables without running Python.
