#!/usr/bin/env bash
# The local gate. CI runs exactly this script (.github/workflows/ci.yml).
set -euo pipefail
cd "$(dirname "$0")/.."

echo "== ruff check"
ruff check .
echo "== ruff format --check"
ruff format --check .
echo "== byte-compile plugins"
# plugins/ is absent until the first plugin lands; compile what exists.
targets=(tests); [ -d plugins ] && targets+=(plugins)
python -m compileall -q "${targets[@]}"
echo "== pytest"
python -m pytest -q
