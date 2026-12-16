# Assembling the report: quotes, the ledger, verification runs

Depth for steps ⑥–⑦ of the skill: loaded when assembling the overview, the source ledger and the verification map.

## Quotes

- Verbatim quotes — only in corner quotes (« »), whole, without ellipses or retelling inside. When a part of a quote is needed — retell the rest outside the quotes: a quote with a cut or replaced words the check script honestly does not find.
- Author's scare quotes, titles and prefixes — in straight quotes or code: then every pair of corner quotes in the overview is a verifiable quote.
- The owner's words quoted verbatim — put them into `findings.md` of your own verification group with the address of the note or message, otherwise the check will not find the source.
- The script checks the quote against the ledger that the researcher filled: a quote invented by the researcher passes. The existence of the quote in the source itself is checked by the cross-check or by a selective page dump.
- Mark a translation of a quote as a translation; figures from other people's reports — where they are from.
- A line with `>` in a report file — also a verbatim quote for the check: a pointer to another file, an addition or a mark formatted as a blockquote comes back "NOT FOUND". Write them as an ordinary paragraph.

## Source ledger

- In the `url` of the ledger, and in the text of any file that goes to the owner (the overview, digests, the checklist, the verification map), write vault-relative paths (`research/...`) and agreed abbreviations (`W/` — the code root, `H/` — the Hermes home directory): the private-path detector counts home paths as private terms both in the ledger and in the text — the file will not pass the outbound check.
- Move the abbreviations' legend into the ledger note (`--note`) and the first line of the direction's `findings.md`.
- One entry — one address; code is quoted as `path:lines`.
- In the `url` of an entry leave no placeholders, spaces or unencoded brackets: an address with `<token>` or a space is cut when the ledger is printed, and the check declares it "outside the ledger", and brackets break the link in markdown. Cut the address to the stable part (without parameters with placeholders), encode brackets (`%28`, `%29`) — by editing the `sources.json` files themselves, so that the ledger and the check read the same thing.
- Merge the ledgers `find <report folder> -name sources.json` over the whole depth of `_sources/`: directions sometimes sit in nested folders (`_sources/<package>/<direction>/`), a glob in quotes does not expand, and an incomplete merged ledger gives dozens of false "outside the ledger" and a false zero on quotes.
- The agent's own verification — a separate ledger group (`_sources/00-agent-check/`): its `sources.json` is merged with the direction ledgers, and the verbatim quotes in the report are taken from it — then `verify_digest.py` finds them, and the independent reviewer opens the addresses from one table (`references/checking-claims.md`).

## Order of the runs

1. Merge the direction ledgers into one (`{"sources": [...]}`) — the check script reads one file; collect them with `find` over the whole depth of `_sources/` (see "Source ledger"), the same for the list of `findings.md`.
2. `verify_digest.py` on the overview and the checklist against the merged ledger and all `findings.md`.
3. `build_sources_ledger.py` — the ledger with groups and prefixes.
4. The outbound checker on every report file: the overview, digests, the checklist, the ledger and the verification map.
5. After any edit of ledgers or sources run everything again; the numbers in the verification map (how many sources) — from the script output.

## Edits to a finished report

- Take the replacement anchor from the file itself with a command (a unique ASCII fragment: a number, a Latin name, a code), not from memory: newly typed quotes, dashes and look-alike letters do not match, and the edit script fails on one anchor per round; before writing look at the match count for every anchor.
- Collect the total numbers with code from the source files (listings, tables), do not carry them by hand: a manual transfer drags a value from someone else's base and a wrong decimal separator into the text.
- In text with many percentages join the lines with `.format()` or an f-string, not with %-formatting: a literal percent needs doubling, and a format error eats the run.

## Defaults and active settings

- The active setting — `hermes config get <section>` for sections without secrets; the fallback value from the code — separately, with the mark "fallback": in a filled config they differ.
