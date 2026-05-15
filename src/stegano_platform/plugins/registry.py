from __future__ import annotations

from importlib import import_module
from types import ModuleType
from typing import Any, Dict, Type

from stegano_platform.algorithms.base import StegoAlgorithmPlugin


class PluginRegistry:
    def __init__(self) -> None:
        self._algorithms: Dict[str, Type[StegoAlgorithmPlugin]] = {}

    def register(self, plugin_cls: Type[StegoAlgorithmPlugin]) -> None:
        self._algorithms[plugin_cls.name] = plugin_cls

    def get(self, name: str) -> Type[StegoAlgorithmPlugin] | None:
        return self._algorithms.get(name)

    def all(self) -> dict[str, Type[StegoAlgorithmPlugin]]:
        return dict(self._algorithms)

    def discover(self, package_name: str) -> None:
        module = import_module(package_name)
        for attribute in dir(module):
            candidate = getattr(module, attribute)
            if isinstance(candidate, type) and issubclass(candidate, StegoAlgorithmPlugin) and candidate is not StegoAlgorithmPlugin:
                self.register(candidate)
