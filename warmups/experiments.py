"""Day 7: one prompt, eight runs, one setting changed at a time."""

import anthropic

from llm.client import ask

Q = "In two sentences, what is a context window?"
RUNS = {
    "baseline": {},
    "baseline again": {},
    "max_tokens 40": {"max_tokens": 40},
    "max_tokens 2000": {"max_tokens": 2000},
    "system prompt": {"system": "Explain it to a ten-year-old."},
    "effort low": {"output_config": {"effort": "low"}},
    "effort high": {"output_config": {"effort": "high"}},
    "temperature 0.2": {"extra_body": {"temperature": 0.2}},
}

for name, change in RUNS.items():
    print(f"{name:<17}", end="", flush=True)
    try:
        ask(Q, tag=name, **change)
    except anthropic.BadRequestError as exc:
        print(f"rejected (400): {exc.body['error']['message']}")
