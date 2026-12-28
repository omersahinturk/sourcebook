"""Day 10: turns messy signatures into contact records, and flags the values that look wrong.

uv run python -m warmups.extract
"""

import json
from pathlib import Path

import yaml

from llm.client import send, text_of
from warmups.contact import Contact
from warmups.signatures import SIGNATURES
from warmups.tool_call import TOOL, answer

PROMPT = Path("prompts/extract_contact.yaml")
FLAGS = Path("logs/flags.jsonl")
MIN_DIGITS = 7  # a judgment call: fewer digits than this is not a number you can dial
MAX_ROUNDS = 3  # the model decides when it is done; this decides when you are


def settings(cfg: dict) -> dict:
    """What every call sends: the prompt file's settings, and the shape the reply must have."""
    shape = {"type": "json_schema", "schema": Contact.model_json_schema()}
    return {
        "system": cfg["system"],
        "output_config": {"effort": cfg["effort"], "format": shape},
    }


class NoRecord(Exception):
    """No record came back: the model refused, it was cut off, or it never stopped asking for a tool."""


def extract_with_calls(cfg: dict, text: str) -> tuple[Contact, list]:
    """One email in, one validated record out, plus every tool call: (tool, arguments, result)."""
    messages = [{"role": "user", "content": f"<email>\n{text}\n</email>"}]
    tools = [{**TOOL, "description": cfg["tool_description"]}]  # the description is a prompt
    calls = []
    for _ in range(MAX_ROUNDS):
        resp = send(messages, cfg["max_tokens"], tools=tools, **settings(cfg))
        if resp.stop_reason in ("refusal", "max_tokens"):
            raise NoRecord(resp.stop_reason)  # there is no whole reply to parse
        if resp.stop_reason != "tool_use":
            return Contact.model_validate_json(text_of(resp)), calls
        messages.append({"role": "assistant", "content": resp.content})  # every block, unchanged
        results = []
        for block in resp.content:
            if block.type == "tool_use":
                result = answer(block)
                results.append(result)
                calls.append((block.name, block.input, json.loads(result["content"])))
        messages.append({"role": "user", "content": results})
    raise NoRecord(f"still asking for a tool in round {MAX_ROUNDS}")


def extract(cfg: dict, text: str) -> Contact:
    """Only the record, for programs that don't need the tool calls."""
    return extract_with_calls(cfg, text)[0]


def check(contact: Contact) -> dict[str, str]:
    """Meaning checks the schema can't make. Returns {field: why it looks wrong}."""
    flags = {}
    if contact.email is not None:
        domain = contact.email.rpartition("@")[2]
        if contact.email.count("@") != 1 or "." not in domain:
            flags["email"] = "needs one @ and a dotted domain"
    if contact.phone is not None:
        digits = sum(ch.isdigit() for ch in contact.phone)
        if digits < MIN_DIGITS:
            flags["phone"] = f"{digits} digits, needs at least {MIN_DIGITS}"
    return flags


def main() -> None:
    cfg = yaml.safe_load(PROMPT.read_text())
    for name, text in SIGNATURES.items():
        try:
            contact = extract(cfg, text)
        except NoRecord as stop:
            print(f"{name}: no record ({stop})")
            continue
        print(f"{name}: {json.dumps(contact.model_dump(), ensure_ascii=False)}")
        for field, why in check(contact).items():
            flag = {"input": name, "field": field, "value": getattr(contact, field), "why": why}
            print(f"  flag · {field}: {why}")
            with FLAGS.open("a") as f:
                f.write(json.dumps(flag, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
