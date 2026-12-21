# Changelog

One entry per tag, newest first. Say what changed and which number it moved,
so a reviewer can see how the system grew. Copy the v0.1 block for each new tag.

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
