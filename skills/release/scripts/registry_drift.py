"""Read-only Registry impact and adoption report. Python 3.9+, git and gh."""
import argparse
import base64
import json
from pathlib import Path
import re
import subprocess
import sys

RECORD = "docs/registry-adoption.json"


def run(*args):
    return subprocess.run(args, check=True, capture_output=True, text=True).stdout.strip()


def catalog(repo, revision):
    sha = run("git", "-C", repo, "rev-parse", "--verify", "--end-of-options", revision + "^{commit}")
    manifest = json.loads(run("git", "-C", repo, "show", sha + ":public/r/registry.json"))
    blobs = {}
    for line in run("git", "-C", repo, "ls-tree", sha + ":public/r").splitlines():
        meta, name = line.split("\t", 1)
        blobs[name] = meta.split()[2]
    items = {}
    for item in manifest["items"]:
        deps = {d[7:] for d in item.get("registryDependencies", []) if d.startswith("@forge/")}
        paths = set()
        for file in item.get("files", []):
            target = file.get("target", "")
            if target.startswith("@components/"):
                tail = target[len("@components/"):]
                paths.update(("src/components/" + tail, "src/intranet/components/forge/" + tail))
        name = item["name"]
        items[name] = (blobs[name + ".json"], deps, paths)
    return sha, items


def inventory(text):
    sites = {}
    for line in text.splitlines():
        path = re.match(r"\|\s*`websites/([^/`]+)/?`", line)
        if path:
            link = re.search(r"https://github.com/([\w.-]+/[\w.-]+)", line)
            sites[path[1]] = link[1] if link else None
    if not sites:
        raise ValueError("Empty website inventory")
    return sites


def remote(repo):
    def api(path):
        return json.loads(run("gh", "api", "repos/" + repo + "/" + path))

    # Pin the record to the tree we just inspected, even if the branch moves.
    tree = api("git/trees/HEAD?recursive=1")
    if tree["truncated"]:
        raise ValueError("Incomplete remote tree")
    files = {f["path"]: f["sha"] for f in tree["tree"] if f["type"] == "blob"}
    record = {}
    if RECORD in files:
        blob = api("git/blobs/" + files[RECORD])
        record = json.loads(base64.b64decode(blob["content"]))
    return tree["sha"], files, record


def assess(files, record, target, previous=None):
    """Compare distributed item bytes independently of customer path rewrites."""
    old = previous or {}
    if not isinstance(record, dict):
        raise ValueError("Invalid adoption record")
    candidates = set(record)
    for catalog_items in (old, target):
        candidates.update(name for name, (_, _, paths) in catalog_items.items() if paths.intersection(files))
    findings = {}
    graph = {}

    def inspect(name):
        if name in findings:
            return
        reasons = []
        findings[name] = reasons
        graph[name] = set()
        if name not in target:
            reasons.append("removed" if name in old else "unknown item")
            return
        blob, dependencies, _ = target[name]
        graph[name].update(dependencies)
        if name not in record:
            reasons.append("unverified")
        else:
            entry = record[name]
            if not isinstance(entry, dict) or not re.fullmatch("[0-9a-f]{40}", str(entry.get("revision"))):
                raise ValueError("Invalid revision")
            recorded = entry.get("dependencies")
            if not isinstance(recorded, list) or not all(isinstance(d, str) for d in recorded):
                raise ValueError("Invalid dependencies")
            if set(recorded) != dependencies:
                reasons.append("dependencies changed")
            if entry.get("scope") != "full":
                reasons.append("partial")
            if entry.get("blob") != blob:
                reasons.append("upstream changed")
            paths = entry.get("files")
            if not isinstance(paths, dict) or not paths or any(
                not digest or files.get(path) != digest for path, digest in paths.items()
            ):
                reasons.append("host changed or missing")
        for dep in dependencies:
            inspect(dep)

    for name in candidates:
        inspect(name)

    def dependents(seeds, include_old=False):
        # Fixed point handles shared children and cycles.
        group = set(seeds)
        while True:
            before = len(group)
            for name, deps in graph.items():
                if deps & group or (include_old and name in old and old[name][1] & group):
                    group.add(name)
            if len(group) == before:
                return group

    affected = dependents(name for name, reasons in findings.items() if reasons)
    delta = {name for name in old.keys() | target.keys()
             if old.get(name, (None,))[0] != target.get(name, (None,))[0]}
    changed = dependents(delta, include_old=True).intersection(findings)
    return {
        "releaseImpact": sorted(changed) if previous is not None else None,
        "pending": {name: findings[name] or ["dependency"] for name in sorted(affected)},
        "scopes": {name: entry.get("scope") for name, entry in record.items()
                   if isinstance(entry, dict) and entry.get("scope") != "full"},
        "verified": sorted(findings.keys() - affected),
        "coverage": "record plus path hints" if record else "unverified inventory",
    }


def published():
    api = "repos/the-factory-forge/forge-registry/"
    tag = json.loads(run("gh", "api", api + "releases/latest"))["tag_name"]
    if not re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", tag):
        raise ValueError("Unexpected stable Registry tag")
    return json.loads(run("gh", "api", api + "commits/" + tag))["sha"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", required=True)
    parser.add_argument("--target", help="Verified Registry revision (default: latest published release)")
    parser.add_argument("--previous")
    parser.add_argument("--websites", required=True, type=Path)
    parser.add_argument("--site", action="append", help="Checkout slug, repeat for a batch")
    args = parser.parse_args()
    sha, target = catalog(args.registry, args.target or published())
    base, old = catalog(args.registry, args.previous) if args.previous else (None, None)
    sites = inventory(args.websites.read_text())
    results = {}
    incomplete = False
    for name in args.site or sites:
        repo = sites.get(name)
        if not repo:
            results[name] = {"error": "Missing repository"}
            incomplete = True
            continue
        try:
            tree, files, record = remote(repo)
            results[name] = {"tree": tree, **assess(files, record, target, old)}
        except (OSError, subprocess.CalledProcessError, KeyError, TypeError, ValueError):
            results[name] = {"error": "Check GitHub access, tree completeness and adoption record"}
            incomplete = True
    print(json.dumps({"target": sha, "previous": base, "sites": results}, indent=2))
    return int(incomplete)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, subprocess.CalledProcessError, KeyError, TypeError, ValueError) as error:
        sys.exit(f"Cannot read inventory or Registry release ({type(error).__name__}). "
                 "Check paths, fetched tags and gh access.")
