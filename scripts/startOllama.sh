#!/usr/bin/env bash
# startOllama.sh - install Ollama and download the models the labs use.
#   tev1:0.8b    decision model (Together AI)          Labs 1 and 3
#   tev1:4b      larger decision model, the guard     Lab 3
#   laya         decision model (Convai Innovations)   Lab 1
#   llama3.2:3b  regular LLM: data teacher and agent   Labs 2 and 3
set -euo pipefail

MIN_VERSION="0.40.0"   # decision models need 0.35+; the laya model needs 0.40+

if ! command -v zstd >/dev/null 2>&1; then
  sudo apt-get update -y && sudo apt-get install -y zstd curl ca-certificates
fi

if command -v ollama >/dev/null 2>&1; then
  echo "Ollama already installed"
else
  echo "Installing Ollama..."
  curl -fsSL https://ollama.com/install.sh | sh
fi

have="$(ollama --version 2>/dev/null | grep -oE '[0-9]+\.[0-9]+\.[0-9]+' | head -1 || true)"
if [ -n "$have" ] && [ "$(printf '%s\n' "$MIN_VERSION" "$have" | sort -V | head -1)" != "$MIN_VERSION" ]; then
  echo "ERROR: Ollama $have is older than $MIN_VERSION. Decision models will not run."
  exit 1
fi
echo "Ollama version: ${have:-unknown}"

# ---- Start the server just long enough to pull models ----
ollama serve >/tmp/ollama-serve.log 2>&1 &
pid=$!
for _ in {1..300}; do
  curl -fsS http://127.0.0.1:11434/api/tags >/dev/null 2>&1 && break
  sleep 0.1
done
if ! curl -fsS http://127.0.0.1:11434/api/tags >/dev/null 2>&1; then
  echo "ERROR: ollama server did not start. Log:"
  tail -n 200 /tmp/ollama-serve.log || true
  kill "$pid" >/dev/null 2>&1 || true
  exit 1
fi

for model in tev1:0.8b tev1:4b laya llama3.2:3b; do
  ollama pull "${model}"
done
ollama list

kill "$pid" >/dev/null 2>&1 || true
wait "$pid" 2>/dev/null || true
