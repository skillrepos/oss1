# fit_router.py - teach a stock decision model Lumina Cloud's team codenames
#
# The stock model stays frozen. fit() trains one small layer on top of it
# from the labeled tickets, and the result is saved as a folder.

import contextlib
import io
import json
import os
import time
import warnings

os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")
os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
warnings.filterwarnings("ignore")

import laya

import readings_cache

TRAIN = "../data/train.jsonl"
HOLDOUT = "../data/holdout.jsonl"
OUT = "../models/lumina-router"


def load(path):
    with open(path) as handle:
        return [json.loads(line) for line in handle if line.strip()]


def score(agent, rows):
    """Count how many held-out tickets the model routes to the expected team."""
    right = 0
    for row in rows:
        answer = agent.predict(row["state"], row["questions"])["answers"]["team"]
        right += answer["choice"] == row["expected"]["team"]
    return right


train, holdout = load(TRAIN), load(HOLDOUT)
start = time.time()

print("\nloading the stock model ...")
with contextlib.redirect_stdout(io.StringIO()):   # hide the library's startup notice
    agent = laya.Agent(vegaml=True)
saved = readings_cache.use(agent)   # reuse the stock model's saved readings of these tickets
if saved:
    print(f"   using {saved} saved readings of the tickets (see readings_cache.py)")

print(f"scoring the stock model on {len(holdout)} held-out tickets ...")
before = score(agent, holdout)
print(f"   stock model   {before} of {len(holdout)} correct  ({before / len(holdout):.0%})")

print(f"\nfitting on {len(train)} labeled tickets (about 3 minutes) ...")
report = agent.fit(TRAIN)
print(f"   {report['n_fit']} tickets trained the new layer, {report['n_calibrate']} set its confidence")

print(f"\nscoring your model on the same {len(holdout)} tickets ...")
after = score(agent, holdout)
print(f"   your model    {after} of {len(holdout)} correct  ({after / len(holdout):.0%})")

agent.save_calibration(OUT)
print(f"\nsaved to {OUT}  ({time.time() - start:.0f} seconds in total)\n")
