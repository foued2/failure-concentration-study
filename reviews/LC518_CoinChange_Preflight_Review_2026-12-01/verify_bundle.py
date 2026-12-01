"""Verify every scratch-bundle SHA-256 entry and top-level JSON file.

Hash comparisons are case-insensitive. A file that matches only after CRLF-to-LF
normalization is reported as a checkout line-ending failure and remains nonzero.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
MANIFEST = ROOT / "SHA256SUMS.txt"


def _inside_root(path: Path) -> bool:
    try:
        path.resolve().relative_to(ROOT.resolve())
    except ValueError:
        return False
    return True


def main() -> int:
    errors: list[str] = []
    verified: list[str] = []
    crlf_normalization_only: list[str] = []
    manifest_entries_checked = 0

    try:
        manifest_lines = MANIFEST.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        manifest_lines = []
        errors.append(f"cannot read SHA256SUMS.txt: {type(exc).__name__}: {exc}")

    for line_number, line in enumerate(manifest_lines, start=1):
        if not line.strip():
            continue
        manifest_entries_checked += 1
        try:
            expected, relative = line.split("  ", 1)
        except ValueError:
            errors.append(f"SHA256SUMS.txt:{line_number}: expected '<sha256><two spaces><relative path>'")
            continue

        if len(expected) != 64 or any(ch not in "0123456789abcdefABCDEF" for ch in expected):
            errors.append(f"SHA256SUMS.txt:{line_number}: invalid SHA-256 digest for {relative!r}")
            continue

        target = ROOT / relative
        if not _inside_root(target):
            errors.append(f"SHA256SUMS.txt:{line_number}: path escapes bundle root: {relative!r}")
            continue
        if not target.is_file():
            errors.append(f"{relative}: manifest file is missing")
            continue

        try:
            raw_bytes = target.read_bytes()
        except OSError as exc:
            errors.append(f"{relative}: cannot read file: {type(exc).__name__}: {exc}")
            continue

        actual = hashlib.sha256(raw_bytes).hexdigest()
        if actual.casefold() == expected.casefold():
            verified.append(relative)
            continue

        lf_bytes = raw_bytes.replace(b"\r\n", b"\n")
        if lf_bytes != raw_bytes and hashlib.sha256(lf_bytes).hexdigest().casefold() == expected.casefold():
            crlf_normalization_only.append(relative)
            errors.append(
                f"{relative}: SHA-256 matches only after CRLF-to-LF normalization; "
                "set core.autocrlf=false and restore the LF working-tree file"
            )
        else:
            errors.append(
                f"{relative}: SHA-256 mismatch; expected {expected}, actual {actual}"
            )

    json_files_checked = 0
    json_files_valid: list[str] = []
    for target in sorted(ROOT.glob("*.json")):
        json_files_checked += 1
        try:
            json.loads(target.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            errors.append(f"{target.name}: invalid or unreadable JSON: {type(exc).__name__}: {exc}")
        else:
            json_files_valid.append(target.name)

    report = {
        "status": "PASS" if not errors else "FAIL",
        "manifest_entries_checked": manifest_entries_checked,
        "manifest_entries_verified": len(verified),
        "crlf_normalization_only": crlf_normalization_only,
        "json_files_checked": json_files_checked,
        "json_files_valid": len(json_files_valid),
        "errors": errors,
    }
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
