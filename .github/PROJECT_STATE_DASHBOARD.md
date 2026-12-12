# Project Control Center — first implementation

The public dashboard is GitHub issue [#38 — Project Control Center](https://github.com/foued2/failure-concentration-study/issues/38).

## Design

- `.github/project_state.json` is the curated source for scientific, governance, gate, and engineering-control statuses. Every status record requires exact evidence path, full Git blob SHA, and the commit SHA used for an immutable source link.
- `scripts/project_state_dashboard.py` validates that source, fetches the default-branch commit and all open PRs from the GitHub API (including pagination), renders the dashboard, and updates the configured issue.
- `.github/workflows/project-state-dashboard.yml` tests pull requests with read-only permissions. The separate refresh job runs on pushes to `master`, every six hours, and manual dispatch from `master` only; it checks out `master` and updates issue #38 using the workflow token.
- `tests/test_project_state_dashboard.py` covers schema validation, evidence rejection, rendering, PR pagination, and issue publishing.

## Authority limits

The dashboard does not infer scientific adoption from a PR being open, merged, or approved. Curated status changes require an explicit update to `.github/project_state.json` backed by an exact source file/blob. The workflow only reads repository state and updates the dashboard issue body. It does not write project files, merge PRs, assign tasks, run solver code, or authorize research actions.

## Test

```bash
python -m unittest discover -s tests -p 'test_project_state_dashboard.py' -v
python scripts/project_state_dashboard.py --output /tmp/PROJECT_STATE.md
```

Offline rendering from a previously fetched API snapshot is available via `--snapshot-json` and cannot publish.
