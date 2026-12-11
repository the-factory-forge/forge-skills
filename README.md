# The Forge Skills

Shared agent skills for **Forge** projects, maintained by **The Corner Factory SA**.
The team maintains the skills in Forge home and publishes them as an installable Codex plugin through [forge-skills](https://github.com/the-factory-forge/forge-skills).

Status: active. Audience: contributors and AI agents working on Corner projects.

## Scope

- Keep reusable skills and their required resources here.
- Keep project-specific context, configuration, and workflows in their project.
- Keep company requirements in
  [the-corner-factory-specs](https://github.com/the-corner-inc/the-corner-factory-specs),
  shared Forge contracts and ADRs in [Forge home specs](https://github.com/the-factory-forge/home/tree/main/specs),
  and Up4it requirements in [up4it-spec](https://github.com/the-corner-inc/up4it-spec).
  Plugin behavior, showroom rules and their ADRs belong to
  [forge-registry](https://github.com/the-factory-forge/forge-registry/blob/main/AGENTS.md#shared-forge-specifications);
  application, stack, website-creation and template release specs and change history
  belong to [Forge home specs](https://github.com/the-factory-forge/home/blob/main/specs/AGENTS.md).
  Template implementation and baseline ADRs remain in
  [forge-template](https://github.com/the-factory-forge/forge-template/blob/main/AGENTS.md#shared-forge-specifications).
  Keep standalone prospecting and SEO prompts in
  [Forge home's prompt catalog](https://github.com/the-factory-forge/home/blob/main/prompts/README.md).
  Keep a skill's optional worksheets and examples alongside its instructions.
- A product-specific skill can live here when several projects need it; its
  description must make that scope clear. Forge rules do not apply to every project.

## Layout

Each workflow lives at `skills/<skill-name>/SKILL.md` in both checkouts. The Codex marketplace catalog is at `.agents/plugins/marketplace.json`.

| File | Forge home (source) | forge-skills (public release) |
| --- | --- | --- |
| Installation guide | `SKILLS.md` | `README.md` |
| Maintenance instructions | `skills/AGENTS.md` | `AGENTS.md` |
| Plugin metadata and version | `skills/.codex-plugin/plugin.json` | `.codex-plugin/plugin.json` |
| Plugin logo | `skills/assets/forge-logo.png` | `assets/forge-logo.png` |
| Changelog and MIT license | `skills/CHANGELOG.md`, `skills/LICENSE` | `CHANGELOG.md`, `LICENSE` |

See the [skill catalog](skills/README.md). Each skill may include `scripts/`,
`references/`, or `assets/` when its workflow needs them.

This is a Markdown skill library: there is no application to run, package to
build, or application test suite. It needs no `package.json`, `src/`, or runtime
dependencies. Executable helpers, when added, must include a runnable check.

Run the release preflight checks with:

```sh
python3 -m unittest discover -s skills/release/scripts -p 'test_*.py'
```

The [release preflight](skills/release/references/preflight.md) collects local
release evidence without changing files, running project commands or contacting remotes.
The [release-skill CI workflow](.github/workflows/check-release.yml) runs these tests on changes to the skill or its workflow.

To evaluate the release skill locally with SkillEvaluator, run
`skillevaluator tier1 skills/release --no-llm --pii-waivers skillevaluator-pii-waivers.yml`.
The waivers cover three GitHub SSH addresses in the preflight test fixtures.

## Install in Codex

Add the public Forge marketplace and install the plugin:

```sh
codex plugin marketplace add the-factory-forge/forge-skills
codex plugin add forge-skills@forge
```

To install from a local copy, run these commands at the root of your Forge home checkout:

```sh
codex plugin marketplace add .
codex plugin add forge-skills@forge
```

Restart the Codex app, then look for **Forge** in the Plugins marketplace picker
and **Forge Skills** in its plugin list.

The plugin bundles the skills listed in the [catalog](skills/README.md). Each skill's description defines when it applies. Codex installs a cached copy, so source edits require a plugin
refresh or reinstall before testing them in a new chat.

The packaging follows the single-bundle approach in
[Matt Pocock's skills](https://github.com/mattpocock/skills), using the supported
[Codex plugin and marketplace formats](https://developers.openai.com/plugins/build/plugins).

## Install individual skills in a project

Install only the skills relevant to the destination project. With Node.js and
the [Skills CLI](https://github.com/vercel-labs/skills), run from that project's
root:

```sh
npx skills add the-factory-forge/forge-skills --list
npx skills add the-factory-forge/forge-skills
```

The second command lets you select skills and agents. For batch syncs, select
both `factories-sync` and `sync-template` for the same agent. Installation is scoped to
the current project by default; omit `--global`. Prefer a project's existing
Skills CLI script when it already has one, and retain its generated skill source
lockfile and discovery paths according to that project's conventions.

For a local installation, point the CLI directly at the skill package so discovery stays inside it:

```sh
npx skills add /path/to/home/skills --list
npx skills add /path/to/home/skills
```

Replace `/path/to/home` with your Forge home checkout. Without an installer, an agent
can read the chosen `skills/<skill-name>/SKILL.md` directly and follow its linked
resources. Cloning this library alone does not install skills into other projects.

Maintain shared instructions here and refresh consuming projects through their
existing skill tooling. Preserve local customizations when updating an installed
skill; project-specific instructions remain in the consuming repository.

## Migrating from Harness

`factories-sync` (formerly `bulk-sync`) now lives here. Update references and reinstall it from this source in
projects that use the batch workflow:

```sh
npx skills add the-factory-forge/forge-skills --skill factories-sync --skill sync-template
```

Use the local `/path/to/home/skills` path to test unpublished changes. Select the project's existing agent targets. Before replacing an
installed skill, preserve and compare local customizations. Let the installer
update its source lockfile, then verify the source, discovery paths, and linked
resources. Run only the command for each skill the project needs. Moving the
library does not automatically migrate existing installations.

`update-dependencies` is maintained here for Forge projects. It reads the
destination's tooling, compatibility rules and checks.
`release` replaces `release-version` and generalizes Up4it's `release-preparation`
workflow: version selection, release notes, a local commit and tag. Add `--push`
to push the release commit and tag and complete configured GitHub publication after verification.
Repository-owned `.release/config.json` selects version files, tagging, note storage
and publication through the agent or existing CI; `--local` keeps preparation local.
See the [configuration contract](skills/release/references/configuration.md).
Release notes start with the destination project's changelog. For missing, empty
or vague entries, the skill checks the exact release diff for user-visible changes.
Projects can keep their local tool procedure in `.release/process.md`. A
configured `process` can list instructions,
scripts and installed skills. Existing documented project processes take
precedence over the global `commit-and-tag-version` default. The legacy
`.agents/.release.json` path remains readable until each consumer migrates.

`sync-template` replaces the old repository-local `sync-template` and
`sync-forge-template` procedures. It reads the destination's `.sync-template/config.json`
and maintains one `.sync-template/report.html` with current differences and history.
Existing `.agents/configs/.sync-template/` records move together to the root on the next sync;
preserve their config and report history using the [migration guidance](skills/sync-template/references/records.md#migrate-legacy-tracking).
It initializes an empty project from its chosen source; the first run in an existing
app establishes tracking without updating application code. Later runs reconcile
safe changes while preserving confirmed departures. `factories-sync` retains its
provider-release checks and uses this procedure for each child before invoking
the registry-owned sync procedure with the template's integration guidance.

Use the shared [sync-template skill](skills/sync-template/SKILL.md) directly from
this checkout to test changes before publication and plugin refresh. Keep project-specific decisions
in the destination; do not recreate repository-local copies. Registry synchronization
remains in `forge-registry`. Up4it's existing dependency skill is outside this migration.

Forge child sites can select the [child-release policy](skills/release/references/child-sites.md)
through their release configuration's existing `guides`. Their major/minor follows
the verified reconciled foundation; patches, RCs and publication remain their own.
Child release notes use the child's own changelog and release interval. New-site setup
selects this policy; existing sites require an explicitly scoped migration.

## Add or change a skill

1. Check the catalog for an existing workflow to extend.
2. Create `skills/<skill-name>/SKILL.md`, with a lowercase hyphenated name under
   64 characters. The frontmatter name must match the folder:

   ```markdown
   ---
   name: skill-name
   description: Describe the task this skill handles and when to use it.
   ---

   # Skill title

   Write the workflow, its required inputs, and how to verify the result.
   ```

3. Keep the skill portable: use the destination's own instructions and tooling,
   discover repository paths, and link authoritative specifications instead of
   duplicating them. Do not include credentials or customer data.
4. Add the skill to the catalog. Append `./<skill-name>` to the `skills` array in
   Forge home's `skills/.codex-plugin/plugin.json`. Codex loads those directories
   locally, and the publisher exports only skills registered in that array.
5. Validate frontmatter, relative links and installer discovery. Exercise changed
   helpers with safe inputs. For a workflow change, check a representative
   request and report anything untested.
6. Bump `version` in the Forge home plugin manifest when publishing skill changes.
   The public release uses `./skills/` for discovery. Keep the plugin name and
   marketplace name stable for updates.

Copyright (c) 2026 The Corner Factory SA. The skill package is licensed under the [MIT License](https://github.com/the-factory-forge/forge-skills/blob/main/LICENSE).
Free to use, modify, and redistribute, including commercially, provided the
copyright and permission notices are retained. Provided "as is", without warranty;
see the license for the liability disclaimer.
