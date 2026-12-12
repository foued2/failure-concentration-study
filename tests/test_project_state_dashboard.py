import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from scripts.project_state_dashboard import StateError, fetch_snapshot, load_state, publish_issue, render, validate_record, verify_evidence

SHA = "a" * 40
BLOB = "b" * 40

def source():
    return {"title": "Evidence", "path": "reviews/evidence.md", "blob_sha": BLOB, "commit_sha": SHA, "section": "§1"}

def record(status="BLOCKED", name="Item"):
    return {"name": name, "status": status, "summary": "State summary.", "evidence": [source()]}

def state():
    return {"schema_version": 1, "repository": "owner/repository", "dashboard_issue": 38, "dashboard_issue_title": "Project Control Center",
            "project_title": "Test project", "project_purpose": "Test purpose.",
            "overall_status": {"status": "NOT_ESTABLISHED", "summary": "No result.", "evidence": [source()]},
            "population_build": {"status": "NO_GO", "summary": "No build.", "evidence": [source()]},
            "gate_status": [record("CLOSED_LIMITED", "Gate 0")],
            "engineering_controls": [record("NOT_VERIFIED", "Memory enforcement"), record("BLOCKED", "Output capture"),
                                     record("ADOPTED_UNIMPLEMENTED", "Timeout/memory outcome policy")],
            "pending_requirements": [record("BLOCKED", "Predictor chronology")],
            "authority_boundary": "No authority is granted.", "refresh_policy": "Refresh on schedule."}

class DashboardTests(unittest.TestCase):
    def test_validates_three_controls(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "state.json"
            p.write_text(json.dumps(state()))
            self.assertEqual(load_state(p)["dashboard_issue"], 38)
    def test_rejects_bad_sha(self):
        r = record()
        r["evidence"][0]["blob_sha"] = "1234"
        with self.assertRaises(StateError): validate_record(r, "bad")
    def test_rejects_missing_evidence(self):
        r = record()
        r["evidence"] = []
        with self.assertRaises(StateError): validate_record(r, "bad")
    def test_rejects_unsafe_path(self):
        r = record()
        r["evidence"][0]["path"] = "../README.md"
        with self.assertRaises(StateError): validate_record(r, "bad")
    def test_render_links_evidence_and_separates_pr_metadata(self):
        snap = {"default_branch": "master", "default_branch_sha": SHA,
                "open_pull_requests": [{"number": 7, "title": "Proposal", "state": "open", "draft": True,
                 "head": {"ref": "draft", "sha": BLOB}, "updated_at": "2026-12-12T00:00:00Z"}]}
        body = render(state(), snap)
        self.assertIn("Overall scientific status", body)
        self.assertIn("PR status is repository metadata only", body)
        self.assertIn("NOT_ESTABLISHED", body)
        self.assertIn("[Evidence]", body)
        self.assertIn("Proposal", body)
    def test_verifies_pinned_blob_sha(self):
        with patch("scripts.project_state_dashboard.api", return_value=({"sha": BLOB}, "")) as call:
            count = verify_evidence(state(), "read-token")
        self.assertEqual(count, 1)
        self.assertTrue(call.call_args.args[0].endswith("?ref=" + SHA))

    def test_rejects_well_formed_but_wrong_blob_sha(self):
        with patch("scripts.project_state_dashboard.api", return_value=({"sha": "c" * 40}, "")):
            with self.assertRaises(StateError):
                verify_evidence(state(), "read-token")

    def test_publish_refuses_wrong_title_or_missing_marker(self):
        with patch("scripts.project_state_dashboard.api", return_value=({"number": 38, "title": "Other issue", "body": "<!-- PROJECT_STATE_DASHBOARD_MANAGED_BODY -->"}, "")):
            with self.assertRaises(RuntimeError):
                publish_issue("owner/repository", 38, "Project Control Center", "token", "dashboard")
        with patch("scripts.project_state_dashboard.api", return_value=({"number": 38, "title": "Project Control Center", "body": "not managed"}, "")):
            with self.assertRaises(RuntimeError):
                publish_issue("owner/repository", 38, "Project Control Center", "token", "dashboard")

    def test_snapshot_collects_paginated_prs(self):
        pages = [({"default_branch": "master"}, ""), ({"object": {"sha": SHA}}, ""),
                 ([{"number": 1}], '<https://api.github.com/page2>; rel="next"'), ([{"number": 2}], "")]
        with patch("scripts.project_state_dashboard.api", side_effect=pages):
            got = fetch_snapshot("owner/repository")
        self.assertEqual([p["number"] for p in got["open_pull_requests"]], [1, 2])
    def test_publish_targets_only_configured_issue(self):
        existing = {"number": 38, "title": "Project Control Center", "body": "<!-- PROJECT_STATE_DASHBOARD_MANAGED_BODY -->"}
        result = {"number": 38, "html_url": "https://github.com/owner/repository/issues/38"}
        with patch("scripts.project_state_dashboard.api", side_effect=[(existing, ""), (result, "")]) as call:
            publish_issue("owner/repository", 38, "Project Control Center", "token", "dashboard")
        self.assertEqual(call.call_count, 2)
        self.assertTrue(call.call_args_list[0].args[0].endswith("/issues/38"))
        args = call.call_args_list[1].args
        self.assertEqual(args[1], "token")
        self.assertEqual(args[2], "PATCH")
        self.assertEqual(args[3], {"body": "dashboard"})

if __name__ == "__main__":
    unittest.main(verbosity=2)
