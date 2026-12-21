"""Day 9: does "think step by step" or the effort setting do the work?

One arithmetic question, two wordings, two efforts, five runs each.

uv run python -m warmups.reasoning
"""

import json
import statistics
from pathlib import Path

import yaml

from llm.client import LOG, MODEL, ask

RUNS = 5
MAX_TOKENS = 4096  # thinking counts toward this cap; room so high effort is never cut off
ANSWER = "63000"  # 200,000 - 3,400 - 12 * 9,800 - 16,000

QUESTION = (
    "A model has a 200,000-token context window. The system prompt uses 3,400 "
    "tokens, each of 12 documents is 9,800 tokens, and 16,000 tokens are "
    "reserved for the reply. How many tokens are left for conversation history?"
)
WORDINGS = {
    "plain": f"{QUESTION} Reply with the number only.",
    "step": f"{QUESTION} Think step by step. Reply with the number only.",
}
EFFORTS = ["low", "high"]


def one_run(wording: str, effort: str) -> dict:
    """One call; the numbers come from the row the client just logged."""
    reply = ask(WORDINGS[wording], MAX_TOKENS, output_config={"effort": effort})
    row = json.loads(LOG.read_text().splitlines()[-1])
    return {
        "output": row["output_tokens"],
        "thinking": row["thinking_tokens"],
        "seconds": row["latency_s"],
        "correct": ANSWER in reply,
        "number_only": reply.strip() == ANSWER,
        "reply": reply.strip(),
    }


def main() -> None:
    cfg = yaml.safe_load(Path("prompts/extract_contact.yaml").read_text())
    if cfg["model"] != MODEL:
        raise SystemExit(f"The YAML names {cfg['model']}, but LLM_MODEL is {MODEL}.")
    summary = []
    for wording in WORDINGS:
        for effort in EFFORTS:
            runs = [one_run(wording, effort) for _ in range(RUNS)]
            for r in runs:
                print(f"  {wording}/{effort}: {r['reply'][:60]!r}")
            summary.append(
                f"{wording + '/' + effort:<11}"
                f"correct {sum(r['correct'] for r in runs)}/{RUNS}   "
                f"number-only {sum(r['number_only'] for r in runs)}/{RUNS}   "
                f"output {statistics.median(r['output'] for r in runs):g}   "
                f"thinking {statistics.median(r['thinking'] for r in runs):g}   "
                f"seconds {statistics.median(r['seconds'] for r in runs):g}"
            )
    print(f"\n{MODEL} · {RUNS} runs each · medians for the last three columns")
    print("\n".join(summary))


if __name__ == "__main__":
    main()
