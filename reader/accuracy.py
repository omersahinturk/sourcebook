"""How often is my table right? It compares contacts.csv with the labels that a person wrote.

uv run python -m reader.accuracy
"""

import csv
import json
import sys
from pathlib import Path

from warmups.contact import Contact

TABLE, LABELS = Path("contacts.csv"), Path("samples/labels.json")
RESULTS = Path("samples/accuracy.json")
FIELDS = list(Contact.model_fields)


def same(field: str, value: str | None, label: str | None) -> bool:
    """Do the table and the label say the same thing? You decide what counts as the same."""
    if field == "phone" and value and label:
        return "".join(c for c in value if c.isdigit()) == "".join(c for c in label if c.isdigit())
    return value == label


def mistakes(rows: dict, labels: dict) -> list[dict]:
    """Every field where the table and the label differ. A missing email is wrong everywhere."""
    wrong = []
    for name, label in labels.items():
        row = rows.get(name)
        for field in FIELDS:
            value = (row[field] or None) if row else "(not in the table)"
            if not row or not same(field, value, label[field]):
                wrong.append({"file": name, "field": field, "table": value, "label": label[field]})
    return wrong


def main() -> None:
    if not TABLE.exists():
        sys.exit(f"There is no {TABLE} yet. Run this first: uv run python -m reader")
    with TABLE.open(newline="", encoding="utf-8") as file:
        rows = {row["file"]: row for row in csv.DictReader(file)}
    labels = json.loads(LABELS.read_text(encoding="utf-8"))
    prompts = sorted({row["prompt"] for name, row in rows.items() if name in labels})
    if len(prompts) > 1:
        sys.exit(f"Rows from {len(prompts)} versions of the prompt: {', '.join(prompts)}")
    wrong = mistakes(rows, labels)
    for one in wrong:
        print(f"{one['file']}, {one['field']}")
        print(f"  table: {one['table']}\n  label: {one['label']}")
    without = [name for name in rows if name not in labels]
    if without:
        print(f"No label yet, so not counted: {', '.join(without)}")
    result = {"prompt": prompts[0] if prompts else None, "emails": len(labels)}
    print()
    for field in FIELDS:
        result[field] = len(labels) - sum(one["field"] == field for one in wrong)
        print(f"{field:8} {result[field]} of {len(labels)}")
    text = json.dumps(result | {"wrong": wrong}, indent=1, ensure_ascii=False)
    RESULTS.write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
