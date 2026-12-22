#!/usr/bin/env python3
"""Release gates for an export tree: run before anything is pushed.

Prints counts and file names only -- never a secret value or a private term.

  A1  gitleaks over the whole tree
  A2  the secret detector of the lim-outbound plugin over every text file
  A3  your own private terms (names, places, project names) over every text file
  B   personal paths: home directories, mounted volumes, note-vault folders
  C   letters outside the language of the edition (default: any non-Latin letter)
  D   hygiene: forbidden files, large files, symlinks, an empty tree

A gate that cannot run is a FAIL with the reason, never a silent pass. To leave one out on
purpose, name it: --skip A2. The last line then says which gates were skipped.

usage:
  release_gates.py TREE --terms ~/.hermes/personal-terms.txt
  release_gates.py TREE --terms FILE --skip A2          # no lim-outbound on this machine
  release_gates.py TREE --terms FILE --letters off      # an edition in another script

Options and the environment variables behind them:
  --terms FILE      RELEASE_TERMS_FILE   see examples/personal-terms.example.txt
  --gitleaks PATH   GITLEAKS             default: gitleaks from PATH
  --detector DIR    LIM_OUTBOUND_DIR     default: $HERMES_HOME/plugins/lim-outbound
  --tmp DIR         RELEASE_GATES_TMP    default: the system temporary directory

A file counts as text when it decodes as UTF-8 and has no NUL bytes; the extension does not
matter. Other files are counted as "not scanned": look at them yourself.
Exit code: 0 - every gate that ran has passed; 1 - a gate failed; 2 - wrong arguments.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from collections import Counter

sys.dont_write_bytecode = True  # importing the detector must not leave files in its folder

GATES = ("A1", "A2", "A3", "B", "C", "D")
FORBIDDEN_DIRS = ("__pycache__", ".git", "node_modules", ".work", ".venv")
FORBIDDEN_SUFFIX = (".db", ".sqlite", ".sqlite3", ".log", ".pyc", ".pem", ".key", ".p12", ".bak", ".zip")
FORBIDDEN_PREFIX = (".env", ".DS_Store")
LARGE_BYTES = 1024 * 1024
MICRO_SIGN = "\u00b5"  # a unit prefix, not a word in Greek

# Assembled from pieces, so that this file passes its own gate.
PERSONAL_PATHS = (
    "/Us" + r"ers/",
    r"(?<!/System)/Vol" + r"umes/",  # the system's own mount points are the same on every Mac
    r"/home/[A-Za-z0-9._-]+/",
    r"[A-Za-z]:\\Us" + r"ers\\",
    "Obsidian" + r" Vault",
)


# ---------------------------------------------------------------- shared with trace_gate.py

def walk_files(root):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in FORBIDDEN_DIRS)
        for name in sorted(filenames):
            yield os.path.join(dirpath, name)


def read_text(path):
    """UTF-8 text without NUL bytes, or None for anything else."""
    try:
        with open(path, "rb") as fh:
            raw = fh.read()
    except OSError:
        return None
    if b"\x00" in raw:
        return None
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        return None


def rel(root, path):
    return os.path.relpath(path, root)


def load_terms(path, roots=()):
    """(compiled patterns, "") or (None, the reason the list cannot be used).

    One term per line, case-insensitive, matched as a literal anywhere in the text. The prefix
    ``word:`` limits a term to whole words -- for short names that sit inside ordinary words.
    """
    if not path:
        return None, "no term list: pass --terms FILE or set RELEASE_TERMS_FILE"
    path = os.path.abspath(os.path.expanduser(path))
    for root in roots:
        if os.path.realpath(path).startswith(os.path.realpath(root) + os.sep):
            return None, "the term list lies inside the tree and would be published with it: move it out"
    try:
        with open(path, "r", encoding="utf-8") as fh:
            lines = [line.strip() for line in fh]
    except (OSError, UnicodeDecodeError) as exc:
        return None, f"the term list cannot be read: {type(exc).__name__}"
    patterns = []
    for line in lines:
        if not line or line.startswith("#"):
            continue
        whole = line.lower().startswith("word:")
        term = line[5:].strip() if whole else line
        if term:
            body = re.escape(term)
            patterns.append(re.compile(rf"(?<!\w){body}(?!\w)" if whole else body, re.IGNORECASE))
    if not patterns:
        return None, "the term list is empty: the gate would be blind"
    return patterns, ""


# ---------------------------------------------------------------- the gates: (passed, message)

def top(counter, n=6):
    return ", ".join(f"{k}:{v}" for k, v in counter.most_common(n)) or "-"


def scanned(root):
    """(relative path, its text with the path itself on top) for every file; names leak too."""
    for path in walk_files(root):
        name = rel(root, path)
        yield name, name + "\n" + (read_text(path) or "")


def count_hits(root, count):
    hits, where = 0, Counter()
    for name, text in scanned(root):
        n = count(name, text)
        if n:
            hits += n
            where[name] = n
    return hits, where


def gate_gitleaks(root, args):
    binary = args.gitleaks or shutil.which("gitleaks")
    if not binary or not os.path.exists(binary):
        return False, "gitleaks not found: install it, pass --gitleaks PATH, or --skip A1"
    try:
        with tempfile.TemporaryDirectory(prefix="release-gates-", dir=args.tmp or None) as tmp:
            report = os.path.join(tmp, "gitleaks.json")
            proc = subprocess.run(
                [binary, "dir", root, "--no-banner", "--redact", "--report-format", "json", "--report-path", report],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            with open(report, "r", encoding="utf-8") as fh:
                data = json.load(fh) or []
    except (OSError, ValueError) as exc:
        return False, f"gitleaks gave no readable report: {type(exc).__name__}"
    rules = Counter(d.get("RuleID", "?") for d in data)
    files = Counter(rel(root, d["File"]) if os.path.isabs(d.get("File", "")) else d.get("File", "?") for d in data)
    return proc.returncode == 0 and not data, (
        f"findings: {len(data)} (exit {proc.returncode}); rules: {top(rules)}; files: {top(files)}")


def gate_detector(root, args):
    folder = os.path.abspath(os.path.expanduser(args.detector))
    if not os.path.isdir(os.path.join(folder, "limoutbound")):
        return False, ("the lim-outbound detector is not installed in the given folder: "
                       "pass --detector DIR, or --skip A2 to go without it")
    sys.path.insert(0, folder)
    try:
        from limoutbound.secrets import find_secrets
    except Exception as exc:  # noqa: BLE001 - any import failure means the gate did not run
        return False, f"the lim-outbound detector does not load: {type(exc).__name__}"
    finally:
        sys.path.remove(folder)
    types, where = Counter(), Counter()
    for name, text in scanned(root):
        try:
            for finding in find_secrets(text):
                types[getattr(finding, "type", "?")] += 1
                where[name] += 1
        except Exception as exc:  # noqa: BLE001
            return False, f"the detector crashed on {name}: {type(exc).__name__}"
    return not types, f"findings: {sum(types.values())}; types: {top(types)}; files: {top(where)}"


def gate_terms(root, args):
    patterns, problem = load_terms(args.terms, [root])
    if patterns is None:
        return False, problem + " (or --skip A3)"
    phrases = [re.compile(re.escape(p), re.IGNORECASE) for p in args.allow_phrase]

    def count(_name, text):
        for phrase in phrases:
            text = phrase.sub(" ", text)
        return sum(len(p.findall(text)) for p in patterns)

    hits, where = count_hits(root, count)
    return hits == 0, f"terms in list: {len(patterns)}; hits: {hits} in {len(where)} files; files: {top(where)}"


def gate_paths(root, args):
    allowed = "|".join(re.escape(name) for name in args.allow_home if name)
    tilde = "~" + (rf"/(?!(?:{allowed})(?!\w))" if allowed else "/")
    pattern = re.compile("|".join(PERSONAL_PATHS + (tilde,)))
    hits, where = count_hits(root, lambda _name, text: len(pattern.findall(text)))
    return hits == 0, f"hits: {hits} in {len(where)} files; files: {top(where)}"


def foreign_letter(ch, allow):
    if ch.isascii() or ch in allow or not ch.isalpha():
        return False
    # NFKC folds look-alikes of plain letters (superscripts, ligatures) into the letters they stand for.
    return any(c.isalpha() and "LATIN" not in unicodedata.name(c, "") for c in unicodedata.normalize("NFKC", ch))


def gate_letters(root, args):
    exempt = {p.strip() for p in args.letters_exempt.split(",") if p.strip()}
    if args.letters == "ascii":
        def foreign(ch):
            return ch.isalpha() and not ch.isascii() and ch not in args.allow_letters
    else:
        def foreign(ch):
            return foreign_letter(ch, args.allow_letters)
    lines, where = count_hits(
        root, lambda name, text: 0 if name in exempt else sum(1 for line in text.split("\n") if any(map(foreign, line))))
    return lines == 0, f"rule: {args.letters}; lines: {lines} in {len(where)} files; files: {top(where, 10)}"


def gate_hygiene(root, _args):
    problems = []
    for dirpath, dirnames, _ in os.walk(root):
        for d in dirnames:
            full = os.path.join(dirpath, d)
            if d in FORBIDDEN_DIRS:
                problems.append(f"forbidden-dir:{rel(root, full)}/")
            elif os.path.islink(full):
                problems.append(f"symlink:{rel(root, full)}")
        dirnames[:] = [d for d in dirnames if d not in FORBIDDEN_DIRS]
    count = 0
    for path in walk_files(root):
        count += 1
        name, r = os.path.basename(path), rel(root, path)
        if os.path.islink(path):
            problems.append(f"symlink:{r}")
        if name.startswith(FORBIDDEN_PREFIX) or name.endswith(FORBIDDEN_SUFFIX):
            problems.append(f"forbidden:{r}")
        try:
            if os.path.getsize(path) > LARGE_BYTES:
                problems.append(f"large(>1MB):{r}")
        except OSError:
            problems.append(f"unreadable:{r}")
    if not count:
        problems.append("the tree has no files")
    return not problems, (f"{len(problems)} problems: " + ", ".join(problems[:12])) if problems else "clean"


RUN = (("A1", "gitleaks", gate_gitleaks), ("A2", "secret detector", gate_detector), ("A3", "private terms", gate_terms),
       ("B", "personal paths", gate_paths), ("C", "letters", gate_letters), ("D", "hygiene", gate_hygiene))


def parse_args(argv):
    env = os.environ.get
    hermes_home = env("HERMES_HOME") or os.path.join(os.path.expanduser("~"), ".hermes")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root", metavar="TREE")
    ap.add_argument("--terms", default=env("RELEASE_TERMS_FILE", ""), metavar="FILE")
    ap.add_argument("--gitleaks", default=env("GITLEAKS", ""), metavar="PATH")
    ap.add_argument("--detector", default=env("LIM_OUTBOUND_DIR") or os.path.join(hermes_home, "plugins", "lim-outbound"),
                    metavar="DIR")
    ap.add_argument("--tmp", default=env("RELEASE_GATES_TMP", ""), metavar="DIR")
    ap.add_argument("--skip", default="", metavar="A1,A2", help="gates to leave out on purpose")
    ap.add_argument("--letters", choices=("non-latin", "ascii", "off"), default="non-latin",
                    help="gate C: forbid non-Latin letters (default), every non-ASCII letter, or nothing")
    ap.add_argument("--allow-letters", default=MICRO_SIGN, metavar="CHARS", help="single letters gate C lets through")
    ap.add_argument("--letters-exempt", default="", metavar="PATHS",
                    help="comma-separated relative paths gate C does not read, e.g. a translation")
    ap.add_argument("--allow-phrase", action="append", default=[], metavar="TEXT",
                    help="a public phrase that contains a private term, e.g. the project name")
    ap.add_argument("--allow-home", action="append", default=[".hermes"], metavar="NAME",
                    help="a folder under the home shortcut that is a convention, not a trace (default: .hermes)")
    args = ap.parse_args(argv)
    args.skip = {g.strip().upper() for g in args.skip.split(",") if g.strip()}
    unknown = args.skip - set(GATES)
    if unknown:
        ap.error("unknown gate in --skip: " + ", ".join(sorted(unknown)))
    if args.letters == "off":
        args.skip.add("C")
    return args


def main(argv=None):
    args = parse_args(argv)
    root = os.path.realpath(os.path.expanduser(args.root))
    if not os.path.isdir(root):
        print(f"not a directory: {args.root}", file=sys.stderr)
        return 2
    files = list(walk_files(root))
    text_files = sum(1 for p in files if read_text(p) is not None)
    total = sum(os.path.getsize(p) for p in files if not os.path.islink(p))
    print(f"== release gates: {os.path.basename(root)} ==")
    print(f"files: {len(files)} (text: {text_files}, not scanned: {len(files) - text_files}), bytes: {total}")
    failed = []
    for code, title, gate in RUN:
        if code in args.skip:
            print(f"[{code} {title}] SKIPPED on request")
            continue
        ok, message = gate(root, args)
        print(f"[{code} {title}] {'PASS' if ok else 'FAIL'} -- {message}")
        if not ok:
            failed.append(code)
    note = f" (skipped: {', '.join(sorted(args.skip))})" if args.skip else ""
    print(f"RESULT: {'FAIL' if failed else 'PASS'}{note}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
