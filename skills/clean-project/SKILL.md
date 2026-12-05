---
name: clean-project
description: Clean up an existing Forge site by tracing what it uses from forge-template and forge-registry. Use when a project needs unused Forge code removed or local departures reviewed for cleanup.
metadata:
  author: The Corner Factory SA <support@the-corner.swiss>
---

# Clean up a Forge project

Work in the requested site's checkout. Read its instructions, product decisions and
validation commands. Check the starting Git status so existing edits and untracked work
remain identifiable. Locate the provider checkouts from the workspace or Git remotes and
use them as read-only references.

## Establish what the site uses

- **Template.** Read the site's `.sync-template/config.json` and report, or their legacy
  location under `.agents/configs/.sync-template/`. Verify the project identity, direct
  parent, `lastReconciled` commit and recorded `deviations`. A copied parent record or
  `lastCompared` alone cannot establish adoption. If tracking is missing, use an
  identifiable import commit or retained snapshot. [Template tracking
  contract](https://github.com/the-factory-forge/forge-skills/blob/main/skills/sync-template/references/records.md)
- **Registry.** Identify installed items and companions from site adoption history, such
  as `docs/registry-sync.md`, and the files and wiring present today. `components.json`
  provides aliases and a registry URL. Map installed paths, including renames and
  installer rewrites, to each item's targets and dependencies in
  `registry/registry.json` at its evidenced revision. Trace which other installed items
  share those files. [Registry adoption
  guide](https://github.com/the-factory-forge/forge-registry/blob/main/.agents/skills/sync-from-forge-registry/SKILL.md)

Compare each feature against its adopted source. Group matching code, local changes,
replacements and deliberate omissions by behavior. Cite the path, caller, commit or
project decision that explains each material departure. If a revision is unknown or
adoption was partial, say which comparison is uncertain and continue with independently
supported findings. A difference present only in newer upstream code is an update
candidate outside this cleanup.

## Apply and verify cleanup

Act on reversible changes where you can explain both why the old code is redundant and
how the site still provides the intended behavior. Trace consumers of the old path,
including file-based routes, dynamic imports, public URLs, host configuration, scripts
and jobs. Installer records establish where a file was originally placed.

When a shared implementation provides the required behavior, rewrite site-owned callers
to import it directly. Delete the old file if no consumer requires its path, including
files that only re-export the shared implementation. If the exact path must stay, name
the consumer or public import contract that requires it in the cleanup report.

Preserve confirmed customer choices, active adapters, migration history and persisted
data. Defer any change whose ownership, callers or product impact remains uncertain.
Keep cleanup local to the site and retain its existing sync baselines.

Review the diff against the starting tree. Run the site's prescribed checks and exercise
the affected entry points. If cleanup breaks a check, fix it or undo your own affected
edit. Report pre-existing failures and any behavior you could not verify.

## Report, then ask

Summarize what the site uses from each provider and the departures that matter. List the
cleanup actually applied, with paths, reasons and check results. If nothing qualified,
say so.

Finish with one concrete question per unresolved decision. Name the item, explain the
plausible choices and their effect on the site, and leave it in place. Apply and verify
the user’s decision when they answer. If all decisions are resolved, finish with the
results.
