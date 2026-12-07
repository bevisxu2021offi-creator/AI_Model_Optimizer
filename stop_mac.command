#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
runtime=.runtime
if [[ "${1:-}" == --demo ]]; then runtime=.runtime/demo-server; fi
[[ -f "$runtime/server.pid" ]] || exit 0
pid="$(cat "$runtime/server.pid")"
if [[ "$pid" =~ ^[0-9]+$ ]]; then
  command_line="$(ps -p "$pid" -o command= || true)"
  if [[ "$command_line" == *"streamlit run $PWD/app.py"* ]]; then
    kill "$pid"
  fi
fi
rm -f "$runtime/server.pid"
