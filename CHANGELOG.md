# Changelog

## 0.1.26

Template sync, fleet sync and child release guidance now use the shared contracts in Forge home’s `specs/` directory.

## 0.1.25

Forge Skills now ships from the Forge home repository. The public marketplace, plugin name and individual skill URLs stay the same. Local installs from home load only the skills package. The release skill also asks maintainers to inspect the release diff when changelog notes lack detail.

## 0.1.23

`clean-project` now updates site-owned callers to import the shared implementation
directly and removes obsolete re-export files. If a consumer or public import contract
requires the old path, cleanup keeps the file and names that dependency in its report.
