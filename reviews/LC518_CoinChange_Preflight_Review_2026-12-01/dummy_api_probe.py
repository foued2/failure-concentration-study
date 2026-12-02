"""One-shot Gemini API dummy probe; never part of the LC518 candidate population.

Run explicitly with --execute and a new --output-dir. One HTTP request only,
zero retries. The API key is read from an environment variable and never saved.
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
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


MODEL_ID = "gemini-3.5-flash-lite"
ENDPOINT = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL_ID}:generateContent"
TIMEOUT_SECONDS = 120
DUMMY_PROMPT = (
    "Write a Python function add(a, b) that returns the sum of a and b. "
    "Return only the complete function."
)
GENERATION_CONFIG = {"thinkingConfig": {"thinkingLevel": "MINIMAL"}}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def write_json(path: Path, value: Any) -> None:
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def parse_response(raw: bytes, http_status: int | None, transport_error: str | None) -> dict[str, Any]:
    result: dict[str, Any] = {
        "http_status": http_status,
        "transport_error": transport_error,
        "raw_response_sha256": hashlib.sha256(raw).hexdigest(),
        "modelVersion": None,
        "responseId": None,
        "finishReason": None,
        "prompt_block_reason": None,
        "token_counts": {
            "promptTokenCount": None,
            "candidatesTokenCount": None,
            "thoughtsTokenCount": None,
            "totalTokenCount": None,
        },
        "thoughts_token_count_present": False,
        "candidate_text": None,
        "json_valid": False,
    }
    try:
        document = json.loads(raw) if raw else None
    except (UnicodeDecodeError, json.JSONDecodeError):
        document = None
    if isinstance(document, dict):
        result["json_valid"] = True
        result["modelVersion"] = document.get("modelVersion")
        result["responseId"] = document.get("responseId")
        usage = document.get("usageMetadata")
        if isinstance(usage, dict):
            result["token_counts"] = {
                key: usage.get(key) for key in result["token_counts"]
            }
            result["thoughts_token_count_present"] = "thoughtsTokenCount" in usage
            result["usage_metadata"] = usage
        candidates = document.get("candidates")
        if isinstance(candidates, list) and candidates and isinstance(candidates[0], dict):
            candidate = candidates[0]
            result["finishReason"] = candidate.get("finishReason")
            content = candidate.get("content")
            parts = content.get("parts") if isinstance(content, dict) else None
            if isinstance(parts, list):
                visible = [
                    part.get("text") for part in parts
                    if isinstance(part, dict) and part.get("thought") is not True
                    and isinstance(part.get("text"), str)
                ]
                result["candidate_text"] = "\n".join(visible) if visible else None
        feedback = document.get("promptFeedback")
        if isinstance(feedback, dict):
            result["prompt_block_reason"] = feedback.get("blockReason")
        result["api_error"] = document.get("error")
    result["ready"] = (
        http_status is not None and 200 <= http_status < 300
        and transport_error is None and result["json_valid"]
        and isinstance(result["modelVersion"], str) and bool(result["modelVersion"].strip())
        and result["finishReason"] == "STOP"
        and isinstance(result["candidate_text"], str) and bool(result["candidate_text"].strip())
    )
    return result


def request_once(
    request_bytes: bytes, api_key: str
) -> tuple[int | None, bytes, str | None]:
    """Make exactly one request; return transport/protocol failures as data."""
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
        try:
            return exc.code, exc.read(), None
        except OSError as read_exc:
            return exc.code, b"", f"{type(read_exc).__name__}: {read_exc}"
    except (TimeoutError, socket.timeout, http.client.HTTPException) as exc:
        return http_status, b"", f"{type(exc).__name__}: {exc}"
    except urllib.error.URLError as exc:
        reason = exc.reason
        return http_status, b"", f"URLError[{type(reason).__name__}]: {reason}"
    except OSError as exc:
        return http_status, b"", f"{type(exc).__name__}: {exc}"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--execute", action="store_true", help="send exactly one dummy API request")
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--api-key-env", default="GEMINI_API_KEY")
    args = parser.parse_args()
    if not args.execute:
        parser.error("refusing to send a request without --execute")
    api_key = os.environ.get(args.api_key_env)
    if not api_key:
        parser.error(f"environment variable {args.api_key_env!r} is not set")
    args.output_dir.mkdir(parents=True, exist_ok=False)

    request_document = {
        "contents": [{"role": "user", "parts": [{"text": DUMMY_PROMPT}]}],
        "generationConfig": GENERATION_CONFIG,
    }
    request_bytes = json.dumps(request_document, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    (args.output_dir / "request.json").write_bytes(request_bytes)
    started = utc_now()
    req = urllib.request.Request(
        ENDPOINT,
        data=request_bytes,
        headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
        method="POST",
    )
    http_status, raw, transport_error = request_once(request_bytes, api_key)
    completed = utc_now()

    (args.output_dir / "response.body.bin").write_bytes(raw)
    audit = parse_response(raw, http_status, transport_error)
    audit.update({
        "probe_kind": "dummy add(a,b); excluded from LC518 attempts",
        "started_at_utc": started,
        "completed_at_utc": completed,
        "request_sha256": hashlib.sha256(request_bytes).hexdigest(),
        "raw_response_file": "response.body.bin",
        "retry_count": 0,
        "lc518_model_version_pin": False,
    })
    write_json(args.output_dir / "parser-audit.json", audit)
    write_json(args.output_dir / "run.json", {
        "probe_kind": "one-shot dummy API readiness check",
        "model_id": MODEL_ID,
        "endpoint": ENDPOINT,
        "generationConfig": GENERATION_CONFIG,
        "timeout_seconds": TIMEOUT_SECONDS,
        "request_count": 1,
        "retry_count": 0,
        "api_key_saved": False,
        "lc518_attempts_consumed": 0,
        "ready": audit["ready"],
    })
    print(json.dumps({"ready": audit["ready"], "output_dir": str(args.output_dir)}, indent=2))
    return 0 if audit["ready"] else 2


if __name__ == "__main__":
    sys.exit(main())
