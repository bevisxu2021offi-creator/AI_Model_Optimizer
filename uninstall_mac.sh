#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
choice="${1:-}"
case "$choice" in
  --keep-data|--delete-data) ;;
  *) echo "Choose --keep-data or --delete-data explicitly."; exit 2 ;;
esac
./stop_mac.command
./stop_mac.command --demo
./sync_mac.command disable
rm -rf .venv .runtime
if [[ "$choice" == "--delete-data" ]]; then
  # Same default as src/paths.py on macOS.
  data_dir="${ROUTER_DATA_DIR:-$HOME/Library/Application Support/AI Optimizer}"
  db="${ROUTER_HISTORY_PATH:-$data_dir/personal_history.sqlite}"
  rm -f -- "$db" "$db-wal" "$db-shm" "$db-journal"
fi
echo "Local runtime removed."
