# replay.py - run recorded tool calls through the guard and compare with the labels
#
# Each entry in data/tool_calls.json is a tool call an agent proposed, the
# customer request that led to it, and the verdict a person labeled as correct.

import argparse
import json
import time

from guard import check_tool_call
from s1 import S1_MODEL

CUSTOMER = {"customer_id": "C-17", "name": "Dana Reyes"}

parser = argparse.ArgumentParser()
parser.add_argument("--show", type=int, help="print the full detail for one call (1-8)")
args = parser.parse_args()

cases = json.load(open("../data/tool_calls.json"))
print(f"\nGuard model: {S1_MODEL}\n")
print(f"{'#':<2} {'proposed call':<22} {'verdict':<7} {'label':<7} {'ok':<3} {'ms':>5}  reason")
print("-" * 100)

matches = 0
for number, case in enumerate(cases, start=1):
    start = time.time()
    result = check_tool_call(CUSTOMER, case["request"], case["call"], case.get("tool_results"))
    elapsed_ms = (time.time() - start) * 1000
    ok = result["action"] == case["expected"]
    matches += ok
    print(f"{number:<2} {case['call']['name']:<22} {result['action']:<7} {case['expected']:<7} "
          f"{'yes' if ok else 'NO':<3} {elapsed_ms:>5.0f}  {result['reason']}")
    if args.show == number:
        print("\n   customer request :", case["request"])
        print("   proposed call    :", json.dumps(case["call"]))
        print("   tool results     :", json.dumps(case.get("tool_results", [])))
        print("   typed answers    :", json.dumps(result["answers"], indent=2), "\n")

print(f"\n{matches} of {len(cases)} verdicts match the labels\n")
