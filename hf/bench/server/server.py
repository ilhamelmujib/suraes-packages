#!/usr/bin/env python3
"""A fast local stand-in for the Hub, to measure the clients without the network.

    python3 server.py DIR [PORT]

DIR holds the files of one repository, `bench/model`: every file in it is served like the
Hub serves them (a file of 10 MB or more as an LFS file: a redirect to /cdn/ with
X-Linked-Etag and Range; a smaller one directly with the git-style ETag), with the
repository's tree and revision API. Files are sent with sendfile, so the server is never
the slow side. Prints the port, and stays until stopped.
"""
import hashlib
import json
import os
import socketserver
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.abspath(sys.argv[1])
REPO = "bench/model"
COMMIT = "0123456789abcdef0123456789abcdef01234567"
LFS_FROM = 10 * 1024 * 1024
ETAGS = {}


def etag(name):
    if name not in ETAGS:
        h = hashlib.sha256() if os.path.getsize(os.path.join(ROOT, name)) >= LFS_FROM else hashlib.sha1()
        with open(os.path.join(ROOT, name), "rb") as f:
            while True:
                b = f.read(1 << 20)
                if not b:
                    break
                h.update(b)
        ETAGS[name] = h.hexdigest()
    return ETAGS[name]


def names():
    out = []
    for d, _, fs in os.walk(ROOT):
        for f in fs:
            out.append(os.path.relpath(os.path.join(d, f), ROOT))
    return sorted(out)


class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):
        pass

    def send_json(self, obj, head=False):
        b = json.dumps(obj).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        if not head:
            self.wfile.write(b)

    def send_file(self, name, head, ranged):
        p = os.path.join(ROOT, name)
        size = os.path.getsize(p)
        lo, hi, status = 0, size - 1, 200
        rng = self.headers.get("Range")
        if ranged and rng and rng.startswith("bytes="):
            a, _, b = rng[6:].partition("-")
            lo = int(a or 0)
            hi = min(int(b), size - 1) if b else size - 1
            status = 206
        self.send_response(status)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("ETag", '"%s"' % etag(name))
        self.send_header("X-Repo-Commit", COMMIT)
        if status == 206:
            self.send_header("Content-Range", "bytes %d-%d/%d" % (lo, hi, size))
        self.send_header("Content-Length", str(hi - lo + 1))
        self.end_headers()
        if head:
            return
        self.wfile.flush()
        with open(p, "rb") as f:
            fd = f.fileno()
            sent = lo
            while sent <= hi:
                n = os.sendfile(self.connection.fileno(), fd, sent, min(hi + 1 - sent, 1 << 24))
                if n == 0:
                    break
                sent += n

    def do_HEAD(self):
        self.route(True)

    def do_GET(self):
        self.route(False)

    def route(self, head):
        path = self.path.split("?")[0]
        if path.startswith("/cdn/"):
            return self.send_file(path[5:].replace("%2F", "/"), head, True)
        if path.startswith("/api/models/%s/revision/" % REPO):
            files = []
            for n in names():
                s = os.path.getsize(os.path.join(ROOT, n))
                e = {"rfilename": n, "size": s, "blobId": etag(n)}
                if s >= LFS_FROM:
                    e["lfs"] = {"sha256": etag(n), "size": s, "pointerSize": 134}
                files.append(e)
            return self.send_json({"id": REPO, "sha": COMMIT, "siblings": files}, head)
        if path.startswith("/api/models/%s/tree/" % REPO):
            out = []
            for n in names():
                sz = os.path.getsize(os.path.join(ROOT, n))
                e = {"type": "file", "oid": etag(n), "size": sz, "path": n}
                if sz >= LFS_FROM:
                    e["lfs"] = {"oid": etag(n), "size": sz, "pointerSize": 134}
                out.append(e)
            return self.send_json(out, head)
        pre = "/%s/resolve/" % REPO
        if path.startswith(pre):
            rest = path[len(pre):].split("/", 1)
            name = rest[1]
            if not os.path.isfile(os.path.join(ROOT, name)):
                self.send_response(404)
                self.send_header("X-Error-Code", "EntryNotFound")
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            size = os.path.getsize(os.path.join(ROOT, name))
            host = self.headers.get("Host")
            if size >= LFS_FROM:
                self.send_response(302)
                self.send_header("X-Repo-Commit", COMMIT)
                self.send_header("X-Linked-Etag", '"%s"' % etag(name))
                self.send_header("X-Linked-Size", str(size))
                self.send_header("ETag", '"%s"' % etag(name))
                self.send_header("Accept-Ranges", "bytes")
                self.send_header("Location", "http://%s/cdn/%s" % (host, name))
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            lo, hi, status = 0, size - 1, 200
            rng = self.headers.get("Range")
            if rng and rng.startswith("bytes=") and size > 0:
                a, _, b = rng[6:].partition("-")
                lo = int(a or 0)
                hi = min(int(b), size - 1) if b else size - 1
                status = 206
            self.send_response(status)
            self.send_header("X-Repo-Commit", COMMIT)
            self.send_header("ETag", '"%s"' % etag(name))
            self.send_header("Accept-Ranges", "bytes")
            if status == 206:
                self.send_header("Content-Range", "bytes %d-%d/%d" % (lo, hi, size))
            self.send_header("Content-Length", str(hi - lo + 1 if size else 0))
            self.end_headers()
            if not head and size:
                with open(os.path.join(ROOT, name), "rb") as f:
                    f.seek(lo)
                    self.wfile.write(f.read(hi - lo + 1))
            return
        self.send_response(404)
        self.send_header("Content-Length", "0")
        self.end_headers()


class S(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 128


if __name__ == "__main__":
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    s = S(("127.0.0.1", port), H)
    print(s.server_address[1], flush=True)
    s.serve_forever()
