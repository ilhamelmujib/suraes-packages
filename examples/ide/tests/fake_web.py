#!/usr/bin/env python3
"""A small web server for the tests of requests in `.http` files. It listens on 127.0.0.1 only, on a port of its own
choice that it writes to the file given as the one argument. Standard library only.

  /json      a JSON object on one line
  /echo      says the method, the header X-Test and the body it got, as JSON
  /redirect  302 to /json
  /big       a body of 1.5 MB
  /bin       a PNG's first bytes
  /slow      waits 20 seconds
  anything else: 404 with a word
"""
import json
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def reply(self, status, body, kind="application/json", extra=None):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def handle_any(self):
        n = int(self.headers.get("Content-Length") or 0)
        got = self.rfile.read(n).decode("utf-8") if n else ""
        p = self.path
        if p.startswith("/json"):
            self.reply(200, b'{"name":"Ada","tags":["a","b"],"nested":{"ok":true,"none":null},"empty":[]}')
        elif p.startswith("/echo"):
            say = {"method": self.command, "test": self.headers.get("X-Test", ""), "type": self.headers.get("Content-Type", ""), "body": got, "path": p}
            self.reply(201, json.dumps(say).encode())
        elif p.startswith("/redirect"):
            self.reply(302, b"", "text/plain", {"Location": "/json"})
        elif p.startswith("/big"):
            self.reply(200, b"a" * 1500000, "text/plain")
        elif p.startswith("/bin"):
            self.reply(200, b"\x89PNG\r\n\x1a\n\x00\x00\xff\xfe", "image/png")
        elif p.startswith("/slow"):
            time.sleep(20)
            self.reply(200, b"late", "text/plain")
        else:
            self.reply(404, b"nothing here", "text/plain")

    do_GET = do_POST = do_PUT = do_DELETE = do_PATCH = handle_any

    def log_message(self, *args):
        pass


server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
server.daemon_threads = True
with open(sys.argv[1], "w") as f:
    f.write(str(server.server_address[1]))
server.serve_forever()
