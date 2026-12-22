from __future__ import annotations

import importlib
import sys
from abc import ABCMeta
from typing import ClassVar


class MissingClass:
    """Represent a class that can't be found."""


def _load_class(mod_name: str, cls_name: str, strict: bool):
    try:
        mod = importlib.import_module(mod_name)
        return getattr(mod, cls_name)
    except AttributeError:
        if strict:
            raise
        return MissingClass


class AbstractBackend(metaclass=ABCMeta):
    _backends: ClassVar[list[tuple[str, str]]]
    _strict: bool = True

    @classmethod
    def __init_subclass__(cls):
        if not hasattr(cls, "_backends"):
            cls._backends = []

    @classmethod
    def __subclasshook__(cls, subclass):
        for mod_name, cls_name in cls._backends:
            if mod_name not in sys.modules:
                # module isn't loaded, so it can't be the subclass
                # we don't want to import the module to explicitly run the check
                # so skip here.
                continue
            else:
                parent_candidate = _load_class(mod_name, cls_name, cls._strict)
                if issubclass(subclass, parent_candidate):
                    return True

        return NotImplemented
