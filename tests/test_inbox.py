"""Offline tests for warmups/inbox.py: extract() is a stand-in, so no call goes out."""

import json

import pytest

from warmups import inbox
from warmups.contact import Contact

EMAILS = {"a": "email a", "b": "email b", "c": "email c"}


class Failed(Exception):
    def __init__(self, status_code: int):
        super().__init__(f"status {status_code}")
        self.status_code = status_code


@pytest.fixture
def run(monkeypatch, tmp_path):
    """run(errors) reads the inbox once. errors: {email text: status code}. Returns what was asked."""
    monkeypatch.setattr(inbox, "SIGNATURES", EMAILS)
    monkeypatch.setattr(inbox, "DONE", tmp_path / "inbox.json")

    def once(errors: dict) -> list[str]:
        asked = []

        def extract(cfg, text):
            asked.append(text)
            if text in errors:
                raise Failed(errors[text])
            return Contact(name=text, title=None, company=None, email=None, phone=None)

        monkeypatch.setattr(inbox, "extract", extract)
        try:
            inbox.main()
        except SystemExit as stop:
            once.said = str(stop)
        return asked

    once.said = ""
    return once


def test_goes_on_and_names_the_missing_one(run):
    assert run({"email b": 529}) == ["email a", "email b", "email c"]
    assert "Missing: b" in run.said
    assert set(json.loads(inbox.DONE.read_text())) == {"a", "c"}


def test_next_run_reads_only_what_is_missing(run):
    run({"email b": 529})
    assert run({}) == ["email b"]
    assert run({}) == []


def test_a_code_in_stop_ends_the_run(run, monkeypatch):
    monkeypatch.setattr(inbox, "STOP", {401})
    assert run({text: 401 for text in EMAILS.values()}) == ["email a"]
