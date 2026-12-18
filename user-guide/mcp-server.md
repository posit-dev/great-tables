# The MCP Server

An agent that doesn't run Python (as in a chat app) can still make great tables, with the
**Great Tables** MCP server. [MCP](https://modelcontextprotocol.io), the Model Context Protocol, is
how an agent's app (its client) gives it tools from elsewhere. The server's tools take a spec, the
JSON description of a table from the [previous page](tables-for-agents.md), and draw the
table. The agent sees what it made, as an image, and can fix it before it shows the table
to you, or saves it as a file.

The server also suits a coding agent that can run Python, when you'd rather it didn't run code to
make a table, or when it should see each table it makes without being asked to.

# Installing the Server

The server comes with **Great Tables**, with the `mcp` extra:

```bash
pip install "great_tables[mcp]"
```

That gives the `great-tables-mcp` command, which a client starts (it talks to the client on its
standard input and output, so there's nothing to run yourself). With
[uv](https://docs.astral.sh/uv/), a client can start the server without installing anything first,
with `uvx --from "great_tables[mcp]" great-tables-mcp`.

Two more things widen what the server can do:

* **A browser, for images and PDFs.** The server draws a table's image with a headless Chrome
  (through nokap), so it needs Chrome or Chromium on the machine. Without one, `nokap install-chrome` (or `uvx nokap install-chrome`) downloads Chrome's headless shell for it.
* **gridwell, for documents (and images without a browser).** To save tables as Word, Excel,
  PowerPoint, RTF, Typst, or SVG files, install the `gridwell` extra too: `pip install "great_tables[mcp,gridwell]"`. With it, a PNG image is drawn by gridwell when no browser
  starts, and the image's diagnostics say so (its layout and fonts can differ from the
  browser's). JPEG, WebP, and PDF files still need the browser.

# Adding It to a Client

Each client has its own way to add a server, but all of them need the same thing: the command that
starts it. In Claude Code, that's one command:

```bash
claude mcp add great-tables -- uvx --from "great_tables[mcp]" great-tables-mcp
```

For Claude Desktop, add the server to `claude_desktop_config.json` (Settings, then Developer, then
Edit Config). On macOS, Claude Desktop starts servers in the root directory (`/`), where the
server uses no files, so give it a directory for the files it reads and writes with
`--allow-files`:

```json
{
  "mcpServers": {
    "great-tables": {
      "command": "uvx",
      "args": [
        "--from", "great_tables[mcp]", "great-tables-mcp",
        "--allow-files", "/Users/me/Documents/tables"
      ]
    }
  }
}
```

(If Claude Desktop can't find `uvx`, give its full path, as `which uvx` prints it.) In VS Code,
add it to the workspace's `.vscode/mcp.json`:

```json
{
  "servers": {
    "great-tables": {
      "type": "stdio",
      "command": "uvx",
      "args": ["--from", "great_tables[mcp]", "great-tables-mcp"]
    }
  }
}
```

And for Codex, to `~/.codex/config.toml`:

```toml
[mcp_servers.great-tables]
command = "uvx"
args = ["--from", "great_tables[mcp]", "great-tables-mcp"]
```

With **Great Tables** installed in an environment of your own, the command is `great-tables-mcp`
(or `python -m great_tables.mcp`) with no arguments, run with that environment's Python. Other
clients (Cursor, Goose, and the rest) take the same command and arguments, in their own settings.

# What the Server Has

The server's tools make tables, check specs, and save files:

*\[Rich HTML output --- view on the documentation site\]*

The agent can read more as resources: `great-tables://methods` lists the GT methods that a spec can
call, `great-tables://methods/{name}` has a method's documentation, `great-tables://datasets` has
the datasets a spec can name (with their columns), `great-tables://themes` has the premade looks of
[opt\_stylize()](../reference/GT.opt_stylize.md#great_tables.GT.opt_stylize), and `great-tables://spec/schema` is the spec's whole JSON Schema (about 140
KB, so the [spec\_schema](../reference/spec_schema.md#great_tables.spec_schema) tool, which gives only the methods asked for, is the better way to read
it).

The server serves the three **Great Tables** skills from the previous page too, for clients that
read skills from a server. Its instructions point the agent at the two it needs: the
great-tables-mcp skill, on writing specs and using these tools, and the great-tables skill, on
making a good table. Its `make_table` prompt asks for a table (from a file, or from data you
describe) with those skills in mind.

# Writing a Spec

A spec is the Python API written as data. Here's one an agent might give `render_table`:

```{.python .cell-code}
spec = {
    "spec": "great_tables/1",
    "data": {
        "columns": {
            "region": ["West", "North", "South", "East"],
            "sales": [66210.75, 18450.5, 12980.0, 355.25],
            "change": [0.087, 0.042, -0.013, 0.0],
        }
    },
    "gt": {"rowname_col": "region"},
    "calls": [
        ["tab_header", {"title": "Sales by Region", "subtitle": {"md": "Fourth quarter, *2026*"}}],
        ["tab_stubhead", {"label": "Region"}],
        ["cols_label", {"cases": {"sales": "Sales (USD)", "change": "Change"}}],
        ["fmt_currency", {"columns": "sales", "decimals": 0}],
        ["fmt_percent", {"columns": "change", "decimals": 1, "force_sign": True}],
        [
            "tab_style",
            {
                "style": {"text": {"weight": "bold"}},
                "locations": {"body": {"rows": {"top_n": ["sales", 1]}}},
            },
        ],
        ["tab_source_note", {"source_note": "Source: The sales ledger, December 2026."}],
    ],
}
```

The server calls [fmt\_auto()](../reference/GT.fmt_auto.md#great_tables.GT.fmt_auto) before the spec's calls (unless the tool is given
`auto_format=false`), so that every numeric column is formatted, and a column the spec formats
itself gets the spec's format instead. (`markdown_to_table` doesn't, since the values of a Markdown
table are formatted already.) In Python, that's this table:

```{.python .cell-code}
GT.from_spec({**spec, "calls": [["fmt_auto", {}], *spec["calls"]]})
```

*\[Rich HTML output --- view on the documentation site\]*

Each call is a GT method and its arguments, named as they are in Python. Markdown text is
`{"md": ...}`, a location is its name with its arguments (`{"body": {"columns": ..., "rows": ...}}`), and rows can be picked by their values, as with `{"top_n": ["sales", 1]}` here, or
`{"where": ["sales", ">", 10000]}`. The [from\_spec()](../reference/GT.from_spec.md#great_tables.GT.from_spec) reference page has the whole format.

A spec can't compute anything (filter, sort, or summarize the data), so the agent works out the rows
the table shows and gives them in the spec, or names a file whose rows are already the table. The
methods that take Python functions, like [summary\_rows()](../reference/GT.summary_rows.md#great_tables.GT.summary_rows) and [fmt()](../reference/GT.fmt.md#great_tables.GT.fmt), can't be called
from a spec. When the agent gets a spec wrong, the tool's error says which part of it is wrong
(like `calls[5][1].locations.body.rows`), so the agent can fix that part and try again.

# What a Tool Gives Back

By default, `render_table`, `table_from_file`, and `markdown_to_table` give the agent three things:
the table as an image, the table as Markdown, and the table in words (its alternative text). The
image is what the agent checks the table with, and the Markdown is for an agent that can't see
images, and for putting the table in its reply. With `output=`, a tool gives the table as
`"markdown"`, `"text"`, or `"html"` instead, with no image.

What *you* see of a tool's result depends on the client. Clients that support
[MCP Apps](https://modelcontextprotocol.io/extensions/apps) (Claude, Claude Desktop, ChatGPT, VS
Code, and Cursor among them) show the table in the chat, as it looks on a web page. Others show the
image, or show the result only to the agent, which then puts the table's Markdown in its reply, or
saves the table as a file with `export_table` and says where it is.

# Files and the Network

The server reads and writes files only in the directories it's allowed to use. Those are, in turn:

1.  the directories given with `--allow-files` (which can be given more than once), or else
2.  the client's roots (the directories it lists for its servers, as a project's folder), or else
3.  the directory the server was started in, unless that's the root of a drive.

A spec's data can be a file (`{"path": "sales.csv"}`), and a relative path is in the first of the
directories. `export_table` overwrites a file that's already there.

The browser that draws images loads nothing from the web, so an image or a Google Font that a table
links to is left out (the tool says so, in its diagnostics). Start the server with
`--allow-network` to let the browser load them.

# Limits and Safety

The server is made to draw tables from specs that a model wrote, so it doesn't trust them:

* A spec can't run code, and it can't put HTML or CSS in the table. Its Markdown text can't have
  raw HTML either.
* It reads and writes files only in the directories above, and loads nothing from the web unless
  it's started with `--allow-network`.
* `export_table` is the only tool that changes anything (it writes files); the others only read.

A table shows at most 50 rows of its data, with a source note saying how many there are. That's
plenty for a table that people read, and a longer one usually needs summarizing more than showing.
A tool's `max_rows=` shows more (up to 1,000). `export_table` writes all of the rows. An image is
at most 1,568 pixels on its longest side (the size that vision models scale images down to), and
the `max_size=` of `render_table` changes that (from 100 to 8,000 pixels).

# When Something's Wrong

The `doctor` tool says what the server can do: the versions of Python and of the packages it uses,
whether a browser was found (and whether it drew a test table), the directories it may use, and
whether the network is allowed. Ask the agent to run it when images fail or files can't be found.

To try the server without an agent, the
[MCP Inspector](https://github.com/modelcontextprotocol/inspector) lists its tools and calls them,
with the arguments you give:

```bash
npx @modelcontextprotocol/inspector uvx --from "great_tables[mcp]" great-tables-mcp
```

The [Glossary](glossary.md) that follows defines the terms used throughout this guide.
