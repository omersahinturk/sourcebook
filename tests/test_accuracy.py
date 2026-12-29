"""Day 14: does the program count the mistakes correctly? No calls to Claude.

uv run pytest tests/test_accuracy.py
"""

import json
from pathlib import Path

import pytest

from reader.accuracy import FIELDS, mistakes, same

OMAR = {
    "name": "Omar Haddad",
    "title": None,
    "company": "Haddad & Sons Plumbing",
    "email": "omar@haddad-plumbing.example",
    "phone": "512-555-0133",
}
ROW = {field: value or "" for field, value in OMAR.items()}  # a CSV has "" and not None


def test_a_row_like_its_label_has_no_mistakes():
    assert mistakes({"omar.txt": ROW}, {"omar.txt": OMAR}) == []


def test_a_wrong_value_is_one_mistake_in_its_own_field():
    wrong = mistakes({"omar.txt": ROW | {"name": "Nina"}}, {"omar.txt": OMAR})
    assert [(one["file"], one["field"]) for one in wrong] == [("omar.txt", "name")]


def test_an_email_missing_from_the_table_is_wrong_in_every_field():
    assert [one["field"] for one in mistakes({}, {"omar.txt": OMAR})] == FIELDS


@pytest.mark.parametrize("phone", ["512.555.0133", "512 555 0133", "(512) 555-0133"])
def test_the_same_phone_number_written_differently_is_right(phone):
    assert same("phone", phone, "512-555-0133")


def test_another_or_a_missing_phone_number_is_wrong():
    assert not same("phone", "512-555-0134", "512-555-0133")
    assert not same("phone", None, "512-555-0133")
    assert not same("phone", "512-555-0133", None)


def test_every_label_has_an_email_and_all_the_fields():
    for name, label in json.loads(Path("samples/labels.json").read_text(encoding="utf-8")).items():
        assert Path("samples/emails", name).exists(), name
        assert list(label) == FIELDS, name
