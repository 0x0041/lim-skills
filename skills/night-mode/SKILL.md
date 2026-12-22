---
name: night-mode
description: "Use for unattended/overnight work (keep going without me)."
version: 0.3.0
author: Lim Stack contributors
license: MIT
platforms: [macos, linux]
metadata:
  hermes:
    tags: [unattended, night-mode, autonomy, handoff]
---

# Night mode: unattended work

A written protocol for working while the owner is away. They leave — one rule: nothing may need their "yes" while they are gone.

## When to Use

The owner asks for unattended or overnight work: "keep going without me", "work until morning", "do what you can while I am asleep" — and expects a report to read afterwards. Not for an interactive session where the owner answers questions as they come.

## Before the start

1. Write down the scope: which files, components and tasks. The owner named the scope — work inside it; did not name it — by the open items (`todo_list`, kanban, the "Open" section of the day's journal in the vault).
2. Everything that needs the owner's "yes" is out of scope: `SOUL.md` and the persona rules, access rights, deletion and moving of large volumes, sending to third parties, paid infrastructure. Such items go straight into the morning report.
3. Check that no planned action will raise a confirmation prompt: go through `approvals.mode` in `config.yaml` (`hermes config get approvals.mode`) and through the commands to be run. Getting around a block is not an option. A turn started by a background process or by a subagent's return is unattended in the daytime too: there is nobody to approve, so a command that needs approval is refused outright.
   Rewrite in advance what the guard refuses in such a turn. Typical cases: inline code (`python3 -c`, `node -e`), a script passed through a heredoc, a command with Docker variables in front of it (`DOCKER_HOST=… docker …`). Write the script to a file with `write_file` and run the file by name; read files with `read_file` and `search_files`. If the plain form is refused too, the action goes into the morning report.
4. Set the limits: time (for example, until 08:00) and the number of steps. Keep the machine awake: `caffeinate -i -t <seconds>` through `terminal` — otherwise the Mac falls asleep and background work stops with it. The condition is mains power and an open lid; to check — `pmset -g batt`.
5. Take a starting point: a copy of the files to be edited in `$HERMES_HOME/backups/<date>-night/` (this is the Hermes home of the active profile; take the path from the environment, do not hard-code it). For long work — keep a summary and an "Open" section in the day's journal: the session must be restartable without losing state. There is no shared hand-off file — parallel sessions would overwrite it.

## During the work

- One step — one check. An edit is done when a tool confirms it: syntax (`ast.parse`, `sh -n`, `node --check`), the test set of your area, a live check of the effect.
- Long tasks — through `delegate_task` with disjoint files; the main session does not write into their areas. A subagent's report is a claim: the agent verifies the artifact.
- Edits to rules, skills and access rights — with an independent check: give a reviewer through `delegate_task` only the diff and the criterion, without the author's reasoning.
- Write significant progress and obstacles into the reply: the owner will read it later.
- Background work that interferes with edits (cron, the curator) — stop it with its regular controls and bring it back afterwards, not by editing someone else's files.

## What stops the work

- An action that needs the owner's "yes" is required: do not try it, write it into the morning report.
- A confirmation prompt did come up: stop, do not look for a workaround.
- Two failures of the same background line in a row, or an error that cannot be fixed without editing the owner's rules.
- The time or step limit is exhausted.
- An edit breaks the live system: tests fell or `hermes doctor` shows errors after it — roll the edit back from the copy of step 5 and stop.

## Morning report

Short, for the owner's signature:

- Done — item by item, confirmed by what.
- Checked: `hermes doctor` (checks, errors, warnings), tests, the rollback copy.
- What was in the way.
- What is waiting for a "yes": as a list, each with size, cost, consequences.
- Which rule and config files were changed.

## Verification

The protocol counts as working when not a single confirmation prompt came up during the night, `hermes doctor` at the end shows zero errors, and every "done" in the report is backed by tool output.
