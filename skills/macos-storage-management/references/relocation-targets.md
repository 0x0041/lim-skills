# Relocation targets by kind of application

Use this table after measuring actual sizes. Prefer the application's own mechanism, and keep small active state internal unless the user wants a setup that depends on the external drive. Settings and paths change between versions: check them in the application before relying on them.

| Kind of data | Where to look | Treatment |
|---|---|---|
| Game libraries | the launcher's folder in `$HOME/Library/Application Support` | Add a library folder on the external disk and move the games through the launcher. Saves, user data and configuration stay internal. |
| Docker Desktop | `$HOME/Library/Containers/com.docker.docker/Data/vms/` | Move the disk image through the application's settings (Resources, disk image location); that is the supported way. Do not copy `Docker.raw` by hand or edit a settings key instead. Compare logical and allocated sizes. |
| Virtual machines | the VM manager's container or documents folder | Shut down the machine and the application, move the whole bundle, open it from the new place so that it is registered there. A symlink may not be enough: the old bookmark can still start the internal copy. Confirm with `lsof` which image is open before removing anything. |
| LM Studio models | `$HOME/.lmstudio/models` | Move only the model weights, through the application's setting or a symlink after quitting it. Extensions, credentials and conversations stay internal. |
| Ollama models | `$HOME/.ollama/models` | `OLLAMA_MODELS`, if every way of starting the server receives it: a variable set in the shell may not reach a server started from the desktop or by a LaunchAgent. Otherwise a verified symlink with every server stopped. |
| Hugging Face cache | `$HOME/.cache/huggingface` | `HF_HOME`, or a symlink on APFS. The cache contains symlinks and locks, so exFAT is a poor place for it. |
| Models of a local search index | the tool's folder in `$HOME/.cache` | Move the model files, not the live index. Treat partial-download files as incomplete. |
| Windows compatibility layers (Wine bottles) | the application's folder in `$HOME/Library/Application Support` | Quit the application and every Wine process first. APFS only: bottles rely on links and metadata. |
| VM bundles of desktop AI tools | the application's folder in `$HOME/Library/Application Support` | Only if the user accepts the dependence on the drive. Quit the application, keep the bundle structure, test the local mode afterwards. Sessions and configuration stay internal. |
| Messengers | `$HOME/Library/Group Containers` | Do not move the container or the live database. Use the media-cache controls and, where supported, an external download folder. |
| Downloads and cold archives | `$HOME/Downloads`, dated exports, finished projects | A plain copy with a content check is usually enough. Tell cold archives from active repositories and worktrees. |
| Applications | `/Applications` | Avoid moving them in bulk: updaters, privacy permissions and launch services can break. Single self-contained applications only when the gain justifies it. |
| Homebrew and developer tools | `/opt/homebrew`, `/usr/local`, `/Library/Developer` | Active installations stay internal. Review stale caches and unused runtimes for cleaning. |
| Hermes | `$HERMES_HOME` | Configuration, credentials, memory, sessions, plugins and the runtime stay internal. Only cold exports or reviewed caches may move. |
| macOS itself | system volumes, Preboot, VM and swap, update snapshots | Do not relocate or delete by hand. |

## Copy and switch

For an ordinary folder on APFS without a mechanism of its own, this form keeps links, hard links, extended attributes and sparse files:

```bash
rsync -aEHS SOURCE_DIRECTORY/ DESTINATION_DIRECTORY/
```

Recent macOS versions ship `openrsync` under this name: run `rsync --version` and try the options on a small folder first.

1. Compare relative paths, file types, sizes of regular files and symlink targets. Hash critical and cold data. Keep both listings in a scratch folder, so that a failed comparison stops the switch.
2. Rename the original to a backup next to it.
3. Create the symlink or change the configuration, then test the application.
4. Delete the backup as a separate, approved step.

For a long sparse copy look at the hidden temporary file with `os.lstat()`: report logical bytes copied against logical source bytes, and allocated bytes separately. Neither growing `du` output nor a vanished temporary name proves that the copy is complete: wait for the process to exit, then check the file and the application.

## Reporting

- Keep relocation subtotals apart from cache cleaning and from applications that are not recommended for moving.
- Label container and VM sizes as allocated or logical where the two differ.
- Say that models, games and VMs on the external drive are unavailable while it is disconnected.
- When the user asks only for a list, give paths or categories, measured sizes and methods, and create nothing.
