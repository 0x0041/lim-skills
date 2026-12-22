#!/usr/bin/env python3
"""Formal check of ONE returned research direction, before reading it on the merits.

usage: python3 check_direction.py <direction folder> [...]

Prints counters and the closing lines only, never file bodies, so a secret cannot leak into the
context by accident and the check costs little attention. Run it when a child returns, for every
direction folder, and only then open findings.md on the merits.
Checks: findings.md and sources.json exist and their size; sources.json parses with every
required field; how many sources are primary; the longest quote; the number of files in raw/;
the count of key-like strings in .md and .json (must be 0); the last two lines (criterion, level).
"""
import json
import os
import re
import sys

KEY = re.compile(r"sk-[A-Za-z0-9]{16,}|Bearer [A-Za-z0-9._-]{20,}|"
                 r"api[_-]?key[\" ]*[:=][\" ]*[A-Za-z0-9]{16,}", re.I)
FIELDS = ("url", "title", "kind", "date", "quote")


def check(folder: str) -> None:
    print("==", os.path.basename(os.path.abspath(folder)))
    if not os.path.isdir(folder):
        print("    no such folder")
        return
    for name in ("findings.md", "sources.json"):
        p = os.path.join(folder, name)
        print("   ", name, f"{os.path.getsize(p)} bytes" if os.path.exists(p) else "MISSING")
    raw = os.path.join(folder, "raw")
    print("    raw files:", len(os.listdir(raw)) if os.path.isdir(raw) else 0)
    try:
        with open(os.path.join(folder, "sources.json"), encoding="utf-8") as fh:
            data = json.load(fh)
        print("    sources:", len(data),
              "| all fields:", all(all(k in x for k in FIELDS) for x in data),
              "| primary:", sum(1 for x in data if x.get("kind") == "primary"),
              "| longest quote:", max((len(x.get("quote") or "") for x in data), default=0))
    except Exception as exc:  # noqa: BLE001 - a broken ledger is the finding, not a crash
        print("    sources.json problem:", type(exc).__name__)
    hits = 0
    for name in os.listdir(folder):
        if name.endswith((".md", ".json")):
            with open(os.path.join(folder, name), encoding="utf-8", errors="replace") as fh:
                hits += len(KEY.findall(fh.read()))
    print("    key-like strings:", hits, "(must be 0)")
    try:
        with open(os.path.join(folder, "findings.md"), encoding="utf-8") as fh:
            lines = fh.read().splitlines()
        print("    findings lines:", len(lines), "| last two:")
        for line in lines[-2:]:
            print("     ", line[:160])
    except (OSError, UnicodeDecodeError) as exc:
        print("    findings.md unreadable:", type(exc).__name__)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("usage: check_direction.py <direction folder> [...]")
    for arg in sys.argv[1:]:
        check(arg)
