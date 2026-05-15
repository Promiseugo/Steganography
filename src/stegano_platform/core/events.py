from __future__ import annotations

from collections import defaultdict
from typing import Any, Callable, DefaultDict, List


class EventBus:
    def __init__(self) -> None:
        self._listeners: DefaultDict[str, List[Callable[..., Any]]] = defaultdict(list)

    def subscribe(self, event_name: str, callback: Callable[..., Any]) -> None:
        self._listeners[event_name].append(callback)

    def publish(self, event_name: str, *args: Any, **kwargs: Any) -> None:
        for callback in self._listeners.get(event_name, []):
            callback(*args, **kwargs)
