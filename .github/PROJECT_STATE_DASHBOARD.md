# Project Control Center — first implementation

The public dashboard is GitHub issue [#38 — Project Control Center](https://github.com/foued2/failure-concentration-study/issues/38).

## Design

- `.github/project_state.json` is the curated source for scientific, governance, gate, pending-requirement, and engineering-control statuses. Every status record requires an exact evidence path, full Git blob SHA, pinned commit SHA, and section reference.
- The state inventory includes the current scientific disposition, population-build NO-GO, Gates 0, 1, and 4, the three standing engineering controls, predictor chronology and reference-law blockers, H6 and Measurement/D6 non-adoption, and C2 root non-issuance. These are displayed as separate statuses; the dashboard does not infer adoption from PR activity.
- `scripts/project_state_dashboard.py` validates the state schema, fetches the default-branch commit and all open PRs from the GitHub API (including pagination), renders the dashboard, and updates only the configured issue.
- Before a live render/publish, `verify_evidence()` fetches every unique evidence path at its pinned commit through GitHub's Contents API and compares the returned Git blob SHA with the curated SHA. A missing source or mismatch fails closed. Offline `--snapshot-json` rendering skips live evidence verification and is forbidden from publishing.
- Before writing, `publish_issue()` reads the target issue and requires both the exact configured issue title and the managed-body marker. It refuses to replace an issue that fails either check.
- `.github/workflows/project-state-dashboard.yml` runs the actual-state/evidence validation and focused tests on pull requests with read-only permissions. The separate refresh job runs on pushes to `master`, every six hours, and manual dispatch from `master` only; it checks out `master` and updates issue #38 using the workflow token. It deliberately does not publish from pull-request events, so open-PR metadata can lag until the next scheduled or master-push refresh.
- `tests/test_project_state_dashboard.py` covers schema validation, malformed and well-formed-but-false evidence hashes, unsafe paths, rendering, PR pagination, and both positive and negative dashboard issue-write guards.

## Authority limits

The dashboard does not infer scientific adoption from a PR being open, merged, or approved. Curated status changes require an explicit update to `.github/project_state.json` backed by an exact source file/blob. The workflow only reads repository state and updates the dashboard issue body. It does not write project evidence, merge PRs, assign tasks, run solver code, or authorize research actions.

## Tests

```bash
python -m unittest discover -s tests -p 'test_project_state_dashboard.py' -v
python -c "from scripts.project_state_dashboard import load_state, verify_evidence; s = load_state('.github/project_state.json'); print(verify_evidence(s))"
python scripts/project_state_dashboard.py --output /tmp/PROJECT_STATE.md
```

The PR validation run on the current implementation head verified eight distinct evidence-file/blob references and passed all ten focused unit tests. GitHub Actions is the authoritative runtime record for that result.

Offline rendering from a previously fetched API snapshot is available via `--snapshot-json` and cannot publish; it does not establish current evidence integrity or current GitHub metadata.
