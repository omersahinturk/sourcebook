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

**What I built:**

**One decision + evidence:**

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

## Week 2 · v0.2 · Prompts, schemas and tools

**What I built:**

**One decision + evidence:**

**One thing that broke:**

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
