#!/bin/bash
# Double-click to install AI Optimizer and open it. Calls the cross-platform launcher run.py.
cd "$(dirname "$0")" || exit 1
args=(install)
# In a Terminal window, stay in the foreground like Start.command: Ctrl-C stops the app.
if [[ -t 0 ]]; then args+=(--foreground); fi
for candidate in "${ROUTER_PYTHON:-}" python3.14 python3.13 python3.12 python3; do
  if [[ -n "$candidate" ]] && command -v "$candidate" >/dev/null 2>&1; then
    "$candidate" run.py "${args[@]}" "$@"
    status=$?
    [[ $status -ne 0 && -t 0 ]] && read -r -p "Press Return to close this window."
    exit $status
  fi
done
echo "Python 3.12 or later is required. Install it from https://www.python.org/downloads/"
[[ -t 0 ]] && read -r -p "Press Return to close this window."
exit 1
