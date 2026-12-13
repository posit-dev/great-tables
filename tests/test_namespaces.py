from __future__ import annotations

from collections.abc import Iterator

import polars as pl
import pytest

from great_tables import GT, GTI, loc, register_gt_namespace, style
from great_tables._namespaces import _NAMESPACES


@pytest.fixture(autouse=True)
def unregister() -> Iterator[None]:
    # Remove the namespaces that a test registers, so they don't reach other tests
    before = set(_NAMESPACES)
    yield
    for name in set(_NAMESPACES) - before:
        delattr(GT, name)
        del _NAMESPACES[name]


@pytest.fixture
def gt() -> GT:
    return GT(pl.DataFrame({"x": [1.5, 2.25], "y": ["a", "b"]}), id="tbl")


def register_addons():
    @register_gt_namespace("addons")
    class AddOns:
        """Some add-ons."""

        def __init__(self, gt: GT):
            self._gt = gt

        def fmt_x(self, decimals: int = 1) -> GT:
            return self._gt.fmt_number(columns="x", decimals=decimals)

        def fill_y(self) -> GT:
            return self._gt.tab_style(style=style.fill("red"), locations=loc.body(columns="y"))

    return AddOns


def test_register_gt_namespace_methods_chain(gt: GT):
    register_addons()

    res = gt.addons.fmt_x(decimals=2).addons.fill_y()
    expected = gt.fmt_number(columns="x", decimals=2).tab_style(
        style=style.fill("red"), locations=loc.body(columns="y")
    )

    assert isinstance(res, GT)
    assert res.as_raw_html() == expected.as_raw_html()
    assert res.tab_header(title="T")._heading.title == "T"
    # The table the namespace was made from is as it was
    assert "1.50" not in gt.as_raw_html()


def test_register_gt_namespace_returns_class(gt: GT):
    AddOns = register_addons()

    assert isinstance(AddOns, type)
    assert GT.addons is AddOns  # type: ignore[attr-defined]
    assert GT.addons.__doc__ == "Some add-ons."  # type: ignore[attr-defined]
    assert "addons" in dir(gt)
    # The class can be used on its own
    assert AddOns(gt).fmt_x().as_raw_html() == gt.addons.fmt_x().as_raw_html()


def test_register_gt_namespace_on_gti():
    register_addons()

    res = GTI(pl.DataFrame({"x": [1.5], "y": ["a"]})).addons.fmt_x()

    assert isinstance(res, GTI)


def test_register_gt_namespace_again_replaces_same_class(gt: GT):
    register_addons()
    # Like a notebook cell that's run again
    AddOns = register_addons()

    assert GT.addons is AddOns  # type: ignore[attr-defined]


def test_register_gt_namespace_different_class_raises():
    register_addons()

    with pytest.raises(
        ValueError, match=r"`addons` namespace is already registered, for `.+\.AddOns`"
    ):

        @register_gt_namespace("addons")
        class Other:
            def __init__(self, gt: GT):
                self._gt = gt


@pytest.mark.parametrize("name", ["fmt_number", "pipe", "show", "as_raw_html", "from_gt"])
def test_register_gt_namespace_attribute_name_raises(name: str):
    with pytest.raises(ValueError, match=f"`{name}` is already an attribute of `GT` tables"):
        register_gt_namespace(name)


@pytest.mark.parametrize("name", ["_mine", "__init__", "i_mine"])
def test_register_gt_namespace_reserved_name_raises(name: str):
    with pytest.raises(ValueError, match="kept for Great Tables"):
        register_gt_namespace(name)


@pytest.mark.parametrize("name", ["", "my-addons", "1st", "class", 3])
def test_register_gt_namespace_invalid_name_raises(name: object):
    with pytest.raises(ValueError, match="must be a valid Python identifier"):
        register_gt_namespace(name)  # type: ignore[arg-type]


def test_register_gt_namespace_not_a_class_raises():
    with pytest.raises(TypeError, match="registers a class .+, not function values"):
        register_gt_namespace("addons")(lambda gt: gt)  # type: ignore[arg-type]

    assert "addons" not in _NAMESPACES
