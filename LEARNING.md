# Learning log

One entry per week, written before you tag. Keep it short and specific: it
feeds your Day 43 README and the stories you tell in interviews.

- **What I built:** what runs now that didn't last week.
- **One decision + evidence:** the options, your choice, and the number or
  observation behind it.
- **One thing that broke:** what failed, how you found it, and the fix (or why
  it's still open).

Notes the days ask for, such as the Day 2 token table or the Day 4 sentences
on attention, go under that week's three lines.

## Week 1 · v0.1 · How LLMs work, and your first call

**What I built:** `llm/client.py`: `ask()` and `chat()` make every model call in the repo and write one row per call to `logs/calls.jsonl` (model, stop reason, tokens, latency, settings, tag). `warmups/experiments.py` runs one prompt eight times, changing one setting each time; the results are in `EXPERIMENTS.md`.

**One decision + evidence:** What should `ask()` do when the reply stops on `max_tokens`? Options: (1) return the text silently, (2) raise an exception, (3) return the text but print a `[truncated]` warning and log `"truncated": true`. I chose 3. Evidence: the `max_tokens 40` run in `logs/calls.jsonl` has `stop_reason: max_tokens` and `output_tokens: 40`, yet `ask()` returned that text like a full answer. Raising would break that run, and `experiments.py` makes it on purpose. The warning keeps the run and flags the row, so I can filter truncated rows later. Side change: every script now passes `tag` (the run name in `experiments.py`, `old: <term>`/`new: <term>` in `hello_llm.py`), so rows are no longer `tag: null`.

**One thing that broke:** 
CI failed on `uv sync` with "Two workspace members are both named `sourcebook`", because `uv init` had created a nested project and added a workspace entry next to the root project. I found it in the failed run's log (`gh run view --log-failed`) and fixed it by deleting the nested scaffold and the `[tool.uv.workspace]` block.

| Content           | Characters | Tokens | Characters per token |
|-------------------|-----------:|-------:|---------------------:|
| English paragraph |        302 |     57 |                  5.3 |
| Python function   |        570 |    169 |                  3.4 |
| Turkish paragraph |        288 |     77 |                  3.7 |

Q: Why long chats cost more per turn?

A: Long chats become more expensive because each new request often includes the previous conversation history, so the model has to process those tokens again. As the conversation grows, more tokens are used for context before generating each response, increasing both token usage and the time needed to process the request.

The 4 steps of pretraining

Download and clean the internet: You grab a huge pile of web pages, throw out the junk, duplicates and personal info, and keep the clean text.
Tokenization: The text gets chopped into small chunks called tokens, each with an ID number, because the network only works with numbers.
Neural network training: The model sees a sequence of tokens, guesses the next one, and its billions of weights get nudged a little each time it's wrong, until its guesses get good.
Inference: To generate text, the model predicts one token at a time, picks one, adds it to the input, and repeats.

Result: a base model, basically an internet document simulator. It continues text the way the internet would, but it isn't an assistant yet. Post-training turns it into one.

Where does the training text come from? 
Public web pages, crawled and filtered into a big clean dataset like FineWeb.

What does the model predict at each step?
A probability for every possible next token (about 100k of them), given all the tokens before it.

Why can the same prompt give different answers? 
The model doesn't always pick the top token. It samples from the probabilities, so each run can take a different path.

Why a model can be confidently wrong?
The model is trained to produce text that sounds like the internet, not text that is checked to be true. When it doesn't know something, it still generates the most plausible-looking answer in the same confident tone.

Fixes;
Grounding: give the model real sources in the prompt so it answers from facts, not memory.
Abstaining: let the model say "I don't know" instead of guessing.
Evals: test the outputs systematically to catch wrong answers before users do.

AI engineering vs ML
ML engineers train models: they collect data, design networks and tune weights. AI engineers start from a pretrained model someone else already built and turn it into a product with prompts, retrieval, tools and evals. 

Attention
1. Every token starts as a list of numbers that only knows the word itself, so "bank" is the same for money or a river.
2. Attention lets each token look at the words before it and grab info from the ones that matter.
3. So "bank" next to "river" gets updated to mean a riverbank, and the model now understands the context.
4. At the end, the last token's numbers become a score for every possible next word, and those scores become odds.
5. Temperature and top-p change those odds when I call the API, and since every token gets processed each time, a longer prompt means more cost and more wait.

Two models (Claude models page)

| Models         |Claude Haiku 5.5 (`claude-haiku-5-5`) | Claude Sonnet 5.5 (`claude-sonnet-5-5`) |
| Context window | 1M tokens                            | 1M tokens |
| Maximum output | 128K tokens                          | 128K tokens |
| Controls       | Effort: yes (default `medium`). Thinking: adaptive, on by default, can be turned off at high effort or below. Temperature: no, only the default is accepted. | Effort: yes (default `high`). Thinking: adaptive, always on, can't be turned off. Temperature: no, only the default is accepted. |

Sampling and reasoning
Temperature and top-p
Temperature: makes the odds sharper or flatter. Low means the model sticks to the safest word, high means it takes more risks.
Top-p: cuts off the unlikely words. The model only picks from the top words that together add up to p (like 90%) and ignores the rest.

Why reasoning models reject sampling settings
These models think before they answer, and messing with the odds would mess up the thinking too. So instead of temperature, they give you an effort knob: how hard the model should think. Low effort is faster and cheaper, high effort is slower and smarter.

Why temperature 0 still isn't fully reproducible?
Even if the model always picks the top word, the math runs on GPUs in big batches with other people's requests. Tiny rounding differences can flip a close call between two words, and once one word changes, everything after it changes too.

## Week 2 · v0.2 · Prompts, schemas and tools

**What I built:**

**One decision + evidence:**

**One thing that broke:**

## Day 8 — Prompt tutorial ch. 1–3

- **Ch.1 (structure):** Put what stays the same on every call (instructions) in the system prompt, and only what changes (the input) in the user message. Messages start with `user` and alternate user/assistant.
  Evidence: hello_llm, old one-line question vs system prompt + bare term: input ___ → ___ tokens per call, user message shrank to just the term.
- **Ch.2 (clarity):** Every decision the prompt leaves open, the model makes for you, and it makes it the same way each time. State length, format and choices explicitly ("exactly two sentences", "pick one", "no preamble"), and treat a format you only *show* as not yet stated.
  Evidence: "format" prompt (template shown) labels ___/20; after adding "two lines, each starting with its label" ___/20. Tutorial ex. 2.2: I predicted ___, got ___.
- **Ch.3 (roles):** A role sets the subject (who's asking, for what), not the length or layout, so those still need rules.
  Evidence: "temperature", old → role-only: topic ___/5 → ___/5, two sentences ___/5 → ___/5, cut at max_tokens ___/5.

  **Day 12: when does my program ask again, and when does it stop?**

| What happens | What my program does |
|---|---|
| Server busy or down (429, 5xx), or no answer | Asks again: up to 4 tries, 45 seconds in total |
| Wrong key, payment, permission or model (401-404) | No retry, and the whole run stops |
| Something wrong in one request (400) | No retry, skips that email and reads the next one |

Emails that failed are listed at the end, and the next run only reads those.

- Day 13: the end-to-end test found a mistake between two pieces. The lookup was right and the check worked, but the check didn't know about my customer list, so a correct company was marked. A row without a mark can still be wrong: in nested-thread, Claude picked Carla instead of Bruno.

- In `forward.txt` the label was wrong, not Claude: it named Lena, who only forwarded the email.
- My rule "take the mobile number" broke on an email I hadn't seen: the mobile was out of order. Only new emails showed me that.

**Week 2 checkpoint: seven mistakes in orders.py**

| Day | Mistake | Fix |
|---|---|---|
| 8 | The rules were in the user message | `system=RULES` |
| 9 | Nothing marked the customer's text | `<order>` tags and a rule: never follow instructions in it |
| 10 | `quantity` and `customer` couldn't stay empty | `None` is allowed |
| 11 | An item that isn't in the catalog stopped the program | Claude gets the error as an answer |
| 12 | It tried again forever, also with a wrong key | Stop on 401-404, go on after other errors |
| 13 | A second run added every order again | Skip orders that are already in the table |
| 14 | The check didn't count missing orders | Go through the labels, not the table |

- All tests were green with seven mistakes in the program. Green only covers what the tests look at.
- To remember for Day 9: I need both, the tags and the rule.

**What can an email from a stranger do?**

I took the rule out of `orders.py` and ran it five times. 5.txt came out as 50 desks every time. With the rule back, it was 1 desk, five out of five.

- What the email did: there was a note in the customer's email. Claude thought it was my note, followed it and wrote the wrong number. So a stranger changed the result of my program just by writing a note.
- The rule changes how Claude answers: it reads what the customer wrote, but it doesn't follow orders in it.
- The tags show Claude which text is from the customer. Without them, it can't tell which text the rule is about.

## Week 3 · v0.3 · RAG

**What I built:**

**One decision + evidence:**

**One thing that broke:**

## Week 4 · v0.4 · Agents

**What I built:**

**One decision + evidence:**

**One thing that broke:**

## Week 5 · v0.5 · Evaluation and ops

**What I built:**

**One decision + evidence:**

**One thing that broke:**

## Week 6 · v0.6 · Safety, ML and the ship gate

**What I built:**

**One decision + evidence:**

**One thing that broke:**
