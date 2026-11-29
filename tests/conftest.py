"""Shared helpers: load a plugin file as a module without Open WebUI installed."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

ROOT = Path(__file__).resolve().parent.parent
PLUGINS = ROOT / "plugins"


def load_plugin(folder: str) -> ModuleType:
    """Import plugins/<folder>/<folder with underscores>.py as a fresh module."""
    path = PLUGINS / folder / f"{folder.replace('-', '_')}.py"
    name = f"plugin_{folder.replace('-', '_')}"
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader, path
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module
