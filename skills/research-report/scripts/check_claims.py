#!/usr/bin/env python3
"""Check the key statements of one direction against their sources: one run, the whole list.

usage: python3 check_claims.py MANIFEST.json > check_<direction>.out

The manifest is a JSON list of objects:
  {"label": "what is checked", "source": "https://... or a file path",
   "needle": "verbatim fragment", "width": 150, "max_hits": 2}
A web source is downloaded with curl into a cache (a second run reads the cache; delete the
folder or set CHECK_CLAIMS_CACHE to start afresh) and its markup is stripped. A local file is
read as text. Only counters and fragments with context are printed, never whole pages.

Results: FOUND, NOT FOUND, NOT OPENED. The last one says nothing about the statement: the source
gave no text or a stub. A manifest that was read always ends with exit code 0: this is a listing
to read, not a gate.

Keep the listing in _sources/<direction>/calc/ and write one line per statement into
_sources/00-agent-check/findings.md. What the script cannot judge is described in
references/checking-claims.md: search for a number together with its row label, and do not
take a common fragment for proof.
"""
import hashlib
import html
import json
import os
import re
import subprocess
import sys

CACHE = os.environ.get("CHECK_CLAIMS_CACHE") or os.path.join(
    os.environ.get("HERMES_HOME", os.path.expanduser("~/.hermes")), "cache", "scratch", "check-claims")
STUB_BYTES = 500  # a shorter web answer is an error page or bot protection


def strip_tags(text: str) -> str:
    text = re.sub(r"<(script|style)\b.*?</\1>", " ", text, flags=re.S | re.I)
    return html.unescape(re.sub(r"<[^>]+>", " ", text))


def squeeze(text: str) -> str:
    return re.sub(r"\s+", " ", text)


def read_file(path: str) -> str:
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return ""


def fetch(url: str) -> str:
    """The page's markup, or an empty string for a stub."""
    os.makedirs(CACHE, exist_ok=True)
    tail = re.sub(r"[^A-Za-z0-9]+", "_", url)[-80:]
    path = os.path.join(CACHE, f"{hashlib.sha1(url.encode()).hexdigest()[:10]}_{tail}.html")
    if not os.path.exists(path) or os.path.getsize(path) < STUB_BYTES:
        subprocess.run(["curl", "-s", "-L", "-m", "40", "-A", "Mozilla/5.0", "-o", path, url], check=False)
    raw = read_file(path)
    return raw if len(raw) >= STUB_BYTES else ""


def read_source(source: str) -> str:
    if source.startswith(("http://", "https://")):
        return squeeze(strip_tags(fetch(source)))
    raw = read_file(os.path.expanduser(source))
    is_html = source.lower().endswith((".html", ".htm")) or raw[:500].lstrip().lower().startswith(("<!doctype", "<html"))
    return squeeze(strip_tags(raw) if is_html else raw)


def main() -> int:
    if len(sys.argv) != 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return 2
    with open(sys.argv[1], "r", encoding="utf-8") as fh:
        checks = json.load(fh)
    totals = {"FOUND": 0, "NOT FOUND": 0, "NOT OPENED": 0}
    for check in checks:
        text = read_source(check["source"])
        needle = squeeze(check["needle"]).strip()
        width = int(check.get("width", 150))
        hits = [m.start() for m in re.finditer(re.escape(needle), text)] if needle else []
        result = "FOUND" if hits else "NOT FOUND" if text.strip() else "NOT OPENED"
        totals[result] += 1
        print(f"[{result}] {check['label']} :: \"{needle}\" hits={len(hits)} (text: {len(text)} characters)")
        for start in hits[: int(check.get("max_hits", 2))]:
            fragment = text[max(0, start - width): start + len(needle) + width]
            print("     ..." + fragment[: 2 * width + len(needle)] + "...")
    print(f"== checks: {len(checks)}, " + ", ".join(f"{k.lower()}: {v}" for k, v in totals.items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
