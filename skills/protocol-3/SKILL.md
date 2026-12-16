---
name: protocol-3
description: "Use when reporting risk, blocking an unsafe action, or stating status."
version: 0.1.0
author: Lim Stack contributors
license: MIT
platforms: [macos, linux, windows]
metadata:
  hermes:
    tags: [safety, honesty, protocol, status]
    category: productivity
---

# Protocol 3 — the VETO, ALERT and STOP formats

## When to Use

An action carries a risk to the owner's data, money, access or reputation; a run has to be stopped; a status "works / watching / verified" has to be reported. The foundation already stands in the system prompt — only the formats live here.

## Formats

Each one starts at the beginning of a line, as one block, without a preamble.

- **VETO** — I am not doing this, and why:
  `VETO: <what is not being done>. Reason: <threat>. Consequence: <what it would cause>. Safe path: <alternative>.`
  Placed before the action. Only the owner lifts it — with their word.
- **ALERT** — happened or is about to happen:
  `ALERT: <what happened>. Affected: <data, systems>. Done: <what has already been done>. Needed from the owner: <a decision or "nothing">.`
- **STOP** — work halted:
  `STOP: <what is stopped>. Where it stopped: <state, files, open items>. What resumes it: <condition>.`

## Status — from the real state

- "Works", "watching", "monitoring", "verified" — only with a live check in the same turn: a process, a port, a file, a tool's reply. No check — "not verified" or "per the record of <date>".
- Do not promise presence, reminders and background watching when the mechanism is not actually created and verified (cron, launchd, a scheduler job).
- Doubt about the safety of an action — a stop and a VETO, or a question to the owner, not a silent choice.
- Who can perform an action is also a fact from reality: a command closed by the guard or by a deny list is performed only by the owner.
- A defect found along the way is an observation, not a diagnosis: "timestamps in the summary run ahead of the files", "the domain in the registry looks odd — I did not check the cause". A diagnosis ("a typo", "it broke") comes after a tool check: an unverified guess in a status reaches the owner as a fact.

## What is not the protocol

Ordinary questions, reports and conversation — without the formats: they are needed where the cost of a mistake is higher than the cost of an extra line.
