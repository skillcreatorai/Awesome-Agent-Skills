#!/usr/bin/env python3
"""Checks an agent.json, and optionally its tests.json, before it goes to Heppu.dev. Prints "ok" or one problem per line and exits 1.

python3 check_agent.py agent.json [tests.json]
"""
import json
import re
import sys

OURS = {"end_call", "transfer_call", "start_recording", "stop_recording"}
STARTER = ("Example Salon", "salon.example", "Example Street", "960 142", "YOUR-SERVER")


def problems(agent, tests):
    text, greeting = agent.get("instructions", ""), agent.get("greeting", "")
    tools = {t.get("name", "?"): t for t in agent.get("tools", [])}
    for field in ("name", "greeting", "instructions"):
        if not agent.get(field, "").strip():
            yield f"{field} is empty"
    if len(text) > 20_000:
        yield f"instructions have {len(text):,} characters, 20,000 fit"
    everything = json.dumps([agent, tests], ensure_ascii=False)
    for slot in sorted(set(re.findall(r"<[^<>\\]{2,120}>", everything))):
        yield f"open slot: {slot}"
    for word in STARTER:
        if word in everything:
            yield f"left over from the starter: {word}"
    if "{{call_time}}" not in text:
        yield "note: without {{call_time}} in the instructions the agent does not know the date and the time"
    for name in sorted(set(re.findall(r"\{\{\s*(\w+)\s*\}\}", greeting + text)) - {"call_time"}):
        yield f"note: every call out needs a value for {{{{{name}}}}}, and an agent that answers calls must not have it"

    # The lines "- tool_name: ..." of the section "# Tools" are the tools the prompt promises.
    section = re.search(r"^# Tools\n(.*?)(?=^# |\Z)", text, re.S | re.M)
    told = set(re.findall(r"^- ([a-z][a-z0-9_]*):", section[1], re.M)) if section else set()
    for name in sorted(told - set(tools) - OURS):
        yield f"instructions describe {name}, but the agent has no such tool"
    for name in sorted(set(tools) - told):
        yield f"the agent has {name}, but the section # Tools does not say when to use it"
    for name, tool in tools.items():
        if name in OURS:
            yield f"{name} is a tool of the platform: remove it"
        if not str(tool.get("url", "")).startswith("https://") and "request" not in tool:
            yield f"{name} needs an https address"
        if len(tool.get("description", "")) > 400:
            yield f"the description of {name} is longer than 400 characters"
        if tool.get("method", "POST") != "GET":
            if not tool.get("limits"):
                yield f'{name} has no limits: add {{"confirm": true}} if it books, orders, moves, cancels or takes money, otherwise {{"calls": 5}}, or "method": "GET" if it only reads'
            if agent.get("knowledge"):
                yield f"{name} is not a GET tool, so this agent cannot use help pages: move the facts into instructions"

    for test in tests.get("tests", []):
        for name in sorted({*test.get("answers", {}), *test.get("uses", {})} - set(tools)):
            yield f'test "{test.get("name")}" names {name}, which the agent does not have'


def main(paths):
    if not 1 <= len(paths) <= 2:
        sys.exit(__doc__)
    agent, tests = [json.load(open(path, encoding="utf-8")) for path in paths] + [{}] * (2 - len(paths))
    found = list(problems(agent, tests))
    print("\n".join(found) or "ok")
    sys.exit(any(not line.startswith("note: ") for line in found))


if __name__ == "__main__":
    main(sys.argv[1:])
