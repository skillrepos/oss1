# make_data.py - a regular LLM writes labeled training examples for a decision model
#
# The LLM is the "teacher". It knows what each Lumina Cloud team handles, so it
# can write tickets for a team. The decision model never sees those
# descriptions: it learns the team codenames from the examples alone.

import argparse
import json
import os

import requests

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
TEACHER = os.environ.get("OLLAMA_MODEL", "llama3.2:3b")

# Codename -> what that team handles. Only the teacher LLM reads the descriptions.
TEAMS = json.load(open("../data/teams.json"))

# The question the decision model will be trained on: codenames with no descriptions.
QUESTION = {
    "type": "choice",
    "instructions": "Which internal team queue should handle this ticket?",
    "criteria": {name: None for name in TEAMS},
}


def ticket_text(item):
    """Return the ticket as plain text, even when the LLM wraps it in an object."""
    if isinstance(item, dict):
        return max((str(value) for value in item.values()), key=len)
    return str(item)


# ── 1. Ask the teacher LLM for tickets that belong to one team ───────────────
def write_tickets(description, count):
    raise NotImplementedError("merge in the teacher prompt and the LLM call")


# ── 2. One training example: the state, the question, and the expected answer ─
def to_example(ticket, team):
    raise NotImplementedError("merge in the training example format")


# ── 3. Generate for every team and save one JSON object per line ─────────────
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--per-team", type=int, default=2)
    parser.add_argument("--out", default="../data/generated.jsonl")
    args = parser.parse_args()

    examples = []
    for team, description in TEAMS.items():
        print(f"asking {TEACHER} for {args.per_team} '{team}' tickets ...", flush=True)
        for ticket in write_tickets(description, args.per_team):
            print(f"   [{team}] {ticket}")
            examples.append(to_example(ticket, team))

    with open(args.out, "w") as out:
        for example in examples:
            out.write(json.dumps(example) + "\n")
    print(f"\nwrote {len(examples)} labeled examples to {args.out}")


if __name__ == "__main__":
    main()
