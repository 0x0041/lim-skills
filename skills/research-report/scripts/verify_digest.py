#!/usr/bin/env python3
"""Check a digest written by a subagent against the source ledger.

usage: verify_digest.py DIGEST.md SOURCES.json [FINDINGS.md ...]
          [--expect-heading REGEX ...] [--expect-count NAME=REGEX=N ...] [--strict-urls]

Checks: quotes in quotation marks and in quote blocks are verbatim in sources.json or in the
source findings.md; web links are taken from the ledger; the required headings are in place;
the counters match; there are no lines that look like keys. Prints only a summary.
Exit code: 0 - clean; 1 - unconfirmed quotes, a heading or counter failure,
links outside the ledger (with --strict-urls) or lines that look like keys.
"""
import argparse
import json
import re
import sys
from pathlib import Path

QUOTE_RE = re.compile(r'[«“„\"]([A-Za-z][^«»“”„\"\n]{40,300}?)[\"»”“]')
BLOCK_RE = re.compile(r'^\s*>\s+(.+)\s*$')
URL_RE = re.compile(r'https?://[^\s)\]>"`]+')
SECRET_RE = re.compile(r'\b\d{8,10}:[A-Za-z0-9_-]{30,}|\bsk-[A-Za-z0-9]{20,}|\beyJ[A-Za-z0-9_-]{20,}\.')
LONG_ID_RE = re.compile(r'\b\d{7,12}\b')
LATIN_RE = re.compile(r'[A-Za-z]')


def norm(text: str) -> str:
    text = text.replace('…', '...').replace('’', "'").replace('‘', "'")
    text = text.replace('“', '"').replace('”', '"').replace('„', '"')
    text = text.replace('«', '"').replace('»', '"').replace('—', '-').replace('–', '-')
    text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)
    text = re.sub(r'</?[a-zA-Z][^<>]{0,80}>', '', text)   # only tag-like text: a lone "<" (for example, P<0.001) must not cut the text up to the next ">"
    text = re.sub(r'[*_`]', '', text)
    return re.sub(r'\s+', ' ', text).strip().lower()


def load_sources(path: Path) -> list:
    data = json.loads(path.read_text(encoding='utf-8'))
    if isinstance(data, dict):
        for key in ('sources', 'items', 'results'):
            if isinstance(data.get(key), list):
                return data[key]
        return []
    return data if isinstance(data, list) else []


def contains(haystack: str, needle: str) -> bool:
    return len(needle) >= 20 and needle in haystack


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('digest', type=Path)
    parser.add_argument('sources', type=Path)
    parser.add_argument('findings', nargs='*', type=Path)
    parser.add_argument('--expect-heading', action='append', default=[], metavar='REGEX')
    parser.add_argument('--expect-count', action='append', default=[], metavar='NAME=REGEX=N')
    parser.add_argument('--strict-urls', action='store_true')
    args = parser.parse_args()

    lines = args.digest.read_text(encoding='utf-8').splitlines()
    text = '\n'.join(lines)
    entries = load_sources(args.sources)
    if not entries:
        print(f'LEDGER EMPTY OR UNREADABLE: {args.sources}')
        return 1
    quotes = [norm(str(e.get('quote') or '')) for e in entries]
    urls = {str(e.get('url') or '').rstrip('.,;»“„') for e in entries}
    corpus = norm('\n'.join(p.read_text(encoding='utf-8') for p in args.findings if p.exists()))

    print(f'file: {args.digest.name} - {len(lines)} lines, {len(text.encode())} bytes')
    print(f'ledger: {len(entries)} sources, with a quote - {sum(1 for q in quotes if q)}')

    problems = 0

    headings = [l for l in lines if l.startswith('## ') or l.startswith('### ')]
    for pattern in args.expect_heading:
        if not any(re.search(pattern, h) for h in headings):
            print(f'  NO heading for the pattern: {pattern}')
            problems += 1

    candidates = {m.group(1).strip() for m in QUOTE_RE.finditer(text)}
    for line in lines:
        match = BLOCK_RE.match(line)
        if match:
            body = match.group(1)
            if len(body) >= 40 and len(LATIN_RE.findall(body)) >= 20 and not body.startswith('['):
                candidates.add(body)
    unmatched = []
    for cand in sorted(candidates):
        needle = norm(cand)
        if not (any(contains(needle, q) or contains(q, needle) for q in quotes if q) or contains(corpus, needle)):
            unmatched.append(cand)
    print(f'quotes: {len(candidates)} | confirmed verbatim: {len(candidates) - len(unmatched)} | missing: {len(unmatched)}')
    for item in unmatched[:8]:
        print(f'  NOT FOUND: {item[:140]}')
    problems += len(unmatched)

    doc_urls = {u.rstrip('.,;»“„') for u in URL_RE.findall(text)}
    outside = sorted(u for u in doc_urls if u not in urls)
    print(f'web links: {len(doc_urls)} | outside the ledger: {len(outside)}')
    for item in outside[:8]:
        print(f'  outside the ledger: {item[:140]}')
    if args.strict_urls:
        problems += len(outside)

    for spec in args.expect_count:
        name, rest = spec.split('=', 1)
        pattern, expected = rest.rsplit('=', 1)
        found = re.findall(pattern, text)
        unique = {m[0] if isinstance(m, tuple) else m for m in found}
        status = 'ok' if len(unique) == int(expected) else 'MISMATCH'
        if status != 'ok':
            problems += 1
        print(f'counter "{name}": {len(unique)} (expected {expected}) - {status}')

    secrets = SECRET_RE.findall(text)
    print(f'lines that look like keys: {len(secrets)}')
    problems += len(secrets)
    long_ids = sorted(set(LONG_ID_RE.findall(text)))
    if long_ids:
        print(f'long numbers (check whether they are identifiers): {long_ids[:8]}')

    print('RESULT: clean' if problems == 0 else f'RESULT: problems - {problems}')
    return 0 if problems == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
