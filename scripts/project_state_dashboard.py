"""Evidence-anchored project dashboard builder."""
from __future__ import annotations
import argparse, datetime as dt, json, os, re, sys, urllib.error, urllib.parse, urllib.request
from pathlib import Path

API = "https://api.github.com"
SHA = re.compile(r"^[0-9a-f]{40}$")
ALLOWED = {"NOT_ESTABLISHED", "NO_GO", "CLOSED_LIMITED", "BLOCKED_NOT_ASSESSABLE", "NOT_VERIFIED", "BLOCKED", "ADOPTED_UNIMPLEMENTED", "NOT_ADOPTED", "NOT_ISSUED", "NOT_STARTED"}

class StateError(ValueError):
    pass

def validate_record(item, where):
    if not isinstance(item, dict) or item.get("status") not in ALLOWED or not item.get("summary") or not item.get("evidence"):
        raise StateError(f"Invalid status record: {where}")
    for source in item["evidence"]:
        if not isinstance(source, dict) or any(not isinstance(source.get(k), str) or not source[k].strip() for k in ("title", "path", "blob_sha", "commit_sha", "section")):
            raise StateError(f"Incomplete evidence record: {where}")
        if not SHA.fullmatch(source["blob_sha"]) or not SHA.fullmatch(source["commit_sha"]):
            raise StateError(f"Invalid evidence SHA: {where}")
        path = Path(source["path"])
        if path.is_absolute() or ".." in path.parts:
            raise StateError(f"Unsafe evidence path: {where}")

def load_state(path):
    try:
        state = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise StateError(f"Cannot read project state: {exc}") from exc
    keys = ("repository", "dashboard_issue", "dashboard_issue_title", "project_title", "project_purpose", "overall_status", "population_build", "gate_status", "engineering_controls", "pending_requirements", "authority_boundary", "refresh_policy")
    if not isinstance(state, dict) or state.get("schema_version") != 1 or any(k not in state for k in keys):
        raise StateError("Invalid project state schema v1")
    if not isinstance(state["dashboard_issue"], int) or state["dashboard_issue"] < 1:
        raise StateError("dashboard_issue must be positive")
    if not isinstance(state["dashboard_issue_title"], str) or not state["dashboard_issue_title"].strip():
        raise StateError("dashboard_issue_title must be non-empty")
    for key in ("overall_status", "population_build"):
        validate_record(state[key], key)
    for key in ("gate_status", "engineering_controls", "pending_requirements"):
        if not isinstance(state[key], list) or not state[key]:
            raise StateError(f"{key} must be non-empty")
        names = set()
        for row in state[key]:
            validate_record(row, key)
            name = row.get("name")
            if not isinstance(name, str) or not name.strip() or name in names:
                raise StateError(f"Invalid or duplicate name in {key}")
            names.add(name)
    controls = {r["name"] for r in state["engineering_controls"]}
    if not {"Memory enforcement", "Output capture", "Timeout/memory outcome policy"}.issubset(controls):
        raise StateError("All three standing engineering controls are required")
    return state

def api(url, token=None, method="GET", payload=None):
    headers = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
    if token: headers["Authorization"] = "Bearer " + token
    data = json.dumps(payload).encode() if payload is not None else None
    if data is not None: headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=25) as response:
            raw = response.read()
            return (json.loads(raw) if raw else None), response.headers.get("Link", "")
    except (urllib.error.HTTPError, urllib.error.URLError) as exc:
        raise RuntimeError(f"GitHub API request failed: {exc}") from exc

def fetch_snapshot(repository, token=None):
    meta, _ = api(f"{API}/repos/{repository}", token)
    branch = meta["default_branch"]
    ref, _ = api(f"{API}/repos/{repository}/git/ref/heads/{urllib.parse.quote(branch, safe='')}", token)
    sha = ref["object"]["sha"]
    url = f"{API}/repos/{repository}/pulls?state=open&per_page=100&page=1"
    prs, seen = [], set()
    while url:
        if url in seen: raise RuntimeError("Repeated GitHub pagination URL")
        seen.add(url)
        page, link = api(url, token)
        if not isinstance(page, list): raise RuntimeError("Open-PR endpoint returned a non-list payload")
        prs.extend(page)
        match = re.search(r'<([^>]+)>;\s*rel="next"', link or "")
        url = match.group(1) if match else ""
    return {"default_branch": branch, "default_branch_sha": sha, "open_pull_requests": sorted(prs, key=lambda p: int(p.get("number", 0)))}


def verify_evidence(state, token=None):
    """Verify each curated Git blob against the Contents API at its pinned commit."""
    repository = state["repository"]
    checked = set()
    for key in ("overall_status", "population_build", "gate_status", "engineering_controls", "pending_requirements"):
        records = state[key] if isinstance(state[key], list) else [state[key]]
        for record in records:
            for item in record["evidence"]:
                identity = (item["path"], item["commit_sha"], item["blob_sha"])
                if identity in checked:
                    continue
                checked.add(identity)
                path = urllib.parse.quote(item["path"], safe="/")
                url = f"{API}/repos/{repository}/contents/{path}?ref={item['commit_sha']}"
                remote, _ = api(url, token)
                if not isinstance(remote, dict) or remote.get("sha") != item["blob_sha"]:
                    actual = remote.get("sha") if isinstance(remote, dict) else "no content object"
                    raise StateError(f"Evidence blob mismatch or missing source: {item['path']} (expected {item['blob_sha']}, got {actual})")
    return len(checked)


def evidence_link(repo, e):
    url = f"https://github.com/{repo}/blob/{e['commit_sha']}/{e['path']}"
    return f"- [{e['title']}]({url}) — blob SHA {e['blob_sha']} ({e['section']})"

def render(state, snapshot):
    repo = state["repository"]
    sha = snapshot["default_branch_sha"]
    if not SHA.fullmatch(sha): raise ValueError("Invalid default-branch SHA in snapshot")
    lines = [
        "<!-- PROJECT_STATE_DASHBOARD_MANAGED_BODY -->",
        f"# {state['project_title']} — Project Control Center", "",
        f"> Generated: {dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')}",
        f"> Repository snapshot: [{snapshot['default_branch']} @ {sha[:12]}](https://github.com/{repo}/commit/{sha})", "",
        "## Overall scientific status", "",
        f"**{state['overall_status']['status']}** — {state['overall_status']['summary']}", "Evidence:",
        *[evidence_link(repo, e) for e in state["overall_status"]["evidence"]],
        "", "## Current research target", "", state["project_purpose"], "",
        "## Population-build decision", "",
        f"**{state['population_build']['status']}** — {state['population_build']['summary']}", "Evidence:",
        *[evidence_link(repo, e) for e in state["population_build"]["evidence"]], "", "## Gate status", ""
    ]
    for row in state["gate_status"]:
        lines += [f"### {row['name']}", f"**{row['status']}** — {row['summary']}", "Evidence:", *[evidence_link(repo, e) for e in row["evidence"]], ""]
    for title, key in (("Engineering controls", "engineering_controls"), ("Pending requirements", "pending_requirements")):
        lines += [f"## {title}", ""]
        for row in state[key]:
            lines += [f"### {row['name']}", f"**{row['status']}** — {row['summary']}", "Evidence:", *[evidence_link(repo, e) for e in row["evidence"]], ""]
    lines += ["## Open pull requests — live GitHub metadata", "",
              "PR status is repository metadata only; it does not itself adopt a scientific decision or authorize work.", "",
              "| PR | Title | State | Draft | Head branch | Head commit | Updated (UTC) |",
              "|---|---|---|---|---|---|---|"]
    for pr in snapshot.get("open_pull_requests", []):
        head = pr.get("head") or {}
        title = str(pr.get("title", "(untitled)")).replace("|", "\\|").replace("\n", " ")
        url = pr.get("html_url") or f"https://github.com/{repo}/pull/{pr.get('number')}"
        lines.append(f"| [#{pr.get('number')}]({url}) | {title} | {pr.get('state')} | {'yes' if pr.get('draft') else 'no'} | {head.get('ref', 'unknown')} | {str(head.get('sha', ''))[:12]} | {pr.get('updated_at', 'unknown')} |")
    if not snapshot.get("open_pull_requests"): lines.append("| None | — | — | — | — | — | — |")
    lines += ["", "## Authority boundary", "", state["authority_boundary"], "", "## Refresh policy", "", state["refresh_policy"], "",
              "Generated view only; linked evidence files govern if the dashboard conflicts with them.", ""]
    return "\n".join(lines)

def publish_issue(repository, number, expected_title, token, body):
    if not token: raise RuntimeError("GITHUB_TOKEN is required to publish")
    url = f"{API}/repos/{repository}/issues/{number}"
    current, _ = api(url, token)
    marker = "<!-- PROJECT_STATE_DASHBOARD_MANAGED_BODY -->"
    if not isinstance(current, dict) or current.get("title") != expected_title or marker not in (current.get("body") or ""):
        raise RuntimeError("Refusing to overwrite an issue without the configured title and dashboard marker")
    result, _ = api(url, token, "PATCH", {"body": body})
    if not isinstance(result, dict) or result.get("number") != number:
        raise RuntimeError("GitHub did not confirm dashboard issue update")
    return result

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", type=Path, default=Path(".github/project_state.json"))
    parser.add_argument("--output", type=Path, default=Path("PROJECT_STATE.md"))
    parser.add_argument("--publish-issue", action="store_true")
    parser.add_argument("--snapshot-json", type=Path)
    args = parser.parse_args(argv)
    try:
        state = load_state(args.state)
        token = os.environ.get("GITHUB_TOKEN")
        if args.snapshot_json:
            if args.publish_issue: raise RuntimeError("Offline snapshots cannot publish")
            snapshot = json.loads(args.snapshot_json.read_text(encoding="utf-8"))
        else:
            verified = verify_evidence(state, token)
            print(f"EVIDENCE_REFERENCES_VERIFIED {verified}")
            snapshot = fetch_snapshot(state["repository"], token)
        body = render(state, snapshot)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(body, encoding="utf-8")
        print(f"PROJECT_STATE_RENDERED {args.output}")
        print(f"OPEN_PULL_REQUESTS {len(snapshot.get('open_pull_requests', []))}")
        print(f"DEFAULT_BRANCH {snapshot['default_branch']} {snapshot['default_branch_sha']}")
        if args.publish_issue:
            issue = publish_issue(state["repository"], state["dashboard_issue"], state["dashboard_issue_title"], token or "", body)
            print(f"PROJECT_STATE_ISSUE_UPDATED #{issue['number']} {issue.get('html_url', '')}")
    except (StateError, RuntimeError, OSError, ValueError, KeyError, TypeError) as exc:
        print(f"PROJECT_STATE_ERROR: {exc}", file=sys.stderr)
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
