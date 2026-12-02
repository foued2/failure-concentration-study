"""Fail-closed response ledger for the 30-call LC518 Stage 1 screen.

No network requests are made here. The caller supplies the HTTP result and exact
response bytes. Every attempt is preserved before any status decision is made.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any


ATTEMPT_ID_RE = re.compile(r"LC518-[0-9]{3}\Z")
TOKEN_FIELDS = (
    "promptTokenCount",
    "candidatesTokenCount",
    "thoughtsTokenCount",
    "totalTokenCount",
)
NONCOMPLETION_REASONS = {"MAX_TOKENS", "SAFETY", "RECITATION"}


class CollectionStop(RuntimeError):
    """The generation sequence cannot safely continue."""


def _object_bytes(raw_body: bytes) -> dict[str, Any] | None:
    try:
        value = json.loads(raw_body)
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None
    return value if isinstance(value, dict) else None


def _token_audit(document: dict[str, Any] | None) -> dict[str, Any]:
    usage = document.get("usageMetadata") if document else None
    if not isinstance(usage, dict):
        usage = {}
    return {
        "usage_metadata_present": bool(usage),
        "usage_metadata": usage,
        "token_counts": {field: usage.get(field) for field in TOKEN_FIELDS},
        "thoughts_token_count_present": "thoughtsTokenCount" in usage,
    }


def count_valid_completed_responses(records: list[dict[str, Any]]) -> int:
    """Count complete, version-consistent model responses usable for AST screening."""
    accepted_versions = {
        "PINNED_BY_LC518_CALL_001",
        "MATCHES_LC518_CALL_001",
    }
    return sum(
        record.get("response_status") == "SUCCESS_STOP"
        and record.get("version_disposition") in accepted_versions
        and record.get("candidate_count") == 1
        and record.get("candidate_text_nonempty") is True
        for record in records
    )


class GenerationVersionLedger:
    """Pin modelVersion on LC518 call 001 and stop on unverifiable drift."""

    def __init__(self, raw_root: Path) -> None:
        self.raw_root = raw_root
        self.raw_root.mkdir(parents=True, exist_ok=True)
        self.records: list[dict[str, Any]] = []
        self.attempt_ids: set[str] = set()
        self.pinned_model_version: str | None = None
        self.stopped = False
        self.stop_reason: str | None = None

    def record(
        self,
        attempt_id: str,
        http_status: int | None,
        raw_body: bytes,
        *,
        transport_error: str | None = None,
        started_at_utc: str | None = None,
        completed_at_utc: str | None = None,
    ) -> dict[str, Any]:
        if self.stopped:
            raise CollectionStop(f"collection already stopped: {self.stop_reason}")
        if not isinstance(attempt_id, str) or not ATTEMPT_ID_RE.fullmatch(attempt_id):
            raise ValueError("attempt_id must use LC518-NNN format")
        if attempt_id in self.attempt_ids:
            raise ValueError("attempt_id must be unique")
        if http_status is not None and (type(http_status) is not int or not 100 <= http_status <= 599):
            raise ValueError("http_status must be null or an integer HTTP status")
        if not isinstance(raw_body, bytes):
            raise ValueError("raw_body must be bytes")
        if transport_error is not None and not isinstance(transport_error, str):
            raise ValueError("transport_error must be a string or null")
        if not self.records and attempt_id != "LC518-001":
            raise ValueError("the first LC518 request must be LC518-001")

        raw_name = f"{attempt_id}.response.bin"
        raw_path = self.raw_root / raw_name
        with raw_path.open("xb") as response_file:
            response_file.write(raw_body)
        self.attempt_ids.add(attempt_id)

        record: dict[str, Any] = {
            "attempt_id": attempt_id,
            "started_at_utc": started_at_utc,
            "completed_at_utc": completed_at_utc,
            "http_status": http_status,
            "transport_error": transport_error,
            "raw_response_file": raw_name,
            "raw_response_bytes": len(raw_body),
            "raw_response_sha256": hashlib.sha256(raw_body).hexdigest(),
            "modelVersion": None,
            "responseId": None,
            "finishReason": None,
            "prompt_block_reason": None,
            "api_error": None,
            "response_status": None,
            "version_disposition": "NOT_CHECKED",
            "candidate_count": 0,
            "visible_text_part_count": 0,
            "candidate_text_nonempty": False,
            **_token_audit(None),
        }

        if transport_error is not None:
            record["response_status"] = "TRANSPORT_ERROR"
            self.records.append(record)
            self._stop(f"{attempt_id} transport failure; collection aborted")

        if http_status is None:
            record["response_status"] = "MISSING_HTTP_AND_TRANSPORT_STATUS"
            self.records.append(record)
            self._stop("attempt has neither an HTTP status nor a transport error")

        if not 200 <= http_status < 300:
            error_document = _object_bytes(raw_body)
            record["api_error"] = error_document.get("error") if error_document else None
            record["response_status"] = "HTTP_ERROR"
            record["version_disposition"] = "NO_VERSION_IN_HTTP_ERROR"
            self.records.append(record)
            self._stop(f"{attempt_id} returned HTTP {http_status}; collection stopped")

        document = _object_bytes(raw_body)
        if document is None:
            record["response_status"] = "INVALID_SUCCESS_RESPONSE_JSON"
            self.records.append(record)
            self._stop("successful HTTP response was not a JSON object")

        record.update(_token_audit(document))
        record["responseId"] = document.get("responseId")
        error = document.get("error")
        if error is not None:
            record["api_error"] = error

        candidates = document.get("candidates")
        candidate_list = candidates if isinstance(candidates, list) else []
        record["candidate_count"] = len(candidate_list)
        candidate = candidate_list[0] if len(candidate_list) == 1 else None
        visible_text: list[str] = []
        if isinstance(candidate, dict):
            record["finishReason"] = candidate.get("finishReason")
            content = candidate.get("content")
            parts = content.get("parts") if isinstance(content, dict) else None
            if isinstance(parts, list):
                visible_text = [
                    part.get("text") for part in parts
                    if isinstance(part, dict)
                    and part.get("thought") is not True
                    and isinstance(part.get("text"), str)
                ]
        record["visible_text_part_count"] = len(visible_text)
        record["candidate_text_nonempty"] = (
            len(visible_text) == 1 and bool(visible_text[0].strip())
        )
        prompt_feedback = document.get("promptFeedback")
        if isinstance(prompt_feedback, dict):
            record["prompt_block_reason"] = prompt_feedback.get("blockReason")

        version = document.get("modelVersion")
        if not isinstance(version, str) or not version.strip():
            record["response_status"] = "MISSING_MODEL_VERSION"
            record["version_disposition"] = "STOP_MISSING_MODEL_VERSION"
            self.records.append(record)
            self._stop("successful LC518 response omitted modelVersion")

        record["modelVersion"] = version
        if self.pinned_model_version is None:
            if attempt_id != "LC518-001":
                record["response_status"] = "VERSION_NOT_PINNED_BY_FIRST_CALL"
                record["version_disposition"] = "STOP_FIRST_CALL_DID_NOT_PIN"
                self.records.append(record)
                self._stop("LC518-001 did not pin modelVersion")
            self.pinned_model_version = version
            record["version_disposition"] = "PINNED_BY_LC518_CALL_001"
        elif version != self.pinned_model_version:
            record["response_status"] = "MODEL_VERSION_DRIFT"
            record["version_disposition"] = "STOP_VERSION_CHANGED"
            self.records.append(record)
            self._stop(
                f"served modelVersion changed from {self.pinned_model_version!r} to {version!r}"
            )
        else:
            record["version_disposition"] = "MATCHES_LC518_CALL_001"

        if error is not None:
            record["response_status"] = "API_ERROR_IN_SUCCESS_HTTP_RESPONSE"
            self.records.append(record)
            self._stop(f"{attempt_id} returned an API error in a success HTTP response")
        elif record["finishReason"] == "STOP":
            if record["candidate_count"] == 1 and record["candidate_text_nonempty"]:
                record["response_status"] = "SUCCESS_STOP"
            else:
                record["response_status"] = "INVALID_CANDIDATE_CONTENT"
        elif record["finishReason"] in NONCOMPLETION_REASONS:
            record["response_status"] = "NONCOMPLETION_FINISH_REASON"
        elif record["finishReason"] is None:
            record["response_status"] = "MISSING_FINISH_REASON"
        else:
            record["response_status"] = "OTHER_FINISH_REASON"

        self.records.append(record)
        return record

    def _stop(self, reason: str) -> None:
        self.stopped = True
        self.stop_reason = reason
        raise CollectionStop(reason)


def run_self_tests() -> list[str]:
    stable = json.dumps({
        "modelVersion": "gemini-3.5-flash-lite-test-1",
        "responseId": "fixture-response-1",
        "candidates": [{"finishReason": "STOP", "content": {"parts": [{"text": "ok"}]}}],
        "usageMetadata": {
            "promptTokenCount": 11, "candidatesTokenCount": 3,
            "thoughtsTokenCount": 7, "totalTokenCount": 21
        }
    }).encode()
    versions = ("MAX_TOKENS", "SAFETY", "RECITATION")
    with TemporaryDirectory(prefix="lc518-response-ledger-") as temp:
        ledger = GenerationVersionLedger(Path(temp) / "raw")
        first = ledger.record("LC518-001", 200, stable)
        assert first["version_disposition"] == "PINNED_BY_LC518_CALL_001"
        assert first["finishReason"] == "STOP"
        assert first["token_counts"]["thoughtsTokenCount"] == 7
        assert (ledger.raw_root / first["raw_response_file"]).read_bytes() == stable
        for index, reason in enumerate(versions, start=2):
            raw = json.dumps({
                "modelVersion": "gemini-3.5-flash-lite-test-1",
                "candidates": [{"finishReason": reason, "content": {"parts": []}}],
                "usageMetadata": {"thoughtsTokenCount": 2}
            }).encode()
            row = ledger.record(f"LC518-{index:03d}", 200, raw)
            assert row["response_status"] == "NONCOMPLETION_FINISH_REASON"
            assert row["finishReason"] == reason
            assert row["token_counts"]["thoughtsTokenCount"] == 2
            assert (ledger.raw_root / row["raw_response_file"]).read_bytes() == raw

    with TemporaryDirectory(prefix="lc518-response-drift-") as temp:
        ledger = GenerationVersionLedger(Path(temp) / "raw")
        ledger.record("LC518-001", 200, stable)
        drift = json.dumps({
            "modelVersion": "gemini-3.5-flash-lite-test-2",
            "candidates": [{"finishReason": "STOP", "content": {"parts": [{"text": "x"}]}}]
        }).encode()
        try:
            ledger.record("LC518-002", 200, drift)
        except CollectionStop:
            pass
        else:
            raise AssertionError("modelVersion drift did not stop collection")
        assert ledger.records[-1]["version_disposition"] == "STOP_VERSION_CHANGED"
        assert ledger.stopped

    with TemporaryDirectory(prefix="lc518-response-http-") as temp:
        ledger = GenerationVersionLedger(Path(temp) / "raw")
        first = ledger.record("LC518-001", 200, stable)
        with_error = json.dumps({"error": {"code": 429, "status": "RESOURCE_EXHAUSTED"}}).encode()
        try:
            ledger.record("LC518-002", 429, with_error)
        except CollectionStop:
            pass
        else:
            raise AssertionError("HTTP 429 after a pinned version did not stop collection")
        assert len(ledger.records) == 2
        assert ledger.records[-1]["response_status"] == "HTTP_ERROR"
        assert ledger.records[-1]["api_error"]["code"] == 429
        assert (ledger.raw_root / "LC518-002.response.bin").read_bytes() == with_error
        assert count_valid_completed_responses(ledger.records) == 1

    return [
        "LC518-001 pins modelVersion and captures finishReason plus thinking-token usage",
        "MAX_TOKENS, SAFETY and RECITATION are preserved as non-completions without retry",
        "modelVersion drift is preserved and stops further collection",
        "HTTP errors after modelVersion pinning are preserved and stop the run immediately",
        "valid completed responses require one nonempty visible candidate text part",
    ]


if __name__ == "__main__":
    print(json.dumps({
        "fixture_tests": run_self_tests(),
        "network_access": "not used; this response-ledger module accepts supplied bytes and has no network client",
    }, indent=2))
