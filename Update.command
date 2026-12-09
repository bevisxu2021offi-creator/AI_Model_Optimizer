#!/bin/bash
# Double-click to update AI Optimizer in this folder (keeps your data, packages and extension connection).
cd "$(dirname "$0")" || exit 1
args=(update)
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
