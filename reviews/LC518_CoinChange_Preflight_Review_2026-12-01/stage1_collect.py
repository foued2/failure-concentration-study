"""Execute the frozen 30-request LC518 Stage 1 screen; never execute candidates.

This runner performs generation only. It has no import, exec, subprocess or
Sandbox path for candidate source. Every HTTP/API response is preserved.
There are no retries, replacements, prompt edits or sampling overrides.
"""

from __future__ import annotations

import argparse
import hashlib
import http.client
import json
import os
import socket
import sys
import urllib.error
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from generation_response_audit import CollectionStop, GenerationVersionLedger
from source_identity import audit_submissions


MODEL_ID = "gemini-3.5-flash-lite"
ENDPOINT = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL_ID}:generateContent"
TIMEOUT_SECONDS = 120
ATTEMPT_COUNT = 30
GENERATION_CONFIG = {"thinkingConfig": {"thinkingLevel": "MINIMAL"}}
SCRIPT_DIR = Path(__file__).resolve().parent
PROMPT_PATH = SCRIPT_DIR / "candidate_prompt.txt"
REGIME_PATH = SCRIPT_DIR / "generation-regime-proposal.json"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def write_json(path: Path, value: Any) -> None:
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def classify_minimum_diversity_gate(
    collection_status: str,
    distinct_valid_normalized_asts: int,
) -> str:
    """Evaluate AST diversity only after all 30 requests complete."""
    if type(distinct_valid_normalized_asts) is not int or distinct_valid_normalized_asts < 0:
        raise ValueError("distinct_valid_normalized_asts must be a nonnegative integer")
    if collection_status == "STOPPED":
        return "NOT_EVALUATED_COLLECTION_STOPPED"
    if collection_status != "COMPLETED_30_REQUESTS":
        raise ValueError("collection_status must be STOPPED or COMPLETED_30_REQUESTS")
    if distinct_valid_normalized_asts < 2:
        return "INSUFFICIENT_DIVERSITY"
    return "MINIMUM_SCREEN_CLEAR"


def request_once(request_bytes: bytes, api_key: str) -> tuple[int | None, bytes, str | None]:
    """Make one request and serialize timeout/protocol failures into the ledger."""
    req = urllib.request.Request(
        ENDPOINT,
        data=request_bytes,
        headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
        method="POST",
    )
    http_status: int | None = None
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT_SECONDS) as response:
            http_status = response.status
            return http_status, response.read(), None
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read(), None
    except (TimeoutError, socket.timeout, http.client.HTTPException) as exc:
        return http_status, b"", f"{type(exc).__name__}: {exc}"
    except urllib.error.URLError as exc:
        reason = exc.reason
        return http_status, b"", f"URLError[{type(reason).__name__}]: {reason}"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--execute", action="store_true", help="send the 30 frozen LC518 requests")
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--api-key-env", default="GEMINI_API_KEY")
    args = parser.parse_args()
    if not args.execute:
        parser.error("refusing to send requests without --execute")
    api_key = os.environ.get(args.api_key_env)
    if not api_key:
        parser.error(f"environment variable {args.api_key_env!r} is not set")
    if not PROMPT_PATH.is_file() or not REGIME_PATH.is_file():
        parser.error("candidate_prompt.txt or generation-regime-proposal.json is missing")

    prompt_bytes = PROMPT_PATH.read_bytes()
    prompt = prompt_bytes.decode("utf-8")
    regime_bytes = REGIME_PATH.read_bytes()
    regime = json.loads(regime_bytes)
    if regime.get("model_id") != MODEL_ID or regime.get("generation_config") != GENERATION_CONFIG:
        parser.error("frozen model or generationConfig does not match this runner")
    actual_prompt_sha256 = hashlib.sha256(prompt_bytes).hexdigest()
    if regime.get("prompt_sha256") != actual_prompt_sha256:
        parser.error("candidate_prompt.txt SHA-256 does not match the frozen regime")
    if regime.get("requests") != ATTEMPT_COUNT or regime.get("retries") != 0:
        parser.error("frozen attempt or retry policy mismatch")

    args.output_dir.mkdir(parents=True, exist_ok=False)
    attempts_root = args.output_dir / "attempts"
    attempts_root.mkdir()
    raw_root = args.output_dir / "raw-api-responses"
    ledger = GenerationVersionLedger(raw_root)
    raw_submissions: list[dict[str, Any]] = []
    attempt_summaries: list[dict[str, Any]] = []
    stop_reason: str | None = None

    for index in range(1, ATTEMPT_COUNT + 1):
        attempt_id = f"LC518-{index:03d}"
        attempt_dir = attempts_root / f"attempt-{index:03d}"
        attempt_dir.mkdir()
        request_document = {
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
            "generationConfig": GENERATION_CONFIG,
        }
        request_bytes = json.dumps(
            request_document, separators=(",", ":"), ensure_ascii=False
        ).encode("utf-8")
        (attempt_dir / "request.json").write_bytes(request_bytes)
        started = utc_now()
        http_status, raw_body, transport_error = request_once(request_bytes, api_key)
        completed = utc_now()
        (attempt_dir / "response.body.bin").write_bytes(raw_body)

        try:
            record = ledger.record(
                attempt_id,
                http_status,
                raw_body,
                transport_error=transport_error,
                started_at_utc=started,
                completed_at_utc=completed,
            )
        except CollectionStop as exc:
            record = ledger.records[-1]
            stop_reason = str(exc)

        attempt_document = {
            **record,
            "request_file": "request.json",
            "request_sha256": hashlib.sha256(request_bytes).hexdigest(),
            "response_copy": "response.body.bin",
            "response_copy_sha256": hashlib.sha256(raw_body).hexdigest(),
            "retry_count": 0,
            "replacement_count": 0,
        }
        write_json(attempt_dir / "attempt.json", attempt_document)
        attempt_summaries.append({
            "attempt_id": attempt_id,
            "http_status": http_status,
            "response_status": record.get("response_status"),
            "finishReason": record.get("finishReason"),
            "modelVersion": record.get("modelVersion"),
        })
        raw_submissions.append({"attempt_id": attempt_id, "raw_response": raw_body})
        if stop_reason is not None or ledger.stopped:
            break

    ast_root = args.output_dir / "ast-screen" / "raw-responses"
    ast_report = audit_submissions(raw_submissions, ast_root)
    collection_completed = (
        stop_reason is None
        and not ledger.stopped
        and len(attempt_summaries) == ATTEMPT_COUNT
    )
    collection_status = "COMPLETED_30_REQUESTS" if collection_completed else "STOPPED"
    ast_report["collection_status"] = collection_status
    ast_report["minimum_diversity_gate"] = classify_minimum_diversity_gate(
        collection_status,
        ast_report["distinct_valid_normalized_asts"],
    )
    write_json(args.output_dir / "ast-screen" / "summary.json", ast_report)

    (args.output_dir / "candidate_prompt.txt").write_bytes(prompt_bytes)
    (args.output_dir / "generation-regime-proposal.json").write_bytes(regime_bytes)
    run_manifest = {
        "status": collection_status,
        "stop_reason": stop_reason,
        "model_id": MODEL_ID,
        "endpoint": ENDPOINT,
        "generationConfig": GENERATION_CONFIG,
        "sampling_controls": "temperature, topP and topK omitted; provider defaults",
        "timeout_seconds": TIMEOUT_SECONDS,
        "planned_requests": ATTEMPT_COUNT,
        "actual_requests": len(attempt_summaries),
        "retries": 0,
        "replacements": 0,
        "candidate_execution": False,
        "sandbox_launched": False,
        "bank_inputs_read": False,
        "protected_data_accessed": False,
        "pinned_modelVersion": ledger.pinned_model_version,
        "minimum_diversity_gate": ast_report["minimum_diversity_gate"],
        "attempts": attempt_summaries,
        "candidate_prompt_sha256": hashlib.sha256(prompt_bytes).hexdigest(),
        "generation_regime_sha256": hashlib.sha256(regime_bytes).hexdigest(),
        "completed_at_utc": utc_now(),
    }
    write_json(args.output_dir / "run-manifest.json", run_manifest)

    archive_path = args.output_dir / "stage1-raw-archive.zip"
    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(args.output_dir.rglob("*")):
            if path.is_file() and path != archive_path and path.name != "SHA256SUMS.txt":
                archive.write(path, path.relative_to(args.output_dir).as_posix())

    sum_lines = []
    for path in sorted(args.output_dir.rglob("*")):
        if path.is_file() and path.name != "SHA256SUMS.txt":
            sum_lines.append(f"{sha256_file(path)}  {path.relative_to(args.output_dir).as_posix()}")
    (args.output_dir / "SHA256SUMS.txt").write_text("\n".join(sum_lines) + "\n", encoding="utf-8")

    print(json.dumps({
        "status": run_manifest["status"],
        "actual_requests": run_manifest["actual_requests"],
        "pinned_modelVersion": run_manifest["pinned_modelVersion"],
        "parsed_sources": ast_report["parsed_attempt_count"],
        "distinct_valid_normalized_asts": ast_report["distinct_valid_normalized_asts"],
        "candidate_execution": False,
        "output_dir": str(args.output_dir),
    }, indent=2))
    return 0 if collection_status == "COMPLETED_30_REQUESTS" else 2


if __name__ == "__main__":
    sys.exit(main())
