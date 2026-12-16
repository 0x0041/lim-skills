# Lim Stack — general assistant skills

A distilled edition of the general-purpose skills of a personal AI assistant built on [Hermes Agent](https://github.com/NousResearch/hermes-agent). The skills are procedural knowledge: they tell the assistant *how* to work — checklists, research, unattended runs, safety formats, release hygiene. They carry no personal names, paths or data and are meant to be installed as they are and refined afterwards.

## What is included

| Skill | What it does |
|---|---|
| `decision-checklist` | Turns a report or a review into one checklist of vault tasks that the owner ticks by hand; the agent's advice is a line inside each item, not the decision. |
| `fpf-analysis` | A first-principles (FPF) analysis of any topic: bounded contexts, decision criteria, alternatives, hand-offs, missing evidence, a conditional recommendation. |
| `night-mode` | A written protocol for unattended overnight work: scope, limits, a rollback copy, one check per step, a morning report; nothing may need the owner's "yes" while they are away. |
| `protocol-3` | The `VETO`, `ALERT` and `STOP` formats for blocking an unsafe action, reporting an incident and halting work, plus the rules for an honest status. |
| `research-report` | Research with a report: read-only reconnaissance, delegation to subagents, verification of claims against primary sources, assembly of a report folder with a source ledger and a plan for approval. Ships four references and four helper scripts. |
| `oss-release-prep` | Exporting part of a private stack to open source: inventory, separating ours from third-party, measuring personal coupling, classification, three hygiene gates before any push. |

Layout:

```text
skills/<skill-name>/SKILL.md         # the skill
skills/<skill-name>/references/      # optional depth, loaded on demand
skills/<skill-name>/scripts/         # optional helper scripts
LICENSE                             # MIT
README.md
```

## Installation

All six skills are plain Hermes skills (`SKILL.md` plus optional `references/` and `scripts/`). Pick one of the ways below.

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

The procedures are the same as in the live system they come from. They rely on the assistant having:

- **A task board** — a kanban with cards (`todo_list`, card identifiers) for open items and delegation.
- **A journal** — a daily note with an "Open" section that a Dataview query reads; open items are pointed to from the journal, one pointer per checklist.
- **A notes vault** — an Obsidian-style Markdown vault with research folders, a hub note (`README.md`) carrying a map and an "awaiting a decision" block, task checkboxes (`- [ ]`), callouts and wiki-links. The skills write reports to `<vault>/research/YYYY-MM-DD-<topic>/` and refer to the vault as `<vault>`.
- **Delegation** — `delegate_task` with `action: steer` and `action: continue`, `action: list`, subagent transcripts.
- **The Hermes CLI** — `hermes config get`, `hermes doctor`, `hermes skills`.
- **Tools** — `terminal`, `read_file`, `search_files`, `patch`, `write_file`, `web_extract`, `web_search`, `session_search`; `qmd` for the notes index (optional).

Roles used throughout: **owner** — the human the assistant works for; **agent** — the assistant itself.

## Hygiene

The tree is English-only and carries no personal names, home paths, board identifiers or dated incidents. Before publishing, run secret scanning (for example `gitleaks dir .`) and a Cyrillic search over the tree; the `oss-release-prep` skill describes the gates.

## License

MIT — see [LICENSE](LICENSE).
