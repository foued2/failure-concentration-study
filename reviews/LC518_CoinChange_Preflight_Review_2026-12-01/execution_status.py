"""Fixture-only raw execution status mapper; never converts infrastructure loss to FAIL."""

from __future__ import annotations

from typing import Any


INFRASTRUCTURE_FAILURE = "INFRASTRUCTURE_FAILURE"
PASS = "PASS"
FAIL = "FAIL"
UNRESOLVED = "UNRESOLVED"


def classify_raw_execution(record: dict[str, Any]) -> dict[str, str]:
    """Classify one fully captured execution record using the proposed fixture rules.

    The raw record remains caller-owned and must be retained unchanged. These
    output labels are not an adopted amendment to Rev11 or B1 v1.7.
    """
    if not isinstance(record, dict):
        raise TypeError("execution record must be an object")

    if record.get("infrastructure_status", "OK") != "OK":
        return {"status": INFRASTRUCTURE_FAILURE, "reason": "infrastructure_status_not_ok"}
    if record.get("oracle_status") != "VERIFIED":
        return {"status": INFRASTRUCTURE_FAILURE, "reason": "oracle_not_verified"}
    if record.get("job_assignment") != "ASSIGNED_BEFORE_CANDIDATE_CODE":
        return {"status": INFRASTRUCTURE_FAILURE, "reason": "candidate_not_proven_inside_job"}
    if record.get("candidate_started") is not True:
        return {"status": INFRASTRUCTURE_FAILURE, "reason": "candidate_invocation_not_confirmed"}
    if not isinstance(record.get("raw_stdout"), bytes) or not isinstance(record.get("raw_stderr"), bytes):
        return {"status": INFRASTRUCTURE_FAILURE, "reason": "raw_worker_streams_missing"}
    if type(record.get("exit_code")) is not int:
        return {"status": INFRASTRUCTURE_FAILURE, "reason": "worker_exit_code_missing_or_invalid"}

    termination = record.get("termination")
    if termination in {
        "CANDIDATE_EXCEPTION",
        "CANDIDATE_CRASH",
        "CANDIDATE_WALL_TIMEOUT",
        "CANDIDATE_JOB_MEMORY_LIMIT",
        "CANDIDATE_OUTPUT_LIMIT",
    }:
        return {"status": FAIL, "reason": termination.lower()}

    if termination not in (None, "COMPLETED"):
        return {"status": INFRASTRUCTURE_FAILURE, "reason": "unrecognized_or_infrastructure_termination"}

    if record.get("result_kind") != "COMPLETED":
        if record.get("result_kind") == "UNCLASSIFIABLE_CANDIDATE_OUTCOME":
            return {"status": UNRESOLVED, "reason": "candidate_outcome_unclassifiable"}
        return {"status": INFRASTRUCTURE_FAILURE, "reason": "missing_or_malformed_worker_result"}

    value = record.get("return_value")
    expected = record.get("oracle_value")
    if type(value) is not int:
        return {"status": FAIL, "reason": "invalid_return_type"}
    if type(expected) is not int:
        return {"status": INFRASTRUCTURE_FAILURE, "reason": "oracle_value_invalid"}
    if value != expected:
        return {"status": FAIL, "reason": "wrong_answer"}
    return {"status": PASS, "reason": "exact_int_matches_verified_oracle"}


def run_self_tests() -> list[str]:
    base = {
        "infrastructure_status": "OK",
        "oracle_status": "VERIFIED",
        "job_assignment": "ASSIGNED_BEFORE_CANDIDATE_CODE",
        "candidate_started": True,
        "termination": "COMPLETED",
        "result_kind": "COMPLETED",
        "return_value": 4,
        "oracle_value": 4,
        "raw_stdout": b'{"kind":"completed","type":"int","value":4}',
        "raw_stderr": b"",
        "exit_code": 0,
    }
    assert classify_raw_execution(base)["status"] == PASS

    wrong = {**base, "return_value": 3}
    assert classify_raw_execution(wrong)["status"] == FAIL
    invalid_type = {**base, "return_value": True}
    assert classify_raw_execution(invalid_type)["reason"] == "invalid_return_type"

    for event in (
        "CANDIDATE_EXCEPTION",
        "CANDIDATE_CRASH",
        "CANDIDATE_WALL_TIMEOUT",
        "CANDIDATE_JOB_MEMORY_LIMIT",
        "CANDIDATE_OUTPUT_LIMIT",
    ):
        assert classify_raw_execution({**base, "termination": event})["status"] == FAIL

    for infrastructure in (
        "SANDBOX_START_FAILED",
        "HARNESS_FAILURE",
        "JOB_ASSIGNMENT_FAILED",
        "CAPTURE_PROTOCOL_FAILED",
    ):
        result = classify_raw_execution({**base, "infrastructure_status": infrastructure})
        assert result["status"] == INFRASTRUCTURE_FAILURE
        assert result["status"] not in {PASS, FAIL, UNRESOLVED}

    assert classify_raw_execution({**base, "oracle_status": "MISSING"})["status"] == INFRASTRUCTURE_FAILURE
    assert classify_raw_execution({**base, "candidate_started": False})["status"] == INFRASTRUCTURE_FAILURE
    assert classify_raw_execution({**base, "result_kind": "UNCLASSIFIABLE_CANDIDATE_OUTCOME"})["status"] == UNRESOLVED
    assert classify_raw_execution({key: value for key, value in base.items() if key != "raw_stderr"})["status"] == INFRASTRUCTURE_FAILURE
    assert classify_raw_execution({key: value for key, value in base.items() if key != "exit_code"})["status"] == INFRASTRUCTURE_FAILURE

    # The mapper returns a new summary and does not mutate or discard raw evidence.
    assert base["raw_stdout"] == b'{"kind":"completed","type":"int","value":4}'
    assert base["raw_stderr"] == b"" and base["exit_code"] == 0

    return [
        "correct exact integer and wrong-answer fixture mapping",
        "invalid bool/non-int return, exception, crash, timeout, memory and output-limit mappings",
        "harness, Sandbox, Job assignment, oracle and capture failures stay outside diagnostic statuses",
        "unclassifiable candidate outcome remains UNRESOLVED with raw evidence preserved",
    ]