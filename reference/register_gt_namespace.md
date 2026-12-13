# register\_gt\_namespace()

Register a class of add-on methods as a namespace on [GT](GT.md#great_tables.GT) tables.

Usage

[Source](https://github.com/posit-dev/great-tables/blob/main/great_tables/_namespaces.py#L42-L154)

```python
register_gt_namespace(name)
```

Add-on functions that take a table and return one are put in a chain of methods with
[`pipe()`](GT.pipe.md#great_tables.GT.pipe). A package of them (or a set that a team uses for all of its
tables) can be gathered in a class instead, and the class registered under a name. Each table
then has the class's methods under that name, so they're called like the built-in methods:
`gt_tbl.name.method(...)`, rather than `gt_tbl.pipe(method, ...)`.

The class takes a table when it's created, and its methods return tables (made with the table's
methods, which each return a new table), so the chain goes on after them. Since the methods are
under the namespace's name, they can't stand in for the built-in methods of the same name, or
for those of another namespace.

## Parameters

::: {.definition-list}

* `name: str`
  - The name that the methods are under. It must be a valid Python identifier, and it can't be
    the name of a [GT](GT.md#great_tables.GT) (or [GTI](GTI.md#great_tables.GTI)) attribute. Names starting with `_` or `i_` (the prefix of the
    methods of interactive tables) are kept for **Great Tables** itself.

:::

## Returns

::: {.definition-list}

* `Callable[[type], type]`
  - A class decorator, which registers the class and returns it unchanged.

:::

## Raises

::: {.definition-list}

* `ValueError`
  - If the name can't be used, or a different class is registered under it. Registering a class
    of the same name and module again (as when a notebook cell is run twice) replaces it.
* `TypeError`
  - If the decorator is given something that isn't a class.

:::

## Notes

A package registers its namespace when it's imported, so the namespace is there on every table
once the package has been imported. The namespace is added to [GT](GT.md#great_tables.GT) at run time, so notebooks and
the REPL can complete its name, but a type checker doesn't know of it. For code that's type
checked, the class can be used on its own, as `MyClass(gt_tbl).method(...)`.

## Examples

Let's gather two add-ons for the [towny](data.towny.md#great_tables.data.towny) dataset in a class, and register it as the [towny](data.towny.md#great_tables.data.towny)
namespace. Its `highlight()` method fills the body cells of some columns, and its `fmt_areas()`
method formats the land areas with a unit.

```{.python .cell-code}
from great_tables import GT, data, loc, register_gt_namespace, style


@register_gt_namespace("towny")
class TownyAddOns:
    def __init__(self, gt: GT):
        self._gt = gt

    def highlight(self, columns: str | list[str], color: str = "lightblue") -> GT:
        return self._gt.tab_style(
            style=style.fill(color=color), locations=loc.body(columns=columns)
        )

    def fmt_areas(self) -> GT:
        return self._gt.fmt_number(columns="land_area_km2", decimals=1, pattern="{x} km²")
```

Every table now has these methods under [towny](data.towny.md#great_tables.data.towny), and the chain goes on after each of them.

```{.python .cell-code}
towny_mini = data.pl.towny.head(5).select("name", "land_area_km2", "density_2021")

(
    GT(towny_mini, rowname_col="name")
    .towny.fmt_areas()
    .towny.highlight(columns="density_2021")
    .tab_header(title="Five Ontario municipalities")
)
```

*\[Rich HTML output --- view on the documentation site\]*
