"""Day 12: reads every email, whatever happens. The next run only reads what's still missing.

uv run python -m warmups.inbox
"""

import json
import sys
from pathlib import Path

import yaml

from warmups.extract import PROMPT, extract
from warmups.signatures import SIGNATURES

DONE = Path("logs/inbox.json")
STOP = {401, 402, 403, 404}  # the next email would fail, too


def main() -> None:
    cfg = yaml.safe_load(PROMPT.read_text())
    done = json.loads(DONE.read_text()) if DONE.exists() else {}
    missing = []
    for name, text in SIGNATURES.items():
        if name in done:
            continue
        try:
            contact = extract(cfg, text)
        except Exception as problem:
            print(f"{name}  {type(problem).__name__}: {problem}"[:110])
            if getattr(problem, "status_code", None) in STOP:
                sys.exit("Every other email would fail, too, so I stop here.")
            missing.append(name)
            continue
        done[name] = contact.model_dump()
        DONE.parent.mkdir(exist_ok=True)
        DONE.write_text(json.dumps(done, indent=1, ensure_ascii=False) + "\n")  # after every email
        print(f"{name}  {contact.name}, {contact.company}")
    print(f"{sum(name in done for name in SIGNATURES)} of {len(SIGNATURES)} emails are in {DONE}.")
    if missing:
        sys.exit(f"Missing: {', '.join(missing)}. Run it again later.")


if __name__ == "__main__":
    main()
