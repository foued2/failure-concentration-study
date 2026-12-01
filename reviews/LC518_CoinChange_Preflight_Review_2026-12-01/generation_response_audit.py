"""Fixture-only audit helper for preserving Gemini generation model versions.

This module makes no network requests and contains no API credential handling.
It is intended to be called by a future, separately approved collector after
that collector has received each raw HTTP response.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any


ATTEMPT_ID_RE = re.compile(r"[A-Za-z0-9_-]{1,80}\Z")


class CollectionStop(RuntimeError):
    """The response evidence requires the generation sequence to stop."""


class GenerationVersionLedger:
    def __init__(self, raw_root: Path) -> None:
        self.raw_root = raw_root
        self.raw_root.mkdir(parents=True, exist_ok=True)
        self.records: list[dict[str, Any]] = []
        self.attempt_ids: set[str] = set()
        self.pinned_model_version: str | None = None
        self.stopped = False
        self.stop_reason: str | None = None

    def record(self, attempt_id: str, http_status: int, raw_body: bytes) -> dict[str, Any]:
        if self.stopped:
            raise CollectionStop(f"collection already stopped: {self.stop_reason}")
        if not isinstance(attempt_id, str) or not ATTEMPT_ID_RE.fullmatch(attempt_id):
            raise ValueError("attempt_id must be a safe, nonempty identifier")
        if attempt_id in self.attempt_ids:
            raise ValueError("attempt_id must be unique")
        if type(http_status) is not int or not 100 <= http_status <= 599:
            raise ValueError("http_status must be an integer HTTP status")
        if not isinstance(raw_body, bytes):
            raise ValueError("raw_body must be bytes")

        raw_name = f"{attempt_id}.response.bin"
        with (self.raw_root / raw_name).open("xb") as response_file:
            response_file.write(raw_body)
        self.attempt_ids.add(attempt_id)
        record: dict[str, Any] = {
            "attempt_id": attempt_id,
            "http_status": http_status,
            "raw_response_file": raw_name,
            "raw_response_sha256": hashlib.sha256(raw_body).hexdigest(),
            "modelVersion": None,
            "response_status": "HTTP_ERROR" if not 200 <= http_status < 300 else "INVALID_RESPONSE",
            "version_disposition": "NOT_APPLICABLE",
        }

        if 200 <= http_status < 300:
            try:
                document = json.loads(raw_body)
            except (UnicodeDecodeError, json.JSONDecodeError):
                record["response_status"] = "INVALID_JSON"
                record["version_disposition"] = "STOP_INVALID_SUCCESS_RESPONSE"
                self._stop(record, "successful HTTP response was not valid JSON")
            else:
                version = document.get("modelVersion") if isinstance(document, dict) else None
                if not isinstance(version, str) or not version.strip():
                    record["response_status"] = "MISSING_MODEL_VERSION"
                    record["version_disposition"] = "STOP_MISSING_MODEL_VERSION"
                    self._stop(record, "successful generation response omitted modelVersion")
                record["modelVersion"] = version
                if self.pinned_model_version is None:
                    self.pinned_model_version = version
                    record["response_status"] = "SUCCESS"
                    record["version_disposition"] = "PINNED_FIRST_VERSION"
                elif version != self.pinned_model_version:
                    record["response_status"] = "MODEL_VERSION_DRIFT"
                    record["version_disposition"] = "STOP_VERSION_CHANGED"
                    self._stop(record, "served modelVersion changed during collection")
                else:
                    record["response_status"] = "SUCCESS"
                    record["version_disposition"] = "MATCHES_PINNED_VERSION"

        self.records.append(record)
        return record

    def _stop(self, record: dict[str, Any], reason: str) -> None:
        self.records.append(record)
        self.stopped = True
        self.stop_reason = reason
        raise CollectionStop(reason)


def run_self_tests() -> list[str]:
    stable = json.dumps({"modelVersion": "gemini-3.5-flash-lite-test-1", "candidates": []}).encode()
    drift = json.dumps({"modelVersion": "gemini-3.5-flash-lite-test-2", "candidates": []}).encode()
    missing = json.dumps({"candidates": []}).encode()
    rate_error = b'{"error":{"code":429,"status":"RESOURCE_EXHAUSTED"}}'

    with TemporaryDirectory(prefix="lc518-model-version-") as temporary:
        ledger = GenerationVersionLedger(Path(temporary) / "raw")
        first = ledger.record("attempt_01", 200, stable)
        second = ledger.record("attempt_02", 200, stable)
        assert first["modelVersion"] == second["modelVersion"]
        assert second["version_disposition"] == "MATCHES_PINNED_VERSION"
        assert (ledger.raw_root / first["raw_response_file"]).read_bytes() == stable
        assert first["raw_response_sha256"] == hashlib.sha256(stable).hexdigest()

        try:
            ledger.record("attempt_03", 200, drift)
        except CollectionStop:
            pass
        else:
            raise AssertionError("modelVersion drift did not stop collection")
        assert ledger.records[-1]["modelVersion"] == "gemini-3.5-flash-lite-test-2"
        assert ledger.stopped and ledger.stop_reason
        try:
            ledger.record("attempt_04", 200, stable)
        except CollectionStop:
            pass
        else:
            raise AssertionError("collection continued after modelVersion drift")

    with TemporaryDirectory(prefix="lc518-model-version-missing-") as temporary:
        ledger = GenerationVersionLedger(Path(temporary) / "raw")
        try:
            ledger.record("attempt_01", 200, missing)
        except CollectionStop:
            pass
        else:
            raise AssertionError("missing modelVersion did not stop collection")
        assert ledger.records[0]["response_status"] == "MISSING_MODEL_VERSION"
        assert (ledger.raw_root / "attempt_01.response.bin").read_bytes() == missing

    with TemporaryDirectory(prefix="lc518-model-version-http-error-") as temporary:
        ledger = GenerationVersionLedger(Path(temporary) / "raw")
        error = ledger.record("attempt_01", 429, rate_error)
        assert error["response_status"] == "HTTP_ERROR" and error["modelVersion"] is None
        assert (ledger.raw_root / error["raw_response_file"]).read_bytes() == rate_error

    return [
        "modelVersion recorded per successful response with raw bytes preserved",
        "modelVersion drift recorded and collection stops without another attempt",
        "missing modelVersion on successful response fails closed",
        "HTTP error retained as an attempt with no retry or invented modelVersion",
    ]


if __name__ == "__main__":
    print(json.dumps({"fixture_tests": run_self_tests(), "network_requests": 0}, indent=2))