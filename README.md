# Lim Stack — general assistant skills

A distilled edition of the general-purpose skills of a personal AI assistant built on [Hermes Agent](https://github.com/NousResearch/hermes-agent). The skills are procedural knowledge: they tell the assistant *how* to work — checklists, research, unattended runs, safety formats, release hygiene, disk space, local models. They carry no personal names, paths or data and are meant to be installed as they are and refined afterwards.

## What is included

| Skill | What it does |
|---|---|
| `decision-checklist` | Turns a report or a review into one checklist of vault tasks that the owner ticks by hand; the agent's advice is a line inside each item, not the decision. |
| `fpf-analysis` | A first-principles (FPF) analysis of any topic: bounded contexts, decision criteria, alternatives, hand-offs, missing evidence, a conditional recommendation. |
| `lm-studio-local-models` | Local models in LM Studio: what was really downloaded, missing dependencies, choosing a quantization that fits, reversible removal, sizing a machine for a local agent. |
| `macos-storage-management` | Auditing a Mac's disk and moving bulky data to an external drive: measure, classify, copy, verify, switch; formatting, moving and deleting are authorized separately. |
| `night-mode` | A written protocol for unattended overnight work: scope, limits, a rollback copy, one check per step, a morning report; nothing may need the owner's "yes" while they are away. |
| `oss-release-prep` | Exporting part of a private stack to open source: inventory, authorship, cleaning, release gates, upload with a hash comparison, making a repository public. |
| `protocol-3` | The `VETO`, `ALERT` and `STOP` formats for blocking an unsafe action, reporting an incident and halting work, plus the rules for an honest status. |
| `research-report` | Research with a report: read-only reconnaissance, delegation to subagents, verification of claims against primary sources, assembly of a report folder with a source ledger and a plan for approval. |

Files that come with the skills:

| Skill | File | Purpose |
|---|---|---|
| `lm-studio-local-models` | `scripts/inspect_repo_files.py` | Files of a Hugging Face repository with sizes, roles and a memory estimate per variant (uses the network, read-only) |
| | `references/hardware-sizing.md` | Memory and prompt-processing arithmetic for a local agent |
| `macos-storage-management` | `references/relocation-targets.md` | What to move, how, and what to leave, by kind of application |
| `oss-release-prep` | `scripts/release_gates.py` | Six gates over an export tree: two secret scanners, private terms, personal paths, foreign letters, hygiene |
| | `scripts/trace_gate.py` | Second pass: identifiers, addresses, phones and your own words, by file and line |
| | `scripts/blob_manifest.py` | Manifest of git blob hashes and its comparison with a GitHub listing |
| | `scripts/verify_public_repo.sh` | Downloads a public repository by its manifest and compares the hashes |
| | `scripts/tests/test_gates.py` | Self-check of these four tools |
| | `examples/personal-terms.example.txt` | Format of the private word list, invented entries |
| `research-report` | `scripts/check_claims.py` | Looks up a list of statements in their sources and prints the fragments (uses the network for web sources) |
| | `scripts/check_direction.py` | Formal check of the files a researcher returned |
| | `scripts/verify_digest.py` | Quotes and links of a digest against the source ledger |
| | `scripts/build_sources_ledger.py` | Builds the source ledger of a report |
| | `scripts/linkcheck.py` | Broken wiki-links, names and words with mixed alphabets |
| | `scripts/run_utf8.py` | Runs a script with long non-ASCII literals |
| | `references/checking-claims.md` | Checking statements against the primary source |
| | `references/assembly-checks.md` | Quotes, the ledger and the order of checks |
| | `references/quant-claims.md` | Calculations, two results for one value, proxies |
| | `references/report-revision.md` | Revising a finished report when the inputs change |
| | `templates/blueprint-common.md` | Common brief for the second wave: a plan for one candidate |

The Python scripts need Python 3.9 or newer and its standard library only. `release_gates.py` also calls [gitleaks](https://github.com/gitleaks/gitleaks) and the detector of the [`lim-outbound`](https://github.com/0x0041/lim-outbound) plugin; without them the matching gate fails with an explanation until you install the tool or leave the gate out with `--skip`.

Layout:

```text
skills/<skill-name>/SKILL.md        # the skill
skills/<skill-name>/references/     # optional depth, loaded on demand
skills/<skill-name>/scripts/        # optional helper scripts
skills/<skill-name>/templates/      # optional templates to copy (research-report)
skills/<skill-name>/examples/       # optional example files (oss-release-prep)
LICENSE                             # MIT
README.md
```

## Installation

All eight skills are plain Hermes skills (`SKILL.md` plus the optional folders above). Pick one of the ways below.

### 1. Copy or link into the Hermes skills directory

```bash
# copy
cp -R skills/decision-checklist ~/.hermes/skills/productivity/
# or link, to keep editing in the checkout
ln -s "$PWD/skills/decision-checklist" ~/.hermes/skills/productivity/decision-checklist
```

`~/.hermes/skills/` is the local tier of `$HERMES_HOME/skills/`. A category subfolder such as `productivity/` or `research/` is optional: Hermes walks the skills directory recursively and loads both `skills/<category>/<name>/SKILL.md` and `skills/<name>/SKILL.md`. Check with `hermes skills list`.

### 2. Keep the checkout where it is and point Hermes at it

```yaml
# ~/.hermes/config.yaml
skills:
  external_dirs:
    - /path/to/lim-skills/skills
```

### 3. Install from the repository as a tap

```bash
hermes skills tap add 0x0041/lim-skills
hermes skills install 0x0041/lim-skills/decision-checklist
```

A tap is a GitHub repository whose `skills/` folder holds `SKILL.md` directories. `hermes skills tap add` defaults to `path: "skills/"`, which matches this layout; `hermes skills tap list` shows the effective path.

### 4. As a plugin

Hermes also loads skills from plugins. The tree already follows the portable package layout (`skills/<name>/SKILL.md`): add a `plugin.json` at the root to turn it into a portable Agent Plugins v1 package, or register the skills with `ctx.register_skill()` in a native `plugin.yaml` plugin, then `hermes plugins install 0x0041/lim-skills`. Plugin skills are namespaced (`<plugin>:<skill>`), read-only and loaded on explicit request. See the Hermes documentation: `developer-guide/plugins` and `developer-guide/creating-skills`.

## What each skill assumes

`macos-storage-management` needs only a Mac and a terminal, `lm-studio-local-models` also LM Studio. The others rely on the assistant having some of these:

- **A task board** — a kanban with cards (`todo_list`, card identifiers) for open items and delegation.
- **A journal** — a daily note with an "Open" section that a Dataview query reads; open items are pointed to from the journal, one pointer per checklist.
- **A notes vault** — an Obsidian-style Markdown vault with research folders, a hub note (`README.md`) carrying a map and an "awaiting a decision" block, task checkboxes (`- [ ]`), callouts and wiki-links. The skills write reports to `<vault>/research/YYYY-MM-DD-<topic>/` and refer to the vault as `<vault>`.
- **Delegation** — `delegate_task` with `action: steer` and `action: continue`, `action: list`, subagent transcripts.
- **The Hermes CLI** — `hermes config get`, `hermes doctor`, `hermes skills`.
- **Tools** — `terminal`, `read_file`, `search_files`, `patch`, `write_file`, `web_extract`, `web_search`, `session_search`; `qmd` for the notes index (optional).

Roles used throughout: **owner** — the human the assistant works for; **agent** — the assistant itself.

Figures and defaults in the skills are starting points, not measurements: adjust them to your own setup.

## Checks

The tree is English-only and carries no personal names, home paths, board identifiers or dated incidents. The release tools check that, and they have a self-check of their own:

```bash
python3 skills/oss-release-prep/scripts/tests/test_gates.py
python3 skills/oss-release-prep/scripts/release_gates.py --terms <your word list> <copy of the tree>
python3 skills/oss-release-prep/scripts/trace_gate.py -v --terms <your word list> <copy of the tree>
```

Use a copy without `.git`: the hygiene gate reports that folder. Keep the word list outside the tree.

## License

MIT — see [LICENSE](LICENSE).
