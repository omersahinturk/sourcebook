"""Emails go in, a table of contacts comes out.

uv run python -m reader
"""

import csv
import sys
from pathlib import Path

from reader.pipeline import COLUMNS, read_one
from warmups.extract import PROMPT
from warmups.inbox import STOP

EMAILS = Path("samples/emails")
TABLE = Path("contacts.csv")


def rows() -> list[dict]:
    if not TABLE.exists():
        return []
    with TABLE.open(newline="") as file:
        return list(csv.DictReader(file))


def save(row: dict) -> None:
    new = not TABLE.exists()
    with TABLE.open("a", newline="") as file:
        table = csv.DictWriter(file, COLUMNS)
        if new:
            table.writeheader()
        table.writerow(row)


def main() -> None:
    prompt = PROMPT.read_text()
    files = sorted(EMAILS.glob("*.txt"))
    done, missing, cost = {row["file"] for row in rows()}, [], 0.0
    for file in files:
        if file.name in done:
            continue
        try:
            row = read_one(file, prompt)
        except Exception as problem:
            print(f"{file.name}  {type(problem).__name__}: {problem}"[:110])
            if getattr(problem, "status_code", None) in STOP:
                sys.exit("Every other email would fail, too, so I stop here.")
            missing.append(file.name)
            continue
        save(row)
        cost += row["cents"] or 0
        mark = f"   <- please check: {row['please check']}" if row["please check"] else ""
        print(f"{file.name}  {row['name']}, {row['company']}{mark}")
    print(f"{len(rows())} of {len(files)} emails are in {TABLE}. This run: {cost:.3f} cents.")
    if missing:
        sys.exit(f"Missing: {', '.join(missing)}. Run it again later.")


if __name__ == "__main__":
    main()
