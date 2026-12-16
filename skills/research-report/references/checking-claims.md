# Checking researchers' statements against the primary source

Depth for rule 2 of the skill: how to check the children's key statements without flooding the context with pages. All commands — through `terminal`; in an unattended turn scripts — as files from a temp folder (`bash file.sh`, `python3 file.py`).

## Method

One check = one exact fragment printed with a short context. A whole page does not go into context: it is needed only where the fragment was not found.

1. **HTML page.** `curl -sL -m 30 -A 'Mozilla/5.0 …' <URL> -o <file>`; the file size — at once: hundreds of bytes instead of tens of thousands — a stub or bot protection, hence "not opened by me". Search: `grep -oiE -m 3 '.{0,120}<fragment>.{0,120}' <file> | cut -c1-300`.
2. **PDF.** `pdftotext -layout file.pdf file.txt`, then the same `grep`. Pages and PDFs in a non-Latin script — with `LC_ALL=en_US.UTF-8`; dates may be written in a local calendar (an era name, year, month, day) — search for those too.
3. **A page rendered by scripts** (documentation, exchanges): the text sits in a minified block — `grep -o` with context pulls the phrase out, while `grep -n` prints the whole page as one line. Mintlify documentation (`docs.<domain>/<path>`) serves the page as clean markdown at the address with `.md` at the end — start with it. Not found — the mark "opened by the researcher, not found by me", not "confirmed".
4. **Live data.** A script file with compact printing: prices, index, rates filtered by project and symbol; print a sample, not a dump.
5. **Someone else's calculation.** Copy the folder whole, run the script in the copy and compare the result file with the original (`diff -q`); extend the calculation — by editing constants in the copy, do not touch the original. Compare the file, not the table by eye.
6. **Arithmetic.** Shares, sums, percentages — `awk` or a script; the result with two decimals.
7. **Someone else's simulations and optimizations.** Expected value over a distance, the probability of a series, position size — recompute with a simple formula (`awk`): if it does not converge — do not take that number into the report, even if the child backs it with a file.

## Where to write it down

- `_sources/00-agent-check/findings.md` — a table: statement · address · result ("confirmed verbatim / not opened / not found by me"). As a separate list — what was not checked and why.
- `_sources/00-agent-check/sources.json` — the same addresses with the verbatim quotes that will go into the report: merged with the direction ledgers for `verify_digest.py` and serving as the source list for the independent reviewer.
- Verification scripts, text dumps (gzip) and calculations — there too, and into `_sources/<direction>/calc/`: the temp folder is cleaned after a day.

## Pitfalls

- "Confirmed" — only when the fragment is found in a source you opened yourself; "opened by the researcher" and "it is in the snippet" are different marks, and in the report they are different.
- The title and the meta description confirm only the title: look for numbers from the page body in the body.
- Check rates and prices in one pass and record the time: in an hour they are different.
