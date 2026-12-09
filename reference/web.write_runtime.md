# web.write\_runtime()

Write the runtime's files, for an app to serve.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/web.py#L121-L181)

```python
web.write_runtime(directory)
```

The runtime that makes interactive tables interactive is two files, `gti.js` and `gti.css`,
written to `directory` (made if it isn't there) for an app to serve as static files (as a
Flask app serves its `static` folder, or Django its static files), and linked to by
[`runtime_tags(url=)`](web.runtime_tags.md#great_tables.web.runtime_tags). Write them again with each new
version of Great Tables (as when the app starts, or is built), as a table needs the runtime of
its own version.

The [*Using the Table in a Page an App
Makes*](../user-guide/gti-in-python-and-apps.md#using-the-table-in-a-page-an-app-makes) section
of the **User Guide** has a Flask app that writes the files to the folder it serves as
`/static/`.

## Parameters

::: {.definition-list}

* `directory: str | Path`
  - The directory to write the files to.

:::

## Returns

::: {.definition-list}

* `list[Path]`
  - The files written.

:::

## Examples

The files are written to the directory given (here, a temporary one), and their paths are
returned.

```{.python .cell-code}
import tempfile
from great_tables.web import write_runtime

paths = write_runtime(tempfile.mkdtemp())

[path.name for path in paths]
```

```
['gti.js', 'gti.css']
```

A Flask app can write them to its `static/gti` folder when it starts, so that the files are
always of the Great Tables version it runs with, and link to them with
`runtime_tags(url="/static/gti/")` (as the example of [runtime\_tags()](web.runtime_tags.md#great_tables.web.runtime_tags) does).

```python
from pathlib import Path
from flask import Flask
from great_tables.web import write_runtime

app = Flask(__name__)
write_runtime(Path(app.static_folder) / "gti")
```
