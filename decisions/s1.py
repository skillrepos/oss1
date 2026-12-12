# s1.py - the System One call from Lab 1, packaged for reuse in Labs 2 and 3
#
# Works with any server that accepts POST /v1/systemone: Ollama, laya-serve,
# llama.cpp, or a hosted API. Change S1_URL and S1_MODEL to switch servers.

import os

import requests

S1_URL = os.environ.get("S1_URL", "http://localhost:11434")
S1_MODEL = os.environ.get("S1_MODEL", "tev1:0.8b")


def decide(state, questions, model=None, url=None):
    """Send one state plus typed questions; return the typed answers."""
    body = {"model": model or S1_MODEL, "state": state, "questions": questions}
    resp = requests.post(f"{url or S1_URL}/v1/systemone", json=body, timeout=180)
    resp.raise_for_status()
    return resp.json()["answers"]
