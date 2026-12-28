"""One email, step by step: ask Claude, then check. Out comes a row for the table."""

import json
import re
from hashlib import sha1
from pathlib import Path

import yaml

import llm.client as door
from warmups.contact import Contact
from warmups.extract import check, extract_with_calls

COLUMNS = ["file", *Contact.model_fields, "please check", "prompt", "cents"]


def read_one(file: Path, prompt: str) -> dict:
    """An email goes in, a row comes out."""
    before = len(calls_so_far())
    email = file.read_text()
    contact, calls = extract_with_calls(yaml.safe_load(prompt), email)
    marks = [*check(contact), *please_check(contact, email, calls)]
    return {
        "file": file.name,
        **contact.model_dump(),
        "please check": " ".join(dict.fromkeys(marks)),  # each field once
        "prompt": version_of(prompt),
        "cents": cents(calls_so_far()[before:]),
    }


def please_check(contact: Contact, email: str, calls: list) -> list[str]:
    """Every value needs a source: the email, or my own customer list."""
    from_my_list = [result["company"] for _, _, result in calls if result["ok"]]
    return not_in("\n".join([email, *from_my_list]), contact)


def not_in(source: str, contact: Contact) -> list[str]:
    """The fields whose value isn't in the source text."""
    text = source.lower()
    without_addresses = re.sub(r"\S+@\S+", "", text)  # an address doesn't name the company
    missing = []
    for field, value in contact:
        place = text if field == "email" else without_addresses
        if value and value.lower() not in place:
            missing.append(field)
    return missing


def version_of(prompt: str) -> str:
    """The ID that Git gives this text: "git show ID" prints the prompt that wrote a row."""
    text = prompt.encode()
    return sha1(b"blob %d\0" % len(text) + text).hexdigest()[:8]


def calls_so_far() -> list[dict]:
    """The client writes one line into the log for every call to Claude."""
    if not door.LOG.exists():
        return []
    return [json.loads(line) for line in door.LOG.read_text().splitlines()]


def cents(calls: list[dict]) -> float | None:
    """What these calls cost. None when the client has no price for the model."""
    costs = [call["cost_usd"] for call in calls]
    if None in costs:
        return None
    return round(sum(map(float, costs)) * 100, 4)
