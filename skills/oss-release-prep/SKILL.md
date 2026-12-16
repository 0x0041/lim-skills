---
name: oss-release-prep
description: "Use when exporting part of our stack to open source."
version: 0.1.1
author: Lim Stack contributors
license: MIT
platforms: [macos, linux]
metadata:
  hermes:
    tags: [opensource, release, licensing, inventory, sanitization, monorepo]
    related_skills: [github, codebase-inspection]
---

# Exporting part of the stack to open source

## When to Use

When the owner asks "what of ours can become public history", "bring it into the shape of an open-source project", "split it into modules" — inventory and a map first. Publication rule: private repositories — without asking, public ones — only after the owner's explicit confirmation for the specific repository. The result of the first pass is a task note and a map in the journal, not a repository.

The owner's goal for the project — one public repository of their approach to working with AI, where memory is the core rather than the whole project; the other modules are published after it. Two acceptance criteria for every module: (1) the owner repeats the installation from scratch guided only by the repository; (2) for someone else a link is enough — installed, and it works without manual edits. Publication goes module by module and without waiting for a perfect state: a module ships clean and installable, refinement continues after publication. The plan "first bring everything to ideal, then publish" contradicts this frame — fix the plan, not the frame.

## Procedure

1. **Inventory by doing, without promises.** For every candidate: lines of code (without `__pycache__` and build output), lines and the number of tests, whether there is a README/license. Example: `find <dir> -name '*.py' -not -path '*__pycache__*' | xargs wc -l`. Count the tests separately: our modules have more tests than code, and that is the main public argument.
2. **Separate ours from someone else's.** Third-party material (upstream plugins, hub skills, vendored libraries) is never published under our name — in the map it stays on the line "not ours". Check authorship in the manifest/header of the module itself, not from memory.
3. **Measure the personal coupling before cleaning.** `grep -rniE '<owner name>|<assistant name>|<home dir>|<external disk>|<vault>' <dir>` and separately over the tests; count hits **by files**, not as a total — a total does not show the amount of work. Tests and fixtures carry the machine's paths on a par with the code.
4. **Classify every module:** A — moves almost as is (coupling cleanup + English documentation); B — needs parameterization (collections, paths, model names; third-party licenses of models and datasets in the README); C — personal, never published (routines, persona, memory, data, chat-platform configuration, personal automation).
5. **Format:** the main repository is the entry point and links to the rest; under every module — a separate repository. "All at once" — a scenario in the main repository, "separate pieces" — by the link to the module. Hermes installs a plugin both from a subfolder (`owner/repo/path`) and from the repository root. The decision history — in `docs/decisions` of every repository: the owner's research and hand-offs already contain the reasons for the decisions and are rewritten without names. Git starts clean: the private mirror is not imported.
6. **Questions for the owner that cannot be decided silently:** the name, the license, one repository or many, whether to include cloud/sandbox modules. Put them in a separate "for approval" block.
7. **Export — in phases, one module at a time**, class A first; every phase closes with its own test run on the published layout. Before exporting a module — a separate research pass "how others have implemented this and what to refine": a module goes to the public repository when research and refinement are in order; the private repository of a module can be filled before the final version.
8. **Walk the stranger's path before publishing the module.** Installation is verified by the text of the repository, not by memory of the private layout: clone → quick start from the README → install from the module subfolder → check (the "doctor" is green). Steps done by hand (daemons, local models, paths, permissions) either go into an install script or are named in the README in a separate section "needed before and after". The criterion "a link is enough for someone else" does not count as met until this path has been walked blind, by the README.

## Repository hygiene — three mandatory gates before any push

The owner's standing rule: make sure that no sensitive information leaks, and that everything which goes into git is in English and carries no personal references. It applies to private and public repositories alike; the documentation language is settled — English only. The frame confirmed by the owner: English only for what goes into git; the owner's working system stays as it is, in their native language and personal. It is the edition for the repository that is translated, not the live system.

1. **Sensitive — zero.** Secrets — `gitleaks dir <export tree> --no-banner --redact --report-format json --report-path <report.json>` (install it and check the version first): exit code 0 and an empty report, code 1 — findings. The whole tree is scanned, including tests, fixtures, examples and documentation. On top — a local secret detector with a private-terms list. Personal data — zero: names, home paths, chat identifiers, addresses, email, phone, usernames, server addresses. Count hits by files, not as a total.
2. **English only.** Code, comments, README, examples, commit messages and descriptions — in English. The check — a Cyrillic search over the tree; exceptions — only files explicitly marked as translations.
3. **No references to the owner.** Roles — "owner/agent"; personal facts, habits, circumstances and decision history do not get into the text. Commit metadata is the same kind of coupling: before the first public commit, email hiding is enabled (see Pitfalls).

Every gate closes with a run with a recorded result (what was scanned, with what, how many findings) in the export task — "looked at it with my eyes" is not a result. What did not pass is not pushed; it is fixed in the export tree.

## Export now: distilled editions into private repositories

The owner's instruction: "to start with, just drop a distilled version of what we already have into private repos, and we refine later". For private repositories the order is: first an edition of what exists, refinement after. A distilled edition — the behavior is the same, no new features; the mechanism and stub examples are carried over, personal names, paths, lists, data and logs are not.

1. The export tree of a module — a subagent in `~/.hermes/release/<repository>/` (write only there, sources read-only, nothing goes outside); the layout — a Hermes plugin directory with `LICENSE`, `README.md`, `tests/`, skills in `skills/`.
2. The gates — a release-gates script over the tree: A1 gitleaks, A2 the secret detector, A3 its list of private terms, B personal references, C Cyrillic, D hygiene; it prints only numbers and file names; exit 0 — only when every gate passes. Before the first use the script is checked in both directions: on the source (it must fail with exact counts) and on a clean folder.
3. Tests pass in the export tree; the agent repeats the gates and reviews the tree personally; the private repository is created and filled through the GitHub integration; the link and the commit hash go into the task file.
4. Assumptions made without asking, for private repositories (the owner may cancel them): names after the module names, the MIT license, a copyright line without the owner's name.

## Pitfalls

- gitleaks: a placeholder line of identical characters shaped like a token does not count as a secret (checked: 36 identical letters — no findings, a random string of the same length — a finding), so probe the detector with a random string through `gitleaks stdin`; take the exit code right after gitleaks, without a pipeline — piped through tail, the exit code belongs to tail, not to gitleaks; `--redact` is mandatory, otherwise the report and the log contain the secret itself. Deleting a file with `rm` may be allowed by the command guard only with a literal path under the scratch cache — a path through a variable it does not parse, and it closes the whole command.
- gitleaks also gives findings outside the export tree — in research material folders holding saved copies of other people's pages and documentation: example keys from READMEs and docs (gitleaks, TruffleHog, restic, Hermes) and public keys embedded in a foreign site's HTML. Read the report **by files, not by the number of findings**: a hit in a file you did not write is an example from someone else's text, not a leak — name it so in the report (how many findings, in which files, whether there is at least one in what we wrote). A non-zero exit code over such a folder is not a publication stop; a stop is a finding in the tree that gets pushed. Keep copies of other people's pages outside the mirrored vault: they drag foreign key examples and volume into the mirror.
- Tests are the heaviest cargo: mocks and fixtures reproduce the private layout, so "10 lines of coupling in the code" can mean 30 edits in the tests. The coupling measurement always includes the test tree.
- The module license is not enough: dependent models and datasets have their own licenses — list them in the README before the first push, otherwise the publication is formally incomplete.
- Skills are procedural knowledge and the best portable cargo, but they are written "for us": before publication the roles are rewritten to "owner/agent", and personal names and paths go.
- Installation from the published layout is checked separately: the private directory structure may differ from the repository one, and "the module works" does not mean "the module installs from its subfolder".
- Some directories and commands are closed by the command guard: a block is not a breakage and not a reason to declare the task impossible — take another tool (`search_files`, `read_file`, reading through an interpreter).
- Cleaning does not end with files: commit metadata is the same kind of leak. Commits made through the API are signed with the account's primary email until "Keep my email addresses private" is enabled in the GitHub settings — enable it before the first public commit; the repository history is immutable.
- The write path is checked before the export, not during it: a throwaway private repository (create → write a file → read it back independently → delete) confirms both the write access and the token's scope; the recipe — in the `github` skill, its repository-management reference.
- The result of the pass is not "we decided to publish" but volume: lines of code, tests and personal coupling per module, plus the list of questions only the owner can answer.
