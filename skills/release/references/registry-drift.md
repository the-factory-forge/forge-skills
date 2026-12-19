# Registry impact and adoption

Run [registry_drift.py](../scripts/registry_drift.py) with Python 3.9+, Git and
authenticated GitHub CLI read access. Use Forge home's current private
`WEBSITES.md` and a Registry clone with fetched tags. Keep the output private.

```sh
python3 <release-skill>/scripts/registry_drift.py --registry <registry> --websites <home>/WEBSITES.md
```

- Release review adds `--previous <previous-release-sha> --target <candidate-sha>`.
  For a first release, review all candidates. The default target resolves
  GitHub's latest stable Registry release to a commit. An explicit target
  can also be unreleased, so identify it in the report.
- Fleet maintenance adds `--target <verified-sha>`. For a named batch repeat
  `--site <checkout-slug>` for each selected site. The scanner reads each
  remote default branch, including remote-only sites. Unpublished branches
  require separate verification against the owner's tested tree.
- Report `releaseImpact` and its overlap with `pending` per site. Impact includes
  changed or removed distribution files and their transitive consumers.
  Pending includes older changes, partial scopes, changed host files and
  unresolved dependencies. Check intentional customizations before syncing.
- Review `coverage` even when lists are empty. Conventional paths are hints.
  Custom aliases or removed components may be invisible without a record.
  Verify imports and exclusions before claiming applicability or completeness.
  A nonzero exit means incomplete access or invalid inputs. Successful execution
  can still report pending updates.

Use the [Registry adoption procedure](https://github.com/the-factory-forge/forge-registry/blob/main/.agents/skills/sync-from-forge-registry/SKILL.md#track-adoption-per-item)
to record reviewed source, scopes and host Git blobs in each site.
A matching item needs matching dependencies too. Neither a release nor a scan
updates a site or proves deployment.
