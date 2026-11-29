"""Rules every plugin folder keeps (CONTRIBUTING.md, "Rules a plugin keeps").

Open WebUI reads a plugin's module docstring as `key: value` lines. These tests read it
the same way, so a header that Open WebUI would misread fails here first.
"""

from __future__ import annotations

import ast
import re

import pytest
from conftest import PLUGINS

REQUIRED_KEYS = (
    "title",
    "author",
    "version",
    "required_open_webui_version",
    "license",
    "description",
)
VERSION = re.compile(r"^\d+\.\d+\.\d+$")


def plugin_folders() -> list[str]:
    if not PLUGINS.is_dir():
        return []
    return sorted(p.name for p in PLUGINS.iterdir() if p.is_dir() and not p.name.startswith("."))


def header(source: str) -> dict[str, str]:
    doc = ast.get_docstring(ast.parse(source)) or ""
    fields = {}
    for line in doc.splitlines():
        key, sep, value = line.partition(":")
        if sep and re.fullmatch(r"[a-z_]+", key.strip()):
            fields[key.strip()] = value.strip()
    return fields


@pytest.mark.parametrize("folder", plugin_folders())
def test_folder_name_is_kebab_case(folder):
    assert re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", folder)


@pytest.mark.parametrize("folder", plugin_folders())
def test_folder_has_readme_and_one_plugin_file(folder):
    path = PLUGINS / folder
    assert (path / "README.md").is_file(), f"{folder}: README.md missing"
    py = sorted(p.name for p in path.glob("*.py"))
    assert py == [f"{folder.replace('-', '_')}.py"], f"{folder}: expected one plugin file, got {py}"


@pytest.mark.parametrize("folder", plugin_folders())
def test_header_carries_required_keys(folder):
    source = (PLUGINS / folder / f"{folder.replace('-', '_')}.py").read_text(encoding="utf-8")
    fields = header(source)
    missing = [k for k in REQUIRED_KEYS if not fields.get(k)]
    assert not missing, f"{folder}: header is missing {missing}"
    assert VERSION.match(fields["version"]), fields["version"]
    assert VERSION.match(fields["required_open_webui_version"]), fields[
        "required_open_webui_version"
    ]
    assert fields["license"] == "MIT"


@pytest.mark.parametrize("folder", plugin_folders())
def test_readme_names_the_tested_version(folder):
    source = (PLUGINS / folder / f"{folder.replace('-', '_')}.py").read_text(encoding="utf-8")
    required = header(source)["required_open_webui_version"]
    readme = (PLUGINS / folder / "README.md").read_text(encoding="utf-8")
    assert required in readme, f"{folder}: README does not mention v{required}"


def test_header_parser_reads_open_webui_style():
    source = '"""\ntitle: Example\nversion: 0.1.0\nurl: https://example.com/a:b\n"""\n'
    assert header(source) == {
        "title": "Example",
        "version": "0.1.0",
        "url": "https://example.com/a:b",
    }
