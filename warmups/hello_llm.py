"""Day 8 warm-up: last week's one-line prompt against a system prompt, on the same terms.

Run it with the terms to ask about:
    uv run python -m warmups.hello_llm "a context window" "a token" temperature attention
"""

import re
import sys

import anthropic

from llm.client import MODEL, ask

RUNS = 5
OLD = "In two sentences, what is {term}?"

ROLE = "You write glossary entries for software engineers who are new to language models."
RULES = """\
Rules:
- Write exactly two sentences.
- Sentence one says what the term is.
- Sentence two says why it matters to an engineer.
- Use plain words. No analogies."""
FORMAT = """\
Output format: two lines, each starting with its label.
What it is: <sentence one>
Why it matters: <sentence two>"""
SYSTEM = "\n\n".join([ROLE, RULES, FORMAT])


def checks(text: str) -> dict[str, bool]:
    """What the glossary page needs. Each check is crude: read it before you trust it."""
    lines = text.strip().splitlines()
    return {
        "topic": "model" in text.lower(),
        "two sentences": len(re.findall(r"[.!?](?:\s|$)", text)) == 2,
        "labels": [line.split(":")[0] for line in lines] == ["What it is", "Why it matters"],
    }


def passed(texts: list[str]) -> dict[str, int]:
    """How many of the replies pass each check."""
    results = [checks(text) for text in texts]
    return {name: sum(r[name] for r in results) for name in results[0]}


def old(term: str) -> str:
    return ask(OLD.format(term=term), tag=f"old: {term}")


def new(term: str) -> str:
    return ask(term, system=SYSTEM, tag=f"new: {term}")


def run(prompt, term: str) -> dict[str, int]:
    """One prompt on one term, RUNS times: prints each reply, then counts the checks."""
    texts = []
    for _ in range(RUNS):
        texts.append(prompt(term))
        print(texts[-1] + "\n")
    return passed(texts)


try:
    recap = []
    for term in sys.argv[1:]:
        was, now = run(old, term), run(new, term)
        counts = ", ".join(f"{name} {was[name]}/{RUNS} → {now[name]}/{RUNS}" for name in was)
        recap.append(f"{term:<17} {counts}")
    print("\n".join(recap))
except anthropic.BadRequestError as exc:
    print(f"Bad request (400): {exc.body['error']['message']}")
except anthropic.NotFoundError:
    print(f"Model not found (404): LLM_MODEL is {MODEL!r}. Use a current model ID.")
except anthropic.AuthenticationError:
    print("Key rejected (401): check ANTHROPIC_API_KEY.")


#below the previous weeks(vo.1) hello_llm.py, just to compare for future referance

# import os

# import anthropic
# from dotenv import load_dotenv

# load_dotenv() #copies .env into the environment; a variable already set wins
# MODEL = os.getenv("LLM_MODEL", "claude-haiku-5-5")  # set to a current model ID
# client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from the environment

# def ask(prompt: str, max_tokens: int = 400, **options) -> str:
#     resp = client.messages.create(
#         model=MODEL, max_tokens=max_tokens,
#         messages=[{"role": "user", "content": prompt}], **options)
#     u = resp.usage
#     print(f"[{resp.stop_reason}] in={u.input_tokens} out={u.output_tokens}")
#     return "".join(b.text for b in resp.content if b.type == "text")

# q = "In two sentences, what is a context window?"
# print(ask(q))
# print(ask(q, max_tokens=40))                    # watch stop_reason
# print(ask(q, output_config={"effort": "low"}))  # effort, where supported
