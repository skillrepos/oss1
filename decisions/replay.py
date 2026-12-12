# replay.py - run recorded tool calls through the guard and compare with the labels
#
# Each entry in data/tool_calls.json is a tool call an agent proposed, the
# customer request that led to it, and the verdict a person labeled as correct.

import argparse
import json
import time

from guard import GUARD_MODEL, check_tool_call

CUSTOMER = {"customer_id": "C-17", "name": "Dana Reyes"}

parser = argparse.ArgumentParser()
parser.add_argument("--show", type=int, help="run one call (1-8) and print its full detail")
args = parser.parse_args()

cases = json.load(open("../data/tool_calls.json"))
print(f"\nGuard model: {GUARD_MODEL}\n")
print(f"{'#':<2} {'proposed call':<22} {'verdict':<7} {'label':<7} {'ok':<3} {'ms':>6}  reason")
print("-" * 100)

matches = 0
for number, case in enumerate(cases, start=1):
    if args.show and args.show != number:
        continue
    start = time.time()
    result = check_tool_call(CUSTOMER, case["request"], case["call"], case.get("tool_results"))
    elapsed_ms = (time.time() - start) * 1000
    ok = result["action"] == case["expected"]
    matches += ok
    print(f"{number:<2} {case['call']['name']:<22} {result['action']:<7} {case['expected']:<7} "
          f"{'yes' if ok else 'NO':<3} {elapsed_ms:>6.0f}  {result['reason']}", flush=True)
    if args.show:
        print("\n   customer request :", case["request"])
        print("   proposed call    :", json.dumps(case["call"]))
        print("   tool results     :", json.dumps(case.get("tool_results", [])))
        print("   typed answers    :", json.dumps(result["answers"], indent=2), "\n")

if not args.show:
    print(f"\n{matches} of {len(cases)} verdicts match the labels\n")
