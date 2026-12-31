"""Week 2 checkpoint: does orders.py write the right table? No calls to Claude.

uv run pytest tests/test_orders.py
"""

import copy
import csv
import json
from pathlib import Path
from types import SimpleNamespace

import anthropic
import httpx2 as httpx
import pytest
from anthropic.types import Message

from warmups import orders

LAMP = {"customer": "Hillside Dental", "item": "DL-210", "quantity": 12}
TOO_MANY = 30  # requests in one run: by then, the program would never stop


def reply(stop: str, block: dict) -> Message:
    usage = {"input_tokens": 1, "output_tokens": 1}
    message = {"id": "msg_1", "type": "message", "role": "assistant", "model": "mock"}
    return Message.model_validate(
        message | {"content": [block], "stop_reason": stop, "stop_sequence": None, "usage": usage}
    )


@pytest.fixture
def shop(tmp_path, monkeypatch, capsys):
    """Runs the program in an empty folder: shop(orders) -> requests, rows, screen."""
    monkeypatch.chdir(tmp_path)
    Path("samples/orders").mkdir(parents=True)
    Path("samples/catalog.json").write_text(json.dumps({"desk lamp": "DL-210"}))
    monkeypatch.setattr("time.sleep", lambda seconds: None)

    def run(emails: dict, says: dict | None = None, wants: str | None = None, error: int = 0):
        requests = []

        def create(**request) -> Message:
            requests.append(copy.deepcopy(request))
            if len(requests) > TOO_MANY:
                pytest.fail(f"{TOO_MANY} requests, and the program still doesn't stop")
            if error:
                url = httpx.Request("POST", "https://api.anthropic.com/v1/messages")
                kind = anthropic.AuthenticationError if error == 401 else anthropic.APIStatusError
                answer = httpx.Response(error, request=url)
                raise kind(f"error {error}", response=answer, body=None)
            if wants and len(request["messages"]) == 1:
                call = {"type": "tool_use", "id": "toolu_1", "name": "item_number"}
                return reply("tool_use", call | {"input": {"item": wants}})
            return reply("end_turn", {"type": "text", "text": json.dumps(LAMP | (says or {}))})

        fake = SimpleNamespace(messages=SimpleNamespace(create=create))
        monkeypatch.setattr(orders, "client", fake)
        for name, text in emails.items():
            Path("samples/orders", name).write_text(text)
        stopped = ""
        try:
            orders.main()
        except SystemExit as end:
            stopped = str(end)
        table = Path("orders.csv")
        rows = list(csv.DictReader(table.open(newline=""))) if table.exists() else []
        return requests, rows, capsys.readouterr().out + stopped

    return run


def test_an_order_becomes_a_row(shop):
    requests, rows, screen = shop({"1.txt": "12 desk lamps, please. Hillside Dental"})
    assert rows == [{"file": "1.txt", **LAMP, "quantity": "12"}]
    assert "12 x DL-210 for Hillside Dental" in screen


def test_claude_gets_the_number_from_the_catalog(shop):
    requests, rows, screen = shop({"1.txt": "12 desk lamps, please."}, wants="desk lamp")
    assert requests[1]["messages"][-1]["content"][0]["content"] == "DL-210"


def test_two_orders_are_two_rows(shop):
    requests, rows, screen = shop({"1.txt": "Lamps, please.", "2.txt": "Lamps for us, too."})
    assert [row["file"] for row in rows] == ["1.txt", "2.txt"]


def test_check_counts_the_right_fields(shop, capsys):
    shop({"1.txt": "12 desk lamps, please."})
    Path("samples/order_labels.json").write_text(json.dumps({"1.txt": LAMP | {"quantity": 11}}))
    orders.check()
    lines = capsys.readouterr().out.splitlines()
    assert [line.split() for line in lines] == [
        ["customer", "1", "of", "1"],
        ["item", "1", "of", "1"],
        ["quantity", "0", "of", "1"],
    ]

def test_a_second_run_adds_nothing(shop):
    order = {"1.txt": "12 desk lamps, please."}
    shop(order)
    requests, rows, screen = shop(order)
    assert len(rows) == 1
