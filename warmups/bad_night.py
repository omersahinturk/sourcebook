"""Day 12: a small server on your own computer that fails on purpose. Nothing goes to Claude.

uv run python -m warmups.bad_night    two bad nights for warmups/inbox.py
"""

import contextlib
import io
import json
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import llm.client as door
from warmups import inbox
from warmups.signatures import SIGNATURES

ERRORS = {
    400: ("invalid_request_error", "prompt is too long"),
    401: ("authentication_error", "invalid x-api-key"),
    529: ("overloaded_error", "Overloaded"),
}
SOMEBODY = dict.fromkeys(["title", "company", "email", "phone"]) | {"name": "Somebody"}


class BadServer(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, status_for):
        super().__init__(("127.0.0.1", 0), Handler)
        self.status_for = status_for  # question -> status code
        self.questions = []
        threading.Thread(target=self.serve_forever, daemon=True).start()


class Handler(BaseHTTPRequestHandler):
    def do_POST(self) -> None:
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        question = body["messages"][0]["content"]
        self.server.questions.append(question)
        status = self.server.status_for(question)
        self.reply(status, body["model"])

    def reply(self, status: int, model: str) -> None:
        if status == 200:
            data = {
                "id": "msg_bad_night",
                "type": "message",
                "role": "assistant",
                "model": model,
                "content": [{"type": "text", "text": json.dumps(SOMEBODY)}],
                "stop_reason": "end_turn",
                "stop_sequence": None,
                "usage": {"input_tokens": 1, "output_tokens": 1},
            }
        else:
            kind, message = ERRORS[status]
            data = {"type": "error", "error": {"type": kind, "message": message}}
        payload = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, *args) -> None:
        pass  # no line per request


@contextlib.contextmanager
def bad_server(status_for):
    """Your own client, with your timeouts and retries, but it talks to the bad server."""
    server, real, log = BadServer(status_for), door.client, door.LOG
    with tempfile.TemporaryDirectory() as folder:
        door.client = real.with_options(
            base_url=f"http://127.0.0.1:{server.server_port}", api_key="not-a-real-key"
        )
        door.LOG = Path(folder) / "calls.jsonl"  # your real log stays clean
        try:
            yield server
        finally:
            door.client, door.LOG = real, log
            server.shutdown()


def night(title: str, status_for) -> None:
    print(f"--- {title}")
    real = inbox.DONE
    with tempfile.TemporaryDirectory() as folder, bad_server(status_for) as server:
        inbox.DONE = Path(folder) / "inbox.json"  # your real results stay as they are
        try:
            with contextlib.redirect_stdout(io.StringIO()) as out:
                try:
                    inbox.main()
                except SystemExit as stop:
                    print(stop)
        finally:
            inbox.DONE = real
        lines = out.getvalue().replace(f"{folder}/", "").splitlines()
        print("\n".join(line for line in lines if not line.startswith("[end_turn]")))
        asked = sum(any(text in q for q in server.questions) for text in SIGNATURES.values())
        print(
            f"=> asked about {asked} of {len(SIGNATURES)} emails, {len(server.questions)} calls\n"
        )


def two_nights() -> None:
    busy, too_long = list(SIGNATURES.values())[2:4]

    def first(question: str) -> int:
        return 529 if busy in question else 400 if too_long in question else 200

    night("night 1: busy at the 3rd email, and the 4th is too long", first)
    night("night 2: the key is wrong", lambda _: 401)


if __name__ == "__main__":
    two_nights()
