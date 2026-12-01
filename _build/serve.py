#!/usr/bin/env python3
"""Local preview that mimics Vercel (cleanUrls + trailingSlash).

    python3 _build/serve.py [port]     ->  http://localhost:8080/es/
"""
import http.server
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

import json

with open(os.path.join(ROOT, "vercel.json"), encoding="utf8") as _f:
    GLOBAL_HEADERS = [(h["key"], h["value"]) for h in json.load(_f)["headers"][0]["headers"]]


class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        for k, v in GLOBAL_HEADERS:  # same security headers as production (incl. CSP)
            self.send_header(k, v)
        super().end_headers()

    def translate_path(self, path):
        p = super().translate_path(path)
        if os.path.isfile(p):
            return p
        stripped = p.rstrip("/")
        if os.path.isdir(p) and os.path.isfile(os.path.join(p, "index.html")):
            return p
        if os.path.isfile(stripped + ".html"):
            return stripped + ".html"
        return p

    def send_head(self):
        # /es/nosotros  ->  /es/nosotros/ (trailingSlash)
        path = self.path.split("?")[0].split("#")[0]
        fs = super().translate_path(path)
        if not path.endswith("/") and not os.path.isfile(fs) and (
            os.path.isfile(fs + ".html") or os.path.isfile(os.path.join(fs, "index.html"))
        ):
            self.send_response(308)
            self.send_header("Location", path + "/")
            self.end_headers()
            return None
        if path.endswith("/") and os.path.isdir(fs) and not os.path.isfile(os.path.join(fs, "index.html")):
            alt = fs.rstrip("/") + ".html"
            if os.path.isfile(alt):
                self.path = path.rstrip("/") + ".html"
        return super().send_head()


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
