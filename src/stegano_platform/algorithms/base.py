from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class StegoAlgorithmPlugin(ABC):
    name: str
    carrier_type: str

    @abstractmethod
    def embed(self, carrier: Any, payload: bytes, **kwargs: Any) -> Any:
        raise NotImplementedError

    @abstractmethod
    def extract(self, carrier: Any, **kwargs: Any) -> bytes:
        raise NotImplementedError
