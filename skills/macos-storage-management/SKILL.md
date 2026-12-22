---
name: macos-storage-management
description: "Use when auditing or relocating macOS disk storage."
version: 0.3.0
author: Lim Stack contributors
license: MIT
platforms: [macos]
metadata:
  hermes:
    tags: [macos, storage, external-ssd, disk-audit, relocation]
    related_skills: [lm-studio-local-models]
---

# macOS storage management

Audit disk usage, prepare external volumes and relocate bulky data without taking an inventory for permission to change the system. Audit, formatting, relocation and deletion are separate stages, each authorized on its own.

## When to Use

- Review what takes up space on a Mac and what can live on an external drive.
- Prepare an external SSD for models, games, VM images, application data or archives.
- Plan or carry out a verified storage migration.

Not for routine file cleanup without an audit or a relocation.

## Procedure

1. **Freeze the scope.** Start read-only unless the current message asks for changes. Permission to format is not permission to copy, move or delete. If the user narrows the request midway, stop pending transfers and finish only what is still asked. A list of candidates is a menu, not an authorization: record what was accepted and what was excluded, and get a separate yes for uninstalling an application or deleting its data.

2. **Identify volumes and free space.**

   ```bash
   df -h
   diskutil list external physical
   mount
   diskutil info "VOLUME_NAME"
   ```

   Record the device identifier, mount point, filesystem, capacity, free space and whether the device is external. Never pick a target for erasing by volume name alone: confirm the external device, the expected size and the current identifier immediately before formatting.

3. **Measure broadly before drilling down,** staying on one filesystem:

   ```bash
   du -skx "$HOME"/* "$HOME"/.[!.]* 2>"$ERRORS_LOG" | sort -nr
   du -kx -d 1 "$HOME/Library" 2>>"$ERRORS_LOG" | sort -nr
   du -skx /Applications /Library /opt /private 2>>"$ERRORS_LOG" | sort -nr
   ```

   Without `-k`, `du` on macOS counts 512-byte blocks. It also returns a nonzero code when some entries were unreadable, although the sizes it printed are useful: keep the output, read the error log and state what was not covered.

   Reconcile the whole disk before giving a relocation total. Count without overlaps: the home directory after the proposed moves, `/Applications`, `/Library`, `/opt`, `/private`, the `System` folder of the Data volume, the System, Preboot, VM and Update volumes, Recovery, free space, and the remaining difference between `du` and `df` (APFS metadata, snapshots, changes during the measurement). Show `movable + remaining + free ≈ capacity`. A subtotal of candidates does not explain where the rest of the disk went.

4. **Drill into the actual consumers:** `Library/Application Support`, `Library/Containers`, `Library/Group Containers`, `Library/Caches`, `Downloads`, `Documents`, model folders, VM bundles, large application stores. Do not add a parent to its children; keep one subtotal per proposed action.

5. **Separate apparent size from allocated size.** Walk with Python `os.walk(..., followlinks=False)` and record both `st_size` and `st_blocks * 512`. Sparse VM and container images can have a small allocated size and a much larger logical one, and expand during an unsafe copy.

6. **Classify every candidate before proposing changes:** relocation by the application itself, data that tolerates a symlink, plain files and archives, caches to clean, data that stays internal. For application stores load `references/relocation-targets.md`.

7. **Choose the external filesystem for the workload.** APFS for macOS runtimes, model caches, Wine bottles and VM or container images: they need symlinks, metadata, sparse files and predictable locking. exFAT mainly for simple files shared with other systems. Converting exFAT to APFS means erasing: get a yes for exactly that step and ask separately about encryption.

8. **Format only when authorized.** Reconfirm the device identifier, then:

   ```bash
   diskutil eraseDisk APFS NEW_NAME GPT diskX
   ```

   If the command times out or its output is lost, look at `diskutil list external physical`, `diskutil info` and `df -h` before trying again: the erase may already be complete. Confirm that the mounted volume is APFS, writable and has the expected free space.

9. **Relocate only when a migration is authorized.** Use the application's own mechanism first. Otherwise: copy to a staging location; compare relative paths, file types, sizes and symlink targets; hash critical large files; stop the application; switch its configuration or symlink; test it. Delete the original only after the application works from the new place and the deletion itself is approved. Preserve sparse allocation and metadata.

   Stop every LaunchAgent or helper that can reopen the data, not only the obvious application. Look at `launchctl list`; if a stopped server comes back, `launchctl print pid/PID` shows its real label and environment. Another agent may start the same binary with a different `HOME` or data folder. Restore these services only after their paths work from the new place.

10. **Report observations apart from actions.** Say what was formatted, moved or deleted and what was only identified. Give sizes in GiB, the relocation method, subtotals without overlaps and what now depends on the external drive. Claim freed space only from a final `df -h`, not by subtracting planned copies.

## Pitfalls

- Do not move a cache only because it is large. Caches are usually candidates for cleaning, and cleaning needs its own approval.
- Do not symlink whole sandbox containers or live databases to an external disk: container permissions and a disconnected drive make this fragile.
- Do not move the configuration, memory, sessions, credentials or runtime of Hermes for a modest gain: a disconnected drive would disable the assistant.
- Do not copy container or VM images as ordinary files without checking sparse support: the logical size can exceed the allocated one by an order of magnitude.
- A symlink at the old path does not always move a VM. A VM manager may keep a bookmark that follows the renamed original, so the machine starts and runs from the internal copy. Open the external bundle in the application to register it, check with `lsof` which image is open, and only then remove the old registration, without deleting the VM data.
- Before calling an external SSD slow, check the negotiated link, not the shape of the connector: `ioreg -p IOUSB -l -w 0 | grep -E 'USB Product Name|UsbLinkSpeed'`. `480000000` means USB 2.0 even over USB-C; a charging cable can be the whole bottleneck. Benchmark only after competing copies have stopped.
- Apple's `openrsync` can fail with `openat: Permission denied` when it goes again over read-only Git object files. Move the partial copy aside, copy the affected folders with `/usr/bin/ditto` and verify the contents in full before switching.
- Do not judge the progress of a sparse copy by allocated bytes or by the final file name: the tool may write into a hidden temporary file. Compare logical `st_size` for progress, and check the allocation and the application at the end.
- A symlinked data folder stops working without a message when its volume is not mounted. An application that suddenly reports its models or libraries as missing may only have lost the drive: check the mount first. Questions about model files themselves belong to the `lm-studio-local-models` skill.
- Do not continue earlier migration steps after the user has asked for only an audit or a format: the newest scope replaces the earlier plan.

## Verification

- Audit only: every reported size comes from a command or file metadata, totals do not overlap, no change is claimed.
- Format only: `diskutil info` confirms the intended volume and filesystem; no internal data is reported as moved or deleted.
- Migration: integrity checks pass, every affected application starts and sees its data, the old paths have the intended configuration or links, the final free space is measured.
