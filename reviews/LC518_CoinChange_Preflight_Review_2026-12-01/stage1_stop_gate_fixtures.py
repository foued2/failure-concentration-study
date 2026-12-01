"""Zero-network regression tests for Stage 1 stopped-run AST-gate semantics."""

from __future__ import annotations

import json
from pathlib import Path
from tempfile import TemporaryDirectory

from generation_response_audit import CollectionStop, GenerationVersionLedger
from source_identity import audit_submissions
from stage1_collect import classify_minimum_diversity_gate


CODE_A = "def change(amount: int, coins: list[int]) -> int:\\n    return amount\\n"
CODE_B = "def change(amount: int, coins: list[int]) -> int:\\n    return amount + 1\\n"


def response(version: str, source: str | None) -> bytes:
    parts = [] if source is None else [{"text": source}]
    return json.dumps({
        "modelVersion": version,
        "responseId": f"fixture-{version}",
        "candidates": [{"finishReason": "STOP", "content": {"parts": parts}}],
    }).encode("utf-8")


def audit_rows(rows: list[dict], root: Path) -> dict:
    return audit_submissions(rows, root)


def run_self_tests() -> dict:
    truth_table = [
        ("STOPPED", 0, "NOT_EVALUATED_COLLECTION_STOPPED"),
        ("STOPPED", 1, "NOT_EVALUATED_COLLECTION_STOPPED"),
        ("STOPPED", 2, "NOT_EVALUATED_COLLECTION_STOPPED"),
        ("COMPLETED_30_REQUESTS", 0, "INSUFFICIENT_DIVERSITY"),
        ("COMPLETED_30_REQUESTS", 1, "INSUFFICIENT_DIVERSITY"),
        ("COMPLETED_30_REQUESTS", 2, "MINIMUM_SCREEN_CLEAR"),
    ]
    for status, count, expected in truth_table:
        actual = classify_minimum_diversity_gate(status, count)
        assert actual == expected, (status, count, actual, expected)

    with TemporaryDirectory(prefix="lc518-stop-two-asts-") as temp:
        ledger = GenerationVersionLedger(Path(temp) / "ledger-raw")
        first = response("fixture-version-1", CODE_A)
        second = response("fixture-version-2", CODE_B)
        ledger.record("LC518-001", 200, first)
        try:
            ledger.record("LC518-002", 200, second)
        except CollectionStop:
            pass
        else:
            raise AssertionError("modelVersion drift after two valid ASTs did not stop")
        assert ledger.stopped
        audit = audit_rows([
            {"attempt_id": "LC518-001", "raw_response": first},
            {"attempt_id": "LC518-002", "raw_response": second},
        ], Path(temp) / "ast-raw")
        assert audit["distinct_valid_normalized_asts"] == 2
        gate = classify_minimum_diversity_gate("STOPPED", audit["distinct_valid_normalized_asts"])
        assert gate == "NOT_EVALUATED_COLLECTION_STOPPED"

    with TemporaryDirectory(prefix="lc518-stop-zero-asts-") as temp:
        ledger = GenerationVersionLedger(Path(temp) / "ledger-raw")
        first = json.dumps({"error": {"code": 429, "status": "RESOURCE_EXHAUSTED"}}).encode()
        try:
            ledger.record("LC518-001", 429, first)
        except CollectionStop:
            pass
        else:
            raise AssertionError("first-call HTTP error did not stop")
        audit = audit_rows([
            {"attempt_id": "LC518-001", "raw_response": first},
        ], Path(temp) / "ast-raw")
        assert audit["distinct_valid_normalized_asts"] == 0
        gate = classify_minimum_diversity_gate("STOPPED", 0)
        assert gate == "NOT_EVALUATED_COLLECTION_STOPPED"

    with TemporaryDirectory(prefix="lc518-stop-one-ast-") as temp:
        ledger = GenerationVersionLedger(Path(temp) / "ledger-raw")
        first = response("fixture-version-1", CODE_A)
        second = response("fixture-version-2", "not a Python function")
        ledger.record("LC518-001", 200, first)
        try:
            ledger.record("LC518-002", 200, second)
        except CollectionStop:
            pass
        else:
            raise AssertionError("modelVersion drift after one valid AST did not stop")
        audit = audit_rows([
            {"attempt_id": "LC518-001", "raw_response": first},
            {"attempt_id": "LC518-002", "raw_response": second},
        ], Path(temp) / "ast-raw")
        assert audit["distinct_valid_normalized_asts"] == 1
        gate = classify_minimum_diversity_gate("STOPPED", 1)
        assert gate == "NOT_EVALUATED_COLLECTION_STOPPED"

    return {
        "status": "PASS",
        "network_requests": 0,
        "truth_table_cases": [
            {"collection_status": s, "distinct_valid_asts": n, "expected_gate": g}
            for s, n, g in truth_table
        ],
        "integration_cases": [
            "modelVersion drift after LC518-001 pins v1 and LC518-002 returns a second valid distinct AST: STOPPED, two ASTs, gate not evaluated",
            "first-call HTTP 429: STOPPED, zero ASTs, gate not evaluated",
            "modelVersion drift on LC518-002 after one valid AST: STOPPED, one AST, gate not evaluated",
        ],
    }


if __name__ == "__main__":
    print(json.dumps(run_self_tests(), indent=2))
