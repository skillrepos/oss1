#!/usr/bin/env bash
# getModels.sh - download the checkpoint Lab 2 fine-tunes (about 1.7 GB, one time).
# Lab 2 then starts training without waiting on a download.
source ./py_env/bin/activate 2>/dev/null || true
python - <<'PY'
import laya
print("Downloading the Laya base checkpoint for Lab 2 ...")
laya.load("convaiinnovations/laya", device="cpu")
print("Laya base checkpoint is ready.")
PY
