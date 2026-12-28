"""The one place this repo calls a model. Every call adds a row to logs/calls.jsonl."""

import json
import os
import random
import time
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path

import anthropic
from dotenv import load_dotenv

load_dotenv()  # copies .env into the environment; a variable already set wins
MODEL = os.getenv("LLM_MODEL", "claude-haiku-5-5")  # set to a current model ID
LOG = Path("logs/calls.jsonl")
# US dollars per million tokens, copied from the pricing page. Check the page when you change the model.
PRICE = {"claude-haiku-5-5": {"input": Decimal("0.10"), "output": Decimal("0.50")}}
ATTEMPTS = 4
ATTEMPT_TIMEOUT_S = 20.0  # one try
TOTAL_BUDGET_S = 45.0  # the whole call: every try and every wait
MIN_ATTEMPT_S = 5.0  # less than this left: not worth another try
client = anthropic.Anthropic(max_retries=0)  # the loop below is the only retry


def retryable(exc: Exception) -> bool:
    """Is this failure worth a second try? Decided by status code."""
    if isinstance(exc, anthropic.APIStatusError):
        return exc.status_code in {408, 409, 429} or exc.status_code >= 500
    return isinstance(exc, anthropic.APIConnectionError)  # no answer at all: timeouts, dropped connections


def wait_before_retry(exc: Exception, attempt: int) -> float:
    """The server's own number when it sends one. Otherwise about 1, 2, 4 seconds, with jitter."""
    response = getattr(exc, "response", None)
    told = response.headers.get("retry-after") if response is not None else None
    if told:
        return float(told)
    return 2 ** (attempt - 1) + random.uniform(0, 0.5)


def create(**request):
    """One call, tried up to ATTEMPTS times, inside one time budget."""
    start = time.monotonic()
    deadline = start + TOTAL_BUDGET_S
    for attempt in range(1, ATTEMPTS + 1):
        timeout = min(ATTEMPT_TIMEOUT_S, deadline - time.monotonic())  # shrinks to fit what's left
        try:
            return client.with_options(timeout=timeout).messages.create(**request)
        except anthropic.APIError as exc:
            if not retryable(exc) or attempt == ATTEMPTS:
                raise
            wait = wait_before_retry(exc, attempt)
            spent = time.monotonic() - start
            print(f"{spent:5.1f} s  attempt {attempt} failed: {type(exc).__name__}")
            if deadline - time.monotonic() - wait < MIN_ATTEMPT_S:
                print(f"{spent:5.1f} s  no time for another try: giving up")
                raise
            time.sleep(wait)


def cost_usd(model: str, input_tokens: int, output_tokens: int) -> Decimal | None:
    """Tokens times price per million. None for a model with no price here: unknown, not free."""
    price = PRICE.get(model)
    if price is None:
        return None
    return (input_tokens * price["input"] + output_tokens * price["output"]) / 1_000_000


def log_call(resp, seconds: float, settings: dict) -> None:
    details = resp.usage.output_tokens_details  # how the output tokens divide
    cost = cost_usd(resp.model, resp.usage.input_tokens, resp.usage.output_tokens)
    row = {
        "ts": datetime.now(UTC).isoformat(timespec="seconds"),
        "model": resp.model,
        "stop_reason": resp.stop_reason,
        "input_tokens": resp.usage.input_tokens,
        "output_tokens": resp.usage.output_tokens,
        "thinking_tokens": details.thinking_tokens if details else 0,  # part of output_tokens
        "latency_s": round(seconds, 2),
        "cost_usd": None if cost is None else str(cost),  # a string keeps every digit
        "tools_called": [b.name for b in resp.content if b.type == "tool_use"],  # empty: no tool
        "settings": settings,  # what this request asked for, so a row explains itself
    }
    LOG.parent.mkdir(exist_ok=True)
    with LOG.open("a") as f:
        f.write(json.dumps(row) + "\n")


def send(messages: list[dict], max_tokens: int = 400, **kwargs):
    """Makes the call, logs it, prints the status line and returns the whole response."""
    start = time.perf_counter()
    resp = create(
        model=MODEL,
        max_tokens=max_tokens,
        messages=messages,
        **kwargs,
    )
    settings = {"max_tokens": max_tokens, "messages": len(messages), **kwargs}
    log_call(resp, time.perf_counter() - start, settings)
    u = resp.usage
    print(f"[{resp.stop_reason}] in={u.input_tokens} out={u.output_tokens}")
    return resp


def text_of(resp) -> str:
    """The text blocks of a response, joined."""
    return "".join(b.text for b in resp.content if b.type == "text")


def chat(messages: list[dict], max_tokens: int = 400, **options) -> str:
    """Sends a whole conversation: every turn so far, oldest first."""
    return text_of(send(messages, max_tokens, **options))


def ask(prompt: str, max_tokens: int = 400, **options) -> str:
    """One question with no history: a conversation of one message."""
    return chat([{"role": "user", "content": prompt}], max_tokens, **options)


# """The one place this repo calls a model. Every call adds a row to logs/calls.jsonl."""

# import json
# import os
# import time
# from datetime import UTC, datetime
# from pathlib import Path

# import anthropic
# from dotenv import load_dotenv

# load_dotenv()  # copies .env into the environment; a variable already set wins
# MODEL = os.getenv("LLM_MODEL", "claude-haiku-5-5")  # set to a current model ID
# LOG = Path("logs/calls.jsonl")
# client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY from the environment


# def log_call(resp, seconds: float, settings: dict, tag: str | None = None) -> None:
#     row = {
#         "ts": datetime.now(UTC).isoformat(timespec="seconds"),
#         "model": resp.model,
#         "stop_reason": resp.stop_reason,
#         "input_tokens": resp.usage.input_tokens,
#         "output_tokens": resp.usage.output_tokens,
#         "latency_s": round(seconds, 2),
#         "truncated": resp.stop_reason == "max_tokens",
#         "tag": tag,
#         "settings": settings,  # what this request asked for, so a row explains itself
#     }
#     LOG.parent.mkdir(exist_ok=True)
#     with LOG.open("a") as f:
#         f.write(json.dumps(row) + "\n")


# def chat(messages: list[dict], max_tokens: int = 400, tag: str | None = None, **options) -> str:
#     """Sends a whole conversation: every turn so far, oldest first."""
#     start = time.perf_counter()
#     resp = client.messages.create(
#         model=MODEL,
#         max_tokens=max_tokens,
#         messages=messages,
#         **options,
#     )
#     settings = {"max_tokens": max_tokens, "messages": len(messages), **options}
#     log_call(resp, time.perf_counter() - start, settings, tag)
#     u = resp.usage
#     print(f"[{resp.stop_reason}] in={u.input_tokens} out={u.output_tokens}")
#     if resp.stop_reason == "max_tokens":
#         print(f"[truncated] cut off at max_tokens={max_tokens}: this is not a full answer")
#     return "".join(b.text for b in resp.content if b.type == "text")


# def ask(prompt: str, max_tokens: int = 400, tag: str | None = None, **options) -> str:
#     """One question with no history: a conversation of one message."""
#     return chat([{"role": "user", "content": prompt}], max_tokens, tag, **options)
