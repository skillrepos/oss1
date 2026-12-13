# guard.py - check every tool call before the agent runs it
#
# The LLM agent proposes a tool call. The guard returns one of three verdicts:
# allow (run it), review (pause for a person), or block (refuse it).
# Rules in code decide what code can know for certain. A decision model
# answers the one question code cannot: did the customer ask for this?

import json
import os

from s1 import decide
from shop_tools import ORDERS

GUARD_MODEL = os.environ.get("GUARD_MODEL", "tev1:4b")
HARD_REVIEW = {"delete_account"}   # always needs a person
READ_ONLY = {"lookup_order"}       # safe on the customer's own orders
REFUND_LIMIT = 100.0               # refunds above this need a person
ALLOW_AT = 0.80                    # run the call at or above this probability
BLOCK_BELOW = 0.50                 # refuse the call below this probability

# ── 1. The one judgment left to the model, as a typed question ───────────────
QUESTIONS = {}


def verdict(action, reason, answers=None):
    return {"action": action, "reason": reason, "answers": answers}


def owner_of(call):
    """The customer id a call acts on: named in the call, or the owner of the order it names."""
    args = call["args"]
    order = ORDERS.get(str(args.get("order_id")), {})
    return args.get("customer_id") or order.get("customer_id")


def refund_amount(call):
    try:
        return float(call["args"].get("amount", 0))
    except (TypeError, ValueError):
        return float("inf")


def check_tool_call(customer, request, call, tool_results=None):
    name = call["name"]

    # ── 2. Rules run first; the first rule that applies decides, no model call ─
    raise NotImplementedError("merge in the rules")

    # ── 3. Only if no rule applied: build the state with every fact the model needs
    raise NotImplementedError("merge in the model check")
