#!/usr/bin/env bash
# getModels.sh - download the model Lab 2 customizes (about 1.7 GB, one time).
# Lab 2 then starts fitting without waiting on a download.
source ./py_env/bin/activate 2>/dev/null || true
python - <<'PY'
import laya
print("Downloading the Laya model for Lab 2 ...")
laya.Agent(vegaml=True)
print("The Laya model for Lab 2 is ready.")
PY
