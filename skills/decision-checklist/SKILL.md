---
name: decision-checklist
description: "Use when the owner will tick a checklist of what to do."
version: 0.2.0
author: Lim Stack contributors
license: MIT
platforms: [macos, linux, windows]
metadata:
  hermes:
    tags: [checklist, decisions, obsidian, approval]
    category: productivity
    related_skills: [research-report]
---

# Decision checklist for the owner to tick

## When to Use

- The owner will tick the items personally: a list of candidates after a research report or a review — in any topic, not only research.
- The owner has ticked the checklist or written remarks on it: reread it, answer, do what was ticked.

Not for a plan that is approved as a whole (that is `research-report`) and not for the open items of the day (that is the journal).

## Standing rules

1. **Ticked with checkboxes, not a table.** Every item is a vault task `- [ ]`. A table, a list with a "recommendation" column, nested numbering inside a table — none of these can be ticked.
2. **One list — one file.** Do not split one decision over several files; the file may have sections by topic, but everything that needs a decision is a checkbox in one style.
3. **The agent's advice is a line inside the item, not the decision.** "Advice: do / don't". The owner may decide otherwise, including ticking something from "not recommended".
4. **Every item is self-contained:** what will be done (exact keys, commands, files) · what it rests on and its boundary · cost · what the owner does personally · advice. Without reading the report it must be clear what is being ticked.
5. **What is not ticked is not done.** The gate is "proceed" or answers to the remarks ("do it", "yes", "ok"): that is the "yes" for the ticked items, the literal word is not required. An answer to a direct question in chat is a "yes" within that question only.
6. **The file lives in the vault, next to the topic:** in the research folder of that topic — `Checklist — <topic>.md` (the name must be unique across the vault, otherwise wiki-links get confused); for a cross-cutting topic without its own folder — in the folder of the closest research. Into chat — one link `MEDIA:/<path>`.

## Procedure

① **Collect the candidates** from the report, the review or the rules. For each: what, what it rests on, boundary, cost, advice. Group them: do / later / don't / already enforced by code / remains a rule.

② **Write the file from the template.** Header: `status: awaiting the owner's ticks`. At the top a callout "How to tick": a tick `[x]` — we do it, empty — we don't; when done, say "proceed"; a remark — right in the line after "Note:". A line "My advice at a glance". Task items. Sections without checkboxes "for reference": what is already enforced by code, what remains a rule, what is already in progress ("no tick needed"). No "Owner's ticks: (empty)" item — the owner writes remarks in the items themselves.

③ **Into chat — the file and the advice.** A `MEDIA:` link, three to five lines: what you advise to tick, what not to do. Do not retell the file.

④ **The owner has ticked or written remarks** ("Note:"): reread the whole file. Into the header — a line "Owner's tick: we do …, we don't …". For every remark — an answer under the item as a sub-line `  - → **Agent:** …`: first the conclusion (agree or not, and why), then how it is proposed to be done and the cost; name an open question directly, one at a time.

⑤ **After the owner's word, do what was ticked** — irreversible consequences first; what closes the agent's own tools — last (the agent's guardrail skill, when one is installed). Along the way: the status in the header ("in progress", "done"), `[x]` on the finished items and a line "→ Agent, done: …" with what verified it.

⑥ **What remains open — into the journal** as one pointer item in "Open": Dataview reads only the journal, not the research folders.

## Item template

```
- [ ] **T1. Secrets do not reach answers or records.** A pattern-based detector… **Cost:** small–medium. **Boundary:** catches by pattern, not by meaning. **Your part:** enable with one command. **Advice:** do first.
  - → **Agent:** answer to the owner's remark.
```

## Pitfalls

- A checklist as a table, or with the advice in a separate column, cannot be ticked by the owner. Before sending, look at the file through the eyes of the person ticking: every decision has its own `[ ]`.
- A question with buttons (`clarify`) carries at most four options; the rest are dropped without a word, and the owner never sees them. More than four decisions are a checklist in a file. For buttons, pick the four that matter and ask about the rest separately.
- Do not hide decisions in "already doing" and "for reference" sections: needs a yes/no — a checkbox; does not need one — no checkbox and the note "no tick needed".
- Advice in chat without a file is not a checklist: the owner ticks in the vault; in words they answer only a direct question.
- Do not create a second file with the same items: links to one list — from the hub note, the overview and the journal.
- Read the remarks in the file, not from memory: the owner edits the vault directly and may not duplicate it in chat.
- Name the origin of every rule — the agent's, the system's or the owner's. The agent's own rule presented as "the rule says" or "the system requires" misleads the owner.
- Take the numbers in the items (cost, size, deadline) from the report files after their edits, and recompute the derived values (difference, range) with a script: a report corrected after a cross-check and the checklist drift apart silently — fix both in one pass.
- Do not write home paths into items: the private-path detector fires on them before sending and the file will not go out; when a path is needed, use an abbreviation with a legend (`H/` — the Hermes home directory).
