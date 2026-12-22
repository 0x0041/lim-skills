#!/usr/bin/env python3
"""Git blob-hash manifest for a release tree, and its comparison with a GitHub listing.

  manifest TREE [--out FILE]
      Print "<40 hex git blob sha>  <relative path>" for every file under the tree, sorted by
      path; .git and __pycache__ are left out. With --out the same text also goes to FILE.
      Keep FILE outside the tree. Any edit of the tree makes the manifest stale: rebuild it.

  diff MANIFEST REMOTE.json
      REMOTE.json is what GitHub returned: a list of {"path": ..., "sha": ...} collected from
      directory listings, or the body of git/trees/<branch>?recursive=1 (a dict with "tree").
      Prints MISSING / EXTRA / MISMATCH lines and a final OK or FAIL line.
      Exit code 0 only when the paths and the hashes are identical.

The hash is the git object hash -- sha1 over b"blob <length>\\0" + content -- the value GitHub
reports as "sha". A sha256 of the file matches nothing there and turns the whole tree into a
false alarm.
"""
import argparse
import hashlib
import json
import os
import sys

SKIP_DIRS = {".git", "__pycache__"}


def git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def iter_files(tree: str):
    for root, dirs, files in os.walk(tree):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            full = os.path.join(root, name)
            yield os.path.relpath(full, tree).replace(os.sep, "/"), full


def cmd_manifest(args) -> int:
    if not os.path.isdir(args.tree):
        print(f"not a directory: {args.tree}", file=sys.stderr)
        return 2
    lines = []
    for rel, full in sorted(iter_files(args.tree)):
        with open(full, "rb") as fh:
            lines.append(f"{git_blob_sha(fh.read())}  {rel}\n")
    text = "".join(lines)
    sys.stdout.write(text)
    if args.out:
        out = os.path.abspath(os.path.expanduser(args.out))
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "w", encoding="utf-8") as fh:
            fh.write(text)
    return 0


def load_manifest(path: str) -> dict:
    out = {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            sha, _, rel = line.rstrip("\n").partition("  ")
            if rel:
                out[rel] = sha
    return out


def load_remote(path: str):
    """({path: sha}, whether GitHub cut the listing short)."""
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    cut = False
    if isinstance(data, dict):
        cut = bool(data.get("truncated"))
        data = data.get("tree", data.get("entries", []))
    out = {}
    for item in data or []:
        if isinstance(item, dict) and item.get("type") not in ("tree", "dir") and item.get("path") and item.get("sha"):
            out[item["path"]] = item["sha"]
    return out, cut


def cmd_diff(args) -> int:
    manifest = load_manifest(args.manifest)
    remote, cut = load_remote(args.remote)
    missing = sorted(p for p in manifest if p not in remote)
    extra = sorted(p for p in remote if p not in manifest)
    mismatch = sorted(p for p in manifest if p in remote and manifest[p] != remote[p])
    for p in missing:
        print(f"MISSING  {p}")
    for p in extra:
        print(f"EXTRA    {p}")
    for p in mismatch:
        print(f"MISMATCH {p}  manifest={manifest[p]}  remote={remote[p]}")
    if not manifest:
        print("FAIL the manifest is empty")
        return 1
    if cut:
        print("FAIL the GitHub listing is truncated: collect it folder by folder")
        return 1
    if missing or extra or mismatch:
        print(f"FAIL {len(manifest)} files in manifest: {len(missing)} missing, {len(extra)} extra, "
              f"{len(mismatch)} mismatched")
        return 1
    print(f"OK {len(manifest)} files: paths and blob hashes identical")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="mode", required=True)
    m = sub.add_parser("manifest", help="build a blob-hash manifest for a tree")
    m.add_argument("tree")
    m.add_argument("--out", default=None)
    m.set_defaults(func=cmd_manifest)
    d = sub.add_parser("diff", help="compare a manifest with a GitHub listing")
    d.add_argument("manifest")
    d.add_argument("remote")
    d.set_defaults(func=cmd_diff)
    args = ap.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
