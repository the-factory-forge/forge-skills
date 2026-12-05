#!/usr/bin/env python3
"""Render reviewed template-sync data as one portable HTML report. Python 3.9+."""

import argparse
from datetime import date
import hashlib
import html
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import subprocess
import tempfile
from urllib.parse import urlsplit


TRACKING_DIR = Path(".sync-template")
LEGACY_TRACKING_DIR = Path(".agents/configs") / TRACKING_DIR
OBVIOUS_DIFFERENCES = Path(__file__).resolve().parent.parent / "assets/obvious-differences.json"
CLASSIFICATIONS = {
    "confirmed-defect": "Confirmed defect",
    "applicable-update": "Applicable missing update",
    "intentional-departure": "Intentional departure",
    "unverified-history": "Unverified history or applicability",
}


class ReportData(HTMLParser):
    def __init__(self):
        super().__init__()
        self.collect = False
        self.parts = []
        self.count = 0

    def handle_starttag(self, tag, attrs):
        if tag == "script" and dict(attrs).get("id") == "sync-template-data":
            self.collect = True
            self.count += 1

    def handle_endtag(self, tag):
        if tag == "script":
            self.collect = False

    def handle_data(self, data):
        if self.collect:
            self.parts.append(data)


def read_report(path):
    parser = ReportData()
    document = path.read_text(encoding="utf-8")
    parser.feed(document)
    if parser.count != 1:
        raise ValueError("Existing report has missing or ambiguous preserved data; repair it before writing")
    data = json.loads("".join(parser.parts))
    if "projectRepository" not in data:
        # Older reports put the repository only in the visible metadata.
        project = re.search(r"<dt>Project</dt><dd>([^<]*)</dd>", document)
        if project and project[1] != "Origin not configured":
            data["projectRepository"] = html.unescape(project[1])
    for name, entry in data["history"].items():
        if hashlib.sha256(entry["text"].encode()).hexdigest() != entry["sha256"]:
            raise ValueError("History checksum mismatch: " + name)
    return data


def repository_identity(value):
    if value.startswith("git@") and ":" in value:
        host, path = value[4:].split(":", 1)
    else:
        parsed = urlsplit(value)
        if parsed.scheme not in ("https", "http", "ssh") or not parsed.hostname:
            raise ValueError("Use a canonical HTTPS or SSH repository URL")
        if parsed.password or parsed.query or parsed.fragment or (parsed.username and parsed.scheme != "ssh"):
            raise ValueError("Repository URLs must not contain credentials, queries or fragments")
        host, path = parsed.hostname, parsed.path
        if ":" in host:
            host = "[" + host + "]"
        if parsed.port and parsed.port != {"https": 443, "http": 80, "ssh": 22}[parsed.scheme]:
            host += ":" + str(parsed.port)
    return host.lower() + "/" + path.strip("/").removesuffix(".git")


def verify_history_owner(owner, current):
    if owner and (not current or repository_identity(owner) != repository_identity(current)):
        raise ValueError("History belongs to a different repository; separate site-owned records before rendering")


def project_root(start):
    start = start.resolve()
    if not start.is_dir():
        raise ValueError("Project must be an existing directory")
    repository = subprocess.run(["git", "-C", str(start), "rev-parse", "--show-toplevel"],
                                capture_output=True, text=True, check=False)
    candidates = (Path(repository.stdout.strip()).resolve(),) if repository.returncode == 0 else (start, *start.parents)
    for path in candidates:
        # Outside Git, the old folder under .agents/configs belongs to the enclosing project.
        if repository.returncode != 0 and path.parts[-2:] == LEGACY_TRACKING_DIR.parent.parts:
            continue
        legacy = path / LEGACY_TRACKING_DIR
        if (path / TRACKING_DIR / "config.json").is_file():
            return path
        if legacy.exists() or legacy.is_symlink():
            return path
        if (path / ".git").exists():
            break
    raise ValueError("Template tracking is missing; confirm the template URL and initialize first")


def load_config(root):
    legacy = root / LEGACY_TRACKING_DIR
    if legacy.exists() or legacy.is_symlink():
        raise ValueError(f"Legacy {LEGACY_TRACKING_DIR} exists; migrate its config and report to {TRACKING_DIR} first. "
                         "If both directories exist, reconcile them without losing decisions or history before rendering")
    tracking = root / TRACKING_DIR
    if any(path.is_symlink() for path in (tracking, tracking / "config.json", tracking / "report.html")):
        raise ValueError("Tracking paths must be regular project-owned files, not symlinks")
    config = json.loads((tracking / "config.json").read_text(encoding="utf-8"))
    if config["schemaVersion"] != 1:
        raise ValueError("Unsupported tracking schema version")
    repository_identity(config["template"]["url"])
    expected = config["projectRepository"]
    if expected is not None:
        expected = repository_identity(expected)
    origin = subprocess.run(["git", "-C", str(root), "config", "--get", "remote.origin.url"],
                            capture_output=True, text=True, check=False)
    if origin.returncode == 0:
        actual = repository_identity(origin.stdout.strip())
        if expected != actual:
            raise ValueError("Config belongs to a different or unbound repository; confirm the mapping before writing")
    for field in ("lastCompared", "lastReconciled"):
        revision = config[field]
        if revision is not None:
            if not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", revision["commit"]):
                raise ValueError("Revision must be a full Git SHA: " + field)
            for key in ("version", "date", "evidence"):
                if key not in revision:
                    raise ValueError("Missing revision field: " + key)
    if config["lastCompared"] is not None and type(config["lastCompared"].get("remoteVerified")) is not bool:
        raise ValueError("lastCompared requires a boolean remoteVerified")
    return config


def esc(value):
    return html.escape(str(value), quote=True)


def check_list(values):
    if not isinstance(values, list) or not all(isinstance(value, str) for value in values):
        raise ValueError("Report lists must contain text")


def group_folder_paths(values, folders):
    check_list(values)

    def accepted_folder(path):
        return next((f for f in folders if path == f[:-1] or path.startswith(f)), None)

    rows = []
    seen = set()
    for value in values:
        path = value.split(": ", 1)[-1]
        source, arrow, target = path.partition(" -> ")
        source_folder = accepted_folder(source)
        target_folder = accepted_folder(target) if arrow else None
        if not (source_folder or target_folder):
            rows.append(value)
            continue
        # Older reports can describe both sides of a move in one entry.
        paths = [(source_folder, f"removed: {source}")]
        if arrow:
            paths.append((target_folder, f"added: {target}"))
        for folder, outside in paths:
            if folder is None:
                rows.append(outside)
            elif folder not in seen:
                rows.append(folder)
                seen.add(folder)
    return rows


def items(values, obvious_paths=None):
    check_list(values)
    if not values:
        return ""
    rows = []
    for value in values:
        marker = ""
        if obvious_paths is not None:
            obvious = value.split(": ", 1)[-1] in obvious_paths
            label = "Expected difference" if obvious else "Review difference"
            shape = '<path d="m5 12 4 4 10-10"/>' if obvious else (
                '<path d="m12 3 10 18H2Z M12 9v5 M12 17v.5"/>')
            marker = (f'<svg class="file-marker {"obvious" if obvious else "warning"}" '
                      f'viewBox="0 0 24 24" role="img" aria-label="{label}">'
                      f'<title>{label}</title>{shape}</svg> ')
        rows.append("<li>" + marker + esc(value) + "</li>")
    attributes = ' class="affected-files" role="list"' if obvious_paths is not None else ""
    return f'<ul{attributes}>{"".join(rows)}</ul>'


def revision_label(revision):
    if revision is None:
        return "Unknown — no verified revision recorded"
    label = revision["version"] or "No verified release tag"
    return f'{label} · {revision["commit"]} · {revision["date"]}'


def inspection_metadata(report):
    inspection = report.get("inspection")
    if inspection is None:
        if any("classification" in concern for concern in report["differences"]):
            raise ValueError("Classified concerns require an inspection snapshot")
        return "<dt>Inspection</dt><dd>Not recorded; comparison and worktree claims need fresh verification.</dd>"
    if not isinstance(inspection, dict) or not isinstance(inspection.get("date"), str):
        raise ValueError("Inspection requires an ISO date")
    date.fromisoformat(inspection["date"])
    commit = inspection["commit"]
    if commit is not None and (not isinstance(commit, str) or not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", commit)):
        raise ValueError("Inspection commit must be a full Git SHA or null")
    if inspection["workingTree"] not in ("clean", "modified", "unverified"):
        raise ValueError("Unknown inspection working-tree state")
    if inspection["workingTree"] == "clean" and inspection["dirtyPaths"]:
        raise ValueError("A clean inspection cannot list dirty paths")
    return (f'<dt>Inspection snapshot</dt><dd>{esc(inspection["date"])} · '
            f'{esc(commit or "Destination commit unverified")} · {esc(inspection["workingTree"])}</dd>'
            f'<dt>Local work at inspection</dt><dd>{items(inspection["dirtyPaths"]) or "None recorded."}</dd>')


def concern_classification(concern):
    classification = concern.get("classification")
    if "classification" not in concern:
        return "Unclassified comparison", ""
    if not isinstance(classification, str) or classification not in CLASSIFICATIONS:
        raise ValueError("Unknown concern classification: " + str(classification))
    evidence = concern.get("evidence")
    if not isinstance(evidence, str) or not evidence.strip():
        raise ValueError("Classified concerns require evidence: " + concern["area"])
    return CLASSIFICATIONS[classification], f'<p><strong>Evidence:</strong> {esc(evidence)}</p>'


def pending_work(report):
    groups = []
    for classification in ("confirmed-defect", "applicable-update", "unverified-history", None):
        concerns = [f'{c["area"]}: {c["decision"]}' for c in report["differences"]
                    if c.get("classification") == classification]
        if classification is None:
            legacy = report.get("pending", [])
            check_list(legacy)
            concerns += legacy
        if concerns:
            title = CLASSIFICATIONS.get(classification, "Unclassified follow-up — verify before acting")
            groups.append(f'<h3>{title}</h3>{items(concerns)}')
    return "".join(groups)


def disclosure(heading, content):
    if content:
        return f'<details><summary>{heading}</summary>{content}</details>'
    return f'<div class="empty">{heading}<span class="sr-only">None recorded.</span></div>'


def render(root, report, history_paths=()):
    config = load_config(root)
    obvious_paths = json.loads(OBVIOUS_DIFFERENCES.read_text(encoding="utf-8"))
    if not isinstance(obvious_paths, list) or not all(isinstance(path, str) and path.strip() for path in obvious_paths):
        raise ValueError("Obvious differences must be a JSON list of nonempty project-relative paths")
    if report["status"] not in ("analyzed", "partial", "reconciled"):
        raise ValueError("Unknown report status")
    folders = sorted((p for p in obvious_paths if p.endswith("/")), key=len)
    report = dict(report)
    report["differences"] = [dict(c, files=group_folder_paths(c["files"], folders)) for c in report["differences"]]
    if isinstance(report.get("inspection"), dict):
        snapshot = report["inspection"]
        report["inspection"] = dict(snapshot, dirtyPaths=group_folder_paths(snapshot["dirtyPaths"], folders))
    inspection = inspection_metadata(report)
    output = root / TRACKING_DIR / "report.html"
    previous = read_report(output) if output.exists() else {}
    owner = previous.get("projectRepository")
    current = config["projectRepository"]
    verify_history_owner(owner, current)
    history = previous.get("history", {})
    for relative in history_paths:
        source = (root / relative).resolve()
        source.relative_to(root)
        if source.suffix not in (".md", ".json", ".jsonc") or source.name.startswith(".env"):
            raise ValueError("History imports must be reviewed Markdown, JSON or JSONC records")
        with source.open(encoding="utf-8", newline="") as stream:
            entry = {"text": stream.read()}
        if source.suffix == ".json":
            try:
                record = json.loads(entry["text"])
            except json.JSONDecodeError:
                record = None  # Reviewed legacy text can be preserved verbatim.
            owner = record.get("projectRepository") if isinstance(record, dict) else None
            verify_history_owner(owner, current)
        entry["sha256"] = hashlib.sha256(entry["text"].encode()).hexdigest()
        if relative in history and history[relative] != entry:
            raise ValueError("History already exists with different contents: " + relative)
        history[relative] = entry

    sections = []
    for concern in report["differences"]:
        label, evidence = concern_classification(concern)
        files = concern["files"]
        affected_files = disclosure(f'Affected files ({len(files)})', items(files, obvious_paths))
        sections.append(f'<details><summary><h3>{esc(concern["area"])} <span class="status">{esc(label)}</span></h3></summary>'
                        f'<p><strong>{esc(concern["decision"])}</strong></p><p>{esc(concern["detail"])}</p>{evidence}'
                        f'{affected_files}</details>')
    deviations = "".join(f'<tr><th scope="row">{esc(d["area"])}</th><td>{esc(d["decision"])}<p>{esc(d["reason"])}</p></td>'
                         f'<td>{items(group_folder_paths(d["paths"], folders)) or "None recorded."}</td><td>{esc(d["evidence"])}</td></tr>' for d in config["deviations"])
    history_html = "".join(f'<details><summary>{esc(name)}</summary><p>Original text · SHA-256 {esc(entry["sha256"])}</p>'
                           f'<pre>{esc(entry["text"])}</pre></details>' for name, entry in history.items())
    differences = ("<p>Check marks indicate expected differences. Warning icons flag other files for review.</p>"
                   + "".join(sections)) if sections else ""
    if deviations:
        deviations = ('<div class="scroll"><table><caption>Project decisions carried into the next sync</caption>'
                      '<thead><tr><th scope="col">Concern</th><th scope="col">Decision and reason</th>'
                      '<th scope="col">Paths</th><th scope="col">Evidence</th></tr></thead>'
                      f'<tbody>{deviations}</tbody></table></div>')
    if history_html:
        history_html = ("<p>Preserved original notes describe their own date and repository. "
                        "Their old commands and validation results are historical evidence.</p>" + history_html)
    result_sections = []
    for key, title, content in (
        ("differences", "Current differences", differences),
        ("decisions", "Intentional departures", deviations),
        ("applied", "Changes in this run", items(report.get("applied", []))),
        ("pending", "Pending decisions and work", pending_work(report)),
        ("checks", "Validation", items(report.get("checks", []))),
        ("deployment", "Deployment follow-up", items(report.get("deployment", []))),
        ("limitations", "Comparison limits", items(report.get("limitations", []))),
        ("history", "Historical records", history_html),
    ):
        result_sections.append(f'<section id="{key}">{disclosure(f"<h2>{title}</h2>", content)}</section>')
    data = json.dumps({"projectRepository": current, "report": report, "history": history}, ensure_ascii=False).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    compared = config["lastCompared"]
    verified = "Remote verified" if compared and compared["remoteVerified"] else "Remote not verified; latest status unknown"
    document = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>{esc(root.name)} — Template comparison</title><style>
:root{{color-scheme:light dark;--bg:#f5f4ef;--ink:#172d30;--card:#fff;--line:#c4cfcb;--accent:#176254;--warning:#925400}}
@media(prefers-color-scheme:dark){{:root{{--bg:#142326;--ink:#e2ece7;--card:#203237;--line:#52706b;--accent:#b4e4d2;--warning:#f0bd65}}}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 system-ui,sans-serif}}
main{{max-width:1120px;margin:auto;padding:48px 24px}}h1{{font-size:clamp(2rem,5vw,3.4rem);line-height:1.1;margin:12px 0}}
h2{{font-size:1.45rem}}h3{{margin:0;font-size:1.1rem}}summary h2,summary h3{{display:inline;margin:0}}p{{margin:8px 0 16px}}
a{{color:var(--accent)}}nav{{display:flex;gap:18px;flex-wrap:wrap;padding:18px 0;border-block:1px solid var(--line)}}
details,.empty{{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:18px;margin:12px 0}}
.empty{{opacity:.65;font-weight:600}}.empty h2{{margin:0}}.sr-only{{position:absolute;width:1px;height:1px;padding:0;overflow:hidden;clip-path:inset(50%);white-space:nowrap}}
details[open]>summary{{margin-bottom:12px}}summary{{cursor:pointer;font-weight:600}}summary:focus-visible,a:focus-visible{{outline:3px solid var(--accent);outline-offset:4px}}
dl{{margin:0;display:grid;grid-template-columns:170px 1fr;gap:8px 20px}}dt{{font-weight:650}}dd{{margin:0;overflow-wrap:anywhere}}
table{{width:100%;border-collapse:collapse;background:var(--card);font-size:.92rem}}th,td{{text-align:left;vertical-align:top;padding:14px;border:1px solid var(--line)}}
th{{font-weight:650}}td p{{margin-bottom:0}}ul{{padding-left:22px;margin:8px 0}}li,td,pre{{overflow-wrap:anywhere}}pre{{white-space:pre-wrap;font:13px/1.65 ui-monospace,monospace}}
.scroll{{overflow-x:auto}}.status{{font-size:.85rem;text-transform:uppercase;letter-spacing:.08em;color:var(--accent);font-weight:700}}
.affected-files{{list-style:none;padding-left:0}}.affected-files li{{padding-left:1.6em}}
.file-marker{{width:1em;height:1em;margin-left:-1.6em;margin-right:.3em;vertical-align:-.12em;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}}
.file-marker.obvious{{color:var(--accent)}}.file-marker.warning{{color:var(--warning)}}
@media(max-width:640px){{main{{padding:24px 16px}}dl{{grid-template-columns:1fr;gap:3px}}dd{{margin-bottom:12px}}}}
@media print{{details{{break-inside:avoid}}main{{max-width:none}}}}
</style></head><body><main><header><div class="status">{esc(report["status"])} · {esc(verified)}</div>
<h1>{esc(root.name)}</h1><details><summary><h2>Template comparison</h2></summary><p>{esc(report["summary"])}</p>
<dl><dt>Project</dt><dd>{esc(config["projectRepository"] or "Origin not configured")}</dd>
<dt>Template</dt><dd>{esc(config["template"]["url"])}</dd><dt>Selected ref</dt><dd>{esc(config["template"]["ref"])}</dd>
<dt>Compared revision</dt><dd>{esc(revision_label(compared))}</dd>
<dt>Last reconciliation</dt><dd>{esc(revision_label(config["lastReconciled"]))}</dd>{inspection}</dl></details></header>
<nav aria-label="Report sections"><a href="#differences">Differences</a><a href="#decisions">Intentional departures</a><a href="#pending">Pending work</a><a href="#checks">Validation</a><a href="#history">History</a></nav>
{''.join(result_sections)}
<script type="application/json" id="sync-template-data">{data}</script></main></body></html>
'''
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=output.parent, delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(document)
        temporary.replace(output)
    finally:
        if temporary and temporary.exists():
            temporary.unlink()
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--input", type=Path, required=True, help="Reviewed temporary report JSON")
    parser.add_argument("--history", action="append", default=[], help="Reviewed project-relative legacy record")
    args = parser.parse_args()
    try:
        result = render(project_root(args.project), json.loads(args.input.read_text(encoding="utf-8")), args.history)
    except (ValueError, KeyError, TypeError, OSError) as error:
        parser.exit(1, f"Cannot write report: {error}\n")
    print(result)


if __name__ == "__main__":
    main()
