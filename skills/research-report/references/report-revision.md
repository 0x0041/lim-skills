# Revising a finished report when the inputs change

Load when the owner asks to look at an earlier research again: new models, tools, access or constraints have appeared.

## Procedure

1. Read the overview, the plan, the checklist and the digests. Write out the conclusions that depend on the new inputs and, separately, every "do not", "no way" and "not found".
2. Re-check the negatives even if the new inputs do not touch them. Compare each with its digest: "not verified" in a digest easily turns into "no" in the overview and the checklist, and a neighbouring digest may already name a solution.
3. Take new releases from the pages of the releases themselves (model card, repository, license file), not from the news. License first: a non-commercial or research-only one does not go into a product. Then whether it runs on the owner's hardware, then what it can do.
4. Assign a limitation to the layer that has it. A wrapper may not support what the model inside it can do, for example ready-made presets against the model's own parameters. Read the README of both.
5. Compare new statements about what "does not exist" or "is not allowed" with the old report: a revision easily contradicts facts that were already verified.
6. Write the result as a new numbered file `NN-Revision-<date>.md` in the same folder. At the top: where the files differ, this one is in force. Inside: what changes, what stays, where the earlier report was wrong, what is still unknown. The overview and the plan get a callout with a link. The checklist is edited in place: withdrawn items are struck through with the reason, the codes of the others do not shift. Update the line in `<vault>/README.md` and the journal.
7. Run the independent cross-check and a second pass over the corrected text, as for a new report. Give the owner conclusions after the first pass, not before it. Add the counts to `99-Verification`.

Edits to several files go through one script with anchors: a dry run, exactly one match per anchor, writing only with `--apply`.
