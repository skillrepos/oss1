#!/usr/bin/env bash
# serve_router.sh - serve the fine-tuned Lab 2 model at http://localhost:8000/v1/systemone
#
# laya-serve reads its settings from environment variables. LAYA_EXTRA_MODELS
# registers the checkpoint folder under the name clients put in "model".

ROOT="$(cd "$(dirname "$0")/.." && pwd)"

if [ ! -d "$ROOT/models/lumina-router" ]; then
  echo "models/lumina-router not found - run the laya-train step in Lab 2 first."
  exit 1
fi

export LAYA_EXTRA_MODELS="{\"lumina-router\": \"$ROOT/models/lumina-router\"}"
export LAYA_DEFAULT_MODEL=english
export LAYA_HOST=127.0.0.1
export LAYA_PORT=8000
export LAYA_DEVICE=cpu
export LAYA_PRELOAD=0        # load a checkpoint on its first request, not all of them at startup
export LAYA_MAX_LOADED=2     # keep the stock model and the fine-tuned model in memory together

echo "Serving lumina-router at http://localhost:8000/v1/systemone  (Ctrl+C to stop)"
exec laya-serve
