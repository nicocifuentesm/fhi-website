#!/usr/bin/env python3
"""Site quality gate. Serves the site locally (Vercel-like) and crawls it.

Fails (exit 1) on: non-200 URLs/assets, <img> without alt, invalid JSON-LD,
canonical != sitemap URL, missing hreflang targets, phone links, stale terms,
overlong titles/descriptions, missing security headers.

    python3 _build/check_site.py
"""
import base64
import hashlib
import http.server
import json
import re
import sys
import threading
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).parent))
import serve  # noqa: E402  (also chdirs to ROOT)

SITE = "https://www.fhi.cl"
STALE = re.compile(r"InSAR|GISTM|Maule|Región Metropolitana|Metropolitan Region", re.I)
REQUIRED_HEADERS = ["Content-Security-Policy", "X-Content-Type-Options", "Referrer-Policy"]


class QuietHandler(serve.Handler):
    def log_message(self, *args):
        pass


def start():
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), QuietHandler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}"


def main():
    srv, base = start()
    problems = []

    def get(u):
        try:
            r = urllib.request.urlopen(base + u, timeout=10)
            return r.status, r.read().decode("utf8", "ignore"), r.headers
        except urllib.error.HTTPError as e:
            return e.code, "", e.headers
        except Exception as e:  # noqa: BLE001
            return 0, str(e), {}

    st, sm, _ = get("/sitemap.xml")
    locs = re.findall(r"<loc>" + re.escape(SITE) + r"(/[^<]*)</loc>", sm)
    if st != 200 or not locs:
        problems.append(("/sitemap.xml", f"status {st} or empty"))
    loc_set = set(locs)
    seen, queue, pages = {}, list(locs) + ["/404.html"], 0
    while queue:
        u = queue.pop()
        if u in seen:
            continue
        st, body, hdr = get(u)
        seen[u] = st
        if st != 200:
            problems.append((u, f"status {st}"))
            continue
        if "text/html" not in hdr.get("content-type", ""):
            continue
        pages += 1
        for h in REQUIRED_HEADERS:
            if h not in hdr:
                problems.append((u, f"missing header {h}"))
        for link in re.findall(r'(?:href|src)="(/[^"#?]*)', body):
            queue.append(link)
        for tag in re.findall(r"<img\b[^>]*>", body):
            if "alt=" not in tag:
                problems.append((u, "img without alt"))
        for blob in re.findall(r'<script type="application/ld\+json">(.*?)</script>', body, re.S):
            try:
                json.loads(blob)
            except ValueError:
                problems.append((u, "invalid JSON-LD"))
        csp = hdr.get("Content-Security-Policy", "")
        for attrs, code in re.findall(r"<script([^>]*)>(.*?)</script>", body, re.S):
            if "src=" in attrs or "ld+json" in attrs:
                continue
            digest = base64.b64encode(hashlib.sha256(code.encode()).digest()).decode()
            if f"sha256-{digest}" not in csp:
                problems.append((u, "inline script not allowed by CSP (add hash or move to a file)"))
        if re.search(r"\son(click|load|submit|error)=", body):
            problems.append((u, "inline event handler (blocked by CSP)"))
        if "org-node" in body:
            problems.append((u, "team org chart markup"))
        if "tel:" in body:
            problems.append((u, "tel: link"))
        visible = re.sub(r"<script.*?</script>|<style.*?</style>", "", body, flags=re.S)
        m = STALE.search(visible)
        if m:
            problems.append((u, f"stale term: {m.group(0)}"))
        if u in loc_set:
            can = re.search(r'<link rel="canonical" href="([^"]+)"', body)
            if not can or can.group(1) != SITE + u:
                problems.append((u, f"canonical mismatch: {can.group(1) if can else None}"))
            for target in re.findall(r'hreflang="[^"]+" href="' + re.escape(SITE) + r'(/[^"]*)"', body):
                if target not in loc_set:
                    problems.append((u, f"hreflang target not in sitemap: {target}"))
            title = re.search(r"<title>(.*?)</title>", body, re.S)
            desc = re.search(r'<meta name="description" content="([^"]*)"', body)
            if title and len(title.group(1).replace("&amp;", "&")) > 70:
                problems.append((u, f"title too long ({len(title.group(1))})"))
            if not desc or not (50 <= len(desc.group(1)) <= 165):
                problems.append((u, f"description length {len(desc.group(1)) if desc else 0}"))
    srv.shutdown()
    print(f"sitemap URLs: {len(locs)} | fetched: {len(seen)} | html pages: {pages}")
    if problems:
        print("PROBLEMS:")
        for u, msg in sorted(set(problems)):
            print(f"  {u}: {msg}")
        sys.exit(1)
    print("OK: no problems found")


if __name__ == "__main__":
    main()
