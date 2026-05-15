"""Stegano Platform package."""

__version__ = "0.1.0"

from .core.config import AppConfig
from .cli import app

__all__ = ["AppConfig", "app"]
