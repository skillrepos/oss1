#!/usr/bin/env bash
# pysetup.sh - create the Python virtual environment and install requirements.txt
# Usage:  bash -i scripts/pysetup.sh py_env

PYTHON_ENV=${1:-py_env}

python3 -m venv "./$PYTHON_ENV"
source "./$PYTHON_ENV/bin/activate"
pip3 install --upgrade pip
pip3 install -r "./requirements.txt"

# Activate the environment in every new terminal (added once, not twice).
grep -qxF "source $(pwd)/$PYTHON_ENV/bin/activate" ~/.bashrc 2>/dev/null \
  || echo "source $(pwd)/$PYTHON_ENV/bin/activate" >> ~/.bashrc
