import unittest
from unittest.mock import patch

from registry_drift import assess, inventory, remote


def entry(blob, dependencies=(), scope="full"):
    return {"revision": "a" * 40, "blob": blob, "scope": scope,
            "files": {"custom.tsx": "host"}, "dependencies": list(dependencies)}


class DriftTests(unittest.TestCase):
    def setUp(self):
        self.files = {"custom.tsx": "host"}
        self.catalog = {"toolbar": ("new", set(), set()),
                        "queue": ("q", {"toolbar"}, {"queue.tsx"}),
                        "directory": ("d", {"toolbar"}, set())}
        self.record = {"queue": entry("q", ["toolbar"]),
                       "directory": entry("d", ["toolbar"]), "toolbar": entry("new")}

    def test_shared_dependency_and_unrelated_release(self):
        old = dict(self.catalog, toolbar=("old", set(), set()))
        report = assess(self.files, self.record, self.catalog, old)
        self.assertEqual(report["releaseImpact"], ["directory", "queue", "toolbar"])
        self.assertEqual(report["pending"], {})
        self.record["toolbar"]["blob"] = "old"
        pending = assess(self.files, self.record, self.catalog)["pending"]
        self.assertEqual(pending["queue"], ["dependency"])
        self.assertEqual(pending["toolbar"], ["upstream changed"])

    def test_partial_and_changed_host_do_not_advance_the_plugin(self):
        self.record["queue"]["scope"] = "refresh"
        report = assess(self.files, self.record, self.catalog, self.catalog)
        self.assertEqual(report["releaseImpact"], [])
        self.assertEqual(report["pending"], {"queue": ["partial"]})
        self.assertEqual(report["scopes"], {"queue": "refresh"})
        for files in ({}, {"custom.tsx": "newer"}):
            self.assertFalse(assess(files, self.record, self.catalog)["verified"])

    def test_legacy_paths_and_removed_items(self):
        report = assess({"queue.tsx": "q"}, {}, self.catalog)
        self.assertEqual(report["pending"]["queue"], ["unverified"])
        self.assertIn("toolbar", report["pending"])
        removed = assess(self.files, self.record, {}, self.catalog)
        self.assertEqual(removed["pending"]["queue"], ["removed"])

    def test_missing_dependency_is_pending_and_cycles_terminate(self):
        self.catalog["toolbar"] = ("new", {"queue", "missing"}, set())
        report = assess(self.files, self.record, self.catalog)
        self.assertIn("dependencies changed", report["pending"]["toolbar"])
        self.assertFalse(report["verified"])

    def test_inventory_keeps_pending_sites(self):
        self.assertEqual(inventory("| `websites/a/` | [a](https://github.com/org/a) |\n"
                                   "| `websites/b/` | pending |"), {"a": "org/a", "b": None})

    def test_truncated_tree_is_never_clean(self):
        with patch("registry_drift.run", return_value='{"truncated":true}'):
            with self.assertRaises(ValueError):
                remote("org/site")
