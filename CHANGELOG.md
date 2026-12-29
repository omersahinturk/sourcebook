# Changelog

One entry per tag, newest first. Say what changed and which number it moved,
so a reviewer can see how the system grew. Copy the v0.1 block for each new tag.

## v0.2 · 2026-12-29

### Added

- `data/kubernetes-docs/`: the documents for Week 3. `data/README.md` gives source and license.
- `reader/`: one command reads every email in `samples/emails/` into `contacts.csv`.
- `reader/accuracy.py`: compares the table with `samples/labels.json`, field by field.
- 20 labeled emails. An AI drafted the labels, and I checked them against the emails.
- Prompt versions 11 to 13: who the contact is in a thread, and which phone number to take.

### Measured

n = 20, so one email is 5 points.

- Prompt v10, 15 emails: name, title, company and email 14/15, phone 12/15.
- Prompt v12, same 15 emails: 15/15 in every field.
- Prompt v12, 5 emails it had never seen: name and title 5/5, company, email and phone 4/5.
- Prompt v13, all 20 emails: name, title and phone 20/20, company and email 19/20.
- Reading all 20 emails costs about $0.006.

### Known issues

- `reply-on-top.txt`: the sender's address is only in the quoted text, so email and company stay empty.
- I wrote v13 after seeing all 20 emails, so its numbers are a best case.

## v0.1.1 · 2026-12-21

### Added

- README "Run it" section: clone, `uv sync`, `.env`, one command that makes calls.
- `hello_llm` now goes through `llm.client`, so its calls are logged.
- `ask()`/`chat()` print `[truncated]` and log `"truncated": true` when a reply stops on `max_tokens`.
- Every script passes `tag`, so log rows say which run made them.
- Week 1 "What I built" and decision in `LEARNING.md`; Day 8 warm-up.

### Fixed

- Lint W292 (no newline at end of `warmups/hello_llm.py`).

### Known issues

- `truncated` only exists on rows logged from v0.1.1 on.

## v0.1 · YYYY-MM-DD

### Added

- What now runs that didn't before.

### Measured

- The numbers this release produced, each with its n.

### Known issues

- What's still broken or untested.
