#!/usr/bin/env python3
"""Second privacy pass over an export tree: traces of one particular installation.

release_gates.py catches secrets, private terms, personal paths and foreign letters. This pass
catches what carries no name and still tells about the owner: board cards, sessions and
subagents, e-mail and server addresses, phone numbers -- plus the words from your own list.

Prints file:line and the rule, never the matched text.
Dates, long numbers and question numbers are often legitimate, so they are listed "to read"
and do not fail the run: open every such line and check that the example is an invented one.

usage:
  trace_gate.py [-v] --terms FILE TREE [TREE ...]
  trace_gate.py --no-terms TREE                     # go without the word list on purpose
  trace_gate.py --terms FILE --rule 'ticket=\\bOPS-\\d+\\b' TREE

--terms is the same list release_gates.py takes (also RELEASE_TERMS_FILE).
Exit code: 0 - no hits; 1 - hits, or the word list is missing; 2 - wrong arguments.
"""
import argparse
import os
import re
import sys
from collections import Counter

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from release_gates import load_terms, read_text, rel, walk_files  # noqa: E402

RULES = {
    # Hermes identifiers: kanban cards, delegations and subagents, sessions.
    "board-card-id": r"\bt_[0-9a-f]{8}\b",
    "delegation-id": r"\b(?:deleg_[0-9a-f]{6,}|sa-\d+-[0-9a-f]{6,})\b",
    "session-id": r"\b20\d{6}_\d{6}_[0-9a-f]{6,8}\b|\blocal-[0-9a-f]{16,}\b",
    # Reserved example domains and GitHub's no-reply addresses are not anybody's mailbox.
    "email": r"\b[A-Za-z0-9._%+-]+@(?!(?:[\w-]+\.)*example\.|local\b|localhost\b|users\.noreply\.github\.com)"
             r"[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
    # Private, loopback and documentation ranges are left out.
    "public-ipv4": r"\b(?!127\.|0\.|10\.|192\.168\.|172\.(?:1[6-9]|2\d|3[01])\.|255\."
                   r"|192\.0\.2\.|198\.51\.100\.|203\.0\.113\.)"
                   r"(?:25[0-5]|2[0-4]\d|1?\d?\d)(?:\.(?:25[0-5]|2[0-4]\d|1?\d?\d)){3}\b",
    "phone": r"(?<![\w-])\+\d[\d \-()]{8,16}\d",
    "long-number-id": r"(?<![\w.:/-])-?\d{9,13}(?![\w.])",
    "dated-case": r"\b(?:20\d\d-\d\d-\d\d|\d{1,2}\.\d{1,2}\.20\d\d)\b",
    "question-number": r"\bq\d{1,3}\b",
}
REVIEW_ONLY = {"long-number-id", "dated-case", "question-number"}
# Looks like a mailbox, is the user name of an SSH address.
NOT_MAIL = re.compile(r"\bgit@[\w.-]+(?=[:/])")


def scan(root, rules, review, terms, allowed):
    """(hits, lines to read): lists of (file, line, rule); line 0 is the file name itself."""
    hits, to_read = [], []
    for path in walk_files(root):
        name = rel(root, path)
        text = read_text(path)
        if text is None:
            hits.append((name, 0, "not-utf8-text"))
            text = ""
        for number, line in enumerate([name] + text.split("\n")):
            line = NOT_MAIL.sub("", line)
            for value in allowed:
                line = line.replace(value, "")
            for rule, pattern in rules.items():
                if pattern.search(line):
                    (to_read if rule in review else hits).append((name, number, rule))
            if any(term.search(line) for term in terms):
                hits.append((name, number, "private-term"))
    return hits, to_read


def parse_args(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("roots", nargs="+", metavar="TREE")
    ap.add_argument("-v", "--verbose", action="store_true", help="print every line to read, not only the counts")
    ap.add_argument("--terms", default=os.environ.get("RELEASE_TERMS_FILE", ""), metavar="FILE")
    ap.add_argument("--no-terms", action="store_true", help="run without the word list")
    ap.add_argument("--rule", action="append", default=[], metavar="NAME=REGEX", help="an extra rule that fails the run")
    ap.add_argument("--review", action="append", default=[], metavar="NAME=REGEX", help="an extra rule that is only listed")
    ap.add_argument("--allow", action="append", default=[], metavar="TEXT",
                    help="an exact made-up value used in examples, or a public phrase")
    args = ap.parse_args(argv)
    rules = {name: re.compile(pattern) for name, pattern in RULES.items()}
    review = set(REVIEW_ONLY)
    for spec, listed in [(s, False) for s in args.rule] + [(s, True) for s in args.review]:
        name, _, pattern = spec.partition("=")
        if not name or not pattern:
            ap.error(f"expected NAME=REGEX, got: {spec}")
        try:
            rules[name] = re.compile(pattern)
        except re.error as exc:
            ap.error(f"rule {name}: {exc}")
        (review.add if listed else review.discard)(name)
    for root in args.roots:
        if not os.path.isdir(root):
            ap.error(f"not a directory: {root}")
    return args, rules, review


def main(argv=None):
    args, rules, review = parse_args(argv)
    terms, problem = [], ""
    if not args.no_terms:
        loaded, problem = load_terms(args.terms, args.roots)
        terms = loaded or []
    failed = bool(problem)
    for root in args.roots:
        hits, to_read = scan(root, rules, review, terms, args.allow)
        files = sum(1 for _ in walk_files(root))
        ok = files and not hits
        failed = failed or not ok
        title = os.path.basename(os.path.abspath(root))
        print(f"== {title}: {'clean' if ok else 'FAIL'}, files {files}, hits {len(hits)}")
        for name, number, rule in hits:
            print(f"  {name}:{number} {rule}")
        if args.verbose:
            for name, number, rule in to_read:
                print(f"  to read: {name}:{number} {rule}")
        else:
            for (name, rule), count in sorted(Counter((n, r) for n, _, r in to_read).items()):
                print(f"  to read: {name} {rule} x{count}")
    if problem:
        print(f"private terms not checked -- {problem} (or --no-terms)")
    note = " (without the word list)" if args.no_terms else ""
    print(f"RESULT: {'FAIL' if failed else 'PASS'}{note}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
