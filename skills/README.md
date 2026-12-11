# Skill Catalog

The **Forge Skills** Codex plugin bundles the skills below. In Forge home, create
`skills/<skill-name>/SKILL.md`, list it here and append `./<skill-name>` to the
`skills` array in `skills/.codex-plugin/plugin.json`. This array selects the
skills included in each public release.

| Skill                                               | Purpose                                                                                                                                        | Scope                                                                                                                             |
| --------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------- |
| [update-dependencies](update-dependencies/SKILL.md) | Update packages and installed skills using destination tooling and validation.                                                                 | Forge repositories and customer sites.                                                                                            |
| [release](release/SKILL.md)                         | Prepare versions, notes and tags from `.release/config.json`; complete configured GitHub publication with `--push`.                            | Repositories using SemVer releases; requires installed `i-have-adhd` and follows each project's version sources and notes format. |
| [factories-sync](factories-sync/SKILL.md)           | Check provider releases, then use parallel subagents and isolated worktrees to sync each site's template foundation before its registry items. | Existing Forge customer sites. Requires the [sync-template skill](sync-template/SKILL.md) and the template and registry repositories, and the specifications in Forge home. |
| [sync-template](sync-template/SKILL.md)             | Keep template config and one HTML report in `.sync-template/`, preserving intentional differences across updates.                              | Projects with a confirmed Git template; first adoption in existing apps is analysis-only.                                         |
| [clean-project](clean-project/SKILL.md)             | Trace template and registry usage, clean up verified leftovers, and ask about unresolved departures.                                          | One existing Forge site.                                                                                                          |
| [push-design](push-design/SKILL.md)                 | Sync implemented UI into editable Penpot boards, organize plugin pages, and verify rendered results and component links.                       | Any project with a Penpot destination in `.structures/design.json`; implementation-to-design only.                                |
| [customer-feedback](customer-feedback/SKILL.md)     | Interpret pasted customer feedback in English, clarify uncertainties, and draft a reply in the customer's language.                            | Customer replies for Forge projects; requires `humanizer` and `i-have-adhd`; drafting only.                                       |
| [setup-github-access](setup-github-access/SKILL.md) | Set up a dedicated customer GitHub App and prepare protected direct-access credentials.                                                     | Forge customer Support issue linkage; GitHub-only requests leave VPS and Dokploy setup to the user.                               |
| [website-brief-build](website-brief-build/SKILL.md) | Research a customer brief, build a new Forge site or rebuild an existing site. | Brief-only requests end with the sourced brief. Builds use the customer's checkout and the Forge foundation. |
| [marketing-reporting](marketing-reporting/SKILL.md) | Prepare client, internal and Google Ads reports from dated analytics and customer feedback. | Customer reporting engagements. Includes optional worksheets, examples and PDF export. |

`factories-sync` was formerly named `bulk-sync` in Harness.
Forge home maintains its source and publishes it with the other Forge skills.

Registry synchronization stays in its source repository:

- [Registry updates](https://github.com/the-factory-forge/forge-registry/blob/main/.agents/skills/sync-from-forge-registry/SKILL.md): selected registry source into a site.

See the [Forge Skills guide](https://github.com/the-factory-forge/forge-skills#readme) for installation and contribution rules. Maintainers can read `SKILLS.md` in Forge home for the version alongside their changes.
