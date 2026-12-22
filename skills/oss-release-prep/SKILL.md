---
name: oss-release-prep
description: "Use when exporting part of a private stack to open source."
version: 0.3.0
author: Lim Stack contributors
license: MIT
platforms: [macos, linux]
metadata:
  hermes:
    tags: [opensource, release, licensing, inventory, sanitization, monorepo]
    related_skills: [github, codebase-inspection]
---

# Exporting part of a private stack to open source

## When to Use

The owner asks "what of ours can be made public", "turn this into an open-source project", "split it into modules", or asks to publish or update an edition that already exists. Not for an ordinary push to a repository that was public from the start.

Start with an inventory and a map, not with a repository. Creating or filling a public repository needs the owner's explicit yes for that repository; agree separately whether private ones may be created without asking.

Two terms used below: the **live system** is what the owner runs, in their own language and with their own data; the **edition** is the cleaned copy that goes into git. Only the edition is translated and generalized; the live system is never edited for the sake of a release.

A module is ready when a stranger can install it from the link alone, without hand edits. It does not have to be perfect: a module ships clean and installable, and improvement continues after publication.

## Tools in this skill

| File | What it does |
|---|---|
| `scripts/release_gates.py` | Six gates over the export tree: secrets (two scanners), private terms, personal paths, letters of another script, hygiene |
| `scripts/trace_gate.py` | Second pass: board, session and subagent identifiers, e-mail and server addresses, phones, your own words; prints file:line |
| `scripts/blob_manifest.py` | Manifest of git blob hashes and its comparison with a GitHub listing |
| `scripts/verify_public_repo.sh` | Downloads the published files by their public address and compares the hashes |
| `scripts/tests/test_gates.py` | Self-check of all four in both directions |
| `examples/personal-terms.example.txt` | Format of the private word list, with invented entries |

They need Python 3.9+; `gitleaks` for gate A1, the `lim-outbound` plugin for gate A2, `git` and `curl` for the public check. A gate whose tool is missing fails and says so; `--skip` leaves it out on purpose and the result line names it.

## Procedure

1. **Take the inventory with commands.** For every candidate: lines of code without caches and build output, lines and number of tests, README and license present or not. Count the tests separately: they are the best public argument a module has.
2. **Separate your own work from other people's.** Upstream plugins, hub skills and vendored libraries are not published under your name. Read the authorship in the module's own manifest or header, and compare skills with the ones Hermes ships by name and by text: a skill that was only translated or slightly extended still belongs to its author. Either keep the original `author` field and license notice in the edition or leave the skill out. No gate catches this.
3. **Measure the personal coupling before cleaning.** Search for names, home paths, disks and the vault, separately in code and in tests, and count hits **per file**: a grand total does not show the amount of work.
4. **Classify every module.** A: moves almost as it is. B: needs parameters (paths, collections, model names) and notes on third-party licenses. C: personal, never published: persona, memory, data, routines, chat-platform configuration. Some subjects are closed as a whole, not only their details: a module built on one is dropped, not cleaned. Ask the owner for that list.
5. **Agree on the shape.** A layout that works: one entry-point repository that links to the rest, one repository per module. Hermes installs a plugin from the repository root and from a subfolder (`owner/repo/path`). Git history starts clean; a private mirror is never imported.
6. **Ask what cannot be decided silently:** names, license, one repository or many, closed subjects, which modules go public. Put the questions in one block "for approval".
7. **Export module by module,** class A first, into an export tree such as `$HERMES_HOME/release/<repository>/`. The behaviour stays the same; the mechanism and invented examples move over, names, paths, lists, data and logs do not. A subagent may do it with write access to that folder only, sources read-only, nothing sent out.
8. **Pass the gates and the tests** (next section), then read the tree yourself.
9. **Walk the stranger's path** by the text of the README, on a clean profile: clone, quick start, install, check. Steps done by hand (services, local models, permissions) go into an install script or into a README section of their own.
10. **Upload and verify** by the sections below.

## Gates before any push

The rules are the same for private and public repositories: a private one tends to become public later.

1. **Nothing sensitive.** No secrets, names, home paths, chat identifiers, addresses, phones, user names, servers. The whole tree counts: tests, fixtures, examples, documentation.
2. **One language.** Code, comments, README, examples, commit messages and descriptions are in the language of the edition, normally English. Language data inside code (stop words, status markers, aliases, letter ranges in a tokenizer) is replaced with working equivalents rather than deleted, otherwise the function is lost. Defaults changed this way have not been measured on a real corpus: the README has to say so.
3. **No traces of the owner.** Roles are "owner" and "agent". Personal facts, habits and the story of decisions stay out. So do case notes without a name: identifiers of cards and sessions, dates of incidents, questions from a private test set. Carry over the mechanism and the conclusion, not the case.

```bash
S=skills/oss-release-prep/scripts
export RELEASE_TERMS_FILE="$HERMES_HOME/personal-terms.txt"   # outside every published tree
python3 "$S/tests/test_gates.py"                # the gates themselves work
python3 "$S/release_gates.py" <tree>            # RESULT: PASS
python3 "$S/trace_gate.py" -v <tree>            # RESULT: PASS, then open every "to read" line
```

- Record the result of every run in the task: what was scanned, with what, how many findings. "I looked through it" is not a result. What did not pass is fixed in the export tree, not in the gate.
- Write the word list first and keep it private. The gates find patterns and listed words; they do not understand meaning. After them, read the changed files as a stranger and ask what they tell about the owner.
- After changing a gate, run the self-check: planted samples must fail, a clean tree must pass. Run it over the uncleaned source too: a gate that finds nothing there is blind.
- Typical blind spots: files without an extension, bytecode folders that are skipped without a word, file names, and a missing folder that counts as clean.

## Upload

**Channels.** `git push` keeps local history and file modes, and serves CI and releases; it needs credentials on the machine, which is the owner's action. The GitHub MCP server is enough to fill a repository: `push_files` for a batch, `create_or_update_file` for one file. Check the channels already configured before asking for new credentials, and do not reuse a token issued for one channel in another. Use one channel per repository: files uploaded through the API create their own history, and a later push of an unrelated local one is rejected.

**Before the start**
- Prove the write path on a throwaway private repository: create, write a file, read it back independently, look at the commit's author address, delete.
- Turn on "Keep my email addresses private" in the GitHub settings before the first commit: commits made through the API carry the account's address, and published history cannot be recalled.
- Build the manifest from the exact tree that will be uploaded: `blob_manifest.py manifest <tree> --out <manifests>/<repo>.txt`.
- Look at the commits already there. If somebody else has started, adapt to their history.

**Uploading through MCP**
1. Create the branch first with one small file such as LICENSE: calls to an empty repository answer `409 Git Repository is empty`.
2. Take the exact bytes. `read_file` adds line numbers, so read through the terminal in parts. Keep indentation, blank lines and the final newline.
3. Send batches of moderate size, about 12,000 characters of content per call; a large file goes alone and is never split between calls.
4. After every batch compare the hashes: `git/trees/<branch>?recursive=1` or directory listings saved as JSON, then `blob_manifest.py diff`. Check every file, not a sample.
5. Re-upload a file that differs with `create_or_update_file` and its current `sha`. History is not rewritten.

**Delegating it.** Split a large tree by folders between a few subagents. Give each one the same hash comparison and ask for a "path: hash" report; verify the repository yourself anyway. Parallel uploads into one branch collide: on a 409 or a conflict repeat the call after a few seconds. Accept by the final tree and the hashes, not by the number of commits.

**Pushing with git.** Work on a copy of the tree in a temporary folder. Set the author and the credential helper for the one command with `-c`, so the owner's global git configuration stays as it was. Compare `git ls-tree -r <branch>` with the remote tree afterwards.

**Done** means that every path of the manifest matches by hash and nothing extra is in the repository. For a public one also run:

```bash
MANIFEST_DIR=<manifests> sh "$S/verify_public_repo.sh" <owner> <repo>
```

A listing shows that a file is stored; only a download of the public address shows that it is published.

## Making a private repository public

First check what its history holds. If old commits carry a real address or anything else that must not go out, changing the visibility publishes all of it, and the way out is to recreate the repository.

1. Make a trial commit in a throwaway repository and confirm that it carries a no-reply address.
2. Tell the owner what will be lost with the old repository (commit history, issues, stars, links to commits) and get a yes for this repository by name.
3. Delete the old one, create a public one with the same name, upload by the manifest, run `verify_public_repo.sh`.

## What the GitHub MCP server does not do

As seen in the tool set this skill was written against; look at the current tool list before relying on it.

- It does not change the visibility of a repository. That is done in the web settings, with `gh`, or by recreating it.
- It does not grant access. It can only list collaborators; invitations are made under Settings → Collaborators or with `gh`.
- It does not keep the executable bit: files arrive as mode `100644`. In the README write `sh install.sh`, not `./install.sh`; a real bit needs a git push.
- It does not create releases or set up CI.

Say so directly and name the regular way. Reading a stored token to get around the limit is not one.

## A set of repositories

- **Code decides where a module lives.** A thin wrapper over another module's code belongs inside that module. Look at what it imports.
- **Add every new repository to the entry point.** A module uploaded later is easy to leave out of the list.
- **Check the links across the set before calling it ready.** Write out the external names the editions mention: related skills, helper commands, shared settings. Each is inside the set, outside it on purpose (Hermes itself, a third-party service), or dangling. Report the dangling ones by name, with what stops working.
- **Map role names to files.** When a skill calls a helper by its role, say which repository and path hold it.
- **Describe the tree that exists.** After every edit or exclusion bring the README and the repository description in line with the actual files.

## Pitfalls

**Secret scanning**
- `gitleaks` does not count a token-shaped string of identical characters as a secret. Test a scanner with a random string.
- Take the exit code straight from `gitleaks`: after a pipe it belongs to the last command. Always pass `--redact`, otherwise the report holds the secret itself.
- Folders with saved web pages and documentation give findings from other people's examples. Read such reports by file. A finding in the tree that is about to be pushed always stops the release.
- Tool output may mask strings that look like secrets, so a harmless fixture reaches the uploader altered and its hash differs. Read the bytes in another form (`xxd -p <file>`), but only for a fixture the scanners have already passed. In any other case stop.

**Hashes**
- The hash is `sha1("blob <length>\0" + content)`. A sha256 of the file matches nothing on GitHub.
- A mismatch is nearly always a copying error rather than the channel: a tab turned into spaces, a lost final newline, one extra character in a long line. Compare what was sent with the file line by line.
- Any edit makes the manifest stale. Do not edit a tree while it is being uploaded: wait, edit, rebuild the manifest, re-upload only the changed files.

**Content**
- Tests weigh the most: mocks and fixtures copy the private layout, so a few lines of coupling in code can mean many more edits in tests.
- The module's license is not enough: models and datasets it depends on have their own. Name them in the README before the first push.
- Skills carry paths in plain prose. Generalize them to `$HERMES_HOME`, `<vault>`, `<backup disk>`.
- File sizes do not show what changed since the last release when the live system and the edition are in different languages. Use the git history of the live code: `git diff --stat <commit of the last release> HEAD -- <paths>`.
- "The module works" does not mean "the module installs from its subfolder". Check the published layout separately.

**Working environment**
- A command guard that refuses a command or a path is not a failure and not a reason to give up. Use the regular tool (`read_file`, `search_files`) or report it; do not try to get past it.
- Two sessions can work on one release. Write into the shared task who uploads and that finished repositories are closed for further commits; check the head of each branch before reporting.

## Verification

- The self-check is green, both gates pass on the tree, and every "to read" line has been opened.
- The module's own tests pass in the export tree.
- Manifest and repository are identical; for a public repository `verify_public_repo.sh` ends with OK.
- The README names exactly the files that are in the tree, and its install steps have been walked through.
- The report gives numbers from the tree (files, bytes, gates, tests) and lists the questions only the owner can answer.
