#!/usr/bin/env python3
"""warmup.py - load each model once so the first lab step is not the slow one.

Run it right before the labs start:   python scripts/warmup.py
"""
import time

import requests

OLLAMA = "http://localhost:11434"
QUESTION = {"ready": {"type": "noul", "instructions": "Is this a greeting?"}}


def timed(label, fn):
    start = time.time()
    try:
        fn()
        print(f"  ok   {label:<34} {time.time() - start:5.1f}s")
    except Exception as err:
        print(f"  FAIL {label:<34} {type(err).__name__}: {err}")


def systemone(model):
    resp = requests.post(f"{OLLAMA}/v1/systemone",
                         json={"model": model, "state": "Hello there.", "questions": QUESTION,
                               "keep_alive": "60m"}, timeout=300)
    resp.raise_for_status()


def chat():
    resp = requests.post(f"{OLLAMA}/api/chat",
                         json={"model": "llama3.2:3b", "stream": False, "keep_alive": "60m",
                               "messages": [{"role": "user", "content": "Say OK."}]}, timeout=600)
    resp.raise_for_status()


print("Warming up models (first load of each takes the longest):")
timed("decision model tev1:0.8b", lambda: systemone("tev1:0.8b"))
timed("decision model laya", lambda: systemone("laya"))
timed("regular LLM llama3.2:3b", chat)
print("Done.")
