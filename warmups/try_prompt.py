"""Runs the extractor prompt on the trial emails, five times each, and counts.

uv run python -m warmups.try_prompt
"""

import json
from collections import Counter
from pathlib import Path

import yaml

from llm.client import LOG, MODEL, ask
from warmups.contact import Contact
from warmups.trial_emails import TRIALS

PROMPT = Path("prompts/extract_contact.yaml")
RUNS = 5


def extract(cfg: dict, email: str) -> str:
    """One call, with every setting taken from the prompt file."""
    output_config = {
        "effort": cfg["effort"],
        "format": {"type": "json_schema", "schema": Contact.model_json_schema()},
    }
    settings = {"system": cfg["system"], "output_config": output_config}
    return ask(f"<email>\n{email}\n</email>", cfg["max_tokens"], **settings)


def parse(reply: str) -> dict | None:
    """The record, when the whole reply is one JSON object. Anything else is None."""
    try:
        record = json.loads(reply)
    except json.JSONDecodeError:
        return None
    return record if isinstance(record, dict) else None


def score(replies: list[str], expected: dict) -> str:
    """Counts the replies that parse and the records that equal the expected one."""
    records = [r for r in map(parse, replies) if r is not None]
    matches = sum(r == expected for r in records)
    wrong = Counter(
        f'"{key}": {json.dumps(r.get(key), ensure_ascii=False)}'
        for r in records
        for key in expected
        if r.get(key) != expected[key]
    )
    notes = "".join(f"   {field} ×{n}" for field, n in wrong.items())
    return f"parses {len(records)}/{RUNS}   matches {matches}/{RUNS}{notes}"


def main() -> None:
    cfg = yaml.safe_load(PROMPT.read_text())
    if cfg["model"] != MODEL:
        raise SystemExit(f"{PROMPT} names {cfg['model']}, but LLM_MODEL is {MODEL}.")
    lines = []
    for name, (email, expected) in TRIALS.items():
        replies = [extract(cfg, email) for _ in range(RUNS)]
        lines.append(f"{name:<12}{score(replies, expected)}")
    rows = [json.loads(row) for row in LOG.read_text().splitlines()[-len(TRIALS) * RUNS :]]
    out = sum(row["output_tokens"] for row in rows)
    thinking = sum(row["thinking_tokens"] for row in rows)
    seconds = sum(row["latency_s"] for row in rows)
    print("\n".join(lines))
    print(
        f"version {cfg['version']} · effort {cfg['effort']} · {len(rows)} calls · "
        f"{out} output tokens, {thinking} of them thinking · {seconds:.1f} s"
    )


if __name__ == "__main__":
    main()
