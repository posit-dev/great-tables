from __future__ import annotations

import keyword
from typing import TYPE_CHECKING, Any, Generic, TypeVar, cast, overload

if TYPE_CHECKING:
    from collections.abc import Callable

    from .gt import GT


NS = TypeVar("NS")

# The registered namespaces, by name
_NAMESPACES: dict[str, type[Any]] = {}


class _Namespace(Generic[NS]):
    """The attribute on `GT` that gives a table's namespace (and the namespace's class on `GT`)."""

    def __init__(self, ns: type[NS]):
        self._ns = ns

    @overload
    def __get__(self, instance: None, owner: type[GT]) -> type[NS]: ...

    @overload
    def __get__(self, instance: GT, owner: type[GT]) -> NS: ...

    def __get__(self, instance: GT | None, owner: type[GT]) -> NS | type[NS]:
        # On the class (as with `help(GT.name)`), the namespace's class and its docs
        if instance is None:
            return self._ns
        # (The class takes the table when it's created)
        return cast("Callable[[GT], NS]", self._ns)(instance)


def _qualified_name(cls: type[Any]) -> str:
    return f"{cls.__module__}.{cls.__qualname__}"


def register_gt_namespace(name: str) -> Callable[[type[NS]], type[NS]]:
    """
    Register a class of add-on methods as a namespace on `GT` tables.

    Add-on functions that take a table and return one are put in a chain of methods with
    [`pipe()`](`great_tables.GT.pipe`). A package of them (or a set that a team uses for all of its
    tables) can be gathered in a class instead, and the class registered under a name. Each table
    then has the class's methods under that name, so they're called like the built-in methods:
    `gt_tbl.name.method(...)`, rather than `gt_tbl.pipe(method, ...)`.

    The class takes a table when it's created, and its methods return tables (made with the table's
    methods, which each return a new table), so the chain goes on after them. Since the methods are
    under the namespace's name, they can't stand in for the built-in methods of the same name, or
    for those of another namespace.

    Parameters
    ----------
    name
        The name that the methods are under. It must be a valid Python identifier, and it can't be
        the name of a `GT` (or `GTI`) attribute. Names starting with `_` or `i_` (the prefix of the
        methods of interactive tables) are kept for **Great Tables** itself.

    Returns
    -------
    Callable[[type], type]
        A class decorator, which registers the class and returns it unchanged.

    Raises
    ------
    ValueError
        If the name can't be used, or a different class is registered under it. Registering a class
        of the same name and module again (as when a notebook cell is run twice) replaces it.
    TypeError
        If the decorator is given something that isn't a class.

    Notes
    -----
    A package registers its namespace when it's imported, so the namespace is there on every table
    once the package has been imported. The namespace is added to `GT` at run time, so notebooks and
    the REPL can complete its name, but a type checker doesn't know of it. For code that's type
    checked, the class can be used on its own, as `MyClass(gt_tbl).method(...)`.

    Examples
    --------
    Let's gather two add-ons for the `towny` dataset in a class, and register it as the `towny`
    namespace. Its `highlight()` method fills the body cells of some columns, and its `fmt_areas()`
    method formats the land areas with a unit.

    ```{python}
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

    Every table now has these methods under `towny`, and the chain goes on after each of them.

    ```{python}
    towny_mini = data.pl.towny.head(5).select("name", "land_area_km2", "density_2021")

    (
        GT(towny_mini, rowname_col="name")
        .towny.fmt_areas()
        .towny.highlight(columns="density_2021")
        .tab_header(title="Five Ontario municipalities")
    )
    ```
    """
    from .gt import GT
    from .gti import GTI

    if not isinstance(name, str) or not name.isidentifier() or keyword.iskeyword(name):
        raise ValueError(f"A namespace's name must be a valid Python identifier, not {name!r}.")
    if name.startswith(("_", "i_")):
        raise ValueError(
            f"Names starting with `_` or `i_` are kept for Great Tables, so `{name}` can't be the "
            "name of a namespace."
        )
    # (`GTI` has all of `GT`'s attributes, along with those of interactive tables)
    if name not in _NAMESPACES and hasattr(GTI, name):
        raise ValueError(
            f"`{name}` is already an attribute of `GT` tables, so it can't be the name of a "
            "namespace."
        )

    def decorator(ns: type[NS]) -> type[NS]:
        if not isinstance(ns, type):
            raise TypeError(
                "`register_gt_namespace()` registers a class (that takes a table when it's "
                f"created), not {type(ns).__name__} values."
            )
        registered = _NAMESPACES.get(name)
        if registered is not None and _qualified_name(registered) != _qualified_name(ns):
            raise ValueError(
                f"The `{name}` namespace is already registered, for "
                f"`{_qualified_name(registered)}`."
            )
        setattr(GT, name, _Namespace(ns))
        _NAMESPACES[name] = ns
        return ns

    return decorator
