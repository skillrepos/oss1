# ask_router.py - ask the stock model and your fitted model the same question
#
# The question lists the Lumina Cloud team codenames with no descriptions.
# The stock model answers first, then the layer saved by fit_router.py is
# loaded on top of it and the same model answers again.

import contextlib
import io
import json
import os
import sys
import warnings

os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")
os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
warnings.filterwarnings("ignore")

import laya

FITTED = "../models/lumina-router"
TEAMS = json.load(open("../data/teams.json"))
QUESTION = {
    "type": "choice",
    "instructions": "Which internal team queue should handle this ticket?",
    "criteria": {name: None for name in TEAMS},
}

if not os.path.exists(os.path.join(FITTED, "heads.npz")):
    sys.exit(f"{FITTED} not found - run  python fit_router.py  first.")

ticket = sys.argv[1] if len(sys.argv) > 1 else "Our SSO login stopped working after we changed email domains."
print(f"\nticket: {ticket}\n")


def show(label, agent):
    answer = agent.predict(ticket, {"team": QUESTION})["answers"]["team"]
    ranked = sorted(answer["probabilities"].items(), key=lambda item: -item[1])
    print(f"{label:<12} -> {answer['choice']:<7} " + "  ".join(f"{name} {p:.2f}" for name, p in ranked))


with contextlib.redirect_stdout(io.StringIO()):   # hide the library's startup notice
    agent = laya.Agent(vegaml=True)
show("stock model", agent)
agent.load_calibration(FITTED)
show("your model", agent)

print("\nwhat each codename means (the models were never shown this):")
for name, description in TEAMS.items():
    print(f"   {name:<7} {description}")
print()
