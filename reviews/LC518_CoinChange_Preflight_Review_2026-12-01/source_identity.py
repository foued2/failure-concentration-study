"""Preserve every raw attempt while grouping only structurally identical ASTs."""

from __future__ import annotations

import ast
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any, Iterable


def _normalized_ast_digest(source_text: str) -> str:
    tree = ast.parse(source_text, mode="exec", type_comments=True)
    if len(tree.body) != 1 or not isinstance(tree.body[0], ast.FunctionDef):
        raise ValueError("response must contain exactly one top-level function")
    function = tree.body[0]
    if function.name != "change" or function.decorator_list:
        raise ValueError("response must define undecorated change function")
    canonical = ast.dump(tree, annotate_fields=True, include_attributes=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _extract_single_candidate_text(raw_response: bytes) -> tuple[str | None, str | None]:
    try:
        document = json.loads(raw_response)
    except (UnicodeDecodeError, ValueError):
        return None, "response is not valid JSON"
    if not isinstance(document, dict):
        return None, "response root is not an object"
    candidates = document.get("candidates")
    if not isinstance(candidates, list) or len(candidates) != 1:
        return None, "response does not contain exactly one candidate"
    candidate = candidates[0]
    if not isinstance(candidate, dict):
        return None, "candidate is not an object"
    finish_reason = candidate.get("finishReason")
    if finish_reason != "STOP":
        return None, f"candidate finishReason is not STOP: {finish_reason!r}"
    content = candidate.get("content")
    parts = content.get("parts") if isinstance(content, dict) else None
    if not isinstance(parts, list):
        return None, "candidate content has no parts array"
    visible_text = [
        part.get("text") for part in parts
        if isinstance(part, dict) and part.get("thought") is not True and isinstance(part.get("text"), str)
    ]
    if len(visible_text) != 1:
        return None, "candidate must contain exactly one non-thought text part"
    return visible_text[0], None


def audit_submissions(submissions: Iterable[dict[str, Any]], raw_root: Path) -> dict[str, Any]:
    """Return one audit row per attempt; group IDs never replace source records."""
    raw_root.mkdir(parents=True, exist_ok=True)
    records: list[dict[str, Any]] = []
    seen_attempt_ids: set[str] = set()
    grouped: dict[str, list[str]] = defaultdict(list)

    for submission in submissions:
        attempt_id = submission.get("attempt_id")
        raw_response = submission.get("raw_response")
        if not isinstance(attempt_id, str) or not attempt_id or attempt_id in seen_attempt_ids:
            raise ValueError("each attempt requires a unique nonempty attempt_id")
        if not re.fullmatch(r"LC518-[0-9]{3}", attempt_id):
            raise ValueError("attempt_id must use LC518-NNN format")
        if not isinstance(raw_response, bytes):
            raise ValueError("raw_response must be preserved as bytes")
        seen_attempt_ids.add(attempt_id)
        raw_name = f"{attempt_id}.response.bin"
        with (raw_root / raw_name).open("xb") as response_file:
            response_file.write(raw_response)
        row: dict[str, Any] = {
            "attempt_id": attempt_id,
            "raw_response_file": raw_name,
            "raw_response_sha256": hashlib.sha256(raw_response).hexdigest(),
            "source_status": "INVALID",
            "source_sha256": None,
            "normalized_ast_sha256": None,
            "parse_error": None,
        }
        source_text, extraction_error = _extract_single_candidate_text(raw_response)
        if extraction_error:
            row["parse_error"] = extraction_error
        elif isinstance(source_text, str):
            row["source_sha256"] = hashlib.sha256(source_text.encode("utf-8")).hexdigest()
            try:
                digest = _normalized_ast_digest(source_text)
            except (SyntaxError, ValueError) as exc:
                row["parse_error"] = exc.msg if isinstance(exc, SyntaxError) else str(exc)
            else:
                row["source_status"] = "PARSED"
                row["normalized_ast_sha256"] = digest
                grouped[digest].append(attempt_id)
        records.append(row)

    groups = [
        {"normalized_ast_sha256": digest, "attempt_ids": attempt_ids, "attempt_count": len(attempt_ids)}
        for digest, attempt_ids in sorted(grouped.items())
    ]
    return {
        "attempt_count": len(records),
        "parsed_attempt_count": sum(row["source_status"] == "PARSED" for row in records),
        "invalid_attempt_count": sum(row["source_status"] == "INVALID" for row in records),
        "distinct_valid_normalized_asts": len(groups),
        "records": records,
        "identical_ast_groups": groups,
        "normalization": "Python ast.dump without source-location attributes; no semantic rewrites",
        "screen_limit": "AST diversity is a necessary minimum screen only; it does not establish fault yield, correctness, or B1 support",
    }


def run_self_tests() -> list[str]:
    code = "def change(amount: int, coins: list[int]) -> int:\n    return amount\n"
    formatted = "# same AST\n\ndef change(amount:int,coins:list[int])->int:\n\treturn amount  # comment\n"
    semantically_equivalent_but_different_ast = (
        "def change(amount: int, coins: list[int]) -> int:\n    return amount + 0\n"
    )
    malformed = "def change(amount: int, coins: list[int]) -> int\n    return amount\n"
    def api_response(text: str, finish_reason: str = "STOP") -> bytes:
        return json.dumps({
            "modelVersion": "fixture-version",
            "candidates": [{"finishReason": finish_reason, "content": {"parts": [{"text": text}]}}]
        }).encode()

    rows = [
        {"attempt_id": "LC518-001", "raw_response": api_response(code)},
        {"attempt_id": "LC518-002", "raw_response": api_response(formatted)},
        {"attempt_id": "LC518-003", "raw_response": api_response(semantically_equivalent_but_different_ast)},
        {"attempt_id": "LC518-004", "raw_response": api_response(malformed)},
        {"attempt_id": "LC518-005", "raw_response": b'{"error":{"code":429}}'},
        {"attempt_id": "LC518-006", "raw_response": api_response(code, "MAX_TOKENS")},
    ]
    with TemporaryDirectory(prefix="lc518-ast-fixture-") as temp_dir:
        raw_root = Path(temp_dir) / "responses"
        result = audit_submissions(rows, raw_root)
        assert result["attempt_count"] == 6 and len(result["records"]) == 6
        assert result["parsed_attempt_count"] == 3 and result["invalid_attempt_count"] == 3
        assert result["distinct_valid_normalized_asts"] == 2
        duplicate_group = next(
            group for group in result["identical_ast_groups"] if "LC518-001" in group["attempt_ids"]
        )
        assert duplicate_group["attempt_ids"] == ["LC518-001", "LC518-002"]
        assert len(list(raw_root.iterdir())) == 6
        assert (raw_root / "LC518-004.response.bin").read_bytes() == api_response(malformed)
        assert (raw_root / "LC518-005.response.bin").read_bytes() == rows[4]["raw_response"]
        assert result["records"][5]["parse_error"].startswith("candidate finishReason is not STOP")
    return [
        "AST-identical formatting/comment variants are grouped; both source records remain",
        "semantically equivalent but structurally different ASTs are not merged",
        "non-STOP finish reasons and malformed/API-error responses cannot become valid ASTs",
        "all raw attempts are preserved and SHA-256 recorded",
    ]

if __name__ == "__main__":
    print(json.dumps({
        "fixture_tests": run_self_tests(),
        "network_requests": 0,
    }, indent=2))
