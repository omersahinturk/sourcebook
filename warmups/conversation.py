"""Day 7: one conversation, three turns. Every request re-sends the whole list."""

from llm.client import chat

QUESTIONS = [
    "In two sentences, what is a context window?",
    "In one sentence, what happens when a chat grows past it?",
    "In one sentence, how would I notice that in my log?",
]

messages = []
for q in QUESTIONS:
    messages.append({"role": "user", "content": q})
    answer = chat(messages, tag="conversation")
    messages.append({"role": "assistant", "content": answer})
    print(answer, end="\n\n")
