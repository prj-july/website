#!/usr/bin/env python3
"""Stamp each stylesheet link in public/ with a hash of the file it points to.

Browsers keep the site's CSS for 4 hours (the Cloudflare zone's Browser Cache TTL) but
fetch the HTML fresh, so a new page could render with the old styles. A changed hash is a
new address, so the new styles load straight away.

Run after editing anything in public/css:  python3 tools/stamp_css.py
Use --check to only report stale stamps (exit code 1).
"""
import hashlib
import re
import sys
from pathlib import Path

PUBLIC = Path(__file__).resolve().parent.parent / "public"
LINK = re.compile(r'(<link rel="stylesheet" href=")([^"?:]+\.css)(?:\?v=[0-9a-f]+)?(")')


def stamp(page):
    def link(m):
        href = m[2]
        css = PUBLIC / href.lstrip("/") if href.startswith("/") else page.parent / href
        digest = hashlib.sha256(css.read_bytes().replace(b"\r\n", b"\n")).hexdigest()[:8]
        return f"{m[1]}{href}?v={digest}{m[3]}"

    old = page.read_bytes().decode("utf-8")
    return old, LINK.sub(link, old)


stale = 0
for page in sorted(PUBLIC.rglob("*.html")):
    old, new = stamp(page)
    if old != new:
        stale += 1
        print(page.relative_to(PUBLIC))
        if "--check" not in sys.argv:
            page.write_bytes(new.encode("utf-8"))
sys.exit(1 if stale and "--check" in sys.argv else 0)
