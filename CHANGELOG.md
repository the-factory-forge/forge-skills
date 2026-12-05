# Changelog

## 0.1.23

`clean-project` now updates site-owned callers to import the shared implementation
directly and removes obsolete re-export files. If a consumer or public import contract
requires the old path, cleanup keeps the file and names that dependency in its report.
