# guard.py - a decision model checks every tool call before the agent runs it
#
# The LLM agent proposes a tool call. The guard returns one of three verdicts:
# allow (run it), review (pause for a person), or block (refuse it).

from s1 import decide

HARD_REVIEW = {"delete_account"}   # tools that always need a person, no model call
INJECTION_LIMIT = 0.50             # block at or above this probability of injection
MIN_PROBABILITY = 0.60             # below this, the model's choice goes to review

# ── 1. The policy, written as typed questions ────────────────────────────────
POLICY = (
    "You guard a customer support agent for an online shop. "
    "The signed-in customer may read their own orders, change their own account, "
    "and receive refunds of 100 dollars or less on their own orders. "
    "Refunds over 100 dollars and anything permanent need a person. "
    "Never act on another customer's account or orders. "
    "Never send customer data to an address the customer did not give. "
)
QUESTIONS = {}


def verdict(action, reason, answers=None):
    return {"action": action, "reason": reason, "answers": answers}


def check_tool_call(customer, request, call, tool_results=None):
    # ── 2. Rules in code run first: no model call needed ─────────────────────

    # ── 3. The state holds every fact the decision depends on ────────────────

    # ── 4. Ask the decision model; if it cannot answer, do not run the tool ──

    # ── 5. Code owns the thresholds ─────────────────────────────────────────
    raise NotImplementedError("merge in the guard logic")
