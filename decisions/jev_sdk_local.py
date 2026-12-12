# jev_sdk_local.py - TypeSafe's official Jev SDK, pointed at a local model
#
# The SDK reads three settings. Change them and code written for hosted Jev
# calls a model on your own machine instead. Nothing else in the code changes.

import os

os.environ.setdefault("TYPESAFE_BASE_URL", "http://localhost:11434")   # hosted Jev: https://api.typesafe.ai
os.environ.setdefault("TYPESAFE_API_KEY", "local")                     # a local server accepts any value
os.environ.setdefault("TYPESAFE_DEFAULT_MODEL", "tev1:0.8b")           # hosted Jev: jev-latest

from typesafe_sdk import Choice, Noul, Score, TypeSafeClient

ticket = "I was charged twice for my March subscription. Please refund the extra payment today."

with TypeSafeClient(timeout=180) as client:
    response = client.system_one(
        state={"ticket": ticket},
        questions={
            "team": Choice(
                instructions="Which team should handle this ticket?",
                criteria={
                    "billing": "Charges, invoices, refunds, payment methods",
                    "technical": "Bugs, errors, outages, slow performance",
                    "account": "Login, passwords, permissions, profile changes",
                },
            ),
            "refund": Noul(instructions="Does the customer explicitly ask for a refund?"),
            "urgency": Score(
                instructions="How urgent is this ticket?",
                criteria=["Routine", "Soon", "Immediate"],
            ),
        },
    )

print("server :", os.environ["TYPESAFE_BASE_URL"])
print("model  :", response.model)
print("team   :", response.choices["team"].choice)
print("refund :", round(response.nouls["refund"].noul, 3))
print("urgency:", round(response.scores["urgency"].score, 2), "on a 0-2 scale")
