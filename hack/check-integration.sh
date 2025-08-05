#!/bin/sh

set -e

export PYTHONPATH="src:tests:$PYTHONPATH"
debugdir="tests/debug"
rm -rf "$debugdir"

echo "Checking integration..."
echo "===> Running integration tests <==="
uv run pytest tests/integration
