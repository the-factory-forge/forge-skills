# Changelog

## Unreleased

## 0.2.4

Registry releases identify affected websites. Fleet sync checks component adoption, partial updates and shared dependencies against GitHub.

Support setup verifies Issues write and Metadata read only. Image delivery uses signed links to private S3 attachments.

## 0.2.3

Forge workflows now reference the shared contracts in Forge home's `docs/`. New sites omit retired planning files even when built from an older template release. Website checks cover Support setup, and child release notes account for every sync since the preceding release.

## 0.2.2

Release syncs apply the inclusive language rule to every existing French and German translation, including site-owned copy. Fleet sync checks each website again after registry updates and reports coverage by locale.

## 0.2.1

Fleet sync now checks how each site runs migrations before recommending manual steps. Reports distinguish automatic upgrades, manual actions and unverified behavior.

## 0.2.0

- Use `marketing-reporting` to turn analytics, ad spend and customer feedback into client, internal and Google Ads reports. Export the Markdown reports as PDFs when needed.
- Use `website-brief-build` to prepare a sourced customer brief, build a new Forge site or rebuild an existing one. For rebuilds, it maps old URLs to their destinations and checks redirects.
- Fleet sync now excludes Forge home from its customer inventory. Template sync leaves MCP client setup to each project.

## 0.1.26

Template sync, fleet sync and child release guidance now use the shared contracts in Forge home.

## 0.1.25

Forge Skills now ships from the Forge home repository. The public marketplace, plugin name and individual skill URLs stay the same. Local installs from home load only the skills package. The release skill also asks maintainers to inspect the release diff when changelog notes lack detail.

## 0.1.23

`clean-project` now updates site-owned callers to import the shared implementation
directly and removes obsolete re-export files. If a consumer or public import contract
requires the old path, cleanup keeps the file and names that dependency in its report.
