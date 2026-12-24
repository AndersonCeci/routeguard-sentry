#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
port="${ROUTEGUARD_PORT:-19138}"
env -u SENTRY_DSN .runtime/llama/llama-b13700/llama-server --model .runtime/model.gguf --host 127.0.0.1 --port "$port" -c 768 -t 2 --jinja > model-server.log 2>&1 &
server=$!
trap 'kill "$server" 2>/dev/null || true' EXIT
ready=0
for i in {1..30}; do
 if curl -fsS --noproxy '*' "http://127.0.0.1:$port/health" >/dev/null 2>&1; then ready=1; break; fi
 sleep .5
done
test "$ready" = 1
SENTRY_AGENT_HINTS=0 ROUTEGUARD_LLM_URL="http://127.0.0.1:$port/v1/chat/completions" PYTHONPATH=.runtime/deps python -u routeguard.py "$@"
