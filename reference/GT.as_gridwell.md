# GT.as_gridwell()

Output a GT object as gridwell IR.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_gridwell.py#L59-L117)

``` python
GT.as_gridwell()
```

Each output format has its own way of describing a table, and a table made for one of them (like HTML) can't simply be turned into another (like a Word document). Instead, a table can be described once, as its parts, their text and their styles, in a form that each format's renderer reads. The [as_gridwell()](../reference/GT.as_gridwell.md#great_tables.GT.as_gridwell) method outputs a GT object as such a description: the IR of [gridwell](https://github.com/rich-iannone/gridwell), a JSON document that gridwell renders to HTML, LaTeX, Typst, RTF, SVG, Word, Excel, PowerPoint and other formats.

The IR is IR 1.0, and the same table always gives the same JSON, so it can be stored, compared or sent elsewhere to be rendered. It has the table as Great Tables builds it for HTML (with the cells formatted and the columns merged), along with the styles from [`tab_style()`](../reference/GT.tab_style.md#great_tables.GT.tab_style) and the table's options. Great Tables doesn't need gridwell to write it.

Most of the time, [`gtsave()`](../reference/GT.gtsave.md#great_tables.GT.gtsave) is simpler: it writes the IR and has gridwell render it to a file, in one step. The User Guide has more on this in [Saving as Word, Excel, PowerPoint, Typst, and SVG](../user-guide/exporting-and-saving.md#saving-documents).

> **Warning**
>
> [as_gridwell()](../reference/GT.as_gridwell.md#great_tables.GT.as_gridwell) is still experimental, until gridwell's IR 1.0 is frozen.

## Returns

`str`  
The table's gridwell IR, as a JSON string.

## Examples

The IR is a JSON string. Here it's read back with `json.loads()`, to see the parts of the table it describes, and the header's title.

``` python
import json
from great_tables import GT, exibble

gt_tbl = GT(exibble[["num", "char"]].head(3)).tab_header(title="A small table")

ir = json.loads(gt_tbl.as_gridwell())

list(ir), ir["header"]["title"]
```

    (['ir_version',
      'config',
      'styles',
      'header',
      'column_spec',
      'table',
      'footer',
      'extensions'],
     {'content': [{'type': 'text', 'value': 'A small table'}], 'style_id': None})

gridwell reads the IR and renders it (here, as Typst). To save a table to one of gridwell's formats in one step, use [`gtsave()`](../reference/GT.gtsave.md#great_tables.GT.gtsave) with that format's file extension.

``` python
from great_tables import GT, exibble
import gridwell

ir = GT(exibble).as_gridwell()
gridwell.parse_ir(ir).render_typst()
```
