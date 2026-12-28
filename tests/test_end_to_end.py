"""Day 13: emails go in at the start, and the test looks at the finished rows. Only Claude is a mock.

uv run pytest tests/test_end_to_end.py
"""

import json
import subprocess

import pytest
from anthropic.types import Message

import llm.client as door
import reader.__main__ as program
from warmups.extract import PROMPT

EMAILS = {
    "farah.txt": "Farah Haddad\nCalloway Textiles\nfarah.haddad@calloway.example",
    "marcus.txt": "Send the contract over.\n\nMarcus Lindahl\nmarcus.lindahl@fjordline.example",
    "nora.txt": "Nora Beck\nTidewater Labs\nnora@tidewaterlabs.example",
    "priya.txt": "Can you send the deck?\n\nPriya\npriya.raman@northwindtools.example",
}


def person(name, company, email, phone=None) -> dict:
    return {"name": name, "title": None, "company": company, "email": email, "phone": phone}


# file -> (the domain Claude looks up first, or None, and then its answer)
PEOPLE = {
    "farah.txt": (
        None,
        person("Farah Haddad", "Calloway Textiles", "farah.haddad@calloway.example"),
    ),
    "marcus.txt": (
        "fjordline.example",  # in companies.csv
        person("Marcus Lindahl", "Halden Marine Group", "marcus.lindahl@fjordline.example"),
    ),
    "nora.txt": (  # wrong on purpose: there is no phone number in her email
        None,
        person("Nora Beck", "Tidewater Labs", "nora@tidewaterlabs.example", "+1 212 555 0100"),
    ),
    "priya.txt": (  # wrong on purpose: the domain isn't in companies.csv, so this is a guess
        "northwindtools.example",
        person("Priya", "Northwindtools", "priya.raman@northwindtools.example"),
    ),
}


def pretend_claude(**request) -> Message:
    """Asks for the company first, like the real one, and then fills in the form."""
    messages = request["messages"]
    file = next(name for name, email in EMAILS.items() if email in messages[0]["content"])
    domain, answer = PEOPLE[file]
    if domain and len(messages) == 1:
        call = {"type": "tool_use", "id": "toolu_1", "name": "lookup_company"}
        stop, block = "tool_use", {**call, "input": {"domain": domain}}
    else:
        stop, block = "end_turn", {"type": "text", "text": json.dumps(answer)}
    return Message.model_validate(
        {
            "id": "msg_test",
            "type": "message",
            "role": "assistant",
            "model": "claude-haiku-5-5",
            "content": [block],
            "stop_reason": stop,
            "stop_sequence": None,
            "usage": {"input_tokens": 1000, "output_tokens": 100},
        }
    )


@pytest.fixture
def run(monkeypatch, tmp_path):
    """run() runs the whole program and returns the table: {file: row}."""
    inbox = tmp_path / "emails"
    inbox.mkdir()
    for name, email in EMAILS.items():
        (inbox / name).write_text(email)
    monkeypatch.setattr(program, "EMAILS", inbox)
    monkeypatch.setattr(program, "TABLE", tmp_path / "contacts.csv")
    monkeypatch.setattr(door, "LOG", tmp_path / "calls.jsonl")
    monkeypatch.setattr(door, "create", pretend_claude)

    def once() -> dict:
        program.main()
        return {row["file"]: row for row in program.rows()}

    return once


def test_every_email_gets_a_row(run):
    assert list(run()) == list(EMAILS)


def test_values_from_the_email_are_not_marked(run):
    assert run()["farah.txt"]["please check"] == ""


def test_a_company_from_my_customer_list_is_not_marked(run):
    row = run()["marcus.txt"]
    assert row["company"] == "Halden Marine Group"
    assert row["please check"] == ""


def test_an_invented_phone_number_is_marked(run):
    assert run()["nora.txt"]["please check"] == "phone"


def test_a_guess_after_a_failed_lookup_is_marked(run):
    assert run()["priya.txt"]["please check"] == "company"


def test_every_row_says_its_cost_and_its_prompt(run):
    table = run()
    assert float(table["farah.txt"]["cents"]) == 0.015  # one call
    assert float(table["marcus.txt"]["cents"]) == 0.03  # two calls: the lookup, then the answer
    git = subprocess.run(["git", "hash-object", PROMPT], capture_output=True, text=True, check=True)
    assert git.stdout.startswith(table["farah.txt"]["prompt"])


def test_a_failed_email_does_not_stop_the_others(run, monkeypatch):
    def busy(**request):
        if EMAILS["marcus.txt"] in request["messages"][0]["content"]:
            raise RuntimeError("Overloaded")
        return pretend_claude(**request)

    monkeypatch.setattr(door, "create", busy)
    with pytest.raises(SystemExit, match="Missing: marcus.txt"):
        run()
    assert len(program.rows()) == 3
    monkeypatch.setattr(door, "create", pretend_claude)
    assert len(run()) == 4  # the next run only reads what's missing
