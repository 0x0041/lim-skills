#!/usr/bin/env python3
"""Inspect Hugging Face model repositories: the real file list, sizes, file roles, and a rough
memory estimate for every variant against this machine's RAM.

usage: python3 inspect_repo_files.py <repo or URL> [<repo> ...] [--ram-gb N]

Why: a folder that holds only a draft model or a projector looks like a finished download but is
not a model, and "does it fit" must come from the hub's file sizes, not from memory.

A GGUF repository usually holds many quantizations of one model: each is estimated on its own,
the shards of one variant are added up. Safetensors files of a folder are parts of one model.
The estimate assumes a short context (about 8k tokens). Standard library only; read-only.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import urllib.parse
import urllib.request

API = "https://huggingface.co/api/models"
GIB = 2 ** 30
KV_AND_BUFFERS_GIB = 1.5
RAM_SAFE_FRACTION = 0.70
SHARD = re.compile(r"-\d{5}-of-\d{5}(?=\.)")


def fetch(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "inspect-repo-files"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def parse_repo(arg: str) -> str:
    m = re.search(r"huggingface\.co/([^/?#]+/[^/?#]+)", arg)
    return m.group(1) if m else arg.strip().strip("/")


def role(name: str) -> str:
    leaf = name.rsplit("/", 1)[-1].lower()
    if leaf.startswith("dflash"):
        return "DRAFT (aux)"
    if leaf.startswith("mmproj"):
        return "PROJECTOR (aux)"
    if leaf.endswith((".gguf", ".safetensors")):
        return "SHARD" if SHARD.search(leaf) else "weights"
    return "config/other"


def variant(name: str) -> str:
    """The model a weight file belongs to."""
    if name.lower().endswith(".safetensors"):
        folder = name.rpartition("/")[0]
        return (folder + "/" if folder else "") + "*.safetensors"
    return SHARD.sub("", name)


def machine_ram_gib() -> float | None:
    try:
        return int(subprocess.check_output(["sysctl", "-n", "hw.memsize"], text=True)) / GIB
    except (OSError, ValueError, subprocess.CalledProcessError):
        return None


def report(repo: str, ram_gib: float | None) -> bool:
    repo = parse_repo(repo)
    try:
        data = fetch(f"{API}/{urllib.parse.quote(repo)}?blobs=true")
    except Exception as exc:  # noqa: BLE001 - report and continue with the next repository
        print(f"\n=== {repo}: ERROR {exc}")
        return False
    rows = [(s["rfilename"], s.get("size") or (s.get("lfs") or {}).get("size") or 0) for s in data.get("siblings", [])]
    rows.sort(key=lambda row: -row[1])
    print(f"\n=== {repo} ===")
    variants, aux = {}, 0
    for name, size in rows:
        kind = role(name)
        shown = f"{size / GIB:8.2f} GiB" if size >= 2 ** 20 else " " * 12
        print(f"{shown}  [{kind:<15}] {name}")
        if kind in ("weights", "SHARD"):
            variants[variant(name)] = variants.get(variant(name), 0) + size
        elif kind.endswith("(aux)"):
            aux += size
    if not variants:
        print("!! no weight files: this repository alone is not a runnable model")
    if aux:
        print(f"!! auxiliary files need a base model and add up to {aux / GIB:.2f} GiB on top of it")
    if ram_gib and variants:
        safe = ram_gib * RAM_SAFE_FRACTION
        print(f"\nfit at a short context, budget {safe:.1f} of {ram_gib:.0f} GiB RAM:")
        for name, size in sorted(variants.items(), key=lambda item: item[1]):
            need = size / GIB + KV_AND_BUFFERS_GIB
            print(f"  ~{need:6.1f} GiB  {'fits' if need <= safe else 'OVER BUDGET':<11}  {name}")
    return True


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repos", nargs="+", help="repository id (owner/name) or a huggingface.co URL")
    ap.add_argument("--ram-gb", type=float, default=None, help="RAM in GiB (default: read from sysctl)")
    args = ap.parse_args()
    ram = args.ram_gb or machine_ram_gib()
    if not ram:
        print("RAM size unknown: pass --ram-gb for the estimate")
    return 0 if all([report(repo, ram) for repo in args.repos]) else 1


if __name__ == "__main__":
    sys.exit(main())
