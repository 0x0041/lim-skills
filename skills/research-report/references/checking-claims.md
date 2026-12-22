# Checking researchers' statements against the primary source

Depth for rule 2 of the skill: how to check the children's key statements without flooding the context with pages. All commands go through `terminal`; in an unattended turn run scripts as files from a temp folder (`bash file.sh`, `python3 file.py`), not as `python3 -c` and not as a heredoc.

The ready-made run is `scripts/check_claims.py <manifest.json>`. The manifest is a list of `{label, source (URL or path), needle, width}`; the script downloads the pages, strips the markup and prints counters and fragments with context. Save the listing as `_sources/<direction>/calc/check_<direction>.out`. Write one manifest per direction: checking a few statements by hand misses exactly the ones you did not open.

## Method

One check = one exact fragment printed with a short context. A whole page does not go into context: it is needed only where the fragment was not found.

1. **HTML page.** `curl -sL -m 30 -A 'Mozilla/5.0 …' <URL> -o <file>`; look at the file size at once: hundreds of bytes instead of tens of thousands mean a stub or bot protection, hence "not opened by me". Search: `grep -oiE -m 3 '.{0,120}<fragment>.{0,120}' <file> | cut -c1-300`.
2. **PDF.** `pdftotext -layout file.pdf file.txt`, then the same `grep`. Pages and PDFs in a non-Latin script need `LC_ALL=en_US.UTF-8`; dates there may be written in a local calendar, search for those too.
3. **A page rendered by scripts.** The text sits in a minified block: `grep -o` with context pulls the phrase out, while `grep -n` prints the whole page as one line. Mintlify documentation (`docs.<domain>/<path>`) serves the page as clean markdown at the address with `.md` at the end, so start with it. Not found: the mark is "opened by the researcher, not found by me", not "confirmed".
4. **Live data.** A script file with compact printing and a filter; print a sample, not a dump. Confirm that the answer belongs to the window and the filter you asked for: a parameter the service silently ignored returns a plausible table for another period. Anchor on a known value of a neighbouring period or a control record, not on the shape of the answer. Without such a match write "not re-checked by me" rather than "differs from the note".
5. **Someone else's calculation.** Copy the folder whole, run the script in the copy and compare the result file with the original (`diff -q`). To extend the calculation edit the constants in the copy; do not touch the original. Compare the file, not the table by eye.
6. **Arithmetic.** Shares, sums and percentages with `awk` or a script; the result with two decimals.
7. **Someone else's simulations and optimizations.** Recompute the expected value or the probability with a simple formula. If it does not agree, do not take that number into the report, even if the child backs it with a file.

## Numbers and tables

- **Search for a number together with its row label.** A bare match proves only that the number occurs in the file: the same value often stands in a table of baselines, in the totals and in a breakdown. The anchor is the table row or the caption (for example "Model B … .500 … .600"). The whole row found: confirmed. Only the number found: "not verified".
- **Corrected documents carry both versions.** In errata and correction notices the old and the new text follow each other, and a search finds the cancelled number first. Before confirming a figure, look for the block mark above the line (`grep -niE 'correct|errat|supersed|before|after'`) and take the value from the corrected part. Then check whether a later document from the same publisher has a newer figure with the same definition.
- **Rendering changes how a number looks.** Papers converted from LaTeX to HTML often drop the leading zero: the text says `.500`, so `grep '0.500'` is empty on a correct table and suggests that the number is missing. Search for the piece without leading zeros, write the number normally in the report and note which fragment was found.
- **The abstract and the full text are different pages.** Table values are only in `arxiv.org/html/<id>`; `arxiv.org/abs/<id>` holds the abstract. Open the other one before writing "not confirmed".
- **Someone's extract does not replace the live page.** A `raw/<…>.md` saved by a child is a trimmed fragment and may lack the table. Empty in the extract: open the live source. A match count over saved HTML proves nothing either: navigation and scripts give dozens of hits.
- **Read the data file under a leaderboard as records.** `search_files` by the model name returns the whole line with its fields, often including the significance (`p`) that the child's note leaves out. Significance is part of the statement: 51 against 50 at `p = 0.9` is "indistinguishable", not "ahead".

## Where to write it down

- `_sources/00-agent-check/findings.md`: a table of statement, address and result ("confirmed verbatim / not opened / not found by me"). As a separate list: what was not checked and why.
- `_sources/00-agent-check/sources.json`: the same addresses with the verbatim quotes that will go into the report. It is merged with the direction ledgers for `verify_digest.py` and serves as the source list for the independent reviewer.
- Verification scripts, text dumps (gzip) and calculations go there too, and into `_sources/<direction>/calc/`: the temp folder is cleaned.

## Pitfalls

- "Confirmed" is allowed only when the fragment is found in a source you opened yourself; "opened by the researcher" and "it is in the snippet" are different marks, and the report keeps them apart.
- The title and the meta description confirm only the title: look for numbers from the page body in the body.
- Check changing values, such as prices and rates, in one pass and record the time.
- **An empty phrase search does not yet mean "no such quote".** Typography breaks a literal `grep`: a curly apostrophe, quotation marks, a non-breaking space, a long dash, a soft hyphen. Search by a piece without punctuation and by parts (`asks for approval once` → `asks for approval` → `approval once`), in the text without markup, and only then write "not found". A "not found" caused by an apostrophe is a false remark to the author.
- **The phrase may stand in a neighbouring primary source.** Component documentation, an API schema and a changelog word the same thing differently. Not found in the named file: run the fragment over the other saved primary sources on the subject. If it is there, correct the address in the report instead of downgrading the statement.
- **Write the class of the source in the result column:** "by code", "by API schema", "by documentation", "by changelog". A description confirms the documented behaviour, not the behaviour checked in code, and the reader needs to see the difference.
