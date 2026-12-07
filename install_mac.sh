#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
[[ "$(uname -s)" == Darwin ]] || { echo "This installer requires macOS."; exit 1; }
major="$(sw_vers -productVersion | cut -d. -f1)"
[[ "$major" -ge 14 ]] || { echo "macOS 14 or later is required."; exit 1; }
python_bin="${ROUTER_PYTHON:-python3}"
"$python_bin" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 12) else 1)' ||
  { echo "Python 3.12 or later is required. Install it from python.org, or set ROUTER_PYTHON to its executable."; exit 1; }
"$python_bin" -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python - <<'PYTHON'
from src.collectors.base import database
from src.paths import history_path

path = history_path()
with database(path):
    pass
print(f"History database: {path}")
PYTHON
[[ "${ROUTER_NO_LAUNCH:-0}" == 1 ]] || ./Launch_AI_Optimizer.command
