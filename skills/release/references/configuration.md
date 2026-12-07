# Repository release configuration

Read `.release/config.json` at the repository root before any release mutation. Keep supporting
instructions and scripts beside it. Paths inside the configuration remain relative
to the repository root, not this directory. This is an agent-readable contract;
no new command runner or `commit-and-tag-version` configuration is implied.
Repository instructions still own validation, native counters and copywriting.

If `.agents/configs/.release/config.json` exists, move its directory to the
repository root and update references to any moved instructions and scripts.
If a root config already exists, reconcile the two before removing the old one.
The legacy `.agents/.release.json` remains readable when the root config is
absent. If both exist, resolve the duplicate before release mutations.

```json
{
  "schemaVersion": 1,
  "repository": "owner/repository",
  "versionFiles": ["package.json"],
  "tag": { "create": true, "prefix": "v" },
  "push": { "automatic": false, "remote": "origin", "branch": "main" },
  "notes": { "storage": "github" },
  "github": { "mode": "direct", "automatic": true, "latest": "stable" },
  "guides": ["AGENTS.md"],
  "process": [
    { "type": "instructions", "path": ".release/process.md" }
  ]
}
```

## Fields and defaults

New Forge child sites use the [child-release guide](child-sites.md#configure-a-new-child)
through `guides` to select foundation-aligned major/minor and independent patch/RC
versions. This uses the existing schema. Existing sites retain their policy until
an explicit migration; having template tracking alone does not select this policy.

Require `schemaVersion: 1`, a GitHub `owner/repository` identity and nonempty
`versionFiles` when the file exists. Reject malformed JSON, unsupported fields,
wrong types or conflicting metadata before changing versions, commits or tags.
Paths are repository-relative and must stay inside it, including resolved symlinks.
Expand only `{version}` and `{tag}` in note paths and script arguments. Other
fields are literal; never evaluate configuration values as shell text.

| Field | Meaning when present; default when omitted |
| --- | --- |
| `versionFiles` | Authoritative version sources. Read all of them and resolve disagreement. Additional bump files remain owned by the existing release tool/configuration. |
| `tag.create` | Create an annotated tag during preparation; defaults to `true`. If `false`, use `--skip.tag` with the release tool and do not create a tag manually. Publication needs an independently verified existing tag; never let GitHub create one implicitly. |
| `tag.prefix` | Prefix before the exact version; defaults to `v`. Must agree with existing tool configuration. |
| `push.automatic` | A release invocation also requests pushing after local checks; defaults to `false`. `--push` overrides this to true; `--local` or an explicit preparation-only request overrides it to false. |
| `push.remote`, `push.branch` | Exact push destination. Omission uses the documented upstream; resolve ambiguity before writing. Verify the remote matches `repository`. |
| `notes.storage` | `github` keeps notes out of tracked source; `repository` retains files consumed by the project. Omission preserves the existing convention. |
| `notes.path` | Required for `repository`, e.g. `docs/releases/{tag}.md` or `app/public/releases/{tag}.md`. Omit for `github`. |
| `notes.index` | Optional existing index to maintain for repository notes. Preserve its schema; do not create one for GitHub-only notes. |
| `github.mode` | `direct` creates/publishes through an available release tool; `workflow` observes the existing repository automation; `disabled` performs no hosted-release action. Defaults to `disabled`. |
| `github.automatic` | Complete the configured GitHub publication after an authorized push, without another confirmation; defaults to `false`. An explicit publication request also authorizes this phase. This never independently authorizes a push. |
| `github.workflow` | Required for `workflow`: the existing workflow path to inspect and monitor for the exact tag/SHA. Do not create a competing release workflow. |
| `github.latest` | `stable` allows a new stable release to become latest; `never` leaves latest unchanged. Defaults to `stable`. Every SemVer prerelease is always prerelease and never latest. Historical backfills must preserve the current stable latest release. |
| `process` | Optional nonempty ordered list of project preparation instructions, scripts and skills; replaces the default local process. See below. Omission discovers an existing project procedure before choosing the default. |
| `guides` | Optional local paths or HTTPS links with required project release/check/copy guidance. Read them; they do not authorize extra publication destinations. |

`github.automatic: false` cannot suppress workflows triggered by a push. Inspect
actual triggers and disclose their effects before pushing. Do not claim this
configuration is enforced by CI or by the release CLI.

## Project process

`process` declares the complete custom local preparation sequence. `guides`
remain supporting reference material; listing one does not itself select a custom
process. Read instruction files and skills, and inspect scripts and their hooks,
before any release mutation; execute preparation steps in listed order after the
exact target and notes have been prepared. Instructions may define prerequisites,
version tooling and checks that must run earlier. Required candidate checks must
pass before a commit/tag, even if a listed command would create them automatically.

Each entry has one of these exact shapes (the paths/names below are examples,
not bundled resources):

```json
[
  { "type": "instructions", "path": ".release/process.md" },
  { "type": "script", "command": ["node", ".release/prepare.mjs", "{version}"] },
  { "type": "skill", "name": "project-release-checks" }
]
```

- `instructions`: read and follow the repository-owned Markdown file.
- `script`: a nonempty string array containing the executable and its arguments,
  run from the repository root. Substitute the resolved version/tag in individual
  arguments, preserving argument boundaries. Inspect the actual entrypoint and
  hooks; do not use shell evaluation or install dependencies implicitly.
- `skill`: resolve the exact installed skill name (qualified when needed), read
  its `SKILL.md`, and apply it within this release's authorized scope. Missing or
  ambiguous skills stop preparation; do not silently substitute or install one.

Reject empty lists, unknown types/fields, missing resources, wrong value types,
escaping paths and unresolved placeholders before mutation. A custom process
must respect note storage, `tag.create`, the exact target, unrelated staging,
local-only limits and retry rules. An unsafe or failing custom command stops the
attempt; it never triggers the default as a recovery action. Resume only missing
steps without rerunning completed bumps or native-counter increments. Publication
stays in the shared skill's separately authorized push/GitHub phases.

## Authorization and inherited configuration

The user's release request and matching repository configuration together define
the requested actions. Editing or merely discovering this file runs nothing.
Explicit user limits take precedence. Without configuration, preserve the skill's
legacy behavior: local commit/tag; `--push` pushes refs and observes existing CI,
but direct GitHub creation requires an explicit publication request.

Before preparation, compare `repository` with the actual destination remote,
normalizing HTTPS/SSH spelling and an optional `.git` suffix. A copied template
configuration must never publish into its parent's repository. On mismatch,
stop release mutations and resolve the destination with the user; do not silently
rewrite it or treat a parent remote as the destination. New customer setup removes
or replaces this source-only configuration. Template sync preserves the child's
own release policy and does not restore the parent's release history or identity.

## Notes that stay outside the repository

For `notes.storage: github`, keep the preparation copy in Git's private metadata:
resolve `git rev-parse --git-common-dir`, then use `release-notes/<tag>.md` there.
Keep the file through retries and report its absolute path for a local handoff.
Never stage it, recreate `docs/releases`, add a root changelog, or create a remote
draft during a local-only request. Apply the shared
[release-note evidence rules](../SKILL.md#prepare-the-notes). With `commit-and-tag-version`, enable changelog
output in the dry run and use `--skip.changelog` on the actual run. Inspect hooks
for other note generation. An optional existing application changelog is not removed
without a migration request.

After committing, include the verified full source SHA in the prepared body.
Use absolute source links pinned to that commit; a local file's relative links
will not resolve correctly in a GitHub Release. Publication reads this exact body.
The published GitHub Release is the canonical note record; corrections there must
be explicit and retain source identity. GitHub notes remain editable even when
tags/assets are immutable. Do not promise an immutable note snapshot.

When migrating existing notes, map every file to its verified remote tag/SHA,
retain its validation limitations, and preserve existing releases. Inspect after
an ambiguous failure before retrying. Delete a tracked note only after reading
back its complete published replacement. Update live links; historical evidence
may link to the old file at a pinned commit. Do not rewrite tags or Git history.
