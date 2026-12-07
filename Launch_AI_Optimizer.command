#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
if [[ -t 0 ]]; then export ROUTER_FOREGROUND=1; fi
exec ./start_mac.command "$@"
