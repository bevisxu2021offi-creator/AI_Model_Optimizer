#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
id="$(id -u)"
key="local.ai-optimizer.sync"
plist="$HOME/Library/LaunchAgents/$key.plist"
case "${1:-}" in
  enable)
    [[ -x .venv/bin/python ]] || { echo "Install first."; exit 1; }
    mkdir -p "$HOME/Library/LaunchAgents"
    .venv/bin/python - "$plist" "$PWD" <<'PY'
import os
import plistlib
import sys
from pathlib import Path

dest, root = map(Path, sys.argv[1:])
with dest.open("wb") as file:
    plistlib.dump({
        "Label": "local.ai-optimizer.sync",
        "ProgramArguments": [str(root / ".venv/bin/python"), "-m", "src.collectors"],
        "WorkingDirectory": str(root),
        "StartInterval": 300,
        "RunAtLoad": True,
        "EnvironmentVariables": {"ROUTER_HISTORY_PATH": str(Path(os.environ.get(
            "ROUTER_HISTORY_PATH", root / "data/personal_history.sqlite")).resolve())},
    }, file)
PY
    launchctl bootout "gui/$id/$key" 2>/dev/null || true
    launchctl bootstrap "gui/$id" "$plist"
    ;;
  disable)
    if [[ -f "$plist" ]]; then
      launchctl bootout "gui/$id/$key" 2>/dev/null || true
      rm -f "$plist"
    fi
    ;;
  *) echo "Use enable or disable for optional background log syncing."; exit 2 ;;
esac
