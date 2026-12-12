# ask_router.py - ask the stock model and your fine-tuned model the same question
#
# Both models are served by laya-serve on port 8000. The question lists the
# Lumina Cloud team codenames with no descriptions.

import json
import sys

from s1 import decide

SERVER = "http://localhost:8000"
TEAMS = json.load(open("../data/teams.json"))
QUESTION = {
    "type": "choice",
    "instructions": "Which internal team queue should handle this ticket?",
    "criteria": {name: None for name in TEAMS},
}

ticket = sys.argv[1] if len(sys.argv) > 1 else "Our SSO login stopped working after we changed email domains."
print(f"\nticket: {ticket}\n")

for label, model in (("stock model", "english"), ("your fine-tuned model", "lumina-router")):
    answer = decide(ticket, {"team": QUESTION}, model=model, url=SERVER)["team"]
    ranked = sorted(answer["probabilities"].items(), key=lambda item: -item[1])
    print(f"{label:<22} -> {answer['choice']:<7} " + "  ".join(f"{name} {p:.2f}" for name, p in ranked))

print("\nwhat each codename means (the models were never shown this):")
for name, description in TEAMS.items():
    print(f"   {name:<7} {description}")
print()
