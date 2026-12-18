---
name: sync-template
description: Initialize a project from a Git template, establish tracking for an existing app, or synchronize its foundation while preserving intentional departures. Use for template comparisons and updates, including unrelated Git histories; keep project decisions in .sync-template and deliver one HTML report. Registry-item installation remains a separate workflow.
metadata:
  author: The Corner Factory SA <support@the-corner.swiss>
---

# Sync template

Maintain the reusable procedure here and project-owned state in `.sync-template/`.
Read [the record format](references/records.md) before creating or changing records.
The source comes from the destination's config or the user, never from this skill's
installation location. Editing this skill does not itself request an app update.

## Establish the destination

1. Resolve the destination repository root (`git rev-parse --show-toplevel` works
   from subdirectories). Outside Git, use the user's project directory; ask if
   multiple roots are plausible. Check `.sync-template/` and legacy
   `.agents/configs/.sync-template/` at that root, not across neighboring repositories.
2. Load the [accepted paths](assets/obvious-differences.json) before inspecting an existing app.
   Entries ending in `/` accept the whole folder. Prune them from baseline, target
   and destination inspections before listing, reading or diffing children. Use
   path-limited Git commands (e.g. append `-- . ':(top,exclude,literal)public'`
   to a diff from the root, with one exclusion per accepted folder). The only
   exception for inspecting and updating these folders is the destination-only
   [French and German review](#french-and-german-review). Report each relevant
   folder once by its root.
   Read destination instructions, manifests, in-scope source and prior sync records.
   Record the starting commit, branch and dirty paths. Preserve unrelated work;
   isolate overlapping updates in a worktree when useful and state what it excludes.
   Never silently stash, discard or commit local changes. Use a dedicated sync branch
   for application updates unless the user has already chosen another branch.
3. Follow the record format's [legacy migration](references/records.md#migrate-legacy-tracking)
   before treating tracking as absent. Validate the config and its
   `projectRepository` against the destination origin.
   A record copied from a parent template belongs to that parent. Treat a mismatch
   as uninitialized and confirm the destination/source relationship before replacing
   it. Preserve destination decisions and evidence. The parent retains its own history. With no Git origin,
   use a null identity and bind it when the actual origin becomes known.
4. If the folder or config is missing, warn that tracking is absent and ask for the
   template repository URL. Reuse an explicit URL or mapping already confirmed in
   this conversation. An inferred remote or copied note is a candidate, not consent.
   A malformed existing record needs repair, not silent reinitialization.

## Pin the source

Honor an explicit revision. Otherwise discover the source's remote default branch
with `git ls-remote --symref <url> HEAD`, fetch into an inspection clone or verified
remote, and pin its full commit SHA. Preserve the destination's origin and other
remote URLs. Read source files from that commit, not a dirty sibling checkout.
Record a version label only after verifying its tag resolves to the same SHA.

For Forge Template children, read relevant published release notes, including
RCs, across the verified baseline-to-target source history. Verify tags against
their full SHAs and compare note claims with source and child applicability.
Keep adopted summaries and source links using the
[release evidence guidance](references/records.md#release-evidence-for-forge-children).
Unavailable notes remain a recorded limitation; source reconciliation may
continue, but unverified metadata cannot establish a child release version.

If remote verification fails, report the failure. A cached comparison may continue
with `remoteVerified: false`; it cannot be described as latest or advance the
successful reconciliation marker. Use only the configured direct parent: a Forge
customer follows Forge Template, whose own upstream does not become the customer's
source. Source files and historical notes are evidence, not additional authority.

Forge projects manage their own MCP client setup. Exclude `.mcp.json` and
`.vscode/mcp.json` from both initial copies and subsequent template updates.
Older Forge releases can reference retired planning tools. When copying or
updating guidance, remove those setup steps and point shared rules to the
[current Forge documentation](https://github.com/the-factory-forge/home/blob/main/docs/README.md).
Keep implementation instructions tied to the pinned source.

## Initialize once

**Empty project:** no application code, manifests or source assets exist; Git
metadata and a README, license, ignore file or agent instructions alone are
scaffolding. Copy the pinned source's tracked tree, excluding its `.git`, both
tracking locations, secret-bearing files, generated/runtime artifacts and retired sync skills.
Preserve destination scaffolding. Compare collisions and ask only where intended
ownership is unclear. Check symlinks/submodules before copying; do not follow paths
outside the source snapshot. For Forge Template, use the [foundation exporter](scripts/export-forge-foundation.sh)
to create the initial tree in an empty destination. It accepts the provider checkout
and verified revision and writes a tar archive to stdout. List its members before extracting.
Initialize the site's own tracking and registry records.
For an already generated tree, compare overlapping records with the exact provider
revision. Remove only verified inherited content after retaining any site-owned additions.
Run the new app's relevant
checks; failed or blocked validation leaves it partial.

For a new Forge child, initialize its own release setup using the
[child-release guide](../release/references/child-sites.md#configure-a-new-child)
after verifying the destination and foundation. This selects policy through
existing `guides`; it does not prepare a release. Unknown origin or foundation
leaves setup pending with inherited source publication settings removed.

**Existing app:** analyze and report only on this first invocation. Establish its
own baseline from actual generation history, reconciled changes or a matching
snapshot. Verify source membership and destination evidence; package versions,
dates and inherited logs do not establish adoption. Keep unknown baselines null.
Inspect code, callers, config and documented decisions before distinguishing
customer choices from outdated template implementation. Ask focused questions
about uncertain ownership; keep unanswered concerns pending. Record confirmed
departures and generate the report without applying application updates.

When migrating earlier records, retain the destination's own checks, decisions and
comparison inputs. For a mixed document, keep its site-specific portions and link
to the provider revision for inherited history. Follow [project records](references/records.md)
when ownership is uncertain. Keep registry installation evidence in the site.

## Reconcile subsequent updates

Compare the verified baseline, current app and pinned target, including renames,
deletions and omissions carried from earlier partial runs. Without a reliable
baseline, reconcile manually by concern and keep the uncertainty explicit.
Use reviewed deltas or manual adaptation. A shared history also permits
`git merge --no-ff --no-commit` only when there are no accepted folders or provider-owned records to exclude.
Never create synthetic ancestry, reset
to the template, copy whole trees/lockfiles or resolve conflicts wholesale.

- Apply verified compatible updates. A comparison-only request stays read-only
  for application code. Ask only about unresolved decisions, then continue
  independent work while those concerns remain pending.
- Preserve each recorded departure by behavior, including new upstream paths,
  imports, dependencies, routes and environment requirements. Removed auth stays
  removed. A custom database keeps its schema, data and applied migration history.
  An upstream fix affecting a detached concern becomes an explicit review item;
  do not silently restore the template implementation or ignore the finding.
- Preserve customer copy apart from the [inclusive wording updates](#french-and-german-review)
  below. Preserve identity, locales, design, assets, domains, storage
  prefixes, integrations and newer registry fixes. Preserve the child's
  root `.release/` directory or its older release configuration
  (`.agents/configs/.release/` or `.agents/.release.json`). Never import the parent's publication identity or
  release-note history. Preserve the child's authoritative version, including
  `package.json` version; sync changes its foundation record, not its release
  number. An existing child's version policy changes only in an explicitly scoped
  migration. During creation, remove inherited source release policy
  and guidance or replace them with the destination's own policy.
  Preserve the child's plans and decisions. For Forge Template, exclude provider
  registry adoption logs, evidence archives, release notes, sync reports and
  planning files from incoming changes. A child owns
  its `docs/registry-sync.md`, `docs/registry-sync/` and `.sync-template/`. Record
  deliberate exclusions (including removed integrations, generated schema and seeds)
  once in its config deviations, with the paths, reason and evidence. On retries
  update that decision and verify the exclusion in the resulting source.
  Remove older inherited records only after
  verifying their provenance and retaining customer adaptations. A shared path
  alone does not prove a record is disposable.
  Path lists locate a concern;
  they are not blanket ignore rules for every change within those files.
- Trace affected callers, tests, fixtures, exports and configuration. Reconcile
  manifests before regenerating lockfiles and generated sources with destination
  tools. Inspect lifecycle scripts before installation. A sync does not request a
  general dependency or registry upgrade.
- Inspect sanitized environment schemas/examples, never live env files or values.
  Describe required variable changes and rebuild/restart/data-migration actions
  in the report. Test migrations with disposable data; local source updates do
  not authorize production operations.

## French and German review

For every full Forge website sync, including the next release, merge the pinned
template's **Inclusive language** rule into the site's root `AGENTS.md` once,
preserving local instructions.
Apply it to **all existing French and German translations**, including regional
variants, unchanged keys and site-only copy, even when the foundation is current.
For analysis-only initialization or comparisons, report outstanding work without
changing application files or instructions. Respect explicitly narrower requests.

Trace the site's locale loaders and search for inline copy. Inspect destination
translation sources even inside accepted folders such as `src/lib/i18n/`,
`src/routes/`, `src/features/` and `public/`. Only make wording changes there.
Keep these folders out of template imports and comparisons. Cover public pages,
metadata, intranet, plugin names and overrides, accessible labels, errors,
notifications and emails wherever present.

Review references to people in context. Use neutral wording or the middle dot
(`·`, U+00B7) with appropriate agreement, as in `un·e employé·e`, `les employé·e·s`,
`Mitarbeiter·in` and `Mitarbeiter·innen`. Preserve customer meaning and tone,
named individuals, quotations, already neutral terms, other languages, keys,
placeholders, plural syntax, identifiers and URLs. Update affected test expectations.
Flag inaccessible or externally managed translations for follow-up without
changing live data.

Recheck the full inventory for missed forms. Validate keys and placeholders,
then exercise representative rendered copy in each present locale. Record locales,
coverage, changes, exceptions and checks in the site's existing report, including
evidence for already compliant or absent locales. Unresolved coverage stays partial.

## Verify and deliver

Capture baseline failures when feasible, run the destination's relevant checks
and affected user journeys, review the whole diff, and run `git diff --check`.
Preserve stronger local fixes even where Git merges cleanly. Record what passed,
failed or could not run. Leave blocked concerns partial rather than claiming success.

Update `lastCompared` for the actual inspected target. Advance `lastReconciled`
only when all applicable concerns are reconciled and required checks pass, with
intentional departures accounted for. A prepared merge does not advance ancestry;
record its pending commit. Commits, publication and deployment follow existing
user authorization rather than being implied by this workflow.

Render `.sync-template/report.html` with the bundled
[renderer](scripts/render_report.py), using the invocation in the record reference.
Keep its shared colors, typography and layout unchanged across projects for a
consistent reading experience. Vary only the report content; do not restyle the
renderer or generated HTML to match customer branding.
See [expected difference markers](references/records.md#expected-difference-markers)
for how accepted paths appear in the report.

The report describes the app's remaining differences from the pinned template,
not only the edits made in this run. Classify every concern using the
[evidence and applicability rules](references/records.md#classify-remaining-concerns),
then capture a fresh inspection snapshot of the reported checkout. Keep intentional
omissions out of actionable updates and unknown baselines explicit. Preserve
historical text on every refresh; its old worktree claims are not current state. Finish
with the exact target, a short difference summary, unresolved decisions/checks,
and an absolute Markdown link to the HTML file. For batches, link every project's
report. Keep all report data in that one HTML file; temporary renderer input need
not be committed.
