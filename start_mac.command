#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
if [[ -z "${ROUTER_RUNTIME_PYTHON:-}" ]] &&
   ! .venv/bin/python -c "import streamlit" >/dev/null 2>&1; then
  # A moved or copied project folder leaves .venv pointing at its old location.
  echo "The Python environment in $PWD/.venv is missing or broken. Rebuilding it..."
  rm -rf .venv
  ROUTER_NO_LAUNCH=1 ./install_mac.sh
fi
python_runtime="${ROUTER_RUNTIME_PYTHON:-$PWD/.venv/bin/python}"
[[ -x "$python_runtime" ]] || { echo "Run install_mac.sh first."; exit 1; }
port="${ROUTER_PORT:-8512}"
[[ "$port" =~ ^[0-9]{1,5}$ ]] || { echo "Invalid ROUTER_PORT."; exit 1; }
runtime=.runtime
if [[ "${ROUTER_DEMO:-0}" == 1 ]]; then runtime=.runtime/demo-server; fi
mkdir -p "$runtime"
chmod 700 "$runtime"
if ! mkdir "$runtime/start.lock" 2>/dev/null; then
  echo "Another start operation is active."
  exit 1
fi
trap 'rmdir "$runtime/start.lock"' EXIT
listening_pid="$(/usr/sbin/lsof -nP -iTCP:"$port" -sTCP:LISTEN -t 2>/dev/null | head -n 1 || true)"
if [[ -n "$listening_pid" ]]; then
  command_line="$(ps -p "$listening_pid" -o command= || true)"
  if [[ "$command_line" == *"streamlit run $PWD/app.py"* ]] &&
     curl --silent --fail "http://127.0.0.1:$port/_stcore/health" >/dev/null; then
    echo "$listening_pid" > "$runtime/server.pid"
    [[ "${ROUTER_NO_OPEN:-0}" == 1 ]] || open "http://127.0.0.1:$port"
    echo "AI Optimizer is already running at http://127.0.0.1:$port"
    exit 0
  fi
  echo "Port $port is in use. Set ROUTER_PORT to a free port."
  exit 1
fi
nohup "$python_runtime" -m streamlit run "$PWD/app.py" --server.address 127.0.0.1 \
  --server.port "$port" --server.headless true --browser.gatherUsageStats false \
  > "$runtime/server.log" 2>&1 < /dev/null &
pid=$!
echo "$pid" > "$runtime/server.pid"
for ((attempt=0; attempt<50; attempt++)); do
  if curl --silent --fail "http://127.0.0.1:$port/_stcore/health" >/dev/null; then
    [[ "${ROUTER_NO_OPEN:-0}" == 1 ]] || open "http://127.0.0.1:$port"
    echo "AI Optimizer is running at http://127.0.0.1:$port"
    if [[ "${ROUTER_FOREGROUND:-0}" == 1 ]]; then
      rmdir "$runtime/start.lock"
      trap 'kill "$pid" 2>/dev/null || true' INT TERM HUP
      trap - EXIT
      echo "Keep this window open. Press Ctrl-C to stop."
      wait "$pid" || true
    fi
    exit 0
  fi
  kill -0 "$pid" 2>/dev/null || break
  sleep 0.2
done
kill "$pid" 2>/dev/null || true
rm -f "$runtime/server.pid"
echo "Startup failed. See $PWD/$runtime/server.log."
exit 1
