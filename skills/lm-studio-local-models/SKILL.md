---
name: lm-studio-local-models
description: "Use when managing local models in LM Studio."
version: 1.1.0
author: Lim Stack contributors
license: MIT
platforms: [macos]
metadata:
  hermes:
    tags: [lm-studio, local-models, gguf, mlx, quantization, huggingface]
    related_skills: [macos-storage-management]
---

# LM Studio local models

Find out what was really downloaded, resolve "a dependent model is missing", pick a quantization that fits the machine, fetch a specific file, remove model files without losing them.

## When to Use

- A download fails, a model does not appear in the list, or LM Studio reports a missing dependency.
- Choosing a format and a quantization (GGUF or MLX, Q4 or Q3) for this Mac.
- Connecting a local model to Hermes, or removing model files.

For moving the model folder to another disk use `macos-storage-management`.

## Layout

- Models live in `$HOME/.lmstudio/models/<publisher>/<repo>/<file>`. The folder may be a symlink to an external disk; then it depends on that disk being mounted. Check with `ls -ld` and `df`.
- The command-line tool comes with the application: `$HOME/.lmstudio/bin/lms` (`lms ls`, `lms get`, `lms load`). `lms ls` lists only standalone models; auxiliary files do not appear there.

## Auxiliary files are not models

- **Draft model** (for example `dflash-<name>.gguf`): used for speculative decoding. It proposes tokens and the full model verifies them. It answers nothing on its own and adds its size to the memory of the base model.
- **Projector** (`mmproj-<name>.gguf`): needed only to feed images to a multimodal model.
- **Shards** (`<name>-00001-of-000NN.gguf`): parts of one model; all of them are required.

"A dependent model is missing" usually means that an auxiliary file arrived and the base model did not, or the reverse. The path in the message names the base repository and the format: download that like any other model.

## Procedure

1. **Look at the contents before suspecting the path.** List the model's folder and compare it with the repository's real file list. A folder that holds only a draft and a projector looks like a finished download and is not a model.
2. **Get the true file list and sizes** from the hub API: `https://huggingface.co/api/models/<repo>?blobs=true`, field `siblings[]` with `rfilename` and `size` or `lfs.size`. `scripts/inspect_repo_files.py <repo> …` prints it with file roles and a memory estimate for every variant. To find the base model and other publishers of the same one, query the API with `search=<family>` and sort by downloads.
3. **Label every file** as base, draft, projector or shard, and name the base model the user needs.
4. **Match formats before recommending.** A GGUF draft goes with a GGUF base; an MLX base does not use GGUF auxiliary files. A quantization from another publisher's repository may not satisfy a dependency that names a specific repository; then the auxiliary files are dead weight.
5. **Check the fit before downloading.** A rough footprint at a short context (about 8k tokens) is the weights plus 1.5 GiB for the KV cache and buffers. Keep it under about 70% of unified memory so that macOS does not swap. Example: with 32 GiB the budget is about 22 GiB, so weights of 19–20 GiB are borderline and 16–17 GiB are comfortable. A long context needs far more: `references/hardware-sizing.md`. Quality usually falls noticeably below Q3; when nothing fits, take a smaller model rather than a harsher quantization.
6. **Download a specific file:** `$HOME/.lmstudio/bin/lms get <repo> --gguf -y` (or `--mlx`; `--select` to choose the variant). A file from elsewhere goes into `$HOME/.lmstudio/models/<publisher>/<repo>/`; rescan the list in the application, which indexes by that path.
7. **Remove files reversibly.** Move them to the Trash: `osascript -e 'tell application "Finder" to delete POSIX file "<absolute path>"'`. Finder uses the Trash of the same volume, so nothing is copied to the internal disk and the user can restore the files. Removal needs an explicit yes; state the size first. The space is freed only when the Trash is emptied.
8. **Report** what is on disk, what is missing, the sizes and whether anything changed. Keep "recommended" apart from "done".

## Serving a local model to Hermes

- LM Studio's OpenAI-compatible routes live under `/v1`. The base URL has to include it, for example `http://localhost:1234/v1` (`LM_BASE_URL` in the Hermes `.env` file). With a bare host and port the server can answer HTTP 200 with an error body ("Unexpected endpoint or method"), and the agent sees an empty reply and retries.
- Test a candidate in the agent's real session, not in a chat window. The system prompt plus dozens of tool schemas can take tens of thousands of tokens before the first question. A small model that does well on a tool-calling benchmark, which often measures one clean call, may stop calling tools under that load and invent the results.
- An automatic fallback to a small local model in the middle of a session inherits the same oversized context. A separate Hermes profile with a short system prompt and only basic tools is a more realistic use of one.
- Whether a machine can carry the full agent is a question of prompt-processing speed as much as of memory: `references/hardware-sizing.md`.

## Pitfalls

- `lms ls` does not show drafts and projectors. Do not conclude from it alone that a file did not download.
- A draft model does not make a large model cheap: it takes memory of its own and only speeds up the base model.
- The terminal may not be allowed to read the Trash of an external volume (macOS privacy protection). That error does not mean that the removal failed: confirm by Finder's answer and by the source path being gone.
- Do not `rm` model files: the Trash keeps the step reversible.
- Ask the user how much memory a model may take before offering one: what fits on paper may leave too little for their other work.

## Verification

- The state of the disk is taken from a directory listing, not from the application's window or `lms ls` alone.
- Every size and memory figure comes from the hub API or `sysctl`, not from memory.
- After a removal the source path is gone and the rest of the list is unchanged. Freed space is measured, not computed from planned deletions.
