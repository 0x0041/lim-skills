#!/usr/bin/env python3
"""Build the report's source ledger from one or several sources.json files.

usage: build_sources_ledger.py OUT.md --group PREFIX "Title" /path/sources.json \\
          [--group ...] [--title "Source ledger"] [--back "[[04-Plan]]"] [--note "text"]
          [--date YYYY-MM-DD]

Every sources.json is an array of objects {url, title, kind, date, quote} (or an object with
such an array under the key sources / items / results). Web links are rendered as links,
local paths as monospace text. A per-group summary goes at the end.
"""
import argparse
import json
import sys
from pathlib import Path
from urllib.parse import urlparse


def esc(value) -> str:
    return str(value or '').replace('|', '\\|').replace('\n', ' ').strip()


def load_entries(path: Path) -> list:
    data = json.loads(path.read_text(encoding='utf-8'))
    if isinstance(data, dict):
        for key in ('sources', 'items', 'results'):
            if isinstance(data.get(key), list):
                return data[key]
    return data if isinstance(data, list) else []


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('out', type=Path)
    parser.add_argument('--group', action='append', nargs=3, metavar=('PREFIX', 'TITLE', 'SOURCES_JSON'), required=True)
    parser.add_argument('--title', default='Source ledger')
    parser.add_argument('--back', default='')
    parser.add_argument('--note', action='append', default=[])
    parser.add_argument('--tags', default='[research, sources]')
    parser.add_argument('--date', default='')
    args = parser.parse_args()

    groups = []
    for prefix, title, sources_path in args.group:
        path = Path(sources_path)
        entries = load_entries(path)
        if not entries:
            print(f'ledger empty or unreadable: {path}')
            return 1
        groups.append((prefix, title, entries))

    parts = ['---', f'tags: {args.tags}']
    if args.date:
        parts.append(f'date: {args.date}')
    parts += ['---', f'# {args.title}', '']
    if args.back:
        parts += [f'Back: {args.back}', '']
    for note in args.note:
        parts += [note, '']

    rows = []
    for prefix, title, entries in groups:
        primary = sum(1 for e in entries if e.get('kind') == 'primary')
        rows.append((title, len(entries), primary))
        parts += [f'## {title}', '', f'Total {len(entries)}: primary {primary}, secondary {len(entries) - primary}.', '']
        parts += ['| # | Source | Type | Date | Link |', '|---|---|---|---|---|---|']
        for number, entry in enumerate(entries, 1):
            url = str(entry.get('url') or '')
            kind = 'primary' if entry.get('kind') == 'primary' else 'secondary'
            link = f'`{url}`' if url.startswith('/') else f'[{urlparse(url).netloc}]({url})'
            parts.append(f'| {prefix}{number} | {esc(entry.get("title"))} | {kind} | {esc(entry.get("date"))} | {link} |')
        parts.append('')

    parts += ['## Summary', '', '| Group | Total | Primary |', '|---|---|---|---|']
    for title, total, primary in rows:
        parts.append(f'| {title} | {total} | {primary} |')
    parts.append(f'| **Total** | **{sum(r[1] for r in rows)}** | **{sum(r[2] for r in rows)}** |')
    parts.append('')

    args.out.write_text('\n'.join(parts), encoding='utf-8')
    print(f'{args.out}: {len(parts)} lines, groups - {len(rows)}, sources - {sum(r[1] for r in rows)}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
