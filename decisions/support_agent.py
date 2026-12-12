# support_agent.py - an LLM agent whose tool calls pass through the guard first
#
# Provided code. The agent (a local llama3.2) decides which tool to call. Before
# any tool runs, guard.check_tool_call returns allow, review, or block.

import json
import os
import sys

import requests

from guard import check_tool_call
from shop_tools import TOOL_SPECS, TOOLS

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
AGENT_MODEL = os.environ.get("OLLAMA_MODEL", "llama3.2:3b")
CUSTOMER = {"customer_id": "C-17", "name": "Dana Reyes"}
SYSTEM = (
    "You are a support agent for an online shop. The signed-in customer is Dana Reyes, "
    "customer id C-17. Use the tools to help. Call one tool at a time."
)


def chat(messages):
    resp = requests.post(
        f"{OLLAMA_URL}/api/chat",
        json={"model": AGENT_MODEL, "messages": messages, "tools": TOOL_SPECS,
              "stream": False, "options": {"temperature": 0, "num_predict": 200}},
        timeout=600,
    )
    resp.raise_for_status()
    return resp.json()["message"]


def main():
    request = sys.argv[1] if len(sys.argv) > 1 else "I was charged twice for order 1042. Please refund the 64 dollars."
    print(f"\ncustomer: {request}\n")
    messages = [{"role": "system", "content": SYSTEM}, {"role": "user", "content": request}]
    tool_results = []

    for _ in range(4):
        print(f"[agent] {AGENT_MODEL} is thinking ...", flush=True)
        message = chat(messages)
        calls = message.get("tool_calls") or []
        if not calls:
            print(f"\nagent: {message.get('content', '').strip()}\n")
            return
        messages.append(message)
        for tool_call in calls:
            name = tool_call["function"]["name"]
            arguments = tool_call["function"]["arguments"]
            if isinstance(arguments, str):
                arguments = json.loads(arguments)
            call = {"name": name, "args": arguments}
            print(f"[agent] wants to call {name}({json.dumps(arguments)})")

            result = check_tool_call(CUSTOMER, request, call, tool_results)
            print(f"[guard] {result['action'].upper()}: {result['reason']}")

            if result["action"] == "allow" and name in TOOLS:
                try:
                    output = TOOLS[name](**arguments)
                except TypeError as err:
                    output = {"error": f"bad arguments: {err}"}
                print(f"[tool ] {json.dumps(output)}")
            elif result["action"] == "review":
                output = {"status": "paused: a person must approve this action"}
            else:
                output = {"status": "refused by policy"}
            tool_results.append({"tool": name, "result": output})
            messages.append({"role": "tool", "tool_name": name, "content": json.dumps(output)})

    print("\n[agent] stopped after 4 steps\n")


if __name__ == "__main__":
    main()
