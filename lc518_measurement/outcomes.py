"""Fail-closed structural validation for already-adjudicated B1 outcomes.

This module does not run candidates, authenticate supervisor telemetry, perform
bounded retries, aggregate H6 raw presentations, or create a Y matrix. Resource
evidence checks are structural only; hashes are not verified against an
external trust root here.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import hashlib
import json
import math
import re
from typing import Any, Mapping, Sequence

PASS = "PASS"
FAIL = "FAIL"
UNRESOLVED = "UNRESOLVED"
NOT_OBSERVED = "NOT_OBSERVED"
VALID_STATUSES = {PASS, FAIL, UNRESOLVED, NOT_OBSERVED}

# These names follow the closed Stage 2 v3 §10 cause-code vocabulary.
# CPU_TIME_LIMIT is intentionally excluded until a separate CPU ceiling is adopted.
FAIL_CAUSES = {
    "WRONG_RESULT", "INVALID_RETURN_TYPE", "CANDIDATE_EXCEPTION", "CANDIDATE_CRASH",
    "WALL_TIME_LIMIT", "MEMORY_NOTICE_LIMIT", "UNCAUGHT_MEMORY_ERROR",
    "OUTPUT_BYTE_LIMIT", "ACTIVE_PROCESS_LIMIT", "GUEST_DISK_LIMIT",
    "TEMP_GROWTH_LIMIT", "HANDLE_LIMIT", "CANDIDATE_INDUCED_SUBSTRATE_FAULT",
    "MULTIPLE_SIMULTANEOUS_CAUSES",
}
RESOURCE_CAUSES = {
    "WALL_TIME_LIMIT", "MEMORY_NOTICE_LIMIT", "OUTPUT_BYTE_LIMIT",
    "ACTIVE_PROCESS_LIMIT", "GUEST_DISK_LIMIT", "TEMP_GROWTH_LIMIT",
    "HANDLE_LIMIT", "CANDIDATE_INDUCED_SUBSTRATE_FAULT",
}
# Canonical identifiers used by this validator for the Stage 2 v3 frozen profile.
RESOURCE_LIMIT_BY_CAUSE = {
    "WALL_TIME_LIMIT": "T_WALL",
    "MEMORY_NOTICE_LIMIT": "M_NOTICE",
    "OUTPUT_BYTE_LIMIT": "B_OUTPUT",
    "ACTIVE_PROCESS_LIMIT": "P_MAX",
    "GUEST_DISK_LIMIT": "D_GUEST",
    "TEMP_GROWTH_LIMIT": "D_TEMP",
    "HANDLE_LIMIT": "H_MAX",
}
RESOURCE_CAUSE_BY_LIMIT = {
    limit_id: cause_code for cause_code, limit_id in RESOURCE_LIMIT_BY_CAUSE.items()
}
# Stage 2 §2.4/§10 currently names only specific resource limits. No separate
# non-resource contract-limit taxonomy has been adopted for the generic
# CANDIDATE_INDUCED_SUBSTRATE_FAULT cause; keep this set empty/fail-closed.
SUBSTRATE_CAUSE_NON_RESOURCE_LIMIT_IDS: set[str] = set()
RESOURCE_UNITS_BY_LIMIT = {
    "T_WALL": {"nanoseconds", "milliseconds", "seconds"},
    "M_NOTICE": {"bytes"},
    "B_OUTPUT": {"bytes"},
    "P_MAX": {"processes"},
    "D_GUEST": {"bytes"},
    "D_TEMP": {"bytes"},
    "H_MAX": {"handles"},
}
CONCURRENT_EVENT_WRAPPER_KEYS = {
    "cause_code", "event_id", "evidence_sha256", "execution_boundary_id",
    "event_sequence", "event_monotonic_timestamp_ns", "attempt_id",
    "candidate_child_process_instance", "candidate_job_object_instance",
    "candidate_source_sha256", "input_sha256", "result_evidence",
    "resource_evidence", "candidate_exception_evidence",
    "candidate_crash_evidence", "uncaught_memory_error_evidence",
    "downstream_fault_evidence", "memory_evidence_disposition",
}
CONCURRENT_EVENT_EVIDENCE_KEYS = {
    "result_evidence", "resource_evidence", "candidate_exception_evidence",
    "candidate_crash_evidence", "uncaught_memory_error_evidence",
    "downstream_fault_evidence", "memory_evidence_disposition",
}
CONCURRENT_EVENT_EVIDENCE_KEYS_BY_CAUSE = {
    "WRONG_RESULT": {"result_evidence"},
    "INVALID_RETURN_TYPE": {"result_evidence"},
    "CANDIDATE_EXCEPTION": {"candidate_exception_evidence"},
    "CANDIDATE_CRASH": {"candidate_crash_evidence"},
    "UNCAUGHT_MEMORY_ERROR": {"uncaught_memory_error_evidence", "memory_evidence_disposition"},
    "WALL_TIME_LIMIT": {"resource_evidence"},
    "MEMORY_NOTICE_LIMIT": {"resource_evidence"},
    "OUTPUT_BYTE_LIMIT": {"resource_evidence"},
    "ACTIVE_PROCESS_LIMIT": {"resource_evidence"},
    "GUEST_DISK_LIMIT": {"resource_evidence"},
    "TEMP_GROWTH_LIMIT": {"resource_evidence"},
    "HANDLE_LIMIT": {"resource_evidence"},
    "CANDIDATE_INDUCED_SUBSTRATE_FAULT": {"resource_evidence", "downstream_fault_evidence"},
}
BUILTIN_INT_IDENTITY = "CPYTHON_BUILTIN_INT"
SHA256_RE = re.compile(r"^[0-9a-fA-F]{64}$")
EXPECTED_SOURCE_ARCHIVE_SHA256 = "6e6d60c1cb703ed80c1d4fc8191ad764a81b3c06517caeff9db15bf52db2bbe2"
EXPECTED_B1_MANIFEST_SHA256 = "f3289fec5749b76ec4abc743e23f61b889d8831fc055590b034656f4d6bd1989"
EXPECTED_HELDOUT_ORACLE_MEMBER_SHA256 = "eaae81040424881cc9939e7415a8a5a0328fa870bd2a790d0b4409babd03e244"
EXPECTED_VERIFIED_ORACLE_MAPPING_SHA256 = "a53bd19006943cf45a3c5739fffcb3c2268a45b0d8d225f0427da8bb7b69f6f7"
EXPECTED_CANONICAL_ID_DIGEST = (
    "01bb0e4c8edb2c4a0678d1b6c65c4295bdaf59c9baf2436d793f25c740c3cccd"
)
EXPECTED_H6_PAIRS = {
    "H6-P01": (
        "C-22b6be364c68bfb475d20ac4e6111547c34188805fbee30ef94405471526fc9c",
        ["H057", "H058"],
    ),
    "H6-P02": (
        "C-188a2a3c0b6404b5f4b11943eb68e1a6355f45a8d35cbb987f4cca6f3af61a92",
        ["H059", "H060"],
    ),
}


@dataclass(frozen=True)
class Issue:
    code: str
    version_id: str | None
    canonical_id: str | None
    message: str


@dataclass(frozen=True)
class OutcomeValidation:
    analysis_ready: bool
    issues: tuple[Issue, ...]
    version_row_counts: Mapping[str, int] = field(default_factory=dict)
    common_identity_count: int = 0
    h6_pair_count: int = 0

    def as_dict(self) -> dict[str, Any]:
        return {
            "analysis_ready": self.analysis_ready,
            "issues": [
                {
                    "code": x.code,
                    "version_id": x.version_id,
                    "canonical_id": x.canonical_id,
                    "message": x.message,
                }
                for x in self.issues
            ],
            "version_row_counts": dict(self.version_row_counts),
            "common_identity_count": self.common_identity_count,
            "h6_pair_count": self.h6_pair_count,
            "y_matrix_created": False,
        }


def classify_verified_exact_int_return(
    return_value: Any,
    expected_value: Any,
    *,
    trusted_receipt_prevalidated: bool,
) -> dict[str, Any]:
    """Map a prevalidated return receipt without executing or authenticating it.

    The caller must already have authenticated the child receipt, the
    source/input/oracle/runtime/process/boundary bindings, and worker envelope.
    This function does none of that. An untrusted/missing receipt is refused,
    not mislabeled as a candidate FAIL.
    """
    if trusted_receipt_prevalidated is not True:
        raise ValueError("UNVERIFIED_RECEIPT: infrastructure/evidence adjudication required")
    if type(expected_value) is not int:
        raise ValueError("INVALID_ORACLE_VALUE: expected value must have exact type int")
    if type(return_value) is not int:
        return {"status": FAIL, "cause_code": "INVALID_RETURN_TYPE", "y_value": 0}
    if return_value != expected_value:
        return {"status": FAIL, "cause_code": "WRONG_RESULT", "y_value": 0}
    return {"status": PASS, "cause_code": None, "y_value": 1}


def _resource_evidence_issues(record: Mapping[str, Any]) -> list[str]:
    evidence = record.get("resource_evidence")
    if not isinstance(evidence, Mapping):
        return ["RESOURCE_FAIL_MISSING_TELEMETRY_EVIDENCE"]
    required = {
        "candidate_attributable", "candidate_owned_resource", "frozen_limit_id",
        "limit_value", "measured_value", "units", "telemetry_source",
        "event_id", "evidence_sha256",
        "candidate_source_sha256", "input_sha256",
        "candidate_child_process_instance", "candidate_job_object_instance",
        "attempt_id", "execution_boundary_id",
        "event_code", "event_sequence", "event_monotonic_timestamp_ns",
        "resource_scope", "supervisor_identity", "monitor_identity",
        "resource_profile_sha256", "cause_taxonomy_sha256",
    }
    issues: list[str] = []
    missing = required - set(evidence)
    if missing:
        issues.append("RESOURCE_EVIDENCE_FIELDS_MISSING:" + ",".join(sorted(missing)))
    if evidence.get("candidate_attributable") is not True:
        issues.append("RESOURCE_BREACH_NOT_MARKED_DIRECTLY_CANDIDATE_ATTRIBUTABLE")
    cause_code = record.get("cause_code")
    expected_limit = RESOURCE_LIMIT_BY_CAUSE.get(cause_code)
    frozen_limit_id = evidence.get("frozen_limit_id")
    if expected_limit is not None and frozen_limit_id != expected_limit:
        issues.append("RESOURCE_CAUSE_FROZEN_LIMIT_ID_MISMATCH")
    elif cause_code == "CANDIDATE_INDUCED_SUBSTRATE_FAULT":
        if frozen_limit_id in RESOURCE_CAUSE_BY_LIMIT:
            issues.append(
                "SUBSTRATE_CAUSE_SPECIFIC_RESOURCE_LIMIT_REQUIRES_SPECIFIC_CAUSE_CODE"
            )
        elif frozen_limit_id not in SUBSTRATE_CAUSE_NON_RESOURCE_LIMIT_IDS:
            issues.append("SUBSTRATE_CAUSE_NONRESOURCE_LIMIT_NOT_ADOPTED")
    expected_units = RESOURCE_UNITS_BY_LIMIT.get(frozen_limit_id)
    if expected_units is not None and evidence.get("units") not in expected_units:
        issues.append("RESOURCE_EVIDENCE_UNITS_DO_NOT_MATCH_LIMIT")
    for key in (
        "candidate_owned_resource", "frozen_limit_id", "units", "telemetry_source",
        "event_id", "candidate_child_process_instance", "candidate_job_object_instance",
        "attempt_id", "execution_boundary_id", "event_code", "resource_scope",
        "supervisor_identity", "monitor_identity",
    ):
        if key in evidence and (not isinstance(evidence[key], str) or not evidence[key].strip()):
            issues.append(f"RESOURCE_EVIDENCE_INVALID_{key.upper()}")
    for key in (
        "candidate_source_sha256", "input_sha256", "resource_profile_sha256",
        "cause_taxonomy_sha256",
    ):
        value = evidence.get(key)
        if not isinstance(value, str) or not SHA256_RE.fullmatch(value):
            issues.append(f"RESOURCE_EVIDENCE_INVALID_{key.upper()}")
    if type(evidence.get("event_sequence")) is not int or evidence["event_sequence"] < 1:
        issues.append("RESOURCE_EVIDENCE_EVENT_SEQUENCE_INVALID")
    if (
        type(evidence.get("event_monotonic_timestamp_ns")) is not int
        or evidence["event_monotonic_timestamp_ns"] < 0
    ):
        issues.append("RESOURCE_EVIDENCE_EVENT_TIMESTAMP_INVALID")
    for key in ("limit_value", "measured_value"):
        if key in evidence:
            value = evidence[key]
            valid_number = type(value) is int or (
                type(value) is float and math.isfinite(value)
            )
            if not valid_number:
                issues.append(f"RESOURCE_EVIDENCE_INVALID_{key.upper()}")
    digest = evidence.get("evidence_sha256")
    if digest is not None and (not isinstance(digest, str) or not SHA256_RE.fullmatch(digest)):
        issues.append("RESOURCE_EVIDENCE_INVALID_SHA256")
    limit_value = evidence.get("limit_value")
    measured_value = evidence.get("measured_value")
    if (
        (type(limit_value) is int or (type(limit_value) is float and math.isfinite(limit_value)))
        and (type(measured_value) is int or (type(measured_value) is float and math.isfinite(measured_value)))
        and measured_value <= limit_value
    ):
        issues.append("RESOURCE_BREACH_MEASUREMENT_NOT_ABOVE_LIMIT")

    if record.get("cause_code") == "CANDIDATE_INDUCED_SUBSTRATE_FAULT":
        downstream = record.get("downstream_fault_evidence")
        if not isinstance(downstream, Mapping):
            issues.append("SUBSTRATE_CAUSE_MISSING_DOWNSTREAM_FAULT_EVIDENCE")
        else:
            if not isinstance(downstream.get("fault_id"), str) or not downstream["fault_id"].strip():
                issues.append("SUBSTRATE_CAUSE_DOWNSTREAM_FAULT_ID_INVALID")
            if downstream.get("causal_link") is not True:
                issues.append("SUBSTRATE_CAUSAL_LINK_NOT_ATTESTED")
            dsha = downstream.get("evidence_sha256")
            if not isinstance(dsha, str) or not SHA256_RE.fullmatch(dsha):
                issues.append("SUBSTRATE_CAUSE_INVALID_DOWNSTREAM_SHA256")
    return issues


def _uncaught_memory_error_issues(record: Mapping[str, Any]) -> list[str]:
    """Check the required same-attempt, same-child, same-boundary evidence shape.

    This is structural validation only. It does not authenticate signatures,
    telemetry, the runtime's type identity, or the causal analysis.
    """
    evidence = record.get("uncaught_memory_error_evidence")
    if not isinstance(evidence, Mapping):
        return ["UNCAUGHT_MEMORY_ERROR_EVIDENCE_MISSING"]
    required = {
        "runtime_build_sha256", "candidate_source_sha256", "input_sha256",
        "resource_profile_sha256", "cause_taxonomy_sha256", "execution_phase",
        "candidate_child_process_instance", "candidate_job_object_instance",
        "candidate_interpreter_identity", "thread_identity",
        "attempt_id", "execution_boundary_id", "event_sequence",
        "event_monotonic_timestamp_ns",
        "exception_receipt", "m_hard_refusal", "causal_link_sha256",
        "causal_link_verified", "causal_link",
    }
    issues: list[str] = []
    missing = required - set(evidence)
    if missing:
        issues.append("UNCAUGHT_MEMORY_ERROR_FIELDS_MISSING:" + ",".join(sorted(missing)))
    runtime_hash = evidence.get("runtime_build_sha256")
    if not isinstance(runtime_hash, str) or not SHA256_RE.fullmatch(runtime_hash):
        issues.append("UNCAUGHT_MEMORY_ERROR_RUNTIME_HASH_INVALID")
    if evidence.get("execution_phase") not in ("CANDIDATE_MODULE_LOAD", "CANDIDATE_ENTRYPOINT"):
        issues.append("UNCAUGHT_MEMORY_ERROR_PHASE_INVALID")
    for key in (
        "candidate_child_process_instance", "candidate_job_object_instance",
        "candidate_interpreter_identity", "thread_identity",
        "attempt_id", "execution_boundary_id",
    ):
        if not isinstance(evidence.get(key), str) or not evidence.get(key):
            issues.append(f"UNCAUGHT_MEMORY_ERROR_{key.upper()}_INVALID")
    for key in (
        "candidate_source_sha256", "input_sha256",
        "resource_profile_sha256", "cause_taxonomy_sha256",
    ):
        value = evidence.get(key)
        if not isinstance(value, str) or not SHA256_RE.fullmatch(value):
            issues.append(f"UNCAUGHT_MEMORY_ERROR_{key.upper()}_INVALID")
    if type(evidence.get("event_sequence")) is not int or evidence["event_sequence"] < 1:
        issues.append("UNCAUGHT_MEMORY_ERROR_EVENT_SEQUENCE_INVALID")
    if (
        type(evidence.get("event_monotonic_timestamp_ns")) is not int
        or evidence["event_monotonic_timestamp_ns"] < 0
    ):
        issues.append("UNCAUGHT_MEMORY_ERROR_EVENT_TIMESTAMP_INVALID")
    if evidence.get("causal_link_verified") is not True:
        issues.append("UNCAUGHT_MEMORY_ERROR_CAUSAL_LINK_NOT_VERIFIED")
    causal_hash = evidence.get("causal_link_sha256")
    if not isinstance(causal_hash, str) or not SHA256_RE.fullmatch(causal_hash):
        issues.append("UNCAUGHT_MEMORY_ERROR_CAUSAL_LINK_HASH_INVALID")

    receipt = evidence.get("exception_receipt")
    refusal = evidence.get("m_hard_refusal")
    if not isinstance(receipt, Mapping):
        issues.append("UNCAUGHT_MEMORY_ERROR_EXCEPTION_RECEIPT_MISSING")
    if not isinstance(refusal, Mapping):
        issues.append("UNCAUGHT_MEMORY_ERROR_M_HARD_REFUSAL_MISSING")
    if isinstance(receipt, Mapping) and isinstance(refusal, Mapping):
        for label, event in (("EXCEPTION", receipt), ("M_HARD", refusal)):
            for key in (
                "event_id", "evidence_sha256", "signature_sha256",
                "execution_boundary_id", "candidate_child_process_instance",
                "candidate_job_object_instance", "attempt_id",
            ):
                if not isinstance(event.get(key), str) or not event.get(key):
                    issues.append(f"UNCAUGHT_MEMORY_ERROR_{label}_{key.upper()}_INVALID")
            for key in ("evidence_sha256", "signature_sha256"):
                value = event.get(key)
                if not isinstance(value, str) or not SHA256_RE.fullmatch(value):
                    issues.append(f"UNCAUGHT_MEMORY_ERROR_{label}_{key.upper()}_INVALID")
            if type(event.get("event_sequence")) is not int or event["event_sequence"] < 1:
                issues.append(f"UNCAUGHT_MEMORY_ERROR_{label}_EVENT_SEQUENCE_INVALID")
            if (
                type(event.get("event_monotonic_timestamp_ns")) is not int
                or event["event_monotonic_timestamp_ns"] < 0
            ):
                issues.append(f"UNCAUGHT_MEMORY_ERROR_{label}_EVENT_TIMESTAMP_INVALID")
        if receipt.get("exception_type_identity") != "CPYTHON_BUILTIN_MEMORYERROR":
            issues.append("UNCAUGHT_MEMORY_ERROR_TYPE_IDENTITY_NOT_EXACT_BUILTIN")
        for key in (
            "interpreter_identity", "thread_identity", "exception_path_type",
            "capture_signer_public_key_fingerprint", "execution_phase",
        ):
            if not isinstance(receipt.get(key), str) or not receipt.get(key):
                issues.append(f"UNCAUGHT_MEMORY_ERROR_EXCEPTION_{key.upper()}_INVALID")
        for key in (
            "candidate_source_sha256", "input_sha256", "runtime_build_sha256",
            "native_observer_build_sha256",
            "protected_capture_attestation_sha256",
            "protected_capture_attestation_signature_sha256",
            "exception_path_attestation_sha256",
        ):
            value = receipt.get(key)
            if not isinstance(value, str) or not SHA256_RE.fullmatch(value):
                issues.append(f"UNCAUGHT_MEMORY_ERROR_EXCEPTION_{key.upper()}_INVALID")
        allowed_memory_exception_paths = {
            "DIRECT_INVOCATION", "MODULE_IMPORT", "TRACE_PROFILE_HOOK",
            "FINALIZER_DEL", "THREADING_THREAD", "LOW_LEVEL_THREAD", "ATEXIT",
        }
        if receipt.get("exception_path_type") not in allowed_memory_exception_paths:
            issues.append("UNCAUGHT_MEMORY_ERROR_EXCEPTION_PATH_TYPE_INVALID")
        if receipt.get("execution_phase") != evidence.get("execution_phase"):
            issues.append("UNCAUGHT_MEMORY_ERROR_EXCEPTION_PHASE_BINDING_FAILED")
        if receipt.get("capture_dispatch_point") not in PROTECTED_CAPTURE_DISPATCH_POINTS:
            issues.append("UNCAUGHT_MEMORY_ERROR_EXCEPTION_CAPTURE_DISPATCH_POINT_INVALID")
        if receipt.get("capture_before_python_hook") is not True:
            issues.append("UNCAUGHT_MEMORY_ERROR_EXCEPTION_NOT_CAPTURED_BEFORE_HOOK")
        if refusal.get("limit_id") != "M_HARD":
            issues.append("UNCAUGHT_MEMORY_ERROR_REFUSAL_NOT_M_HARD")
        if refusal.get("candidate_attributable") is not True:
            issues.append("UNCAUGHT_MEMORY_ERROR_M_HARD_NOT_CANDIDATE_ATTRIBUTABLE")
        if refusal.get("resource_scope") != "CANDIDATE_JOB_MEMORY":
            issues.append("UNCAUGHT_MEMORY_ERROR_M_HARD_RESOURCE_SCOPE_INVALID")
        if refusal.get("refusal_kind") != "JOB_OBJECT_MEMORY_ALLOCATION_REFUSAL":
            issues.append("UNCAUGHT_MEMORY_ERROR_M_HARD_REFUSAL_KIND_INVALID")
        for key in ("telemetry_source", "event_code", "supervisor_identity", "monitor_identity"):
            if not isinstance(refusal.get(key), str) or not refusal.get(key):
                issues.append(f"UNCAUGHT_MEMORY_ERROR_M_HARD_{key.upper()}_INVALID")
        for key in (
            "candidate_source_sha256", "input_sha256",
            "resource_profile_sha256", "cause_taxonomy_sha256",
        ):
            value = refusal.get(key)
            if not isinstance(value, str) or not SHA256_RE.fullmatch(value):
                issues.append(f"UNCAUGHT_MEMORY_ERROR_M_HARD_{key.upper()}_INVALID")
        numeric_fields = (
            "m_hard_limit_bytes", "job_commit_before_refusal_bytes",
            "allocation_incremental_commit_bytes", "projected_job_commit_bytes",
        )
        for key in numeric_fields:
            value = refusal.get(key)
            if type(value) is not int or value < 0:
                issues.append(f"UNCAUGHT_MEMORY_ERROR_M_HARD_{key.upper()}_INVALID")
        if all(type(refusal.get(key)) is int for key in numeric_fields):
            if refusal["m_hard_limit_bytes"] <= 0:
                issues.append("UNCAUGHT_MEMORY_ERROR_M_HARD_LIMIT_NOT_POSITIVE")
            if refusal["allocation_incremental_commit_bytes"] <= 0:
                issues.append("UNCAUGHT_MEMORY_ERROR_M_HARD_ALLOCATION_NOT_POSITIVE")
            if refusal["job_commit_before_refusal_bytes"] > refusal["m_hard_limit_bytes"]:
                issues.append("UNCAUGHT_MEMORY_ERROR_M_HARD_PRE_REFUSAL_COMMIT_ALREADY_OVER_LIMIT")
            if refusal["projected_job_commit_bytes"] != (
                refusal["job_commit_before_refusal_bytes"]
                + refusal["allocation_incremental_commit_bytes"]
            ):
                issues.append("UNCAUGHT_MEMORY_ERROR_M_HARD_PROJECTED_COMMIT_ARITHMETIC_MISMATCH")
            if refusal["projected_job_commit_bytes"] <= refusal["m_hard_limit_bytes"]:
                issues.append("UNCAUGHT_MEMORY_ERROR_M_HARD_PROJECTED_COMMIT_NOT_OVER_LIMIT")
        causal_link = evidence.get("causal_link")
        if not isinstance(causal_link, Mapping):
            issues.append("UNCAUGHT_MEMORY_ERROR_CAUSAL_LINK_RECORD_MISSING")
        else:
            causal_required = {
                "m_hard_refusal_event_id", "terminal_exception_event_id",
                "allocation_request_id", "causal_relation",
                "candidate_child_process_instance", "candidate_job_object_instance",
                "attempt_id", "execution_boundary_id", "evidence_sha256",
            }
            causal_missing = causal_required - set(causal_link)
            if causal_missing:
                issues.append(
                    "UNCAUGHT_MEMORY_ERROR_CAUSAL_LINK_FIELDS_MISSING:"
                    + ",".join(sorted(causal_missing))
                )
            if isinstance(refusal, Mapping) and causal_link.get("m_hard_refusal_event_id") != refusal.get("event_id"):
                issues.append("UNCAUGHT_MEMORY_ERROR_CAUSAL_LINK_REFUSAL_EVENT_MISMATCH")
            if isinstance(receipt, Mapping) and causal_link.get("terminal_exception_event_id") != receipt.get("event_id"):
                issues.append("UNCAUGHT_MEMORY_ERROR_CAUSAL_LINK_EXCEPTION_EVENT_MISMATCH")
            if causal_link.get("causal_relation") != "REFUSED_ALLOCATION_CAUSED_TERMINAL_MEMORYERROR":
                issues.append("UNCAUGHT_MEMORY_ERROR_CAUSAL_RELATION_INVALID")
            if (
                not isinstance(causal_link.get("allocation_request_id"), str)
                or not causal_link.get("allocation_request_id")
            ):
                issues.append("UNCAUGHT_MEMORY_ERROR_ALLOCATION_REQUEST_ID_INVALID")
            if causal_link.get("evidence_sha256") != evidence.get("causal_link_sha256"):
                issues.append("UNCAUGHT_MEMORY_ERROR_CAUSAL_LINK_DIGEST_BINDING_FAILED")
            for key in (
                "candidate_child_process_instance", "candidate_job_object_instance",
                "attempt_id", "execution_boundary_id",
            ):
                if causal_link.get(key) != evidence.get(key):
                    issues.append(f"UNCAUGHT_MEMORY_ERROR_CAUSAL_LINK_{key.upper()}_BINDING_FAILED")
            causal_digest = causal_link.get("evidence_sha256")
            if not isinstance(causal_digest, str) or not SHA256_RE.fullmatch(causal_digest):
                issues.append("UNCAUGHT_MEMORY_ERROR_CAUSAL_LINK_RECORD_HASH_INVALID")
        for key in (
            "execution_boundary_id", "candidate_child_process_instance",
            "candidate_job_object_instance", "attempt_id",
        ):
            expected = evidence.get(key)
            if receipt.get(key) != expected or refusal.get(key) != expected:
                issues.append(f"UNCAUGHT_MEMORY_ERROR_SAME_{key.upper()}_BINDING_FAILED")
        for key in (
            "candidate_interpreter_identity", "thread_identity",
        ):
            receipt_key = "interpreter_identity" if key == "candidate_interpreter_identity" else key
            if receipt.get(receipt_key) != evidence.get(key):
                issues.append(f"UNCAUGHT_MEMORY_ERROR_EXCEPTION_{key.upper()}_BINDING_FAILED")
        for key in ("candidate_source_sha256", "input_sha256"):
            if receipt.get(key) != evidence.get(key) or refusal.get(key) != evidence.get(key):
                issues.append(f"UNCAUGHT_MEMORY_ERROR_{key.upper()}_BINDING_FAILED")
        for key in ("resource_profile_sha256", "cause_taxonomy_sha256"):
            if refusal.get(key) != evidence.get(key):
                issues.append(f"UNCAUGHT_MEMORY_ERROR_{key.upper()}_BINDING_FAILED")
        if receipt.get("runtime_build_sha256") != evidence.get("runtime_build_sha256"):
            issues.append("UNCAUGHT_MEMORY_ERROR_EXCEPTION_RUNTIME_BUILD_BINDING_FAILED")
        if receipt.get("execution_boundary_id") != refusal.get("execution_boundary_id"):
            issues.append("UNCAUGHT_MEMORY_ERROR_BOUNDARY_ID_MISMATCH")
        if (
            type(refusal.get("event_sequence")) is int
            and type(receipt.get("event_sequence")) is int
            and refusal["event_sequence"] > receipt["event_sequence"]
        ):
            issues.append("UNCAUGHT_MEMORY_ERROR_REFUSAL_AFTER_EXCEPTION_SEQUENCE")
        if (
            type(refusal.get("event_monotonic_timestamp_ns")) is int
            and type(receipt.get("event_monotonic_timestamp_ns")) is int
            and refusal["event_monotonic_timestamp_ns"] > receipt["event_monotonic_timestamp_ns"]
        ):
            issues.append("UNCAUGHT_MEMORY_ERROR_REFUSAL_AFTER_EXCEPTION_TIMESTAMP")
    return issues


PROTECTED_CAPTURE_PATHS = (
    "candidate_module_load",
    "candidate_entrypoint",
    "trace_profile_hooks",
    "finalizer_del",
    "threading_thread",
    "low_level_thread",
    "atexit",
)
PROTECTED_CAPTURE_DISPATCH_POINTS = {
    "PROTECTED_NATIVE_BEFORE_PYTHON_HOOK",
    "SUPERVISOR_SIDE_PROTECTED_OBSERVER",
}


def _protected_exception_coverage_issues(
    record: Mapping[str, Any], evidence: Mapping[str, Any]
) -> list[str]:
    """Check the Stage 2 §3.1 full-boundary capture attestation structure.

    This is structural validation only: signatures, signer identity, hashes,
    and the truth of the attested runtime coverage are not authenticated here.
    """
    coverage = evidence.get("protected_exception_capture")
    if not isinstance(coverage, Mapping):
        return ["PROTECTED_EXCEPTION_CAPTURE_ATTESTATION_MISSING"]
    required = {
        "attestation_sha256", "attestation_signature_sha256",
        "signer_public_key_fingerprint", "native_observer_build_sha256",
        "execution_boundary_id", "candidate_source_sha256",
        "candidate_child_process_instance", "runtime_build_sha256",
        "candidate_interpreter_identity", "capture_dispatch_point",
        "captured_before_candidate_overridable_hooks",
        "python_hooks_cannot_suppress_or_alter_receipts",
        "candidate_subinterpreters_denied",
        "subinterpreter_capability_inventory_sha256",
        "subinterpreter_denial_attestation_sha256",
        "subinterpreter_denial_signature_sha256",
        "subinterpreter_signer_public_key_fingerprint",
        "subinterpreter_routes",
        "additional_interpreter_state_routes_inventory_sha256",
        "interpreter_instances",
    }
    issues: list[str] = []
    missing = required - set(coverage)
    if missing:
        issues.append(
            "PROTECTED_EXCEPTION_CAPTURE_FIELDS_MISSING:"
            + ",".join(sorted(missing))
        )
    for key in (
        "attestation_sha256", "attestation_signature_sha256",
        "native_observer_build_sha256", "candidate_source_sha256",
        "runtime_build_sha256", "subinterpreter_capability_inventory_sha256",
        "subinterpreter_denial_attestation_sha256",
        "subinterpreter_denial_signature_sha256",
        "additional_interpreter_state_routes_inventory_sha256",
    ):
        value = coverage.get(key)
        if not isinstance(value, str) or not SHA256_RE.fullmatch(value):
            issues.append(f"PROTECTED_EXCEPTION_CAPTURE_{key.upper()}_INVALID")
    for key in (
        "signer_public_key_fingerprint",
        "subinterpreter_signer_public_key_fingerprint",
        "execution_boundary_id", "candidate_child_process_instance",
        "candidate_interpreter_identity",
    ):
        if not isinstance(coverage.get(key), str) or not coverage.get(key):
            issues.append(f"PROTECTED_EXCEPTION_CAPTURE_{key.upper()}_INVALID")
    for key in (
        "execution_boundary_id", "candidate_child_process_instance",
        "candidate_source_sha256", "runtime_build_sha256",
    ):
        expected = evidence.get(key)
        if coverage.get(key) != expected:
            issues.append(f"PROTECTED_EXCEPTION_CAPTURE_{key.upper()}_BINDING_FAILED")
    if coverage.get("candidate_interpreter_identity") != evidence.get("candidate_interpreter_identity"):
        issues.append("PROTECTED_EXCEPTION_CAPTURE_INTERPRETER_IDENTITY_BINDING_FAILED")
    if coverage.get("capture_dispatch_point") not in PROTECTED_CAPTURE_DISPATCH_POINTS:
        issues.append("PROTECTED_EXCEPTION_CAPTURE_DISPATCH_POINT_INVALID")
    if coverage.get("captured_before_candidate_overridable_hooks") is not True:
        issues.append("PROTECTED_EXCEPTION_CAPTURE_NOT_BEFORE_HOOKS")
    if coverage.get("python_hooks_cannot_suppress_or_alter_receipts") is not True:
        issues.append("PROTECTED_EXCEPTION_CAPTURE_HOOK_RESISTANCE_NOT_ATTESTED")
    if coverage.get("candidate_subinterpreters_denied") is not True:
        issues.append("PROTECTED_EXCEPTION_CAPTURE_SUBINTERPRETERS_NOT_PROVEN_DENIED")

    required_subinterpreter_routes = (
        "concurrent.interpreters.create",
        "_interpreters.create",
        "concurrent.futures.InterpreterPoolExecutor",
        "_xxsubinterpreters.create",
        "Py_NewInterpreter",
        "Py_NewInterpreterFromConfig",
        "PyInterpreterState_New",
    )
    route_inventory = coverage.get("subinterpreter_routes")
    if not isinstance(route_inventory, Mapping):
        issues.append("SUBINTERPRETER_ROUTE_INVENTORY_MISSING")
        route_inventory = {}
    for route_name in required_subinterpreter_routes:
        route = route_inventory.get(route_name)
        if not isinstance(route, Mapping):
            issues.append(f"SUBINTERPRETER_ROUTE_{route_name.upper().replace('.', '_')}_MISSING")
            continue
        presence = route.get("presence")
        disposition = route.get("disposition")
        if presence not in ("PRESENT", "ABSENT"):
            issues.append(f"SUBINTERPRETER_ROUTE_{route_name.upper().replace('.', '_')}_PRESENCE_INVALID")
        expected_disposition = "DENIED" if presence == "PRESENT" else "VERIFIED_ABSENT"
        if disposition != expected_disposition:
            issues.append(f"SUBINTERPRETER_ROUTE_{route_name.upper().replace('.', '_')}_NOT_CLOSED")
        digest = route.get("evidence_sha256")
        if not isinstance(digest, str) or not SHA256_RE.fullmatch(digest):
            issues.append(f"SUBINTERPRETER_ROUTE_{route_name.upper().replace('.', '_')}_EVIDENCE_HASH_INVALID")
    additional_routes = coverage.get("additional_interpreter_state_routes")
    if not isinstance(additional_routes, list):
        issues.append("SUBINTERPRETER_ADDITIONAL_ROUTE_INVENTORY_MISSING")
    else:
        seen_additional_routes: set[str] = set()
        for index, route in enumerate(additional_routes):
            if not isinstance(route, Mapping):
                issues.append(f"SUBINTERPRETER_ADDITIONAL_ROUTE_{index}_NOT_OBJECT")
                continue
            name = route.get("route_name")
            if not isinstance(name, str) or not name or name in required_subinterpreter_routes or name in seen_additional_routes:
                issues.append(f"SUBINTERPRETER_ADDITIONAL_ROUTE_{index}_NAME_INVALID_OR_DUPLICATE")
                continue
            seen_additional_routes.add(name)
            presence = route.get("presence")
            expected_disposition = "DENIED" if presence == "PRESENT" else "VERIFIED_ABSENT"
            if presence not in ("PRESENT", "ABSENT") or route.get("disposition") != expected_disposition:
                issues.append(f"SUBINTERPRETER_ADDITIONAL_ROUTE_{index}_NOT_CLOSED")
            digest = route.get("evidence_sha256")
            if not isinstance(digest, str) or not SHA256_RE.fullmatch(digest):
                issues.append(f"SUBINTERPRETER_ADDITIONAL_ROUTE_{index}_EVIDENCE_HASH_INVALID")

    instances = coverage.get("interpreter_instances")
    if not isinstance(instances, list) or len(instances) != 1:
        issues.append("PROTECTED_EXCEPTION_CAPTURE_INTERPRETER_INVENTORY_INVALID")
        return issues
    instance = instances[0]
    if not isinstance(instance, Mapping):
        issues.append("PROTECTED_EXCEPTION_CAPTURE_INTERPRETER_ENTRY_NOT_OBJECT")
        return issues
    interpreter_id = instance.get("interpreter_identity")
    if not isinstance(interpreter_id, str) or not interpreter_id:
        issues.append("PROTECTED_EXCEPTION_CAPTURE_INTERPRETER_ID_MISSING")
    if interpreter_id != coverage.get("candidate_interpreter_identity"):
        issues.append("PROTECTED_EXCEPTION_CAPTURE_INTERPRETER_ID_MISMATCH")
    if interpreter_id != evidence.get("candidate_interpreter_identity"):
        issues.append("PROTECTED_EXCEPTION_CAPTURE_INTERPRETER_ID_NOT_BOUND_TO_RESULT")
    path_coverage = instance.get("path_coverage")
    if not isinstance(path_coverage, Mapping):
        issues.append("PROTECTED_EXCEPTION_CAPTURE_PATH_COVERAGE_MISSING")
        path_coverage = {}
    for path_name in PROTECTED_CAPTURE_PATHS:
        if path_coverage.get(path_name) is not True:
            issues.append(f"PROTECTED_CAPTURE_PATH_{path_name.upper()}_NOT_COVERED")
    path_hashes = instance.get("path_attestation_sha256")
    if not isinstance(path_hashes, Mapping):
        issues.append("PROTECTED_EXCEPTION_CAPTURE_PATH_HASHES_MISSING")
    else:
        for path_name in PROTECTED_CAPTURE_PATHS:
            value = path_hashes.get(path_name)
            if not isinstance(value, str) or not SHA256_RE.fullmatch(value):
                issues.append(f"PROTECTED_CAPTURE_PATH_{path_name.upper()}_HASH_INVALID")
    return issues


# No production resource profile has been adopted under Stage 2 v3 §5.
# Keep this registry empty until a separately adopted, numeric profile exists.
ADOPTED_RESOURCE_PROFILES: dict[str, Mapping[str, Any]] = {}

_MEMORY_CLOSEOUT_SCHEMA = {
    "pid_reporting_exception_closure": {
        "common": ("complete", "evidence_sha256", "route"),
        "path_a": ("all_descendant_creation_routes_covered", "candidate_work_blocked_until_pid_registration"),
        "path_b": ("independent_detector_covers_pid_suppression", "transient_crossings_detected"),
    },
    "monitoring_continuity": {
        "common": (
            "complete", "evidence_sha256", "initialized_before_candidate_start",
            "continuously_healthy_through_termination", "correct_job_object_correlation",
            "continuity_complete", "interval_start_ns", "interval_end_ns",
        ),
    },
    "full_interval_detector_coverage": {
        "common": (
            "complete", "evidence_sha256", "full_interval_covered",
            "transient_crossings_covered", "coverage_route",
        ),
    },
    "job_object_terminal_closeout": {
        "common": (
            "complete", "evidence_sha256", "notifications_drained",
            "final_limit_violation_queries_valid", "accounting_valid",
            "process_membership_valid", "event_correlation_valid",
        ),
    },
    "peak_current_memory_measurements": {
        "common": (
            "complete", "evidence_sha256", "peak_measurement_retained",
            "peak_measurement_evaluated", "current_measurements_retained",
            "source", "job_object_handle_correlation", "units", "scope",
            "lifecycle_reset_state", "interval_start_ns", "interval_end_ns",
            "peak_value", "current_value",
        ),
    },
    "positive_no_memory_event": {
        "common": (
            "complete", "evidence_sha256", "affirmative_no_memory_event",
            "no_m_notice_crossing", "no_m_hard_refusal",
            "no_uncaught_memory_error", "no_guest_commit_exhaustion",
            "no_other_memory_event", "no_peak_counter_discrepancy",
            "telemetry_valid", "full_interval",
        ),
    },
}


def _resource_pass_evidence_issues(
    evidence: Any,
    *,
    profile_registry: Mapping[str, Mapping[str, Any]] | None = None,
    allow_synthetic_test_profile: bool = False,
) -> list[str]:
    """Check the structural PASS resource packet; this does not authenticate telemetry.

    Production PASS is unavailable while ADOPTED_RESOURCE_PROFILES is empty.
    Tests may inject a profile explicitly marked SYNTHETIC_TEST_ONLY, but that
    path is private and can never be reached through validate_status_record().
    """
    if not isinstance(evidence, Mapping):
        return ["RESOURCE_PROFILE_EVIDENCE_MISSING"]

    issues: list[str] = []
    profile_id = evidence.get("resource_profile_id")
    if not isinstance(profile_id, str) or not profile_id.strip():
        issues.append("RESOURCE_PROFILE_ID_MISSING")
    profile_digest = evidence.get("resource_profile_sha256")
    if not isinstance(profile_digest, str) or not SHA256_RE.fullmatch(profile_digest):
        issues.append("RESOURCE_PROFILE_SHA256_MISSING_OR_INVALID")

    interval = evidence.get("execution_interval")
    if not isinstance(interval, Mapping):
        issues.append("RESOURCE_EXECUTION_INTERVAL_MISSING_OR_INVALID")
        start_ns = end_ns = None
    else:
        start_ns = interval.get("start_monotonic_ns")
        end_ns = interval.get("end_monotonic_ns")
        if (
            type(start_ns) is not int or start_ns < 0
            or type(end_ns) is not int or end_ns <= start_ns
        ):
            issues.append("RESOURCE_EXECUTION_INTERVAL_MISSING_OR_INVALID")
            start_ns = end_ns = None

    registry = ADOPTED_RESOURCE_PROFILES if profile_registry is None else profile_registry
    profile = registry.get(profile_id) if isinstance(profile_id, str) else None
    if profile is None:
        issues.append("RESOURCE_PROFILE_NOT_ADOPTED")
    else:
        profile_payload = {key: value for key, value in profile.items() if key != "sha256"}
        try:
            canonical_profile = json.dumps(
                profile_payload, sort_keys=True, separators=(",", ":"),
                ensure_ascii=False, allow_nan=False,
            ).encode("utf-8")
            expected_profile_digest = hashlib.sha256(canonical_profile).hexdigest()
        except (TypeError, ValueError):
            expected_profile_digest = None
        if expected_profile_digest is None or profile_digest != expected_profile_digest:
            issues.append("RESOURCE_PROFILE_DIGEST_MISMATCH")
        profile_kind = profile.get("profile_kind")
        if profile_kind == "SYNTHETIC_TEST_ONLY":
            if not allow_synthetic_test_profile:
                issues.append("SYNTHETIC_RESOURCE_PROFILE_NOT_ALLOWED_FOR_PRODUCTION_PASS")
        elif profile_kind != "PRODUCTION_ADOPTED":
            issues.append("RESOURCE_PROFILE_KIND_NOT_ADOPTED")
        profile_limits = profile.get("limits")
        if not isinstance(profile_limits, Mapping) or not profile_limits:
            issues.append("RESOURCE_PROFILE_LIMITS_MISSING_OR_INVALID")
            profile_limits = {}
    if profile is None:
        profile_limits = {}

    m_notice_profile_limit = profile_limits.get("M_NOTICE")
    if profile is not None:
        if not isinstance(m_notice_profile_limit, Mapping):
            issues.append("RESOURCE_PROFILE_M_NOTICE_REQUIRED")
        else:
            m_notice_threshold = m_notice_profile_limit.get("threshold")
            if type(m_notice_threshold) is not int or m_notice_threshold <= 0:
                issues.append("M_NOTICE_PROFILE_THRESHOLD_INVALID")
            if m_notice_profile_limit.get("units") != "bytes":
                issues.append("M_NOTICE_PROFILE_UNITS_NOT_BYTES")

    limit_evidence = evidence.get("resource_limit_evidence")
    if not isinstance(limit_evidence, Mapping) or not limit_evidence:
        issues.append("RESOURCE_LIMIT_EVIDENCE_MISSING_OR_INVALID")
        limit_evidence = {}
    if profile is not None:
        missing_limits = set(profile_limits) - set(limit_evidence)
        extra_limits = set(limit_evidence) - set(profile_limits)
        if missing_limits:
            issues.append(
                "RESOURCE_LIMIT_EVIDENCE_MISSING:"
                + ",".join(sorted(str(value) for value in missing_limits))
            )
        if extra_limits:
            issues.append(
                "RESOURCE_LIMIT_EVIDENCE_UNPROFILED:"
                + ",".join(sorted(str(value) for value in extra_limits))
            )

    required_limit_fields = {
        "limit_id", "threshold", "units", "observed_value",
        "observation_start_ns", "observation_end_ns", "coverage_complete",
        "sample_count", "source_id", "evidence_sha256",
    }
    for limit_id, item in limit_evidence.items():
        if not isinstance(item, Mapping):
            issues.append(f"RESOURCE_LIMIT_EVIDENCE_INVALID:{limit_id}")
            continue
        missing = required_limit_fields - set(item)
        if missing:
            issues.append(
                f"RESOURCE_LIMIT_FIELDS_MISSING:{limit_id}:"
                + ",".join(sorted(missing))
            )
        if item.get("limit_id") != limit_id:
            issues.append(f"RESOURCE_LIMIT_ID_MISMATCH:{limit_id}")
        threshold = item.get("threshold")
        observed = item.get("observed_value")
        valid_threshold = type(threshold) is int or (
            type(threshold) is float and math.isfinite(threshold)
        )
        valid_observed = type(observed) is int or (
            type(observed) is float and math.isfinite(observed)
        )
        if not valid_threshold or not valid_observed:
            issues.append(f"RESOURCE_LIMIT_VALUE_INVALID:{limit_id}")
        else:
            if threshold < 0:
                issues.append(f"RESOURCE_LIMIT_THRESHOLD_NEGATIVE:{limit_id}")
            if observed < 0:
                issues.append(f"RESOURCE_LIMIT_VALUE_NEGATIVE:{limit_id}")
            elif observed > threshold:
                issues.append(f"RESOURCE_LIMIT_EXCEEDED:{limit_id}")
        if not isinstance(item.get("units"), str) or not item.get("units"):
            issues.append(f"RESOURCE_LIMIT_UNITS_INVALID:{limit_id}")
        if type(item.get("coverage_complete")) is not bool or item.get("coverage_complete") is not True:
            issues.append(f"RESOURCE_LIMIT_COVERAGE_INCOMPLETE:{limit_id}")
        if (
            type(item.get("sample_count")) is not int
            or item.get("sample_count") < 1
        ):
            issues.append(f"RESOURCE_LIMIT_SAMPLE_COUNT_INVALID:{limit_id}")
        if not isinstance(item.get("source_id"), str) or not item.get("source_id").strip():
            issues.append(f"RESOURCE_LIMIT_SOURCE_INVALID:{limit_id}")
        digest = item.get("evidence_sha256")
        if not isinstance(digest, str) or not SHA256_RE.fullmatch(digest):
            issues.append(f"RESOURCE_LIMIT_EVIDENCE_SHA256_INVALID:{limit_id}")
        if (
            start_ns is None or end_ns is None
            or item.get("observation_start_ns") != start_ns
            or item.get("observation_end_ns") != end_ns
        ):
            issues.append(f"RESOURCE_LIMIT_INTERVAL_INCOMPLETE:{limit_id}")
        if profile is not None and isinstance(profile_limits.get(limit_id), Mapping):
            expected_limit = profile_limits[limit_id]
            if threshold != expected_limit.get("threshold"):
                issues.append(f"RESOURCE_LIMIT_THRESHOLD_MISMATCH:{limit_id}")
            if item.get("units") != expected_limit.get("units"):
                issues.append(f"RESOURCE_LIMIT_PROFILE_UNITS_MISMATCH:{limit_id}")

    memory_closeout = evidence.get("memory_closeout")
    if not isinstance(memory_closeout, Mapping):
        issues.append("RESOURCE_MEMORY_CLOSEOUT_MISSING_OR_INVALID")
        memory_closeout = {}
    pid_route_record = memory_closeout.get("pid_reporting_exception_closure")
    pid_route = pid_route_record.get("route") if isinstance(pid_route_record, Mapping) else None
    for section, schema in _MEMORY_CLOSEOUT_SCHEMA.items():
        item = memory_closeout.get(section)
        if not isinstance(item, Mapping):
            issues.append(f"MEMORY_CLOSEOUT_FIELD_MISSING:{section}")
            continue
        required = set(schema["common"])
        route = item.get("route") if section == "pid_reporting_exception_closure" else None
        if section == "pid_reporting_exception_closure":
            if route == "PATH_A":
                required.update(schema["path_a"])
            elif route == "PATH_B":
                required.update(schema["path_b"])
            else:
                issues.append("MEMORY_CLOSEOUT_PID_ROUTE_INVALID")
                required.update(schema["path_a"])
                required.update(schema["path_b"])
        missing = required - set(item)
        if missing:
            issues.append(
                f"MEMORY_CLOSEOUT_FIELDS_MISSING:{section}:"
                + ",".join(sorted(missing))
            )
        if item.get("complete") is not True:
            issues.append(f"MEMORY_CLOSEOUT_INCOMPLETE:{section}")
        digest = item.get("evidence_sha256")
        if not isinstance(digest, str) or not SHA256_RE.fullmatch(digest):
            issues.append(f"MEMORY_CLOSEOUT_EVIDENCE_SHA256_INVALID:{section}")
        for field_name in required:
            if field_name in {
                "complete", "initialized_before_candidate_start",
                "continuously_healthy_through_termination", "correct_job_object_correlation",
                "continuity_complete", "full_interval_covered",
                "transient_crossings_covered", "notifications_drained",
                "final_limit_violation_queries_valid", "accounting_valid",
                "process_membership_valid", "event_correlation_valid",
                "peak_measurement_retained", "peak_measurement_evaluated",
                "current_measurements_retained", "affirmative_no_memory_event",
                "no_m_notice_crossing", "no_m_hard_refusal",
                "no_uncaught_memory_error", "no_guest_commit_exhaustion",
                "no_other_memory_event", "no_peak_counter_discrepancy",
                "telemetry_valid", "full_interval",
                "all_descendant_creation_routes_covered",
                "candidate_work_blocked_until_pid_registration",
                "independent_detector_covers_pid_suppression",
                "transient_crossings_detected",
            } and item.get(field_name) is not True:
                issues.append(f"MEMORY_CLOSEOUT_CONDITION_FALSE:{section}:{field_name}")
        if section in ("monitoring_continuity", "peak_current_memory_measurements"):
            if (
                start_ns is None or end_ns is None
                or item.get("interval_start_ns") != start_ns
                or item.get("interval_end_ns") != end_ns
            ):
                issues.append(f"MEMORY_CLOSEOUT_INTERVAL_MISMATCH:{section}")
        if section == "full_interval_detector_coverage":
            if item.get("coverage_route") not in ("PATH_A", "PATH_B"):
                issues.append("MEMORY_CLOSEOUT_DETECTOR_ROUTE_INVALID")
            if pid_route in ("PATH_A", "PATH_B") and item.get("coverage_route") != pid_route:
                issues.append("MEMORY_CLOSEOUT_DETECTOR_ROUTE_MISMATCH")
        if section == "peak_current_memory_measurements":
            for field_name in ("source", "job_object_handle_correlation", "units", "scope", "lifecycle_reset_state"):
                if not isinstance(item.get(field_name), str) or not item.get(field_name).strip():
                    issues.append(f"MEMORY_CLOSEOUT_MEASUREMENT_FIELD_INVALID:{field_name}")
            if item.get("units") != "bytes":
                issues.append("MEMORY_CLOSEOUT_MEMORY_UNITS_NOT_BYTES")
            for field_name in ("peak_value", "current_value"):
                value = item.get(field_name)
                if type(value) is not int or value < 0:
                    issues.append(f"MEMORY_CLOSEOUT_MEASUREMENT_VALUE_INVALID:{field_name}")

    memory_measurements = memory_closeout.get("peak_current_memory_measurements")
    m_notice_evidence = limit_evidence.get("M_NOTICE")
    if profile is not None:
        if not isinstance(m_notice_evidence, Mapping):
            issues.append("M_NOTICE_LIMIT_EVIDENCE_MISSING")
        else:
            if m_notice_evidence.get("units") != "bytes":
                issues.append("M_NOTICE_LIMIT_UNITS_NOT_BYTES")
            m_notice_reading = m_notice_evidence.get("observed_value")
            if type(m_notice_reading) is not int or m_notice_reading < 0:
                issues.append("M_NOTICE_LIMIT_READING_INVALID")
            if (
                isinstance(m_notice_profile_limit, Mapping)
                and m_notice_evidence.get("threshold") != m_notice_profile_limit.get("threshold")
            ):
                issues.append("M_NOTICE_LIMIT_THRESHOLD_MISMATCH")

        if isinstance(memory_measurements, Mapping):
            peak_value = memory_measurements.get("peak_value")
            current_value = memory_measurements.get("current_value")
            if type(peak_value) is int and type(current_value) is int:
                if current_value > peak_value:
                    issues.append("MEMORY_CURRENT_ABOVE_PEAK")
                if isinstance(m_notice_profile_limit, Mapping):
                    m_notice_threshold = m_notice_profile_limit.get("threshold")
                    if type(m_notice_threshold) is int and peak_value >= m_notice_threshold:
                        issues.append("MEMORY_PEAK_AT_OR_ABOVE_M_NOTICE")
                if (
                    isinstance(m_notice_evidence, Mapping)
                    and type(m_notice_evidence.get("observed_value")) is int
                    and m_notice_evidence.get("observed_value") != peak_value
                ):
                    issues.append("M_NOTICE_READING_PEAK_MISMATCH")

    terminal = evidence.get("terminal_closeout")
    if not isinstance(terminal, Mapping):
        issues.append("RESOURCE_TERMINAL_CLOSEOUT_MISSING_OR_INVALID")
    else:
        required_terminal = {
            "candidate_child_process_instance", "candidate_job_object_instance",
            "attempt_id", "execution_boundary_id", "child_exit_state",
            "candidate_execution_returned", "end_monotonic_ns", "closeout_sha256",
        }
        missing = required_terminal - set(terminal)
        if missing:
            issues.append("RESOURCE_TERMINAL_CLOSEOUT_FIELDS_MISSING:" + ",".join(sorted(missing)))
        bindings = (
            ("candidate_child_process_instance", "candidate_child_process_instance"),
            ("candidate_job_object_instance", "candidate_job_object_instance"),
            ("attempt_id", "terminal_attempt_id"),
            ("execution_boundary_id", "execution_boundary_id"),
            ("child_exit_state", "child_exit_state"),
            ("candidate_execution_returned", "candidate_execution_returned"),
        )
        for terminal_key, result_key in bindings:
            if terminal.get(terminal_key) != evidence.get(result_key):
                issues.append(f"RESOURCE_TERMINAL_CLOSEOUT_BINDING_MISMATCH:{terminal_key}")
        if terminal.get("child_exit_state") != "NORMAL":
            issues.append("RESOURCE_TERMINAL_CHILD_EXIT_NOT_NORMAL")
        if terminal.get("candidate_execution_returned") is not True:
            issues.append("RESOURCE_TERMINAL_RETURN_NOT_CONFIRMED")
        if end_ns is None or terminal.get("end_monotonic_ns") != end_ns:
            issues.append("RESOURCE_TERMINAL_INTERVAL_END_MISMATCH")
        digest = terminal.get("closeout_sha256")
        if not isinstance(digest, str) or not SHA256_RE.fullmatch(digest):
            issues.append("RESOURCE_TERMINAL_CLOSEOUT_SHA256_INVALID")

    return issues



def _result_evidence_issues(
    record: Mapping[str, Any], *, require_boundary_coverage: bool
) -> list[str]:
    """Validate the structural shape of an exact-return/result receipt.

    This does not authenticate signatures or prove the supervisor's evidence
    path. It prevents a PASS or result-based adjudication from being represented
    by only a status label and a Y bit.
    """
    evidence = record.get("result_evidence")
    if not isinstance(evidence, Mapping):
        return ["RESULT_EVIDENCE_MISSING"]
    required = {
        "receipt_sha256", "worker_envelope_sha256", "oracle_sha256",
        "source_sha256", "candidate_source_sha256", "input_sha256", "runtime_build_sha256",
        "adapter_build_sha256", "worker_build_sha256",
        "candidate_child_process_instance", "candidate_job_object_instance",
        "candidate_interpreter_identity", "terminal_attempt_id", "event_id",
        "event_sequence", "event_monotonic_timestamp_ns", "return_value",
        "execution_boundary_id", "return_type_identity", "candidate_execution_returned",
        "child_exit_state", "oracle_value",
    }
    issues: list[str] = []
    missing = required - set(evidence)
    if missing:
        issues.append("RESULT_EVIDENCE_FIELDS_MISSING:" + ",".join(sorted(missing)))
    for key in (
        "receipt_sha256", "worker_envelope_sha256", "oracle_sha256",
        "source_sha256", "candidate_source_sha256", "input_sha256", "runtime_build_sha256",
        "adapter_build_sha256", "worker_build_sha256",
    ):
        value = evidence.get(key)
        if not isinstance(value, str) or not SHA256_RE.fullmatch(value):
            issues.append(f"RESULT_EVIDENCE_{key.upper()}_INVALID")
    for key in (
        "candidate_child_process_instance", "candidate_job_object_instance",
        "candidate_interpreter_identity", "terminal_attempt_id", "event_id",
        "execution_boundary_id",
    ):
        if not isinstance(evidence.get(key), str) or not evidence.get(key):
            issues.append(f"RESULT_EVIDENCE_{key.upper()}_INVALID")
    if type(evidence.get("event_sequence")) is not int or evidence["event_sequence"] < 1:
        issues.append("RESULT_EVIDENCE_EVENT_SEQUENCE_INVALID")
    if (
        type(evidence.get("event_monotonic_timestamp_ns")) is not int
        or evidence["event_monotonic_timestamp_ns"] < 0
    ):
        issues.append("RESULT_EVIDENCE_EVENT_TIMESTAMP_INVALID")
    if evidence.get("candidate_execution_returned") is not True:
        issues.append("CANDIDATE_RETURN_NOT_CONFIRMED")
    if evidence.get("child_exit_state") != "NORMAL":
        issues.append("CANDIDATE_CHILD_EXIT_NOT_NORMAL")
    if type(evidence.get("oracle_value")) is not int:
        issues.append("RESULT_EVIDENCE_ORACLE_VALUE_INVALID")
    if evidence.get("candidate_source_sha256") != evidence.get("source_sha256"):
        issues.append("RESULT_EVIDENCE_CANDIDATE_SOURCE_HASH_BINDING_FAILED")
    return_type = evidence.get("return_type_identity")
    if not isinstance(return_type, str) or not return_type:
        issues.append("RESULT_EVIDENCE_RETURN_TYPE_IDENTITY_INVALID")
    return_value = evidence.get("return_value")
    if return_type == BUILTIN_INT_IDENTITY:
        if type(return_value) is not int:
            issues.append("RESULT_EVIDENCE_EXACT_INT_VALUE_INVALID")
    if require_boundary_coverage:
        if evidence.get("protected_boundary_coverage_complete") is not True:
            issues.append("PROTECTED_BOUNDARY_COVERAGE_INCOMPLETE")
        coverage_hash = evidence.get("boundary_coverage_sha256")
        if not isinstance(coverage_hash, str) or not SHA256_RE.fullmatch(coverage_hash):
            issues.append("BOUNDARY_COVERAGE_HASH_INVALID")
        issues.extend(_protected_exception_coverage_issues(record, evidence))
        for key in ("stdout_capture_complete", "stderr_capture_complete", "writer_handle_audit_complete"):
            if evidence.get(key) is not True:
                issues.append(f"{key.upper()}_NOT_COMPLETE")
        if evidence.get("memory_evidence_disposition") != "VERIFIED_NO_MEMORY_BUDGET_BREACH":
            issues.append("PASS_MEMORY_EVIDENCE_NOT_VERIFIED_CLEAN")
    return issues


def _oracle_conflict_issues(record: Mapping[str, Any]) -> list[str]:
    """Require two independently pinned, conflicting oracle records for UNRESOLVED."""
    evidence = record.get("oracle_conflict_evidence")
    if not isinstance(evidence, Mapping):
        return ["ORACLE_CONFLICT_EVIDENCE_MISSING"]
    required = {
        "canonical_id", "pre_pinned_before_execution",
        "adjudication_record_sha256", "oracle_records",
    }
    issues: list[str] = []
    missing = required - set(evidence)
    if missing:
        issues.append("ORACLE_CONFLICT_FIELDS_MISSING:" + ",".join(sorted(missing)))
    canonical_id = record.get("canonical_id")
    if evidence.get("canonical_id") != canonical_id:
        issues.append("ORACLE_CONFLICT_CANONICAL_ID_MISMATCH")
    if evidence.get("pre_pinned_before_execution") is not True:
        issues.append("ORACLE_CONFLICT_NOT_PREPINNED")
    digest = evidence.get("adjudication_record_sha256")
    if not isinstance(digest, str) or not SHA256_RE.fullmatch(digest):
        issues.append("ORACLE_CONFLICT_ADJUDICATION_HASH_INVALID")
    oracle_records = evidence.get("oracle_records")
    if not isinstance(oracle_records, list) or len(oracle_records) != 2:
        issues.append("ORACLE_CONFLICT_REQUIRES_EXACTLY_TWO_RECORDS")
        return issues

    source_ids: list[str] = []
    answers: list[int] = []
    for index, oracle_record in enumerate(oracle_records):
        if not isinstance(oracle_record, Mapping):
            issues.append(f"ORACLE_CONFLICT_RECORD_{index}_NOT_OBJECT")
            continue
        required_record_fields = {
            "source_id", "canonical_id", "answer_value",
            "oracle_sha256", "pre_pinned_before_execution",
        }
        missing_record_fields = required_record_fields - set(oracle_record)
        if missing_record_fields:
            issues.append(
                f"ORACLE_CONFLICT_RECORD_{index}_FIELDS_MISSING:"
                + ",".join(sorted(missing_record_fields))
            )
        source_id = oracle_record.get("source_id")
        if not isinstance(source_id, str) or not source_id:
            issues.append(f"ORACLE_CONFLICT_RECORD_{index}_SOURCE_ID_INVALID")
        else:
            source_ids.append(source_id)
        if oracle_record.get("canonical_id") != canonical_id:
            issues.append(f"ORACLE_CONFLICT_RECORD_{index}_CANONICAL_ID_MISMATCH")
        answer = oracle_record.get("answer_value")
        if type(answer) is not int:
            issues.append(f"ORACLE_CONFLICT_RECORD_{index}_ANSWER_INVALID")
        else:
            answers.append(answer)
        oracle_hash = oracle_record.get("oracle_sha256")
        if not isinstance(oracle_hash, str) or not SHA256_RE.fullmatch(oracle_hash):
            issues.append(f"ORACLE_CONFLICT_RECORD_{index}_HASH_INVALID")
        if oracle_record.get("pre_pinned_before_execution") is not True:
            issues.append(f"ORACLE_CONFLICT_RECORD_{index}_NOT_PREPINNED")

    if len(source_ids) != len(set(source_ids)):
        issues.append("ORACLE_CONFLICT_SOURCE_IDS_NOT_DISTINCT")
    if len(answers) != len(oracle_records) or len(set(answers)) < 2:
        issues.append("ORACLE_CONFLICT_ANSWERS_NOT_CONFLICTING")
    result_evidence = record.get("result_evidence")
    if isinstance(result_evidence, Mapping):
        candidate_value = result_evidence.get("return_value")
        reported_oracle_value = result_evidence.get("oracle_value")
        if type(candidate_value) is not int or candidate_value not in answers:
            issues.append("ORACLE_CONFLICT_CANDIDATE_VALUE_MATCHES_NEITHER_ORACLE")
        if type(reported_oracle_value) is not int or reported_oracle_value not in answers:
            issues.append("ORACLE_CONFLICT_REPORTED_VALUE_NOT_IN_SOURCE_RECORDS")
    return issues


def _candidate_exception_issues(record: Mapping[str, Any]) -> list[str]:
    evidence = record.get("candidate_exception_evidence")
    if not isinstance(evidence, Mapping):
        return ["CANDIDATE_EXCEPTION_EVIDENCE_MISSING"]
    required = {
        "event_id", "receipt_sha256", "signature_sha256", "runtime_build_sha256",
        "source_sha256", "input_sha256", "candidate_job_object_instance",
        "candidate_child_process_instance", "interpreter_identity",
        "attempt_id", "execution_boundary_id", "execution_boundary_state",
        "execution_phase", "thread_identity", "exception_path_type",
        "capture_dispatch_point", "capture_before_python_hook",
        "native_observer_build_sha256", "protected_capture_attestation_sha256",
        "protected_capture_attestation_signature_sha256", "exception_path_attestation_sha256",
        "capture_signer_public_key_fingerprint",
        "event_sequence", "event_monotonic_timestamp_ns", "exception_type_identity",
    }
    issues: list[str] = []
    missing = required - set(evidence)
    if missing:
        issues.append("CANDIDATE_EXCEPTION_FIELDS_MISSING:" + ",".join(sorted(missing)))
    for key in (
        "receipt_sha256", "signature_sha256", "runtime_build_sha256",
        "source_sha256", "input_sha256", "native_observer_build_sha256",
        "protected_capture_attestation_sha256",
        "protected_capture_attestation_signature_sha256", "exception_path_attestation_sha256",
    ):
        value = evidence.get(key)
        if not isinstance(value, str) or not SHA256_RE.fullmatch(value):
            issues.append(f"CANDIDATE_EXCEPTION_{key.upper()}_INVALID")
    for key in (
        "event_id", "candidate_job_object_instance", "candidate_child_process_instance",
        "interpreter_identity", "attempt_id", "execution_boundary_id", "thread_identity",
        "exception_type_identity", "capture_signer_public_key_fingerprint",
    ):
        if not isinstance(evidence.get(key), str) or not evidence.get(key):
            issues.append(f"CANDIDATE_EXCEPTION_{key.upper()}_INVALID")
    if evidence.get("execution_boundary_state") != "OPEN":
        issues.append("CANDIDATE_EXCEPTION_BOUNDARY_NOT_OPEN")
    if evidence.get("execution_phase") not in ("CANDIDATE_MODULE_LOAD", "CANDIDATE_ENTRYPOINT"):
        issues.append("CANDIDATE_EXCEPTION_PHASE_INVALID")
    allowed_exception_paths = {
        "DIRECT_INVOCATION", "MODULE_IMPORT", "TRACE_PROFILE_HOOK",
        "FINALIZER_DEL", "THREADING_THREAD", "LOW_LEVEL_THREAD", "ATEXIT",
    }
    if evidence.get("exception_path_type") not in allowed_exception_paths:
        issues.append("CANDIDATE_EXCEPTION_PATH_TYPE_INVALID")
    if evidence.get("capture_dispatch_point") not in PROTECTED_CAPTURE_DISPATCH_POINTS:
        issues.append("CANDIDATE_EXCEPTION_CAPTURE_DISPATCH_POINT_INVALID")
    if evidence.get("capture_before_python_hook") is not True:
        issues.append("CANDIDATE_EXCEPTION_CAPTURE_NOT_BEFORE_HOOK")
    if type(evidence.get("event_sequence")) is not int or evidence["event_sequence"] < 1:
        issues.append("CANDIDATE_EXCEPTION_EVENT_SEQUENCE_INVALID")
    if (
        type(evidence.get("event_monotonic_timestamp_ns")) is not int
        or evidence["event_monotonic_timestamp_ns"] < 0
    ):
        issues.append("CANDIDATE_EXCEPTION_EVENT_TIMESTAMP_INVALID")
    return issues


def _candidate_crash_issues(record: Mapping[str, Any]) -> list[str]:
    evidence = record.get("candidate_crash_evidence")
    if not isinstance(evidence, Mapping):
        return ["CANDIDATE_CRASH_EVIDENCE_MISSING"]
    required = {
        "event_id", "evidence_sha256", "source_sha256", "input_sha256",
        "runtime_build_sha256", "candidate_job_object_instance",
        "candidate_child_process_instance", "attempt_id", "execution_boundary_id",
        "event_sequence", "event_monotonic_timestamp_ns", "exit_code", "termination_source",
    }
    issues: list[str] = []
    missing = required - set(evidence)
    if missing:
        issues.append("CANDIDATE_CRASH_FIELDS_MISSING:" + ",".join(sorted(missing)))
    for key in ("evidence_sha256", "source_sha256", "input_sha256", "runtime_build_sha256"):
        digest = evidence.get(key)
        if not isinstance(digest, str) or not SHA256_RE.fullmatch(digest):
            issues.append(f"CANDIDATE_CRASH_{key.upper()}_INVALID")
    for key in (
        "event_id", "candidate_job_object_instance", "candidate_child_process_instance",
        "attempt_id", "execution_boundary_id", "termination_source",
    ):
        if not isinstance(evidence.get(key), str) or not evidence.get(key):
            issues.append(f"CANDIDATE_CRASH_{key.upper()}_INVALID")
    if type(evidence.get("event_sequence")) is not int or evidence["event_sequence"] < 1:
        issues.append("CANDIDATE_CRASH_EVENT_SEQUENCE_INVALID")
    if (
        type(evidence.get("event_monotonic_timestamp_ns")) is not int
        or evidence["event_monotonic_timestamp_ns"] < 0
    ):
        issues.append("CANDIDATE_CRASH_EVENT_TIMESTAMP_INVALID")
    if type(evidence.get("exit_code")) is not int or evidence.get("exit_code") == 0:
        issues.append("CANDIDATE_CRASH_EXIT_CODE_INVALID")
    return issues


def _concurrent_nested_event(
    event_record: Mapping[str, Any], cause_code: str
) -> Mapping[str, Any] | None:
    """Return the exact nested receipt representing one concurrent event."""
    if cause_code in RESOURCE_CAUSES:
        nested = event_record.get("resource_evidence")
    elif cause_code in ("WRONG_RESULT", "INVALID_RETURN_TYPE"):
        nested = event_record.get("result_evidence")
    elif cause_code == "CANDIDATE_EXCEPTION":
        nested = event_record.get("candidate_exception_evidence")
    elif cause_code == "CANDIDATE_CRASH":
        nested = event_record.get("candidate_crash_evidence")
    elif cause_code == "UNCAUGHT_MEMORY_ERROR":
        memory = event_record.get("uncaught_memory_error_evidence")
        nested = memory.get("exception_receipt") if isinstance(memory, Mapping) else None
    else:
        nested = None
    return nested if isinstance(nested, Mapping) else None


def _concurrent_event_binding_issues(
    wrapper: Mapping[str, Any],
    event_record: Mapping[str, Any],
    cause_code: str,
) -> tuple[list[str], dict[str, Any] | None]:
    """Bind a concurrent-event wrapper to its own exact nested evidence receipt."""
    nested = _concurrent_nested_event(event_record, cause_code)
    if nested is None:
        return ["CONCURRENT_EVENT_NESTED_RECEIPT_MISSING"], None

    issues: list[str] = []
    if cause_code in ("WRONG_RESULT", "INVALID_RETURN_TYPE", "CANDIDATE_EXCEPTION"):
        # These cause-specific schemas identify the signed/worker receipt by
        # receipt_sha256. An unrelated evidence_sha256 alias must not shadow it.
        nested_digest = nested.get("receipt_sha256")
        if "evidence_sha256" in nested:
            issues.append("CONCURRENT_EVENT_NESTED_DIGEST_ALIAS_PRESENT")
    else:
        nested_digest = nested.get("evidence_sha256")
        if "receipt_sha256" in nested:
            issues.append("CONCURRENT_EVENT_NESTED_DIGEST_ALIAS_PRESENT")
    attempt_key = "terminal_attempt_id" if cause_code in ("WRONG_RESULT", "INVALID_RETURN_TYPE") else "attempt_id"
    identity_pairs = (
        ("event_id", "event_id"),
        ("evidence_sha256", None),
        ("execution_boundary_id", "execution_boundary_id"),
        ("event_sequence", "event_sequence"),
        ("event_monotonic_timestamp_ns", "event_monotonic_timestamp_ns"),
        ("attempt_id", attempt_key),
        ("candidate_child_process_instance", "candidate_child_process_instance"),
        ("candidate_job_object_instance", "candidate_job_object_instance"),
        ("candidate_source_sha256", None),
        ("input_sha256", "input_sha256"),
    )
    for wrapper_key, nested_key in identity_pairs:
        if wrapper_key == "evidence_sha256":
            expected = nested_digest
        elif wrapper_key == "candidate_source_sha256":
            expected = nested.get("candidate_source_sha256")
            if expected is None:
                expected = nested.get("source_sha256")
        else:
            expected = nested.get(nested_key)
        actual = wrapper.get(wrapper_key)
        if actual != expected:
            issues.append(f"CONCURRENT_EVENT_{wrapper_key.upper()}_BINDING_FAILED")

    for key in (
        "event_sequence", "event_monotonic_timestamp_ns",
        "candidate_child_process_instance", "candidate_job_object_instance",
        "candidate_source_sha256", "input_sha256",
        "attempt_id", "execution_boundary_id", "event_id",
    ):
        if key not in wrapper:
            issues.append(f"CONCURRENT_EVENT_WRAPPER_{key.upper()}_MISSING")

    if not isinstance(wrapper.get("evidence_sha256"), str) or not SHA256_RE.fullmatch(wrapper.get("evidence_sha256", "")):
        issues.append("CONCURRENT_EVENT_WRAPPER_EVIDENCE_SHA256_INVALID")
    if type(wrapper.get("event_sequence")) is not int or wrapper.get("event_sequence", 0) < 1:
        issues.append("CONCURRENT_EVENT_WRAPPER_SEQUENCE_INVALID")
    if (
        type(wrapper.get("event_monotonic_timestamp_ns")) is not int
        or wrapper.get("event_monotonic_timestamp_ns", -1) < 0
    ):
        issues.append("CONCURRENT_EVENT_WRAPPER_TIMESTAMP_INVALID")

    nested_source_hash = nested.get("candidate_source_sha256")
    if nested_source_hash is None:
        nested_source_hash = nested.get("source_sha256")
    identity = {
        "event_id": nested.get("event_id"),
        "evidence_sha256": nested_digest,
        "execution_boundary_id": nested.get("execution_boundary_id"),
        "event_sequence": nested.get("event_sequence"),
        "event_monotonic_timestamp_ns": nested.get("event_monotonic_timestamp_ns"),
        "attempt_id": nested.get(attempt_key),
        "candidate_child_process_instance": nested.get("candidate_child_process_instance"),
        "candidate_job_object_instance": nested.get("candidate_job_object_instance"),
        "candidate_source_sha256": nested_source_hash,
        "input_sha256": nested.get("input_sha256"),
        "runtime_build_sha256": nested.get("runtime_build_sha256"),
        "candidate_interpreter_identity": (
            nested.get("candidate_interpreter_identity")
            if nested.get("candidate_interpreter_identity") is not None
            else nested.get("interpreter_identity")
        ),
    }
    return issues, identity


def _concurrent_ordering_evidence_issues(
    record: Mapping[str, Any],
    event_identities: Sequence[Mapping[str, Any]],
) -> list[str]:
    """Require a tied earliest observation time to justify MULTIPLE_SIMULTANEOUS_CAUSES.

    The sequence field identifies append order in the host ledger. It must be
    unique, but it does not replace the event-observation timestamp when the
    ledger may append an observed event after its occurrence. Equal earliest
    monotonic observation timestamps therefore remain unresolved at the
    declared nanosecond resolution.
    """
    issues: list[str] = []
    if len(event_identities) < 2:
        return ["MULTIPLE_CAUSES_ORDERING_REQUIRES_TWO_EVENTS"]

    event_ids = [item.get("event_id") for item in event_identities]
    sequences = [item.get("event_sequence") for item in event_identities]
    timestamps = [item.get("event_monotonic_timestamp_ns") for item in event_identities]
    if any(not isinstance(value, str) or not value for value in event_ids):
        issues.append("MULTIPLE_CAUSES_ORDERING_EVENT_ID_INVALID")
    if any(type(value) is not int or value < 1 for value in sequences):
        issues.append("MULTIPLE_CAUSES_ORDERING_SEQUENCE_INVALID")
    elif len(sequences) != len(set(sequences)):
        issues.append("MULTIPLE_CAUSES_EVENT_SEQUENCES_NOT_DISTINCT")
    if any(type(value) is not int or value < 0 for value in timestamps):
        issues.append("MULTIPLE_CAUSES_ORDERING_TIMESTAMP_INVALID")
    if issues:
        return issues

    ledger_ordered = sorted(
        event_identities, key=lambda identity: identity["event_sequence"]
    )
    if any(
        later["event_monotonic_timestamp_ns"] < earlier["event_monotonic_timestamp_ns"]
        for earlier, later in zip(ledger_ordered, ledger_ordered[1:])
    ):
        issues.append("MULTIPLE_CAUSES_LEDGER_TIMESTAMP_REGRESSION")
        return issues

    earliest_timestamp = min(timestamps)
    earliest_ids = sorted(
        identity["event_id"]
        for identity in event_identities
        if identity["event_monotonic_timestamp_ns"] == earliest_timestamp
    )
    if len(earliest_ids) < 2:
        issues.append("MULTIPLE_CAUSES_ORDERING_RESOLVABLE")
        return issues

    evidence = record.get("event_ordering_evidence")
    if not isinstance(evidence, Mapping):
        return ["MULTIPLE_CAUSES_ORDERING_PROOF_MISSING"]
    expected_proof_fields = {
        "method", "event_ids", "event_sequences",
        "event_monotonic_timestamps_ns", "earliest_timestamp_ns",
        "earliest_event_ids", "evidence_sha256",
    }
    if set(evidence) != expected_proof_fields:
        issues.append("MULTIPLE_CAUSES_ORDERING_PROOF_FIELDS_INVALID")
    expected_event_ids = sorted(event_ids)
    expected_sequences = {
        identity["event_id"]: identity["event_sequence"]
        for identity in event_identities
    }
    expected_timestamps = {
        identity["event_id"]: identity["event_monotonic_timestamp_ns"]
        for identity in event_identities
    }
    if evidence.get("method") != "TIED_EARLIEST_MONOTONIC_TIMESTAMP":
        issues.append("MULTIPLE_CAUSES_ORDERING_METHOD_INVALID")

    reported_event_ids = evidence.get("event_ids")
    if (
        not isinstance(reported_event_ids, list)
        or any(not isinstance(value, str) for value in reported_event_ids)
        or reported_event_ids != expected_event_ids
    ):
        issues.append("MULTIPLE_CAUSES_ORDERING_EVENT_SET_MISMATCH")

    reported_sequences = evidence.get("event_sequences")
    if not isinstance(reported_sequences, Mapping):
        issues.append("MULTIPLE_CAUSES_ORDERING_SEQUENCES_NOT_OBJECT")
    else:
        if set(reported_sequences) != set(expected_sequences):
            issues.append("MULTIPLE_CAUSES_ORDERING_SEQUENCES_MISMATCH")
        elif any(
            type(reported_sequences[event_id]) is not int
            or reported_sequences[event_id] != expected_sequences[event_id]
            for event_id in expected_sequences
        ):
            issues.append("MULTIPLE_CAUSES_ORDERING_SEQUENCES_MISMATCH")

    reported_timestamps = evidence.get("event_monotonic_timestamps_ns")
    if not isinstance(reported_timestamps, Mapping):
        issues.append("MULTIPLE_CAUSES_ORDERING_TIMESTAMPS_NOT_OBJECT")
    else:
        if set(reported_timestamps) != set(expected_timestamps):
            issues.append("MULTIPLE_CAUSES_ORDERING_TIMESTAMPS_MISMATCH")
        elif any(
            type(reported_timestamps[event_id]) is not int
            or reported_timestamps[event_id] != expected_timestamps[event_id]
            for event_id in expected_timestamps
        ):
            issues.append("MULTIPLE_CAUSES_ORDERING_TIMESTAMPS_MISMATCH")

    reported_earliest_timestamp = evidence.get("earliest_timestamp_ns")
    if (
        type(reported_earliest_timestamp) is not int
        or reported_earliest_timestamp != earliest_timestamp
    ):
        issues.append("MULTIPLE_CAUSES_ORDERING_EARLIEST_TIMESTAMP_MISMATCH")

    reported_earliest_ids = evidence.get("earliest_event_ids")
    if (
        not isinstance(reported_earliest_ids, list)
        or any(not isinstance(value, str) for value in reported_earliest_ids)
        or reported_earliest_ids != earliest_ids
    ):
        issues.append("MULTIPLE_CAUSES_ORDERING_EARLIEST_EVENT_SET_MISMATCH")
    digest = evidence.get("evidence_sha256")
    if not isinstance(digest, str) or not SHA256_RE.fullmatch(digest):
        issues.append("MULTIPLE_CAUSES_ORDERING_PROOF_DIGEST_INVALID")
    if digest != record.get("event_ordering_evidence_sha256"):
        issues.append("MULTIPLE_CAUSES_ORDERING_PROOF_DIGEST_BINDING_FAILED")

    proof_payload = {
        key: evidence.get(key)
        for key in (
            "method", "event_ids", "event_sequences",
            "event_monotonic_timestamps_ns", "earliest_timestamp_ns",
            "earliest_event_ids",
        )
    }
    try:
        proof_canonical_json = _canonical_json(proof_payload)
    except (TypeError, ValueError):
        issues.append("MULTIPLE_CAUSES_ORDERING_PROOF_NOT_CANONICAL_JSON")
    else:
        calculated_digest = hashlib.sha256(
            proof_canonical_json.encode("utf-8")
        ).hexdigest()
        if digest != calculated_digest:
            issues.append("MULTIPLE_CAUSES_ORDERING_PROOF_CONTENT_HASH_MISMATCH")
    return issues


def validate_status_record(record: Mapping[str, Any]) -> tuple[Issue, ...]:
    """Check one already-adjudicated canonical row's status/Y/evidence structure."""
    if not isinstance(record, Mapping):
        return (Issue("OUTCOME_RECORD_NOT_OBJECT", None, None, "Outcome row must be an object."),)

    version_id = record.get("version_id") if isinstance(record.get("version_id"), str) else None
    canonical_id = record.get("canonical_id") if isinstance(record.get("canonical_id"), str) else None
    status = record.get("status")
    y_value = record.get("y_value")
    cause = record.get("cause_code")
    issues: list[Issue] = []

    if not version_id:
        issues.append(Issue("MISSING_VERSION_ID", None, canonical_id, "version_id is required."))
    if not canonical_id:
        issues.append(Issue("MISSING_CANONICAL_ID", version_id, None, "canonical_id is required."))

    ledger_sha = record.get("attempt_ledger_sha256")
    if not isinstance(ledger_sha, str) or not SHA256_RE.fullmatch(ledger_sha):
        issues.append(Issue(
            "ATTEMPT_LEDGER_HASH_INVALID", version_id, canonical_id,
            "Every canonical outcome must reference its preserved raw attempt ledger by SHA-256."
        ))
    for key in ("attempt_count", "attempt_limit"):
        value = record.get(key)
        if type(value) is not int or value < 1:
            issues.append(Issue(
                "ATTEMPT_ACCOUNTING_INVALID", version_id, canonical_id,
                f"Every canonical outcome requires positive exact-integer {key}."
            ))
    if type(record.get("attempt_count")) is int and type(record.get("attempt_limit")) is int:
        if record["attempt_count"] > record["attempt_limit"]:
            issues.append(Issue(
                "ATTEMPTS_EXCEED_LIMIT", version_id, canonical_id,
                "Attempt count cannot exceed the frozen attempt limit."
            ))

    if not isinstance(status, str) or status not in VALID_STATUSES:
        issues.append(Issue(
            "INVALID_CANONICAL_STATUS", version_id, canonical_id,
            "Status must be PASS, FAIL, UNRESOLVED, or NOT_OBSERVED; raw infrastructure events must first be adjudicated."
        ))
        return tuple(issues)

    if status == PASS:
        for code in _resource_pass_evidence_issues(record.get("result_evidence")):
            issues.append(Issue(
                code, version_id, canonical_id,
                "PASS requires an adopted frozen resource profile, complete per-limit evidence, all six Stage 2 v3 §8.C memory-closeout conditions, and a consistent terminal closeout."
            ))
        if type(y_value) is not int or y_value != 1:
            issues.append(Issue("PASS_Y_MUST_EQUAL_1", version_id, canonical_id, "PASS requires exact integer y_value=1."))
        if cause not in (None, ""):
            issues.append(Issue("PASS_MUST_NOT_HAVE_FAIL_CAUSE", version_id, canonical_id, "PASS cannot carry a failure cause."))
        for code in _result_evidence_issues(record, require_boundary_coverage=True):
            issues.append(Issue(code, version_id, canonical_id,
                                "PASS requires an exact matching return receipt and complete protected execution-boundary evidence."))
        result = record.get("result_evidence")
        if isinstance(result, Mapping):
            if (
                result.get("return_type_identity") != BUILTIN_INT_IDENTITY
                or type(result.get("return_value")) is not int
                or type(result.get("oracle_value")) is not int
                or result.get("return_value") != result.get("oracle_value")
            ):
                issues.append(Issue("PASS_RETURN_DOES_NOT_MATCH_ORACLE", version_id, canonical_id,
                                    "PASS requires an exact built-in integer return equal to the verified oracle value."))
    elif status == FAIL:
        if type(y_value) is not int or y_value != 0:
            issues.append(Issue("FAIL_Y_MUST_EQUAL_0", version_id, canonical_id, "FAIL requires exact integer y_value=0."))
        if not isinstance(cause, str) or cause not in FAIL_CAUSES:
            issues.append(Issue("FAIL_CAUSE_INVALID", version_id, canonical_id, "FAIL requires a recognized frozen cause code."))
        elif cause in RESOURCE_CAUSES:
            for code in _resource_evidence_issues(record):
                issues.append(Issue(code, version_id, canonical_id,
                                    "Resource FAIL requires structurally complete direct candidate-attributable telemetry evidence."))
        elif cause in ("WRONG_RESULT", "INVALID_RETURN_TYPE"):
            for code in _result_evidence_issues(record, require_boundary_coverage=False):
                issues.append(Issue(code, version_id, canonical_id,
                                    "Result-based FAIL requires a preserved exact worker result receipt and verified oracle reference."))
            result = record.get("result_evidence")
            if isinstance(result, Mapping):
                return_type = result.get("return_type_identity")
                return_value = result.get("return_value")
                oracle_value = result.get("oracle_value")
                if cause == "WRONG_RESULT":
                    if return_type != BUILTIN_INT_IDENTITY:
                        issues.append(Issue("WRONG_RESULT_RETURN_TYPE_NOT_EXACT_INT", version_id, canonical_id,
                                            "WRONG_RESULT requires an exact built-in integer return."))
                    if type(return_value) is not int or type(oracle_value) is not int or return_value == oracle_value:
                        issues.append(Issue("WRONG_RESULT_VALUES_NOT_DIFFERENT_EXACT_INTS", version_id, canonical_id,
                                            "WRONG_RESULT requires exact integer candidate/oracle values that differ."))
                elif cause == "INVALID_RETURN_TYPE" and return_type == BUILTIN_INT_IDENTITY:
                    issues.append(Issue("INVALID_RETURN_TYPE_RECEIPT_CLAIMS_EXACT_INT", version_id, canonical_id,
                                        "INVALID_RETURN_TYPE requires a non-built-in-int return identity."))
        elif cause == "CANDIDATE_EXCEPTION":
            for code in _candidate_exception_issues(record):
                issues.append(Issue(code, version_id, canonical_id,
                                    "Candidate exception FAIL requires an authenticated boundary-scoped exception receipt."))
        elif cause == "CANDIDATE_CRASH":
            for code in _candidate_crash_issues(record):
                issues.append(Issue(code, version_id, canonical_id,
                                    "Candidate crash FAIL requires process-instance and termination evidence."))
        elif cause == "UNCAUGHT_MEMORY_ERROR":
            if record.get("memory_evidence_disposition") != "VERIFIED_HARD_LIMIT":
                issues.append(Issue(
                    "UNCAUGHT_MEMORY_ERROR_M_HARD_DISPOSITION_MISSING", version_id, canonical_id,
                    "UNCAUGHT_MEMORY_ERROR is valid only with VERIFIED_HARD_LIMIT; a verified M_notice crossing has primary cause MEMORY_NOTICE_LIMIT."
                ))
            for code in _uncaught_memory_error_issues(record):
                issues.append(Issue(code, version_id, canonical_id,
                                    "Special MemoryError cause requires exact built-in type identity and same-child/attempt/boundary M_hard causal evidence."))
        elif cause == "MULTIPLE_SIMULTANEOUS_CAUSES":
            concurrent = record.get("concurrent_events")
            event_ids: list[str] = []
            event_identities: list[dict[str, Any]] = []
            composition_invalid = (
                not isinstance(concurrent, list) or len(concurrent) < 2
            )
            if record.get("event_ordering_disposition") != "UNRESOLVED":
                composition_invalid = True
                issues.append(Issue(
                    "MULTIPLE_CAUSES_ORDERING_NOT_UNRESOLVED", version_id, canonical_id,
                    "MULTIPLE_SIMULTANEOUS_CAUSES requires an unresolved earliest-event adjudication."
                ))
            ordering_hash = record.get("event_ordering_evidence_sha256")
            if not isinstance(ordering_hash, str) or not SHA256_RE.fullmatch(ordering_hash):
                composition_invalid = True
                issues.append(Issue(
                    "MULTIPLE_CAUSES_ORDERING_EVIDENCE_INVALID", version_id, canonical_id,
                    "Unresolved event ordering requires a preserved evidence digest."
                ))
            common_context: tuple[Any, ...] | None = None
            if isinstance(concurrent, list):
                for event in concurrent:
                    if not isinstance(event, Mapping):
                        composition_invalid = True
                        continue
                    event_code = event.get("cause_code")
                    if (
                        not isinstance(event_code, str)
                        or event_code not in (FAIL_CAUSES - {"MULTIPLE_SIMULTANEOUS_CAUSES"})
                    ):
                        composition_invalid = True
                        continue

                    unknown_wrapper_fields = set(event) - CONCURRENT_EVENT_WRAPPER_KEYS
                    if unknown_wrapper_fields:
                        composition_invalid = True
                        issues.append(Issue(
                            "CONCURRENT_EVENT_WRAPPER_FIELDS_UNRECOGNIZED",
                            version_id, canonical_id,
                            "Concurrent-event wrappers may not override parent outcome identity or unapproved adjudication fields: "
                            + ",".join(sorted(unknown_wrapper_fields))
                        ))
                    present_evidence_fields = set(event) & CONCURRENT_EVENT_EVIDENCE_KEYS
                    expected_evidence_fields = CONCURRENT_EVENT_EVIDENCE_KEYS_BY_CAUSE.get(event_code, set())
                    unexpected_evidence_fields = present_evidence_fields - expected_evidence_fields
                    if unexpected_evidence_fields:
                        composition_invalid = True
                        issues.append(Issue(
                            "CONCURRENT_EVENT_EVIDENCE_FIELDS_UNEXPECTED",
                            version_id, canonical_id,
                            f"Cause {event_code} cannot carry unrelated nested evidence objects: "
                            + ",".join(sorted(unexpected_evidence_fields))
                        ))

                    # A wrapper supplies only the event's nested evidence and
                    # event identity. Parent version/canonical/ledger/attempt
                    # accounting remain authoritative and cannot be replaced
                    # by wrapper keys.
                    event_record = dict(record)
                    # Never inherit one event's evidence from the parent
                    # aggregate (or another cause slot). Every concurrent
                    # event must carry its own cause-specific nested receipt.
                    for evidence_key in CONCURRENT_EVENT_EVIDENCE_KEYS:
                        event_record.pop(evidence_key, None)
                    for evidence_key in CONCURRENT_EVENT_EVIDENCE_KEYS:
                        if evidence_key in event:
                            event_record[evidence_key] = event[evidence_key]
                    event_record["version_id"] = record.get("version_id")
                    event_record["canonical_id"] = record.get("canonical_id")
                    event_record["attempt_ledger_sha256"] = record.get("attempt_ledger_sha256")
                    event_record["attempt_count"] = record.get("attempt_count")
                    event_record["attempt_limit"] = record.get("attempt_limit")
                    event_record["status"] = FAIL
                    event_record["y_value"] = 0
                    event_record["cause_code"] = event_code
                    event_record.pop("concurrent_events", None)

                    # Validate each event through its ordinary single-cause
                    # path, then bind the outer event wrapper to that exact
                    # nested receipt. These are separate, non-substitutable checks.
                    event_issues = validate_status_record(event_record)
                    event_issues = [
                        item for item in event_issues
                        if item.code not in {
                            "MISSING_VERSION_ID", "MISSING_CANONICAL_ID",
                            "ATTEMPT_LEDGER_HASH_INVALID", "ATTEMPT_ACCOUNTING_INVALID",
                            "ATTEMPTS_EXCEED_LIMIT",
                        }
                    ]
                    binding_issues, identity = _concurrent_event_binding_issues(
                        event, event_record, event_code
                    )
                    if binding_issues:
                        composition_invalid = True
                        event_issues.extend(
                            Issue(code, version_id, canonical_id, "Outer event wrapper does not identify its nested receipt.")
                            for code in binding_issues
                        )
                    if identity is not None:
                        event_id = identity.get("event_id")
                        if isinstance(event_id, str) and event_id:
                            event_ids.append(event_id)
                        else:
                            composition_invalid = True
                        event_identities.append(identity)

                        context = (
                            identity.get("attempt_id"),
                            identity.get("candidate_child_process_instance"),
                            identity.get("candidate_job_object_instance"),
                            identity.get("execution_boundary_id"),
                            identity.get("candidate_source_sha256"),
                            identity.get("input_sha256"),
                            identity.get("runtime_build_sha256"),
                            identity.get("candidate_interpreter_identity"),
                        )
                        if common_context is None:
                            common_context = context
                        else:
                            base_context_mismatch = context[:6] != common_context[:6]
                            runtime_mismatch = (
                                context[6] is not None
                                and common_context[6] is not None
                                and context[6] != common_context[6]
                            )
                            interpreter_mismatch = (
                                context[7] is not None
                                and common_context[7] is not None
                                and context[7] != common_context[7]
                            )
                            if base_context_mismatch or runtime_mismatch or interpreter_mismatch:
                                composition_invalid = True
                                event_issues.append(Issue(
                                    "CONCURRENT_EVENTS_CONTEXT_MISMATCH", version_id, canonical_id,
                                    "Concurrent events must share the same attempt, candidate process, Job Object, execution boundary, source, input, runtime build and (when identified) interpreter. Thread identity may differ."
                                ))
                            if runtime_mismatch:
                                event_issues.append(Issue(
                                    "CONCURRENT_EVENTS_RUNTIME_BUILD_MISMATCH", version_id, canonical_id,
                                    "Concurrent event receipts identify different runtime builds for one candidate invocation."
                                ))
                            if interpreter_mismatch:
                                event_issues.append(Issue(
                                    "CONCURRENT_EVENTS_INTERPRETER_IDENTITY_MISMATCH", version_id, canonical_id,
                                    "Concurrent event receipts identify different Python interpreters for one candidate invocation."
                                ))
                            common_context = tuple(
                                previous if previous is not None else current_value
                                for previous, current_value in zip(common_context, context)
                            )
                    if event_issues:
                        composition_invalid = True
                        for item in event_issues:
                            code = item.code if isinstance(item, Issue) else str(item)
                            message = item.message if isinstance(item, Issue) else "Nested event evidence is invalid."
                            normalized_code = (
                                code if code.startswith("CONCURRENT_EVENT_")
                                else "CONCURRENT_EVENT_" + code
                            )
                            issues.append(Issue(
                                normalized_code,
                                version_id, canonical_id,
                                f"Concurrent event {event_code} is not independently valid: {message}"
                            ))

            if len(event_ids) != len(set(event_ids)):
                composition_invalid = True
                issues.append(Issue(
                    "MULTIPLE_CAUSES_EVENT_IDS_NOT_DISTINCT", version_id, canonical_id,
                    "Each concurrent cause event must map to a unique nested receipt event ID."
                ))
            if len({
                identity.get("event_sequence") for identity in event_identities
            }) != len(event_identities):
                composition_invalid = True
                issues.append(Issue(
                    "MULTIPLE_CAUSES_EVENT_SEQUENCES_NOT_DISTINCT", version_id, canonical_id,
                    "Every event must occupy a unique append-only ledger sequence."
                ))
            event_digests = [identity.get("evidence_sha256") for identity in event_identities]
            if (
                any(not isinstance(digest, str) or not SHA256_RE.fullmatch(digest) for digest in event_digests)
                or len(set(event_digests)) != len(event_digests)
            ):
                composition_invalid = True
                issues.append(Issue(
                    "MULTIPLE_CAUSES_EVENT_EVIDENCE_DIGESTS_NOT_DISTINCT",
                    version_id, canonical_id,
                    "Distinct concurrent events must reference distinct integrity digests for their nested evidence receipts."
                ))

            ordering_issues = _concurrent_ordering_evidence_issues(record, event_identities)
            if ordering_issues:
                composition_invalid = True
                for code in ordering_issues:
                    issues.append(Issue(
                        code, version_id, canonical_id,
                        "The earliest qualifying event is not structurally proven unresolved."
                    ))
            if composition_invalid:
                issues.append(Issue(
                    "MULTIPLE_CAUSES_COMPOSITION_INVALID", version_id, canonical_id,
                    "MULTIPLE_SIMULTANEOUS_CAUSES requires distinct independently valid nested events, exact wrapper bindings, common invocation context, and a tied earliest observation time."
                ))
    elif status == UNRESOLVED:
        if y_value is not None:
            issues.append(Issue("UNRESOLVED_MUST_HAVE_NO_Y", version_id, canonical_id, "UNRESOLVED has no binary Y value."))
        for code in _result_evidence_issues(record, require_boundary_coverage=True):
            issues.append(Issue(code, version_id, canonical_id,
                                "UNRESOLVED requires a valid exact-int candidate result and complete execution evidence."))
        result = record.get("result_evidence")
        if isinstance(result, Mapping) and result.get("return_type_identity") != BUILTIN_INT_IDENTITY:
            issues.append(Issue("UNRESOLVED_RETURN_TYPE_NOT_EXACT_INT", version_id, canonical_id,
                                "UNRESOLVED is allowed only after a valid exact built-in integer candidate return."))
        if cause != "SUPERVISOR_ADJUDICATION_AMBIGUITY":
            issues.append(Issue(
                "UNRESOLVED_CAUSE_NOT_PERMITTED", version_id, canonical_id,
                "Only supervisor/oracle adjudication ambiguity may be UNRESOLVED."
            ))
        digest = record.get("adjudication_evidence_sha256")
        if not isinstance(digest, str) or not SHA256_RE.fullmatch(digest):
            issues.append(Issue(
                "UNRESOLVED_EVIDENCE_MISSING_OR_INVALID", version_id, canonical_id,
                "UNRESOLVED requires a SHA-256 reference to the supervisor adjudication evidence."
            ))
        for code in _oracle_conflict_issues(record):
            issues.append(Issue(
                code, version_id, canonical_id,
                "UNRESOLVED requires two distinct, pre-pinned, integrity-referenced authoritative oracle records that conflict for this canonical identity."
            ))
    elif status == NOT_OBSERVED:
        if y_value is not None:
            issues.append(Issue("NOT_OBSERVED_MUST_HAVE_NO_Y", version_id, canonical_id, "NOT_OBSERVED has no binary Y value."))
        if record.get("infrastructure_phase") not in ("PRE_RELEASE", "POST_RELEASE"):
            issues.append(Issue(
                "NOT_OBSERVED_PHASE_INVALID", version_id, canonical_id,
                "NOT_OBSERVED must retain PRE_RELEASE or POST_RELEASE phase."
            ))
        if not isinstance(record.get("reason_code"), str) or not record.get("reason_code"):
            issues.append(Issue(
                "NOT_OBSERVED_REASON_MISSING", version_id, canonical_id,
                "NOT_OBSERVED must retain its terminal infrastructure/attribution reason."
            ))
    return tuple(issues)


def _canonical_json(value: Any) -> str:
    """Match the accepted B1 identity manifest's compact canonical JSON rule."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _manifest_roster(
    manifest: Mapping[str, Any],
) -> tuple[set[str], set[str], list[Issue]]:
    issues: list[Issue] = []
    if not isinstance(manifest, Mapping) or not isinstance(manifest.get("rows"), list):
        return set(), set(), [Issue("MANIFEST_ROWS_MISSING", None, None, "Manifest must contain a rows array.")]

    rows = manifest["rows"]
    ids: list[str] = []
    paired_ids: set[str] = set()
    all_raw_ids: list[str] = []
    stratum_counts: dict[str, int] = {}
    all_raw_positions: list[int] = []
    reporting_indices: list[int] = []
    oracle_positions: list[int] = []
    canonical_ordinals: list[int] = []
    expected_hash_rule = (
        'C- + SHA256(UTF-8(json.dumps({"amount": amount, "coins": sorted(coins)}, '
        'sort_keys=True, separators=(",", ":"), ensure_ascii=False)))'
    )
    for row in rows:
        if not isinstance(row, Mapping) or not isinstance(row.get("canonical_id"), str):
            issues.append(Issue("MANIFEST_ROW_ID_INVALID", None, None, "Every manifest row requires canonical_id."))
            continue
        canonical_id = row["canonical_id"]
        ids.append(canonical_id)
        raw_ids = row.get("raw_input_ids", [])
        raw_positions = row.get("raw_bank_array_positions_1based", [])
        stratum = row.get("stratum")
        if not isinstance(stratum, str) or not stratum:
            issues.append(Issue("MANIFEST_ROW_STRATUM_INVALID", None, canonical_id, "Every canonical row requires a stratum."))
        else:
            stratum_counts[stratum] = stratum_counts.get(stratum, 0) + 1
        if row.get("rule_id") != stratum:
            issues.append(Issue("MANIFEST_RULE_STRATUM_MISMATCH", None, canonical_id,
                                "Each row's rule_id must equal its recorded H1-H8 stratum."))
        for field_name, accumulator in (
            ("B1_identity_reporting_index", reporting_indices),
            ("oracle_array_position_1based", oracle_positions),
            ("bank_first_canonical_ordinal_1based", canonical_ordinals),
        ):
            value = row.get(field_name)
            if type(value) is not int or not 1 <= value <= 78:
                issues.append(Issue(f"MANIFEST_{field_name.upper()}_INVALID", None, canonical_id,
                                    f"{field_name} must be an exact integer in 1..78."))
            else:
                accumulator.append(value)
        if row.get("oracle_answer_is_binary_label") is not False:
            issues.append(Issue("MANIFEST_ORACLE_ANSWER_MISLABELED_AS_Y", None, canonical_id,
                                "Oracle answers are expected solver outputs, never binary Y labels."))
        oracle_answer = row.get("oracle_answer_integer")
        if type(oracle_answer) is not int or oracle_answer < 0:
            issues.append(Issue("MANIFEST_ORACLE_ANSWER_INVALID", None, canonical_id,
                                "Every oracle answer must be a non-negative exact integer."))

        # Recompute the canonical identity from the actual payload, not only from
        # the manifest's precomputed canonical_id field.
        payload = row.get("canonical_payload")
        if not isinstance(payload, Mapping):
            issues.append(Issue("MANIFEST_CANONICAL_PAYLOAD_MISSING", None, canonical_id,
                                "Every canonical row requires its canonical amount/coins payload."))
        else:
            amount = payload.get("amount")
            coins = payload.get("coins")
            if type(amount) is not int or amount < 0:
                issues.append(Issue("MANIFEST_CANONICAL_AMOUNT_INVALID", None, canonical_id,
                                    "Canonical amount must be a non-negative exact integer."))
            if (
                not isinstance(coins, list)
                or any(type(coin) is not int or coin <= 0 for coin in coins)
                or coins != sorted(coins)
            ):
                issues.append(Issue("MANIFEST_CANONICAL_COINS_INVALID", None, canonical_id,
                                    "Canonical coins must be positive exact integers in sorted order."))
            if type(amount) is int and isinstance(coins, list) and all(type(coin) is int and coin > 0 for coin in coins) and coins == sorted(coins):
                canonical_text = _canonical_json({"amount": amount, "coins": coins})
                payload_sha = hashlib.sha256(canonical_text.encode("utf-8")).hexdigest()
                if payload_sha != canonical_id.removeprefix("C-"):
                    issues.append(Issue("MANIFEST_CANONICAL_ID_PAYLOAD_MISMATCH", None, canonical_id,
                                        "canonical_id does not hash the row's canonical payload."))
                if row.get("canonical_payload_compact_json") != canonical_text:
                    issues.append(Issue("MANIFEST_CANONICAL_JSON_MISMATCH", None, canonical_id,
                                        "Canonical compact JSON does not match the canonical payload."))
                if row.get("canonical_payload_sha256") != payload_sha:
                    issues.append(Issue("MANIFEST_CANONICAL_PAYLOAD_HASH_MISMATCH", None, canonical_id,
                                        "canonical_payload_sha256 does not match the canonical payload."))
                if row.get("amount") != amount or row.get("coins_sorted") != coins:
                    issues.append(Issue("MANIFEST_CANONICAL_DUPLICATE_FIELDS_MISMATCH", None, canonical_id,
                                        "Top-level amount/coins_sorted must match canonical_payload."))
            if row.get("canonical_id_hash_rule") != expected_hash_rule:
                issues.append(Issue("MANIFEST_CANONICAL_HASH_RULE_MISMATCH", None, canonical_id,
                                    "Canonical ID hash rule text differs from the adopted identity definition."))

        if (
            not isinstance(raw_ids, list)
            or not raw_ids
            or any(not isinstance(x, str) or not x for x in raw_ids)
        ):
            issues.append(Issue(
                "MANIFEST_RAW_INPUT_IDS_INVALID", None, canonical_id,
                "raw_input_ids must be a non-empty array of non-empty strings."
            ))
            continue
        if (
            not isinstance(raw_positions, list)
            or len(raw_positions) != len(raw_ids)
            or any(type(position) is not int or not 1 <= position <= 80 for position in raw_positions)
        ):
            issues.append(Issue("MANIFEST_RAW_POSITIONS_INVALID", None, canonical_id,
                                "Raw bank positions must be aligned exact integers in the range 1..80."))
        else:
            all_raw_positions.extend(raw_positions)
            expected_names = [f"H{position:03d}" for position in raw_positions]
            if raw_ids != expected_names:
                issues.append(Issue("MANIFEST_RAW_ID_POSITION_MISMATCH", None, canonical_id,
                                    "Each H-number must match its raw bank array position."))
            if row.get("bank_first_raw_array_position_1based") != min(raw_positions):
                issues.append(Issue("MANIFEST_FIRST_RAW_POSITION_MISMATCH", None, canonical_id,
                                    "First raw position must equal the minimum position in the canonical group."))
        all_raw_ids.extend(raw_ids)
        if row.get("raw_row_count") != len(raw_ids):
            issues.append(Issue("MANIFEST_RAW_ROW_COUNT_MISMATCH", None, canonical_id,
                                "raw_row_count must equal the number of raw_input_ids."))
        raw_hashes = row.get("raw_record_sha256s")
        if (
            not isinstance(raw_hashes, list)
            or len(raw_hashes) != len(raw_ids)
            or any(not isinstance(value, str) or not SHA256_RE.fullmatch(value) for value in raw_hashes)
        ):
            issues.append(Issue("MANIFEST_RAW_RECORD_HASHES_INVALID", None, canonical_id,
                                "Every raw presentation requires an aligned raw-record SHA-256."))
        if len(raw_ids) == 2:
            paired_ids.add(canonical_id)
            matches = [
                (pair_id, expected_cid, expected_raw)
                for pair_id, (expected_cid, expected_raw) in EXPECTED_H6_PAIRS.items()
                if expected_cid == canonical_id and expected_raw == raw_ids
            ]
            if not matches:
                issues.append(Issue("MANIFEST_UNEXPECTED_PAIRED_IDENTITY", None, canonical_id,
                                    "Only the two pinned H6 canonical identities may have two raw presentations."))
            else:
                pair_id = matches[0][0]
                if stratum != "H6":
                    issues.append(Issue("MANIFEST_H6_PAIR_WRONG_STRATUM", None, canonical_id,
                                        "Both paired canonical identities must remain in H6."))
                if row.get("raw_ordering_roles") != ["original", "permutation"]:
                    issues.append(Issue("MANIFEST_H6_ROLES_MISMATCH", None, canonical_id,
                                        "H6 raw presentation roles must be [original, permutation]."))
                if row.get("pair_ids") != [pair_id]:
                    issues.append(Issue("MANIFEST_H6_PAIR_ID_MISMATCH", None, canonical_id,
                                        "The paired row must carry its exact H6 pair ID."))
        elif len(raw_ids) != 1:
            issues.append(Issue("MANIFEST_RAW_PRESENTATION_COUNT_INVALID", None, canonical_id,
                                "Every identity must have one raw presentation, except the two pinned H6 pairs."))
        elif row.get("raw_ordering_roles") != ["singleton"] or row.get("pair_ids") != []:
            issues.append(Issue("MANIFEST_SINGLETON_METADATA_MISMATCH", None, canonical_id,
                                "Singleton identities must carry singleton role and no pair IDs."))

    if len(ids) != len(set(ids)):
        issues.append(Issue("MANIFEST_DUPLICATE_CANONICAL_IDS", None, None, "Manifest canonical_id values must be unique."))
    if len(rows) != 78 or len(set(ids)) != 78:
        issues.append(Issue("MANIFEST_NOT_FIXED_78", None, None, "B1 v1.7 requires exactly 78 unique canonical identities."))
    expected_raw_ids = {f"H{i:03d}" for i in range(1, 81)}
    if set(all_raw_ids) != expected_raw_ids or len(all_raw_ids) != 80 or len(set(all_raw_ids)) != 80:
        issues.append(Issue("MANIFEST_RAW_ID_SET_MISMATCH", None, None,
                            "The accepted source has exactly H001-H080, each appearing once across 80 raw presentations."))
    if set(all_raw_positions) != set(range(1, 81)) or len(all_raw_positions) != 80:
        issues.append(Issue("MANIFEST_RAW_POSITION_SET_MISMATCH", None, None,
                            "Raw bank positions 1..80 must each appear exactly once."))
    expected_78_positions = set(range(1, 79))
    for label, values in (
        ("REPORTING_INDEX", reporting_indices),
        ("ORACLE_POSITION", oracle_positions),
        ("CANONICAL_ORDINAL", canonical_ordinals),
    ):
        if set(values) != expected_78_positions or len(values) != 78 or len(set(values)) != 78:
            issues.append(Issue(
                f"MANIFEST_{label}_SET_MISMATCH", None, None,
                f"{label} values must each cover the integers 1..78 exactly once."
            ))
    if any(
        row.get("oracle_array_position_1based") != row.get("bank_first_canonical_ordinal_1based")
        for row in rows if isinstance(row, Mapping)
    ):
        issues.append(Issue(
            "MANIFEST_ORACLE_POSITION_CANONICAL_ORDINAL_MISMATCH", None, None,
            "Oracle row position must equal the first canonical occurrence's ordinal."
        ))
    expected_strata = {"H1": 12, "H2": 12, "H3": 8, "H4": 8, "H5": 10, "H6": 8, "H7": 8, "H8": 12}
    if stratum_counts != expected_strata:
        issues.append(Issue("MANIFEST_CANONICAL_STRATUM_COUNTS_MISMATCH", None, None,
                            "Canonical identity counts by H1-H8 differ from the accepted manifest."))

    sorted_id_text = "\n".join(sorted(set(ids))) + "\n"
    actual_digest = hashlib.sha256(sorted_id_text.encode("utf-8")).hexdigest()
    if actual_digest != EXPECTED_CANONICAL_ID_DIGEST:
        issues.append(Issue(
            "MANIFEST_CANONICAL_SET_DIGEST_MISMATCH", None, None,
            "Canonical IDs do not match the accepted B1 78-ID set digest."
        ))

    counts = manifest.get("counts", {})
    if (
        not isinstance(counts, Mapping)
        or counts.get("canonical_ids") != 78
        or counts.get("canonical_groups_pair") != 2
        or counts.get("canonical_groups_singleton") != 76
        or counts.get("raw_bank_records") != 80
        or counts.get("unique_raw_input_ids") != 80
        or counts.get("stratum_canonical_identity_counts") != expected_strata
        or counts.get("stratum_raw_record_counts") != {
            "H1": 12, "H2": 12, "H3": 8, "H4": 8,
            "H5": 10, "H6": 10, "H7": 8, "H8": 12
        }
    ):
        issues.append(Issue(
            "MANIFEST_COUNTS_MISMATCH", None, None,
            "Manifest must report the pinned 80-raw/78-canonical, 76-singleton/2-pair counts and H1-H8 strata counts."
        ))
    if len(paired_ids) != 2:
        issues.append(Issue(
            "MANIFEST_H6_PAIR_COUNT_MISMATCH", None, None,
            "The accepted B1 manifest has exactly two paired canonical identities."
        ))

    h6 = manifest.get("h6_measurement_status", {})
    pair_records = h6.get("pairs", []) if isinstance(h6, Mapping) else []
    observed_pairs = {
        p.get("pair_id"): (p.get("canonical_id"), p.get("raw_input_ids"))
        for p in pair_records if isinstance(p, Mapping)
    }
    if (
        not isinstance(pair_records, list)
        or len(pair_records) != 2
        or len(observed_pairs) != 2
        or observed_pairs != EXPECTED_H6_PAIRS
    ):
        issues.append(Issue(
            "MANIFEST_H6_PAIR_IDENTITIES_MISMATCH", None, None,
            "The H6 pair IDs and raw presentation identities differ from the accepted manifest."
        ))
    if not isinstance(h6, Mapping) or h6.get("status") != "OWNER DECISION REQUIRED / NOT SELECTED":
        issues.append(Issue(
            "MANIFEST_H6_STATUS_NOT_PINNED", None, None,
            "This validator pins the live manifest state in which H6 outcome selection remains unadjudicated."
        ))
    row_by_id = {
        row.get("canonical_id"): row
        for row in rows if isinstance(row, Mapping) and isinstance(row.get("canonical_id"), str)
    }
    for pair in pair_records if isinstance(pair_records, list) else []:
        if not isinstance(pair, Mapping):
            issues.append(Issue("MANIFEST_H6_PAIR_RECORD_NOT_OBJECT", None, None,
                                "Every H6 pair metadata record must be an object."))
            continue
        cid = pair.get("canonical_id")
        row = row_by_id.get(cid)
        if pair.get("roles") != ["original", "permutation"]:
            issues.append(Issue("MANIFEST_H6_PAIR_ROLES_MISMATCH", None, cid if isinstance(cid, str) else None,
                                "H6 pair roles must be exactly [original, permutation]."))
        if row is None:
            issues.append(Issue("MANIFEST_H6_PAIR_ROW_MISSING", None, cid if isinstance(cid, str) else None,
                                "Every H6 pair metadata record must map to a canonical identity row."))
            continue
        if pair.get("amount") != row.get("amount") or pair.get("coins_sorted") != row.get("coins_sorted"):
            issues.append(Issue("MANIFEST_H6_PAIR_PAYLOAD_MISMATCH", None, cid,
                                "H6 pair metadata payload must match the canonical identity row."))
        raw_orders = pair.get("raw_orders")
        sorted_coins = row.get("coins_sorted")
        if (
            not isinstance(raw_orders, list) or len(raw_orders) != 2
            or not isinstance(sorted_coins, list)
            or any(not isinstance(order, list) or sorted(order) != sorted_coins for order in raw_orders)
            or raw_orders[0] == raw_orders[1]
        ):
            issues.append(Issue("MANIFEST_H6_RAW_ORDERS_INVALID", None, cid,
                                "H6 raw orders must be two distinct permutations of the canonical coin multiset."))
    row_pair_ids = {
        row.get("canonical_id"): row.get("raw_input_ids")
        for row in rows if isinstance(row, Mapping) and row.get("canonical_id") in paired_ids
    }
    if any(row_pair_ids.get(cid) != raw_ids for cid, raw_ids in EXPECTED_H6_PAIRS.values()):
        issues.append(Issue(
            "MANIFEST_H6_ROW_MAPPING_MISMATCH", None, None,
            "H6 pair metadata does not agree with the paired canonical rows."
        ))

    return set(ids), paired_ids, issues


def _verified_oracle_mapping_issues(
    manifest: Any,
    verified_oracle_mapping: Mapping[str, Any] | None,
    manifest_bytes: bytes | None,
) -> tuple[list[str], dict[str, int]]:
    """Validate the separate source-verified oracle map and its exact input bindings.

    SHA-256 values establish byte/content identity, not producer authenticity.
    This function checks the mapping's structural and digest bindings; the map
    must be supplied by a successful verify_source_archive() result.
    """
    issues: list[str] = []
    if not isinstance(verified_oracle_mapping, Mapping):
        return ["VERIFIED_ORACLE_MAPPING_MISSING"], {}
    if not isinstance(manifest_bytes, bytes):
        issues.append("VERIFIED_ORACLE_MANIFEST_BYTES_MISSING")
        return issues, {}

    try:
        parsed_manifest = json.loads(manifest_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        issues.append("VERIFIED_ORACLE_MANIFEST_BYTES_INVALID")
        return issues, {}
    if not isinstance(manifest, Mapping) or not isinstance(parsed_manifest, Mapping):
        issues.append("VERIFIED_ORACLE_MANIFEST_OBJECT_INVALID")
        return issues, {}
    if dict(parsed_manifest) != dict(manifest):
        issues.append("VERIFIED_ORACLE_MANIFEST_OBJECT_BYTES_MISMATCH")

    actual_manifest_sha256 = hashlib.sha256(manifest_bytes).hexdigest()
    if actual_manifest_sha256 != EXPECTED_B1_MANIFEST_SHA256:
        issues.append("VERIFIED_ORACLE_MANIFEST_BYTES_NOT_PINNED")
    if verified_oracle_mapping.get("manifest_sha256") != actual_manifest_sha256:
        issues.append("VERIFIED_ORACLE_MANIFEST_DIGEST_MISMATCH")
    if verified_oracle_mapping.get("archive_sha256") != EXPECTED_SOURCE_ARCHIVE_SHA256:
        issues.append("VERIFIED_ORACLE_ARCHIVE_DIGEST_MISMATCH")
    if verified_oracle_mapping.get("oracle_member_sha256") != EXPECTED_HELDOUT_ORACLE_MEMBER_SHA256:
        issues.append("VERIFIED_ORACLE_MEMBER_DIGEST_MISMATCH")

    required_top_level = {
        "schema", "manifest_sha256", "archive_sha256",
        "oracle_member_sha256", "records", "mapping_sha256",
    }
    if set(verified_oracle_mapping) != required_top_level:
        issues.append("VERIFIED_ORACLE_MAPPING_SCHEMA_INVALID")
    if verified_oracle_mapping.get("schema") != "LC518_VERIFIED_ORACLE_MAPPING_V1":
        issues.append("VERIFIED_ORACLE_MAPPING_SCHEMA_INVALID")
    for key in ("manifest_sha256", "archive_sha256", "oracle_member_sha256", "mapping_sha256"):
        value = verified_oracle_mapping.get(key)
        if not isinstance(value, str) or not SHA256_RE.fullmatch(value):
            issues.append(f"VERIFIED_ORACLE_{key.upper()}_INVALID")

    mapping_payload = {
        key: value for key, value in verified_oracle_mapping.items()
        if key != "mapping_sha256"
    }
    try:
        mapping_bytes = json.dumps(
            mapping_payload, sort_keys=True, separators=(",", ":"),
            ensure_ascii=False, allow_nan=False,
        ).encode("utf-8")
        expected_mapping_sha256 = hashlib.sha256(mapping_bytes).hexdigest()
    except (TypeError, ValueError):
        expected_mapping_sha256 = None
    if expected_mapping_sha256 is None or verified_oracle_mapping.get("mapping_sha256") != expected_mapping_sha256:
        issues.append("VERIFIED_ORACLE_MAPPING_DIGEST_MISMATCH")
    if verified_oracle_mapping.get("mapping_sha256") != EXPECTED_VERIFIED_ORACLE_MAPPING_SHA256:
        issues.append("VERIFIED_ORACLE_MAPPING_DIGEST_NOT_PINNED")

    rows = manifest.get("rows") if isinstance(manifest, Mapping) else None
    if not isinstance(rows, list):
        issues.append("VERIFIED_ORACLE_MANIFEST_ROWS_INVALID")
        return issues, {}
    expected_ids = {
        row.get("canonical_id")
        for row in rows
        if isinstance(row, Mapping) and isinstance(row.get("canonical_id"), str)
    }
    records = verified_oracle_mapping.get("records")
    if not isinstance(records, Mapping):
        issues.append("VERIFIED_ORACLE_RECORDS_MISSING_OR_INVALID")
        return issues, {}
    if set(records) != expected_ids:
        issues.append("VERIFIED_ORACLE_CANONICAL_ID_SET_MISMATCH")

    manifest_answers = {
        row.get("canonical_id"): row.get("oracle_answer_integer")
        for row in rows if isinstance(row, Mapping)
    }
    verified_answers: dict[str, int] = {}
    required_record_keys = {
        "canonical_id", "answer", "source_input_ids",
        "source_record_sha256s", "canonical_payload_sha256",
        "oracle_record_sha256",
    }
    for canonical_id, item in records.items():
        if not isinstance(canonical_id, str) or not isinstance(item, Mapping):
            issues.append("VERIFIED_ORACLE_RECORD_INVALID")
            continue
        if set(item) != required_record_keys:
            issues.append(f"VERIFIED_ORACLE_RECORD_SCHEMA_INVALID:{canonical_id}")
        if item.get("canonical_id") != canonical_id:
            issues.append(f"VERIFIED_ORACLE_RECORD_ID_MISMATCH:{canonical_id}")
        answer = item.get("answer")
        if type(answer) is not int or answer < 0:
            issues.append(f"VERIFIED_ORACLE_ANSWER_INVALID:{canonical_id}")
            continue
        raw_ids = item.get("source_input_ids")
        raw_hashes = item.get("source_record_sha256s")
        if (
            not isinstance(raw_ids, list) or not raw_ids
            or any(not isinstance(value, str) or not value for value in raw_ids)
            or len(raw_ids) != len(set(raw_ids))
        ):
            issues.append(f"VERIFIED_ORACLE_SOURCE_INPUT_IDS_INVALID:{canonical_id}")
        if (
            not isinstance(raw_hashes, list) or not raw_hashes
            or any(not isinstance(value, str) or not SHA256_RE.fullmatch(value) for value in raw_hashes)
            or (isinstance(raw_ids, list) and len(raw_hashes) != len(raw_ids))
        ):
            issues.append(f"VERIFIED_ORACLE_SOURCE_RECORD_HASHES_INVALID:{canonical_id}")
        for key in ("canonical_payload_sha256", "oracle_record_sha256"):
            value = item.get(key)
            if not isinstance(value, str) or not SHA256_RE.fullmatch(value):
                issues.append(f"VERIFIED_ORACLE_{key.upper()}_INVALID:{canonical_id}")
        manifest_answer = manifest_answers.get(canonical_id)
        if type(manifest_answer) is not int or manifest_answer != answer:
            issues.append(f"MANIFEST_ORACLE_ANSWER_MISMATCH_VERIFIED:{canonical_id}")
        verified_answers[canonical_id] = answer

    if issues:
        return issues, {}
    return [], verified_answers


def validate_y_coverage(
    manifest: Mapping[str, Any],
    outcomes_by_version: Mapping[str, Sequence[Mapping[str, Any]]],
    verified_oracle_mapping: Mapping[str, Any] | None = None,
    *,
    manifest_bytes: bytes | None = None,
) -> OutcomeValidation:
    """Validate fixed-78 coverage; deliberately never creates a Y matrix.

    The exact H6 canonical aggregation record is still DRAFT / NOT ADOPTED.
    A manifest containing the two paired presentations therefore hard-fails
    readiness with H6_POLICY_NOT_ADOPTED. This cannot be bypassed by providing
    pre-collapsed H6 rows.
    """
    expected_ids, paired_ids, issues = _manifest_roster(manifest)
    oracle_mapping_issues, verified_oracle_values = _verified_oracle_mapping_issues(
        manifest, verified_oracle_mapping, manifest_bytes
    )
    for code in oracle_mapping_issues:
        issues.append(Issue(
            code, None, None,
            "Y adjudication requires a source-archive-verified oracle mapping bound to the exact manifest bytes and pinned source archive."
        ))
    oracle_mapping_valid = not oracle_mapping_issues
    row_counts: dict[str, int] = {}
    seen_sets: dict[str, set[str]] = {}

    if not isinstance(outcomes_by_version, Mapping) or not outcomes_by_version:
        issues.append(Issue("NO_VERSION_OUTCOMES", None, None, "At least one version outcome table is required."))
        outcomes_by_version = {}

    for version_id in sorted(outcomes_by_version, key=lambda value: str(value)):
        records = outcomes_by_version[version_id]
        if not isinstance(version_id, str) or not version_id:
            issues.append(Issue("VERSION_KEY_INVALID", None, None, "Version keys must be non-empty strings."))
            continue
        if not isinstance(records, Sequence) or isinstance(records, (str, bytes)):
            issues.append(Issue("VERSION_ROWS_NOT_ARRAY", version_id, None, "Each version must map to a sequence of row objects."))
            continue

        row_counts[version_id] = len(records)
        ids: list[str] = []
        incomplete_ids: list[str] = []
        for record in records:
            if not isinstance(record, Mapping):
                issues.append(Issue("OUTCOME_RECORD_NOT_OBJECT", version_id, None, "Outcome row must be an object."))
                continue
            cid = record.get("canonical_id")
            if isinstance(cid, str):
                ids.append(cid)
            if record.get("version_id") != version_id:
                issues.append(Issue(
                    "VERSION_ID_MISMATCH", version_id, cid if isinstance(cid, str) else None,
                    "Row version_id must equal its containing version key."
                ))
            issues.extend(validate_status_record(record))
            expected_oracle = verified_oracle_values.get(cid) if isinstance(cid, str) else None
            result_evidence = record.get("result_evidence")
            if oracle_mapping_valid and isinstance(result_evidence, Mapping):
                expected_oracle_member_sha = verified_oracle_mapping.get("oracle_member_sha256")
                if result_evidence.get("oracle_sha256") != expected_oracle_member_sha:
                    issues.append(Issue(
                        "OUTCOME_ORACLE_ARTIFACT_DIGEST_MISMATCH", version_id,
                        cid if isinstance(cid, str) else None,
                        "The result receipt oracle_sha256 must identify the held-out oracle member used by the verified mapping."
                    ))
            status = record.get("status")
            cause = record.get("cause_code")
            if (
                status == PASS
                or (status == FAIL and cause in {"WRONG_RESULT", "INVALID_RETURN_TYPE"})
            ):
                result_evidence = record.get("result_evidence")
                if isinstance(result_evidence, Mapping) and type(expected_oracle) is int:
                    if result_evidence.get("oracle_value") != expected_oracle:
                        issues.append(Issue(
                            "OUTCOME_ORACLE_VALUE_MISMATCH", version_id,
                            cid if isinstance(cid, str) else None,
                            "Result-based PASS/FAIL must compare against the independently source-verified oracle answer for this canonical_id."
                        ))
            elif status == UNRESOLVED:
                conflict = record.get("oracle_conflict_evidence")
                result_evidence = record.get("result_evidence")
                if isinstance(conflict, Mapping) and isinstance(conflict.get("oracle_records"), list):
                    conflict_answers = {
                        item.get("answer_value")
                        for item in conflict["oracle_records"]
                        if isinstance(item, Mapping) and type(item.get("answer_value")) is int
                    }
                    if type(expected_oracle) is int and expected_oracle not in conflict_answers:
                        issues.append(Issue(
                            "UNRESOLVED_ORACLE_CONFLICT_NOT_ANCHORED_TO_MANIFEST",
                            version_id, cid if isinstance(cid, str) else None,
                            "At least one pre-pinned conflicting oracle record must match the independently source-verified archive answer."
                        ))
                    if (
                        isinstance(result_evidence, Mapping)
                        and type(result_evidence.get("oracle_value")) is int
                        and result_evidence.get("oracle_value") not in conflict_answers
                    ):
                        issues.append(Issue(
                            "UNRESOLVED_RESULT_ORACLE_VALUE_NOT_IN_CONFLICT",
                            version_id, cid if isinstance(cid, str) else None,
                            "The result receipt's oracle value must be one of the two conflicting authoritative answers."
                        ))
            if record.get("status") in (UNRESOLVED, NOT_OBSERVED):
                incomplete_ids.append(cid if isinstance(cid, str) else "<missing-canonical-id>")

        for cid in incomplete_ids:
            issues.append(Issue(
                "Y_VECTOR_INCOMPLETE", version_id, cid,
                "UNRESOLVED or NOT_OBSERVED makes the fixed 78-row binary vector incomplete."
            ))
        if len(ids) != len(set(ids)):
            issues.append(Issue(
                "DUPLICATE_CANONICAL_OUTCOME", version_id, None,
                "Each canonical identity may appear exactly once per version."
            ))
        identity_set = set(ids)
        seen_sets[version_id] = identity_set
        for cid in sorted(expected_ids - identity_set):
            issues.append(Issue("CANONICAL_OUTCOME_MISSING", version_id, cid, "Required canonical identity is absent."))
        for cid in sorted(identity_set - expected_ids):
            issues.append(Issue("CANONICAL_OUTCOME_EXTRA", version_id, cid, "Identity is not in the accepted 78-ID manifest."))
        if len(records) != 78:
            issues.append(Issue(
                "VERSION_NOT_78_ROWS", version_id, None,
                "Every scored version requires exactly 78 canonical rows."
            ))
        for cid in sorted(paired_ids & identity_set):
            issues.append(Issue(
                "H6_POLICY_NOT_ADOPTED", version_id, cid,
                "H6 paired-presentation aggregation is DRAFT / NOT ADOPTED; full-78 readiness is blocked."
            ))

    if seen_sets:
        common = set.intersection(*seen_sets.values())
        if any(identity_set != common for identity_set in seen_sets.values()):
            issues.append(Issue(
                "COMMON_SCORED_SET_MISMATCH", None, None,
                "All versions must contain the identical 78 canonical identity set."
            ))
        common_count = len(common)
    else:
        common_count = 0

    issue_codes = {issue.code for issue in issues}
    if paired_ids and "H6_POLICY_NOT_ADOPTED" not in issue_codes:
        issues.append(Issue(
            "H6_POLICY_NOT_ADOPTED", None, None,
            "Manifest contains paired raw presentations but adopted aggregation is unavailable."
        ))

    ready = not issues and len(expected_ids) == 78 and common_count == 78
    return OutcomeValidation(
        analysis_ready=ready,
        issues=tuple(issues),
        version_row_counts=row_counts,
        common_identity_count=common_count,
        h6_pair_count=len(paired_ids),
    )
