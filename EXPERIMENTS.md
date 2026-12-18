# Experiments

Every number below is copied from `logs/calls.jsonl`.

## Week 1 · one prompt, one setting at a time

- Prompt: "In two sentences, what is a context window?"
- Model: claude-haiku-5-5 · 2026-12-18
- Baseline: `max_tokens` 400, no system prompt, default effort
- Spread: the baseline's 4 runs gave 77 to 87 tokens out

### First pass

| Run             | Stop       |  In | Out | Secs | Finding                              |
| --------------- | ---------- | --: | --: | ---: | ------------------------------------ |
| baseline        | end_turn   |  20 |  79 | 0.96 | The yardstick for the rows below     |
| baseline again  | end_turn   |  20 |  77 | 0.68 | Same request: 2 fewer tokens out     |
| max_tokens 40   | max_tokens |  20 |  40 | 0.50 | Stopped at the cap: out = 40         |
| max_tokens 2000 | end_turn   |  20 |  84 | 0.82 | Inside the spread                    |
| system prompt   | end_turn   |  34 | 209 | 1.37 | +14 in; out 122 over the spread      |
| effort low      | end_turn   |  20 |  79 | 0.77 | Inside the spread                    |
| effort high     | end_turn   |  20 |  80 | 0.79 | Inside the spread                    |

### Second pass: which results came back?

| Run             | Stop       |  In | Out | Secs | Finding                              |
| --------------- | ---------- | --: | --: | ---: | ------------------------------------ |
| baseline        | end_turn   |  20 |  87 | 0.80 | Same request: 87 this time           |
| baseline again  | end_turn   |  20 |  81 | 0.74 | Same request: 81 this time           |
| max_tokens 40   | max_tokens |  20 |  40 | 0.47 | Again cut at 40                      |
| max_tokens 2000 | end_turn   |  20 |  84 | 0.78 | Again inside the spread              |
| system prompt   | end_turn   |  34 | 124 | 0.96 | Again 37 over the spread             |
| effort low      | end_turn   |  20 |  91 | 1.13 | This time 4 over the spread          |
| effort high     | end_turn   |  20 |  82 | 1.04 | Again inside the spread              |
| temperature 0.2 | rejected   |   - |   - |    - | 400, and no row in the log           |

## One conversation, three turns

| Request | Messages |  In | Out | Finding                                |
| ------- | -------: | --: | --: | -------------------------------------- |
| 1       |        1 |  20 |  78 | One question                           |
| 2       |        3 | 118 |  57 | Request 1 again, and 98 new tokens     |
| 3       |        5 | 193 |  71 | 118 of these 193 were in request 2     |

Input billed over the three requests: 331 tokens.
