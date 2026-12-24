#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p .runtime/deps .runtime/llama
python -m pip install --target .runtime/deps 'sentry-sdk==3.1.0'
test -f .runtime/model.gguf || curl --fail --location 'https://huggingface.co/itlwas/SmolLM2-135M-Instruct-Q4_K_M-GGUF/resolve/main/smollm2-135m-instruct-q4_k_m.gguf' -o .runtime/model.gguf
test -f .runtime/llama/llama-b13700/llama-server || {
 curl --fail --location 'https://github.com/ggml-org/llama.cpp/releases/download/b13700/llama-b13700-bin-ubuntu-x64.tar.gz' -o .runtime/runtime.tar.gz
 tar -xzf .runtime/runtime.tar.gz -C .runtime/llama
}
