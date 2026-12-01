"""Zero-network integration tests for Stage 1 response and stop-gate semantics."""

from __future__ import annotations

import json
import os
import socket
import sys
import urllib.request
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

import stage1_collect
from generation_response_audit import (
    CollectionStop,
    GenerationVersionLedger,
    count_valid_completed_responses,
)
from stage1_collect import classify_minimum_diversity_gate


CODE_A = "def change(amount: int, coins: list[int]) -> int:\n    return amount\n"
CODE_B = "def change(amount: int, coins: list[int]) -> int:\n    return amount + 1\n"
MODEL_VERSION = "fixture-model-version-1"


def response(
    version: str,
    source: str | None,
    finish_reason: str = "STOP",
) -> bytes:
    parts = [] if source is None else [{"text": source}]
    return json.dumps({
        "modelVersion": version,
        "responseId": f"fixture-{version}",
        "candidates": [{"finishReason": finish_reason, "content": {"parts": parts}}],
    }).encode("utf-8")


def valid_reply(source: str = CODE_A, version: str = MODEL_VERSION) -> tuple[int, bytes, None]:
    return 200, response(version, source), None


def safety_reply(version: str = MODEL_VERSION) -> tuple[int, bytes, None]:
    return 200, response(version, None, "SAFETY"), None


def rate_limit_reply() -> tuple[int, bytes, None]:
    raw = json.dumps({
        "error": {"code": 429, "status": "RESOURCE_EXHAUSTED"}
    }).encode("utf-8")
    return 429, raw, None


def _network_guard(counters: dict[str, int], name: str):
    def reject(*args, **kwargs):
        counters[name] += 1
        raise AssertionError(f"unexpected network path: {name}")
    return reject


def run_main_scenario(name: str, replies: list[tuple[int | None, bytes, str | None]]) -> dict:
    with TemporaryDirectory(prefix=f"lc518-stage1-{name}-") as temp:
        output_dir = Path(temp) / "run"
        reply_iter = iter(replies)
        request_mock = Mock(side_effect=lambda request_bytes, api_key: next(reply_iter))
        network_calls = {"urlopen": 0, "create_connection": 0, "socket": 0}

        argv = [
            "stage1_collect.py",
            "--execute",
            "--output-dir",
            str(output_dir),
            "--api-key-env",
            "LC518_FIXTURE_API_KEY",
        ]
        with (
            patch.object(stage1_collect, "request_once", request_mock),
            patch.object(stage1_collect.time, "sleep") as sleep_mock,
            patch.dict(os.environ, {"LC518_FIXTURE_API_KEY": "fixture-only"}),
            patch.object(sys, "argv", argv),
            patch.object(
                urllib.request,
                "urlopen",
                side_effect=_network_guard(network_calls, "urlopen"),
            ),
            patch.object(
                socket,
                "create_connection",
                side_effect=_network_guard(network_calls, "create_connection"),
            ),
            patch.object(
                socket,
                "socket",
                side_effect=_network_guard(network_calls, "socket"),
            ),
        ):
            exit_code = stage1_collect.main()

        manifest = json.loads((output_dir / "run-manifest.json").read_text(encoding="utf-8"))
        ast_report = json.loads(
            (output_dir / "ast-screen" / "summary.json").read_text(encoding="utf-8")
        )
        assert sum(network_calls.values()) == 0
        raw_api_third_response = output_dir / "raw-api-responses" / "LC518-003.response.bin"
        raw_api_third_response_exists = raw_api_third_response.is_file()
        raw_api_third_response_matches_input = (
            len(replies) >= 3
            and raw_api_third_response_exists
            and raw_api_third_response.read_bytes() == replies[2][1]
        )
        return {
            "exit_code": exit_code,
            "request_calls": request_mock.call_count,
            "raw_api_third_response_exists": raw_api_third_response_exists,
            "raw_api_third_response_matches_input": raw_api_third_response_matches_input,
            "sleep_calls": len(sleep_mock.call_args_list),
            "sleep_values": [call.args[0] for call in sleep_mock.call_args_list],
            "network_calls": network_calls,
            "manifest": manifest,
            "ast_report": ast_report,
        }


def test_request_once_connection_reset() -> int:
    class ReadResetResponse:
        status = 200

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc, traceback):
            return False

        def read(self):
            raise ConnectionResetError("fixture reset during response.read")

    with patch.object(
        stage1_collect.urllib.request,
        "urlopen",
        return_value=ReadResetResponse(),
    ) as mocked_urlopen:
        status, raw, transport_error = stage1_collect.request_once(b"{}", "fixture-key")

    assert mocked_urlopen.call_count == 1
    assert status == 200
    assert raw == b""
    assert transport_error is not None and "ConnectionResetError" in transport_error
    return mocked_urlopen.call_count


def test_unexpected_exception_writes_aborted_manifest() -> None:
    with TemporaryDirectory(prefix="lc518-stage1-unexpected-abort-") as temp:
        output_dir = Path(temp) / "run"
        request_mock = Mock(side_effect=RuntimeError("fixture unexpected failure"))
        network_calls = {"urlopen": 0, "create_connection": 0, "socket": 0}
        argv = [
            "stage1_collect.py",
            "--execute",
            "--output-dir",
            str(output_dir),
            "--api-key-env",
            "LC518_FIXTURE_API_KEY",
        ]
        with (
            patch.object(stage1_collect, "request_once", request_mock),
            patch.dict(os.environ, {"LC518_FIXTURE_API_KEY": "fixture-only"}),
            patch.object(sys, "argv", argv),
            patch.object(
                urllib.request,
                "urlopen",
                side_effect=_network_guard(network_calls, "urlopen"),
            ),
            patch.object(
                socket,
                "create_connection",
                side_effect=_network_guard(network_calls, "create_connection"),
            ),
            patch.object(
                socket,
                "socket",
                side_effect=_network_guard(network_calls, "socket"),
            ),
        ):
            try:
                stage1_collect.main()
            except RuntimeError as exc:
                assert str(exc) == "fixture unexpected failure"
            else:
                raise AssertionError("unexpected request exception did not propagate")

        manifest = json.loads((output_dir / "run-manifest.json").read_text(encoding="utf-8"))
        assert manifest["status"] == "ABORTED"
        assert manifest["abort_exception"]["type"] == "RuntimeError"
        assert manifest["actual_requests"] == 1
        assert sum(network_calls.values()) == 0


def run_self_tests() -> dict:
    truth_table = [
        ("STOPPED", 0, 0, "NOT_EVALUATED_COLLECTION_STOPPED"),
        ("STOPPED", 1, 1, "NOT_EVALUATED_COLLECTION_STOPPED"),
        ("STOPPED", 2, 2, "NOT_EVALUATED_COLLECTION_STOPPED"),
        ("ABORTED", 0, 0, "NOT_EVALUATED_COLLECTION_ABORTED"),
        ("COMPLETED_30_REQUESTS", 0, 0, "INSUFFICIENT_VALID_RESPONSES"),
        ("COMPLETED_30_REQUESTS", 1, 1, "INSUFFICIENT_VALID_RESPONSES"),
        ("COMPLETED_30_REQUESTS", 1, 2, "INSUFFICIENT_DIVERSITY"),
        ("COMPLETED_30_REQUESTS", 2, 2, "MINIMUM_SCREEN_CLEAR"),
    ]
    for status, ast_count, valid_count, expected in truth_table:
        actual = classify_minimum_diversity_gate(status, ast_count, valid_count)
        assert actual == expected, (status, ast_count, valid_count, actual, expected)

    with TemporaryDirectory(prefix="lc518-stop-ledger-") as temp:
        ledger = GenerationVersionLedger(Path(temp) / "ledger-raw")
        first = response(MODEL_VERSION, CODE_A)
        drift = response("fixture-model-version-2", CODE_B)
        ledger.record("LC518-001", 200, first)
        try:
            ledger.record("LC518-002", 200, drift)
        except CollectionStop:
            pass
        else:
            raise AssertionError("modelVersion drift did not stop collection")
        assert ledger.records[-1]["version_disposition"] == "STOP_VERSION_CHANGED"
        assert count_valid_completed_responses(ledger.records) == 1

    drift_run = run_main_scenario(
        "version-drift",
        [valid_reply(CODE_A), valid_reply(CODE_B, "fixture-model-version-2")],
    )
    assert drift_run["exit_code"] == 2
    assert drift_run["request_calls"] == 2
    assert drift_run["manifest"]["status"] == "STOPPED"
    assert drift_run["manifest"]["minimum_diversity_gate"] == "NOT_EVALUATED_COLLECTION_STOPPED"
    assert drift_run["ast_report"]["parsed_attempt_count"] == 1
    assert drift_run["ast_report"]["excluded_from_ast_screen_due_to_model_version_drift"] == [
        "LC518-002"
    ]

    two_valid_then_drift_run = run_main_scenario(
        "two-valid-then-version-drift",
        [
            valid_reply(CODE_A),
            valid_reply(CODE_B),
            valid_reply(CODE_A, "fixture-model-version-2"),
        ],
    )
    assert two_valid_then_drift_run["exit_code"] == 2
    assert two_valid_then_drift_run["request_calls"] == 3
    assert two_valid_then_drift_run["manifest"]["status"] == "STOPPED"
    assert two_valid_then_drift_run["manifest"]["minimum_diversity_gate"] == (
        "NOT_EVALUATED_COLLECTION_STOPPED"
    )
    assert two_valid_then_drift_run["manifest"]["valid_completed_responses"] == 2
    assert two_valid_then_drift_run["manifest"]["excluded_from_ast_screen_due_to_model_version_drift"] == [
        "LC518-003"
    ]
    assert two_valid_then_drift_run["ast_report"]["parsed_attempt_count"] == 2
    assert two_valid_then_drift_run["ast_report"]["distinct_valid_normalized_asts"] == 2
    assert two_valid_then_drift_run["ast_report"]["attempts_included_in_ast_screen"] == 2
    assert two_valid_then_drift_run["ast_report"]["excluded_from_ast_screen_due_to_model_version_drift"] == [
        "LC518-003"
    ]
    assert two_valid_then_drift_run["raw_api_third_response_exists"] is True
    assert two_valid_then_drift_run["raw_api_third_response_matches_input"] is True

    first_call_rate_limit_run = run_main_scenario(
        "first-call-rate-limit",
        [rate_limit_reply()],
    )
    assert first_call_rate_limit_run["manifest"]["fresh_run_restart_permitted"] is False
    assert first_call_rate_limit_run["manifest"]["attempts"][0]["raw_response_bytes"] > 0

    rate_limit_run = run_main_scenario(
        "rate-limit",
        [valid_reply(CODE_A), rate_limit_reply()] + [valid_reply(CODE_B)] * 28,
    )
    assert rate_limit_run["exit_code"] == 2
    assert rate_limit_run["request_calls"] == 2
    assert rate_limit_run["manifest"]["status"] == "STOPPED"
    assert rate_limit_run["manifest"]["minimum_diversity_gate"] == "NOT_EVALUATED_COLLECTION_STOPPED"

    noncompletion_run = run_main_scenario(
        "thirty-with-one-valid",
        [valid_reply(CODE_A)] + [safety_reply() for _ in range(stage1_collect.ATTEMPT_COUNT - 1)],
    )
    assert noncompletion_run["exit_code"] == 3
    assert noncompletion_run["request_calls"] == 30
    assert noncompletion_run["sleep_calls"] == 29
    assert all(value == stage1_collect.REQUEST_INTERVAL_SECONDS for value in noncompletion_run["sleep_values"])
    assert noncompletion_run["manifest"]["status"] == "COMPLETED_30_REQUESTS"
    assert noncompletion_run["manifest"]["valid_completed_responses"] == 1
    assert noncompletion_run["ast_report"]["parsed_attempt_count"] == 1
    assert noncompletion_run["manifest"]["minimum_diversity_gate"] == "INSUFFICIENT_VALID_RESPONSES"

    same_ast_run = run_main_scenario(
        "thirty-same-ast",
        [valid_reply(CODE_A) for _ in range(stage1_collect.ATTEMPT_COUNT)],
    )
    assert same_ast_run["manifest"]["valid_completed_responses"] == 30
    assert same_ast_run["manifest"]["minimum_diversity_gate"] == "INSUFFICIENT_DIVERSITY"
    assert same_ast_run["exit_code"] == 3
    assert same_ast_run["ast_report"]["distinct_valid_normalized_asts"] == 1

    distinct_ast_run = run_main_scenario(
        "thirty-two-asts",
        [valid_reply(CODE_A) for _ in range(15)]
        + [valid_reply(CODE_B) for _ in range(15)],
    )
    assert distinct_ast_run["manifest"]["valid_completed_responses"] == 30
    assert distinct_ast_run["manifest"]["minimum_diversity_gate"] == "MINIMUM_SCREEN_CLEAR"
    assert distinct_ast_run["exit_code"] == 0
    assert distinct_ast_run["ast_report"]["distinct_valid_normalized_asts"] == 2

    connection_reset_run = run_main_scenario(
        "connection-reset",
        [(200, b"", "ConnectionResetError: fixture reset during response.read")],
    )
    assert connection_reset_run["manifest"]["status"] == "ABORTED"
    assert connection_reset_run["manifest"]["fresh_run_restart_permitted"] is True
    assert connection_reset_run["manifest"]["attempts"][0]["raw_response_bytes"] == 0
    assert connection_reset_run["manifest"]["minimum_diversity_gate"] == "NOT_EVALUATED_COLLECTION_ABORTED"

    mocked_urlopen_invocations = test_request_once_connection_reset()
    test_unexpected_exception_writes_aborted_manifest()

    network_requests = sum(
        sum(scenario["network_calls"].values())
        for scenario in (
            drift_run,
            two_valid_then_drift_run,
            first_call_rate_limit_run,
            rate_limit_run,
            noncompletion_run,
            same_ast_run,
            distinct_ast_run,
            connection_reset_run,
        )
    )
    assert network_requests == 0

    return {
        "status": "PASS",
        "network_requests": network_requests,
        "mocked_urlopen_invocations": mocked_urlopen_invocations,
        "truth_table_cases": [
            {
                "collection_status": status,
                "distinct_valid_asts": ast_count,
                "valid_completed_responses": valid_count,
                "expected_gate": gate,
            }
            for status, ast_count, valid_count, gate in truth_table
        ],
        "integration_cases": [
            "main() derives STOPPED after modelVersion drift and excludes the drift response from AST counts while preserving its ledger row",
            "main() preserves two distinct valid ASTs, then records and excludes LC518-003 on modelVersion drift; it exits 2 without evaluating diversity",
            "main() stops at the first HTTP 429 after LC518-001; later calls are not attempted",
            "main() completes 30 HTTP 2xx responses with one valid output and 29 noncompletions, then reports INSUFFICIENT_VALID_RESPONSES",
            "a first-call rate limit with a nonempty HTTP error body is not restart-eligible",
            "a first-call connection reset with zero response bytes and no candidate text is restart-eligible as a fresh run",
            "main() applies the two-AST gate only after 30 valid completed responses",
            "request_once converts ConnectionResetError during response.read into a transport error",
            "transport abort and unexpected exceptions write ABORTED manifests from finally",
            "request pacing is measured as 29 fixed sleeps for 30 uninterrupted attempts",
        ],
    }


if __name__ == "__main__":
    print(json.dumps(run_self_tests(), indent=2))
