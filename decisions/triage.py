# triage.py - route support tickets with a local decision model
#
# The model answers typed questions about each ticket. It returns a choice,
# a probability, and a score. This code decides what to do with them.

import json
import os
import time

import requests

S1_URL = os.environ.get("S1_URL", "http://localhost:11434")
S1_MODEL = os.environ.get("S1_MODEL", "tev1:0.8b")
AUTO_THRESHOLD = 0.90   # route without a person only at or above this probability

# ── 1. The questions: every possible answer is defined here, in code ─────────
QUESTIONS = {}


# ── 2. One request carries the state and all three questions ────────────────
def decide(ticket):
    raise NotImplementedError("merge in the request code")


# ── 3. Code owns the policy: act on a sure answer, escalate an unsure one ───
def route(answers):
    raise NotImplementedError("merge in the routing policy")


# ── 4. Run every sample ticket and print the typed answers ───────────────────
def main():
    tickets = [json.loads(line)["ticket"] for line in open("../data/tickets.jsonl")]
    print(f"\nModel: {S1_MODEL}   Server: {S1_URL}\n")
    print(f"{'ticket':<44} {'team':<16} {'refund':>6} {'urgency':>7}  {'ms':>5}  action")
    print("-" * 104)
    for ticket in tickets:
        start = time.time()
        answers = decide(ticket)
        elapsed_ms = (time.time() - start) * 1000
        team = answers["team"]
        team_text = f"{team['choice']} {team['probabilities'][team['choice']]:.2f}"
        print(f"{ticket[:42]:<44} {team_text:<16} "
              f"{answers['refund']['noul']:>6.2f} {answers['urgency']['score']:>7.2f}  "
              f"{elapsed_ms:>5.0f}  {route(answers)}")
    print()


if __name__ == "__main__":
    main()
