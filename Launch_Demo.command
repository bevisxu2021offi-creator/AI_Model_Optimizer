#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
[[ -f models/trained/routerbench_v3.npz ]] || { echo "Offline model snapshot is missing."; exit 1; }
export ROUTER_DEMO=1
export ROUTER_PORT="${ROUTER_PORT:-8514}"
exec ./start_mac.command "$@"
