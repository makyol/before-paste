#!/usr/bin/env python3
"""Demo page for before-paste. Nothing is written to disk."""

from __future__ import annotations

import html
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

from before_paste import redact

HOST = "127.0.0.1"
PORT = 8788
MAX_BODY = 200_000
SAMPLE = (
    "Send the notes to ada@example.com or +1 415 555 0134.\n"
    "The staging key is sk-abcDEF1234567890xyz_12.\n"
)

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>before-paste</title>
<meta name="description" content="Strip emails, phone numbers, and API keys from text before you paste it into a chat.">
<style>
  body {{ font: 16px/1.45 ui-sans-serif, system-ui, sans-serif; max-width: 40rem; margin: 2.5rem auto; padding: 0 1rem; }}
  textarea {{ width: 100%; min-height: 9rem; box-sizing: border-box; font: 14px/1.4 ui-monospace, monospace; }}
  pre {{ white-space: pre-wrap; padding: 0.8rem 1rem; border: 1px solid #8884; }}
  button {{ margin-top: 0.8rem; padding: 0.4rem 0.8rem; }}
</style>
</head>
<body>
<h1>before-paste</h1>
<p>Paste notes here. Emails, phone numbers, and common API keys are replaced before you copy the result into a chat. The count is the whole product: <strong>{count}</strong></p>
<p>This page does not store what you paste. It also misses secrets that do not look like an email, a US-style phone number, or a known key prefix.</p>
<form method="post">
  <textarea name="text">{body}</textarea>
  <button type="submit">Redact</button>
</form>
<pre>{result}</pre>
<p>Run it locally, with no upload: <a href="https://github.com/makyol/before-paste">github.com/makyol/before-paste</a></p>
<p><code>python3 before_paste.py notes.txt</code></p>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path.split("?", 1)[0] == "/healthz":
            self._send(200, "text/plain; charset=utf-8", b"ok\n")
            return
        self._page(SAMPLE)

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", "0") or 0)
        if length > MAX_BODY:
            self._send(413, "text/plain; charset=utf-8", b"too large\n")
            return
        raw = self.rfile.read(length).decode("utf-8", "replace")
        text = (parse_qs(raw, keep_blank_values=True).get("text") or [""])[0][:100_000]
        self._page(text)

    def _page(self, text: str) -> None:
        result = redact(text)
        body = PAGE.format(
            count=html.escape(result.line),
            body=html.escape(text),
            result=html.escape(result.text),
        ).encode()
        self._send(200, "text/html; charset=utf-8", body)

    def _send(self, status: int, content_type: str, body: bytes) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt: str, *args) -> None:
        return


if __name__ == "__main__":
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
